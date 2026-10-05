import argparse
import json
import os
import time

from dotenv import load_dotenv
from openai import OpenAI, RateLimitError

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
a = p.parse_args()

cfg = PROVIDER[a.provider]
client = OpenAI(api_key=os.environ[cfg["chiave"]], base_url=cfg["url"])

righe = [json.loads(r) for r in open(a.dati)][:a.n]

fatti = set()
if os.path.exists(a.out):
    fatti = {json.loads(r)["id"] for r in open(a.out)}
da_fare = [r for r in righe if r["id"] not in fatti]
print(f"{len(fatti)} già fatte, {len(da_fare)} da fare")

extra = {"extra_body": {"reasoning_effort": "low"}} if a.provider == "groq" else {}
os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)

with open(a.out, "a") as out:
    for k, r in enumerate(da_fare, 1):
        frase = " ".join(r["tokens"])
        risposta = None
        for tentativo in range(3):
            try:
                risposta = client.chat.completions.create(
                    model=a.modello, temperature=0,
                    messages=[{"role": "system", "content": PROMPTS[a.prompt]},
                              {"role": "user", "content": frase}],
                    **extra)
                break
            except RateLimitError as e:
                print("429, attendo 30 secondi:", str(e)[:200])
                time.sleep(30)
        if risposta is None:
            print("Stop: quota esaurita o troppi errori. Rilancia lo stesso comando più tardi.")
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
        time.sleep(cfg["pausa"])
print("Fine")