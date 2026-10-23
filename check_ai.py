"""
FILE: check_ai.py
PURPOSE: A quick health check for the Gemini connection. Run it whenever AI requests fail:

    docker compose exec web python check_ai.py

It shows which models your key can use, and which of them actually answer right now.
It never prints your key.
"""
import os
import time

import requests

BASE = "https://generativelanguage.googleapis.com/v1beta"
KEY = os.environ.get("GEMINI_API_KEY", "")
CURRENT = os.environ.get("GEMINI_MODEL", "")
HEADERS = {"x-goog-api-key": KEY, "Content-Type": "application/json"}
SKIP_WORDS = ("image", "tts", "live", "audio", "native", "embedding")  # not plain text models
MAX_MODELS_TO_TEST = 6


def show(text):
    print(text, flush=True)


def error_text(resp):
    try:
        return resp.json()["error"]["message"][:150]
    except Exception:
        return resp.text[:150]


if not KEY:
    show("GEMINI_API_KEY is empty. Put your key in backend/.env, then restart Docker.")
    raise SystemExit(1)

show(f"Key found ({len(KEY)} characters). Model in .env: {CURRENT or '(none)'}")

# Step 1: can we reach Google, and which models can this key use?
show("\n1) Asking Google which models your key can use ...")
start = time.time()
try:
    r = requests.get(f"{BASE}/models?pageSize=200", headers=HEADERS, timeout=30)
except requests.RequestException as e:
    show(f"   FAILED to reach Google: {e}")
    show("   -> Docker cannot reach Google. Check your internet, VPN or firewall.")
    raise SystemExit(1)

show(f"   HTTP {r.status_code} in {time.time() - start:.1f}s")
if r.status_code != 200:
    show(f"   {error_text(r)}")
    show("   -> The key is probably invalid or blocked. Create a new key in AI Studio.")
    raise SystemExit(1)

models = [
    m["name"].split("/", 1)[1]
    for m in r.json().get("models", [])
    if "generateContent" in m.get("supportedGenerationMethods", [])
]
show(f"   {len(models)} text models available to your key.")
if CURRENT and CURRENT not in models:
    show(f"   WARNING: '{CURRENT}' is NOT in that list. Your .env model name is wrong or retired.")

# Step 2: try a tiny question on the current model and on other Flash models
candidates = [CURRENT] if CURRENT else []
for name in models:
    if "flash" in name and not any(w in name for w in SKIP_WORDS) and name not in candidates:
        candidates.append(name)
candidates = candidates[:MAX_MODELS_TO_TEST]

show(f"\n2) Sending a tiny question to {len(candidates)} model(s) (30 second limit each) ...")
working = []
for name in candidates:
    start = time.time()
    try:
        resp = requests.post(
            f"{BASE}/models/{name}:generateContent",
            headers=HEADERS,
            json={"contents": [{"role": "user", "parts": [{"text": "Reply with the single word OK."}]}]},
            timeout=30,
        )
    except requests.RequestException as e:
        show(f"   {name}: no answer in 30s ({type(e).__name__})")
        continue
    seconds = time.time() - start
    if resp.status_code == 200:
        working.append((name, seconds))
        show(f"   {name}: WORKS ({seconds:.1f}s)")
    else:
        show(f"   {name}: HTTP {resp.status_code} - {error_text(resp)}")

# Summary
show("\n3) Result")
if working:
    best = min(working, key=lambda x: x[1])[0]
    show(f"   Working models: {', '.join(n for n, _ in working)}")
    show(f"   Fastest right now: {best}")
    show(f"   -> In backend/.env set:  GEMINI_MODEL={best}   then restart Docker.")
else:
    show("   No model answered. Google is overloaded, or your free quota is used up.")
    show("   -> Wait 10-15 minutes and run this again. Check usage in Google AI Studio.")