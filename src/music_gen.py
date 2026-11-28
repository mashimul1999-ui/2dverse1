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


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "comedic"
    print(make_music(m, float(sys.argv[2]) if len(sys.argv) > 2 else 30, Path(f"music_{m}.wav"), "test"))
