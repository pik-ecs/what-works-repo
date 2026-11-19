"""Harvest missing PDFs with fetch-everything-robot (fer).

fer takes a plain text file of DOIs (one per line), writes fetched PDFs with
uuid names into an output dir, and a results map TSV joining supplied
identifier -> filename -> winning API. Everything here joins through that TSV;
fer's uuid filenames are never reconstructed. Scopus IDs must never appear in
the input file: fer aborts the whole run on an identifier it can't parse.

fer's Settings demand DESTINY/Azure config it never uses in local mode; the
dummies are injected into the subprocess env so no .env edit is needed.
"""

import csv
import os
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from what_works_repo.settings import settings
from what_works_repo.zotero_api import file_md5
from what_works_repo.zotero_export import _metadata_index, included_ids
from what_works_repo.zotero_pdfs import (
    load_keymap,
    load_provenance,
    pdf_path,
    provenance_row,
    save_provenance,
    valid_pdf,
)

FER_DUMMY_ENV = {
    "DESTINY_REPOSITORY_URL": "https://example.invalid",
    "STORAGE_BLOB_ACCOUNT": "dummy",
    "STORAGE_BLOB_CONTAINER": "dummy",
    "STORAGE_BLOB_ACCOUNT_KEY": "ZHVtbXlrZXlkdW1teWtleQ==",
}
# not_found = fer tried and failed; no_identifier = can never succeed;
# bad_pdf = the source served non-PDF bytes (deterministic per source link).
# All three end an item's participation until --retry-failed.
TERMINAL_STATUSES = {"not_found", "no_identifier", "bad_pdf"}
FER_MAP_HEADER = ["Supplied Identifier", "OpenAlex ID", "DOI", "Filename", "Source API"]


def parse_result_map(path: Path) -> list[dict]:
    """Rows of fer's results map; a header change is a join-contract break."""
    with path.open(newline="") as f:
        reader = csv.reader(f, delimiter="\t")
        header = next(reader, [])
        if header != FER_MAP_HEADER:
            raise RuntimeError(f"unexpected fer results-map header {header!r}")
        return [
            dict(zip(header, row, strict=True))
            for row in reader
            if row and len(row) == len(header)
        ]


def _canon_doi(value: object) -> str:
    """Canonical join key for a DOI as stored in items.jsonl."""
    doi = str(value or "").strip().lower()
    for prefix in ("https://doi.org/", "doi:"):
        doi = doi.removeprefix(prefix)
    return "" if doi in ("", "none", "nan") else doi


def gap_targets(
    provenance: dict[str, dict], retry_failed: bool = False
) -> tuple[list[tuple[str, list[str]]], Counter]:
    """DOI -> scopus ids still needing a PDF, plus pre-harvest category counts."""
    counts: Counter = Counter()
    included = included_ids()
    meta = _metadata_index(included)
    missing_meta = included - meta.keys()
    if missing_meta:
        counts["metadata_from_nacsos"] = len(missing_meta)
        try:
            from what_works_repo.zotero_export import (
                _fetch_missing_meta,
                refresh_item_id_map,
            )

            meta.update(_fetch_missing_meta(missing_meta, refresh_item_id_map()))
        except Exception as exc:  # nacsos unreachable/undocumented ids: not fatal
            print(
                f"warning: metadata lookup for {len(missing_meta)} items failed: {exc}"
            )
    doi_to_sids: dict[str, list[str]] = {}
    for sid in sorted(included):
        if valid_pdf(pdf_path(sid)):
            counts["already_have"] += 1
            continue
        row = provenance.get(sid)
        if row and row["status"] in TERMINAL_STATUSES and not retry_failed:
            counts[f"skipped_{row['status']}"] += 1
            continue
        doi = _canon_doi(meta.get(sid, {}).get("doi"))
        if not doi:
            provenance[sid] = provenance_row(sid, "fer", "no_identifier")
            counts["no_identifier"] += 1
            continue
        doi_to_sids.setdefault(doi, []).append(sid)
    return sorted(doi_to_sids.items()), counts


def _run_fer_chunk(dois: list[str], workdir: Path) -> list[dict] | None:
    """One fer run; results-map rows, or None if the chunk died before writing them."""
    ids_file = workdir / "ids.txt"
    outdir = workdir / "out"
    outdir.mkdir(parents=True, exist_ok=True)
    ids_file.write_text("\n".join(dois) + "\n")
    env = {
        **os.environ,
        **FER_DUMMY_ENV,
        "MAILTO": settings.zotero.mailto or "",
    }
    exe = Path(sys.executable).parent / "fetch-everything"
    proc = subprocess.run(
        [str(exe), "-i", str(ids_file), "-o", str(outdir)],
        env=env,
        capture_output=True,
        text=True,
    )
    tsv = outdir / "retrieved_fulltexts_map.txt"
    if not tsv.is_file():
        print(f"warning: fer chunk of {len(dois)} DOIs died: {proc.stderr[-400:]}")
        return None
    return parse_result_map(tsv)


def _ingest(
    rows: list[dict],
    doi_to_sids: dict[str, list[str]],
    outdir: Path,
    provenance: dict[str, dict],
) -> list[str]:
    """Copy harvested PDFs into data/pdfs/ and log them; returns new scopus ids."""
    new_ids: list[str] = []
    for row in rows:
        supplied = row["Supplied Identifier"]
        sids = doi_to_sids.get(_canon_doi(supplied), [])
        if not sids:
            raise RuntimeError(
                f"fer results-map row joins to nothing, contract drift? {row}"
            )
        doi = _canon_doi(row["DOI"])
        filename = row["Filename"].strip()
        for sid in sids:
            if filename in ("", "None"):
                provenance[sid] = provenance_row(
                    sid,
                    "fer",
                    "not_found",
                    source_api=row["Source API"],
                    doi=doi,
                    supplied=supplied,
                )
                continue
            src = outdir / filename
            dest = pdf_path(sid)
            if not valid_pdf(src):
                provenance[sid] = provenance_row(
                    sid,
                    "fer",
                    "bad_pdf",
                    source_api=row["Source API"],
                    doi=doi,
                    supplied=supplied,
                    note=f"{filename} is not a valid PDF",
                )
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
            provenance[sid] = provenance_row(
                sid,
                "fer",
                "ok",
                source_api=row["Source API"],
                doi=doi,
                supplied=supplied,
                md5=file_md5(dest),
            )
            new_ids.append(sid)
    return new_ids


def run_gap_fill(
    *, dry_run: bool = False, limit: int | None = None, retry_failed: bool = False
) -> Counter:
    """Fetch missing PDFs with fer, store them, and attach them in Zotero."""
    counts: Counter = Counter()
    provenance = load_provenance()
    targets, gap_counts = gap_targets(provenance, retry_failed)
    counts.update(gap_counts)
    if limit is not None:
        targets = targets[:limit]
        counts["limited_to"] = limit
    if dry_run:
        counts["would_fetch_dois"] = len(targets)
        return counts

    chunk = settings.zotero.fer_chunk_size
    workroot = Path(tempfile.mkdtemp(prefix="wwcs-fer-"))
    new_ids: list[str] = []
    try:
        for i in range(0, len(targets), chunk):
            batch = targets[i : i + chunk]
            doi_to_sids = {doi: sids for doi, sids in batch}
            rows = _run_fer_chunk(
                [doi for doi, _ in batch], workroot / f"chunk_{i // chunk}"
            )
            if rows is None:
                counts["chunk_failed"] += 1
                continue
            # a chunk with zero found exits before writing per-item rows; those
            # DOIs stay pending (no ledger row), which this count makes visible
            covered = {_canon_doi(r["Supplied Identifier"]) for r in rows}
            counts["no_result_recorded"] += sum(
                1 for doi, _ in batch if doi not in covered
            )
            new_ids += _ingest(
                rows, doi_to_sids, workroot / f"chunk_{i // chunk}" / "out", provenance
            )
            save_provenance(provenance)
            counts["chunks_done"] += 1
    finally:
        shutil.rmtree(workroot, ignore_errors=True)

    counts["fetched"] = len(new_ids)
    save_provenance(provenance)
    if not new_ids:
        return counts
    try:
        load_keymap()
    except FileNotFoundError:
        print(
            "warning: no Zotero keymap yet; PDFs stored locally, "
            "run zotero-fetch-pdfs to attach later"
        )
        return counts
    from what_works_repo.zotero_pdfs import attach_pdfs, client_from_settings

    counts.update(attach_pdfs(client_from_settings(), new_ids, provenance))
    save_provenance(provenance)
    return counts
