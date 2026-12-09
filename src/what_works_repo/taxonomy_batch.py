"""Taxonomy annotation batches: the committed batch spec and its file layout."""

import re
import uuid
from dataclasses import dataclass
from pathlib import Path

import yaml
from pydantic import BaseModel, Field, model_validator

from what_works_repo.constants import (
    BUCKET_LABELS,
    TAXONOMY_BATCH_CONFIG_DIR,
    TAXONOMY_BATCH_DIR,
    TAXONOMY_ID_NAMESPACE,
)
from what_works_repo.layout import Layout


class SourceSpec(BaseModel):
    zotero_bucket: str = Field(
        description="Decade subcollection of zotero.collection_key to sample from."
    )

    @model_validator(mode="after")
    def _known_bucket(self) -> "SourceSpec":
        if self.zotero_bucket not in BUCKET_LABELS:
            raise ValueError(
                f"zotero_bucket must be one of {BUCKET_LABELS}, "
                f"got {self.zotero_bucket!r}"
            )
        return self


class GroupSpec(BaseModel):
    """Annotators who each annotate the same `n` documents."""

    members: list[str] = Field(min_length=1, description="NACSOS usernames.")
    n: int = Field(gt=0, description="Documents assigned to the group.")

    @model_validator(mode="after")
    def _distinct_members(self) -> "GroupSpec":
        if len(set(self.members)) != len(self.members):
            raise ValueError(f"group lists a member twice: {self.members}")
        return self


class TaxonomyBatchSpec(BaseModel):
    vocab_version: str
    source: SourceSpec
    seed: int
    groups: list[GroupSpec] = Field(min_length=1)
    exclude_previous_batches: bool = True
    deet_validation: bool = True


@dataclass(frozen=True)
class TaxonomyBatch(Layout):
    """Filesystem layout for one taxonomy annotation batch."""

    root = TAXONOMY_BATCH_DIR
    prefix = "batch"
    deet_prefix = "taxonomy_batch"

    @property
    def spec_path(self) -> Path:
        return TAXONOMY_BATCH_CONFIG_DIR / f"batch_{self.number}.yaml"

    @property
    def spec(self) -> TaxonomyBatchSpec:
        return TaxonomyBatchSpec.model_validate(
            yaml.safe_load(self.spec_path.read_text())
        )

    @property
    def assignments(self) -> Path:
        """Drawn assignments: group, annotator, scopus_id, zotero_key."""
        return self.dir / "assignments.csv"

    @property
    def item_ids(self) -> Path:
        """NACSOS item id of each sampled document: scopus_id, item_id, matched_by."""
        return self.dir / "item_ids.csv"

    def scope_id(self, group: int) -> str:
        """Deterministic NACSOS assignment scope id of one annotator group."""
        from what_works_repo.settings import settings

        name = (
            f"{settings.nacsos.project_id}/taxonomy_batch/{self.number}/group/{group}"
        )
        return str(uuid.uuid5(TAXONOMY_ID_NAMESPACE, name))

    @classmethod
    def existing(cls) -> list["TaxonomyBatch"]:
        """Taxonomy batches that have a spec file, in order."""
        numbers = [
            int(m.group(1))
            for path in TAXONOMY_BATCH_CONFIG_DIR.glob("batch_*.yaml")
            if (m := re.fullmatch(r"batch_(\d+)\.yaml", path.name))
        ]
        return [cls(n) for n in sorted(numbers)]

    @classmethod
    def current(cls) -> "TaxonomyBatch":
        """The latest batch that has a spec (0 if none exist yet)."""
        existing = cls.existing()
        return existing[-1] if existing else cls(0)

    @property
    def next(self) -> "TaxonomyBatch":
        return TaxonomyBatch(self.number + 1)


def write_spec(batch: TaxonomyBatch, spec: TaxonomyBatchSpec) -> Path:
    """Write the spec as YAML, refusing to overwrite an existing batch."""
    if batch.spec_path.exists():
        raise FileExistsError(batch.spec_path)
    batch.spec_path.parent.mkdir(parents=True, exist_ok=True)
    batch.spec_path.write_text(
        yaml.safe_dump(spec.model_dump(mode="json"), sort_keys=False),
        encoding="utf-8",
    )
    return batch.spec_path
