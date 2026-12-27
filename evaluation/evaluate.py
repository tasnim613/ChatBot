import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from ingestion.search import search
# The 2 lines above let this file find your search() in the ingestion folder.

questions = json.loads(Path("tests/test_questions.json").read_text(encoding="utf-8"))

found_at = []      # for each answerable question: the position of the right answer (or None)

for q in questions:
    results = search(q["question"], k=4, profile=q["profile"])

    # Off-topic question: just show the best score
    if q["expected_source"] is None:
        print(q["id"], "OFF-TOPIC | best score:", results[0]["score"], "|", results[0]["source"])
        continue

    # Find the position of the expected source + page in the results (1, 2, 3, 4)
    position = None
    for i, r in enumerate(results, start=1):
        if r["source"] == q["expected_source"] and r["page"] == q["expected_page"]:
            position = i
            break

    found_at.append(position)
    print(q["id"], "| position:", position, "| first result:", results[0]["source"], "p.", results[0]["page"])

# recall@k = share of questions whose right answer is in the top k
n = len(found_at)
for k in [1, 3, 4]:
    hits = sum(1 for p in found_at if p is not None and p <= k)
    print(f"recall@{k}: {hits}/{n} = {hits / n:.0%}")