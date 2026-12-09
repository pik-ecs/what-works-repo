"""Interactive creation of a taxonomy batch spec."""

import re
import sys
from datetime import date

import typer
from InquirerPy import inquirer
from pydantic import ValidationError
from rich.console import Console

from what_works_repo.constants import BUCKET_LABELS, TAXONOMY_DIR
from what_works_repo.taxonomy_batch import (
    GroupSpec,
    SourceSpec,
    TaxonomyBatch,
    TaxonomyBatchSpec,
    write_spec,
)

console = Console()


def latest_vocab_version() -> str | None:
    """Highest version among the downloaded vocabularies in TAXONOMY_DIR."""
    versions = [
        m.group(1)
        for path in TAXONOMY_DIR.glob("vocabulary_v*.ttl")
        if (m := re.fullmatch(r"vocabulary_v(.+)\.ttl", path.name))
    ]
    if not versions:
        return None
    return max(versions, key=lambda v: [int(p) for p in v.split(".") if p.isdigit()])


def _positive_int(text: str) -> bool:
    return text.isdigit() and int(text) > 0


def project_usernames() -> dict[str, str]:
    """Username -> display label for the human members of the NACSOS project."""
    from what_works_repo.nacsos_api import call
    from what_works_repo.nacsos_api.generated.api.users.get_project_users_api_users_list_project_project_id_get import (  # noqa: E501
        sync as get_project_users,
    )
    from what_works_repo.settings import settings

    users = call(get_project_users, project_id=settings.nacsos.project_id) or []
    return {
        user.username: f"{user.username} ({user.full_name})"
        if user.full_name
        else user.username
        for user in sorted(users, key=lambda u: u.username or "")
        if user.username and user.username != settings.nacsos.deet_username
    }


def _groups(usernames: dict[str, str]) -> list[GroupSpec]:
    groups: list[GroupSpec] = []
    while True:
        members = inquirer.fuzzy(
            message=f"Group {len(groups) + 1} members:",
            long_instruction="Type to filter, TAB to mark a member, ENTER to confirm.",
            choices=[
                {"name": label, "value": name} for name, label in usernames.items()
            ],
            multiselect=True,
            validate=lambda chosen: len(chosen) > 0,
            invalid_message="Mark at least one member with TAB.",
        ).execute()
        n = inquirer.text(
            message="Documents for this group (each member annotates all of them):",
            default="20",
            validate=_positive_int,
            invalid_message="Enter a positive whole number.",
        ).execute()
        groups.append(GroupSpec(members=members, n=int(n)))
        if not inquirer.confirm(message="Add another group?", default=True).execute():
            return groups


def main(number: int | None = None) -> None:
    """Prompt for a batch's settings and write config/taxonomy_batches/batch_N.yaml."""
    batch = TaxonomyBatch(
        number if number is not None else TaxonomyBatch.current().next.number
    )
    if batch.spec_path.exists():
        console.print(
            f"[red]{batch.spec_path} exists.[/] Edit it, or pick another number."
        )
        raise typer.Exit(1)
    if not sys.stdin.isatty():
        console.print(
            f"[yellow]No terminal attached:[/] run [bold]uv run wwcs "
            f"taxonomy-batch-new {batch.number}[/] in a terminal, or write "
            f"[bold]{batch.spec_path}[/] by hand, then re-run snakemake."
        )
        raise typer.Exit(1)
    usernames = project_usernames()
    try:
        console.print(f"[bold]Taxonomy batch {batch.number}[/]")
        version = inquirer.text(
            message="Vocabulary version:",
            default=latest_vocab_version() or "",
            validate=bool,
            invalid_message="Enter a version such as 4.0.",
        ).execute()
        bucket = inquirer.select(
            message="Zotero bucket to sample from:",
            choices=list(reversed(BUCKET_LABELS)),
            default=BUCKET_LABELS[-1],
        ).execute()
        seed = inquirer.text(
            message="Random seed:",
            default=date.today().strftime("%Y%m%d"),
            validate=lambda t: t.lstrip("-").isdigit(),
            invalid_message="Enter a whole number.",
        ).execute()
        groups = _groups(usernames)
        exclude = inquirer.confirm(
            message="Exclude items assigned in earlier batches?", default=True
        ).execute()
        deet = inquirer.confirm(
            message="Validate DEET on this batch?", default=True
        ).execute()
    except KeyboardInterrupt:
        console.print("[yellow]Cancelled - nothing written.[/]")
        raise typer.Exit(130) from None

    try:
        spec = TaxonomyBatchSpec(
            vocab_version=version.strip(),
            source=SourceSpec(zotero_bucket=bucket),
            seed=int(seed),
            groups=groups,
            exclude_previous_batches=exclude,
            deet_validation=deet,
        )
    except ValidationError as err:
        console.print(f"[red]Invalid batch spec:[/]\n{err}")
        raise typer.Exit(1) from None
    console.print(f"Wrote [bold]{write_spec(batch, spec)}[/].")
