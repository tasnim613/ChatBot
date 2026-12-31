"""Compares A's search (meaning only) and B's hybrid search (meaning + keywords)
on the test questions: is the expected chunk among the k chunks given to the model?
No language model is called: it takes less than a minute.

Run from the project folder:  python -m experiments.compare_retrieval
"""
import json
from pathlib import Path

from chatbot.hybrid_search import search as hybrid_search
from ingestion.search import search as vector_search

K = 6
QUESTIONS = json.loads(
    (Path(__file__).resolve().parent.parent / "tests" / "test_questions.json").read_text(encoding="utf-8")
)


def rank(question, results):
    for position, chunk in enumerate(results, start=1):
        if chunk["source"] == question["expected_source"] and chunk["page"] == question["expected_page"]:
            return position
    return None


found = {"meaning": 0, "hybrid": 0}
answerable = [q for q in QUESTIONS if q["expected_source"]]
print(f"{'id':<5} {'meaning':>8} {'hybrid':>8}   question")
for q in answerable:
    by_meaning = rank(q, vector_search(q["question"], k=K, profile=q["profile"]))
    by_hybrid = rank(q, hybrid_search(q["question"], k=K, profile=q["profile"]))
    found["meaning"] += by_meaning is not None
    found["hybrid"] += by_hybrid is not None
    print(f"{q['id']:<5} {str(by_meaning or '-'):>8} {str(by_hybrid or '-'):>8}   {q['question'][:60]}")

print(f"\nExpected chunk among the {K} chunks:")
print(f"  meaning only (A): {found['meaning']}/{len(answerable)}")
print(f"  hybrid (B):       {found['hybrid']}/{len(answerable)}")