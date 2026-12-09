"""Score a batch's final includes with the corpus_scoring DEET project.

One bool predicate (scoring_prompt.md) goes to the decision model per
document; its probability, which DEET writes into the annotation's
reasoning ("0.8321"), is the score on a 0-100 scale. The thresholded bool
is unused. Chunked and resumable like annotate_with_deet: reruns skip
scored ids, a promoted scores.csv means a complete pass.
"""

import json
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import typer

from what_works_repo.batch import Batch, _read_incl
from what_works_repo.constants import SCORING_CONFIG, SCORING_PROMPT
from what_works_repo.deet_orchestration.annotate_with_deet import ANNOTATION_CHUNK_SIZE
from what_works_repo.deet_orchestration.deet_annotator import DeetAnnotator
from what_works_repo.logging import logger

SCORING_LABEL = "relevance_decision"
SCORE_COLUMNS = ["scopus_id", "probability", "score", "model", "scored_at"]


def final_included_ids(batch: Batch) -> set[str]:
    """This batch's included documents: human, then resolution over raw DEET."""
    frames = []
    if batch.annotations.exists():
        frames.append(_read_incl(batch.annotations))
    resolved = (
        _read_incl(batch.deet_resolved_annotations)
        if batch.deet_resolved_annotations.exists()
        else pd.DataFrame(columns=["document_id", "incl"])
    )
    frames.append(resolved)
    if batch.deet_annotations.exists():
        raw = _read_incl(batch.deet_annotations)
        frames.append(raw[~raw["document_id"].isin(resolved["document_id"])])
    df = pd.concat(frames, ignore_index=True)
    return set(df.loc[df["incl"] == 1, "document_id"].astype(str))


def _scoring_texts(batch: Batch, scopus_ids: set[str]) -> dict[str, str]:
    """{scopus_id: title + abstract} from the batch's items.jsonl."""
    texts: dict[str, str] = {}
    with batch.items.open() as f:
        for line in f:
            if not line.strip():
                continue
            record = json.loads(line)
            sid = str(record.get("scopus_id", ""))
            if sid in scopus_ids:
                parts = [record.get("title") or "", record.get("text") or ""]
                texts[sid] = " ".join(p for p in parts if p).strip()
    return texts


def _scored_ids(paths: list[Path]) -> set[str]:
    done: set[str] = set()
    for path in paths:
        if path.exists() and path.stat().st_size > 0:
            done |= set(pd.read_csv(path)["scopus_id"].astype(str))
    return done


def score(
    annotator: DeetAnnotator, to_score: dict[str, str], output_path: Path
) -> list[str]:
    """Score {scopus_id: text} in chunks, appending to output_path.

    Returns the ids DEET failed on (no predicate answer, unparseable
    reasoning); they stay absent from the file and retry on a rerun.
    """
    if not output_path.exists():
        output_path.write_text(",".join(SCORE_COLUMNS) + "\n")
    model = str(annotator.config.decision_model)
    missing: list[str] = []
    ids = sorted(to_score)
    for start in range(0, len(ids), ANNOTATION_CHUNK_SIZE):
        chunk = {
            sid: to_score[sid] for sid in ids[start : start + ANNOTATION_CHUNK_SIZE]
        }
        run = annotator.predict_batch(chunk)
        probabilities = {}
        for doc in run.annotated_documents:
            ann = next(
                (
                    a
                    for a in doc.annotations
                    if a.attribute.attribute_label == SCORING_LABEL
                ),
                None,
            )
            if ann is not None:
                try:
                    probabilities[str(doc.document.document_identity.external_id)] = (
                        float(ann.reasoning)
                    )
                except (TypeError, ValueError):
                    logger.warning(
                        f"{doc.document.name}: reasoning is not a probability: "
                        f"{ann.reasoning!r}"
                    )
        now = datetime.now(UTC).isoformat(timespec="seconds")
        records = []
        for sid, probability in probabilities.items():
            records.append(
                {
                    "scopus_id": sid,
                    "probability": probability,
                    "score": round(probability * 100, 2),
                    "model": model,
                    "scored_at": now,
                }
            )
        pd.DataFrame(records, columns=SCORE_COLUMNS).to_csv(
            output_path, mode="a", header=False, index=False
        )
        missing += [sid for sid in chunk if sid not in probabilities]
        logger.info(f"Scored {len(records)} of {len(chunk)} documents.")
    return missing


def main(
    batch_number: int,
    max_workers: int = typer.Option(
        8, help="Concurrent per-document decision calls; raise within your quota."
    ),
    limit: int = typer.Option(
        0, help="Score at most this many documents (smoke test; 0 = all)."
    ),
):
    """Score the batch's final includes; see module docstring."""
    batch = Batch(batch_number)
    done = _scored_ids([batch.scores, batch.scores_partial])
    todo = final_included_ids(batch) - done
    if limit:
        todo = set(sorted(todo)[:limit])
    texts = _scoring_texts(batch, todo)
    no_text = len(todo) - len(texts)
    if no_text:
        logger.warning(f"{no_text} included ids have no items.jsonl text, skipping.")
    logger.info(f"{len(texts)} documents to score ({len(done)} already done).")
    if not texts:
        batch.scores.parent.mkdir(parents=True, exist_ok=True)
        if not batch.scores.exists():
            batch.scores.write_text(",".join(SCORE_COLUMNS) + "\n")
        return

    annotator = DeetAnnotator.from_prompt_file(
        SCORING_CONFIG,
        SCORING_PROMPT,
        attribute_label=SCORING_LABEL,
        max_workers=max_workers,
    )
    missing = score(annotator, texts, batch.scores_partial)
    if missing:
        raise ValueError(
            f"DEET failed to score {len(missing)} documents, e.g. {missing[:5]}. "
            "Re-run to retry only the missing ones."
        )
    if limit:
        logger.info(
            f"--limit run: partial kept at {batch.scores_partial}, "
            "re-run without limit to finish the batch."
        )
        return
    frames = [
        pd.read_csv(p)
        for p in (batch.scores, batch.scores_partial)
        if p.exists() and p.stat().st_size > 0
    ]
    if frames:
        pd.concat(frames, ignore_index=True).drop_duplicates(
            "scopus_id", keep="last"
        ).to_csv(batch.scores, index=False)
    batch.scores_partial.unlink(missing_ok=True)


if __name__ == "__main__":
    typer.run(main)
