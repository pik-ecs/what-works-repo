"""Confirmation before a pipeline step writes to an external system."""

import sys

from rich.console import Console, RenderableType
from rich.panel import Panel

console = Console()


def confirm_or_stop(title: str, body: RenderableType, question: str) -> None:
    """Show the planned write in a panel and ask.

    Stops the run if the answer is no, or if no terminal is attached.
    """
    console.print(
        Panel(
            body, title=f"[bold]{title}[/]", title_align="left", border_style="yellow"
        )
    )
    if not sys.stdin.isatty():
        raise SystemExit(
            "This step needs confirmation: run `uv run snakemake taxonomy` "
            "in a terminal."
        )
    from InquirerPy import inquirer

    if not inquirer.confirm(message=question, default=False).execute():
        raise SystemExit("Declined; nothing written.")
