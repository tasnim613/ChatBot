"""Fake search, used until student A delivers ingestion/search.py.

Same signature and same output format as the real search (see ALIGNMENT.md),
but it compares keywords instead of using embeddings.
"""

import json
import re
import unicodedata
from pathlib import Path

CHUNKS_FILE = Path(__file__).resolve().parent.parent / "data" / "fake_chunks.json"

# Frequent words that carry no meaning, ignored when comparing (French and English)
STOP_WORDS = {
    "les", "des", "une", "pour", "par", "sur", "dans", "avec", "est", "sont",
    "que", "qui", "quoi", "quel", "quelle", "quels", "quelles", "comment",
    "combien", "nous", "vous", "ils", "elle", "mon", "mes", "cette", "ces",
    "pas", "plus", "son", "ses", "leur", "leurs", "faut", "dois", "peut",
    "the", "for", "are", "what", "how", "does", "can", "and", "you", "with",
}


def normalize(text):
    """Lowercase and remove accents, so that 'Échange' and 'echange' match."""
    text = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in text if unicodedata.category(c) != "Mn")


def keywords(text):
    """Set of meaningful words of a text (3 letters or more, no stop words)."""
    words = re.findall(r"[a-z0-9]+", normalize(text))
    return {w for w in words if len(w) > 2 and w not in STOP_WORDS}


def load_chunks():
    with open(CHUNKS_FILE, encoding="utf-8") as f:
        return json.load(f)


def search(question, k=4, profile=None):
    """Return at most k chunks, each with a score from 0 to 1, best first.

    If a profile is given, only chunks of that profile and chunks marked
    'all' are kept. Returns an empty list if nothing matches.
    """
    question_words = keywords(question)
    if not question_words:
        return []

    results = []
    for chunk in load_chunks():
        if profile is not None and chunk["profile"] not in (profile, "all"):
            continue
        chunk_words = keywords(chunk["text"] + " " + chunk["source"])
        common = question_words & chunk_words
        score = len(common) / len(question_words)
        if score > 0:
            results.append({**chunk, "score": round(score, 2)})

    results.sort(key=lambda chunk: chunk["score"], reverse=True)
    return results[:k]


if __name__ == "__main__":
    tests = [
        ("Quelle est la date limite pour partir au premier semestre ?", "outgoing_study"),
        ("Combien faut-il de ressources par mois pour le titre de séjour ?", "incoming"),
        ("When is the deadline for exchange students?", None),
        ("Donne-moi une recette de pizza", None),
    ]
    for question, profile in tests:
        print(f"\nQUESTION : {question}  (profile={profile})")
        results = search(question, k=3, profile=profile)
        if not results:
            print("  -> aucun passage trouvé (liste vide)")
        for chunk in results:
            print(f"  {chunk['score']:.2f} | {chunk['source']} | {chunk['date']} | {chunk['text'][:70]}...")