"""
STEP 2b - Lip-sync: works out the mouth shape for every frame of every spoken line.

Uses Rhubarb Lip Sync (free, open source, MIT licence - downloaded automatically by the workflow) which listens to the
voice and returns real mouth shapes (visemes):
  A = closed (m, b, p)      B = slightly open, teeth (most consonants)   C = open (e, a)      D = wide open (aa)
  E = rounded (o, er)       F = puckered (oo, w)                           G = teeth on lip (f, v)
  H = tongue up (l)         X = resting / silent
English lines are matched against the script text for extra accuracy; every other language uses Rhubarb's
language-independent phonetic recogniser. If Rhubarb is not available, a built-in sound analyser estimates the shapes.
The result is stored per beat as a string with one letter per video frame (30 fps).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import BUNDLE, ROOT, language_key, load_json, log, save_json, warn  # noqa: E402
from audio import read_wav_mono  # noqa: E402

FPS = 30


def rhubarb_exe() -> str:
    for c in (os.environ.get("RHUBARB", ""), str(ROOT / "tools" / "rhubarb" / "rhubarb"), shutil.which("rhubarb") or "",
              str(Path.home() / "rhubarb" / "rhubarb")):
        if c and Path(c).is_file() and os.access(c, os.X_OK):
            return c
    return ""


def cues_to_frames(cues: list[dict], frames: int) -> str:
    out = ["X"] * frames
    for c in cues:
        a, b = int(round(float(c["start"]) * FPS)), int(round(float(c["end"]) * FPS))
        for i in range(max(0, a), min(frames, max(a + 1, b))):
            out[i] = c["value"]
    return "".join(out)


def rhubarb(exe: str, wav: Path, text: str, english: bool) -> list[dict] | None:
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "v.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(src)], check=True)
        cmd = [exe, "-f", "json", "--quiet", "--extendedShapes", "GHX", "-r", "pocketSphinx" if english else "phonetic", str(src)]
        if english and text:
            dlg = Path(td) / "d.txt"
            dlg.write_text(text, encoding="utf-8")
            cmd[1:1] = ["-d", str(dlg)]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if r.returncode != 0:
            return None
        try:
            return json.loads(r.stdout)["mouthCues"]
        except (ValueError, KeyError):
            return None


def estimate(wav: Path, frames: int) -> str:
    """Built-in fallback: mouth shapes from loudness, brightness and hiss of the voice, frame by frame."""
    import wave
    with wave.open(str(wav), "rb") as w:
        sr = w.getframerate()
    x = read_wav_mono(wav)
    if not len(x):
        return "X" * frames
    hop = sr // FPS
    out = []
    peak = np.percentile(np.abs(x), 99) + 1e-6
    prev = "X"
    for i in range(frames):
        seg = x[i * hop:(i + 1) * hop]
        if len(seg) < 64:
            out.append("X")
            continue
        rms = float(np.sqrt(np.mean(seg ** 2))) / peak
        if rms < 0.035:
            v = "X" if prev in "XA" else "A"
        else:
            spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
            freqs = np.fft.rfftfreq(len(seg), 1 / sr)
            cen = float((spec * freqs).sum() / (spec.sum() + 1e-9))
            zcr = float(np.mean(np.abs(np.diff(np.sign(seg)))) / 2)
            if zcr > 0.22 and rms < 0.25:
                v = "G" if cen > 3200 else "B"
            elif rms > 0.42:
                v = "D" if cen > 900 else "E"
            elif rms > 0.22:
                v = "C" if cen > 1100 else ("F" if cen < 650 else "E")
            else:
                v = "B" if cen > 900 else "F"
        out.append(v)
        prev = v
    return "".join(out)


def main() -> None:
    manifest = load_json(BUNDLE / "manifest.json")
    english = language_key(manifest["settings"]["language"]) == "english"
    exe = rhubarb_exe()
    if not exe:
        warn("Rhubarb Lip Sync not found - using the built-in mouth-shape estimator")
    todo = [sc for sc in manifest["scenes"] if sc.get("lips_move") and sc.get("voice_wav") and (BUNDLE / sc["voice_wav"]).is_file()]

    def one(sc: dict) -> str:
        wav = BUNDLE / sc["voice_wav"]
        frames = int(round(float(sc["duration"]) * FPS)) + 12
        cues = rhubarb(exe, wav, sc.get("speak_text") or sc["dialogue"], english) if exe else None
        if cues is not None:
            sc["visemes"] = cues_to_frames(cues, frames)
            return "rhubarb"
        sc["visemes"] = estimate(wav, frames)
        return "estimate"

    with ThreadPoolExecutor(max_workers=max(1, min(4, os.cpu_count() or 2))) as ex:
        used = list(ex.map(one, todo))
    note = f"{len(todo)} spoken beats ({used.count('rhubarb')} by Rhubarb, {used.count('estimate')} estimated)"
    manifest["lipsync_note"] = note
    save_json(BUNDLE / "manifest.json", manifest)
    log("Lip-sync: " + note)


if __name__ == "__main__":
    main()
