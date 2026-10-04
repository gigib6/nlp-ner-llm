import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

gemini = OpenAI(
    api_key=os.environ["GEMINI_API_KEY"],
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
groq = OpenAI(
    api_key=os.environ["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1",
)

frase = "Mario Draghi ha parlato ieri a Bologna all'Università."
prompt = f"Estrai le entità (PER, LOC, ORG) dalla frase e rispondi solo in JSON.\n\nFrase: {frase}"

for nome, client, modello in [
    ("gemini", gemini, "gemini-3.8-flash"),
    ("groq", groq, "openai/gpt-oss-120b"),
]:
    r = client.chat.completions.create(
        model=modello,
        messages=[{"role": "user", "content": prompt}],
    )
    print(f"--- {nome}: {modello} ---")
    print(r.choices[0].message.content)