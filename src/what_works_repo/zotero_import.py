"""Create Zotero items for included items missing from the library.

The machine-side counterpart of the RIS drag-and-drop: builds Zotero JSON
directly from the batch metadata (no RIS round-trip) for the delta between
the local inclusion set and the Scopus IDs already in the keymap, and POSTs
it in batches. Items land in zotero.collection_key when set, and carry the
same Extra-field IDs the RIS records did.
"""

from collections import Counter

from what_works_repo.settings import settings
from what_works_repo.zotero_api import ZoteroClient
from what_works_repo.zotero_export import (
    _metadata_index,
    included_ids,
    included_metadata,
)
from what_works_repo.zotero_pdfs import load_keymap

_BATCH = 50


def _record(meta: dict, nacsos_id: str | None, collection_key: str) -> dict:
    creators = []
    for author in meta.get("authors") or []:
        name = author.get("name") if isinstance(author, dict) else str(author)
        if not name:
            continue
        given, _, last = name.rpartition(" ")
        creators.append(
            {
                "creatorType": "author",
                "firstName": given,
                "lastName": last or name,
            }
        )
    extra = f"Scopus ID: {meta['scopus_id']}"
    if nacsos_id:
        extra = f"NACSOS ID: {nacsos_id}\n{extra}"
    record = {
        "itemType": "journalArticle",
        "title": meta.get("title") or "",
        "publicationTitle": meta.get("source") or "",
        "date": str(meta.get("publication_year") or ""),
        "DOI": meta.get("doi") or "",
        "abstractNote": meta.get("text") or "",
        "creators": creators,
        "tags": [{"tag": kw} for kw in meta.get("keywords") or []],
        "extra": extra,
    }
    if collection_key:
        record["collections"] = [collection_key]
    return record


def _post(client: ZoteroClient, batch: list[dict]) -> Counter:
    body = client._request("POST", f"{client.root}/items", json=batch).json()
    failed = body.get("failed") or {}
    counts: Counter = Counter()
    for idx, reason in failed.items():
        counts["failed"] += 1
        print(f"  failed [{idx}] {batch[int(idx)]['title'][:60]}: {reason}")
    counts["created"] = len(batch) - sum(len(v) for v in failed.values())
    return counts


def run(client: ZoteroClient, *, dry_run: bool = False) -> Counter:
    """Create the items that the keymap says are absent; category counts back."""
    counts: Counter = Counter()
    delta = sorted(included_ids() - load_keymap().keys())
    counts["missing"] = len(delta)
    if not delta:
        return counts
    if dry_run:
        meta = _metadata_index(set(delta))
        for sid in delta[:10]:
            title = (meta.get(sid) or {}).get("title") or "(no local metadata)"
            print(f"  {sid}: {str(title)[:80]}")
        return counts
    _, meta, id_map = included_metadata(set(delta))
    collection_key = settings.zotero.collection_key
    batch: list[dict] = []
    for sid in delta:
        if sid not in meta:
            counts["no_metadata"] += 1
            continue
        batch.append(_record(meta[sid], id_map.get(sid), collection_key))
        if len(batch) == _BATCH:
            counts.update(_post(client, batch))
            batch = []
    if batch:
        counts.update(_post(client, batch))
    return counts
