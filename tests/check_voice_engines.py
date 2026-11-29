"""
Offline checks for the v5 voice engines: a fake Gemini Live server (websocket) that speaks the line, one that answers
something else (must be refused), the recording cache, and the engine order.
Run: python tests/check_voice_engines.py
"""
import base64
import json
import math
import struct
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import voice_engines as VE  # noqa: E402
from websockets.sync.server import serve  # noqa: E402

fails = 0


def check(ok, what):
    global fails
    print(("OK   " if ok else "FAIL ") + what)
    fails += 0 if ok else 1


MODE = {"wrong": False}


def pcm(seconds=1.2, rate=24000):
    return b"".join(struct.pack("<h", int(8000 * math.sin(i / rate * 2 * math.pi * 220))) for i in range(int(seconds * rate)))


def handler(ws):
    setup = json.loads(ws.recv())
    assert setup["setup"]["generationConfig"]["responseModalities"] == ["AUDIO"]
    ws.send(json.dumps({"setupComplete": {}}))
    msg = json.loads(ws.recv())
    line = msg["clientContent"]["turns"][0]["parts"][0]["text"].split("\n", 1)[1]
    said = "Sure! Here is a fun fact about cats." if MODE["wrong"] else line
    data = base64.b64encode(pcm()).decode()
    ws.send(json.dumps({"serverContent": {"modelTurn": {"parts": [{"inlineData": {"mimeType": "audio/pcm;rate=24000", "data": data}}]}}}))
    ws.send(json.dumps({"serverContent": {"outputTranscription": {"text": said}}}))
    ws.send(json.dumps({"serverContent": {"turnComplete": True}}))


server = serve(handler, "127.0.0.1", 8765)
threading.Thread(target=server.serve_forever, daemon=True).start()

out = ROOT / "build" / "check_voice_engines"
out.mkdir(parents=True, exist_ok=True)
VE.CACHE = out / "cache"
live = VE.GeminiLive("English", "fake-key")
live.WS = "ws://127.0.0.1:8765"
live.models = ["gemini-3.8-live"]
ok = live.record("One sip of my magic drink, and your problems disappear!", "Algieba", "slow, hypnotic", out / "a.wav")
check(ok and (out / "a.wav").stat().st_size > 20000, "Gemini Live: a line comes back as a wav file")
MODE["wrong"] = True
ok2 = live.record("Doubt is poison. Only faith makes you rich!", "Algieba", "booming", out / "b.wav")
check(not ok2 and any("instead of the line" in e for e in live.errors), "Gemini Live: an answer that is not the line is refused")
MODE["wrong"] = False
calls = []
VE.cached("x", "v", "s", "hello world", out / "c1.wav", lambda t, v, s, w: calls.append(1) or (w.write_bytes(b"0" * 5000) or True))
VE.cached("x", "v", "s", "hello world", out / "c2.wav", lambda t, v, s, w: calls.append(1) or (w.write_bytes(b"0" * 5000) or True))
check(len(calls) == 1 and (out / "c2.wav").exists(), "a line recorded once is reused from the cache")
names = [e.name for e in VE.chain("auto", "Bangla", "k")]
check(names == ["gemini_live", "elevenlabs", "sarvam", "local"], f"engine order after Gemini TTS: {names}")
check(VE.ElevenLabs("Bangla").ready()[0] is False and VE.Sarvam("Bangla").ready()[0] is False, "engines without a key are skipped politely")
server.shutdown()
print("all good" if not fails else f"{fails} problem(s)")
sys.exit(1 if fails else 0)
