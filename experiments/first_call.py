import time
import ollama

start = time.time()

response = ollama.chat(
    model="llama3.2",
    options={"temperature": 0},
    messages=[
        {
            "role": "system",
            "content": (
                "Tu es l'assistant virtuel du service des relations internationales "
                "de Polytech Dijon. Réponds toujours en français, en trois phrases "
                "maximum. Commence ta première réponse en te présentant."
            ),
        },
        {"role": "user", "content": "Quelle est la date limite de candidature Erasmus à Polytech Dijon ?"},
    ],
)

duration = time.time() - start

print(response["message"]["content"])
print(f"Response time: {duration:.1f} seconds")