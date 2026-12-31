"""Hybrid search: combines A's search by meaning (embeddings) with a search by
keywords (BM25), then merges the two rankings (Reciprocal Rank Fusion).

Why: the e5 scores are very close to each other (often 0.83 for ranks 3 to 10),
and the evaluation showed that every wrong answer came from a missed chunk.
Keywords such as "pôle hébergement" or "insertion" are found reliably by BM25.

Same signature and same output format as ingestion.search.search().
A's files are only read (data/chunks.json), never modified.
"""
import json
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path

from ingestion.search import search as vector_search

CHUNKS_FILE = Path(__file__).resolve().parent.parent / "data" / "chunks.json"

CANDIDATES = 20        # how many chunks each method proposes before merging
RRF_K = 60             # usual constant of Reciprocal Rank Fusion
BM25_K1 = 1.5          # usual BM25 parameters
BM25_B = 0.75
STEM_LENGTH = 6        # "candidater" / "candidature" -> "candid"

STOP_WORDS = {
    # French
    "les", "des", "une", "est", "sont", "pour", "dans", "par", "sur", "avec", "que", "qui",
    "quoi", "quel", "quelle", "quels", "quelles", "comment", "combien", "quand", "pourquoi",
    "mon", "mes", "votre", "vos", "nous", "vous", "elle", "ils", "aux", "cette", "ces", "faut",
    "dois", "doit", "peut", "peux", "faire", "est-ce", "ete", "etre", "avoir", "plus", "tout",
    # English
    "the", "and", "for", "are", "how", "what", "when", "where", "which", "who", "why", "can",
    "does", "with", "from", "this", "that", "your", "you", "have", "has", "should",
}


def _tokens(text):
    """Lowercase, no accents, words of 3 letters or more, no stop words, cut to STEM_LENGTH."""
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    words = re.findall(r"[a-z0-9]+", text)
    return [w[:STEM_LENGTH] for w in words if len(w) >= 3 and w not in STOP_WORDS]


class _BM25:
    """Keyword ranking of all chunks, built once when the module is imported."""

    def __init__(self, chunks):
        self.chunks = [c for c in chunks if not c.get("obsolete")]
        self.docs = [Counter(_tokens(c["text"])) for c in self.chunks]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.average_length = sum(self.lengths) / len(self.lengths)
        frequency = Counter(word for d in self.docs for word in d)
        n = len(self.docs)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in frequency.items()}

    def rank(self, question, profile=None, limit=CANDIDATES):
        words = _tokens(question)
        scored = []
        for chunk, doc, length in zip(self.chunks, self.docs, self.lengths):
            if profile and chunk["profile"] not in (profile, "all"):
                continue
            score = 0.0
            for word in words:
                tf = doc.get(word, 0)
                if tf:
                    norm = tf + BM25_K1 * (1 - BM25_B + BM25_B * length / self.average_length)
                    score += self.idf[word] * tf * (BM25_K1 + 1) / norm
            if score > 0:
                scored.append((score, chunk))
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [chunk for _, chunk in scored[:limit]]


_bm25 = _BM25(json.loads(CHUNKS_FILE.read_text(encoding="utf-8")))


def search(question, k=4, profile=None):
    question = question.strip()
    if not question:
        return []

    by_meaning = vector_search(question, k=CANDIDATES, profile=profile)
    by_keywords = _bm25.rank(question, profile=profile)

    # Reciprocal Rank Fusion: a chunk well ranked by either method goes up.
    # The text identifies a chunk in both lists (build_db.py stores the same text).
    fused, info = {}, {}
    for rank, chunk in enumerate(by_meaning, start=1):
        fused[chunk["text"]] = fused.get(chunk["text"], 0) + 1 / (RRF_K + rank)
        info[chunk["text"]] = dict(chunk, vector_rank=rank, keyword_rank=None)
    for rank, chunk in enumerate(by_keywords, start=1):
        fused[chunk["text"]] = fused.get(chunk["text"], 0) + 1 / (RRF_K + rank)
        if chunk["text"] in info:
            info[chunk["text"]]["keyword_rank"] = rank
        else:
            info[chunk["text"]] = {
                "text": chunk["text"], "source": chunk["source"], "page": chunk["page"],
                "url": chunk.get("url") or None, "date": chunk.get("date") or None,
                "profile": chunk["profile"],
                # Not proposed by the meaning search: no similarity score
                "score": 0.0, "vector_rank": None, "keyword_rank": rank,
            }

    best = sorted(fused, key=fused.get, reverse=True)[:k]
    return [info[text] for text in best]