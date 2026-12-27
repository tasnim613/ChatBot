from sentence_transformers import SentenceTransformer

passages = [
    "Candidature sur Mobility-Online : de mi-février au 15 mai pour un départ au 1er semestre.",
    "La CVEC se paie en ligne sur le site messervices.etudiant.gouv.fr avant l'inscription.",
    "La garantie Visale peut servir de garant gratuit pour louer un logement à Dijon.",
]

questions = [
    "Quelle est la date limite pour partir au premier semestre ?",
    "What is the deadline to apply for an exchange in the first semester?",
]

mini = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
scores = mini.similarity(mini.encode(questions), mini.encode(passages))
print("MiniLM:")
print(scores)

e5 = SentenceTransformer("intfloat/multilingual-e5-small")
scores = e5.similarity(
    e5.encode(["query: " + q for q in questions]),
    e5.encode(["passage: " + p for p in passages]),
)
print("e5-small:")
print(scores)