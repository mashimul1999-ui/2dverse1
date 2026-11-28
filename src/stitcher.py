"""
STEP 6 - The editing room: turns everything into a finished, upload-ready film.

Picture
  * AI shots (talking + action) trimmed to the exact length of each line, smoothed to 30 fps, upscaled to
    1080p; shots the GPU could not animate become a moving "camera" shot of their painted keyframe
  * a VIRTUAL CAMERA in post: push-ins, pull-outs, pans, tilts, crane moves and handheld shake
  * MOTION GRAPHICS (titles, kinetic text, lists, big numbers, charts, timelines, comparisons, quotes,
    fact cards, step diagrams, period-accurate MAPS) rendered in a hidden browser
  * archival pictures (Wikimedia Commons) with slow camera moves for history videos
  * animated title intro, name lower-thirds the first time a character speaks, captions,
    transitions (flash, whip-wipe, dip to black) and an animated subscribe end card
  * one consistent colour grade, film grain and optional watermark/logo
Sound
  * cleaned-up voices, SOUND EFFECTS exactly where the script asks for them, a background AMBIENCE
    per location, transition whooshes, and AI / original / your own MUSIC that ducks under speech
  * final loudness -14 LUFS (YouTube standard)
Delivery
  * word-timed subtitles (burned in and/or .srt), 3 cut-out thumbnails, title/description/tags, report
"""
from __future__ import annotations

import json
import math
import re
import shutil
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import graphics  # noqa: E402
import sfx  # noqa: E402
from catalog import THEMES, VIDEO_TYPES  # noqa: E402
from common import (AUDIO_OFFSET, BUILD, BUNDLE, LEAD_IN, OUTPUT, ROOT, ffprobe_duration, ffprobe_video,  # noqa: E402
                    language_info, load_config, load_json, log, run, save_json, slugify, warn)
from music_gen import make_music  # noqa: E402

FPS = 30
SR = 48000
WORK = BUILD / "post"


def enc_args(crf: int = 16, preset: str = "veryfast") -> list[str]:
    return ["-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-video_track_timescale", "15360"]


def fps_of(info: dict) -> float:
    try:
        a, b = info.get("r_frame_rate", "0/1").split("/")
        return float(a) / float(b)
    except Exception:
        return 0.0


# ---------------------------------------------------------------------------
# Virtual camera
# ---------------------------------------------------------------------------
CAMERA_PATHS = {  # (zoom0, zoom1, x0, x1, y0, y1)  x/y = 0..1 position of the crop window
    "static": (1.04, 1.06, .5, .5, .45, .45), "slow push-in": (1.0, 1.14, .5, .5, .42, .4),
    "pull-out": (1.16, 1.0, .5, .5, .4, .45), "pan left": (1.14, 1.14, .65, .35, .45, .45),
    "pan right": (1.14, 1.14, .35, .65, .45, .45), "tilt up": (1.14, 1.14, .5, .5, .7, .3),
    "tilt down": (1.14, 1.14, .5, .5, .3, .7), "orbit": (1.1, 1.16, .35, .62, .45, .4),
    "tracking": (1.14, 1.14, .3, .7, .48, .45), "handheld": (1.08, 1.1, .5, .5, .45, .45),
    "crane up": (1.04, 1.14, .5, .5, .75, .3), "dolly zoom": (1.0, 1.25, .5, .5, .42, .4),
}


def zoompan_filter(camera: str, frames: int, W: int, H: int, video_input: bool = False) -> str:
    z0, z1, x0, x1, y0, y1 = CAMERA_PATHS.get(camera, CAMERA_PATHS["slow push-in"])
    n = "in" if video_input else "on"
    k = f"({n}/{max(1, frames - 1)})"
    ease = f"(0.5-0.5*cos(PI*{k}))"
    z = f"{z0}+({z1 - z0})*{ease}"
    jx = "+0.012*sin(on/7)+0.006*sin(on/2.3)" if camera == "handheld" else ""
    jy = "+0.01*sin(on/5.3)+0.005*sin(on/1.9)" if camera == "handheld" else ""
    x = f"(iw-iw/zoom)*({x0}+({x1 - x0})*{ease}{jx})"
    y = f"(ih-ih/zoom)*({y0}+({y1 - y0})*{ease}{jy})"
    if video_input:
        x, y = x.replace("on/", "in/"), y.replace("on/", "in/")
    return f"zoompan=z='{z}':x='{x}':y='{y}':d={1 if video_input else frames}:s={W}x{H}:fps={FPS}"


def shot_from_image(img: Path, dur: float, camera: str, W: int, H: int, out: Path) -> None:
    frames = max(2, round(dur * FPS))
    vf = (f"scale={2 * W}:{2 * H}:force_original_aspect_ratio=increase:flags=lanczos,crop={2 * W}:{2 * H},"
          f"{zoompan_filter(camera, frames, W, H)},setsar=1")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", img, "-vf", vf, "-frames:v", str(frames), *enc_args(), out])


def shot_from_clip(src: Path, dur: float, camera: str | None, W: int, H: int, out: Path) -> None:
    info = ffprobe_video(src)
    clip_len = ffprobe_duration(src)
    vf = []
    if 0 < fps_of(info) < 23:
        vf.append("minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    vf.append(f"fps={FPS}")
    if camera:
        frames = max(2, round(dur * FPS))
        vf += [f"scale={2 * W}:{2 * H}:force_original_aspect_ratio=increase:flags=lanczos,crop={2 * W}:{2 * H}",
               zoompan_filter(camera, frames, W, H, video_input=True)]
    else:
        vf += [f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos", f"crop={W}:{H}:(iw-{W})/2:(ih-{H})*0.4"]
    vf += ["setsar=1", "unsharp=5:5:0.35:5:5:0"]
    if clip_len < dur:
        vf.append(f"tpad=stop_mode=clone:stop_duration={dur - clip_len + 0.1:.2f}")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-an", "-t", f"{dur:.3f}", "-vf", ",".join(vf),
         *enc_args(), out])


def grab_frame(video: Path, t: float, out: Path) -> Path:
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{max(0, t):.2f}", "-i", video, "-frames:v", "1", out])
    return out


# ---------------------------------------------------------------------------
# Audio helpers
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# Subtitles
# ---------------------------------------------------------------------------
def build_cues(scenes, starts, durs):
    cues = []
    for sc in scenes:
        words = sc.get("words") or []
        if not words:
            continue
        base, end_limit = starts[sc["scene_id"]], starts[sc["scene_id"]] + durs[sc["scene_id"]]
        group = []
        for i, w in enumerate(words):
            group.append(w)
            text = " ".join(g[2] for g in group)
            last = i == len(words) - 1
            brk = re.search(r"[.!?,;:।？！。、…—]$", w[2]) is not None
            if last or len(group) >= 7 or len(text) >= 38 or (brk and len(group) >= 3):
                cues.append({"start": base + max(0, group[0][0]), "end": min(end_limit, base + group[-1][1] + 0.25),
                             "words": [(base + a, base + b, t) for a, b, t in group], "italic": sc["speaker"] == "narrator"})
                group = []
    for a, b in zip(cues, cues[1:]):
        a["end"] = max(a["start"] + 0.3, min(a["end"], b["start"] - 0.02))
    return cues


def srt_time(t):
    ms = int(round(max(0, t) * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def ass_time(t):
    cs = int(round(max(0, t) * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def ass_escape(t):
    return t.replace("\\", "").replace("{", "(").replace("}", ")")


def write_subtitles(cues, srt: Path, ass: Path, W, H, family, style):
    with open(srt, "w", encoding="utf-8") as f:
        for i, c in enumerate(cues, 1):
            f.write(f"{i}\n{srt_time(c['start'])} --> {srt_time(c['end'])}\n{' '.join(w[2] for w in c['words'])}\n\n")
    portrait = H > W
    size = int(H * (0.048 if portrait else 0.056))
    margin_v = int(H * (0.22 if portrait else 0.07))
    border_style, outline, back = (3, 6, "&H96000000") if style == "boxed" else (1, max(3, size // 14), "&H80000000")
    primary, secondary = ("&H0000E5FF", "&H00FFFFFF") if style == "karaoke" else ("&H00FFFFFF", "&H00FFFFFF")
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{family},{size},{primary},{secondary},&H00000000,{back},-1,0,0,0,100,100,0,0,{border_style},{outline},2,2,{int(W * 0.08)},{int(W * 0.08)},{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for c in cues:
        if style == "karaoke":
            parts, prev = [], c["start"]
            for a, b, t in c["words"]:
                k = int(round((max(0, a - prev) + (b - a)) * 100))
                parts.append(f"{{\\k{max(1, k)}}}{ass_escape(t)} ")
                prev = b
            text = "".join(parts).strip()
        else:
            text = ass_escape(" ".join(w[2] for w in c["words"]))
        if c["italic"]:
            text = "{\\i1}" + text
        lines.append(f"Dialogue: 0,{ass_time(c['start'])},{ass_time(c['end'])},Default,,0,0,0,,{text}")
    ass.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")


LOOKS = {
    "cinematic": "eq=contrast=1.06:saturation=1.04:gamma=0.98,colorbalance=rs=-0.03:bs=0.03:rh=0.03:bh=-0.03,vignette=angle=PI/6",
    "natural": "eq=contrast=1.02:saturation=1.03",
    "vivid": "eq=contrast=1.08:saturation=1.22,vignette=angle=PI/7",
    "none": "",
}


def watermark_png(cfg, W, H, out):
    logo = ROOT / cfg.get("watermark_logo", "")
    if cfg.get("watermark_logo") and logo.is_file():
        im = Image.open(logo).convert("RGBA")
        im.thumbnail((int(W * 0.12), int(H * 0.12)), Image.LANCZOS)
    elif cfg.get("watermark_text"):
        from PIL import ImageDraw
        f = graphics.font(int(H * 0.026), "Noto Sans")
        tw = int(ImageDraw.Draw(Image.new("RGBA", (10, 10))).textlength(cfg["watermark_text"], font=f)) + 12
        im = Image.new("RGBA", (tw, int(H * 0.04)), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((6, 2), cfg["watermark_text"], font=f, fill=(255, 255, 255, 255), stroke_width=2,
                                stroke_fill=(0, 0, 0, 160))
    else:
        return None
    im.putalpha(im.split()[-1].point(lambda v: int(v * 0.75)))
    im.save(out)
    return out


# ---------------------------------------------------------------------------
def main() -> None:
    manifest = load_json(BUNDLE / "manifest.json")
    report = load_json(BUNDLE / "render_report.json", {})
    cfg = load_config()
    s = manifest["settings"]
    vtype = VIDEO_TYPES.get(s.get("video_type", "story"), VIDEO_TYPES["story"])
    portrait = s["format"] == "shorts"
    W, H = (1080, 1920) if portrait else (1920, 1080)
    family = language_info(s["language"])[4]
    theme_name = cfg.get("graphics_theme") or vtype["theme"]
    theme = THEMES.get(theme_name, THEMES["modern"])
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    notes, credits = [], list(manifest.get("credits", []))
    scenes = manifest["scenes"]
    rep_scenes = report.get("scenes", {})

    # ---- pictures available for each character
    cast = {c["id"]: c for c in manifest.get("cast", [])}
    for i, c in enumerate(manifest.get("cast", [])):
        img = BUNDLE / c["image"] if c.get("image") else None
        if img and img.is_file():
            c["_img"] = img
        else:
            ph = WORK / f"placeholder_{c['id']}.png"
            graphics.placeholder_portrait(c["name"], c.get("appearance", ""), W, H, ph, i)
            c["_img"] = ph
            notes.append(f"{c['name']} had no picture - a placeholder card was used")
    locs = {l["id"]: l for l in manifest.get("locations", [])}

    intro_d = float(cfg.get("intro_seconds", 2.5)) if cfg.get("intro_card", True) else 0.0
    outro_d = float(cfg.get("outro_seconds", 5.0)) if cfg.get("outro_card", True) else 0.0
    parts, starts, durs, info = [], {}, {}, []
    overlays: list[dict] = []          # transparent overlays (lower thirds, captions, wipes)
    flashes: list[tuple[float, str]] = []
    sfx_cues: list[dict] = []
    introduced: set[str] = set()
    geo_cache = BUILD / "geo"
    from motion import Motion
    t = intro_d
    mg_tall = None
    with Motion(W, H, theme_name) as mg:
        for i, sc in enumerate(scenes):
            sid, dur = sc["scene_id"], float(sc["duration"])
            out = WORK / f"shot_{sid}.mp4"
            route, how = sc.get("route", "i2v"), ""
            try:
                if route == "graphic":
                    g = dict(sc.get("graphic") or {"template": "title", "title": sc.get("dialogue", "")[:60]})
                    geo = None
                    if g.get("template") == "map":
                        import research
                        geo, credit = research.map_geojson(g.get("year"), geo_cache)
                        g["credit"] = credit
                        if credit and credit not in credits:
                            credits.append("Map data: " + credit)
                    if portrait:  # keep graphics in the upper 72% so Shorts subtitles/UI never cover them
                        if mg_tall is None:
                            mg_tall = mg.child(W, int(H * 0.72) // 2 * 2)
                        raw = WORK / f"gfx_{sid}.mp4"
                        mg_tall.render(g.get("template", "title"), g, dur, raw, geo_path=geo)
                        run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-filter_complex",
                             f"[0:v]split[a][b];[b]scale={W}:{H},boxblur=30:3,eq=brightness=-0.15[bg];[bg][a]overlay=0:0",
                             *enc_args(), out])
                    else:
                        mg.render(g.get("template", "title"), g, dur, out, geo_path=geo)
                    how = f"motion graphic ({g.get('template')})"
                    sfx_cues.append({"t": t + 0.02, "key": "whoosh", "gain": -16})
                    if g.get("template") in ("title", "big_number", "map"):
                        sfx_cues.append({"t": t + 0.25, "key": "impact", "gain": -14})
                elif route == "archival" and sc.get("archival_image") and (BUNDLE / sc["archival_image"]).is_file():
                    shot_from_image(BUNDLE / sc["archival_image"], dur, sc.get("camera") or "slow push-in", W, H, out)
                    how = "archival picture"
                else:
                    rec = rep_scenes.get(sid, {})
                    clip = BUNDLE / rec.get("file", f"clips/{sid}.mp4")
                    if rec.get("status") == "ok" and clip.is_file() and ffprobe_duration(clip) > 0.8:
                        post_cam = sc.get("camera") if rec.get("engine") == "s2v" and sc.get("camera") in (
                            "slow push-in", "pull-out", "handheld", "dolly zoom") else None
                        shot_from_clip(clip, dur, post_cam, W, H, out)
                        how = "AI talking video (lip-sync)" if rec.get("engine") == "s2v" else "AI motion video"
                    else:
                        key = BUNDLE / sc["keyframe"] if sc.get("keyframe") else None
                        if key and key.is_file():
                            src, how = key, "painted keyframe + virtual camera"
                        elif sc["characters"]:
                            src, how = cast[sc["characters"][0]]["_img"], "character picture + virtual camera"
                        elif sc.get("location") in locs and locs[sc["location"]].get("plate") and \
                                (BUNDLE / locs[sc["location"]]["plate"]).is_file():
                            src, how = BUNDLE / locs[sc["location"]]["plate"], "set picture + virtual camera"
                        else:
                            ph = WORK / f"ph_{sid}.png"
                            mg.still("title", {"title": sc.get("on_screen_text") or manifest["title"]}, 1.5, ph, duration=2)
                            src, how = ph, "title fallback"
                        cam = sc.get("camera") or "slow push-in"
                        if cam == "static":
                            cam = "slow push-in"
                        shot_from_image(src, dur, cam, W, H, out)
                        if s["render_quality"] != "preview":
                            how += f" (GPU: {rec.get('status') or 'not rendered'})"
            except Exception as e:
                warn(f"{sid}: {e}")
                ph = WORK / f"ph_{sid}.png"
                graphics.placeholder_portrait(manifest["title"][:30], "", W, H, ph, i)
                shot_from_image(ph, dur, "slow push-in", W, H, out)
                how = "emergency fallback"
            parts.append(out)
            starts[sid], durs[sid] = t, dur
            info.append((sid, how, dur))
            log(f"{sid}: {how} - {dur:.2f}s")
            # overlays: name lower-third when a character first speaks on screen
            spk = sc.get("speaker")
            if spk in cast and spk in sc["characters"] and spk not in introduced and cfg.get("lower_thirds", True) \
                    and route != "graphic":
                introduced.add(spk)
                role = cast[spk].get("role") or ""
                overlays.append({"t": t + 0.25, "dur": min(3.2, max(1.6, dur - 0.3)), "tpl": "lower_third",
                                 "data": {"title": cast[spk]["name"], "subtitle": role.title() if role else ""}})
            if sc.get("on_screen_text") and route != "graphic" and how != "title fallback":
                overlays.append({"t": t + 0.15, "dur": min(3.0, max(1.2, dur - 0.2)), "tpl": "caption",
                                 "data": {"title": sc["on_screen_text"]}})
            if i > 0:
                tr = sc.get("transition", "cut")
                if tr in ("whip", "slide", "zoom"):
                    overlays.append({"t": max(0, t - 0.25), "dur": 0.5, "tpl": "wipe", "data": {}})
                    sfx_cues.append({"t": t - 0.3, "key": "whoosh", "gain": -10})
                elif tr in ("flash", "fade"):
                    flashes.append((t, tr))
                    if tr == "flash":
                        sfx_cues.append({"t": t - 0.05, "key": "impact", "gain": -16})
            # the script's own sound effects
            for cue in sc.get("sfx", []):
                timing = cue.get("timing", "middle")
                at = {"start": 0.05, "with_line": LEAD_IN - AUDIO_OFFSET, "middle": dur * 0.45,
                      "end": max(0.1, dur - 0.9), "throughout": 0.0}.get(timing, dur * 0.45)
                sfx_cues.append({"t": t + at, "prompt": cue["prompt"], "gpu": cue.get("file"),
                                 "loop": timing == "throughout", "span": dur, "gain": -20 if timing == "throughout" else -7})
            t += dur
        story_end = t
        total = story_end + outro_d

        # ---- intro and end card (animated)
        first_frame = grab_frame(parts[0], min(0.5, durs[scenes[0]["scene_id"]] / 2), WORK / "intro_bg.jpg")
        last_frame = grab_frame(parts[-1], max(0, durs[scenes[-1]["scene_id"]] - 0.3), WORK / "outro_bg.jpg")
        if intro_d:
            mg.render("title", {"title": manifest["title"], "subtitle": cfg.get("channel_name", ""),
                                "image": first_frame.resolve().as_uri()}, intro_d, WORK / "intro.mp4")
            parts.insert(0, WORK / "intro.mp4")
            sfx_cues += [{"t": 0.05, "key": "whoosh", "gain": -12}, {"t": 0.3, "key": "impact", "gain": -12}]
        if outro_d:
            mg.render("endcard", {"title": cfg.get("outro_text", "Thanks for watching!"),
                                  "subtitle": cfg.get("channel_name", ""), "image": last_frame.resolve().as_uri()},
                      outro_d, WORK / "outro.mp4")
            parts.append(WORK / "outro.mp4")
            sfx_cues += [{"t": story_end + 1.5, "key": "click", "gain": -10}, {"t": story_end + 2.1, "key": "ding", "gain": -14}]
        if mg_tall is not None:
            mg_tall.__exit__()
        # ---- overlays
        wipe_file = None
        for k, ov in enumerate(overlays):
            if ov["tpl"] == "wipe":
                if wipe_file is None:
                    wipe_file = mg.overlay("wipe", {}, 0.5, WORK / "ov_wipe.mov")
                ov["file"] = wipe_file
            else:
                ov["file"] = mg.overlay(ov["tpl"], ov["data"], ov["dur"], WORK / f"ov_{k}.mov")

    concat = WORK / "parts.txt"
    concat.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in parts))
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", concat, "-c", "copy", WORK / "picture.mp4"])

    # ---- voice timeline
    n_total = int(math.ceil(total * SR)) + SR
    voice = np.zeros(n_total, dtype=np.float32)
    off = int(round(AUDIO_OFFSET * SR))
    for sc in scenes:
        data = read_wav_mono(BUNDLE / sc["voice_wav"])
        seg = data[off: off + int(round(durs[sc["scene_id"]] * SR))]
        place(voice, seg, starts[sc["scene_id"]], 1.0)
    write_wav_mono(WORK / "voice.wav", voice[: int(round(total * SR))])

    # ---- sound effects + ambience
    fx = np.zeros(n_total, dtype=np.float32)
    cache = BUILD / "sfx_cache"
    fx_sources = {}
    for cue in sfx_cues:
        try:
            if "key" in cue:
                path, src = sfx.resolve(sfx.ONE_SHOTS[cue["key"]][1][0], cache)
            else:
                gpu = BUNDLE / cue["gpu"] if cue.get("gpu") else None
                path, src = sfx.resolve(cue["prompt"], cache, gpu_file=gpu, loop=cue.get("loop", False))
                fx_sources[cue["prompt"]] = src
                if src and ("Freesound" in src) and src not in credits:
                    credits.append("Sound: " + src)
            if path is None:
                continue
            clip = sfx.read_audio(path)
            if cue.get("loop"):
                clip = loop_to(clip, cue["span"])
            place(fx, sfx.norm(clip, 0.9), cue["t"], db(cue["gain"]), fade=0.25 if cue.get("loop") else 0.0)
        except Exception as e:
            warn(f"sound effect skipped ({e})")
    amb_src = {}
    if cfg.get("ambience", True):
        spans: list[list] = []
        for sc in scenes:
            loc = sc.get("location") if sc.get("route") in ("s2v", "i2v") else None
            if loc and spans and spans[-1][0] == loc and abs(spans[-1][2] - starts[sc["scene_id"]]) < 0.01:
                spans[-1][2] = starts[sc["scene_id"]] + durs[sc["scene_id"]]
            elif loc:
                spans.append([loc, starts[sc["scene_id"]], starts[sc["scene_id"]] + durs[sc["scene_id"]]])
        for loc, a, b in spans:
            l = locs.get(loc, {})
            try:
                gpu = BUNDLE / l["ambience_file"] if l.get("ambience_file") else None
                path, src = sfx.resolve(l.get("ambience") or l.get("name", ""), cache, gpu_file=gpu, loop=True)
                amb_src[l.get("name", loc)] = src
                if path:
                    place(fx, sfx.norm(loop_to(sfx.read_audio(path), b - a), 0.8), a, db(float(cfg.get("ambience_volume_db", -26))), fade=0.4)
            except Exception as e:
                warn(f"ambience skipped ({e})")
    write_wav_mono(WORK / "fx.wav", fx[: int(round(total * SR))])

    # ---- music
    music, music_note = None, "none"
    src_choice = s.get("music_source", "ai")
    if cfg.get("music", True) and src_choice != "none":
        ai = BUNDLE / "music_ai.wav"
        if src_choice == "ai" and ai.is_file() and ffprobe_duration(ai) > 5:
            run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", ai, "-t", f"{total:.2f}", "-ac", "2",
                 "-ar", str(SR), "-af", f"afade=t=in:d=1.5,afade=t=out:st={max(0, total - 3):.2f}:d=3", WORK / "music.wav"])
            music, music_note = WORK / "music.wav", "AI-composed (Stable Audio 3)"
        else:
            try:
                music_note = make_music(manifest.get("music_mood", "calm"), total, WORK / "music.wav", manifest["run_id"],
                                        prefer_user=src_choice in ("folder", "ai"))
                music = WORK / "music.wav"
            except Exception as e:
                warn(f"Music failed ({e})")
    mix_master(WORK / "voice.wav", WORK / "fx.wav", music, float(cfg.get("music_volume_db", -19)),
               float(cfg.get("target_loudness_lufs", -14)), WORK / "mix.wav")

    # ---- subtitles
    title = manifest["title"]
    slug = slugify(title)
    cues = build_cues(scenes, starts, durs)
    srt = (OUTPUT if s.get("subtitles") != "none" else WORK) / "subtitles.srt"
    ass = WORK / "subs.ass"
    style = cfg.get("subtitle_style", "bold")
    if portrait and style == "bold":
        style = "karaoke"
    write_subtitles(cues, srt, ass, W, H, family, style)

    # ---- final picture: overlays, transitions, grade, grain, watermark, subtitles - ONE encode
    inputs = ["-i", WORK / "picture.mp4", "-i", WORK / "mix.wav"]
    graph, last, idx = [], "[0:v]", 2
    look = LOOKS.get(cfg.get("color_look", "cinematic"), "")
    graph.append(f"{last}{look or 'null'}[g0]")
    last = "[g0]"
    for k, ov in enumerate(overlays):
        inputs += ["-itsoffset", f"{ov['t']:.3f}", "-i", ov["file"]]
        graph.append(f"{last}[{idx}:v]overlay=0:0:eof_action=pass:enable='between(t,{ov['t']:.3f},{ov['t'] + ov['dur']:.3f})'[o{k}]")
        last, idx = f"[o{k}]", idx + 1
    for k, (ft, kind) in enumerate(flashes):
        color, d = ("white", 0.35) if kind == "flash" else ("black", 0.5)
        inputs += ["-f", "lavfi", "-i", f"color={color}:s={W}x{H}:r={FPS}:d={d * 2}"]
        a0 = max(0, ft - d)
        graph.append(f"[{idx}:v]format=rgba,fade=t=in:st=0:d={d}:alpha=1,fade=t=out:st={d}:d={d}:alpha=1,"
                     f"setpts=PTS+{a0:.3f}/TB[fl{k}]")
        graph.append(f"{last}[fl{k}]overlay=0:0:eof_action=pass:enable='between(t,{a0:.3f},{a0 + 2 * d:.3f})'[f{k}]")
        last, idx = f"[f{k}]", idx + 1
    post = []
    if cfg.get("film_grain", True):
        post.append("noise=alls=3:allf=t")
    wm = watermark_png(cfg, W, H, WORK / "watermark.png")
    if wm:
        inputs += ["-i", wm]
        graph.append(f"{last}[{idx}:v]overlay=W-w-{int(W * 0.025)}:{int(H * 0.025)}[wm]")
        last, idx = "[wm]", idx + 1
    if s.get("subtitles", "burn") == "burn" and cues:
        shutil.copy(ass, Path("subs_burn.ass"))
        post.append("ass=subs_burn.ass")
    post.append("format=yuv420p")
    graph.append(f"{last}{','.join(post)}[vout]")
    video_out = OUTPUT / f"{slug}.mp4"
    log(f"Final encode with {len(overlays)} overlays and {len(flashes)} transitions...")
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(graph), "-map", "[vout]", "-map", "1:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "14M", "-bufsize", "28M", "-profile:v", "high",
         "-level", "4.2", "-r", str(FPS), "-g", str(FPS // 2), "-bf", "2", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
         "-movflags", "+faststart", "-t", f"{total:.3f}", video_out])
    Path("subs_burn.ass").unlink(missing_ok=True)

    # ---- thumbnails
    from thumbnail import make_thumbnails
    thumbs = make_thumbnails(manifest, BUNDLE, WORK, OUTPUT, portrait, theme, family,
                             {sc["scene_id"]: WORK / f"shot_{sc['scene_id']}.mp4" for sc in scenes}, durs)

    # ---- quality checks
    final_len = ffprobe_duration(video_out)
    qc = run(["ffmpeg", "-hide_banner", "-i", video_out, "-vf", "blackdetect=d=1.0:pix_th=0.06", "-af", "ebur128",
              "-f", "null", "-"], check=False).stderr
    blacks = len(re.findall(r"black_start", qc))
    lufs_m = re.findall(r"I:\s+(-?[\d.]+) LUFS", qc)
    measured = float(lufs_m[-1]) if lufs_m else None

    # ---- metadata
    tags, seen, budget = [], set(), 480
    for tg in manifest.get("tags", []) + cfg.get("default_tags", []):
        if tg.lower() in seen or budget - len(tg) - 3 < 0:
            continue
        seen.add(tg.lower())
        tags.append(tg)
        budget -= len(tg) + 3
    hashtags = " ".join(manifest.get("hashtags", [])[:3])
    if portrait and "#shorts" not in hashtags.lower():
        hashtags = ("#Shorts " + hashtags).strip()
    chapters = ""
    if not portrait and total >= 60:
        marks = [(0.0, "Intro")]
        for sc in scenes:
            g = sc.get("graphic") or {}
            if g.get("template") in ("title", "map", "timeline") and g.get("title") and starts[sc["scene_id"]] - marks[-1][0] >= 10:
                marks.append((starts[sc["scene_id"]], g["title"][:40]))
        if len(marks) >= 3:
            chapters = "\n".join(f"{int(a // 60)}:{int(a % 60):02d} {name}" for a, name in marks) + "\n\n"
    credit_txt = ("\n\nCredits:\n" + "\n".join(f"- {c}" for c in credits[:20])) if credits else ""
    sources = manifest.get("sources") or []
    src_txt = ("\n\nSources:\n" + "\n".join(f"- {u}" for u in sources[:6])) if sources else ""
    description = (f"{manifest.get('description', '').strip()}\n\n{chapters}{hashtags}{src_txt}{credit_txt}\n\n"
                   "Made with free AI tools (Wan 2.2, FLUX.2 klein, Stable Audio 3, Microsoft neural voices). "
                   "This video contains AI-generated (synthetic) characters and voices.")
    meta = {"title": title[:100], "description": description[:4900], "tags": tags,
            "category_id": str(cfg.get("youtube_category_id", "1")), "default_language": language_info(s["language"])[0],
            "made_for_kids": bool(cfg.get("youtube_made_for_kids", False)),
            "contains_synthetic_media": bool(cfg.get("youtube_contains_synthetic_media", True)),
            "privacy": s.get("youtube", "off"), "video_file": video_out.name, "thumbnail_file": thumbs[0].name if thumbs else "",
            "thumbnail_variants": [p.name for p in thumbs], "subtitles_file": srt.name if srt.parent == OUTPUT else "",
            "duration_seconds": round(final_len, 2), "format": s["format"], "run_id": manifest["run_id"]}
    save_json(OUTPUT / "youtube_metadata.json", meta)
    (OUTPUT / "description.txt").write_text(f"{title}\n\n{description}\n\nTags: {', '.join(tags)}\n", encoding="utf-8")

    ai_shots = sum(1 for _, how, _ in info if how.startswith("AI"))
    char_shots = sum(1 for sc in scenes if sc.get("route") in ("s2v", "i2v"))
    rep = [f"# Production report - {title}", "",
           f"- Episode id: `{manifest['run_id']}` | type: {vtype['label']} | style: {s.get('style')} | quality: {s['render_quality']}",
           f"- Script by: {manifest.get('writer')}", f"- Format: {W}x{H} @ {FPS} fps, length {final_len:.1f}s",
           f"- Animated AI shots: **{ai_shots}/{char_shots}**  (GPU phases: {report.get('phases', {})})",
           f"- Loudness: {measured} LUFS (target {cfg.get('target_loudness_lufs', -14)}) | black-screen warnings: {blacks}",
           f"- Music: {music_note} | ambience: {', '.join(f'{k}: {v}' for k, v in amb_src.items()) or '-'}",
           f"- Thumbnails: {', '.join(p.name for p in thumbs)}", "",
           "| Shot | Kind | Who | Line | Picture | Sound effects | Sec |", "|---|---|---|---|---|---|---|"]
    for (sid, how, dur), sc in zip(info, scenes):
        who = "Narrator" if sc["speaker"] == "narrator" else (cast[sc["speaker"]]["name"] if sc["speaker"] in cast else "-")
        line = (sc["dialogue"] or "-").replace("|", "/")[:90]
        fxs = "; ".join(f"{c['prompt'][:30]} ({fx_sources.get(c['prompt'], '?')})" for c in sc.get("sfx", []))
        rep.append(f"| {sid} | {sc['kind']} {sc.get('framing', '')} | {', '.join(cast[c]['name'] for c in sc['characters'] if c in cast) or '-'} "
                   f"| {who}: {line} | {how} | {fxs or '-'} | {dur:.1f} |")
    if manifest.get("review_findings"):
        rep += ["", "## Script checker notes"] + [f"- {x}" for x in manifest["review_findings"][:15]]
    if notes or report.get("errors"):
        rep += ["", "## Notes"] + [f"- {n}" for n in notes] + [f"- GPU: {e.splitlines()[0][:300]}" for e in report.get("errors", [])]
    (OUTPUT / "production_report.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    log(f"DONE: {video_out.name} ({final_len:.1f}s, {video_out.stat().st_size / 1e6:.1f} MB), {ai_shots}/{char_shots} AI shots, "
        f"{len(overlays)} overlays, {len(sfx_cues)} sound cues, loudness {measured} LUFS")


if __name__ == "__main__":
    main()
