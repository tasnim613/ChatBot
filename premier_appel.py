import ollama

reponse = ollama.chat(
    model="llama3.2",
    messages=[
        {"role": "user", "content": "Qu'est-ce que le programme Erasmus+ ?"},
    ],
)

print(reponse["message"]["content"])