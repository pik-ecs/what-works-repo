"""Filesystem layout shared by screening batches and taxonomy batches."""

from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar

from what_works_repo.constants import DEET_DIR


@dataclass(frozen=True)
class Layout:
    """Numbered unit of annotation work with its data and DEET project directories.

    Subclasses set `root` (parent of the data directories), `prefix` (data
    directory name stem) and `deet_prefix` (DEET project directory name stem).
    """

    number: int

    root: ClassVar[Path]
    prefix: ClassVar[str]
    deet_prefix: ClassVar[str]

    @property
    def dir(self) -> Path:
        return self.root / f"{self.prefix}_{self.number}"

    @property
    def deet_dir(self) -> Path:
        return DEET_DIR / f"{self.deet_prefix}_{self.number}"

    @property
    def deet_config(self) -> Path:
        return self.deet_dir / "project.yaml"

    @property
    def scope_ids(self) -> Path:
        return self.dir / "assignment_scope_ids.json"

    @property
    def annotations(self) -> Path:
        return self.dir / "annotations.csv"

    @property
    def original_annotations(self) -> Path:
        """Per-annotator labels, before any resolution."""
        return self.dir / "original_annotations.csv"
