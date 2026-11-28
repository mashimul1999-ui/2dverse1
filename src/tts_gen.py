"""
STEP 2 - Voice actors, acting and timing.

For every shot this creates:
  * voice_sXX.wav - studio-quality 48 kHz performance for the film
  * lip_sXX.wav   - 16 kHz copy for the lip-sync AI (silent when the on-screen character only listens)
  * word timings  - for perfectly timed subtitles
and works out how long every shot must be, so no line is ever cut off.

What makes the voices sound alive:
  * AGE-CORRECT CASTING: children, teens, adults and elders get different voices and a natural
    "younger / older" pitch-and-formant change (a teenage boy no longer sounds like a 40-year-old man)
  * EMOTION PER PHRASE: a line can switch feelings mid-way ("We did it!" excited -> "but where's the cat?" worried);
    each part gets its own speed, pitch and loudness, with natural pauses from the punctuation
  * PERSONALITY: "deep", "fast", "slow", "soft", "loud" in a character's voice style shape the delivery
  * VOICE EFFECTS for non-human characters: robot, monster, tiny creature, giant, radio, ghost, alien, echo, old record

Voices (all free, no account): Microsoft Edge neural voices -> Google voice -> offline eSpeak.
"""
from __future__ import annotations

import asyncio
import math
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (AUDIO_OFFSET, BUNDLE, LEAD_IN, MIN_SHOT, REACTION_SHOT, S2V_CHUNK_SECONDS, TAIL,  # noqa: E402
                    ffprobe_duration, language_info, language_key, load_config, load_json, log, run, save_json,
                    voice_locale, warn)

# emotion: (rate %, pitch Hz, volume %)
PROSODY = {
    "neutral": (0, 0, 0), "happy": (4, 8, 0), "excited": (12, 18, 10), "amused": (3, 6, 0), "laughing": (8, 14, 5),
    "sad": (-14, -10, -12), "crying": (-12, -6, -10), "angry": (8, -4, 18), "furious": (12, -2, 25),
    "scared": (10, 14, -5), "terrified": (16, 22, 0), "surprised": (6, 20, 6), "shocked": (2, 24, 10),
    "confused": (-6, 6, 0), "serious": (-6, -6, 0), "sarcastic": (-8, -5, 0), "whispering": (-10, -6, -35),
    "worried": (-2, 8, -5), "confident": (0, -3, 8), "tender": (-10, -3, -12), "proud": (2, 4, 8),
    "disgusted": (-6, -8, 0), "bored": (-16, -10, -10), "nervous": (10, 10, -6), "hopeful": (0, 8, 0),
    "shouting": (6, 6, 30), "mysterious": (-12, -8, -10),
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
    """(ffmpeg filter, extra rate %) that makes a voice sound the right age."""
    ag, g = c.get("age_group", "adult"), c.get("gender", "male")
    if ag == "child":
        if c.get("_child_voice"):
            return "", 4
        return ("rubberband=pitch=1.16" if base_gender == "female" else "rubberband=pitch=1.3"), 6
    if ag == "teen":
        return ("rubberband=pitch=1.14" if g == "male" else "rubberband=pitch=1.06"), 5
    if ag == "elder":
        return "rubberband=pitch=0.93,vibrato=f=4.5:d=0.035", -9
    return "", 0


def style_adjust(style: str) -> tuple[int, int, int]:
    s = (style or "").lower()
    rate = 8 if "fast" in s or "energetic" in s else (-8 if "slow" in s or "calm" in s else 0)
    pitch = -8 if "deep" in s or "low" in s else (8 if "high" in s or "squeaky" in s else 0)
    vol = 10 if "loud" in s or "booming" in s else (-10 if "soft" in s or "quiet" in s else 0)
    return rate, pitch, vol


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
        if want and (overrides.get(c["id"]) or (native_ok and c.get("age_group", "adult") == "adult")):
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
    for attempt, v in enumerate(backup_voices(voice, gender, lang)):
        try:
            words = await edge_say(text, v, rate, pitch, vol, raw)
            to_wav(raw, wav, 48000)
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
    voice_wav, lip_wav = BUNDLE / f"voice_{sid}.wav", BUNDLE / f"lip_{sid}.wav"
    words: list[tuple[float, float, str]] = []
    engine, speech = "silent", 0.0
    segments = sc.get("delivery") or ([{"text": sc["dialogue"], "emotion": sc["emotion"]}] if sc["dialogue"] else [])
    if segments:
        who = who or {"gender": "male", "_base_gender": "male", "age_group": "adult", "voice_style": "", "voice_effect": "none"}
        age_af, age_rate = age_filter(who, who.get("_base_gender", who.get("gender", "male")))
        sr, sp, sv = style_adjust(who.get("voice_style", ""))
        base = (sr + age_rate, sp, sv)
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
                    chain = ",".join(x for x in (age_af, fx) if x)
                    to_wav(joined, voice_wav, 48000, LEAD_IN, extra_af=chain)
                    speech = ffprobe_duration(voice_wav) - LEAD_IN
                    engine = engines[0] + (f" (+{len(engines) - 1} more phrase{'s' if len(engines) > 2 else ''})"
                                           if len(engines) > 1 else "")
                    if age_af or fx:
                        engine += " [" + ", ".join(x for x in (who.get("age_group") if age_af else "",
                                                               who.get("voice_effect") if fx else "") if x) + "]"
    text = sc["dialogue"]
    if engine == "silent":
        duration = REACTION_SHOT if not text else 2.5
        if sc["route"] == "graphic" and not text:
            duration = 3.5
    else:
        duration = max(MIN_SHOT, LEAD_IN + speech + TAIL - AUDIO_OFFSET)
    if sc["route"] == "graphic":
        duration = max(duration, 3.0)
    chunks = max(1, math.ceil((duration + AUDIO_OFFSET) / S2V_CHUNK_SECONDS))
    total = chunks * S2V_CHUNK_SECONDS
    if engine == "silent":
        silent_wav(voice_wav, total, 48000)
    else:
        tmp = voice_wav.with_suffix(".tmp.wav")
        to_wav(voice_wav, tmp, 48000, 0, total)
        tmp.replace(voice_wav)
    lips_move = engine != "silent" and sc["speaker"] in sc["characters"]
    if lips_move:
        to_wav(voice_wav, lip_wav, 16000, 0, total)
    else:
        silent_wav(lip_wav, total, 16000)
    shift = LEAD_IN - AUDIO_OFFSET  # scene time = voice time + lead-in - offset
    sc.update({"voice": engine, "voice_wav": voice_wav.name, "lip_audio": lip_wav.name, "lips_move": lips_move,
               "speech_seconds": round(speech, 3), "duration": round(duration, 3), "chunks": chunks,
               "words": [[round(a + shift, 3), round(b + shift, 3), w] for a, b, w in words]})
    log(f"{sid}: {engine[:60]:60} {duration:5.2f}s")


async def main_async() -> None:
    manifest = load_json(BUNDLE / "manifest.json")
    lang = manifest["settings"]["language"]
    voices = assign_voices(manifest)
    cast = {c["id"]: c for c in manifest["cast"]}
    manifest["voices"] = voices
    log("Voice cast: " + ", ".join(f"{cast[k]['name'] if k in cast else k} ({cast[k].get('age_group', '') if k in cast else 'narrator'})"
                                  f"={v}" for k, v in voices.items()))
    narrator = {"gender": "male", "_base_gender": "male", "age_group": "adult",
                "voice_style": "warm, clear", "voice_effect": "none"}
    sem = asyncio.Semaphore(4)
    await asyncio.gather(*[
        voice_scene(sc, cast.get(sc["speaker"], narrator if sc["speaker"] == "narrator" else None),
                    voices.get(sc["speaker"], voices["narrator"]), lang, sem)
        for sc in manifest["scenes"]])
    engines = {sc["voice"].split(":")[0] for sc in manifest["scenes"] if sc["dialogue"]}
    if engines - {"edge-tts"}:
        warn(f"Some lines used backup voices: {sorted(engines)}")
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
