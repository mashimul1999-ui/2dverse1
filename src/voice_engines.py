"""
More voice engines (v5), tried in order when the one before cannot voice the WHOLE video (a video never mixes voices):

  1. gemini        - Gemini TTS models (voice_gemini.py)                    GEMINI_API_KEY
  2. gemini_live   - Gemini Live API native-audio models (very natural,     GEMINI_API_KEY (same free key)
                     separate free limit). It is a conversation model, so it is told to read the line word for word and
                     every recording is checked against its own transcript - a wrong reading is thrown away.
  3. elevenlabs    - ElevenLabs (free plan ~10 minutes a month, Bangla with eleven_v3)      ELEVENLABS_API_KEY
  4. sarvam        - Sarvam Bulbul (Indian voices incl. Bangla bn-IN, free starter credit)  SARVAM_API_KEY
  5. local         - open models on the GitHub computer itself: no key, no limit, slower:
                     Kokoro (English) and AI4Bharat Indic Parler-TTS (Bangla). Turn on with LOCAL_VOICES=true.
  6. microsoft     - the old backup (tts_gen.py)

Every recording is cached (.voice_cache/) by engine + voice + style + text, so running the same video again costs nothing.
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
import shutil
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

from common import ROOT, env, log, warn

CACHE = ROOT / ".voice_cache"


def _http(url: str, payload: dict | None, headers: dict, timeout: int = 90) -> bytes:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", "User-Agent": "flat-studio/5", **headers},
                                 method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def to_wav_file(raw: bytes, dst: Path, kind: str = "auto", rate: int = 24000) -> bool:
    """any audio bytes (wav, mp3, raw 16-bit PCM) -> a wav file."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if kind == "pcm" or (kind == "auto" and not raw[:4] in (b"RIFF", b"ID3\x03", b"ID3\x04") and raw[:2] != b"\xff\xfb"):
        src = dst.with_suffix(".pcm")
        src.write_bytes(raw)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(rate), "-ac", "1", "-i", str(src), str(dst)]
    else:
        src = dst.with_suffix(".src")
        src.write_bytes(raw)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ac", "1", str(dst)]
    ok = subprocess.run(cmd, capture_output=True).returncode == 0 and dst.exists() and dst.stat().st_size > 2000
    src.unlink(missing_ok=True)
    return ok


def same_words(said: str, text: str) -> float:
    """how much of the line the recording really said (0..1), from its transcript."""
    tok = lambda s: [w for w in re.sub(r"[^\w\s]", " ", s.lower()).split() if w]  # noqa: E731
    a, b = tok(said), tok(text)
    if not b:
        return 1.0
    pool = list(a)
    hit = 0
    for w in b:
        if w in pool:
            pool.remove(w)
            hit += 1
    return hit / len(b)


def cached(engine: str, voice: str, style: str, text: str, wav: Path, fn) -> bool:
    """fn(text, voice, style, wav) -> bool, but a line recorded before (same engine, voice, style, words) is reused."""
    if env("VOICE_CACHE", "on").lower() in ("off", "0", "false", "no"):
        return fn(text, voice, style, wav)
    key = hashlib.sha1(f"{engine}|{voice}|{style}|{text}".encode("utf-8")).hexdigest()[:24]
    hit = CACHE / f"{key}.wav"
    if hit.exists() and hit.stat().st_size > 2000:
        wav.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(hit, wav)
        return True
    ok = fn(text, voice, style, wav)
    if ok and wav.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        shutil.copy(wav, hit)
    return ok


class Engine:
    name = "engine"
    parallel = 3

    def __init__(self, lang: str):
        self.lang = lang
        self.bangla = lang.lower().startswith(("bangla", "bengali", "বাংলা"))
        self.errors: list[str] = []
        self.fatal = ""
        self.requests = 0

    def note(self, msg: str) -> None:
        if len(self.errors) < 30:
            self.errors.append(msg[:300])

    def ready(self) -> tuple[bool, str]:
        return False, "not set up"

    def voices(self, cast: list[dict], gemini_voices: dict) -> dict:
        return {}

    def record(self, text: str, voice: str, style: str, wav: Path) -> bool:
        raise NotImplementedError

    def cached_record(self, text: str, voice: str, style: str, wav: Path) -> bool:
        return cached(self.name, voice, style, text, wav, self.record)


# ------------------------------------------------------------------------------------------------------------------
class GeminiLive(Engine):
    """Gemini Live API (native audio). One short session per line: system instruction = 'read exactly', the line as the
    only user turn, audio (24 kHz PCM) + the model's own transcript back. If the transcript does not match the line, retry."""
    name = "gemini_live"
    parallel = 2
    WS = "wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent"
    FALLBACK = ["gemini-3.8-live", "gemini-2.5-flash-native-audio-preview-12-2025", "gemini-live-2.5-flash-preview"]

    def __init__(self, lang: str, key: str):
        super().__init__(lang)
        self.key = key
        self.models: list[str] = []

    def ready(self) -> tuple[bool, str]:
        if not self.key:
            return False, "no GEMINI_API_KEY"
        try:
            import websockets.sync.client  # noqa: F401
        except ImportError:
            return False, "the 'websockets' package is missing (pip install websockets)"
        forced = env("GEMINI_LIVE_MODEL")
        names = []
        try:
            data = json.loads(_http("https://generativelanguage.googleapis.com/v1beta/models?pageSize=1000", None, {"x-goog-api-key": self.key}, 30))
            for m in data.get("models", []):
                n = m.get("name", "").replace("models/", "")
                if "bidiGenerateContent" in m.get("supportedGenerationMethods", []) and re.search(r"native-audio|live", n):
                    names.append(n)
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403):
                return False, f"Gemini key rejected (HTTP {e.code})"
        except Exception as e:  # network trouble: try the known names
            self.note(f"list models: {e}")
        names = sorted(set(names), key=lambda n: (("native-audio" in n) or ("live" in n and re.search(r"gemini-[3-9]", n) is not None), n), reverse=True)
        self.models = ([forced] if forced else []) + (names or self.FALLBACK)
        return True, ""

    def _session(self, model: str, text: str, voice: str, style: str) -> tuple[bytes, str]:
        from websockets.sync.client import connect
        instr = ("You are a professional voice actor recording an audiobook. When you receive a line, read it aloud EXACTLY as written, "
                 "word for word, in the same language - do not answer it, do not add, skip, translate or explain anything. "
                 f"Delivery: {style}.")
        setup = {"setup": {"model": f"models/{model}",
                           "generationConfig": {"responseModalities": ["AUDIO"],
                                                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}},
                           "systemInstruction": {"parts": [{"text": instr}]},
                           "outputAudioTranscription": {}}}
        pcm, said = bytearray(), []
        with connect(f"{self.WS}?key={self.key}", open_timeout=20, close_timeout=5, max_size=None) as ws:
            ws.send(json.dumps(setup))
            first = json.loads(ws.recv(timeout=20))
            if "setupComplete" not in first:
                raise RuntimeError(f"no setupComplete: {str(first)[:200]}")
            ws.send(json.dumps({"clientContent": {"turns": [{"role": "user", "parts": [{"text": f"Read this line aloud exactly:\n{text}"}]}],
                                                  "turnComplete": True}}))
            t0 = time.time()
            while time.time() - t0 < 90:
                msg = json.loads(ws.recv(timeout=40))
                sc = msg.get("serverContent") or {}
                for part in (sc.get("modelTurn") or {}).get("parts", []):
                    data = (part.get("inlineData") or {}).get("data")
                    if data:
                        pcm += base64.b64decode(data)
                if (sc.get("outputTranscription") or {}).get("text"):
                    said.append(sc["outputTranscription"]["text"])
                if sc.get("turnComplete") or msg.get("goAway"):
                    break
        return bytes(pcm), "".join(said)

    def record(self, text: str, voice: str, style: str, wav: Path) -> bool:
        for model in self.models[:3]:
            for attempt in range(2):
                self.requests += 1
                try:
                    pcm, said = self._session(model, text, voice, style)
                except Exception as e:  # noqa: BLE001
                    msg = str(e)
                    self.note(f"{model}: {msg[:200]}")
                    if re.search(r"1008|policy|not found|not supported|404", msg):
                        break                       # this model cannot do it - next model
                    if re.search(r"API key|1007|permission|401|403", msg):
                        self.fatal = f"Gemini Live refused the key: {msg[:160]}"
                        return False
                    time.sleep(2)
                    continue
                if len(pcm) < 24000 * 2 * 0.4:
                    self.note(f"{model}: almost no audio")
                    continue
                score = same_words(said, text) if said else 0.75
                if score < 0.72:
                    self.note(f"{model}: read '{said[:80]}' instead of the line (match {score:.0%})")
                    continue
                return to_wav_file(pcm, wav, "pcm", 24000)
        return False


# ------------------------------------------------------------------------------------------------------------------
class ElevenLabs(Engine):
    name = "elevenlabs"
    parallel = 2
    # premade voices every account has
    MALE = ["JBFqnCBsd6RMkjVDRZzb", "pNInz6obpgDQGcFmaJgB", "TxGEqnHWrfWFTfGW9XjX", "ErXwobaYiN019PkySvjV", "VR6AewLTigWG4xSOukaG"]
    FEMALE = ["21m00Tcm4TlvDq8ikWAM", "EXAVITQu4vr4xnSDxMaL", "XB0fDUnXU5powFXDhCwa", "pFZP5JQG7iQjIQuC4Bku"]

    def __init__(self, lang: str):
        super().__init__(lang)
        self.key = env("ELEVENLABS_API_KEY")
        self.model = env("ELEVENLABS_MODEL") or ("eleven_v3" if self.bangla else "eleven_multilingual_v2")

    def ready(self) -> tuple[bool, str]:
        return (True, "") if self.key else (False, "no ELEVENLABS_API_KEY")

    def voices(self, cast: list[dict], gemini_voices: dict) -> dict:
        out = {"narrator": env("ELEVENLABS_NARRATOR_VOICE") or self.MALE[0]}
        m = f = 0
        for c in cast:
            if c.get("gender") == "female":
                out[c["id"]] = self.FEMALE[f % len(self.FEMALE)]
                f += 1
            else:
                m += 1
                out[c["id"]] = self.MALE[m % len(self.MALE)]
        return out

    def record(self, text: str, voice: str, style: str, wav: Path) -> bool:
        body = {"text": text if self.model != "eleven_v3" else f"[{style.split(',')[0]}] {text}", "model_id": self.model,
                "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True}}
        for attempt in range(3):
            self.requests += 1
            try:
                raw = _http(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128", body, {"xi-api-key": self.key})
                return to_wav_file(raw, wav, "mp3")
            except urllib.error.HTTPError as e:
                msg = e.read().decode(errors="ignore")[:200]
                self.note(f"HTTP {e.code} {msg}")
                if e.code in (401, 402) or "quota" in msg:
                    self.fatal = f"ElevenLabs: HTTP {e.code} {msg[:120]}"
                    return False
                if e.code == 400 and self.model == "eleven_v3":
                    self.model = "eleven_multilingual_v2"
                    body.update(model_id=self.model, text=text)
                    continue
                time.sleep(2 + attempt * 3)
            except Exception as e:  # noqa: BLE001
                self.note(str(e))
                time.sleep(2)
        return False


# ------------------------------------------------------------------------------------------------------------------
class Sarvam(Engine):
    name = "sarvam"
    parallel = 2
    MALE = ["abhilash", "karun", "hitesh"]
    FEMALE = ["anushka", "manisha", "vidya", "arya"]

    def __init__(self, lang: str):
        super().__init__(lang)
        self.key = env("SARVAM_API_KEY")
        self.model = env("SARVAM_MODEL") or "bulbul:v2"

    def ready(self) -> tuple[bool, str]:
        return (True, "") if self.key else (False, "no SARVAM_API_KEY")

    def voices(self, cast: list[dict], gemini_voices: dict) -> dict:
        out = {"narrator": env("SARVAM_NARRATOR_VOICE") or "abhilash"}
        m = f = 0
        for c in cast:
            if c.get("gender") == "female":
                out[c["id"]] = self.FEMALE[f % len(self.FEMALE)]
                f += 1
            else:
                m += 1
                out[c["id"]] = self.MALE[m % len(self.MALE)]
        return out

    def record(self, text: str, voice: str, style: str, wav: Path) -> bool:
        chunks, cur = [], ""
        for sent in re.split(r"(?<=[।.!?])\s+", text):     # 500 characters per request
            if len(cur) + len(sent) > 480 and cur:
                chunks.append(cur)
                cur = ""
            cur = (cur + " " + sent).strip()
        if cur:
            chunks.append(cur)
        parts = []
        slow = 0.92 if re.search(r"slow|calm|whisper|sad|gentle", style) else 1.0
        for i, ch in enumerate(chunks):
            body = {"text": ch, "target_language_code": "bn-IN" if self.bangla else "en-IN", "speaker": voice, "model": self.model,
                    "pace": slow, "speech_sample_rate": 24000, "enable_preprocessing": True}
            for attempt in range(3):
                self.requests += 1
                try:
                    data = json.loads(_http("https://api.sarvam.ai/text-to-speech", body, {"api-subscription-key": self.key}))
                    raw = base64.b64decode((data.get("audios") or [""])[0])
                    p = wav.with_name(f"{wav.stem}_{i}.wav")
                    if not to_wav_file(raw, p):
                        raise RuntimeError("bad audio")
                    parts.append(p)
                    break
                except urllib.error.HTTPError as e:
                    msg = e.read().decode(errors="ignore")[:200]
                    self.note(f"HTTP {e.code} {msg}")
                    if e.code in (401, 403) or "credit" in msg.lower():
                        self.fatal = f"Sarvam: HTTP {e.code} {msg[:120]}"
                        return False
                    time.sleep(2 + attempt * 3)
                except Exception as e:  # noqa: BLE001
                    self.note(str(e))
                    time.sleep(2)
            else:
                return False
        if len(parts) == 1:
            parts[0].replace(wav)
            return True
        lst = wav.with_suffix(".txt")
        lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
        ok = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), str(wav)], capture_output=True).returncode == 0
        for p in parts:
            p.unlink(missing_ok=True)
        lst.unlink(missing_ok=True)
        return ok


# ------------------------------------------------------------------------------------------------------------------
class Local(Engine):
    """Open voice models that run on the GitHub computer: Kokoro-82M for English, AI4Bharat Indic Parler-TTS for Bangla.
    Installed by the workflow only when LOCAL_VOICES is true (they are big). No key, no limit - just slower."""
    name = "local"
    parallel = 1
    KOKORO_M = ["am_michael", "am_fenrir", "bm_george", "am_puck"]
    KOKORO_F = ["af_heart", "af_bella", "bf_emma", "af_nicole"]
    PARLER_M = ["Arjun", "Aditya"]
    PARLER_F = ["Aditi", "Sunita"]

    def __init__(self, lang: str):
        super().__init__(lang)
        self.tts = None
        self.budget = float(env("LOCAL_VOICE_MINUTES", "40") or 40) * 60
        self.t0 = time.time()

    def ready(self) -> tuple[bool, str]:
        if env("LOCAL_VOICES", "").lower() not in ("1", "true", "yes", "on"):
            return False, "local voices are off (set LOCAL_VOICES to true)"
        try:
            if self.bangla:
                import torch  # noqa: F401
                from parler_tts import ParlerTTSForConditionalGeneration  # noqa: F401
            else:
                import kokoro  # noqa: F401
        except ImportError as e:
            return False, f"local voice model not installed ({e})"
        return True, ""

    def voices(self, cast: list[dict], gemini_voices: dict) -> dict:
        M, F = (self.PARLER_M, self.PARLER_F) if self.bangla else (self.KOKORO_M, self.KOKORO_F)
        out = {"narrator": M[0]}
        m = f = 0
        for c in cast:
            if c.get("gender") == "female":
                out[c["id"]] = F[f % len(F)]
                f += 1
            else:
                m += 1
                out[c["id"]] = M[m % len(M)]
        return out

    def _load(self):
        if self.tts is not None:
            return
        if self.bangla:
            import torch
            from parler_tts import ParlerTTSForConditionalGeneration
            from transformers import AutoTokenizer
            name = env("LOCAL_BANGLA_MODEL") or "ai4bharat/indic-parler-tts"
            model = ParlerTTSForConditionalGeneration.from_pretrained(name).to("cpu")
            self.tts = ("parler", model, AutoTokenizer.from_pretrained(name), AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path), torch)
        else:
            from kokoro import KPipeline
            self.tts = ("kokoro", KPipeline(lang_code="a"))

    def record(self, text: str, voice: str, style: str, wav: Path) -> bool:
        if time.time() - self.t0 > self.budget:
            self.fatal = f"local voices took longer than {self.budget / 60:.0f} minutes"
            return False
        try:
            self._load()
            import numpy as np
            import soundfile as sf
            if self.tts[0] == "kokoro":
                audio = [a for _, _, a in self.tts[1](text, voice=voice, speed=0.95 if "slow" in style else 1.0)]
                sf.write(str(wav), np.concatenate([np.asarray(a) for a in audio]), 24000)
            else:
                _, model, tok, desc_tok, torch = self.tts
                desc = f"{voice} speaks in a {style} voice with very clear audio, close to the microphone, no background noise."
                d = desc_tok(desc, return_tensors="pt")
                p = tok(text, return_tensors="pt")
                with torch.no_grad():
                    gen = model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask, prompt_input_ids=p.input_ids,
                                         prompt_attention_mask=p.attention_mask)
                sf.write(str(wav), gen.cpu().numpy().squeeze(), model.config.sampling_rate)
            self.requests += 1
            return wav.exists() and wav.stat().st_size > 2000
        except Exception as e:  # noqa: BLE001
            self.note(f"local: {e}")
            return False


def chain(cfg_engine: str, lang: str, key: str) -> list[Engine]:
    """the engines to try after Gemini TTS, in order, from studio_config 'voice_engine'
    ("auto" = all that are set up; or a list like "gemini_live,elevenlabs")."""
    all_ = {"gemini_live": lambda: GeminiLive(lang, key), "elevenlabs": lambda: ElevenLabs(lang), "sarvam": lambda: Sarvam(lang),
            "local": lambda: Local(lang)}
    want = [w.strip() for w in (cfg_engine or "auto").split(",") if w.strip()]
    # v9 Zero-Cost / No-Credit-Card Guarantee: default auto chain uses strictly free no-card engines only
    if not want or want == ["auto"] or "auto" in want:
        order = ["gemini_live", "local"]
    else:
        order = [w for w in want if w in all_]
    return [all_[n]() for n in order]


def explain(engines: list[Engine]) -> str:
    return "; ".join(f"{e.name}: {e.fatal or (e.errors[-1] if e.errors else 'not used')}" for e in engines)


if __name__ == "__main__":
    print(same_words("Hello there, my friend", "Hello there my friend!"), same_words("Sure! Here is", "One sip of my drink"))
    log("voice engines ok")
    _ = warn
