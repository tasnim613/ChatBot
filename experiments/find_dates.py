from pathlib import Path
import pdfplumber
import re

for file in sorted(Path("data/raw").glob("*.pdf")):
    with pdfplumber.open(file) as doc:
        created = doc.metadata.get("CreationDate", "")
        # The date stored inside the PDF, like "D:20261001143000+02'00'"
        first_page = doc.pages[0].extract_text() or ""
        # The text of the first page, where a year is often written

    years = sorted(set(re.findall(r"20[12]\d", file.name + " " + first_page)))
    # Every year from 2010 to 2029 seen in the name or on the first page

    print(file.stem, "| created:", created[2:6] + "-" + created[6:8] + "-" + created[8:10], "| years seen:", years)
    # created[2:6] = the year, [6:8] = the month, [8:10] = the day