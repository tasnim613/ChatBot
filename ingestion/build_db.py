from pathlib import Path
import json
import chromadb
from sentence_transformers import SentenceTransformer

MODEL_NAME = "intfloat/multilingual-e5-small"
DB_FOLDER = "chroma_db"
COLLECTION = "chunks"

# 1. Load the chunks
chunks = json.loads(Path("data/chunks.json").read_text(encoding="utf-8"))
print(len(chunks), "chunks loaded")

# 2. Turn each chunk into an embedding (e5 needs "passage: " in front)
model = SentenceTransformer(MODEL_NAME)
texts = ["passage: " + c["text"] for c in chunks]
embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=True)

# 3. Open the database and start from an empty collection
client = chromadb.PersistentClient(path=DB_FOLDER)
try:
    client.delete_collection(COLLECTION)
except Exception:
    pass
collection = client.create_collection(COLLECTION)

# 4. Store each chunk: id, embedding, text, labels (None is not allowed, so "")
collection.add(
    ids=[c["id"] for c in chunks],
    embeddings=embeddings.tolist(),
    documents=[c["text"] for c in chunks],
    metadatas=[{
        "source": c["source"],
        "page": c["page"],
        "url": c["url"] or "",
        "date": c["date"] or "",
        "profile": c["profile"],
        "obsolete": c["obsolete"],
    } for c in chunks],
)

print(collection.count(), "chunks stored in", DB_FOLDER)