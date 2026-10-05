import json
import os
import time

from dotenv import load_dotenv
from openai import OpenAI, RateLimitError

from bio import ETICHETTE, entita_da_tag
from prompts import ZERO_SHOT

load_dotenv()

MODELLO = "gemini-3.1-flash-lite"
N = 10
PAUSA = 4.5  # secondi: 15 richieste al minuto

client = OpenAI(
    api_key=os.environ["GEMINI_API_KEY"],
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)


def chiama(frase):
    for _ in range(5):
        try:
            return client.chat.completions.create(
                model=MODELLO,
                temperature=0,
                messages=[
                    {"role": "system", "content": ZERO_SHOT},
                    {"role": "user", "content": frase},
                ],
            )
        except RateLimitError as e:
            print("429, attendo 30 secondi:", e)
            time.sleep(30)
    raise RuntimeError("Troppi errori 429: forse hai finito la quota giornaliera")


righe = [json.loads(r) for r in open("data/test_subset.jsonl")][:N]
os.makedirs("outputs", exist_ok=True)

with open("outputs/prova_zero_shot_gemini.jsonl", "w") as out:
    for r in righe:
        frase = " ".join(r["tokens"])
        tag = [ETICHETTE[t] for t in r["ner_tags"]]
        gold = [(t, ty) for t, ty, _, _ in entita_da_tag(r["tokens"], tag)]

        risposta = chiama(frase)
        testo = risposta.choices[0].message.content
        uso = risposta.usage

        out.write(json.dumps({
            "id": r["id"],
            "frase": frase,
            "gold": gold,
            "risposta_grezza": testo,
            "token_prompt": uso.prompt_tokens if uso else None,
            "token_risposta": uso.completion_tokens if uso else None,
        }, ensure_ascii=False) + "\n")

        print("FRASE:", frase)
        print("GOLD: ", gold)
        print("LLM:  ", testo)
        print("TOKEN:", uso.prompt_tokens if uso else "?",
              "+", uso.completion_tokens if uso else "?")
        print("-" * 60)
        time.sleep(PAUSA)