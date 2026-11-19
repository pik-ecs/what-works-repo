"""Move PDFs between the Zotero library and the local data/pdfs/ directory.

Every PDF is named by Scopus ID; the Scopus ID is what the RIS export put in
each Zotero item's Extra field. The keymap (Scopus ID -> Zotero item and
attachment keys) and the provenance log live inside data/pdfs/ so the PDFs
and their join state move as one DVC unit.
"""

import csv
import re
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

from what_works_repo.constants import PDF_DIR, PDF_PROVENANCE, ZOTERO_KEYMAP
from what_works_repo.zotero_api import ZoteroClient, file_md5

_SCOPUS_IN_EXTRA = re.compile(r"Scopus ID: (2-s2\.0-\d+)")

KEYMAP_FIELDS = [
    "scopus_id",
    "zotero_key",
    "attachment_key",
    "has_pdf",
    "linked_pdf",
    "title",
    "updated_at",
]
PROVENANCE_FIELDS = [
    "scopus_id",
    "source",  # zotero | fer
    "source_api",  # fer's winning API, empty for zotero pulls
    "doi",
    "supplied_identifier",
    "pdf_filename",
    "md5",
    "zotero_attachment_key",
    "status",  # ok | not_found | no_identifier | bad_pdf | error
    "note",  # attached | exists | not_in_zotero | dup_item | message
    "retrieved_at",
]


def pdf_path(scopus_id: str) -> Path:
    return PDF_DIR / f"{scopus_id}.pdf"


def valid_pdf(path: Path) -> bool:
    """A present, non-truncated PDF (failed downloads leave .part files, never dest)."""
    if not path.is_file() or path.stat().st_size < 1024:
        return False
    with path.open("rb") as f:
        return f.read(4) == b"%PDF"


def client_from_settings() -> ZoteroClient:
    from what_works_repo.settings import settings, zotero_api_key

    return ZoteroClient(
        zotero_api_key(), settings.zotero.library_type, settings.zotero.library_id
    )


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def build_keymap(client: ZoteroClient) -> list[dict]:
    """Crawl the library and write the Scopus ID -> item/attachment keymap.

    Attachments are indexed from the top-level crawl keyed by parentItem: the
    meta.children summaries carry no linkMode/contentType. A PDF has
    downloadable bytes when md5 is set — Zotero's Find Full Text attaches PDFs
    as imported_url, not only imported_file.
    """
    now = datetime.now(UTC).isoformat(timespec="seconds")
    crawl = client.crawl()
    pdfs_by_parent: dict[str, list[dict]] = {}
    for item in crawl:
        data = item.get("data")
        if (
            data
            and data.get("itemType") == "attachment"
            and data.get("contentType") == "application/pdf"
            and not data.get("deleted")
        ):
            pdfs_by_parent.setdefault(data.get("parentItem") or "", []).append(data)
    rows: list[dict] = []
    for item in crawl:
        data = item.get("data", {})
        if data.get("itemType") == "attachment" or data.get("deleted"):
            continue
        match = _SCOPUS_IN_EXTRA.search(data.get("extra") or "")
        if not match:
            continue
        pdfs = pdfs_by_parent.get(data.get("key", ""), [])
        stored = next((p for p in pdfs if p.get("md5")), None)
        rows.append(
            {
                "scopus_id": match.group(1),
                "zotero_key": data["key"],
                "attachment_key": stored["key"] if stored else "",
                "has_pdf": int(stored is not None),
                "linked_pdf": int(bool(pdfs) and stored is None),
                "title": (data.get("title") or "")[:120],
                "updated_at": now,
            }
        )
    rows.sort(key=lambda r: (r["scopus_id"], r["zotero_key"]))
    _write_csv(ZOTERO_KEYMAP, KEYMAP_FIELDS, rows)
    return rows


def load_keymap() -> dict[str, list[dict]]:
    """Scopus ID -> keymap rows (several rows if an id was imported twice)."""
    if not ZOTERO_KEYMAP.is_file():
        raise FileNotFoundError(
            f"{ZOTERO_KEYMAP} missing; run `wwcs zotero-fetch-pdfs` first"
        )
    keymap: dict[str, list[dict]] = {}
    with ZOTERO_KEYMAP.open(newline="") as f:
        for row in csv.DictReader(f):
            keymap.setdefault(row["scopus_id"], []).append(row)
    return keymap


def load_provenance() -> dict[str, dict]:
    if not PDF_PROVENANCE.is_file():
        return {}
    with PDF_PROVENANCE.open(newline="") as f:
        return {row["scopus_id"]: row for row in csv.DictReader(f)}


def save_provenance(provenance: dict[str, dict]) -> None:
    _write_csv(
        PDF_PROVENANCE,
        PROVENANCE_FIELDS,
        [provenance[k] for k in sorted(provenance)],
    )


def provenance_row(
    scopus_id: str,
    source: str,
    status: str,
    *,
    source_api: str = "",
    doi: str = "",
    supplied: str = "",
    md5: str = "",
    zotero_attachment_key: str = "",
    note: str = "",
) -> dict[str, Any]:
    return {
        "scopus_id": scopus_id,
        "source": source,
        "source_api": source_api,
        "doi": doi,
        "supplied_identifier": supplied,
        "pdf_filename": f"{scopus_id}.pdf" if status == "ok" else "",
        "md5": md5,
        "zotero_attachment_key": zotero_attachment_key,
        "status": status,
        "note": note,
        "retrieved_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }


def pull_pdfs(
    client: ZoteroClient,
    included: set[str],
    provenance: dict[str, dict],
    *,
    dry_run: bool = False,
    force: bool = False,
) -> Counter:
    """Download Zotero-held PDFs for included items into data/pdfs/."""
    counts: Counter = Counter()
    if not dry_run:
        PDF_DIR.mkdir(parents=True, exist_ok=True)
    keymap = build_keymap(client)
    by_scopus: dict[str, dict] = {}
    for row in keymap:
        cur = by_scopus.get(row["scopus_id"])
        if cur is None or (row["has_pdf"] and not cur["has_pdf"]):
            by_scopus[row["scopus_id"]] = row
    for sid in sorted(included):
        row = by_scopus.get(sid)
        if row is None:
            counts["not_in_zotero"] += 1
            continue
        if row["linked_pdf"]:
            counts["linked_file_only"] += 1
            continue
        if not row["has_pdf"]:
            counts["no_attachment"] += 1
            continue
        dest = pdf_path(sid)
        if valid_pdf(dest) and not force:
            counts["already_have"] += 1
            continue
        if dry_run:
            counts["would_download"] += 1
            continue
        try:
            client.download_attachment(row["attachment_key"], dest)
        except httpx.HTTPError as exc:
            counts["errors"] += 1
            provenance[sid] = provenance_row(
                sid, "zotero", "error", note=str(exc)[:200]
            )
            continue
        if not valid_pdf(dest):
            counts["bad_pdf"] += 1
            provenance[sid] = provenance_row(
                sid, "zotero", "error", note="downloaded file is not a valid PDF"
            )
            continue
        counts["downloaded"] += 1
        provenance[sid] = provenance_row(
            sid,
            "zotero",
            "ok",
            md5=file_md5(dest),
            zotero_attachment_key=row["attachment_key"],
        )
    return counts


def attach_pdfs(
    client: ZoteroClient,
    scopus_ids: list[str],
    provenance: dict[str, dict],
) -> Counter:
    """Attach freshly harvested local PDFs to their Zotero items."""
    counts: Counter = Counter()
    keymap = load_keymap()
    for sid in scopus_ids:
        rows = keymap.get(sid)
        if not rows:
            counts["not_in_zotero"] += 1
            if sid in provenance:
                provenance[sid]["note"] = "not_in_zotero"
            continue
        if len(rows) > 1:
            counts["dup_item"] += 1
        target = next((r for r in rows if r["has_pdf"]), rows[0])
        try:
            att_key, result = client.attach_pdf(target["zotero_key"], pdf_path(sid))
        except httpx.HTTPError as exc:
            counts["errors"] += 1
            if sid in provenance:
                provenance[sid]["note"] = f"attach failed: {str(exc)[:150]}"
            continue
        counts[result] += 1
        if sid in provenance:
            provenance[sid]["zotero_attachment_key"] = att_key
            provenance[sid]["note"] = result
    return counts
