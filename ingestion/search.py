from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

MODEL_NAME = "intfloat/multilingual-e5-small"
DB_FOLDER = Path(__file__).resolve().parent.parent / "chroma_db"
COLLECTION = "chunks"


model = SentenceTransformer(MODEL_NAME)
collection = chromadb.PersistentClient(path=str(DB_FOLDER)).get_collection(COLLECTION)


def search(question, k=4, profile=None):
    question = question.strip()
    if not question:
        return []

    query = model.encode(["query: " + question], normalize_embeddings=True).tolist()

    
    if profile:
        where = {"$and": [{"obsolete": False}, {"profile": {"$in": [profile, "all"]}}]}
    else:
        where = {"obsolete": False}

  
    results = collection.query(query_embeddings=query, n_results=k, where=where)


    chunks = []
    for text, meta, distance in zip(results["documents"][0],
                                    results["metadatas"][0],
                                    results["distances"][0]):
        score = max(0.0, min(1.0, 1 - distance / 2))
        chunks.append({
            "text": text,
            "source": meta["source"],
            "page": meta["page"],
            "url": meta["url"] or None,
            "date": meta["date"] or None,
            "profile": meta["profile"],
            "score": round(score, 2),
        })
    return chunks


if __name__ == "__main__":
    tests = [
        ("Quelle est la date limite pour partir au premier semestre ?", "outgoing_study"),
        ("How do I pay my housing deposit?", "incoming"),
        ("Comment payer la CVEC ?", None),
    ]
    for question, profile in tests:
        print("\nQUESTION:", question, "| profile:", profile)
        for c in search(question, k=3, profile=profile):
            print(" ", c["score"], "|", c["source"], "p.", c["page"], "|", c["text"][:70].replace("\n", " "))