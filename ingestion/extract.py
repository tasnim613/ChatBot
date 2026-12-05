from pathlib import Path
import pdfplumber
import json                        # saves the text in .json files

Path("data/extracted").mkdir(exist_ok=True)      # output folder

for file in Path("data/raw").glob("*.pdf"):
    pages = []                                    # the pages of THIS pdf
    with pdfplumber.open(file) as doc:
        for number, page in enumerate(doc.pages, start=1):
            text = page.extract_text() or ""      # "" if the page has no text
            pages.append({
                "source": file.stem,              # file name without .pdf
                "page": number,
                "text": text,
                "needs_ocr": len(text.strip()) < 50,
            })

    output = Path("data/extracted") / f"{file.stem}.json"
    output.write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding="utf-8")

    ocr_pages = [p["page"] for p in pages if p["needs_ocr"]]
    print(file.name, len(pages), "pages, OCR needed:", ocr_pages or "none")