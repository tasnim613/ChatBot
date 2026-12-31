from ingestion.search import search

QUESTION = "Quelle est la date limite pour partir au premier semestre ?"

for rank, chunk in enumerate(search(QUESTION, k=10, profile="outgoing_study"), start=1):
    start = chunk["text"][:60].replace("\n", " ")
    print(f"{rank}. {chunk['score']} | {chunk['source']} p.{chunk['page']} | {start}")