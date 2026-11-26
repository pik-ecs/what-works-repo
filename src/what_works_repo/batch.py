"""Define batch resources and layout."""

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

from what_works_repo.configurations import NextBatchConfig
from what_works_repo.constants import BATCH_DIR, DEET_DIR


@dataclass(frozen=True)
class Batch:
    """Filesystem layout for a single processing batch.

    One source of truth for where a batch's resources live, shared by the
    Snakefile and the standalone scripts.
    """

    number: int

    # --- directories -------------------------------------------------------
    @property
    def dir(self) -> Path:
        return BATCH_DIR / f"batch_{self.number}"

    @property
    def deet_dir(self) -> Path:
        return DEET_DIR / f"batch_{self.number}"

    # --- data / control files ---------------------------------------------
    @property
    def items(self) -> Path:
        return self.dir / "items.jsonl"

    @property
    def annotations(self) -> Path:
        return self.dir / "annotations.csv"

    @property
    def original_annotations(self) -> Path:
        """Per-annotator labels, before any resolution."""
        return self.dir / "original_annotations.csv"

    @property
    def imported(self) -> Path:
        return self.dir / "imported.txt"

    @property
    def scope_ids(self) -> Path:
        return self.dir / "assignment_scope_ids.json"

    @property
    def model(self) -> Path:
        """Sentinel recording the winning candidate; the weights live in model_dir."""
        return self.dir / "model.txt"

    @property
    def model_dir(self) -> Path:
        return self.dir / "model"

    @property
    def prioritisation_dir(self) -> Path:
        return self.dir / "prioritisation"

    @property
    def prioritisation_report(self) -> Path:
        return self.prioritisation_dir / "report.json"

    @property
    def deet_config(self) -> Path:
        return self.deet_dir / "project.yaml"

    @property
    def deet_annotation_config(self) -> Path:
        return self.dir / "deet_annotation_config.json"

    @property
    def deet_annotations(self) -> Path:
        return self.dir / "deet_annotations.csv"

    @property
    def deet_annotations_partial(self) -> Path:
        """In-progress DEET output; not a rule output, so snakemake cleanup
        on a failed job cannot delete it between chunks."""
        return self.dir / "deet_annotations_partial.csv"

    @property
    def deet_resolution_scope(self) -> Path:
        return self.dir / "deet_resolution_scope_id.txt"

    @property
    def scores(self) -> Path:
        """Corpus scoring verdicts for this batch's final includes."""
        return self.dir / "scores.csv"

    @property
    def scores_partial(self) -> Path:
        """In-progress scoring pass; not a rule output (survives job failure)."""
        return self.dir / "scores_partial.csv"

    @property
    def deet_resolved_annotations(self) -> Path:
        return self.dir / "resolved_deet_annotations.csv"

    @property
    def stopping_decision(self) -> Path:
        return self.dir / "stopping_decision.txt"

    @property
    def next_batch_config_path(self) -> Path:
        return self.dir / "next_batch_config.json"

    @property
    def next_batch_config(self) -> NextBatchConfig:
        return NextBatchConfig.model_validate_json(
            self.next_batch_config_path.read_text()
        )

    # --- navigation -------------------------------------------------------
    @classmethod
    def current(cls) -> "Batch":
        """The latest batch that has an items file (0 if none exist yet)."""
        return cls(len(list(BATCH_DIR.glob("batch_*/items.jsonl"))))

    @property
    def next(self) -> "Batch":
        return Batch(self.number + 1)

    @classmethod
    def existing(cls) -> list["Batch"]:
        """Return an ordered list of batches on disk."""
        numbers = [int(d.name.split("_", 1)[1]) for d in BATCH_DIR.glob("batch_*")]
        return [cls(n) for n in sorted(numbers)]


def _read_incl(path: Path, include_text: bool = False) -> "pd.DataFrame":
    """Read document_id/incl (+ name/abstract), tolerating stubs"""
    import pandas as pd

    cols = ["document_id", "incl"] + (["name", "abstract"] if include_text else [])
    df = pd.read_csv(path)
    if not {"document_id", "incl"} <= set(df.columns):
        if not df.empty:
            raise ValueError(f"{path}: {len(df)} rows but no document_id column")
        return pd.DataFrame(columns=cols)
    if include_text and not {"name", "abstract"} <= set(df.columns):
        raise ValueError(f"{path}: {len(df)} rows but no name/abstract columns")
    return df[cols]


def collect_annotations(include_text: bool = False) -> "pd.DataFrame":
    """Collect every final annotation verdict.

    Human annotations and human resolutions of DEET annotations always count.
    Raw DEET annotations count only where the document has no human resolution,
    i.e. yolo'd (unchecked) DEET verdicts.

    With include_text=True, also carry name/abstract as exported from NACSOS
    (byte-identical to the predictor's title/text fields).
    """
    import pandas as pd

    batch_dfs = []
    for batch in Batch.existing():
        if batch.annotations.exists():
            batch_human = _read_incl(batch.annotations, include_text)
            batch_human["annotator"] = "human"
            batch_llm = _read_incl(batch.deet_resolved_annotations, include_text)
            batch_llm["annotator"] = "llm"
            if batch.deet_annotations.exists():
                batch_deet = _read_incl(batch.deet_annotations, include_text)
                batch_deet = batch_deet[
                    ~batch_deet["document_id"].isin(batch_llm["document_id"])
                ]
                batch_deet["annotator"] = "llm"
                batch_llm = pd.concat([batch_llm, batch_deet], ignore_index=True)
            batch_df = pd.concat([batch_human, batch_llm], ignore_index=True)

            batch_df["batch"] = batch.number
            batch_dfs.append(batch_df)
    return pd.concat(batch_dfs, ignore_index=True)


def collect_original_annotations() -> "pd.DataFrame":
    """Collect all original per-annotator human annotations."""
    import pandas as pd

    batch_dfs = []
    for batch in Batch.existing():
        if batch.original_annotations.exists():
            batch_df = pd.read_csv(
                batch.original_annotations,
                usecols=["document_id", "annotator", "incl"],
            )
            batch_df["batch"] = batch.number
            batch_dfs.append(batch_df)
    return pd.concat(batch_dfs, ignore_index=True)
