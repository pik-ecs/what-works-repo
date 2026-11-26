"""File scored items into decade subcollections of the Zotero collection.

The score is the decision-model probability from each batch's scores.csv
(0-100); buckets are `0-10` ... `90-100`, the last inclusive of 100. Item
membership is set by replacing each item's `collections` list with
(all non-bucket collections) + (target bucket), so moves out of an old
bucket happen by construction and re-scores self-heal.
"""

import csv
from collections import Counter
from datetime import UTC, datetime

import typer

from what_works_repo.batch import Batch
from what_works_repo.constants import ZOTERO_SORT_REPORT
from what_works_repo.logging import logger
from what_works_repo.settings import settings
from what_works_repo.zotero_api import ZoteroClient
from what_works_repo.zotero_pdfs import _SCOPUS_IN_EXTRA, client_from_settings

BUCKET_LABELS = [f"{lo}-{lo + 10}" for lo in range(0, 100, 10)]
_UPDATE_CHUNK = 50


def bucket_of(score: float) -> str:
    return BUCKET_LABELS[min(int(score // 10), 9)]


def collect_scores(batches: set[int] | None = None) -> dict[str, float]:
    """scopus_id -> score across completed scores.csv files.

    `batches` limits the merge to those batch numbers (test runs).
    """
    scores: dict[str, float] = {}
    for batch in Batch.existing():
        if batches is not None and batch.number not in batches:
            continue
        if not batch.scores.is_file():
            continue
        with batch.scores.open(newline="") as f:
            for row in csv.DictReader(f):
                scores[str(row["scopus_id"])] = float(row["score"])
    return scores


def ensure_buckets(
    client: ZoteroClient, parent_key: str, *, create: bool = True
) -> dict[str, str]:
    """Bucket label -> collection key, creating missing subcollections."""
    by_name: dict[str, str] = {}
    for col in client.list_collections():
        data = col.get("data", {})
        if data.get("parentCollection") == parent_key and not data.get("deleted"):
            by_name.setdefault(data.get("name", ""), col["key"])
    if create:
        for label in BUCKET_LABELS:
            if label not in by_name:
                by_name[label] = client.create_collection(label, parent_key)
                logger.info(f"Created subcollection {label}.")
    return {label: by_name[label] for label in BUCKET_LABELS if label in by_name}


def run_sort(client: ZoteroClient, scores: dict[str, float], *, dry_run: bool = False):
    """Move scored, library-present items into their bucket subcollection.

    Yields (scopus_id, score, bucket, action) rows; action is same | moved
    | would_move | not_in_zotero.
    """
    bucket_keys = ensure_buckets(
        client, settings.zotero.collection_key, create=not dry_run
    )
    all_bucket_keys = set(bucket_keys.values())

    by_scopus: dict[str, dict] = {}
    for item in client.crawl():
        data = item.get("data")
        if not data or data.get("itemType") == "attachment" or data.get("deleted"):
            continue
        match = _SCOPUS_IN_EXTRA.search(data.get("extra") or "")
        if match and match.group(1) not in by_scopus:
            by_scopus[match.group(1)] = item

    for sid in sorted(scores):
        score = scores[sid]
        bucket = bucket_of(score)
        item = by_scopus.get(sid)
        if item is None:
            yield sid, score, bucket, "not_in_zotero"
            continue
        current = item["data"].get("collections") or []
        target = bucket_keys.get(bucket)
        if target is None:
            yield sid, score, bucket, "would_create"
            continue
        desired = [key for key in current if key not in all_bucket_keys]
        if target not in desired:
            desired.append(target)
        if desired == current:
            yield sid, score, bucket, "same"
            continue
        if dry_run:
            yield sid, score, bucket, "would_move"
            continue
        yield (
            sid,
            score,
            bucket,
            ("moved" if _apply_update(client, item, desired) else "error"),
        )


def _apply_update(client: ZoteroClient, item: dict, collections: list[str]) -> bool:
    result = client.update_items(
        [
            {
                "key": item["key"],
                "version": item["version"],
                "collections": collections,
            }
        ]
    )
    if result.get("failed"):
        logger.warning(f"bucket update failed for {item['key']}: {result['failed']}")
        return False
    return True


def main(
    dry_run: bool = typer.Option(False, help="Report moves; write nothing."),
    batches: str = typer.Option(
        "", "--batches", help="Comma-separated batch numbers to include (default all)."
    ),
):
    """Sort scored items into Zotero decade buckets; write the sort report."""
    if not settings.zotero.collection_key and not dry_run:
        raise SystemExit(
            "zotero.collection_key unset: the buckets are subcollections of it."
        )
    client = client_from_settings()
    if not dry_run:
        client.refresh_version()
    picked = {int(tok) for tok in batches.split(",") if tok.strip()} or None
    scores = collect_scores(picked)
    logger.info(f"{len(scores)} scored documents across batches.")
    counts: Counter = Counter()
    rows = []
    for row in run_sort(client, scores, dry_run=dry_run):
        counts[row[3]] += 1
        rows.append(row)
    logger.info(
        "Bucket sort: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items()))
    )
    if dry_run:
        return
    ZOTERO_SORT_REPORT.parent.mkdir(parents=True, exist_ok=True)
    with ZOTERO_SORT_REPORT.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["scopus_id", "score", "bucket", "action", "sorted_at"])
        now = datetime.now(UTC).isoformat(timespec="seconds")
        writer.writerows([*row, now] for row in rows)


if __name__ == "__main__":
    typer.run(main)
