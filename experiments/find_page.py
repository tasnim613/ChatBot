import json
from pathlib import Path

chunks = json.loads(Path("data/chunks.json").read_text(encoding="utf-8"))

word = input("keyword: cvec").lower()

for c in chunks:
    if word in c["text"].lower():
        print(c["source"], "| page", c["page"], "|", c["text"][:90].replace("\n", " "))