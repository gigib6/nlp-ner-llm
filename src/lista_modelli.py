import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

for nome, url, chiave in [
    ("gemini", "https://generativelanguage.googleapis.com/v1beta/openai/", "GEMINI_API_KEY"),
    ("groq", "https://api.groq.com/openai/v1", "GROQ_API_KEY"),
]:
    client = OpenAI(api_key=os.environ[chiave], base_url=url)
    print(f"--- {nome} ---")
    for m in client.models.list():
        print(m.id)