from pathlib import Path
import json
import re                              # finds text patterns
from collections import Counter        # counts how often each line appears

Path("data/cleaned").mkdir(exist_ok=True)

for file in Path("data/extracted").glob("*.json"):
    pages = json.loads(file.read_text(encoding="utf-8"))

    # 1. Find the lines repeated on many pages (headers, footers, logos)
    counter = Counter()
    for p in pages:
        lines = {line.strip() for line in p["text"].splitlines() if line.strip()}
        counter.update(lines)
    threshold = max(3, len(pages) // 2)
    repeated = {line for line, n in counter.items() if n >= threshold}

    # 2. Clean each page
    for p in pages:
        kept = []
        for line in p["text"].splitlines():
            line = line.strip()
            if not line or line in repeated:
                continue                           # empty line or header/footer
            if re.fullmatch(r"\d{1,3}", line):
                continue                           # page number alone
            kept.append(line)
        text = "\n".join(kept)
        text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)                  # glue cut words
        text = re.sub(r"^[•▪●◦]\s*", "- ", text, flags=re.MULTILINE)   # same bullets
        text = re.sub(r"[ \t]+", " ", text)                           # extra spaces
        p["text"] = text

    output = Path("data/cleaned") / file.name
    output.write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding="utf-8")
    print(file.name, "-", len(repeated), "repeated lines removed")