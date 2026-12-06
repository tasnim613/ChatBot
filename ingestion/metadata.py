from pathlib import Path
import json
import csv
import re

# --- Settings ---
# Texts known to be outdated: chunks containing them will be flagged.
OUTDATED = ["615 €", "615€"]
# The only profiles B's code understands.
PROFILES = {"incoming", "outgoing_study", "outgoing_internship", "all"}

# --- Load the chunks made by chunk.py ---
chunks = json.loads(Path("data/chunks_draft.json").read_text(encoding="utf-8"))
info_file = Path("data/sources_info.csv")


# --- 1. First run: create the table you fill by hand, then stop ---
# A computer can't guess a document's date, audience or link,
# so we prepare one row per document for you to fill.
# It's only created if it doesn't exist, so your work is never erased.
if not info_file.exists():
    sources = sorted({c["source"] for c in chunks})
    with open(info_file, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["source", "date", "profile", "url", "keep"])
        for s in sources:
            w.writerow([s, "", "", "", "yes"])
    print("Created", info_file, "with", len(sources), "documents. Fill it in, then run again.")
    raise SystemExit


# --- 2. Read your table, so each document's info can be found by its name ---
with open(info_file, encoding="utf-8-sig") as f:
    info = {row["source"]: row for row in csv.DictReader(f, delimiter=";")}


# --- 3. Label every chunk with its document's info ---
# Excluded documents are left out, mistakes in the table are collected,
# and chunks with outdated information are flagged so search() can skip them.
final = []
problems = set()

for c in chunks:
    row = info.get(c["source"])
    if row is None:
        problems.add("not in sources_info.csv: " + c["source"])
        continue
    if row["keep"].strip().lower() != "yes":
        continue
    if row["profile"] not in PROFILES:
        problems.add("wrong profile for " + c["source"] + ": '" + row["profile"] + "'")
        continue
    if row["date"] and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["date"]):
        problems.add("date not YYYY-MM-DD for " + c["source"] + ": '" + row["date"] + "'")

    c["date"] = row["date"] or None
    c["profile"] = row["profile"]
    c["url"] = row["url"] or None
    c["obsolete"] = any(old in c["text"] for old in OUTDATED)
    final.append(c)


# --- 4. Save the final chunks for B, and report what happened ---
Path("data/chunks.json").write_text(
    json.dumps(final, ensure_ascii=False, indent=2), encoding="utf-8")

print(len(final), "chunks saved in data/chunks.json")
print(sum(c["obsolete"] for c in final), "marked obsolete")
for p in sorted(problems):
    print("PROBLEM:", p)