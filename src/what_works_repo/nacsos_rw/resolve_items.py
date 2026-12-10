"""Resolve a batch's sampled documents to NACSOS item ids, importing missing ones.

1. Local caches: the per-batch `scopus_item_ids.csv` files, `nacsos_item_ids.csv`
   and the `item_ids.csv` of earlier batches. Every cached id is then checked on
   the server with an NQL item_id lookup; ids the server does not know, or knows
   under a different Scopus ID, are discarded.
2. NQL DOI lookup for the documents still unresolved. The server merges imported
   duplicates onto an existing row that carries no Scopus ID, so a DOI match is
   how those rows are found.
3. Import of the documents still absent, from their batch items.jsonl records,
   through the batch import route after a confirmation prompt, followed by
   another DOI lookup.

Documents that remain unmatched after the import fail the run.
"""

import csv
import json
from collections import defaultdict
from typing import Annotated

import typer
from rich import box
from rich.console import Group
from rich.table import Table

from what_works_repo.confirm import confirm_or_stop
from what_works_repo.constants import BATCH_DIR
from what_works_repo.logging import logger
from what_works_repo.taxonomy_batch import TaxonomyBatch
from what_works_repo.zotero_export import ITEM_ID_MAP

COLUMNS = ["scopus_id", "item_id", "matched_by"]


def _norm(value: str | None) -> str | None:
    value = (value or "").strip().lower()
    return value or None


def cached_item_ids(wanted: set[str], exclude_batch: int) -> dict[str, str]:
    """scopus_id -> item_id from the local caches, leaving out ambiguous ids."""
    files = sorted(BATCH_DIR.glob("batch_*/scopus_item_ids.csv")) + [ITEM_ID_MAP]
    files += [r.item_ids for r in TaxonomyBatch.existing() if r.number != exclude_batch]
    seen: dict[str, set[str]] = defaultdict(set)
    for path in files:
        if not path.is_file():
            continue
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                if row["scopus_id"] in wanted:
                    seen[row["scopus_id"]].add(row["item_id"])
    return {sid: next(iter(ids)) for sid, ids in seen.items() if len(ids) == 1}


def local_records(scopus_ids: set[str]) -> dict[str, dict]:
    """Batch items.jsonl record (as a dict) for each requested Scopus ID."""
    from what_works_repo.batch import Batch

    records: dict[str, dict] = {}
    for batch in Batch.existing():
        if not batch.items.is_file():
            continue
        with batch.items.open() as f:
            for line in f:
                if not line.strip():
                    continue
                record = json.loads(line)
                sid = record.get("scopus_id")
                if sid in scopus_ids and sid not in records:
                    records[sid] = record
    return records


def verify_cached(cached: dict[str, str]) -> dict[str, str]:
    """Keep the cached ids that the server knows under the same Scopus ID or none."""
    from what_works_repo.nacsos_api.generated.models.field_filters_field import (
        FieldFiltersField,
    )
    from what_works_repo.nacsos_api.ops import nql_items

    server = {
        row["item_id"]: row
        for row in nql_items(FieldFiltersField.ITEM_ID, sorted(set(cached.values())))
    }
    kept = {
        sid: item_id
        for sid, item_id in cached.items()
        if item_id in server and server[item_id]["scopus_id"] in (None, sid)
    }
    logger.info(f"{len(kept)} of {len(cached)} cached ids confirmed by the server.")
    return kept


def match_by_doi(records: dict[str, dict]) -> dict[str, str]:
    """scopus_id -> item_id through an NQL DOI lookup.

    A DOI that several items share, or whose item carries another Scopus ID,
    does not match.
    """
    from what_works_repo.nacsos_api.generated.models.field_filters_field import (
        FieldFiltersField,
    )
    from what_works_repo.nacsos_api.ops import nql_items

    wanted = {sid: doi for sid, r in records.items() if (doi := _norm(r.get("doi")))}
    if not wanted:
        return {}
    by_doi: dict[str, list[dict]] = defaultdict(list)
    for doc in nql_items(FieldFiltersField.DOI, sorted(set(wanted.values()))):
        if doi := _norm(doc["doi"]):
            by_doi[doi].append(doc)
    found: dict[str, str] = {}
    for sid, doi in wanted.items():
        docs = by_doi.get(doi, [])
        if len(docs) == 1 and docs[0]["scopus_id"] in (None, sid):
            found[sid] = docs[0]["item_id"]
    return found


def import_missing(batch: TaxonomyBatch, records: dict[str, dict]) -> None:
    """Import the given records as a new NACSOS import revision."""
    from what_works_repo.nacsos_rw.import_items_to_nacsos import import_items

    import_file = batch.dir / "import_items.jsonl"
    import_file.parent.mkdir(parents=True, exist_ok=True)
    import_file.write_text("".join(json.dumps(r) + "\n" for r in records.values()))
    logger.info(f"Importing {len(records)} documents from {import_file}.")
    import_items(
        items=import_file,
        batch_number=batch.number,
        folder=f"what_works/taxonomy_batch_{batch.number}",
    )


def confirm_import(batch: TaxonomyBatch, records: dict[str, dict]) -> None:
    """Ask before importing the records into NACSOS."""
    shown = list(records.items())[:10]
    table = Table(box=box.SIMPLE_HEAD, pad_edge=False)
    table.add_column("Scopus ID", no_wrap=True)
    table.add_column("Title", no_wrap=True, overflow="ellipsis", max_width=70)
    for sid, record in shown:
        table.add_row(sid, record.get("title") or "")
    if len(records) > len(shown):
        table.caption = f"... and {len(records) - len(shown)} more"
    confirm_or_stop(
        f"Taxonomy batch {batch.number}: import into NACSOS",
        Group(f"{len(records)} sampled documents are absent from NACSOS.", table),
        f"Import {len(records)} documents into NACSOS?",
    )


def resolve(batch_n: int, dry_run: bool = False, verify: bool = True) -> None:
    batch = TaxonomyBatch(batch_n)
    with batch.assignments.open(newline="") as f:
        sampled = sorted({row["scopus_id"] for row in csv.DictReader(f)})
    logger.info(f"{len(sampled)} sampled documents to resolve.")

    cached = cached_item_ids(set(sampled), batch_n)
    logger.info(f"{len(cached)} resolved from local caches.")
    if verify:
        cached = verify_cached(cached)
    resolved = {sid: (item_id, "cache") for sid, item_id in cached.items()}

    missing = [sid for sid in sampled if sid not in resolved]
    records = local_records(set(missing))
    if no_record := [sid for sid in missing if sid not in records]:
        raise SystemExit(
            f"{len(no_record)} documents are not cached and have no record in any "
            f"batch items.jsonl, so they cannot be looked up or imported: "
            f"{no_record[:5]}"
        )
    if missing:
        logger.info(f"{len(missing)} not resolved from cache; looking up by DOI.")
        resolved |= {
            sid: (item_id, "doi")
            for sid, item_id in match_by_doi({s: records[s] for s in missing}).items()
        }
        missing = [sid for sid in sampled if sid not in resolved]
    logger.info(f"{len(resolved)} resolved, {len(missing)} absent from NACSOS.")

    if missing and dry_run:
        logger.info(f"Would import {len(missing)}: {missing[:5]}")
        return
    if missing:
        to_import = {sid: records[sid] for sid in missing}
        confirm_import(batch, to_import)
        import_missing(batch, to_import)
        resolved |= {
            sid: (item_id, "doi")
            for sid, item_id in match_by_doi({s: records[s] for s in missing}).items()
        }
        if still := [sid for sid in sampled if sid not in resolved]:
            raise SystemExit(
                f"{len(still)} documents could not be matched by DOI after the "
                f"import: {still[:5]}"
            )
    if dry_run:
        logger.info("Dry run: every sampled document resolves; nothing written.")
        return
    with batch.item_ids.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(COLUMNS)
        writer.writerows((sid, *resolved[sid]) for sid in sampled)
    logger.info(f"Wrote {batch.item_ids}.")


def main(
    batch_n: int,
    dry_run: Annotated[
        bool, typer.Option(help="Report what is missing; import and write nothing.")
    ] = False,
    verify: Annotated[
        bool, typer.Option(help="Confirm every cached id on the server.")
    ] = True,
):
    """Resolve the sampled documents of taxonomy batch BATCH_N to NACSOS item ids."""
    resolve(batch_n, dry_run=dry_run, verify=verify)


if __name__ == "__main__":
    typer.run(main)
