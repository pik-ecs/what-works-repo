from what_works_repo.constants import TAXONOMY_BATCH_CONFIG_DIR, TAXONOMY_BATCH_DIR
from what_works_repo.taxonomy_batch import TaxonomyBatch


def taxonomy_target(wildcards):
    current = TaxonomyBatch.current()
    if current.number == 0:
        current = current.next
    return str(current.scope_ids)


rule taxonomy:
    """Advance the current taxonomy annotation batch to its next stop."""
    input:
        taxonomy_target,


rule taxonomy_batch_spec:
    """Manual step: the batch wizard writes the spec."""
    output:
        f"{TAXONOMY_BATCH_CONFIG_DIR}/batch_{{n}}.yaml",
    shell:
        "uv run wwcs taxonomy-batch-new {wildcards.n}"


rule taxonomy_draw_assignments:
    """Draw each annotator's items from the batch's Zotero bucket."""
    input:
        ancient(f"{TAXONOMY_BATCH_CONFIG_DIR}/batch_{{n}}.yaml"),
    output:
        f"{TAXONOMY_BATCH_DIR}/batch_{{n}}/assignments.csv",
    shell:
        "uv run python src/what_works_repo/nacsos_rw/draw_assignments.py {wildcards.n}"


rule taxonomy_resolve_items:
    """Resolve the sampled documents to NACSOS items, prompting before any import."""
    input:
        ancient(f"{TAXONOMY_BATCH_DIR}/batch_{{n}}/assignments.csv"),
    output:
        f"{TAXONOMY_BATCH_DIR}/batch_{{n}}/item_ids.csv",
    shell:
        "uv run python src/what_works_repo/nacsos_rw/resolve_items.py {wildcards.n}"


rule taxonomy_push_assignments:
    """Create one NACSOS assignment scope per group, prompting before any write."""
    input:
        ancient(f"{TAXONOMY_BATCH_DIR}/batch_{{n}}/item_ids.csv"),
    output:
        f"{TAXONOMY_BATCH_DIR}/batch_{{n}}/assignment_scope_ids.json",
    shell:
        "uv run python src/what_works_repo/nacsos_rw/push_assignments.py {wildcards.n}"
