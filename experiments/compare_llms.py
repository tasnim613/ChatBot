import time

import chatbot.engine as engine

MODELS = ["ministral-3:3b", "granite4:3b", "gemma2"]

# (question, profile, word that a correct answer must contain)
QUESTIONS = [
    ("Quelle est la date limite pour partir au premier semestre ?", "outgoing_study", "15 mai"),
    ("Combien faut-il de ressources par mois pour le titre de séjour ?", "incoming", "877,50"),
    ("When is the deadline for exchange students?", "incoming", "May"),
]

for model in MODELS:
    engine.MODEL = model
    engine.warm_up()
    print(f"\n===== {model} =====")
    for question, profile, expected in QUESTIONS:
        start = time.time()
        result = engine.answer(question, profile=profile)
        duration = time.time() - start
        verdict = "OK" if expected.lower() in result["answer"].lower() else "CHECK"
        print(f"\n[{duration:.1f} s] [{verdict}] {question}")
        print(result["answer"])
    # Unloads the model, so that the next one has the whole GPU memory
    engine.ollama.generate(model=model, prompt="", keep_alive=0)