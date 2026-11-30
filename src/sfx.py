"""
Sound design: sound effects and background ambience.

For every sound cue the director wrote ("ceramic plate falls and shatters on a tile floor"),
the best available free source is used, in this order:
  1. your own files in assets/sfx/ (file name words are matched, e.g. "plate_smash.wav")
  2. Freesound.org CC0 recordings (optional free key in the FREESOUND_API_KEY secret)
  3. the built-in synthesizer (whooshes, pops, impacts, glass breaks, thunder, rain, wind,
     fire, footsteps, knocks, heartbeats, boings, record scratches, chimes, beeps ...)
"""
from __future__ import annotations

import hashlib
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, env, log  # noqa: E402

SR = 48000
USER_SFX = ROOT / "assets" / "sfx"


def _rng(seed: str) -> np.random.Generator:
    return np.random.default_rng(int(hashlib.md5(seed.encode()).hexdigest()[:8], 16))


def _t(sec: float) -> np.ndarray:
    return np.arange(int(sec * SR)) / SR


def _env(n: int, a: float, r: float) -> np.ndarray:
    a_n, r_n = max(1, int(a * SR)), max(1, int(r * SR))
    e = np.ones(n)
    e[:a_n] = np.linspace(0, 1, a_n)[:n]
    e[-r_n:] *= np.linspace(1, 0, r_n)[-n:] if r_n <= n else np.linspace(1, 0, n)
    return e


def _bandpass(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    spec[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(spec, len(x))


def _sweep_noise(sec: float, f0: float, f1: float, rng, q: float = 0.35) -> np.ndarray:
    n = int(sec * SR)
    noise = rng.standard_normal(n)
    out = np.zeros(n)
    hop = 1024
    for i in range(0, n, hop):
        k = i / max(1, n - 1)
        fc = f0 * (f1 / f0) ** k
        seg = noise[i:i + hop * 2]
        out[i:i + len(seg)] += _bandpass(seg, fc * (1 - q), fc * (1 + q))[:len(out[i:i + len(seg)])] * np.hanning(len(seg))
    return out


def norm(x: np.ndarray, peak: float = 0.9) -> np.ndarray:
    m = np.abs(x).max()
    return x / m * peak if m > 0 else x


# --- generators ---------------------------------------------------------------
def whoosh(rng, sec=0.7):
    x = _sweep_noise(sec, 300, 3000, rng) * np.sin(np.linspace(0, np.pi, int(sec * SR))) ** 2
    return norm(x)


def swoosh_down(rng, sec=0.6):
    return norm(_sweep_noise(sec, 2500, 250, rng) * np.sin(np.linspace(0, np.pi, int(sec * SR))) ** 1.5)


def pop(rng, sec=0.18):
    t = _t(sec)
    return norm(np.sin(2 * np.pi * (500 + 900 * np.exp(-t * 40)) * t) * np.exp(-t * 28))


def ding(rng, sec=1.6, f=1318.5):
    t = _t(sec)
    return norm(sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, 3), (2.01, .4, 5), (3.02, .2, 8))))


def chime(rng, sec=2.2):
    t = _t(sec)
    out = np.zeros(len(t))
    for i, f in enumerate([1568, 1976, 2349, 2637, 3136]):
        st = int(i * 0.07 * SR)
        tt = t[:len(t) - st]
        out[st:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 4) * 0.6
    return norm(out)


def impact(rng, sec=1.8):
    t = _t(sec)
    body = np.sin(2 * np.pi * np.cumsum(40 + 80 * np.exp(-t * 18)) / SR) * np.exp(-t * 3)
    crack = rng.standard_normal(len(t)) * np.exp(-t * 35) * 0.5
    return norm(body + crack)


def riser(rng, sec=2.5):
    t = _t(sec)
    tone = np.sin(2 * np.pi * np.cumsum(200 + 900 * (t / sec) ** 2) / SR) * (t / sec) ** 2
    return norm(tone * 0.6 + _sweep_noise(sec, 300, 6000, rng) * (t / sec) ** 2)


def click(rng, sec=0.05):
    t = _t(sec)
    return norm(rng.standard_normal(len(t)) * np.exp(-t * 300))


def typing(rng, sec=1.6):
    out = np.zeros(int(sec * SR))
    t = 0.0
    while t < sec - 0.05:
        c = click(rng) * (0.5 + rng.random() * 0.5)
        i = int(t * SR)
        out[i:i + len(c)] += c[:len(out) - i]
        t += 0.07 + rng.random() * 0.1
    return norm(out)


def shutter(rng, sec=0.3):
    out = np.zeros(int(sec * SR))
    for at in (0.0, 0.09):
        c = click(rng) * 0.9
        i = int(at * SR)
        out[i:i + len(c)] += c
    return norm(_bandpass(out, 800, 9000))


def glass_break(rng, sec=1.6):
    t = _t(sec)
    crash = rng.standard_normal(len(t)) * np.exp(-t * 9)
    shards = np.zeros(len(t))
    for _ in range(40):
        st = int(rng.random() * 0.8 * SR)
        f = 2500 + rng.random() * 6000
        tt = t[:len(t) - st]
        shards[st:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * (20 + rng.random() * 30)) * rng.random()
    return norm(_bandpass(crash, 1500, 12000) * 0.7 + shards * 0.5 + impact(rng, sec) * 0.3)


def thud(rng, sec=0.4):
    t = _t(sec)
    return norm(np.sin(2 * np.pi * np.cumsum(60 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t * 14)
                + _bandpass(rng.standard_normal(len(t)), 100, 900) * np.exp(-t * 40) * 0.4)


def knock(rng, sec=1.0):
    out = np.zeros(int(sec * SR))
    for at in (0.0, 0.22, 0.44):
        k = thud(rng, 0.25)
        i = int(at * SR)
        out[i:i + len(k)] += k
    return norm(_bandpass(out, 120, 3000))


def footsteps(rng, sec=2.4):
    out = np.zeros(int(sec * SR))
    t = 0.05
    while t < sec - 0.3:
        k = thud(rng, 0.2) * 0.6 + _bandpass(rng.standard_normal(int(0.2 * SR)), 1500, 6000) * np.exp(-_t(0.2) * 30) * 0.2
        i = int(t * SR)
        out[i:i + len(k)] += k
        t += 0.48 + rng.random() * 0.06
    return norm(out)


def heartbeat(rng, sec=2.0):
    out = np.zeros(int(sec * SR))
    t = 0.0
    while t < sec - 0.4:
        for off, a in ((0, 1), (0.22, 0.7)):
            k = thud(rng, 0.3) * a
            i = int((t + off) * SR)
            out[i:i + len(k)] += k[:len(out) - i]
        t += 0.85
    return norm(_bandpass(out, 30, 300))


def boing(rng, sec=0.9):
    t = _t(sec)
    f = 180 + 160 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 3) + 120 * np.exp(-t * 2)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.5))


def record_scratch(rng, sec=0.6):
    t = _t(sec)
    rate = np.sin(2 * np.pi * 3.5 * t)
    return norm(_bandpass(rng.standard_normal(len(t)), 600, 5000) * (0.4 + 0.6 * np.abs(rate)) * np.exp(-t * 2))


def beep(rng, sec=0.6):
    out = np.zeros(int(sec * SR))
    for i, f in enumerate((880, 1320, 990)):
        t = _t(0.12)
        s = np.sign(np.sin(2 * np.pi * f * t)) * 0.4 * _env(len(t), 0.005, 0.03)
        a = int(i * 0.17 * SR)
        out[a:a + len(s)] += s
    return norm(out, 0.7)


def glitch(rng, sec=0.5):
    out = rng.standard_normal(int(sec * SR))
    gate = np.repeat(rng.random(int(sec * 40)) > 0.5, SR // 40 + 1)[:len(out)]
    return norm(_bandpass(out * gate, 300, 8000))


def buzz(rng, sec=1.2):
    t = _t(sec)
    gate = (np.sin(2 * np.pi * 2.5 * t) > 0).astype(float)
    return norm(np.sign(np.sin(2 * np.pi * 150 * t)) * gate * 0.5 + np.sin(2 * np.pi * 300 * t) * gate * 0.3)


def tick(rng, sec=2.0):
    out = np.zeros(int(sec * SR))
    for k in range(int(sec)):
        c = ding(rng, 0.05, 3000)
        out[k * SR:k * SR + len(c)] += c
    return norm(out)


def applause(rng, sec=3.0):
    n = int(sec * SR)
    out = np.zeros(n)
    for _ in range(int(sec * 260)):  # many hands clapping at random times
        st = int(rng.random() * (n - 2400))
        out[st:st + 2400] += _bandpass(rng.standard_normal(2400), 800, 6000) * np.exp(-_t(0.05) * 90) * rng.random()
    return norm(out * np.minimum(1, np.linspace(0, 6, n)) * np.minimum(1, np.linspace(5, 0, n)))


# --- loops / ambience ------------------------------------------------------------
def _brown(rng, n):
    b = np.cumsum(rng.standard_normal(n))
    b -= np.convolve(b, np.ones(4800) / 4800, mode="same")
    return norm(b)


def rain(rng, sec=12.0):
    n = int(sec * SR)
    x = _bandpass(rng.standard_normal(n), 400, 9000) * 0.5
    for _ in range(int(sec * 60)):
        i = int(rng.random() * (n - 2000))
        x[i:i + 2000] += np.sin(2 * np.pi * (2000 + rng.random() * 3000) * _t(2000 / SR)) * np.exp(-_t(2000 / SR) * 120) * 0.3
    return norm(x, 0.6)


def wind(rng, sec=12.0):
    n = int(sec * SR)
    mod = 0.5 + 0.5 * np.sin(2 * np.pi * _t(sec) * 0.13) * np.sin(2 * np.pi * _t(sec) * 0.07)
    return norm(_bandpass(rng.standard_normal(n), 150, 1200) * mod, 0.6)


def fire(rng, sec=12.0):
    n = int(sec * SR)
    x = _bandpass(_brown(rng, n), 40, 600) * 0.6
    for _ in range(int(sec * 25)):
        i = int(rng.random() * (n - 800))
        x[i:i + 800] += rng.standard_normal(800) * np.exp(-_t(800 / SR) * 200) * (0.3 + rng.random())
    return norm(x, 0.6)


def murmur(rng, sec=12.0):
    n = int(sec * SR)
    x = np.zeros(n)
    for _ in range(14):  # many "voices" = band-limited noise with syllable-rate modulation
        syl = 0.5 + 0.5 * np.sin(2 * np.pi * (3 + rng.random() * 3) * _t(sec) + rng.random() * 6)
        x += _bandpass(rng.standard_normal(n), 250 + rng.random() * 200, 1800 + rng.random() * 800) * syl ** 2
    return norm(x, 0.5)


def room_tone(rng, sec=12.0):
    return norm(_bandpass(rng.standard_normal(int(sec * SR)), 60, 500), 0.25)


def city(rng, sec=12.0):
    base = _bandpass(_brown(rng, int(sec * SR)), 40, 900) * 0.7
    return norm(base + murmur(rng, sec) * 0.3, 0.55)


def birds(rng, sec=12.0):
    n = int(sec * SR)
    x = wind(rng, sec) * 0.2
    for _ in range(int(sec * 1.2)):
        st = int(rng.random() * (n - SR))
        tt = _t(0.25)
        f = 3000 + 1500 * np.sin(2 * np.pi * 12 * tt)
        x[st:st + len(tt)] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.25) * 0.4
    return norm(x, 0.5)


def drone(rng, sec=12.0):
    t = _t(sec)
    return norm(sum(np.sin(2 * np.pi * f * t + rng.random() * 6) for f in (55, 82.4, 110.3)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.1 * t)), 0.4)



# --- v8 Cinema Drama Foley synthesizers --------------------------------------
def sub_thud(rng, sec=1.2):
    """Deep cinematic sub-bass drama shock thud (shocks, bad exam score, harsh line)."""
    t = _t(sec)
    freq = 72 * np.exp(-t * 4.5) + 34
    sub = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 2.8)
    punch = _bandpass(rng.standard_normal(len(t)), 80, 420) * np.exp(-t * 22) * 0.35
    return norm(sub + punch)


def paper_slide(rng, sec=0.42):
    """Crisp paper/form sliding across a wooden table."""
    t = _t(sec)
    x = _bandpass(rng.standard_normal(len(t)), 1400, 5800)
    env = np.sin(np.pi * t / sec) ** 1.4 * np.exp(-t * 2.5)
    return norm(x * env, 0.72)


def pen_scribble(rng, sec=1.1):
    """Realistic ballpoint pen signing strokes on paper."""
    n = int(sec * SR)
    out = np.zeros(n)
    for st_s in (0.04, 0.24, 0.44, 0.66, 0.84):
        dur = 0.14
        st = int(st_s * SR)
        m = min(int(dur * SR), n - st)
        if m <= 16:
            continue
        seg = _bandpass(rng.standard_normal(m), 2200, 6800) * np.sin(np.linspace(0, np.pi, m)) ** 1.2
        out[st:st + m] += seg
    return norm(out, 0.68)


def teacup_clink(rng, sec=0.45):
    """Delicate ceramic teacup touching porcelain saucer."""
    t = _t(sec)
    ring = (
        np.sin(2 * np.pi * 2480 * t) * np.exp(-t * 14)
        + 0.65 * np.sin(2 * np.pi * 4120 * t) * np.exp(-t * 20)
        + 0.35 * np.sin(2 * np.pi * 6350 * t) * np.exp(-t * 28)
    )
    return norm(ring, 0.75)


def red_mark(rng, sec=0.26):
    """Quick felt-pen / marker checkmark or cross stroke on exam paper."""
    t = _t(sec)
    x = _bandpass(rng.standard_normal(len(t)), 1900, 5200)
    return norm(x * np.sin(np.pi * t / sec) ** 1.6, 0.70)


def door_creak(rng, sec=0.65):
    """Soft interior wooden door creak."""
    t = _t(sec)
    f = 340 + 180 * np.sin(2 * np.pi * 2.1 * t) + 45 * np.sin(2 * np.pi * 17 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / sec)
    return norm(_bandpass(x, 260, 1400), 0.55)


ONE_SHOTS = {
    "whoosh": (whoosh, ["whoosh", "swish", "swing", "fast", "zoom", "fly", "throw", "spin", "dash", "rush", "wind gust"]),
    "swoosh_down": (swoosh_down, ["drop", "fall", "slide down", "dive"]),
    "glass_break": (glass_break, ["shatter", "smash", "break", "plate", "glass", "crash", "dish", "ceramic", "vase"]),
    "impact": (impact, ["boom", "impact", "explosion", "slam", "bang", "hit", "punch", "cannon", "thunder", "drum hit"]),
    "knock": (knock, ["knock", "door"]),
    "footsteps": (footsteps, ["footstep", "walk", "steps", "running", "run"]),
    "thud": (thud, ["thud", "stomp", "jump", "land", "body", "falls on", "slap", "palm"]),
    "pop": (pop, ["pop", "bubble", "appear", "cork", "plop"]),
    "ding": (ding, ["ding", "bell", "notification", "correct", "idea", "register"]),
    "chime": (chime, ["chime", "magic", "sparkle", "twinkle", "fairy", "shine"]),
    "riser": (riser, ["riser", "tension", "suspense", "build", "rising"]),
    "typing": (typing, ["typing", "keyboard", "type"]),
    "shutter": (shutter, ["camera", "shutter", "photo", "snapshot"]),
    "click": (click, ["click", "switch", "button", "tap"]),
    "heartbeat": (heartbeat, ["heartbeat", "heart beat", "pulse"]),
    "boing": (boing, ["boing", "spring", "cartoon", "bounce", "wobble"]),
    "record_scratch": (record_scratch, ["record scratch", "scratch", "freeze"]),
    "beep": (beep, ["beep", "robot", "computer", "servo", "machine", "scan", "electronic"]),
    "glitch": (glitch, ["glitch", "static", "malfunction", "error"]),
    "buzz": (buzz, ["buzz", "vibrat", "phone", "alarm", "ring"]),
    "tick": (tick, ["tick", "clock", "timer"]),
    "applause": (applause, ["applause", "clap", "cheer", "ovation", "audience"]),
    "sub_thud": (sub_thud, ["sub_thud", "sub thud", "drama hit", "shock thud", "bass drop"]),
    "paper_slide": (paper_slide, ["paper_slide", "paper slide", "paper", "form", "page", "document"]),
    "pen_scribble": (pen_scribble, ["pen_scribble", "pen", "sign", "signature", "write", "writing"]),
    "teacup_clink": (teacup_clink, ["teacup_clink", "teacup", "cup", "saucer", "clink", "tea"]),
    "red_mark": (red_mark, ["red_mark", "marker", "checkmark", "grade", "exam mark"]),
    "door_creak": (door_creak, ["door_creak", "creak", "door open"]),
}
LOOPS = {
    "rain": (rain, ["rain", "storm", "drizzle", "monsoon"]),
    "wind": (wind, ["wind", "breeze", "desert", "mountain", "snow", "blizzard"]),
    "fire": (fire, ["fire", "crackl", "oven", "campfire", "fireplace", "torch"]),
    "murmur": (murmur, ["murmur", "crowd", "restaurant", "cafe", "chatter", "market", "classroom", "people", "bustle", "tavern"]),
    "city": (city, ["city", "street", "traffic", "town", "car"]),
    "birds": (birds, ["bird", "forest", "jungle", "garden", "park", "field", "village", "morning"]),
    "drone": (drone, ["eerie", "dark", "spooky", "space", "cave", "mysterious", "night", "dungeon", "war", "battle"]),
    "room_tone": (room_tone, ["room", "office", "kitchen", "house", "quiet", "indoor", "hall"]),
}


def write_wav(path: Path, x: np.ndarray) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


def read_audio(path: Path) -> np.ndarray:
    """Any audio file -> 48 kHz mono float array."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                       capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError(f"cannot read {path.name}")
    return np.frombuffer(r.stdout, dtype="<i2").astype(np.float32) / 32768


def _match(prompt: str, table: dict) -> str | None:
    p = prompt.lower()
    best, score = None, 0
    for key, (_, words) in table.items():
        s = sum(len(w) for w in words if w in p)
        if s > score:
            best, score = key, s
    return best


def _user_file(prompt: str) -> Path | None:
    if not USER_SFX.is_dir():
        return None
    words = set(re.findall(r"[a-z]{3,}", prompt.lower()))
    best, score = None, 0
    for f in USER_SFX.rglob("*"):
        if f.suffix.lower() not in (".wav", ".mp3", ".ogg", ".flac", ".m4a"):
            continue
        fw = set(re.findall(r"[a-z]{3,}", f.stem.lower().replace("_", " ").replace("-", " ")))
        s = len(words & fw)
        if s > score:
            best, score = f, s
    return best


def resolve(prompt: str, cache: Path, gpu_file: Path | None = None, loop: bool = False) -> tuple[Path | None, str]:
    """Best audio file for a sound description. Returns (path, source description)."""
    if gpu_file is not None and gpu_file.is_file() and gpu_file.stat().st_size > 2000:
        return gpu_file, "AI-generated (Stable Audio 3)"
    uf = _user_file(prompt)
    if uf:
        return uf, f"your file {uf.name}"
    key_ = env("FREESOUND_API_KEY")
    if key_ and prompt not in ONE_SHOTS and prompt not in LOOPS:  # the studio's own cue names use the built-in sounds
        from research import download, freesound_search
        hit = freesound_search(prompt, key_, max_dur=30 if loop else 8)
        if hit:
            p = download(hit["url"], cache / f"fs_{hashlib.md5(prompt.encode()).hexdigest()[:10]}.mp3")
            if p:
                return p, hit["credit"]
    table = LOOPS if loop else ONE_SHOTS
    k = _match(prompt, table)
    if k is None and loop:
        k = "room_tone"
    if k is None:
        return None, "no match"
    out = cache / f"{'loop' if loop else 'sfx'}_{k}.wav"
    if not out.exists():
        write_wav(out, table[k][0](_rng(k)))
    return out, f"built-in {k}"


if __name__ == "__main__":
    cache = ROOT / "build" / "sfx_test"
    for p in ["ceramic plate falls and shatters on a tile floor", "door creaks open", "whoosh", "crowd cheers",
              "robot servo whirr", "crackling wood fire"]:
        print(p, "->", resolve(p, cache, loop="fire" in p))
    log("ok")
