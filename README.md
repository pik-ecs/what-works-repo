# what-works-repo

Active-learning screening pipeline: sample → import to NACSOS → human annotation
→ DEET auto-annotation → resolve → stopping criterion.
The stages, and the files they read and write, are described in `docs/workflow.md`.

## Quick start
```bash
uv sync
uv run nacsos-login       # store your personal NACSOS API token (first run per token lifetime)
uv run snakemake inout    # screening: runs until a manual step is needed, then stops
uv run snakemake taxonomy # taxonomy annotation batches, in the same way
```

## Data (DVC)
The contents of `data/` live in DVC, not git. Each top-level subdirectory has
its own pointer file in git, so the subdirectories can be pulled separately:

```bash
uv run dvc pull                       # everything, ~21 GB
uv run dvc pull data/processed.dvc    # the annotated batches only
```

The remote is SSH on ts01 (PIK network). The committed `.dvc/config` names one
Pik account as the SSH user; set your own (written to `.dvc/config.local`,
which is gitignored):

```bash
dvc remote modify ts01 user <pik-username> --local
```

After adding or replacing data files, run `uv run dvc add data/<subdir>`,
commit the changed `.dvc` pointer, and run `uv run dvc push`.

## Full texts (Zotero + fer)
Included items are exported to Zotero as RIS (`wwcs zotero-export`); each record's
Extra field carries its Scopus ID, which is how library items, `data/pdfs/` files
(named by Scopus ID) and the batch data join together.

```bash
# once: a Zotero API key with library editing permission
fnox set ZOTERO_API_KEY

uv run wwcs zotero-fetch-pdfs   # keymap + PDFs Zotero already has -> data/pdfs/
uv run wwcs pdf-gap-fill        # the rest via fer (Crossref/Unpaywall), attached back in Zotero
uv run dvc add data/pdfs && uv run dvc push
```

`data/pdfs/pdf_provenance.csv` records every fetch and failure and doubles as the
resume ledger: re-running only touches items still missing a PDF (`--retry-failed`
reopens failures). All commands take `--dry-run`; `pdf-gap-fill --limit 5` is a
smoke test. Items included since the last sync are missing from Zotero:
`uv run wwcs zotero-import` creates them (same Extra-field IDs, into the configured
collection), then re-run the two harvest commands.

## Relevance buckets (DEET decisions + Zotero subcollections)
Each batch's final includes are scored by one bool predicate
(`deet_projects/corpus_scoring/scoring_prompt.md`) answered by gpt-6-luna
through DEET's decisions endpoint; the answer's probability ×100 is the score.
The `score_batch_included` rule writes `batch_N/scores.csv` (resumable; smoke
test with `uv run python src/what_works_repo/deet_orchestration/score_included.py N --limit 5`),
then `zotero_sort_buckets` files the items into decade subcollections
(`0-10` ... `90-100`) under the configured collection.
Preview the moves with `uv run wwcs zotero-sort --dry-run`.

## Running the pipeline
The annotation team annotates batches in NACSOS, 
and this repo is used to process each batch according to the pipeline.

A cycle is two `uv run snakemake` runs with the human steps
below in between. Every stop prints its instructions and exits with an error;
complete the step and re-run.

1. When the team reports the current batch annotated, run `uv run snakemake`. It
   prompts you to pick the batch's assignment scopes, exports the finished annotations, and asks
   which DEET run to use - the wizard expects someone to have run and
   finalised a DEET experiment over the batch's gold data. DEET labels the
   rest of the records and puts its predicted positives into a NACSOS review
   scope; the pipeline waits until humans have checked them. It then evaluates
   the stopping criterion and, if screening should continue, trains the
   prioritisation model and writes the next batch.
2. Run snakemake again. The new batch is imported into NACSOS, and the run
   stops once it is up. Tell the team the batch is uploaded: they create assignment
   scopes, and annotate.
3. When the team reports that batch annotated, the cycle comes round again.
   Once the stopping criterion is met, step 1 finishes without a new batch and
   screening is complete.

## Prompt development in deet


See the deet [documentation](https://destiny-evidence.github.io/data-extraction-evaluation-toolkit/development/)
for more information on how to use deet.

Each batch is a deet project (listed under `deet_projects`).
There is also a "megabatch" containing all records from all batches. 

To develop prompts in a batch, change into the directory, e.g.
```sh
cd deet_projects/batch_1
```

You will need to add a `.env` file into that batch, containing the azure api key.

Before you start working on prompts, you will need to add some documents to the 
prompt development set:

```sh
deet experiments splits
```

Then, after editing your prompts in `prompts/prompt_definitions.csv`, you can run 

```sh
deet experiments evaluate --config-path default_extraction_config.yaml # (or any config file)
```
