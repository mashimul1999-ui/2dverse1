"""
Tests each free AI service you added as a secret with one tiny question and prints a clear table
(also on the workflow's Summary page). Run it from the Actions tab: "Check my AI keys".
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from writer import OPENAI_LIKE, Writer  # noqa: E402

rows = []
w = Writer()
if not w.available:
    rows.append(("-", "no AI key found", "Add GEMINI_API_KEY (free) - see docs/AI_KEYS.md"))
if w.key:
    groups = w.gemini_groups()
    for gname in ("flash", "lite"):
        for m in groups.get(gname, []):
            try:
                w.gemini_once(m, "Answer with one word.", "Say OK.", False, False, 50)
                rows.append((f"Gemini {gname}", m, "WORKS"))
            except Exception as e:
                msg = e.read().decode(errors="ignore")[:160] if hasattr(e, "read") else str(e)[:160]
                rows.append((f"Gemini {gname}", m, "FAILED: " + msg.replace("|", "/").replace("\n", " ")))
elif os.environ.get("GEMINI_API_KEY") is not None:
    rows.append(("Gemini", "-", "not set"))
if w.key:  # the voices: every voice model is tried with a short Bangla line, and the exact answer is shown
    import voice_gemini as VG  # noqa: E402
    gv = VG.GeminiVoice(w.key, "Bangla")
    gv.switch = 0
    if gv.list_models():
        Path("build").mkdir(exist_ok=True)
        for gname in ("flash", "lite"):
            for m in gv.models.get(gname, []):
                out = Path("build") / f"voice_test_{m}.wav"
                n = len(gv.errors)
                res = gv._try(m, "আসসালামু আলাইকুম। আজ আমরা একটা ছোট্ট গল্প শুনব।", "Algieba", VG.NARRATOR_STYLE, out)
                err = (gv.errors[n:] or ["no answer"])[-1].replace("|", "/").replace("\n", " ")[:220]
                rows.append((f"Gemini voices ({gname})", m, f"WORKS (format {gv.variant.get(m)}) - listen: voice_test_{m}.wav in the run's files"
                             if res == "" else "FAILED: " + err))
    else:
        rows.append(("Gemini voices", "-", "FAILED: " + (gv.fatal or (gv.errors or ["no voice models for this key"])[-1])[:220]))
# v5: the other voice engines (each is tried only if Gemini TTS cannot voice a whole video)
try:
    import voice_engines as VE
    line = "আসসালামু আলাইকুম। আজ আমরা একটা ছোট্ট গল্প শুনব।"
    for eng in VE.chain("auto", "Bangla", os.environ.get("GEMINI_API_KEY", "")):
        ok, why = eng.ready()
        if not ok:
            rows.append((f"Voices: {eng.name}", "-", f"not set (optional): {why}"))
            continue
        voice = {"gemini_live": "Algieba"}.get(eng.name) or eng.voices([], {}).get("narrator", "")
        out = Path("build") / f"voice_test_{eng.name}.wav"
        good = eng.record(line, voice, "warm, calm storyteller", out)
        rows.append((f"Voices: {eng.name}", ", ".join(getattr(eng, "models", [])[:2]) or voice,
                     f"WORKS - listen: voice_test_{eng.name}.wav" if good else "FAILED: " + (eng.fatal or (eng.errors or ["no answer"])[-1])[:220].replace("|", "/")))
except Exception as e:  # noqa: BLE001
    rows.append(("Voices (extra engines)", "-", f"check failed: {str(e)[:150]}"))
for name, secret, base, prefs, defaults in OPENAI_LIKE:
    if not os.environ.get(secret):
        rows.append((name, "-", "not set (optional)"))
        continue
    n = len(w.attempts)
    out = w.openai_like(name, secret, base, prefs, defaults, "Answer with one word.", "Say OK.", False, 50)
    last = w.attempts[-1]["msg"][:160] if len(w.attempts) > n else "no answer"
    rows.append((name, ", ".join(w.listed.get(name, [])[:2]) or "-", "WORKS" if out else "FAILED: " + last))
table = "| Service | Models | Result |\n|---|---|---|\n" + "\n".join(f"| {a} | {b} | {c} |" for a, b, c in rows)
print(table)
if os.environ.get("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
        f.write("## Your AI keys\n\n" + table + "\n\nAt least one WORKS line is needed for AI-written videos. "
                "Gemini is the best; Groq is a great free backup.\n")
if not any(r[2] == "WORKS" for r in rows):
    print("::error::No AI service works yet - see docs/AI_KEYS.md")
    sys.exit(1)
