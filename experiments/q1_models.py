import chatbot.engine as engine

QUESTION = "Quelle est la date limite pour partir au premier semestre ?"

for model in ["ministral-3:3b", "granite4:3b", "gemma2"]:
    engine.MODEL = model
    engine.warm_up()
    result = engine.answer(QUESTION, profile="outgoing_study")
    print(f"\n===== {model} =====\n{result['answer']}")
    engine.ollama.generate(model=model, prompt="", keep_alive=0)