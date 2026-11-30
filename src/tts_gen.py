"""
STEP 2 - Voice actors, acting and timing. Characters remembered from earlier videos get the same voice again.

For every shot this creates:
  * voice_sXX.wav - studio-quality 48 kHz performance for the film
  * word timings  - for perfectly timed subtitles
and works out how long every shot must be, so no line is ever cut off.

What makes the voices sound alive:
  * AGE-CORRECT CASTING: children, teens, adults and elders get different voices and a natural
    "younger / older" pitch-and-formant change (a teenage boy no longer sounds like a 40-year-old man)
  * EMOTION PER PHRASE: a line can switch feelings mid-way ("We did it!" excited -> "but where's the cat?" worried);
    each part gets its own speed, pitch and loudness, with natural pauses from the punctuation
  * PERSONALITY: "deep", "fast", "slow", "soft", "loud" in a character's voice style shape the delivery
  * VOICE EFFECTS for non-human characters: robot, monster, tiny creature, giant, radio, ghost, alien, echo, old record

Voices (all free):
  1. Gemini voices (same GEMINI_API_KEY): natural, warm, acted - every line gets its own delivery style.
     Flash TTS models first, 3 s switching, Flash-Lite TTS after 10 fails in a row each (see voice_gemini.py).
  2. Microsoft Edge neural voices (no key) - used for the WHOLE video if Gemini voices are not available.
  3. Google gTTS -> offline eSpeak only if both of the above are unreachable.
Every line is cleaned for speech first (speech_text.py): Bangla numbers, money, years and symbols are written out as words.

Set "voice_engine" in studio_config.json to "auto" (default: Gemini, else Microsoft), "gemini" or "microsoft".
"""
from __future__ import annotations

import asyncio
import math
import re
import time
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (AUDIO_OFFSET, BUNDLE, LEAD_IN, MIN_SHOT, REACTION_SHOT, S2V_CHUNK_SECONDS, TAIL,  # noqa: E402
                    env, ffprobe_duration, language_info, language_key, load_config, load_json, log, run, save_json,
                    voice_locale, warn)
import speech_text  # noqa: E402
import voice_gemini as VG  # noqa: E402
import voice_engines as VE  # noqa: E402

# emotion: (rate %, pitch Hz, volume %) - only gentle speed/volume changes for the Microsoft voices: pitch shifting is what made
# voices sound robotic, so it is no longer used (Gemini voices act emotions for real instead).
PROSODY = {
    "neutral": (-2, 0, 0), "happy": (2, 2, 2), "excited": (6, 3, 6), "amused": (1, 1, 0), "laughing": (4, 2, 4),
    "sad": (-10, -2, -6), "crying": (-12, -1, -8), "angry": (4, 1, 10), "furious": (6, 2, 14),
    "scared": (5, 2, -4), "terrified": (7, 3, 0), "surprised": (3, 3, 4), "shocked": (1, 2, 6),
    "confused": (-5, 1, 0), "serious": (-6, -2, 0), "sarcastic": (-7, -1, 0), "whispering": (-8, -2, -20),
    "worried": (-5, 0, -4), "confident": (-2, -1, 4), "tender": (-9, -1, -6), "proud": (0, 0, 5),
    "disgusted": (-5, -2, 0), "bored": (-10, -2, -6), "nervous": (4, 2, -4), "hopeful": (-2, 1, 2),
    "shouting": (5, 3, 16), "mysterious": (-9, -2, -6),
}
PAUSE_AFTER = [("...", 0.38), ("…", 0.38), ("—", 0.18), ("?", 0.22), ("!", 0.2), (".", 0.22), (",", 0.1), (":", 0.15)]
EFFECTS = {
    "none": "",
    "robot": "afftfilt=real='hypot(re,im)*sin(0)':imag='hypot(re,im)*cos(0)':win_size=512:overlap=0.75,"
             "acrusher=bits=10:mix=0.25,aecho=0.8:0.5:12:0.3",
    "monster": "rubberband=pitch=0.72,aecho=0.8:0.6:40:0.25,lowpass=f=5000",
    "tiny": "rubberband=pitch=1.42",
    "giant": "rubberband=pitch=0.8,aecho=0.8:0.6:60|120:0.3|0.2",
    "radio": "highpass=f=350,lowpass=f=3200,acrusher=bits=10:mix=0.3,volume=1.4",
    "ghost": "rubberband=pitch=0.95,flanger=delay=3:depth=4,aecho=0.8:0.85:120|240:0.4|0.3",
    "alien": "rubberband=pitch=1.08,vibrato=f=7:d=0.3,flanger",
    "echo": "aecho=0.8:0.7:180|360:0.4|0.25",
    "old_record": "highpass=f=300,lowpass=f=3800,acrusher=bits=12:mix=0.2",
}
CHILD_VOICES = {"english": {"female": ["en-US-AnaNeural", "en-GB-MaisieNeural"]}}


def age_filter(c: dict, base_gender: str) -> tuple[str, int]:
    """(ffmpeg filter, extra rate %) for the Microsoft voices. Only children get a light, natural pitch lift; teens and elders
    are cast with fitting voices and speed instead (heavy pitch shifting sounds robotic)."""
    ag = c.get("age_group", "adult")
    if ag == "child":
        if c.get("_child_voice"):
            return "", 3
        return "rubberband=pitch=1.12:formant=preserved", 4
    if ag == "teen":
        return "", 4
    if ag == "elder":
        return "", -7
    return "", 0


def style_adjust(style: str) -> tuple[int, int, int]:
    s = (style or "").lower()
    rate = 6 if "fast" in s or "energetic" in s else (-6 if "slow" in s or "calm" in s else 0)
    vol = 8 if "loud" in s or "booming" in s else (-8 if "soft" in s or "quiet" in s else 0)
    return rate, 0, vol


def assign_voices(manifest: dict) -> dict:
    cfg = load_config()
    lang = manifest["settings"]["language"]
    lkey = language_key(lang)
    _, males, females, narrator, _ = language_info(lang)
    overrides = cfg.get("voice_overrides") or {}
    used: set[str] = set()
    voices: dict[str, str] = {}
    for c in manifest["cast"]:
        want = overrides.get(c["id"]) or c.get("voice") or ""
        native_ok = want and (lkey == "english" and voice_locale(want).startswith("en")
                              or voice_locale(want).split("-")[0] == language_info(lang)[0].split("-")[0])
        g = c.get("gender", "male")
        if g == "neutral":
            g = "female" if c.get("species") in ("robot", "creature") and len(c["id"]) % 2 else "male"
        c["_base_gender"] = g
        if want and (overrides.get(c["id"]) or (native_ok and (c.get("age_group", "adult") == "adult" or c.get("_voice_locked")))):
            voices[c["id"]] = want
        else:
            pool: list[str]
            if c.get("age_group") == "child":
                kids = CHILD_VOICES.get(lkey, {}).get("female", [])
                if kids:
                    pool, c["_child_voice"] = kids, True
                else:
                    pool = list(females)  # a pitched-up female voice sounds like a child of either gender
                c["_base_gender"] = "female"
            elif c.get("age_group") == "teen" and g == "male":
                young = [v for v in males if any(n in v for n in ("Brian", "Andrew", "Eric", "Steffan"))]
                pool = young + [v for v in males if v not in young]
            else:
                pool = list(females if g == "female" else males)
            voices[c["id"]] = next((v for v in pool if v not in used), pool[0])
            if voices[c["id"]] in used:  # more characters than voices: same voice, different pace
                c["_rate_offset"] = [6, -6, 10, -10][sum(1 for x in voices.values() if x == voices[c["id"]]) % 4]
        used.add(voices[c["id"]])
    voices["narrator"] = overrides.get("narrator") or cfg.get("narrator_voice") or narrator
    return voices


def backup_voices(voice: str, gender: str, lang: str) -> list[str]:
    _, males, females, _, _ = language_info(lang)
    pool = females if gender == "female" else males
    return [voice] + [v for v in pool if v != voice][:2]


def pct(x: int) -> str:
    return f"{'+' if x >= 0 else ''}{x}%"


def hz(x: int) -> str:
    return f"{'+' if x >= 0 else ''}{x}Hz"


async def edge_say(text: str, voice: str, rate: int, pitch: int, vol: int, mp3: Path) -> list[tuple[float, float, str]]:
    import edge_tts
    comm = edge_tts.Communicate(text, voice, rate=pct(rate), pitch=hz(pitch), volume=pct(max(-90, vol)),
                                boundary="WordBoundary", connect_timeout=15, receive_timeout=60)
    words: list[tuple[float, float, str]] = []
    with open(mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                st = chunk["offset"] / 1e7
                words.append((st, st + chunk["duration"] / 1e7, chunk["text"]))
    if mp3.stat().st_size < 800:
        raise RuntimeError("empty audio")
    return words


def gtts_say(text: str, lang_code: str, mp3: Path) -> None:
    from gtts import gTTS
    gTTS(text=text, lang=lang_code, slow=False).save(str(mp3))


def espeak_say(text: str, lang_code: str, gender: str, wav: Path) -> None:
    exe = shutil.which("espeak-ng") or shutil.which("espeak")
    if not exe:
        raise RuntimeError("espeak-ng not installed")
    run([exe, "-v", lang_code.split("-")[0] + ("+f3" if gender == "female" else "+m3"), "-s", "160", "-w", wav, text])


def estimate_words(text: str, start: float, end: float) -> list[tuple[float, float, str]]:
    toks = text.split() or [text]
    total = sum(len(t) + 1 for t in toks)
    t, out = start, []
    for tok in toks:
        d = (end - start) * (len(tok) + 1) / total
        out.append((t, t + d, tok))
        t += d
    return out


def to_wav(src: Path, dst: Path, rate: int, lead: float = 0.0, total: float | None = None, extra_af: str = "") -> None:
    af = [a for a in extra_af.split(";") if a] if extra_af else []
    if lead > 0:
        af.append(f"adelay={int(lead * 1000)}:all=1")
    if total:
        af.append(f"apad=whole_dur={total:.3f},atrim=0:{total:.3f}")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", str(rate)]
    if af:
        cmd += ["-af", ",".join(af)]
    run(cmd + ["-c:a", "pcm_s16le", dst])


def silent_wav(dst: Path, seconds: float, rate: int) -> None:
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"anullsrc=r={rate}:cl=mono",
         "-t", f"{seconds:.3f}", "-c:a", "pcm_s16le", dst])


def concat_wavs(parts: list[tuple[Path, float]], out: Path) -> None:
    """Join phrase recordings with natural pauses (all at 48 kHz mono)."""
    td = out.parent
    listing = td / (out.stem + "_list.txt")
    lines = []
    for i, (p, pause) in enumerate(parts):
        lines.append(f"file '{p.as_posix()}'")
        if pause > 0 and i < len(parts) - 1:
            sil = td / f"{out.stem}_sil{i}.wav"
            silent_wav(sil, pause, 48000)
            lines.append(f"file '{sil.as_posix()}'")
    listing.write_text("\n".join(lines) + "\n")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", listing, "-c:a", "pcm_s16le", out])



# v9 Ultra-Natural Free Voice Sculpting (makes 100% free Edge Neural & local voices sound warm, distinct & human)
def split_natural_phrases(text: str, max_words: int = 9) -> list[str]:
    """Split a long spoken sentence at natural breath boundaries (।, ?, !, —, ..., commas) for lifelike pacing."""
    t = str(text or "").strip()
    if not t:
        return []
    parts = [p.strip() for p in re.split(r"(?<=[।.!?…])\s+", t) if p.strip()]
    out: list[str] = []
    for p in parts:
        if len(p.split()) > max_words and re.search(r"[,—–;]", p):
            sub = [s.strip() for s in re.split(r"(?<=[,—–;])\s+", p) if s.strip()]
            out.extend(sub)
        else:
            out.append(p)
    return out or [t]


def character_timbre_af(who: dict | None, is_narrator: bool = False, place: str = "") -> str:
    """Formant-safe EQ & room-acoustics sculpting so multiple cast members sound genuinely distinct without robotic pitch warp."""
    filters = [VG.POLISH]
    if is_narrator or not who:
        # Deep warm documentary narrator presence
        filters.append("equalizer=f=135:t=q:w=1.0:g=2.4,equalizer=f=3200:t=q:w=1.4:g=1.2")
    else:
        ag = who.get("age_group", "adult")
        role = f"{who.get('role', '')} {who.get('voice_style', '')} {who.get('name', '')}".lower()
        if ag == "elder":
            # Warm aged woodiness + softer top-end
            filters.append("equalizer=f=140:t=q:w=1.1:g=2.0,equalizer=f=900:t=q:w=1.2:g=1.4,lowpass=f=7600")
        elif ag in ("teen", "child"):
            # Brighter youthful clarity
            filters.append("highpass=f=100,equalizer=f=2400:t=q:w=1.2:g=2.0,equalizer=f=5200:t=q:w=1.4:g=1.2")
        elif any(w in role for w in ("father", "dad", "abbu", "আব্বু", "boss", "বস", "deep")):
            filters.append("equalizer=f=125:t=q:w=1.0:g=2.8,equalizer=f=2200:t=q:w=1.5:g=-0.8")
        elif any(w in role for w in ("mother", "mom", "ammu", "আম্মু", "মা", "tender", "warm")):
            filters.append("equalizer=f=240:t=q:w=1.2:g=1.6,equalizer=f=3800:t=q:w=1.5:g=-1.0")
    room = VG.acoustic_filter_for(place)
    if room:
        filters.append(room)
    return ",".join(f for f in filters if f)


def drama_tail_seconds(sc: dict) -> float:
    """Dynamic dramatic pacing: snappy cuts on heated dialogue, emotional breath holds on sad/turning moments."""
    emo = str(sc.get("emotion") or "neutral").lower()
    if emo in ("angry", "furious", "shouting", "excited", "nervous"):
        return 0.16
    if emo in ("sad", "crying", "tender", "mysterious", "shocked"):
        return 0.44
    return 0.28


def pause_for(text: str) -> float:
    t = text.rstrip()
    for mark, sec in PAUSE_AFTER:
        if t.endswith(mark):
            return sec
    return 0.12


async def perform_segment(text: str, emotion: str, voice: str, gender: str, lang: str, base: tuple[int, int, int],
                          td: Path, idx: int) -> tuple[Path, list, str]:
    """Record one phrase. Returns (48 kHz wav, word timings, engine)."""
    r0, p0, v0 = PROSODY.get(emotion, PROSODY["neutral"])
    rate, pitch, vol = r0 + base[0], p0 + base[1], v0 + base[2]
    raw = td / f"seg{idx}.mp3"
    wav = td / f"seg{idx}.wav"
    cache_sig = f"edge|{voice}|{rate}|{pitch}|{vol}|{text}"
    cache_key = __import__("hashlib").sha1(cache_sig.encode("utf-8")).hexdigest()[:24]
    cache_wav = VE.CACHE / f"edge_{cache_key}.wav"
    cache_wds = VE.CACHE / f"edge_{cache_key}.json"
    if env("VOICE_CACHE", "on").lower() not in ("off", "0", "false", "no") and cache_wav.exists() and cache_wav.stat().st_size > 2000:
        shutil.copy(cache_wav, wav)
        cached_w = []
        if cache_wds.exists():
            try:
                cached_w = [tuple(x) for x in load_json(cache_wds, [])]
            except Exception:
                cached_w = []
        return wav, cached_w, f"edge-tts:{voice}"
    for attempt, v in enumerate(backup_voices(voice, gender, lang)):
        try:
            words = await edge_say(text, v, rate, pitch, vol, raw)
            to_wav(raw, wav, 48000)
            if env("VOICE_CACHE", "on").lower() not in ("off", "0", "false", "no") and wav.exists():
                VE.CACHE.mkdir(parents=True, exist_ok=True)
                shutil.copy(wav, cache_wav)
                save_json(cache_wds, words)
            return wav, words, f"edge-tts:{v}"
        except Exception as e:
            warn(f"edge-tts {v} failed ({str(e)[:120]})")
            await asyncio.sleep(2 + 2 * attempt)
    code = language_info(lang)[0]
    try:
        gtts_say(text, code, raw)
        to_wav(raw, wav, 48000)
        return wav, [], "gtts"
    except Exception as e:
        warn(f"gTTS failed ({str(e)[:120]})")
    try:
        raw = td / f"seg{idx}_e.wav"
        espeak_say(text, code, gender, raw)
        to_wav(raw, wav, 48000)
        return wav, [], "espeak-ng"
    except Exception as e:
        warn(f"espeak failed ({e})")
    return Path(), [], "silent"


async def voice_scene(sc: dict, who: dict | None, voice: str, lang: str, sem: asyncio.Semaphore) -> None:
    sid = sc["scene_id"]
    voice_wav = BUNDLE / f"voice_{sid}.wav"
    words: list[tuple[float, float, str]] = []
    engine, speech = "silent", 0.0
    raw_segs = [dict(x, text=speech_text.clean(x["text"], lang)) for x in (sc.get("delivery") or [])] or \
        ([{"text": sc.get("speak_text") or speech_text.clean(sc["dialogue"], lang), "emotion": sc["emotion"]}] if sc["dialogue"] else [])
    segments = []
    for seg in raw_segs:
        for phr in split_natural_phrases(seg["text"]):
            segments.append({"text": phr, "emotion": seg.get("emotion", sc["emotion"])})
    if segments:
        who = who or {"gender": "male", "_base_gender": "male", "age_group": "adult", "voice_style": "", "voice_effect": "none"}
        age_af, age_rate = age_filter(who, who.get("_base_gender", who.get("gender", "male")))
        sr, sp, sv = style_adjust(who.get("voice_style", ""))
        base = (sr + age_rate + int(who.get("_rate_offset", 0)), sp, sv)
        fx = EFFECTS.get(who.get("voice_effect", "none"), "")
        async with sem:
            with tempfile.TemporaryDirectory() as tdn:
                td = Path(tdn)
                parts, engines, t = [], [], 0.0
                for i, seg in enumerate(segments):
                    wav, w, eng = await perform_segment(seg["text"], seg.get("emotion", sc["emotion"]), voice,
                                                        who.get("_base_gender", "male"), lang, base, td, i)
                    if eng == "silent":
                        continue
                    dur = ffprobe_duration(wav)
                    if not w:
                        w = estimate_words(seg["text"], 0.05, max(0.3, dur - 0.05))
                    words += [(a + t, b + t, x) for a, b, x in w]
                    pause = pause_for(seg["text"]) if i < len(segments) - 1 else 0
                    parts.append((wav, pause))
                    engines.append(eng)
                    t += dur + pause
                if parts:
                    joined = td / "joined.wav"
                    concat_wavs(parts, joined) if len(parts) > 1 else shutil.copy(parts[0][0], joined)
                    place_hint = (sc.get("flat") or {}).get("bg_asset_id") or ((sc.get("flat") or {}).get("set") or {}).get("name", "")
                    timbre_af = character_timbre_af(who, is_narrator=(sc.get("speaker") == "narrator"), place=place_hint)
                    chain = ",".join(x for x in (age_af, timbre_af, fx) if x)
                    to_wav(joined, voice_wav, 48000, LEAD_IN, extra_af=chain)
                    speech = ffprobe_duration(voice_wav) - LEAD_IN
                    engine = engines[0] + (f" (+{len(engines) - 1} more phrase{'s' if len(engines) > 2 else ''})"
                                           if len(engines) > 1 else "")
                    if age_af or fx:
                        engine += " [" + ", ".join(x for x in (who.get("age_group") if age_af else "",
                                                               who.get("voice_effect") if fx else "") if x) + "]"
    finish_scene(sc, voice_wav, engine, speech, words)


def finish_scene(sc: dict, voice_wav: Path, engine: str, speech: float, words: list) -> None:
    """Shot length from the recording, padding, word timings - the same for every voice engine."""
    sid = sc["scene_id"]
    text = sc["dialogue"]
    if engine == "silent":
        duration = REACTION_SHOT if not text else 2.5
        if sc["route"] == "graphic" and not text:
            duration = 3.5
    else:
        duration = max(MIN_SHOT, LEAD_IN + speech + TAIL - AUDIO_OFFSET)
    if sc["route"] == "graphic":
        duration = max(duration, 3.0)
    if sc["route"] == "flat":  # flat 2D beats: tight, natural pacing like a narrated explainer
        tmpl = (sc.get("flat") or {}).get("graphic", {}).get("template", "")
        duration = (LEAD_IN + speech + drama_tail_seconds(sc)) if engine != "silent" else 2.4
        duration = max(duration, {"title_card": 3.4, "lesson_card": 4.2, "clock": 3.0, "checklist": 3.2,
                                  "phone_chat": 3.2, "bricks": 3.0, "compare": 3.4}.get(tmpl, 1.7))
    chunks = max(1, math.ceil((duration + AUDIO_OFFSET) / S2V_CHUNK_SECONDS))
    total = chunks * S2V_CHUNK_SECONDS
    if engine == "silent":
        silent_wav(voice_wav, total, 48000)
    else:
        tmp = voice_wav.with_suffix(".tmp.wav")
        to_wav(voice_wav, tmp, 48000, 0, total)
        tmp.replace(voice_wav)
    lips_move = engine != "silent" and sc["speaker"] in sc["characters"]
    shift = LEAD_IN - AUDIO_OFFSET
    if sc["route"] == "flat":
        shift = LEAD_IN
    sc.update({"voice": engine, "voice_wav": voice_wav.name, "lips_move": lips_move,
               "speech_seconds": round(speech, 3), "duration": round(duration, 3), "chunks": chunks,
               "words": [[round(a + shift, 3), round(b + shift, 3), w] for a, b, w in words]})
    log(f"{sid}: {engine[:60]:60} {duration:5.2f}s")


# ---------------------------------------------------------------------------------------------
# Gemini voices: every line recorded on its own with its delivery style
# ---------------------------------------------------------------------------------------------
def acting_for(sc: dict) -> str:
    a = str(sc.get("acting") or "").strip()
    emo = sc.get("emotion", "neutral")
    return a or {"neutral": "natural, conversational", "serious": "serious, measured", "mysterious": "low, mysterious, slow",
                 "excited": "excited, energetic", "happy": "happy, smiling", "sad": "sad, quiet", "angry": "angry, sharp",
                 "shouting": "shouting", "whispering": "whispering", "scared": "scared, trembling", "shocked": "shocked, breathless",
                 "worried": "worried, hesitant", "proud": "proud, confident", "confident": "confident, clear",
                 "tender": "gentle, tender", "hopeful": "warm, hopeful", "sarcastic": "dry, sarcastic", "nervous": "nervous, quick",
                 "laughing": "laughing", "crying": "crying, broken", "surprised": "surprised"}.get(emo, emo)


def gemini_record(manifest: dict, lang: str) -> bool:
    """Record every line with Gemini voices (one request per line, a few at a time). False = use the backup voices."""
    from concurrent.futures import ThreadPoolExecutor
    cfg = load_config()
    key = env("GEMINI_API_KEY")
    if not key or cfg.get("voice_engine", "auto") == "microsoft":
        manifest["gemini_voice_why"] = "no GEMINI_API_KEY" if not key else "voice_engine is set to microsoft"
        return False
    gv = VG.GeminiVoice(key, lang)
    if not gv.list_models():
        manifest["gemini_voice_why"] = gv.fatal or "no Gemini voice model is available for your key"
        manifest["gemini_voice_errors"] = gv.errors
        return False
    cast = {c["id"]: c for c in manifest["cast"]}
    remembered = {c["id"]: c.get("voice_gemini", "") for c in manifest["cast"]}
    voices = VG.cast_voices(manifest["cast"], cfg.get("narrator_style", ""), remembered, cfg.get("gemini_narrator_voice", ""))
    nar_style = cfg.get("narrator_delivery", "") or VG.NARRATOR_STYLE
    out_dir = BUNDLE / "gemini_voice"
    out_dir.mkdir(parents=True, exist_ok=True)
    todo = [sc for sc in manifest["scenes"] if sc["dialogue"]]
    results: dict[str, Path] = {}
    t0 = time.time()

    def one(sc: dict) -> bool:
        spk = sc["speaker"] if sc["speaker"] in cast else "narrator"
        if spk == "narrator":
            style = VG.style_for(acting_for(sc), True, nar_style)
        else:
            style = VG.drama_delivery_style(cast.get(spk), emotion=sc.get("emotion", ""), acting=acting_for(sc), is_narrator=False)
        wav = out_dir / f"{sc['scene_id']}.wav"
        if gv.fatal:
            return False
        ok = VE.cached("gemini", voices[spk], style, sc["speak_text"] or sc["dialogue"], wav, gv.record)
        if ok:
            results[sc["scene_id"]] = wav
        return ok

    # the first line alone: if Gemini voices do not work at all we know at once (and waste nothing)
    first_ok = one(todo[0]) if todo else True
    if first_ok and len(todo) > 1:
        with ThreadPoolExecutor(max_workers=max(1, int(env("GEMINI_TTS_PARALLEL", "3") or 3))) as ex:
            oks = list(ex.map(one, todo[1:]))
    else:
        oks = []
    if not first_ok or not all(oks):
        missing = len(todo) - len(results)
        manifest["gemini_voice_why"] = gv.fatal or f"Gemini voices could not record {missing} of {len(todo)} lines after {gv.requests} requests"
        manifest["gemini_voice_errors"] = gv.errors
        warn(manifest["gemini_voice_why"] + " - using the Microsoft voices for the whole video. First errors:\n  " + "\n  ".join(gv.errors[:6]))
        return False
    log(f"Gemini voices recorded {len(todo)} lines with {gv.requests} requests in {time.time() - t0:.0f}s "
        f"(formats: {', '.join(f'{m}={v}' for m, v in gv.variant.items())})")
    for sc in manifest["scenes"]:
        voice_wav = BUNDLE / f"voice_{sc['scene_id']}.wav"
        src = results.get(sc["scene_id"])
        if src is None:
            finish_scene(sc, voice_wav, "silent", 0.0, [])
            continue
        who = cast.get(sc["speaker"]) or {}
        fx = EFFECTS.get(who.get("voice_effect", "none"), "") if who.get("voice_effect") not in (None, "none") else ""
        place_hint = (sc.get("flat") or {}).get("bg_asset_id") or ((sc.get("flat") or {}).get("set") or {}).get("name", "")
        room_af = VG.acoustic_filter_for(place_hint)
        to_wav(src, voice_wav, 48000, LEAD_IN, extra_af=",".join(x for x in (room_af, fx) if x))
        speech = ffprobe_duration(voice_wav) - LEAD_IN
        words = VG.voiced_words(src, sc["dialogue"])
        finish_scene(sc, voice_wav, f"gemini:{voices[sc['speaker'] if sc['speaker'] in cast else 'narrator']}", speech, words)
    manifest["voices_gemini"] = voices
    manifest["gemini_voice_formats"] = gv.variant
    return True


def engine_record(manifest: dict, lang: str, eng) -> bool:
    """Record EVERY line with one of the extra engines (Gemini Live, ElevenLabs, Sarvam, local models). All or nothing."""
    from concurrent.futures import ThreadPoolExecutor
    cfg = load_config()
    cast = {c["id"]: c for c in manifest["cast"]}
    gem = VG.cast_voices(manifest["cast"], cfg.get("narrator_style", ""), {c["id"]: c.get("voice_gemini", "") for c in manifest["cast"]},
                         cfg.get("gemini_narrator_voice", ""))
    voices = gem if eng.name == "gemini_live" else eng.voices(manifest["cast"], gem)
    nar_style = cfg.get("narrator_delivery", "") or VG.NARRATOR_STYLE
    out_dir = BUNDLE / f"{eng.name}_voice"
    out_dir.mkdir(parents=True, exist_ok=True)
    todo = [sc for sc in manifest["scenes"] if sc["dialogue"]]
    results: dict[str, Path] = {}

    def one(sc: dict) -> bool:
        if eng.fatal:
            return False
        spk = sc["speaker"] if sc["speaker"] in cast else "narrator"
        if spk == "narrator":
            style = VG.style_for(acting_for(sc), True, nar_style)
        else:
            style = VG.drama_delivery_style(cast.get(spk), emotion=sc.get("emotion", ""), acting=acting_for(sc), is_narrator=False)
        wav = out_dir / f"{sc['scene_id']}.wav"
        ok = eng.cached_record(sc["speak_text"] or sc["dialogue"], voices.get(spk) or voices["narrator"], style, wav)
        if ok:
            results[sc["scene_id"]] = wav
        return ok

    t0 = time.time()
    first_ok = one(todo[0]) if todo else True
    oks = list(ThreadPoolExecutor(max_workers=eng.parallel).map(one, todo[1:])) if first_ok and len(todo) > 1 else []
    if not first_ok or not all(oks):
        warn(f"{eng.name} voices could not record every line ({len(results)}/{len(todo)}): {eng.fatal or (eng.errors[-1] if eng.errors else '')}")
        return False
    log(f"{eng.name} voices recorded {len(todo)} lines in {time.time() - t0:.0f}s ({eng.requests} requests)")
    for sc in manifest["scenes"]:
        voice_wav = BUNDLE / f"voice_{sc['scene_id']}.wav"
        src = results.get(sc["scene_id"])
        if src is None:
            finish_scene(sc, voice_wav, "silent", 0.0, [])
            continue
        who = cast.get(sc["speaker"]) or {}
        fx = EFFECTS.get(who.get("voice_effect", "none"), "") if who.get("voice_effect") not in (None, "none") else ""
        polished = src.with_suffix(".polish.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af", VG.POLISH, str(polished)], capture_output=True)
        to_wav(polished if polished.exists() else src, voice_wav, 48000, LEAD_IN, extra_af=fx)
        speech = ffprobe_duration(voice_wav) - LEAD_IN
        words = VG.voiced_words(src, sc["dialogue"])
        spk = sc["speaker"] if sc["speaker"] in cast else "narrator"
        finish_scene(sc, voice_wav, f"{eng.name}:{voices.get(spk) or voices['narrator']}", speech, words)
    manifest["voices"] = {k: f"{eng.name}:{v}" for k, v in voices.items()}
    manifest["voice_engine"] = eng.name
    manifest["voice_note"] = f"{eng.name} - " + ", ".join(sorted(set(voices.values())))[:200]
    return True


async def main_async() -> None:
    manifest = load_json(BUNDLE / "manifest.json")
    lang = manifest["settings"]["language"]
    for sc in manifest["scenes"]:
        sc["speak_text"] = speech_text.clean(sc["dialogue"], lang) if sc["dialogue"] else ""
    if gemini_record(manifest, lang):
        manifest["voices"] = {k: f"gemini:{v}" for k, v in manifest["voices_gemini"].items()}
        manifest["voice_engine"] = "gemini"
        manifest["voice_note"] = "gemini - " + ", ".join(sorted(set(manifest["voices_gemini"].values())))
        finish_manifest(manifest)
        return
    # the next engines, each one for the WHOLE video (never a mix of voices)
    tried = []
    if load_config().get("voice_engine", "auto") != "microsoft":
        for eng in VE.chain(load_config().get("voice_engine_backups", "auto"), lang, env("GEMINI_API_KEY")):
            ok, why = eng.ready()
            if not ok:
                tried.append(f"{eng.name}: {why}")
                continue
            if engine_record(manifest, lang, eng):
                manifest["voice_note"] += f" (Gemini TTS: {manifest.get('gemini_voice_why', 'unavailable')})"
                finish_manifest(manifest)
                return
            tried.append(f"{eng.name}: {eng.fatal or (eng.errors[-1] if eng.errors else 'failed')}")
    if tried:
        manifest["gemini_voice_why"] = (manifest.get("gemini_voice_why") or "Gemini TTS unavailable") + " | " + " | ".join(tried)
    manifest["voice_engine"] = "microsoft"
    voices = assign_voices(manifest)
    cast = {c["id"]: c for c in manifest["cast"]}
    manifest["voices"] = voices
    log("Voice cast: " + ", ".join(f"{cast[k]['name'] if k in cast else k} ({cast[k].get('age_group', '') if k in cast else 'narrator'})"
                                  f"={v}" for k, v in voices.items()))
    narrator = {"gender": "male", "_base_gender": "male", "age_group": "adult",
                "voice_style": "warm, calm, clear", "voice_effect": "none"}
    sem = asyncio.Semaphore(4)
    await asyncio.gather(*[
        voice_scene(sc, cast.get(sc["speaker"], narrator if sc["speaker"] == "narrator" else None),
                    voices.get(sc["speaker"], voices["narrator"]), lang, sem)
        for sc in manifest["scenes"]])
    engines = {sc["voice"].split(":")[0] for sc in manifest["scenes"] if sc["dialogue"]}
    if engines - {"edge-tts"}:
        warn(f"Some lines used backup voices: {sorted(engines)}")
    why = manifest.get("gemini_voice_why") or "Gemini voices unavailable"
    if engines <= {"edge-tts"}:
        manifest["voice_note"] = f"microsoft (backup: {why})"
    elif "edge-tts" in engines:
        manifest["voice_note"] = f"microsoft with some eSpeak lines (backup: {why}; Microsoft voices were busy)"
    else:
        manifest["voice_engine"] = "espeak"
        manifest["voice_note"] = f"eSpeak placeholder ({why}; Microsoft voices unreachable) - run again"
    finish_manifest(manifest)


def finish_manifest(manifest: dict) -> None:
    for c in manifest["cast"]:  # keep only what later steps need
        c.pop("_child_voice", None)
    manifest["story_seconds"] = round(sum(sc["duration"] for sc in manifest["scenes"]), 2)
    manifest["render_chunks"] = sum(sc["chunks"] for sc in manifest["scenes"] if sc["route"] == "s2v")
    save_json(BUNDLE / "manifest.json", manifest)
    log(f"Voice track ready: {manifest['story_seconds']:.1f}s of story")


def main() -> None:
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
