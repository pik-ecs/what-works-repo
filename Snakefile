import os

from snakemake.exceptions import WorkflowError

from what_works_repo.logging import logger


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


include: "rules/inout.smk"
include: "rules/taxonomy.smk"


rule all:
    """Default target: the inclusion screening loop."""
    default_target: True
    input:
        pipeline_target,
