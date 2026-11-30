"""
STEP 3 (flat 2D engine) - draws, animates and edits the whole video right here on GitHub. No GPU, no AI video,
so there is nothing that can glitch: every frame is drawn from the same character recipe.

  1. Turns every beat into an animation description (characters, set, props, camera, caption, infographic)
  2. Measures the voice loudness frame by frame so mouths move exactly with the words
  3. Draws every frame in a hidden browser (several at once) -> one clip per beat
  4. Joins the clips with soft cross-fades (or invisible cuts inside the same moment)
  5. Sound: voices + automatic sound effects (pops, ticks, stamps, notifications ...) + room ambience + music
  6. Final encode, .srt subtitles, 3 thumbnails, YouTube description and a production report
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import VIDEO_TYPES  # noqa: E402
from common import (BUILD, BUNDLE, OUTPUT, ROOT, ffprobe_duration, language_info, load_config, load_json, log,  # noqa: E402
                    run, save_json, slugify, warn)

FPS = 30
SR = 48000
WORK = BUILD / "flat"
PAGE = ROOT / "flat" / "flat.html"
XF = 0.32  # cross-fade length between different moments


# ---------------------------------------------------------------------------
# Specs
# ---------------------------------------------------------------------------
def mouth_envelope(wav: Path, seconds: float) -> list[float]:
    """0..1 mouth opening per video frame, from the loudness of the voice."""
    from audio import read_wav_mono
    n = int(math.ceil(seconds * FPS))
    if not wav.is_file():
        return []
    x = read_wav_mono(wav)
    hop = SR // FPS
    out = []
    for i in range(n):
        seg = x[i * hop:(i + 1) * hop]
        out.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0)
    a = np.array(out)
    if a.max() <= 1e-4:
        return []
    a = a / (np.percentile(a[a > 1e-4], 90) if (a > 1e-4).any() else a.max())
    a = np.clip((a - 0.12) / 0.88, 0, 1) ** 0.8
    sm = np.convolve(a, [0.25, 0.5, 0.25], mode="same")  # soften jitter, keep syllables
    return [round(float(v), 3) for v in sm]


def graphic_items(g: dict) -> list[str]:
    """The texts of a graphic in the order they appear on screen (and are read aloud)."""
    t = g.get("template")
    if t == "vs":
        L, R = g.get("left") or {}, g.get("right") or {}
        return [L.get("title", "")] + list(L.get("points") or []) + [R.get("title", "")] + list(R.get("points") or [])
    if t == "checklist":
        return [it.get("label", "") if isinstance(it, dict) else str(it) for it in g.get("items") or []]
    if t in ("bricks", "icon_row"):
        return [str(x) for x in g.get("labels") or []]
    if t in ("list", "steps", "timeline", "chips"):
        return [(it.get("text", "") if isinstance(it, dict) else str(it)) for it in g.get("items") or []]
    return []


def _tok(w: str) -> str:
    return re.sub(r"[^\w\u0980-\u09FF]+", "", str(w).lower())


def reveal_times(items: list[str], words: list) -> list | None:
    """When each on-screen item is spoken (seconds from the start of the beat), so it pops up exactly then."""
    if not items or not words:
        return None
    toks = [(float(w[0]), _tok(w[2])) for w in words if len(w) >= 3]
    out: list = []
    j = 0
    for it in items:
        keys = [k for k in (_tok(x) for x in str(it).split()) if len(k) >= 3] or [_tok(it)]
        found = None
        for k in range(j, len(toks)):
            tk = toks[k][1]
            if tk and any(key and (tk[:4] == key[:4] if min(len(tk), len(key)) >= 4 else tk == key) for key in keys):
                found = k
                break
        out.append(toks[found][0] if found is not None else None)
        if found is not None:
            j = found + 1
    if sum(1 for x in out if x is not None) < max(1, len(items) // 2):
        return None
    # fill gaps: between known neighbours, or a steady step
    for i, v in enumerate(out):
        if v is None:
            prev = next((out[k] for k in range(i - 1, -1, -1) if out[k] is not None), None)
            nxt = next((out[k] for k in range(i + 1, len(out)) if out[k] is not None), None)
            out[i] = (prev + nxt) / 2 if prev is not None and nxt is not None else (prev + 0.6 if prev is not None else max(0.1, (nxt or 0.6) - 0.6))
    return [round(x, 2) for x in out]


def build_specs(manifest: dict, W: int, H: int) -> list[dict]:
    cast = {c["id"]: c for c in manifest["cast"]}
    palette = manifest.get("palette") or VIDEO_TYPES.get(manifest["settings"]["video_type"], {}).get("palette", "warm_paper")
    beats = manifest["scenes"]
    specs, t0 = [], 0.0
    prev_action: dict[str, str] = {}
    for i, sc in enumerate(beats):
        f = sc["flat"]
        nxt = beats[i + 1] if i + 1 < len(beats) else None
        ov = XF if nxt is not None and nxt.get("transition") == "fade" else 0.0
        D = float(sc["duration"])
        spec = {"W": W, "H": H, "duration": round(D + ov, 3), "t0": round(t0, 3), "palette": palette,
                "channel": manifest.get("channel", ""), "set": f["set"], "flashback": f.get("flashback", False),
                "fade_in": bool(f.get("fade_in")), "fade_out": nxt is None, "_beat": sc["scene_id"], "_ov": ov, "_D": D,
                "assets": manifest.get("assets", {})}
        if nxt is None:
            spec["fade_color"] = "#140d0e"
        for k in ("tag", "headline", "bubble", "graphic", "stamp", "props", "crowd", "crowds", "battle", "time", "weather",
                  "bg_asset_id", "lighting_mood", "vignette_strength", "foreground_occluders", "npc_rules",
                  "insert", "deadline", "hook_banner", "stat_pills", "style_mode", "caption_style"):
            if f.get(k) not in (None, ""):
                spec[k] = f[k] if k != "tag" else {"text": f[k]}
        if f.get("caption"):
            spec["caption"] = dict(f["caption"])
        if spec.get("graphic") and sc.get("words"):
            rv = reveal_times(graphic_items(spec["graphic"]), sc["words"])
            if rv:
                spec["graphic"] = dict(spec["graphic"], reveal=rv)
        bd = f.get("backdrop") if f.get("graphic") else None
        if bd:  # a card or infographic over the living story scene (blurred, dimmed, people still breathing and blinking)
            spec["set"] = bd["set"]
            for k in ("time", "weather"):
                if bd.get(k):
                    spec[k] = bd[k]
            spec["props"] = bd.get("props", [])
            tmpl = f["graphic"].get("template")
            spec.update(dof=8, dark_ui=True, backdrop=True, bg_dim=0.5 if tmpl in ("title_card", "lesson_card") else 0.42,
                        bg_dim_color="#1c0c10" if tmpl in ("title_card", "lesson_card") else "#141012")
        actors = []
        for a in (bd["actors"] if bd else f.get("actors", [])):
            c = cast.get(a["id"])
            if not c:
                continue
            x = dict(a, look=c["look"])
            if prev_action.get(a["id"]):
                x["prev_action"] = prev_action[a["id"]]
            actors.append(x)
        spec["actors"] = actors
        prev_action = {a["id"]: a.get("action", "idle") for a in actors}
        if any(a.get("talk") for a in actors) and sc.get("voice_wav"):
            spec["mouth"] = mouth_envelope(BUNDLE / sc["voice_wav"], D + ov)
            if sc.get("visemes"):
                spec["visemes"] = sc["visemes"][: int(round((D + ov) * FPS)) + 2]
        # word timings drive natural talking gestures (hands move on stressed words, then rest)
        spec["words"] = [[round(a, 2), round(b, 2), len(w), re.sub(r"\W+", "", w)[:24]] for a, b, w in (sc.get("words") or [])][:120]
        cam = dict(f.get("camera") or {"shot": "wide", "move": "push_in"})
        if cam.get("focus") and cam["focus"] not in [a["id"] for a in actors]:
            cam.pop("focus")
        spec["camera"] = cam
        spec["_continue"] = bool(f.get("continue_camera"))
        specs.append(spec)
        t0 += D
    return specs


# ---------------------------------------------------------------------------
# Rendering (each worker process has its own browser)
# ---------------------------------------------------------------------------
def _open_page(W: int, H: int):
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start()
    browser = pw.chromium.launch(args=["--allow-file-access-from-files", "--font-render-hinting=none"])
    page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
    page.goto(PAGE.resolve().as_uri())
    page.wait_for_function("window.FS && FS.gfx && FS.rig && FS.sets && FS.props")
    page.evaluate("() => FS.ready()")
    return pw, browser, page


def _build(page, spec: dict) -> None:
    clean = {k: v for k, v in spec.items() if not k.startswith("_")}
    page.evaluate("s => FS.build(s)", clean)
    page.evaluate("() => FS.ready()")
    page.evaluate("s => FS.build(s)", clean)  # rebuild so text fitting uses the loaded fonts


def plan_cameras(specs: list[dict], W: int, H: int) -> None:
    """Continue the camera move from one beat into the next when they show the same moment."""
    pw, browser, page = _open_page(W, H)
    try:
        prev_end = None
        for spec in specs:
            if spec.get("_continue") and prev_end:
                spec["camera"]["from"] = prev_end
            if spec.get("graphic", {}).get("template") == "map":
                prev_end = None
                continue
            _build(page, spec)
            prev_end = page.evaluate(f"FS.cameraAt({spec['_D']:.4f})")
    finally:
        browser.close()
        pw.stop()


def render_batch(jobs: list[tuple[dict, str]], W: int, H: int) -> list[str]:
    pw, browser, page = _open_page(W, H)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    done = []
    try:
        import hashlib as _hl
        clip_cache = BUILD / "clip_cache"
        use_cache = os.environ.get("CLIP_CACHE", "on").lower() not in ("off", "0", "false", "no")
        if use_cache:
            clip_cache.mkdir(parents=True, exist_ok=True)
        for spec, out in jobs:
            cache_key = _hl.sha256(json.dumps({k: v for k, v in spec.items() if not k.startswith("_")}, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:24]
            cached_mp4 = clip_cache / f"{cache_key}_{W}x{H}.mp4"
            if use_cache and cached_mp4.is_file() and cached_mp4.stat().st_size > 2000:
                shutil.copy(cached_mp4, out)
                done.append(out)
                continue
            _build(page, spec)
            n = max(2, round(spec["duration"] * FPS))
            proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg",
                                     "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-pix_fmt", "yuv420p",
                                     "-r", str(FPS), out], stdin=subprocess.PIPE)
            for i in range(n):
                page.evaluate(f"FS.seek({i / FPS:.5f})")
                proc.stdin.write(page.screenshot(type="jpeg", quality=93))
            proc.stdin.close()
            if proc.wait() != 0:
                raise RuntimeError(f"ffmpeg failed for {out}")
            if use_cache and Path(out).is_file():
                try:
                    shutil.copy(out, cached_mp4)
                except OSError:
                    pass
            done.append(out)
    finally:
        browser.close()
        pw.stop()
    if errors:
        raise RuntimeError("drawing error: " + errors[0][:300])
    return done


def render_map(spec: dict, out: Path, W: int, H: int, credits: list[str]) -> None:
    import research
    from motion import Motion
    g = dict(spec["graphic"])
    geo, credit = research.map_geojson(g.get("year"), WORK / "geo")
    if credit:
        credits.append("Map data: " + credit)
    g["credit"] = credit
    with Motion(W, H, "paper") as m:
        m.render("map", g, spec["duration"], out, geo_path=geo)


# ---------------------------------------------------------------------------
# Sound design
# ---------------------------------------------------------------------------
AMBIENCE = {"tea_stall": "city", "street": "city", "rooftop": "city", "restaurant": "murmur", "event_hall": "murmur",
            "shop": "murmur", "classroom": "murmur", "kitchen": "room_tone", "office": "room_tone", "living_room": "room_tone",
            "bedroom": "room_tone", "study_night": "room_tone", "clinic": "room_tone", "park": "birds", "village": "birds"}


def auto_cues(spec: dict, start: float) -> list[tuple[float, str, float]]:
    """Sound effects that match what appears on screen (time, effect, gain dB)."""
    cues = []
    D = spec["_D"]
    g = spec.get("graphic") or {}
    t = g.get("template")
    if t == "clock":
        cues += [(start + 0.35 + k * 0.5, "tick", -20) for k in range(int(max(1, D * 0.55) / 0.5))]
    elif t == "checklist":
        step = min(0.55, (spec["duration"] * 0.6) / max(1, len(g.get("items", []))))
        cues += [(start + 0.45 + k * step, "pop", -19) for k in range(len(g.get("items", [])))]
        if any(it.get("state") == "fix" for it in g.get("items", [])):
            cues.append((start + spec["duration"] * 0.55, "ding", -18))
    elif t == "phone_chat":
        step = min(0.9, (spec["duration"] * 0.7) / max(1, len(g.get("messages", []))))
        cues += [(start + 0.35 + k * step, "pop", -18) for k in range(len(g.get("messages", [])))]
    elif t == "bricks":
        step = min(0.32, (spec["duration"] * 0.6) / max(1, len(g.get("labels", []))))
        cues += [(start + 0.5 + k * step, "thud", -20) for k in range(len(g.get("labels", [])))]
    elif t == "scale":
        cues.append((start + D * 0.35 + 0.3, "thud", -17))
    elif t == "note":
        cues.append((start + 0.6, "typing", -24))
    elif t == "compare":
        cues += [(start + 0.2, "pop", -18), (start + spec["duration"] * 0.42, "pop", -16), (start + spec["duration"] * 0.5, "ding", -19)]
    elif t in ("title_card",):
        cues += [(start + 0.05, "riser", -24), (start + 0.5, "chime", -18)]
    elif t == "lesson_card":
        cues.append((start + 0.15, "chime", -19))
    elif t in ("counter", "bars"):
        cues.append((start + 0.1, "riser", -24))
    elif t:
        cues.append((start + 0.1, "pop", -20))
    hd = spec.get("headline") or {}
    for k, _ in enumerate(hd.get("icons", [])):
        cues.append((start + 0.4 + k * 0.35, "pop", -19))
    if spec.get("bubble"):
        cues.append((start + 0.25, "pop", -19))
    if spec.get("stamp"):
        cues.append((start + min(1.0, D * 0.45) + 0.2, "impact", -15))
    for p in spec.get("props") or []:
        if p.get("appear") is not None:
            cues.append((start + float(p["appear"]) + 0.1, "pop", -18))
    for a in spec.get("actors", []):
        em = a.get("emote")
        if em in ("idea", "exclaim"):
            cues.append((start + 0.3, "ding", -20))
        elif em in ("heart", "question", "sparkle", "money", "check"):
            cues.append((start + 0.3, "pop", -19))
        elif em == "cross":
            cues.append((start + 0.3, "buzz", -22))
        if a.get("hold") == "phone" and a.get("action") == "phone_look":
            cues.append((start + 0.2, "buzz", -24))
    # v8 Cinema Drama synchronized Foley cues (macro POV inserts, deadline ticks, zoom_punch sub-thuds)
    ins = spec.get("insert") or {}
    ik = ins.get("kind")
    if ik == "admit_card_or_form":
        cues.append((start + 0.08, "paper_slide", -17))
        if ins.get("sign", True):
            cues.append((start + 0.55, "pen_scribble", -15))
    elif ik == "exam_sheet":
        cues += [(start + 0.08, "paper_slide", -17), (start + 0.45, "red_mark", -16), (start + 1.28, "sub_thud", -14)]
    elif ik == "table_topdown":
        cues += [(start + 0.25, "paper_slide", -18), (start + 0.7, "teacup_clink", -18)]
    elif ik == "merit_list":
        cues += [(start + 0.1, "paper_slide", -18), (start + 0.85, "ding", -17)]
    elif ik == "pov_hands_emotion":
        cues.append((start + 0.22, "paper_slide" if ins.get("mode") != "plead_feet" else "sub_thud", -17))
    if spec.get("deadline"):
        cues.append((start + 0.12, "tick", -19))
    if (spec.get("camera") or {}).get("move") == "zoom_punch":
        cues.append((start + 0.05, "sub_thud", -15))
    if spec.get("tag"):
        cues.append((start + 0.04, "whoosh", -22))
    return cues


def build_audio(manifest: dict, specs: list[dict], starts: list[float], total: float, cfg: dict) -> tuple[Path, Path, Path | None, dict]:
    import sfx
    from audio import lj_cut_offset, loop_to, place, place_stereo, read_wav_mono, write_wav_mono, write_wav_stereo
    cache = WORK / "sfx"
    n = int(total * SR) + SR
    voice_lr = np.zeros((n, 2), np.float32)
    fx = np.zeros(n, np.float32)
    beats = manifest["scenes"]
    use_lj = bool(cfg.get("lj_cuts", True))
    for bi, (sc, spec, st) in enumerate(zip(beats, specs, starts)):
        w = BUNDLE / sc.get("voice_wav", "")
        if sc.get("voice_wav") and w.is_file():
            v = read_wav_mono(w)[: int((spec["_D"] + spec["_ov"]) * SR)]
            lj = lj_cut_offset(beats[bi - 1] if bi > 0 else None, sc) if use_lj else 0.0
            # Subtle stereo pan tied to speaking character's screen slot (-0.22 left .. +0.22 right)
            pan = 0.0
            if sc.get("speaker") != "narrator":
                spk_a = next((a for a in (spec.get("actors") or []) if a.get("id") == sc.get("speaker")), None)
                if spk_a:
                    sl = spk_a.get("slot", "center")
                    pan = {"far_left": -0.26, "left": -0.20, "center_left": -0.10, "center": 0.0,
                           "center_right": 0.10, "right": 0.20, "far_right": 0.26}.get(sl, 0.0)
            place_stereo(voice_lr, v, max(0.0, st + lj), 1.0, pan=pan)
    used: dict[str, str] = {}
    cues = []
    for i, (sc, spec, st) in enumerate(zip(beats, specs, starts)):
        cues += auto_cues(spec, st)
        for name in sc["flat"].get("sfx", []):
            cues.append((st + 0.3, name, -16))
        if i and sc.get("transition") == "fade":
            cues.append((max(0, st - 0.12), "whoosh", -27))
    for t, name, gain in cues:
        path, src = sfx.resolve(name, cache)
        if not path:
            continue
        used[name] = src
        place(fx, sfx.read_audio(path), t, 10 ** (gain / 20), fade=0.004)
    # ambience: one quiet loop per set, softly faded in and out
    if cfg.get("ambience", True):
        amb_db = float(cfg.get("ambience_volume_db", -26)) - 5
        i = 0
        while i < len(beats):
            name = specs[i]["set"]["name"]
            j = i
            while j + 1 < len(beats) and specs[j + 1]["set"]["name"] == name:
                j += 1
            kind = AMBIENCE.get(name)
            if kind and not specs[i].get("flashback"):
                path, src = sfx.resolve(kind, cache, loop=True)
                if path:
                    span = starts[j] + specs[j]["_D"] - starts[i]
                    place(fx, loop_to(sfx.read_audio(path), span), starts[i], 10 ** (amb_db / 20), fade=0.6)
                    used["ambience " + kind] = src
            i = j + 1
    vw, fw = WORK / "voice.wav", WORK / "fx.wav"
    write_wav_stereo(vw, voice_lr[: int(total * SR)])
    write_wav_mono(fw, fx[: int(total * SR)])
    music = None
    src = manifest["settings"].get("music_source", "ai")
    if src != "none" and cfg.get("music", True):
        from music_gen import compose_drama_score, make_music
        mood = manifest.get("music_mood") or VIDEO_TYPES.get(manifest["settings"]["video_type"], {}).get("music", "calm")
        music = WORK / "music.wav"
        story_arc = (manifest.get("storyboard") or {}).get("story_arc") or {}
        if story_arc and cfg.get("act_driven_score", True) and len(starts) == len(specs):
            acts_tl = []
            for act_key, info in story_arc.items():
                bs = [b - 1 for b in (info.get("beats") or []) if 1 <= b <= len(starts)]
                if bs:
                    acts_tl.append((starts[min(bs)], starts[max(bs)] + specs[max(bs)]["_D"], act_key))
            acts_tl.sort(key=lambda x: x[0])
            used["music"] = compose_drama_score(acts_tl, total + 1, music, manifest["run_id"], prefer_user=(src == "folder"))
        else:
            used["music"] = make_music(mood if mood in ("uplifting", "comedic", "tense", "sad", "mysterious", "calm", "epic") else "calm",
                                       total + 1, music, manifest["run_id"], prefer_user=(src == "folder"))
    return vw, fw, music, used


# ---------------------------------------------------------------------------
# Thumbnails (drawn by the same engine, so they match the video exactly)
# ---------------------------------------------------------------------------
THUMB_BG = ["#1f6f8b", "#e2572b", "#6a3fa0", "#1f8a5b", "#d63a5a", "#2a4fbf"]


_BIG_ITEMS = {"safe", "vault_door", "altar", "drink_crate", "money_bag", "gold_bars", "cash_stack", "jewelry_case", "diamond_pedestal", "treasure_chest",
              "duffel_bag", "police_car", "atm", "crystal_ball", "goods_shelf", "fruit_stall", "spice_sacks", "hospital_bed", "throne", "cannon"}


def shade_hex(c: str, k: float) -> str:
    try:
        n = int(c.lstrip("#"), 16)
        r, g, b = n >> 16, (n >> 8) & 255, n & 255
        f = (lambda v: int(v + (255 - v) * k)) if k > 0 else (lambda v: int(v * (1 + k)))
        return "#%02x%02x%02x" % (f(r), f(g), f(b))
    except ValueError:
        return c


def _historical(manifest: dict, specs: list[dict], main_id) -> tuple:
    """the historical figure of the video (Napoleon, Victor Lustig, Siraj-ud-Daulah ...): a cast member who lives in a past era."""
    new_sets = {st for e, d in C_ERAS().items() if e in ("modern", "near_future", "far_future") for st in d.get("sets", [])} | \
        {"street", "office", "living_room", "tea_stall", "bank_hall", "market_street", "bazaar", "shop", "classroom", "restaurant", "kitchen",
         "bedroom", "dining_room", "village_home", "composed", "park", "rooftop", "hospital_ward", "police_station", "train_station"}
    old_sets = {st for e, d in C_ERAS().items() if e not in ("modern", "near_future", "far_future") for st in d.get("sets", [])} - new_sets
    old_presets = {p for e, d in C_ERAS().items() if e not in ("modern", "near_future", "far_future") for p in d.get("presets", [])}
    score: dict[str, int] = {}
    for c in manifest.get("cast", []):
        if c["id"] == main_id:
            continue
        if c.get("preset") in old_presets:
            score[c["id"]] = score.get(c["id"], 0) + 2
    for sp in specs:
        if (sp.get("set") or {}).get("name") in old_sets:
            for a in sp.get("actors", []):
                if a["id"] != main_id:
                    score[a["id"]] = score.get(a["id"], 0) + 1
    if not score:
        return None, None, ""
    hid = max(score, key=score.get)
    spec = next((a for sp in specs for a in sp.get("actors", []) if a["id"] == hid), None)
    year = ""
    for sp in specs:
        if any(a["id"] == hid for a in sp.get("actors", [])):
            m = re.search(r"\b(1\d{3}|20[0-2]\d)\b", json.dumps(sp.get("tag") or "") + " " + json.dumps((sp.get("caption") or {}).get("text", "")))
            if m:
                year = m.group(1)
                break
    return hid, spec, year


def _key_object(manifest: dict, specs: list[dict], main_id) -> str:
    """the object the story is about (the safe, the magic drink, the gold ...), for the thumbnail."""
    try:
        import items as IT
    except ImportError:
        return ""
    drawn = {p.get("kind") for sp in specs for p in (sp.get("props") or [])} | {a.get("hold") for sp in specs for a in sp.get("actors", [])}
    for text in [manifest.get("title", ""), manifest.get("thumbnail_text", ""), " ".join(sc.get("dialogue", "") for sc in manifest.get("scenes", []))]:
        for k in IT.find(text) + IT.find_held(text):
            if k in drawn and k not in ("money", "phone", "book", "cup", "document", "letter", "tent_stall", "queue_posts", "bench"):
                return k
    return ""


def C_ERAS() -> dict:
    import catalog
    return catalog.ERAS


def make_thumbs(manifest: dict, specs: list[dict], portrait: bool) -> list[Path]:
    """v7 High-CTR Thumbnail Studio: 3 x 1280x720 A/B/C variants + optional 1080x1920 Shorts cover."""
    import thumbnail_studio as TS
    scene_specs = [sp for sp in specs if sp.get("actors")]
    count: dict[str, int] = {}
    for sc in manifest.get("scenes", []):
        if sc.get("speaker") and sc["speaker"] != "narrator":
            count[sc["speaker"]] = count.get(sc["speaker"], 0) + 2
        for cid in sc.get("characters", []):
            count[cid] = count.get(cid, 0) + 1
    face = manifest.get("thumbnail_face") or {}
    main_id = face.get("id") if face.get("id") in count else (max(count, key=count.get) if count else None)
    hist_id, hist_spec, year = _historical(manifest, specs, main_id)
    key = _key_object(manifest, specs, main_id)
    variants = TS.build_thumbnail_variants(manifest, specs, portrait=portrait, key_object=key, hist_id=hist_id, hist_spec=hist_spec, year=year)
    pw, browser, page = _open_page(1280, 720)
    out = []
    try:
        for name, v in variants:
            page.set_viewport_size({"width": int(v["W"]), "height": int(v["H"])})
            _build(page, v)
            page.evaluate("FS.seek(2.6)")
            png = WORK / (name + ".png")
            page.screenshot(path=str(png), type="png")
            from PIL import Image
            Image.open(png).convert("RGB").save(OUTPUT / name, quality=93, optimize=True)
            out.append(OUTPUT / name)
    finally:
        browser.close()
        pw.stop()
    return out


def generate_previs_html(manifest: dict, specs: list[dict], out_path: Path, thumbs_map: dict[str, str] | None = None) -> Path:
    """Build a visual Pre-Vis QA contact sheet HTML showing every beat's framing, asset, actor tiers, and caption."""
    import html as _html
    thumbs_map = thumbs_map or {}
    cards = []
    for sc, sp in zip(manifest.get("scenes") or [], specs):
        sid = sc.get("scene_id", sp.get("_beat", ""))
        bg_id = sp.get("bg_asset_id") or (sp.get("set") or {}).get("name", "-")
        cam = sp.get("camera") or {}
        actors = ", ".join(f"{a['id']}[{a.get('tier', 'FOCAL').replace('FOCAL_', '')}:{a.get('action', 'idle')}]" for a in (sp.get("actors") or []))
        g = (sp.get("graphic") or {}).get("template") or ""
        img_html = f'<img src="{_html.escape(thumbs_map[sid])}" alt="{_html.escape(sid)}"/>' if sid in thumbs_map else (
            f'<div class="ph"><b>{_html.escape(bg_id)}</b><br/>{_html.escape(cam.get("shot", "medium"))} / {_html.escape(cam.get("move", "push_in"))}</div>'
        )
        cards.append(
            f'<div class="card">{img_html}<div class="meta"><span class="id">{_html.escape(sid)}</span>'
            f'<span class="dur">{sp.get("_D", 0):.1f}s</span>'
            f'{f"<span class=badge>{_html.escape(g)}</span>" if g else ""}</div>'
            f'<div class="line">{_html.escape(sc.get("dialogue", ""))}</div>'
            f'<div class="sub">BG: {_html.escape(bg_id)} · Mood: {_html.escape(str(sp.get("lighting_mood", "default")))}</div>'
            f'<div class="sub">Cast: {_html.escape(actors or "-")}</div></div>'
        )
    doc = (
        "<!doctype html><html><head><meta charset='utf-8'><title>Pre-Vis Board - " + _html.escape(manifest.get("title", "")) + "</title>"
        "<style>body{font-family:system-ui,sans-serif;background:#161413;color:#f2ece0;margin:24px}"
        "h1{margin:0 0 8px}p.sub{color:#b9b2a6;margin:0 0 20px}"
        ".grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}"
        ".card{background:#23201e;border:1px solid #3a3430;border-radius:10px;padding:10px;display:flex;flex-direction:column;gap:6px}"
        ".card img{width:100%;border-radius:6px;display:block}"
        ".ph{height:130px;border-radius:6px;background:#2e2926;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#d8a54a;text-align:center;font-size:13px}"
        ".meta{display:flex;gap:8px;align-items:center;font-size:12px}.id{font-weight:700;color:#ffd400}.dur{color:#aaa}"
        ".badge{background:#c94a20;color:#fff;padding:1px 6px;border-radius:4px;font-size:11px}"
        ".line{font-size:14px;line-height:1.35}.sub{font-size:11px;color:#b5aca0}</style></head><body>"
        f"<h1>Pre-Vis Contact Sheet — {_html.escape(manifest.get('title', 'Flat Studio v7'))}</h1>"
        f"<p class='sub'>{len(specs)} beats · Format: {_html.escape(manifest.get('settings', {}).get('format', 'shorts'))} · Culture: {_html.escape(manifest.get('storyboard', {}).get('culture', '-'))}</p>"
        "<div class='grid'>" + "".join(cards) + "</div></body></html>"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(doc, encoding="utf-8")
    return out_path


# ---------------------------------------------------------------------------
def main() -> None:
    manifest = load_json(BUNDLE / "manifest.json")
    cfg = load_config()
    s = manifest["settings"]
    portrait = s["format"] == "shorts"
    W, H = (1080, 1920) if portrait else (1920, 1080)
    shutil.rmtree(WORK, ignore_errors=True)
    (WORK / "clips").mkdir(parents=True, exist_ok=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    specs = build_specs(manifest, W, H)
    import visual_qa as VQA
    qa_fixes = VQA.audit_specs(specs)
    if qa_fixes:
        manifest.setdefault("review_findings", []).extend(qa_fixes[:10])
    starts = [sp["t0"] for sp in specs]
    total = starts[-1] + specs[-1]["_D"] + 0.6
    specs[-1]["duration"] = round(specs[-1]["_D"] + 0.6, 3)  # hold the last card a moment
    specs[-1]["_D"] = specs[-1]["duration"]
    log(f"Flat 2D: {len(specs)} beats, {total:.1f}s, {W}x{H}")
    plan_cameras(specs, W, H)
    save_json(WORK / "specs.json", specs)
    if "--previs" in sys.argv or cfg.get("previs_board", True):
        thumbs_map = {}
        if "--previs" in sys.argv:
            pw, browser, page = _open_page(W, H)
            try:
                (OUTPUT / "previs_frames").mkdir(parents=True, exist_ok=True)
                for sp in specs:
                    _build(page, sp)
                    page.evaluate(f"FS.seek({sp['_D'] * 0.5:.3f})")
                    fn = f"previs_frames/{sp['_beat']}.jpg"
                    page.screenshot(path=str(OUTPUT / fn), type="jpeg", quality=82)
                    thumbs_map[sp["_beat"]] = fn
            finally:
                browser.close()
                pw.stop()
            generate_previs_html(manifest, specs, OUTPUT / "previs_board.html", thumbs_map)
            log(f"Pre-Vis contact sheet ready: {OUTPUT / 'previs_board.html'}")
            return
        generate_previs_html(manifest, specs, OUTPUT / "previs_board.html")

    # ---- draw all beats (in parallel)
    credits: list[str] = []
    jobs, maps = [], []
    for sp in specs:
        out = str(WORK / "clips" / f"{sp['_beat']}.mp4")
        (maps if (sp.get("graphic") or {}).get("template") == "map" else jobs).append((sp, out))
    for sp, out in maps:
        try:
            render_map(sp, Path(out), W, H, credits)
        except Exception as e:
            warn(f"{sp['_beat']}: map failed ({e}) - showing the text instead")
            sp["graphic"] = {"template": "big_text", "text": sp["graphic"].get("title") or ""}
            jobs.append((sp, out))
    workers = max(1, min(int(cfg.get("flat_render_workers", 0) or (os.cpu_count() or 2)), 4, len(jobs)))
    batches = [jobs[i::workers] for i in range(workers)]
    log(f"Drawing {sum(round(sp['duration'] * FPS) for sp, _ in jobs)} frames with {workers} browser(s)...")
    with cf.ProcessPoolExecutor(workers) as ex:
        for fut in cf.as_completed([ex.submit(render_batch, b, W, H) for b in batches if b]):
            fut.result()
    log("All beats drawn")

    # ---- join: invisible cuts inside a moment, soft cross-fades between moments
    clips = [WORK / "clips" / f"{sp['_beat']}.mp4" for sp in specs]
    groups, cur = [], [0]
    for i in range(1, len(specs)):
        if specs[i - 1]["_ov"] > 0:
            groups.append(cur)
            cur = [i]
        else:
            cur.append(i)
    groups.append(cur)
    inputs, graph = [], []
    for c in clips:
        inputs += ["-i", str(c)]
    labels = []
    for k, g in enumerate(groups):
        if len(g) == 1:
            graph.append(f"[{g[0]}:v]settb=AVTB,setpts=PTS-STARTPTS,fps={FPS}[g{k}]")
        else:
            graph.append("".join(f"[{i}:v]" for i in g) + f"concat=n={len(g)}:v=1:a=0,settb=AVTB,fps={FPS}[g{k}]")
        labels.append(f"[g{k}]")
    last = labels[0]
    for k in range(1, len(groups)):
        first = groups[k][0]
        ov = specs[groups[k - 1][-1]]["_ov"]
        graph.append(f"{last}{labels[k]}xfade=transition=fade:duration={ov:.3f}:offset={starts[first]:.3f}[x{k}]")
        last = f"[x{k}]"
    joined = WORK / "joined.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(graph), "-map", last,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-r", str(FPS), str(joined)])

    # ---- sound
    vw, fw, music, sounds = build_audio(manifest, specs, starts, total, cfg)
    from audio import mix_master
    mixed = WORK / "mix.wav"
    loud = mix_master(vw, fw, music, float(cfg.get("music_volume_db", -19)) - 2, float(cfg.get("target_loudness_lufs", -14)), mixed)

    # ---- final encode
    title = manifest["title"]
    slug = slugify(re.sub(r"[^\x00-\x7f]", " ", title)) or f"video-{manifest['run_id']}"
    video_out = OUTPUT / f"{slug}.mp4"
    post = []
    if cfg.get("film_grain", True):
        post.append("noise=alls=2:allf=t")
    post.append("format=yuv420p")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(joined), "-i", str(mixed), "-vf", ",".join(post),
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "14M", "-bufsize", "28M",
         "-profile:v", "high", "-r", str(FPS), "-g", str(FPS // 2), "-bf", "2", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
         "-movflags", "+faststart", "-t", f"{total:.3f}", str(video_out)])

    # ---- subtitles file (captions are already part of the picture)
    srt = OUTPUT / "subtitles.srt"
    from audio import srt_time
    with open(srt, "w", encoding="utf-8") as fh:
        k = 0
        for sc, sp, st in zip(manifest["scenes"], specs, starts):
            if not sc.get("dialogue"):
                continue
            k += 1
            fh.write(f"{k}\n{srt_time(st + 0.2)} --> {srt_time(st + sp['_D'])}\n{sc['dialogue']}\n\n")
    if s.get("subtitles") == "none":
        srt.unlink(missing_ok=True)

    thumbs = make_thumbs(manifest, specs, portrait)

    # ---- metadata + report
    final_len = ffprobe_duration(video_out)
    qc = run(["ffmpeg", "-hide_banner", "-i", str(video_out), "-af", "ebur128", "-f", "null", "-"], check=False).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", qc)
    measured = float(m[-1]) if m else None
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
    credit_txt = ("\n\nCredits:\n" + "\n".join(f"- {c}" for c in credits)) if credits else ""
    description = (f"{manifest.get('description', '').strip()}\n\n{hashtags}{credit_txt}\n\n"
                   "Animated with Flat Studio (free flat-2D engine); voices are synthetic (Microsoft neural voices).")
    meta = {"title": title[:100], "description": description[:4900], "tags": tags,
            "category_id": str(cfg.get("youtube_category_id", "27" if s["video_type"] in ("lesson", "explainer") else "1")),
            "default_language": language_info(s["language"])[0], "made_for_kids": bool(cfg.get("youtube_made_for_kids", False)),
            "contains_synthetic_media": bool(cfg.get("youtube_contains_synthetic_media", True)), "privacy": s.get("youtube", "off"),
            "video_file": video_out.name, "thumbnail_file": thumbs[0].name if thumbs else "",
            "thumbnail_variants": [p.name for p in thumbs], "subtitles_file": srt.name if srt.exists() else "",
            "duration_seconds": round(final_len, 2), "format": s["format"], "run_id": manifest["run_id"]}
    save_json(OUTPUT / "youtube_metadata.json", meta)
    (OUTPUT / "description.txt").write_text(f"{title}\n\n{description}\n\nTags: {', '.join(tags)}\n", encoding="utf-8")
    cast = {c["id"]: c for c in manifest["cast"]}
    rep = [f"# Production report - {title}", "",
           f"- Episode id: `{manifest['run_id']}` | type: {VIDEO_TYPES[s['video_type']]['label']} | era: {manifest.get('era', '-')}"
           + (f" | series: {manifest['series']['name']} episode {manifest['series']['episode']}" if manifest.get("series") else ""),
           f"- Script: {manifest.get('writer')}" + (f" | from YOUR script ({manifest.get('script_mode')})" if manifest.get("custom_script") else ""),
           f"- Writer note: {manifest.get('writer_note', '')}",
           f"- Voice engine: {manifest.get('voice_note') or manifest.get('voice_engine', '-')}"
           + ("".join(f"\n  - Gemini voice error: `{e[:200]}`" for e in (manifest.get("gemini_voice_errors") or [])[:4])
              if manifest.get("voice_engine") != "gemini" else ""),
           f"- Lip-sync: {manifest.get('lipsync_note', '-')}",
           f"- Format: {W}x{H} @ {FPS} fps, length {final_len:.1f}s | loudness {measured} LUFS (measured before: {loud.get('input_i')})",
           f"- Sounds: {', '.join(f'{k} ({v})' for k, v in sounds.items())}",
           f"- Thumbnails: {', '.join(p.name for p in thumbs)}", "",
           "| Beat | Picture | Who | Line | Sec |", "|---|---|---|---|---|"]
    for sc, sp in zip(manifest["scenes"], specs):
        g = (sp.get("graphic") or {}).get("template")
        pic = f"infographic: {g}" if g else f"{sp['set']['name']} / {sp['camera'].get('shot')}" + (" (memory)" if sp.get("flashback") else "")
        who = "Narrator" if sc["speaker"] == "narrator" else cast.get(sc["speaker"], {}).get("name", sc["speaker"])
        rep.append(f"| {sc['scene_id']} | {pic} | {who} | {(sc['dialogue'] or '-').replace('|', '/')[:90]} | {sp['_D']:.1f} |")
    if manifest.get("review_findings"):
        rep += ["", "## Director notes"] + [f"- {x}" for x in manifest["review_findings"][:15]]
    (OUTPUT / "production_report.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    log(f"DONE: {video_out.name} ({final_len:.1f}s, {video_out.stat().st_size / 1e6:.1f} MB), loudness {measured} LUFS")


def main_dual() -> None:
    if "--both-formats" in sys.argv:
        manifest_path = BUNDLE / "manifest.json"
        m = load_json(manifest_path)
        orig_fmt = m["settings"].get("format", "shorts")
        for fmt in ("shorts", "landscape"):
            m["settings"]["format"] = fmt
            save_json(manifest_path, m)
            log(f"=== Dual-Format Export: rendering {fmt.upper()} ===")
            main()
            # Preserve format-tagged copy
            slug = slugify(re.sub(r"[^\x00-\x7f]", " ", m["title"])) or f"video-{m['run_id']}"
            src_mp4 = OUTPUT / f"{slug}.mp4"
            if src_mp4.is_file():
                shutil.copy(src_mp4, OUTPUT / f"{slug}_{fmt}.mp4")
        m["settings"]["format"] = orig_fmt
        save_json(manifest_path, m)
    else:
        main()


if __name__ == "__main__":
    main_dual()
