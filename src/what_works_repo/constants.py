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
