import os

from snakemake.exceptions import WorkflowError

from what_works_repo.batch import Batch
from what_works_repo.logging import logger
from what_works_repo.settings import settings
from what_works_repo.constants import (
    BATCH_DIR,
    STOPPING_CRITERIA_TRIGGERED,
    STOPPING_THRESHOLD,
    RAW_DATA,
    DEET_MEGABATCH_DIR,
    DEET_DIR,
    ZOTERO_SORT_REPORT,
)

batch = Batch.current()


def _scored_batches() -> list[Batch]:
    """Batches whose final includes are settled (human + DEET resolution done)."""
    return [
        b
        for b in Batch.existing()
        if b.annotations.exists() and b.deet_resolved_annotations.exists()
    ]


def _score_inputs(wildcards):
    b = Batch(int(wildcards.n))
    return [b.annotations, b.deet_resolved_annotations, b.items]


def pipeline_target(wildcards):
    decision = checkpoints.decide_stopping.get().output[0]
    verdict = float(open(decision).read().strip())
    bucketing = str(ZOTERO_SORT_REPORT)  # pulls each batch's scores.csv
    if verdict < STOPPING_THRESHOLD:
        return [str(decision), bucketing]
    return [str(batch.next.items), bucketing]


rule all:
    input:
        pipeline_target,


def require_manual_step(output_path, instruction):
    if os.path.exists(output_path):
        return
    banner = "!" * 72
    logger.error(
        f"\n{banner}\n  MANUAL STEP REQUIRED\n{banner}\n"
        f"  {instruction}\n"
        f"  Write the result to:\n    {output_path}\n"
        f"  then re-run snakemake to continue.\n{banner}"
    )
    raise WorkflowError(f"Manual step required: {instruction}")


rule fetch_scopus_query:
    output:
        directory(RAW_DATA),
    shell:
        f'rsync -av --progress -e "ssh -o ProxyJump={settings.ts01_username}@ts01.pik-potsdam.de" {settings.ts01_username}@se164:/data/academic-api/data/results/4/responses/*.jsonl {output}/'


rule prepare_sample_records:
    input:
        RAW_DATA,
    output:
        Batch(1).items,
    shell:
        "uv run python src/what_works_repo/nacsos_rw/sample_scopus_records.py "
        "{input} "
        f"{output} "
        f"--sample-size {settings.sample_size}"


rule setup_nacsos_project:
    """Validate that NACSOS project is configured"""
    output:
        "data/metadata/nacsos_project.txt",
    run:
        with open(output[0], "w") as f:
            f.write(f"Project ID: {settings.nacsos.project_id}\n")
            f.write(f"Import ID: {settings.nacsos.import_id}\n")


rule import_scopus_to_nacsos:
    input:
        batch.items,
    output:
        batch.imported,
    shell:
        # TODO: Should this be a new import each time?
        "uv run python src/what_works_repo/nacsos_rw/import_items_to_nacsos.py "
        "{input} {batch.number} && "
        "echo 'import successful' > {output}"


rule make_assignments:
    """Manual step: after the team creates assignment scopes in NACSOS,
    lists them and prompts to pick; writes the chosen IDs to the output."""
    input:
        ancient(batch.imported),
    output:
        batch.scope_ids,
    shell:
        "uv run python src/what_works_repo/nacsos_rw/configure_scope.py {batch.number}"


rule export_batch_annotations:
    """Check imported batch for completed annotations and write if complete, otherwise do nothing."""
    input:
        batch.scope_ids,
    output:
        batch.annotations,
    shell:
        "uv run python src/what_works_repo/nacsos_rw/export_human_annotations.py "
        "{input} "
        "{output} "


rule export_batch_original_annotations:
    """Export each annotator's original labels, before resolution, for inter-rater agreement."""
    input:
        batch.scope_ids,
    output:
        batch.original_annotations,
    shell:
        "uv run python src/what_works_repo/nacsos_rw/export_original_human_annotations.py "
        "{input} "
        "{output} "


rule create_deet_subproject:
    """Create a deet project that uses annotations as gold standard data"""
    input:
        ancient(batch.annotations),
    output:
        batch.deet_config,
    shell:
        "uv run python src/what_works_repo/deet_orchestration/create_deet_subproject.py "
        "{input} "
        "{output} "


rule configure_deet_annotation:
    """Manual step: User completes DEET work, writes preferred run ID."""
    input:
        ancient(batch.deet_config),
    output:
        batch.deet_annotation_config,
    shell:
        "uv run src/what_works_repo/deet_orchestration/deet_annotation_configuration.py {batch.number}"


rule annotate_with_deet_and_assign_checks:
    """Use finalised deet config to annotate remaining batch documents. Assign predicted positives to human."""
    input:
        batch.deet_config,
        batch.deet_annotation_config,
        batch.items,
    output:
        batch.deet_resolution_scope,
        batch.deet_annotations,
    shell:
        "uv run python src/what_works_repo/deet_orchestration/annotate_with_deet.py "
        "{batch.number} "


rule export_batch_resolved_deet_annotations:
    """Make sure all deet predicted positives have been checked by a human, and export all annotations, preferring human decisions to deet."""
    input:
        batch.deet_resolution_scope,
    output:
        batch.deet_resolved_annotations,
    shell:
        "uv run python src/what_works_repo/nacsos_rw/export_deet_annotation_resolutions.py "
        "{input} "
        "{output} "


# The score is the predicate probability; zotero_sort_buckets files the items
# into decade subcollections from these files. Wildcarded over all resolved
# batches, so past batches backfill automatically.
rule score_batch_included:
    """Decision-model relevance score for the final includes of one batch."""
    input:
        _score_inputs,
    output:
        f"{BATCH_DIR}/batch_{{n}}/scores.csv",
    shell:
        "uv run python src/what_works_repo/deet_orchestration/score_included.py {wildcards.n}"


def _sort_inputs(wildcards):
    return [b.scores for b in _scored_batches()]


rule zotero_sort_buckets:
    """File every scored item into its Zotero decade subcollection."""
    input:
        _sort_inputs,
    output:
        ZOTERO_SORT_REPORT,
    shell:
        "uv run python src/what_works_repo/zotero_buckets.py"


checkpoint decide_stopping:
    input:
        batch.deet_resolved_annotations,
    output:
        batch.stopping_decision,
    shell:
        "uv run python src/what_works_repo/classify/stopping_criteria.py {batch.number} "


rule configure_next_batch:
    """Generate a config for the next batch."""
    input:
        batch.deet_annotations,
        batch.deet_resolved_annotations,
    output:
        batch.next_batch_config_path,
    shell:
        "uv run python src/what_works_repo/classify/configure_next_batch.py {batch.number}"


rule train_prioritisation_model:
    """Combine human-only, and human+deet resolutions to train a model."""
    input:
        batch.next_batch_config_path,
    output:
        batch.model,
    shell:
        "uv run python src/what_works_repo/classify/train.py {batch.number} && "
        "uv run python src/what_works_repo/classify/train.py {batch.number} --select"


rule predict:
    """Use predicted model to make predictions for all remaining documents."""
    input:
        batch.model,
    output:
        batch.next.items,
    shell:
        "uv run python src/what_works_repo/classify/predict.py {batch.number}"


rule create_deet_megabatch:
    """Concatenate batch annotations into megabatch gold data with deet project."""
    input:
        annotations=[
            Batch(n).annotations
            for n in range(
                settings.deet_eval.megabatch_start,
                settings.deet_eval.megabatch_end + 1,
            )
        ],
    output:
        gold=DEET_MEGABATCH_DIR / "annotations.csv",
        deet_config=DEET_DIR / "megabatch" / "project.yaml",
    shell:
        "uv run python src/what_works_repo/deet_orchestration/collect_megabatch.py && "
        "uv run python src/what_works_repo/deet_orchestration/create_deet_subproject.py "
        "{output.gold} {output.deet_config}"
