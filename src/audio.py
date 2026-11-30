"""Audio helpers: read/write wavs, place sounds on a timeline, mix voice + effects + music and set loudness."""
from __future__ import annotations

import json
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import run  # noqa: E402

SR = 48000


def read_wav_mono(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
        if w.getnchannels() > 1:
            data = data.reshape(-1, w.getnchannels()).mean(axis=1)
    return data


def write_wav_mono(path: Path, data: np.ndarray) -> None:
    pcm = (np.clip(data, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def db(x: float) -> float:
    return 10 ** (x / 20)


def place(track: np.ndarray, clip: np.ndarray, t: float, gain: float, fade: float = 0.0) -> None:
    a = int(max(0, t) * SR)
    if a >= len(track):
        return
    seg = clip[: len(track) - a] * gain
    if fade > 0 and len(seg) > 2:
        f = min(len(seg) // 2, int(fade * SR))
        if f > 0:
            seg = seg.copy()
            seg[:f] *= np.linspace(0, 1, f)
            seg[-f:] *= np.linspace(1, 0, f)
    track[a:a + len(seg)] += seg


def loop_to(clip: np.ndarray, seconds: float) -> np.ndarray:
    n = int(seconds * SR)
    if len(clip) == 0:
        return np.zeros(n)
    reps = int(np.ceil(n / len(clip)))
    return np.tile(clip, reps)[:n]


def mix_master(voice: Path, fx: Path, music: Path | None, music_db: float, lufs: float, out: Path) -> dict:
    voice_chain = ("highpass=f=70,acompressor=threshold=0.125:ratio=2.5:attack=5:release=120:makeup=1.6,"
                   "equalizer=f=3500:t=q:w=1.2:g=2,aformat=channel_layouts=stereo")
    inputs = ["-i", voice, "-i", fx]
    graph = f"[0:a]{voice_chain},asplit=2[v1][v2];[1:a]aformat=channel_layouts=stereo[fx];"
    if music:
        inputs += ["-i", music]
        graph += (f"[2:a]aformat=channel_layouts=stereo,volume={music_db}dB[m];"
                  "[m][v1]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=400[md];"
                  "[md][v2][fx]amix=inputs=3:normalize=0:duration=first[mix]")
    else:
        graph += "[v2][fx]amix=inputs=2:normalize=0:duration=first[mix];[v1]anullsink"
    measure = run(["ffmpeg", "-hide_banner", "-y", *inputs, "-filter_complex",
                   graph + f";[mix]loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json[o]", "-map", "[o]", "-f", "null", "-"]).stderr
    m = json.loads(measure[measure.rfind("{"):measure.rfind("}") + 1])
    ln = (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex",
         graph + f";[mix]{ln},aresample={SR}[o]", "-map", "[o]", "-ac", "2", "-c:a", "pcm_s16le", out])
    return m


def srt_time(t):
    ms = int(round(max(0, t) * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def place_stereo(track_lr: np.ndarray, clip: np.ndarray, t: float, gain: float = 1.0, pan: float = 0.0, fade: float = 0.008) -> None:
    """Place a mono clip onto a stereo (N, 2) timeline with natural subtle panning (-1=left, 0=center, +1=right)."""
    a = int(max(0.0, t) * SR)
    if a >= len(track_lr):
        return
    seg = clip[: len(track_lr) - a] * gain
    if fade > 0 and len(seg) > 4:
        f = min(len(seg) // 2, int(fade * SR))
        if f > 0:
            seg = seg.copy()
            seg[:f] *= np.linspace(0, 1, f)
            seg[-f:] *= np.linspace(1, 0, f)
    p = float(np.clip(pan, -0.6, 0.6))
    # Constant-power subtle pan law
    ang = (p + 1.0) * 0.25 * np.pi
    gl, gr = float(np.cos(ang)) * 1.414, float(np.sin(ang)) * 1.414
    track_lr[a:a + len(seg), 0] += seg * gl
    track_lr[a:a + len(seg), 1] += seg * gr


def write_wav_stereo(path: Path, data_lr: np.ndarray) -> None:
    pcm = (np.clip(data_lr, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def lj_cut_offset(prev_scene: dict | None, curr_scene: dict) -> float:
    """Compute cinema L-cut / J-cut audio start offset in seconds.
    Fast back-and-forth dialogue between two characters gets a natural -0.22s J-cut lead-in
    so conversations flow seamlessly like TV drama instead of rigid slides."""
    if not prev_scene:
        return 0.0
    p_spk = str(prev_scene.get("speaker") or "narrator")
    c_spk = str(curr_scene.get("speaker") or "narrator")
    if p_spk != "narrator" and c_spk != "narrator" and p_spk != c_spk:
        if prev_scene.get("transition") != "fade":
            return -0.22
    return 0.0
