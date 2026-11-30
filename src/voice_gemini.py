"""
Gemini voices - natural, warm, human-sounding speech (Bangla, English and 100+ more languages) from the same
GEMINI_API_KEY. Every line is spoken with its own delivery style ("warm, calm storyteller", "whispering, scared").

WHY VERSION 3 FELL BACK TO MICROSOFT (fixed here):
  * Google's newest voice models (Gemini 3.8 Flash TTS / Flash-Lite TTS) changed the request format: the text is now
    read word-for-word, the acting direction goes in a separate "speech_metadata.style" field, the answer is a WAV file
    (with a header) instead of raw sound, and dialogue turns must be tagged with the speaker. The old request (one text
    with "DIRECTOR'S NOTES" and "Name: line" prefixes) was rejected, so every try failed.
  * The model list was filtered on a capability name the new voice models do not report, so sometimes no voice model
    was found at all.
  * One "403" answer (Google sends these now and then) stopped Gemini voices for the whole video.
Now: every voice model whose name contains "tts" is used; new models get the new format (and the newer "Interactions"
API if needed), older ones the old format; each line is recorded on its own (no cutting), 3 lines at a time; a refused
line is retried on another model and finally split into sentences; every error is written to the log and the report.

Model rules (same as the script writer): Flash TTS models first, shuffled, switch model 3 seconds after a failure,
Flash-Lite TTS models only when every Flash TTS model has failed 10 times in a row.
"""
from __future__ import annotations

import base64
import json
import random
import re
import subprocess
import sys
import threading
import time
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import env, log, warn  # noqa: E402
from writer import GEMINI_URL, http_json, version_key  # noqa: E402

# 30 Gemini voices: name -> (gender, character)
VOICES = {
    "Zephyr": ("female", "bright"), "Kore": ("female", "firm"), "Leda": ("female", "youthful"), "Aoede": ("female", "breezy"),
    "Callirrhoe": ("female", "easy-going"), "Autonoe": ("female", "bright"), "Despina": ("female", "smooth"), "Erinome": ("female", "clear"),
    "Laomedeia": ("female", "upbeat"), "Achernar": ("female", "soft"), "Gacrux": ("female", "mature"), "Pulcherrima": ("female", "forward"),
    "Vindemiatrix": ("female", "gentle"), "Sulafat": ("female", "warm"),
    "Puck": ("male", "upbeat"), "Charon": ("male", "informative"), "Fenrir": ("male", "excitable"), "Orus": ("male", "firm"),
    "Enceladus": ("male", "breathy"), "Iapetus": ("male", "clear"), "Umbriel": ("male", "easy-going"), "Algieba": ("male", "smooth"),
    "Algenib": ("male", "gravelly"), "Rasalgethi": ("male", "informative"), "Alnilam": ("male", "firm"), "Schedar": ("male", "even"),
    "Achird": ("male", "friendly"), "Zubenelgenubi": ("male", "casual"), "Sadachbia": ("male", "lively"), "Sadaltager": ("male", "knowledgeable"),
}
# best voices for each kind of person, first = most fitting
PREFER = {
    ("male", "child"): ["Puck", "Sadachbia", "Fenrir"], ("female", "child"): ["Leda", "Laomedeia", "Autonoe"],
    ("male", "teen"): ["Puck", "Sadachbia", "Zubenelgenubi", "Fenrir"], ("female", "teen"): ["Leda", "Zephyr", "Laomedeia", "Autonoe"],
    ("male", "adult"): ["Achird", "Orus", "Iapetus", "Algieba", "Umbriel", "Alnilam", "Schedar", "Fenrir", "Zubenelgenubi"],
    ("female", "adult"): ["Kore", "Despina", "Aoede", "Erinome", "Callirrhoe", "Sulafat", "Pulcherrima"],
    ("male", "elder"): ["Algenib", "Rasalgethi", "Schedar", "Enceladus"], ("female", "elder"): ["Gacrux", "Vindemiatrix", "Sulafat", "Achernar"],
}
STYLE_WORDS = {"deep": ["Charon", "Algenib", "Orus"], "gravel": ["Algenib"], "calm": ["Iapetus", "Schedar", "Sulafat", "Vindemiatrix"],
               "warm": ["Achird", "Sulafat"], "firm": ["Orus", "Kore", "Alnilam"], "fast": ["Fenrir", "Puck", "Laomedeia"],
               "excit": ["Fenrir", "Puck", "Laomedeia"], "soft": ["Achernar", "Enceladus", "Vindemiatrix"], "gentle": ["Vindemiatrix", "Achird"],
               "lively": ["Sadachbia", "Puck"], "smooth": ["Algieba", "Despina"], "wise": ["Sadaltager", "Rasalgethi", "Gacrux"],
               "old": ["Algenib", "Gacrux"], "bright": ["Zephyr", "Autonoe"], "young": ["Leda", "Puck"]}
LANG_NAMES = {"bangla": "Bangla as spoken in Bangladesh (bn-BD)", "english": "English", "hindi": "Hindi", "urdu": "Urdu", "arabic": "Arabic"}


def cast_voices(cast: list[dict], narrator_style: str, remembered: dict[str, str], forced_narrator: str = "") -> dict[str, str]:
    """A different, fitting Gemini voice for every character (remembered ones keep theirs)."""
    used: set[str] = set()
    out: dict[str, str] = {}
    for c in cast:
        v = remembered.get(c["id"], "")
        if v in VOICES:
            out[c["id"]] = v
            used.add(v)
    nar = forced_narrator if forced_narrator in VOICES else ("Sadaltager" if "wise" in narrator_style else
                                                             "Sulafat" if "female" in narrator_style else "Algieba")
    out["narrator"] = nar
    used.add(nar)
    for c in cast:
        if c["id"] in out:
            continue
        g = "female" if c.get("gender") == "female" else "male"
        ag = c.get("age_group", "adult") if c.get("age_group") in ("child", "teen", "adult", "elder") else "adult"
        style = (c.get("voice_style") or "").lower()
        pool = []
        for w, names in STYLE_WORDS.items():
            if w in style:
                pool += [n for n in names if VOICES[n][0] == g]
        pool += PREFER[(g, ag)] + [n for n, (gg, _) in VOICES.items() if gg == g]
        out[c["id"]] = next((n for n in pool if n not in used), pool[0])
        used.add(out[c["id"]])
    return out


def person_text(c: dict | None, narrator: bool) -> str:
    if narrator or not c:
        return "a warm, engaging storyteller narrating a story video"
    age = {"child": "a child about 9 years old", "teen": "a teenager", "elder": "an elderly person", "adult": "an adult"}.get(c.get("age_group"), "an adult")
    bits = [age, "man" if c.get("gender") == "male" and c.get("age_group") not in ("child", "teen") else
            ("woman" if c.get("gender") == "female" and c.get("age_group") not in ("child", "teen") else "")]
    if c.get("role"):
        bits.append(f"({c['role']})")
    if c.get("voice_style"):
        bits.append(f"with a {c['voice_style']} voice")
    return " ".join(b for b in bits if b)


NARRATOR_STYLE = "warm, calm and soothing storyteller; unhurried, natural pace with gentle pauses; sincere and kind"

# v8 Cinema Drama acting personas (mapped into speech_metadata.style for richer Bangladeshi TV-drama voice acting)
DRAMA_ARCHETYPES = {
    "arrogant_elder": "raspy, condescending elderly uncle; dry scoffing chuckle, deliberate slow stress on warnings",
    "emotional_mother": "warm, tender Bengali mother; soft voice trembling with care and quiet emotion",
    "conflicted_father": "firm, grounded middle-aged father; heavy pause before tough decisions, loving underneath",
    "trembling_youth": "sincere young adult; earnest and slightly hesitant early on, rising to quiet determination",
    "calm_confident": "composed, crisp and steady; unhurried authority with natural warmth",
    "cinematic_narrator": "warm, calm and soothing storyteller; intimate documentary cadence with natural breath pauses; sincere and kind",
}


def drama_delivery_style(c: dict | None, emotion: str = "", acting: str = "", is_narrator: bool = False) -> str:
    """Build a rich acting direction string for Gemini speech_metadata.style."""
    if is_narrator or not c:
        base = DRAMA_ARCHETYPES["cinematic_narrator"]
    else:
        role = f"{c.get('role', '')} {c.get('voice_style', '')} {c.get('name', '')}".lower()
        ag = c.get("age_group", "adult")
        gender = c.get("gender", "male")
        if ag == "elder" and gender == "male" and any(w in role for w in ("uncle", "chacha", "চাচা", "boss", "strict", "arrogant", "proud")):
            base = DRAMA_ARCHETYPES["arrogant_elder"]
        elif gender == "female" and any(w in role for w in ("mother", "mom", "ma", "ammu", "আম্মু", "মা", "khala", "খালা")):
            base = DRAMA_ARCHETYPES["emotional_mother"]
        elif gender == "male" and any(w in role for w in ("father", "dad", "abbu", "আব্বু", "বাবা")):
            base = DRAMA_ARCHETYPES["conflicted_father"]
        elif ag in ("teen", "child") or any(w in role for w in ("student", "young", "nervous", "eager", "ছাত্র", "তরুণ")):
            base = DRAMA_ARCHETYPES["trembling_youth"]
        else:
            base = DRAMA_ARCHETYPES["calm_confident"]
    bits = [base]
    if acting:
        bits.append(str(acting).strip())
    cue_map = {
        "sad": "soft vulnerable exhale before key words, natural slight crack of emotion",
        "crying": "quiet trembling breath, gentle tearful pause, intimate close-mic delivery",
        "sarcastic": "slight dry scoffing amusement, unhurried knowing cadence",
        "angry": "sharp crisp consonants, urgent rising intensity without clipping",
        "shocked": "brief startled intake of breath, sudden halt",
        "whispering": "close intimate hushed breath, soft warm tone",
        "tender": "gentle warm smile in the voice, unhurried soft cadence",
        "worried": "subtle hesitant breath, quiet concern",
        "confident": "steady grounded chest resonance, clear decisive pacing",
    }
    if emotion and emotion != "neutral":
        bits.append(f"emotion: {emotion}")
        if emotion in cue_map:
            bits.append(cue_map[emotion])
    return "; ".join(bits)

DEFAULT_TTS = {"flash": ["gemini-3.8-flash-tts"], "lite": ["gemini-3.8-flash-lite-tts"]}


def is_new_model(name: str) -> bool:
    """Gemini 3.5+ voice models read the text word-for-word and take the delivery as metadata."""
    major, minor = version_key(name)[:2]
    return (major, minor) >= (3, 5)


def audio_to_wav(raw: bytes, mime: str, out_wav: Path, filters: str) -> None:
    """Gemini answers either a WAV file (new models) or raw 16-bit PCM (older models) -> 48 kHz mono studio WAV."""
    src = out_wav.with_suffix(".src")
    src.write_bytes(raw)
    if raw[:4] == b"RIFF" or "wav" in mime.lower():
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src)]
    else:
        rate = int((re.search(r"rate=(\d+)", mime) or [0, 24000])[1])
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(rate), "-ac", "1", "-i", str(src)]
    subprocess.run(cmd + ["-af", filters, "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(out_wav)], check=True)
    src.unlink(missing_ok=True)


# v9 Cinema Vocal Mastering: clean sub-rumble rolloff, warm chest body (+1.8dB @ 175Hz), gentle de-ess,
# silky vocal clarity (+1.3dB @ 2.8kHz, -1.0dB @ 4.5kHz harshness), smooth optical-style compression
POLISH = ("highpass=f=75,deesser=i=0.28:m=0.45:f=0.5,"
          "equalizer=f=175:t=q:w=1.1:g=1.8,equalizer=f=2800:t=q:w=1.4:g=1.3,equalizer=f=4500:t=q:w=1.6:g=-1.0,"
          "acompressor=threshold=-20dB:ratio=2.2:attack=12:release=180:makeup=1.5")

# v9 Location-Matched Acoustic Space Presets (subtle realism — never muddy)
ACOUSTIC_SPACE = {
    "living_room": "aecho=0.9:0.88:18:0.08",
    "bangla_living_room": "aecho=0.9:0.88:18:0.08",
    "night_bedroom": "lowpass=f=11000,aecho=0.92:0.9:12:0.05",
    "night_study_desk": "lowpass=f=11500,aecho=0.92:0.9:14:0.06",
    "collapsible_gate": "aecho=0.88:0.82:38|72:0.18|0.10",
    "bank_counter": "aecho=0.88:0.84:32|64:0.15|0.08",
    "corporate_office": "aecho=0.9:0.86:22:0.09",
    "coaching_classroom": "aecho=0.88:0.84:30|58:0.14|0.08",
    "fish_bazaar": "highpass=f=95,lowpass=f=10500",
    "dhaka_street": "highpass=f=95,lowpass=f=10500",
    "relative_veranda": "highpass=f=85",
    "tea_stall": "highpass=f=90",
}


def acoustic_filter_for(place: str) -> str:
    p = str(place or "").lower()
    for k, af in ACOUSTIC_SPACE.items():
        if k in p:
            return af
    return ""


def build_multispeaker_payload(model: str, turns: list[tuple[str, str]], speaker_voices: dict[str, str], style: str = "") -> tuple[str, dict]:
    """Build a Gemini 3.8 native 2-speaker dialogue TTS request (MultiSpeakerVoiceConfig)."""
    url = f"{GEMINI_URL}/models/{model}:generateContent"
    script_lines = "\n".join(f"{spk}: {txt}" for spk, txt in turns)
    part: dict = {"text": script_lines}
    if style:
        part["speech_metadata"] = {"style": style}
    speaker_configs = [
        {"speaker": spk, "voiceConfig": {"voice": vname} if is_new_model(model) else {"prebuiltVoiceConfig": {"voiceName": vname}}}
        for spk, vname in speaker_voices.items()
    ]
    body = {
        "contents": [{"role": "user", "parts": [part]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"multiSpeakerVoiceConfig": {"speakerVoiceConfigs": speaker_configs}},
        },
    }
    return url, body


def trim_silence(wav: Path, keep_start: float = 0.04, keep_end: float = 0.18) -> float:
    """Cut long silence at both ends (keeps a short natural margin). Returns the new length."""
    sil, total = silences(wav, 0.08)
    a, b = 0.0, total
    if sil and sil[0][0] <= 0.02:
        a = max(0.0, sil[0][1] - keep_start)
    if sil and sil[-1][1] >= total - 0.02 and sil[-1][0] > a + 0.2:
        b = min(total, sil[-1][0] + keep_end)
    if a > 0.01 or b < total - 0.01:
        tmp = wav.with_suffix(".trim.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-c:a", "pcm_s16le",
                        str(tmp)], check=True)
        tmp.replace(wav)
        return b - a
    return total


def sentences(text: str) -> list[str]:
    parts = [p.strip() for p in re.split(r"(?<=[.!?।…])\s+", text) if p.strip()]
    return parts if len(parts) > 1 else [p.strip() for p in re.split(r"(?<=[,;:])\s+", text) if p.strip()]


class GeminiVoice:
    def __init__(self, key: str, language: str):
        self.key = key
        self.lang = language
        self.models: dict[str, list[str]] = {}
        self.fails: dict[str, int] = {}
        self.variant: dict[str, str] = {}      # model -> request format that worked
        self.switch = float(env("GEMINI_SWITCH_SECONDS", "3") or 3)
        self.max_fails = int(env("GEMINI_MAX_FAILS", "10") or 10)
        self.requests = 0
        self.errors: list[str] = []             # first errors, for the log and the production report
        self.fatal = ""                          # set when the key itself is refused
        self.rng = random.Random(1)
        self.lock = threading.Lock()
        self.deadline = time.time() + float(env("GEMINI_TTS_MAX_MINUTES", "25") or 25) * 60

    def note(self, msg: str) -> None:
        with self.lock:
            if len(self.errors) < 12:
                self.errors.append(msg)
        log("   " + msg)

    def list_models(self) -> bool:
        names: list[str] = []
        try:
            data = http_json(f"{GEMINI_URL}/models?pageSize=1000", headers={"x-goog-api-key": self.key}, timeout=30)
            names = [m.get("name", "").replace("models/", "") for m in data.get("models", [])]
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="ignore")[:300]
            self.note(f"Gemini voices: could not list models: HTTP {e.code} {body[:200]}")
            if e.code in (400, 401, 403) and ("API_KEY" in body or "API key" in body):
                self.fatal = "your GEMINI_API_KEY was refused by Google (check the secret)"
                return False
        except Exception as e:
            self.note(f"Gemini voices: could not list models ({str(e)[:160]})")
        allow_pro = env("GEMINI_TTS_ALLOW_PRO", "") in ("1", "true", "yes")
        tts = [n for n in names if "tts" in n.lower() and ("pro" not in n or allow_pro)]
        flash = sorted([n for n in tts if "lite" not in n], key=version_key, reverse=True)[:3]
        lite = sorted([n for n in tts if "lite" in n], key=version_key, reverse=True)[:2]
        if not flash and not lite:   # the list did not show voice models: use the known names
            flash, lite = list(DEFAULT_TTS["flash"]), list(DEFAULT_TTS["lite"])
        forced = env("GEMINI_TTS_MODEL")
        if forced:
            flash.insert(0, forced)
        self.models = {"flash": list(dict.fromkeys(flash)), "lite": list(dict.fromkeys(lite))}
        log(f"Gemini voice models: flash {self.models['flash'] or '-'}, lite {self.models['lite'] or '-'}")
        return bool(flash or lite)

    # -- request formats -------------------------------------------------------------------
    def _variants(self, model: str) -> list[str]:
        known = self.variant.get(model)
        if known:
            return [known]
        # new models read the text word-for-word, so they never get the "Say this ..." form
        return ["gc_new", "ix_new", "gc_new_old_voice", "gc_plain"] if is_new_model(model) else ["gc_old", "gc_plain"]

    def _body(self, variant: str, model: str, text: str, voice: str, style: str) -> tuple[str, dict]:
        if variant.startswith("ix"):
            return f"{GEMINI_URL}/interactions", {
                "model": model, "store": False,
                "input": [{"type": "user_input", "content": [{"type": "text", "text": text,
                                                              "annotations": [{"type": "speech_metadata", "style": style}]}]}],
                "response_format": {"type": "audio"},
                "generation_config": {"speech_config": [{"voice": voice}]}}
        url = f"{GEMINI_URL}/models/{model}:generateContent"
        if variant == "gc_old":   # older preview models: the delivery is written in front of the line
            part = {"text": f"Say this in a {style} voice:\n{text}"}
            vc = {"prebuiltVoiceConfig": {"voiceName": voice}}
        elif variant == "gc_plain":   # last resort: just the words
            part = {"text": text}
            vc = {"prebuiltVoiceConfig": {"voiceName": voice}}
        else:
            part = {"text": text, "speech_metadata": {"style": style}}
            vc = {"voice": voice} if variant == "gc_new" else {"prebuiltVoiceConfig": {"voiceName": voice}}
        return url, {"contents": [{"role": "user", "parts": [part]}],
                     "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": vc}}}

    @staticmethod
    def _audio(data: dict) -> tuple[bytes, str]:
        for cand in data.get("candidates") or []:
            for part in (cand.get("content") or {}).get("parts") or []:
                inline = part.get("inlineData") or part.get("inline_data")
                if inline and inline.get("data"):
                    return base64.b64decode(inline["data"]), inline.get("mimeType") or inline.get("mime_type") or ""
        for step in data.get("steps") or []:
            for c in step.get("content") or []:
                if c.get("type") == "audio" and c.get("data"):
                    return base64.b64decode(c["data"]), c.get("mime_type") or "audio/wav"
        if (data.get("output_audio") or {}).get("data"):
            return base64.b64decode(data["output_audio"]["data"]), data["output_audio"].get("mime_type", "audio/wav")
        why = (data.get("promptFeedback") or {}).get("blockReason") or ((data.get("candidates") or [{}])[0].get("finishReason")) or "no audio"
        raise ValueError(f"no audio in the answer ({why})")

    def _try(self, model: str, text: str, voice: str, style: str, out_wav: Path) -> str:
        """One model, trying the request formats it may need. Returns "" when recorded, else the error kind."""
        last = "error"
        for v in self._variants(model):
            url, body = self._body(v, model, text, voice, style)
            try:
                with self.lock:
                    self.requests += 1
                data = http_json(url, body, headers={"x-goog-api-key": self.key}, timeout=240)
                raw, mime = self._audio(data)
                audio_to_wav(raw, mime, out_wav, POLISH)
                if trim_silence(out_wav) < 0.25:
                    raise ValueError("audio too short")
                self.variant[model] = v
                return ""
            except urllib.error.HTTPError as e:
                body_txt = e.read().decode(errors="ignore")[:400]
                self.note(f"Gemini voice {model} [{v}]: HTTP {e.code} {body_txt[:220]}")
                low = body_txt.lower()
                if e.code == 400 and ("api key not valid" in low or "api_key_invalid" in low):
                    self.fatal = "your GEMINI_API_KEY was refused by Google (check the secret)"
                    return "fatal"
                if e.code == 404 or "limit: 0" in body_txt:
                    return "gone"
                if e.code == 429:
                    d = re.search(r'"retryDelay":\s*"(\d+)', body_txt)
                    time.sleep(min(40, int(d.group(1)) + 1) if d else self.switch)
                    return "busy"
                if "content_blocked" in low or "blocked" in low or "prohibited" in low:
                    return "blocked"
                if e.code == 400:   # format not understood by this model -> try the next format
                    last = "format"
                    continue
                return "error"      # 403 / 5xx: a hiccup at Google - try another model
            except Exception as e:
                self.note(f"Gemini voice {model} [{v}]: {str(e)[:200]}")
                last = "blocked" if "SAFETY" in str(e) or "PROHIBITED" in str(e) or "BLOCK" in str(e).upper() else "error"
                if last == "blocked":
                    return last
        return last

    def speak_line(self, text: str, voice: str, style: str, out_wav: Path) -> bool:
        """Record one line with the model rules (Flash first, 3 s switching, Lite after 10 fails in a row each)."""
        blocked = 0
        for group in ("flash", "lite"):
            while True:
                models = [m for m in self.models.get(group, []) if self.fails.get(m, 0) < self.max_fails]
                if not models or self.fatal or time.time() > self.deadline:
                    break
                self.rng.shuffle(models)
                for m in models:
                    res = self._try(m, text, voice, style, out_wav)
                    with self.lock:
                        if res == "":
                            self.fails[m] = 0
                            return True
                        if res == "fatal":
                            return False
                        self.fails[m] = self.max_fails if res == "gone" else self.fails.get(m, 0) + (0 if res == "blocked" else 1)
                    if res == "blocked":
                        blocked += 1
                        if blocked >= 3:   # this text keeps being refused: let the caller split it
                            return False
                        style = "natural, calm"   # retry with the plainest delivery
                    if res != "busy":
                        time.sleep(self.switch)
        return False

    def record(self, text: str, voice: str, style: str, out_wav: Path) -> bool:
        """A line, or - if Google refuses it - its sentences one by one, joined with short natural pauses."""
        if self.speak_line(text, voice, style, out_wav):
            return True
        parts = sentences(text)
        if self.fatal or len(parts) < 2:
            return False
        self.note(f"   splitting a refused line into {len(parts)} parts")
        wavs = []
        for i, ptxt in enumerate(parts):
            w = out_wav.with_name(f"{out_wav.stem}_p{i}.wav")
            if not self.speak_line(ptxt, voice, style, w):
                return False
            wavs.append(w)
        lst = out_wav.with_suffix(".txt")
        gap = out_wav.with_name(out_wav.stem + "_gap.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.22", "-c:a", "pcm_s16le",
                        str(gap)], check=True)
        lst.write_text("".join(f"file '{w.as_posix()}'\n" + (f"file '{gap.as_posix()}'\n" if i < len(wavs) - 1 else "")
                               for i, w in enumerate(wavs)))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "pcm_s16le", str(out_wav)],
                       check=True)
        return True


def style_for(acting: str, narrator: bool, extra: str = "") -> str:
    """The delivery direction sent with a line: how to say it (never who is speaking - the voice already is that)."""
    acting = (acting or "").strip().rstrip(".")
    if narrator:
        base = extra or NARRATOR_STYLE
        return f"{base}; {acting}" if acting and acting not in base else base
    return f"{acting or 'natural, conversational'}; natural and human, like a real conversation"



# ---------------------------------------------------------------------------------------------
# timing helpers
# ---------------------------------------------------------------------------------------------
def silences(wav: Path, min_len: float = 0.16) -> tuple[list[tuple[float, float]], float]:
    """Silent stretches (start, end) and the total length."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", f"silencedetect=noise=-38dB:d={min_len}", "-f", "null", "-"],
                       capture_output=True, text=True)
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    dur = float((re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr) or [0, 0, 0, 0])[3] or 0)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    if m:
        dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    return list(zip(st, en + [dur] * (len(st) - len(en)))), dur


def voiced_words(wav: Path, text: str, offset: float = 0.0) -> list[tuple[float, float, str]]:
    """Word timings without a timestamped voice: words are spread over the voiced parts only (for subtitles and gestures)."""
    sil, total = silences(wav, 0.12)
    voiced, t = [], 0.0
    for a, b in sil:
        if a > t:
            voiced.append((t, a))
        t = b
    if total > t:
        voiced.append((t, total))
    voiced = [(a, b) for a, b in voiced if b - a > 0.05] or [(0.0, total)]
    toks = text.split() or [text]
    weights = [len(w) + 1 for w in toks]
    vlen = sum(b - a for a, b in voiced)
    out, acc, wi = [], 0.0, 0
    per = vlen / max(1, sum(weights))
    for tok, w in zip(toks, weights):
        d = w * per
        start = acc
        acc += d

        def at(x):
            for a, b in voiced:
                if x <= b - a:
                    return a + x
                x -= b - a
            return voiced[-1][1]
        out.append((round(at(start) + offset, 3), round(at(acc) + offset, 3), tok))
        wi += 1
    return out


if __name__ == "__main__":
    print(json.dumps(cast_voices([{"id": "rafi", "gender": "male", "age_group": "teen"}, {"id": "maa", "gender": "female", "age_group": "adult",
                                   "voice_style": "warm"}, {"id": "dada", "gender": "male", "age_group": "elder"}], "", {}), indent=1))
