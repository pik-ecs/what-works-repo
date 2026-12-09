"""Push a taxonomy batch's assignments to NACSOS, one assignment scope per group.

Each group's scope has a deterministic id (`TaxonomyBatch.scope_id`) and uses
the NACSOS scheme imported for the spec's vocabulary version. Every member of
the group is assigned all of the group's documents. A scope that exists is
reused and only its missing assignments are added, so an interrupted push can
be re-run. Assignments in a scope that the batch does not contain stop the
push. After a confirmation prompt the scopes are written, then their ids, in
group order, to the batch's assignment_scope_ids.json.
"""

import csv
import json
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Annotated

import typer
from rich import box
from rich.console import Group, RenderableType
from rich.panel import Panel
from rich.table import Table

from what_works_repo.confirm import confirm_or_stop, console
from what_works_repo.logging import logger
from what_works_repo.nacsos_api import call
from what_works_repo.nacsos_api.generated.api.annotations.bulk_add_assignment_api_annotations_config_scopes_bulk_add_put import (  # noqa: E501
    sync as bulk_add_assignment,
)
from what_works_repo.nacsos_api.generated.api.annotations.get_assignment_scope_api_annotations_assignments_scope_assignment_scope_id_get import (  # noqa: E501
    sync as get_assignment_scope,
)
from what_works_repo.nacsos_api.generated.api.annotations.get_assignments_for_scope_api_annotations_annotate_assignments_scope_assignment_scope_id_get import (  # noqa: E501
    sync as get_assignments_for_scope,
)
from what_works_repo.nacsos_api.generated.api.annotations.put_assignment_scope_api_annotations_assignments_scope_put import (  # noqa: E501
    sync as put_assignment_scope,
)
from what_works_repo.nacsos_api.generated.models import (
    AssignmentScopeModel,
    BulkAddPayload,
)
from what_works_repo.nacsos_api.ops import project_members
from what_works_repo.settings import settings
from what_works_repo.taxonomy_batch import TaxonomyBatch


@dataclass
class GroupScope:
    """What one group's scope needs: members, documents, and what is missing."""

    number: int
    scope_id: str
    name: str
    members: list[str]
    item_ids: list[str]
    exists: bool = False
    missing: dict[str, list[str]] = field(default_factory=dict)

    @property
    def n_missing(self) -> int:
        return sum(len(items) for items in self.missing.values())


def plan(batch: TaxonomyBatch, scheme_id: str) -> list[GroupScope]:
    """Each group's scope and the assignments it still lacks, read from NACSOS."""
    spec = batch.spec
    with batch.item_ids.open(newline="") as f:
        item_id = {row["scopus_id"]: row["item_id"] for row in csv.DictReader(f)}
    docs: dict[int, set[str]] = defaultdict(set)
    with batch.assignments.open(newline="") as f:
        for row in csv.DictReader(f):
            docs[int(row["group"])].add(item_id[row["scopus_id"]])

    users = project_members()
    unknown = sorted({m for g in spec.groups for m in g.members} - users.keys())
    if unknown:
        raise SystemExit(f"Not members of the NACSOS project: {unknown}")
    user_ids = {name: str(user.user_id) for name, user in users.items()}

    scopes = []
    for number, group in enumerate(spec.groups, start=1):
        scope = GroupScope(
            number=number,
            scope_id=batch.scope_id(number),
            name=f"Taxonomy batch {batch.number}, group {number}: "
            + ", ".join(group.members),
            members=group.members,
            item_ids=sorted(docs[number]),
        )
        existing = call(get_assignment_scope, assignment_scope_id=scope.scope_id)
        have: set[tuple[str, str]] = set()
        if existing is not None:
            if str(existing.annotation_scheme_id) != scheme_id:
                raise SystemExit(
                    f"Scope {scope.scope_id} exists with scheme "
                    f"{existing.annotation_scheme_id}, not {scheme_id}."
                )
            scope.exists = True
            have = {
                (str(a.user_id), str(a.item_id))
                for a in call(
                    get_assignments_for_scope, assignment_scope_id=scope.scope_id
                )
            }
        want = {(user_ids[m], i) for m in group.members for i in scope.item_ids}
        if extra := have - want:
            raise SystemExit(
                f"Scope {scope.name!r} holds {len(extra)} assignments that batch "
                f"{batch.number} does not contain; was the spec changed after the push?"
            )
        for member in group.members:
            todo = [i for i in scope.item_ids if (user_ids[member], i) not in have]
            if todo:
                scope.missing[user_ids[member]] = todo
        scopes.append(scope)
    return scopes


def plan_view(
    batch: TaxonomyBatch, scheme_name: str, scopes: list[GroupScope]
) -> RenderableType:
    """Header (scheme, bucket) and one table row per group scope."""
    header = Table.grid(padding=(0, 2))
    header.add_row("[bold]Scheme[/]", scheme_name)
    header.add_row("[bold]Bucket[/]", batch.spec.source.zotero_bucket)
    table = Table(box=box.SIMPLE_HEAD, pad_edge=False)
    table.add_column("Group", justify="right")
    table.add_column("Members")
    table.add_column("Documents", justify="right")
    table.add_column("Scope")
    table.add_column("To add", justify="right")
    for s in scopes:
        table.add_row(
            str(s.number),
            ", ".join(s.members),
            str(len(s.item_ids)),
            "exists" if s.exists else "new",
            str(s.n_missing),
        )
    return Group(header, table)


def push(batch_n: int, dry_run: bool = False) -> None:
    from what_works_repo.nacsos_rw.import_taxonomy import (
        find_scheme,
        taxonomy_scheme_id,
    )

    batch = TaxonomyBatch(batch_n)
    scheme_id = taxonomy_scheme_id(settings.nacsos.project_id, batch.spec.vocab_version)
    scheme = find_scheme(scheme_id)
    if scheme is None:
        raise SystemExit(
            f"NACSOS has no scheme for vocabulary {batch.spec.vocab_version}; run "
            "`uv run python src/what_works_repo/nacsos_rw/import_taxonomy.py "
            f"--version {batch.spec.vocab_version}` first."
        )
    scopes = plan(batch, scheme_id)
    view = plan_view(batch, scheme.name, scopes)
    title = f"Taxonomy batch {batch.number}: push assignments to NACSOS"
    if dry_run:
        console.print(Panel(view, title=title, title_align="left"))
        return
    n_new = sum(not s.exists for s in scopes)
    n_add = sum(s.n_missing for s in scopes)
    if n_new or n_add:
        action = f"Create {n_new} scopes with" if n_new else "Add"
        confirm_or_stop(title, view, f"{action} {n_add} assignments in NACSOS?")
    for s in scopes:
        if not s.exists:
            call(
                put_assignment_scope,
                body=AssignmentScopeModel(
                    assignment_scope_id=s.scope_id,
                    annotation_scheme_id=scheme_id,
                    name=s.name,
                    description=(
                        f"WWCS taxonomy v{batch.spec.vocab_version}, Zotero bucket "
                        f"{batch.spec.source.zotero_bucket}"
                    ),
                ),
            )
        for user_id, item_ids in s.missing.items():
            call(
                bulk_add_assignment,
                body=BulkAddPayload(
                    user_id=user_id,
                    scope_id=s.scope_id,
                    scheme_id=scheme_id,
                    item_ids=item_ids,
                ),
            )
        logger.info(f"{s.name}: {s.n_missing} assignments added.")
    batch.scope_ids.write_text(
        json.dumps([s.scope_id for s in scopes], indent=2) + "\n"
    )
    logger.info(f"Wrote {batch.scope_ids}.")


def main(
    batch_n: int,
    dry_run: Annotated[
        bool, typer.Option(help="Report the scopes and assignments; write nothing.")
    ] = False,
):
    """Push the assignments of taxonomy batch BATCH_N to NACSOS."""
    push(batch_n, dry_run=dry_run)


if __name__ == "__main__":
    typer.run(main)
