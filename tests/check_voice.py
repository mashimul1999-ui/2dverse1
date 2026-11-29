"""
Offline test of the Gemini voice path with a fake Google server that "speaks" with eSpeak and behaves like the real
Gemini 3.8 voice models:
  * the model list does not report "generateContent" for voice models (this hid them in version 3)
  * new models want the text word-for-word with the delivery in speech_metadata.style, and answer a WAV file
  * the old request format (one text with notes and "Name:" prefixes) is refused with HTTP 400
  * Google sometimes answers 403 or "content_blocked" - the studio must switch model / split the line, not give up
Run: python tests/check_voice.py   (needs espeak-ng and ffmpeg)
"""
import base64
import io
import json
import os
import subprocess
import sys
import os
os.environ["VOICE_CACHE"] = "off"  # the fake voice server must really be asked
import tempfile
import urllib.error
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
os.environ["GEMINI_API_KEY"] = "test"
os.environ["GEMINI_SWITCH_SECONDS"] = "0"
import speech_text  # noqa: E402
import voice_gemini as VG  # noqa: E402

calls: list[dict] = []
spoken: list[str] = []
state = {"403": 0, "blocked": 0}


def say(text: str) -> bytes:
    with tempfile.TemporaryDirectory() as td:
        w = Path(td) / "a.wav"
        subprocess.run(["espeak-ng", "-v", "en", "-s", "165", "-w", str(w), text], check=True)
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(w), "-f", "s16le", "-ar", "24000", "-ac", "1", "-"],
                             capture_output=True, check=True).stdout
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:  # new models answer a real WAV file (RIFF header)
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(b"\x00\x00" * 4800 + raw + b"\x00\x00" * 7200)
    return buf.getvalue()


def http_error(code: int, msg: str):
    return urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(json.dumps({"error": {"code": code, "message": msg}}).encode()))


def fake(url, payload=None, headers=None, timeout=0):
    if url.endswith("pageSize=1000"):
        return {"models": [{"name": "models/gemini-3.6-flash", "supportedGenerationMethods": ["generateContent"]},
                           {"name": "models/gemini-3.8-flash-tts", "supportedActions": ["createInteraction"]},
                           {"name": "models/gemini-3.8-flash-lite-tts", "supportedActions": ["createInteraction"]}]}
    calls.append(payload)
    part = payload["contents"][0]["parts"][0]
    if "speech_metadata" not in part or ":" in part["text"].split("\n")[0][:20] and part["text"].startswith("Say"):
        raise http_error(400, "Invalid JSON payload: turns need speech_metadata")
    if "voice" not in payload["generationConfig"]["speechConfig"].get("voiceConfig", {}):
        raise http_error(400, "Invalid JSON payload received. Unknown name \"prebuiltVoiceConfig\"")
    if state["403"] == 0:
        state["403"] += 1
        raise http_error(403, "The caller does not have permission")
    if "every single day" in part["text"].lower() and "." in part["text"].rstrip(".") and state["blocked"] < 6:
        state["blocked"] += 1
        raise http_error(400, "content_blocked: Request blocked for an unspecified policy reason.")
    spoken.append(part["text"])
    return {"candidates": [{"content": {"parts": [{"inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(say(part["text"])).decode()}}]}}]}


VG.http_json = fake
import tts_gen  # noqa: E402

lines = ["I closed the biggest deal in company history.", "Everyone in the office heard about it. Every single day, again and again.",
         "Maybe say a little less.", "Kamal, you are our new team lead.", "But the deal was mine!", "Nobody heard you listen."]
manifest = {"settings": {"language": "English"}, "cast": [{"id": "mizan", "name": "Mizan", "gender": "male", "age_group": "adult"},
                                                           {"id": "nasrin", "name": "Nasrin", "gender": "female", "age_group": "adult"}],
            "scenes": [{"scene_id": f"s{i:02d}", "speaker": ["mizan", "narrator", "nasrin"][i % 3], "dialogue": t, "emotion": "neutral",
                        "route": "flat", "characters": ["mizan"], "flat": {}} for i, t in enumerate(lines)]}
for sc in manifest["scenes"]:
    sc["speak_text"] = speech_text.clean(sc["dialogue"], "English")
tts_gen.BUNDLE = Path(tempfile.mkdtemp())
ok = tts_gen.gemini_record(manifest, "English")
good = True


def check(name, cond):
    global good
    print(("OK  " if cond else "FAIL") + " " + name)
    good = good and bool(cond)


check("Gemini voices recorded the video (voice models found although they do not list generateContent)", ok)
check("new models get the words only - no notes, no 'Name:' prefixes are read aloud",
      all(not t.startswith(("Say", "Perform")) and "DIRECTOR" not in t and not t.startswith(("Mizan:", "Nasrin:")) for t in spoken))
check("the delivery style travels as speech_metadata", all("style" in c["contents"][0]["parts"][0].get("speech_metadata", {}) for c in calls
                                                            if isinstance(c, dict) and c.get("contents") and "speech_metadata" in c["contents"][0]["parts"][0]))
check("a 403 from Google does not stop the Gemini voices", state["403"] == 1 and ok)
check("a refused line is split into sentences and still recorded", state["blocked"] >= 3 and any("Every single day" in t for t in spoken))
check("every line has its own clip of a sensible length", all(0.5 < sc["speech_seconds"] < 8 for sc in manifest["scenes"]))
check("the narrator gets a warm, soothing delivery", any("soothing" in c["contents"][0]["parts"][0].get("speech_metadata", {}).get("style", "")
                                                         for c in calls if isinstance(c, dict) and c.get("contents")))
check("Bangla numbers are spoken as words", speech_text.clean("২৫,০০,০০০ টাকা", "Bangla") == "পঁচিশ লাখ টাকা")
print("all voice checks passed" if good else "SOME VOICE CHECKS FAILED")
sys.exit(0 if good else 1)
