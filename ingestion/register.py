from pathlib import Path
import pdfplumber              #gives a doc that we can acces via lisying its pages
import csv                     #is a plain-text table where each line is a row and a separator (;)
import hashlib                 #hashage so we can detect any fowl play and change
#file bytes  ──sha256──▶  64-character fingerprint

rows=[]
for file in Path("data/raw").glob("*.pdf") :
    with pdfplumber.open(file) as doc :
        print(file.name,len(doc.pages))    #lists the pages number  /len gives as the number of list
        with open(file, "rb") as b:
            fingerprint = hashlib.sha256(b.read()).hexdigest()
            rows.append({"file": file.name, "nb_pages": len(doc.pages), "publication_date": "", "origin" : "", "reliability": "","sha256": fingerprint})
        
        
with open("data/sources_register.csv", "w", newline="", encoding="utf-8-sig") as f: #write the table in register.csv
    w = csv.DictWriter(f, fieldnames=["file", "nb_pages", "publication_date", "origin" , "reliability" ,"sha256" ], delimiter=";")
    w.writeheader()
    w.writerows(rows)

print(len(rows), "PDF saved in data/sources_register.csv")


#why add origin and reliability ?    who published and can we trust it  >> security and quality control