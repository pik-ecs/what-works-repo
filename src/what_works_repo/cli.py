"""Single console entry point: `wwcs <subcommand>`.

Reporting commands call the module functions directly; NACSOS/DEET-touching
commands can be added below with the try/import guard ic1 uses, so `wwcs
figures` stays runnable without the nacsos extra.
"""

from pathlib import Path
from typing import Annotated

import typer

from what_works_repo.constants import FIGURES_DIR, ZOTERO_DIR
from what_works_repo.reporting import plots

app = typer.Typer(help="Reporting and docs-figure commands.")


@app.callback()
def main() -> None:
    """Keep Typer in group mode while there is a single command."""


@app.command()
def figures(
    min_shared: int = 25,
    output_dir: Annotated[
        Path, typer.Option(help="Where to write the SVGs.")
    ] = FIGURES_DIR,
    exclude_batches: Annotated[
        list[str] | None,
        typer.Option(
            "-x",
            "--exclude-batches",
            help="Batch numbers to drop, comma-separated. Repeatable.",
        ),
    ] = None,
) -> None:
    """Build every docs figure."""
    exclude = [
        int(tok) for opt in exclude_batches or [] for tok in opt.split(",") if tok
    ]
    plots.annotation_progress(output_dir / "progress.svg", exclude=exclude)
    plots.render_irr(min_shared=min_shared, output_dir=output_dir, exclude=exclude)


@app.command()
def zotero_export(
    output: Annotated[
        Path,
        typer.Option("-o", "--output", help="Where to write the RIS file."),
    ] = ZOTERO_DIR / "included.ris",
    refresh: Annotated[
        bool,
        typer.Option(
            help="Force a re-fetch of the cached scopus_id -> NACSOS item_id table."
        ),
    ] = False,
) -> None:
    """Export the locally-included items as RIS for a shared Zotero library.

    Each record keeps its NACSOS ID in the Extra field, so imported items can be
    mapped back to NACSOS records and to their PDF attachments later.
    """
    from what_works_repo.zotero_export import run

    records, with_id = run(output, refresh=refresh)
    typer.echo(
        f"Wrote {records} records ({with_id} with a NACSOS ID in Extra) to {output}"
    )


def _report(counts: dict, title: str = "PDF harvest report") -> None:
    lines = "\n".join(
        f"  {key.replace('_', ' ')}: {value}"
        for key, value in sorted(counts.items())
        if value
    )
    typer.echo(f"{title}:\n{lines}")


@app.command()
def zotero_import(
    dry_run: Annotated[
        bool, typer.Option(help="List the delta; write nothing to Zotero.")
    ] = False,
) -> None:
    """Create Zotero items for included items the keymap says are missing.

    The machine-side import: builds items straight from batch metadata (no
    RIS file), into the zotero.collection_key collection, with the same
    Extra-field IDs. Run zotero-fetch-pdfs afterwards to refresh the keymap.
    """
    from what_works_repo.zotero_import import run
    from what_works_repo.zotero_pdfs import client_from_settings

    _report(run(client_from_settings(), dry_run=dry_run))


@app.command()
def zotero_fetch_pdfs(
    dry_run: Annotated[
        bool, typer.Option(help="Report what would be downloaded; write nothing.")
    ] = False,
    force: Annotated[
        bool, typer.Option(help="Redownload even where a valid local PDF exists.")
    ] = False,
) -> None:
    """Write the Scopus-ID keymap and download Zotero's PDFs into data/pdfs/.

    Join key is the Scopus ID in each item's Extra field, put there by
    `wwcs zotero-export`. After a real run: dvc add data/pdfs, commit the
    pointer, dvc push.
    """
    from what_works_repo.zotero_export import included_ids
    from what_works_repo.zotero_pdfs import (
        client_from_settings,
        load_provenance,
        pull_pdfs,
        save_provenance,
    )

    provenance = {} if dry_run else load_provenance()
    counts = pull_pdfs(
        client_from_settings(), included_ids(), provenance, dry_run=dry_run, force=force
    )
    if not dry_run:
        save_provenance(provenance)
    _report(counts)


@app.command()
def zotero_sort(
    dry_run: Annotated[
        bool, typer.Option(help="Report bucket moves; write nothing to Zotero.")
    ] = False,
    batches: Annotated[
        str,
        typer.Option(
            "--batches", help="Comma-separated batch numbers to include (default all)."
        ),
    ] = "",
) -> None:
    """File scored items into decade subcollections of the Zotero collection.

    Scores come from each batch's scores.csv (score_batch_included rule);
    membership is recomputed every run, so re-scores self-heal.
    """
    from collections import Counter

    from what_works_repo.zotero_buckets import collect_scores, run_sort
    from what_works_repo.zotero_pdfs import client_from_settings

    counts: Counter = Counter()
    picked = {int(tok) for tok in batches.split(",") if tok.strip()} or None
    for row in run_sort(
        client_from_settings(), collect_scores(picked), dry_run=dry_run
    ):
        counts[row[3]] += 1
    _report(dict(counts), title="Zotero bucket sort report")


@app.command()
def pdf_gap_fill(
    dry_run: Annotated[
        bool, typer.Option(help="Count gap categories; run no fer, write nothing.")
    ] = False,
    limit: Annotated[
        int | None, typer.Option(help="Fetch at most this many DOIs (smoke test).")
    ] = None,
    retry_failed: Annotated[
        bool, typer.Option(help="Retry items previously logged as not_found.")
    ] = False,
) -> None:
    """Fetch missing PDFs with fer and attach them in Zotero.

    Items are those included locally without a valid data/pdfs PDF. Results
    and failures land in data/pdfs/pdf_provenance.csv, which doubles as the
    resume ledger; re-running only touches what is still missing.
    """
    from what_works_repo.fer_harvest import run_gap_fill

    _report(run_gap_fill(dry_run=dry_run, limit=limit, retry_failed=retry_failed))


@app.command()
def taxonomy_batch_new(
    number: Annotated[
        int | None, typer.Argument(help="Batch number (default: next free).")
    ] = None,
) -> None:
    """Create a taxonomy batch spec in config/taxonomy_batches/ with a prompt wizard."""
    from what_works_repo.taxonomy_batch_wizard import main as wizard

    wizard(number)
