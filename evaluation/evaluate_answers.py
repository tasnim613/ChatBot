"""Asks every test question to the chatbot and writes the results to a CSV file,
with an empty "grade" column to fill in by hand.

Run from the project folder:  python -m evaluation.evaluate_answers
"""
import csv
import json
import statistics
import time
from datetime import datetime
from pathlib import Path

import chatbot.engine as engine
from chatbot.security import _numbers

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS_FILE = ROOT / "tests" / "test_questions.json"
RESULTS_FOLDER = ROOT / "evaluation" / "results"

# Grades to write by hand in the "grade" column:
#   correct      right answer, right source
#   partial      right but incomplete, or right with a wrong detail
#   wrong        wrong answer shown to the student
#   refusal_ok   "not found" / refusal, and it was the right thing to do
#   refusal_bad  "not found" / refusal, but the answer was in the documents
GRADES = "correct / partial / wrong / refusal_ok / refusal_bad"

COLUMNS = [
    "id", "set", "profile", "question", "expected_answer", "expected_source", "expected_page",
    "retrieved", "rank", "answer", "sources", "blocked", "numbers_match", "seconds",
    "grade", "comment",
]

REFUSALS = (set(engine.NO_ANSWER.values()) | set(engine.CLARIFY.values())
            | set(engine.OFF_TOPIC.values()) | set(engine.SUSPICIOUS.values()))


def rank_of_expected(question, retrieved):
    """Position (1, 2, ...) of the expected source and page among the retrieved chunks, or None."""
    for rank, chunk in enumerate(retrieved, start=1):
        if chunk["source"] == question["expected_source"] and chunk["page"] == question["expected_page"]:
            return rank
    return None


def numbers_match(expected_answer, answer):
    """Help for the grading only: do the numbers of the expected answer appear in the answer?"""
    if not expected_answer:
        return ""
    expected = _numbers(expected_answer)
    if not expected:
        return "no number"
    return "yes" if expected <= _numbers(answer) else "no"


def main():
    questions = json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))
    RESULTS_FOLDER.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    output = RESULTS_FOLDER / f"{stamp}_{engine.MODEL.replace(':', '-')}.csv"

    engine.warm_up()
    rows, durations = [], []
    for question in questions:
        print(f"\n[{question['id']}] {question['question']}")
        start = time.time()
        result = engine.answer(question["question"], profile=question["profile"])
        seconds = round(time.time() - start, 1)
        durations.append(seconds)

        off_topic = question["expected_source"] is None
        rank = None if off_topic else rank_of_expected(question, result["retrieved"])
        rows.append({
            "id": question["id"],
            "set": question.get("set", ""),
            "profile": question["profile"] or "",
            "question": question["question"],
            "expected_answer": question["expected_answer"] or "(off-topic: refusal expected)",
            "expected_source": question["expected_source"] or "",
            "expected_page": question["expected_page"] if question["expected_page"] is not None else "",
            "retrieved": "n/a" if off_topic else ("yes" if rank else "no"),
            "rank": rank or "",
            "answer": result["answer"],
            "sources": " | ".join(f"{s['source']} ({s['date']})" for s in result["sources"]),
            "blocked": result["blocked"] or "",
            "numbers_match": numbers_match(question["expected_answer"], result["answer"]),
            "seconds": seconds,
            "grade": "",
            "comment": "",
        })
        print(f"  -> {seconds} s | blocked: {result['blocked']} | expected chunk rank: {rank}")

    # utf-8-sig and ";" so that Excel (French settings) opens the file correctly
    with output.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS, delimiter=";")
        writer.writeheader()
        writer.writerows(rows)

    answerable = [r for r in rows if r["retrieved"] != "n/a"]
    found = sum(r["retrieved"] == "yes" for r in answerable)
    refused = sum(r["answer"] in REFUSALS for r in rows)
    off_topic_refused = sum(r["answer"] in REFUSALS for r in rows if r["retrieved"] == "n/a")
    print("\n===== Summary =====")
    print(f"Model: {engine.MODEL} | {len(rows)} questions")
    print(f"Expected chunk retrieved (k=6): {found}/{len(answerable)}")
    print(f"Refusals or clarifications: {refused}/{len(rows)} "
          f"(off-topic questions refused: {off_topic_refused}/{len(rows) - len(answerable)})")
    print(f"Time per question: median {statistics.median(durations):.1f} s, max {max(durations):.1f} s")
    print(f"\nResults written to {output}")
    print(f"Open it in Excel and fill in the 'grade' column: {GRADES}")


if __name__ == "__main__":
    main()