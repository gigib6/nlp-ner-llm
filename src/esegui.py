import argparse
import json
import os
import time

from dotenv import load_dotenv
from openai import APIConnectionError, APIStatusError, OpenAI

from prompts import PROMPTS

load_dotenv()

PROVIDER = {
    "gemini": {"url": "https://generativelanguage.googleapis.com/v1beta/openai/",
               "chiave": "GEMINI_API_KEY", "pausa": 4.5},   # 15 richieste al minuto
    "groq": {"url": "https://api.groq.com/openai/v1",
             "chiave": "GROQ_API_KEY", "pausa": 3.5},       # resta sotto 8K token al minuto
}

p = argparse.ArgumentParser()
p.add_argument("--provider", required=True, choices=PROVIDER)
p.add_argument("--modello", required=True)
p.add_argument("--prompt", required=True, choices=PROMPTS)
p.add_argument("--dati", default="data/test_subset.jsonl")
p.add_argument("--n", type=int, default=500)
p.add_argument("--out", required=True)
p.add_argument("--pausa", type=float, default=None)
p.add_argument("--chiave", default=None,
               help="variabile del .env con la chiave API (predefinita: GEMINI_API_KEY o GROQ_API_KEY)")
a = p.parse_args()

cfg = PROVIDER[a.provider]
pausa = a.pausa if a.pausa is not None else cfg["pausa"]
client = OpenAI(api_key=os.environ[a.chiave or cfg["chiave"]], base_url=cfg["url"])

righe = [json.loads(r) for r in open(a.dati)][:a.n]

fatti = set()
if os.path.exists(a.out):
    fatti = {json.loads(r)["id"] for r in open(a.out)}
da_fare = [r for r in righe if r["id"] not in fatti]
print(f"{len(fatti)} già fatte, {len(da_fare)} da fare")

extra = {"extra_body": {"reasoning_effort": "low"}} if a.provider == "groq" else {}
os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)


def chiama(frase):
    """Una chiamata con tentativi ripetuti. Ritorna la risposta, o None se non riesce."""
    for tentativo in range(6):
        try:
            return client.chat.completions.create(
                model=a.modello, temperature=0,
                messages=[{"role": "system", "content": PROMPTS[a.prompt]},
                          {"role": "user", "content": frase}],
                **extra)
        except APIStatusError as e:
            if e.status_code == 429:
                attesa = 30
            elif e.status_code >= 500:
                attesa = 20 * (tentativo + 1)
            else:
                raise  # 400, 401, 404...: errore vero, inutile riprovare
            print(f"Errore {e.status_code}, riprovo tra {attesa} s: {str(e)[:400]}")
        except APIConnectionError as e:
            attesa = 20
            print(f"Errore di rete, riprovo tra {attesa} s: {str(e)[:400]}")
        time.sleep(attesa)
    return None


with open(a.out, "a") as out:
    for k, r in enumerate(da_fare, 1):
        frase = " ".join(r["tokens"])
        risposta = chiama(frase)
        if risposta is None:
            print("Stop: troppi errori o quota esaurita. Rilancia lo stesso comando più tardi.")
            break

        uso = risposta.usage
        out.write(json.dumps({
            "id": r["id"], "modello": a.modello, "prompt": a.prompt,
            "risposta_grezza": risposta.choices[0].message.content,
            "token_prompt": uso.prompt_tokens if uso else None,
            "token_risposta": uso.completion_tokens if uso else None,
        }, ensure_ascii=False) + "\n")
        out.flush()
        if k % 10 == 0:
            print(f"{k}/{len(da_fare)}")
        time.sleep(pausa)
print("Fine")