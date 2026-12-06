from pathlib import Path 
import json

size=1000
overlap=200 #for meaning so a sentence dont get cut off the middle  we want to mak sure the full sentence exists in one chunk
 


def split_text(text):
    if len(text) <= size:
        return [text]

    pieces = []
    current = ""

    for line in text.splitlines():
        if len(current) + len(line) > size and current:
            pieces.append(current)
            end = current[-overlap:]
            current = end[end.find("\n") + 1:]
        current += line + "\n"

    pieces.append(current)
    return pieces



chunks = []    # all chunks of all documents

for file in Path("data/cleaned").glob("*.json"):
    pages = json.loads(file.read_text(encoding="utf-8"))
    count = 0

    for p in pages:
        text = p["text"].strip()
        if len(text) < 30:          # empty or image page: skip
            continue

        title = text.splitlines()[0]    # first line = page title

        for n, piece in enumerate(split_text(text)):
            if n > 0:                    # extra pieces get the title on top
                piece = title + "\n" + piece

            chunks.append({
                "id": f"{p['source']}_p{p['page']}_{n}",
                "text": piece.strip(),
                "source": p["source"],
                "page": p["page"],
                "url": None,          # filled at the metadata step
                "date": None,
                "profile": "all",
            })
            count += 1

    print(file.name, "-", count, "chunks")

# Save all chunks in one file
Path("data/chunks_draft.json").write_text(
    json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")

sizes = [len(c["text"]) for c in chunks]
print("TOTAL:", len(chunks), "chunks")
print("Average size:", sum(sizes) // len(sizes), "characters, max:", max(sizes))