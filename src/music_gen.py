"""
Background music - 100% free and copyright-safe.

If you put your own music files (mp3/wav/m4a/ogg) into assets/music/ (or into a mood
sub-folder such as assets/music/comedic/), one of them is used. Good free source:
YouTube Studio -> Audio Library.

Otherwise an original soundtrack is COMPOSED here by code (chords, bass, melody plucks,
soft drums, reverb) in the mood the screenwriter chose - so there is never a copyright claim.
"""
from __future__ import annotations

import hashlib
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import MUSIC_DIR, log, run  # noqa: E402

SR = 48000
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}

# mood: (key root, scale type, bpm, progression in scale degrees, layers)
MOODS = {
    "uplifting":  ("C", "major", 100, [1, 5, 6, 4], {"arp": 1, "kick": 1, "hat": 1}),
    "comedic":    ("F", "major", 116, [1, 6, 2, 5], {"pluck": 1, "tick": 1, "bass_bounce": 1}),
    "tense":      ("A", "minor", 84,  [1, 1, 6, 5], {"pulse": 1, "kick": 1}),
    "sad":        ("D", "minor", 68,  [1, 6, 3, 7], {"bell": 1}),
    "mysterious": ("E", "minor", 76,  [1, 4, 6, 5], {"bell": 1, "pulse": 1}),
    "calm":       ("G", "major", 80,  [1, 3, 4, 1], {"arp": 1}),
    "epic":       ("D", "minor", 96,  [1, 6, 3, 7], {"pulse": 1, "kick": 1, "boom": 1}),
}
SCALES = {"major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10]}


def midi_hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def chord(root: str, scale: str, degree: int, octave: int = 4) -> list[int]:
    sc = SCALES[scale]
    base = 12 * (octave + 1) + NOTE[root]
    idx = degree - 1
    return [base + sc[(idx + k) % 7] + 12 * ((idx + k) // 7) for k in (0, 2, 4)]


def env_adsr(n: int, a: float, d: float, s: float, r: float) -> np.ndarray:
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    s_n = max(0, n - a_n - d_n - r_n)
    e = np.concatenate([np.linspace(0, 1, max(1, a_n)), np.linspace(1, s, max(1, d_n)),
                        np.full(s_n, s), np.linspace(s, 0, max(1, r_n))])
    return e[:n] if len(e) >= n else np.pad(e, (0, n - len(e)))


def saw(f: float, n: int, harmonics: int = 10, phase: float = 0.0) -> np.ndarray:
    t = np.arange(n) / SR
    out = np.zeros(n)
    for h in range(1, harmonics + 1):
        if f * h > SR / 2.5:
            break
        out += np.sin(2 * np.pi * f * h * t + phase * h) / h
    return out


def lowpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    spec = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1 / SR)
    spec *= 1 / np.sqrt(1 + (freqs / cutoff) ** 4)
    return np.fft.irfft(spec, len(x))


def pluck(f: float, n: int, decay: float = 3.0, bright: int = 6) -> np.ndarray:
    t = np.arange(n) / SR
    tone = sum(np.sin(2 * np.pi * f * h * t) * (0.6 ** (h - 1)) * np.exp(-t * decay * h) for h in range(1, bright))
    return tone * np.minimum(1, t * 400)


def bell(f: float, n: int) -> np.ndarray:
    t = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dcy)
               for r, a, dcy in ((1, 1, 1.6), (2.76, 0.35, 3.0), (5.4, 0.15, 6.0))) * np.minimum(1, t * 300)


def kick(n: int) -> np.ndarray:
    t = np.arange(n) / SR
    f = 50 + 70 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def noise_hit(n: int, rng: np.random.Generator, decay: float, hp: bool = True) -> np.ndarray:
    x = rng.standard_normal(n)
    if hp:
        x = np.diff(x, prepend=0)
    return x * np.exp(-np.arange(n) / SR * decay)


def place(buf: np.ndarray, sig: np.ndarray, start: int, gain: float) -> None:
    start %= len(buf)
    end = min(len(buf), start + len(sig))
    buf[start:end] += sig[:end - start] * gain
    rest = len(sig) - (end - start)
    if rest > 0:  # wrap around -> seamless loop
        buf[:rest] += sig[end - start:] * gain


def circular_reverb(x: np.ndarray, rng: np.random.Generator, seconds: float = 1.6, mix: float = 0.28) -> np.ndarray:
    n = len(x)
    ir_n = int(seconds * SR)
    ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR * (6.9 / seconds))
    ir = lowpass(np.pad(ir, (0, max(0, n - ir_n)))[:n], 5000)
    wet = np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(ir), n)
    wet /= (np.abs(wet).max() + 1e-9)
    return (1 - mix) * x / (np.abs(x).max() + 1e-9) + mix * wet


def compose_loop(mood: str, seed: int, full: bool) -> np.ndarray:
    root, scale, bpm, prog, layers = MOODS.get(mood, MOODS["calm"])
    rng = np.random.default_rng(seed)
    beat = 60 / bpm
    bar_n = int(4 * beat * SR)
    n = bar_n * len(prog) * 2  # 8 bars
    L, R = np.zeros(n), np.zeros(n)
    for bar in range(len(prog) * 2):
        deg = prog[bar % len(prog)]
        notes = chord(root, scale, deg, 4)
        s0 = bar * bar_n
        # pad
        for k, m in enumerate(notes):
            f = midi_hz(m)
            sig = (saw(f * 1.003, bar_n, 8, 0.3 * k) + saw(f * 0.997, bar_n, 8, 1.1 * k)) * env_adsr(bar_n, 0.5, 0.4, 0.8, 0.6)
            sig = lowpass(sig, 1600 if mood in ("sad", "mysterious", "calm") else 2400)
            place(L, sig, s0, 0.10 * (1.1 if k == 0 else 0.9))
            place(R, sig, s0 + int(0.012 * SR), 0.10 * (0.9 if k == 0 else 1.1))
        # bass
        bass_f = midi_hz(notes[0] - 24)
        steps = 8 if "bass_bounce" in layers else (4 if mood in ("tense", "epic", "uplifting") else 2)
        for st in range(steps):
            ln = int(4 * beat * SR / steps)
            sig = (np.sin(2 * np.pi * bass_f * np.arange(ln) / SR) + 0.3 * np.sin(4 * np.pi * bass_f * np.arange(ln) / SR))
            sig *= env_adsr(ln, 0.01, 0.15, 0.6, 0.08)
            place(L, sig, s0 + st * ln, 0.12)
            place(R, sig, s0 + st * ln, 0.12)
        if not full:
            continue
        sixteenth = int(beat / 4 * SR)
        if "arp" in layers or "pluck" in layers:
            pattern = [0, 1, 2, 1, 0, 2, 1, 2] if "arp" in layers else [0, -1, 2, -1, 1, -1, 2, 0]
            for i in range(16 if "arp" in layers else 8):
                idx = pattern[i % len(pattern)]
                if idx < 0:
                    continue
                m = notes[idx] + 12
                step = sixteenth * (1 if "arp" in layers else 2)
                sig = pluck(midi_hz(m), int(0.6 * SR), decay=5 if "pluck" in layers else 3)
                pan = 0.35 + 0.3 * rng.random()
                place(L, sig, s0 + i * step, 0.07 * (1 - pan) * 2)
                place(R, sig, s0 + i * step, 0.07 * pan * 2)
        if "bell" in layers and bar % 2 == 0:
            for i in range(2):
                m = notes[int(rng.integers(0, 3))] + 12
                sig = bell(midi_hz(m), int(2.5 * SR))
                place(L, sig, s0 + i * 2 * int(beat * SR), 0.06)
                place(R, sig, s0 + i * 2 * int(beat * SR) + 400, 0.06)
        if "pulse" in layers:
            for i in range(8):
                sig = pluck(midi_hz(notes[0]), int(0.25 * SR), decay=14, bright=4)
                place(L, sig, s0 + i * 2 * sixteenth, 0.05)
                place(R, sig, s0 + i * 2 * sixteenth, 0.05)
        if "kick" in layers:
            for b in (0, 2) if mood != "uplifting" else (0, 1, 2, 3):
                place(L, kick(int(0.4 * SR)), s0 + b * int(beat * SR), 0.22)
                place(R, kick(int(0.4 * SR)), s0 + b * int(beat * SR), 0.22)
        if "boom" in layers and bar % 4 == 0:
            place(L, kick(int(1.2 * SR)) * 1.3, s0, 0.3)
            place(R, kick(int(1.2 * SR)) * 1.3, s0, 0.3)
        if "hat" in layers or "tick" in layers:
            for i in range(8):
                if "tick" in layers and i % 2 == 0:
                    continue
                sig = noise_hit(int(0.05 * SR), rng, 90)
                place(L, sig, s0 + i * 2 * sixteenth, 0.025)
                place(R, sig, s0 + i * 2 * sixteenth, 0.03)
    L = circular_reverb(L, rng)
    R = circular_reverb(R, np.random.default_rng(seed + 1))
    st = np.stack([L, R], axis=1)
    return st / (np.abs(st).max() + 1e-9) * 0.89


def write_wav(path: Path, data: np.ndarray) -> None:
    pcm = (np.clip(data, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def user_track(mood: str, seed: int) -> Path | None:
    exts = {".mp3", ".wav", ".m4a", ".ogg", ".flac"}
    for folder in (MUSIC_DIR / mood, MUSIC_DIR):
        if folder.is_dir():
            files = sorted(p for p in folder.iterdir() if p.suffix.lower() in exts)
            if files:
                return files[seed % len(files)]
    return None


def make_music(mood: str, seconds: float, out: Path, seed_text: str, prefer_user: bool = True) -> str:
    seed = int(hashlib.md5(seed_text.encode()).hexdigest()[:8], 16)
    own = user_track(mood, seed) if prefer_user else None
    if own:
        log(f"Music: using your track {own.name}")
        run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", own, "-t", f"{seconds:.2f}",
             "-ac", "2", "-ar", str(SR), "-af", f"afade=t=in:d=1.5,afade=t=out:st={max(0, seconds - 3):.2f}:d=3",
             out])
        return f"your track: {own.name}"
    log(f"Music: composing an original {mood} soundtrack")
    a = compose_loop(mood, seed, full=False)
    b = compose_loop(mood, seed, full=True)
    total_n = int(seconds * SR)
    parts, length, i = [], 0, 0
    while length < total_n:
        part = a if i == 0 or (i % 4 == 3) else b
        parts.append(part)
        length += len(part)
        i += 1
    song = np.concatenate(parts)[:total_n]
    fade_in, fade_out = int(1.5 * SR), int(min(3.0, seconds / 4) * SR)
    song[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    song[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
    write_wav(out, song)
    return f"original {mood} score (generated)"



def piano_note(f: float, n: int, decay: float = 2.1) -> np.ndarray:
    """Warm felt-piano synthesis: soft hammer transient + rich low harmonics + natural sustain decay."""
    t = np.arange(n) / SR
    tone = (
        1.00 * np.sin(2 * np.pi * f * t) * np.exp(-t * decay)
        + 0.42 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * decay * 1.45)
        + 0.16 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t * decay * 2.1)
        + 0.06 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * decay * 2.8)
    )
    attack = np.minimum(1.0, t * 140)
    return lowpass(tone * attack, 2600)


def strings_pad(notes: list[int], n: int) -> np.ndarray:
    """Lush slow-bowed cello/strings ensemble pad for emotional & payoff acts."""
    out = np.zeros(n)
    env = env_adsr(n, 0.9, 0.4, 0.82, 0.9)
    for k, m in enumerate(notes):
        f = midi_hz(m)
        det = 1.0025 if k % 2 else 0.9975
        out += (saw(f * det, n, 7, 0.4 * k) + saw(f / det, n, 7, 1.3 * k)) * 0.18
    return lowpass(out * env, 1450)


def compose_emotional_piano_loop(seed: int, minor: bool = True) -> np.ndarray:
    """Stripped-back solo felt piano + gentle cello swell (Act 3 night confession / emotional turning point)."""
    rng = np.random.default_rng(seed + 31)
    root, scale, bpm = ("D", "minor", 66) if minor else ("G", "major", 74)
    prog = [1, 6, 3, 7] if minor else [1, 5, 6, 4]
    beat = 60 / bpm
    bar_n = int(4 * beat * SR)
    n = bar_n * len(prog) * 2
    L, R = np.zeros(n), np.zeros(n)
    for bar in range(len(prog) * 2):
        deg = prog[bar % len(prog)]
        ch = chord(root, scale, deg, 4)
        s0 = bar * bar_n
        # Warm cello root swell underneath
        st_sig = strings_pad([ch[0] - 12, ch[2] - 12], bar_n)
        place(L, st_sig, s0, 0.22)
        place(R, st_sig, s0 + int(0.015 * SR), 0.22)
        # Expressive sparse felt-piano arpeggio with gentle human velocity variation
        arp_seq = [ch[0] - 12, ch[1], ch[2], ch[0] + 12, ch[2], ch[1]]
        for idx, m in enumerate(arp_seq):
            pos = s0 + int((idx * 0.65) * beat * SR)
            vel = 0.20 + 0.06 * rng.random()
            pn = piano_note(midi_hz(m), int(2.6 * SR), decay=1.8 if minor else 2.2)
            pan = 0.35 + 0.3 * (idx / max(1, len(arp_seq) - 1))
            place(L, pn, pos, vel * (1.2 - pan))
            place(R, pn, pos, vel * (0.2 + pan))
    L = circular_reverb(L, rng, seconds=2.2, mix=0.36)
    R = circular_reverb(R, np.random.default_rng(seed + 32), seconds=2.2, mix=0.36)
    st = np.stack([L, R], axis=1)
    return st / (np.abs(st).max() + 1e-9) * 0.85


def compose_drama_score(
    acts_timeline: list[tuple[float, float, str]],
    total_seconds: float,
    out: Path,
    seed_text: str,
    prefer_user: bool = True,
) -> str:
    """v8 Act-Driven Dynamic Score: smoothly crossfades musical intensity across story acts
    (tense hook -> warm story -> stripped emotional piano -> triumphant strings payoff)."""
    seed = int(hashlib.md5(seed_text.encode()).hexdigest()[:8], 16)
    # Optional multi-mood user stem check
    if prefer_user:
        own = user_track("emotional_piano", seed) or user_track("tense", seed)
        if own:
            log(f"Music: using your drama stem {own.name}")
            run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", own, "-t", f"{total_seconds:.2f}",
                 "-ac", "2", "-ar", str(SR), "-af", f"afade=t=in:d=1.2,afade=t=out:st={max(0, total_seconds - 2.8):.2f}:d=2.8", out])
            return f"your drama track: {own.name}"

    log("Music: composing v8 act-driven cinematic drama score (cello tension -> felt piano -> warm strings)")
    total_n = max(SR, int(total_seconds * SR))
    cache_loops: dict[str, np.ndarray] = {}

    def get_loop(style: str) -> np.ndarray:
        if style not in cache_loops:
            if style == "emotional_piano":
                cache_loops[style] = compose_emotional_piano_loop(seed, minor=True)
            elif style == "triumph_piano":
                cache_loops[style] = compose_emotional_piano_loop(seed + 7, minor=False)
            else:
                cache_loops[style] = compose_loop(style if style in MOODS else "calm", seed, full=(style in ("tense", "uplifting", "epic")))
        return cache_loops[style]

    song = np.zeros((total_n, 2), dtype=np.float64)
    xf_n = int(1.1 * SR)

    for seg_i, (t_start, t_end, act_key) in enumerate(acts_timeline):
        a = max(0, int(t_start * SR))
        b = min(total_n, int((t_end + 1.1) * SR))
        if b <= a:
            continue
        if "hook" in act_key or "conflict" in act_key:
            style = "tense"
        elif "bottom" in act_key or "turn" in act_key or "night" in act_key:
            style = "emotional_piano"
        elif "payoff" in act_key or "comeback" in act_key:
            style = "triumph_piano"
        else:
            style = "calm"
        lp = get_loop(style)
        seg_n = b - a
        reps = int(np.ceil(seg_n / len(lp)))
        seg = np.tile(lp, (reps, 1))[:seg_n].copy()
        # Crossfade edges smoothly
        fi = min(xf_n if seg_i > 0 else int(0.8 * SR), seg_n // 2)
        fo = min(xf_n, seg_n // 2)
        if fi > 1:
            seg[:fi] *= np.linspace(0, 1, fi)[:, None]
        if fo > 1:
            seg[-fo:] *= np.linspace(1, 0, fo)[:, None]
        song[a:b] += seg

    peak = np.abs(song).max()
    if peak > 1e-6:
        song = song / peak * 0.86
    fade_out = int(min(2.8, total_seconds / 4) * SR)
    if fade_out > 1:
        song[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
    write_wav(out, song)
    return "v8 act-driven cinema score (felt piano + strings + tension)"


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "comedic"
    print(make_music(m, float(sys.argv[2]) if len(sys.argv) > 2 else 30, Path(f"music_{m}.wav"), "test"))
