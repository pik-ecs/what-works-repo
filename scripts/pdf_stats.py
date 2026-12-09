"""Report PDF coverage of the included set: how many, from where, of how many."""

from collections import Counter

from what_works_repo.constants import PDF_DIR
from what_works_repo.zotero_export import included_ids
from what_works_repo.zotero_pdfs import load_provenance, valid_pdf

files = {p.stem for p in PDF_DIR.glob("*.pdf")}
included = included_ids()
provenance = load_provenance()
by_source: Counter = Counter()
by_api: Counter = Counter()
invalid = sum(1 for sid in files if not valid_pdf(PDF_DIR / f"{sid}.pdf"))
for sid in files:
    row = provenance.get(sid)
    if row and row["status"] == "ok":
        by_source[row["source"]] += 1
        if row["source_api"]:
            by_api[f"fer/{row['source_api'].lower()}"] += 1
    else:
        by_source["unlogged"] += 1
missing: Counter = Counter()
for sid in included - files:
    missing[(provenance.get(sid) or {}).get("status", "untried")] += 1

total, have = len(included), len(files)
print(f"{have} PDFs of {total} included items ({have / total:.0%}), {invalid} invalid")
for source, n in by_source.most_common():
    print(f"  {source:12} {n:4}  {n / total:5.0%} of items")
for api, n in by_api.most_common():
    print(f"    of which {api}: {n}")
for status, n in missing.most_common():
    print(f"  missing {status:16} {n:4}  {n / total:5.0%} of items")
