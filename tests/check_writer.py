"""
Offline test of the AI model switching with fake Gemini servers (no internet needed):
  * a busy Flash model -> the studio waits 3 s and switches to another Flash model
  * every Flash model fails 10 times -> it switches to Flash-Lite
  * a bad / incomplete answer is rejected, the reason is sent back, and the next model fixes it
  * a model that does not exist for the key is skipped at once
Run: python tests/check_writer.py
"""
import json
import os
import sys
import urllib.error
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import writer as Wm  # noqa: E402

PLAN = json.loads((ROOT / "tests" / "fixtures" / "law4_screenplay.json").read_text(encoding="utf-8"))
ok = True


def check(name, cond):
    global ok
    print(("OK  " if cond else "FAIL") + " " + name)
    ok = ok and bool(cond)


def http_error(code, body):
    return urllib.error.HTTPError("u", code, "x", {}, BytesIO(body.encode()))


MODELS = [{"name": f"models/{n}", "supportedGenerationMethods": ["generateContent"]} for n in
          ("gemini-3.6-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-2.5-pro", "gemini-3.6-flash-tts", "gemma-4-27b-it",
           "gemini-2.0-flash-gone", "gemini-4-hydrogen", "gemini-4-argon")]


def make(behave):
    calls = []

    def http_json(url, payload=None, headers=None, timeout=0):
        if url.endswith("pageSize=1000"):
            return {"models": MODELS}
        model = url.split("/models/")[1].split(":")[0]
        calls.append((model, payload["contents"][0]["parts"][0]["text"]))
        return behave(model, len(calls))
    return http_json, calls


def run(behave):
    os.environ["GEMINI_API_KEY"] = "x"
    for k in ("GROQ_API_KEY", "OPENROUTER_API_KEY", "CEREBRAS_API_KEY", "MISTRAL_API_KEY", "GEMINI_MODEL"):
        os.environ.pop(k, None)
    fn, calls = make(behave)
    Wm.http_json = fn
    w = Wm.Writer()
    sleeps = []
    w.sleep = sleeps.append
    validate = lambda o: True if isinstance(o, dict) and len(o.get("beats", [])) >= 10 else "only a few beats - write all of them"
    out = w.ask("system", "user", schema=True, validate=validate)
    return w, out, calls, sleeps


answer = {"candidates": [{"content": {"parts": [{"text": json.dumps(PLAN)}]}}]}

# 1. the first Flash model is busy -> 3 s later another Flash model answers
def busy_first(model, n):
    if n == 1:
        raise http_error(503, '{"error": {"message": "The model is overloaded"}}')
    return answer
w, out, calls, sleeps = run(busy_first)
check("only Flash models are tried first (no Pro, TTS, Gemma or Lite)", all(m in ("gemini-3.6-flash", "gemini-3.5-flash", "gemini-2.0-flash-gone", "gemini-4-hydrogen") for m, _ in calls))
check("busy model -> waits 3 s -> switches to another Flash model", out and sleeps == [3.0] and calls[0][0] != calls[1][0])

# 2. every Flash model fails 10 times -> Flash-Lite
def flash_down(model, n):
    if "lite" not in model:
        raise http_error(500, '{"error": {"message": "internal"}}')
    return answer
w, out, calls, sleeps = run(flash_down)
flash_calls = [m for m, _ in calls if "lite" not in m]
check("each Flash model is tried 10 times, shuffled (Gemini 4 Hydrogen counts as Flash, Argon never)", out and len(flash_calls) == 40
      and "gemini-4-hydrogen" in flash_calls and "gemini-4-argon" not in flash_calls)
check("then Flash-Lite writes the script", calls[-1][0] == "gemini-3.5-flash-lite" and w.used[-1] == "Gemini gemini-3.5-flash-lite")

# 3. an incomplete answer is rejected and the reason is sent back
def short_first(model, n):
    if n == 1:
        return {"candidates": [{"content": {"parts": [{"text": json.dumps(dict(PLAN, beats=PLAN["beats"][:3]))}]}}]}
    return answer
w, out, calls, sleeps = run(short_first)
check("an incomplete script is rejected and the next try is told why", out and "REJECTED" in calls[1][1] and "few beats" in calls[1][1])

# 4. a model that doesn't exist for this key is skipped at once
def gone(model, n):
    if model == "gemini-2.0-flash-gone":
        raise http_error(404, '{"error": {"message": "not found"}}')
    if n < 4:
        raise http_error(429, '{"error": {"message": "per minute"}}')
    return answer
w, out, calls, sleeps = run(gone)
check("a model that does not exist is skipped after one try", out and sum(1 for m, _ in calls if m == "gemini-2.0-flash-gone") <= 1)

# 5. no key -> clear message
os.environ.pop("GEMINI_API_KEY")
w = Wm.Writer()
check("no key -> clear message", w.ask("s", "u", schema=True) is None and "NO AI KEY" in w.explain())

print("all writer checks passed" if ok else "SOME WRITER CHECKS FAILED")
sys.exit(0 if ok else 1)
