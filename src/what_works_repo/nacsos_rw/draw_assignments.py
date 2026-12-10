"""Draw a taxonomy batch's assignments from its Zotero bucket.

Reads the batch spec, takes the documents in the spec's Zotero bucket (minus
documents assigned in earlier batches), and gives each annotator group its own
documents. Bucket membership is computed from the batches' scores.csv files and
the Zotero keymap, without querying Zotero. Writes assignments.csv.
The sampled documents are resolved to NACSOS items by resolve_items.py.
"""

import csv
import random
from typing import Annotated

import typer

from what_works_repo.logging import logger
from what_works_repo.taxonomy_batch import GroupSpec, TaxonomyBatch
from what_works_repo.zotero_buckets import bucket_of, collect_scores
from what_works_repo.zotero_pdfs import load_keymap

COLUMNS = ["group", "annotator", "scopus_id", "zotero_key"]


def allocate(
    pool: list[str], groups: list[GroupSpec], seed: int
) -> list[tuple[int, str, str]]:
    """Allocate documents to groups as (group, annotator, scopus_id) rows.

    Each group receives `n` documents that no other group receives, and every
    member of the group is assigned all of them. Groups are numbered from 1 in
    spec order. The result depends only on the pool contents, groups and seed.
    """
    needed = sum(g.n for g in groups)
    if len(pool) < needed:
        raise ValueError(f"pool has {len(pool)} items but the groups need {needed}")
    items = sorted(pool)
    random.Random(seed).shuffle(items)
    rows: list[tuple[int, str, str]] = []
    start = 0
    for number, group in enumerate(groups, start=1):
        for sid in sorted(items[start : start + group.n]):
            rows.extend((number, member, sid) for member in group.members)
        start += group.n
    return rows


def bucket_pool(bucket: str) -> dict[str, str]:
    """Scopus ID -> Zotero item key for the scored documents in a bucket.

    Membership is the one zotero_sort applies (bucket_of each batch's
    scores.csv score), limited to documents in the Zotero keymap.
    """
    keymap = load_keymap()
    return {
        sid: keymap[sid][0]["zotero_key"]
        for sid, score in collect_scores().items()
        if bucket_of(score) == bucket and sid in keymap
    }


def previously_assigned(batch_n: int) -> set[str]:
    """Scopus IDs assigned in any other batch that has drawn assignments."""
    seen: set[str] = set()
    for other in TaxonomyBatch.existing():
        if other.number != batch_n and other.assignments.is_file():
            with other.assignments.open(newline="") as f:
                seen.update(row["scopus_id"] for row in csv.DictReader(f))
    return seen


def draw(batch_n: int, dry_run: bool = False) -> None:
    batch = TaxonomyBatch(batch_n)
    spec = batch.spec
    pool = bucket_pool(spec.source.zotero_bucket)
    logger.info(f"Bucket {spec.source.zotero_bucket}: {len(pool)} items.")

    if spec.exclude_previous_batches:
        taken = previously_assigned(batch_n) & pool.keys()
        logger.info(f"{len(taken)} items were assigned in earlier batches.")
        pool = {k: v for k, v in pool.items() if k not in taken}

    rows = allocate(list(pool), spec.groups, spec.seed)
    logger.info(
        f"Eligible pool {len(pool)}; drawing {len({r[2] for r in rows})} documents."
    )
    for number, group in enumerate(spec.groups, start=1):
        logger.info(
            f"  group {number} ({', '.join(group.members)}): {group.n} documents"
        )
    if dry_run:
        return

    batch.assignments.parent.mkdir(parents=True, exist_ok=True)
    with batch.assignments.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(COLUMNS)
        for number, annotator, sid in rows:
            writer.writerow([number, annotator, sid, pool[sid]])
    logger.info(f"Wrote {batch.assignments}.")


def main(
    batch_n: int,
    dry_run: Annotated[
        bool, typer.Option(help="Report the draw; write nothing.")
    ] = False,
):
    """Draw the assignments of taxonomy batch BATCH_N."""
    try:
        draw(batch_n, dry_run=dry_run)
    except ValueError as err:
        raise SystemExit(str(err)) from err


if __name__ == "__main__":
    typer.run(main)
