import uuid
from pathlib import Path

BATCH_DIR = Path("data/processed/batches")
DEET_DIR = Path("deet_projects")

STOPPING_CRITERIA_TRIGGERED = Path("data/metadata/stopping_criteria_met.txt")
RAW_DATA = "data/raw/scopus/"
DEET_SCOPE_SENTINEL = "NONE"

PREDICTION_DIR = Path("data/predictions/")
DEET_RUN_SKIP = "Skip deet annotation for this batch"

FIGURES_DIR = Path("docs/figures")
TABLES_DIR = Path("docs/tables")

DEET_MEGABATCH_DIR = Path("data/processed/megabatch")
ZOTERO_DIR = Path("data/processed/zotero")

# PDFs keyed by Scopus ID, plus the Zotero join state; one DVC unit (data/pdfs.dvc)
PDF_DIR = Path("data/pdfs")
ZOTERO_KEYMAP = PDF_DIR / "zotero_item_keys.csv"
PDF_PROVENANCE = PDF_DIR / "pdf_provenance.csv"
ZOTERO_CRAWL_STATE = PDF_DIR / "zotero_crawl_state.json"

STOPPING_THRESHOLD = 0.05

# Corpus relevance scoring: one bool predicate whose decision probability
# (0-100) sorts each final include into a Zotero decade subcollection.
CORPUS_SCORING_DIR = DEET_DIR / "corpus_scoring"
SCORING_PROMPT = CORPUS_SCORING_DIR / "scoring_prompt.md"
SCORING_CONFIG = CORPUS_SCORING_DIR / "default_extraction_config.yaml"
ZOTERO_SORT_REPORT = Path("data/processed/zotero_bucket_sort.csv")
BUCKET_LABELS = [f"{lo}-{lo + 10}" for lo in range(0, 100, 10)]

# Taxonomy annotation batches: specs are git-tracked in TAXONOMY_BATCH_CONFIG_DIR,
# outputs are in TAXONOMY_BATCH_DIR.
TAXONOMY_BATCH_CONFIG_DIR = Path("config/taxonomy_batches")
TAXONOMY_BATCH_DIR = Path("data/processed/taxonomy_batches")

# WWCS taxonomy published at vocab.evidence-repository.org, imported as a NACSOS
# annotation scheme (see nacsos_rw/import_taxonomy.py). Downloaded vocabularies and the
# concept-to-label mappings are git-tracked in TAXONOMY_DIR, one pair per version.
TAXONOMY_DIR = Path("config/taxonomy")
VOCAB_BASE_URL = "https://vocab.evidence-repository.org/published"
VOCAB_PROJECT_ID = "019fcc08-6ca7-7491-b0fd-216703e72cd7"
VOCAB_LATEST = "latest"
# Fixed namespace for deriving NACSOS scheme and taxonomy assignment scope ids;
# changing it orphans the imported schemes and pushed scopes.
TAXONOMY_ID_NAMESPACE = uuid.UUID("6077ca8d-f9ea-5d4e-b263-f2fff2818796")
