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
        for k in ("tag", "headline", "bubble", "graphic", "stamp", "props", "crowd", "crowds", "battle", "time", "weather"):
            if f.get(k):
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
        for spec, out in jobs:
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
    return cues


def build_audio(manifest: dict, specs: list[dict], starts: list[float], total: float, cfg: dict) -> tuple[Path, Path, Path | None, dict]:
    import sfx
    from audio import loop_to, place, read_wav_mono, write_wav_mono
    cache = WORK / "sfx"
    n = int(total * SR) + SR
    voice, fx = np.zeros(n, np.float32), np.zeros(n, np.float32)
    beats = manifest["scenes"]
    for sc, spec, st in zip(beats, specs, starts):
        w = BUNDLE / sc.get("voice_wav", "")
        if sc.get("voice_wav") and w.is_file():
            v = read_wav_mono(w)[: int((spec["_D"] + spec["_ov"]) * SR)]
            place(voice, v, st, 1.0)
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
    write_wav_mono(vw, voice[: int(total * SR)])
    write_wav_mono(fw, fx[: int(total * SR)])
    music = None
    src = manifest["settings"].get("music_source", "ai")
    if src != "none" and cfg.get("music", True):
        from music_gen import make_music
        mood = manifest.get("music_mood") or VIDEO_TYPES.get(manifest["settings"]["video_type"], {}).get("music", "calm")
        music = WORK / "music.wav"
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
    """Three click-worthy thumbnails (1280x720). What works on YouTube: ONE big expressive face, 2-4 huge outlined words
    with one key word in yellow, strong contrast (bright subject on a dark or bold background), at most one arrow, nothing
    important in the bottom-right corner (the video length covers it)."""
    text = (manifest.get("thumbnail_text") or manifest["title"]).strip()
    words = text.split()
    if len(words) > 5:
        text = " ".join(words[:5])
        words = words[:5]
    hl = [max(words, key=len)] if words else []
    face = manifest.get("thumbnail_face") or {}
    scene_specs = [sp for sp in specs if sp.get("actors")]
    count: dict[str, int] = {}
    for sc in manifest.get("scenes", []):
        if sc.get("speaker") and sc["speaker"] != "narrator":
            count[sc["speaker"]] = count.get(sc["speaker"], 0) + 2
        for cid in sc.get("characters", []):
            count[cid] = count.get(cid, 0) + 1
    main_id = face.get("id") if face.get("id") in count else (max(count, key=count.get) if count else None)
    expr = face.get("expression") or "shocked"
    home = next((sp for sp in scene_specs if any(a["id"] == main_id for a in sp["actors"])), scene_specs[0] if scene_specs else specs[0])
    base = {k: v for k, v in home.items() if k in ("palette", "set", "time", "weather", "assets")}
    base["no_front"] = True  # no tables or counters in front of the faces
    me = next((a for a in home.get("actors", []) if a["id"] == main_id), None)
    held = next((a.get("hold") for sp in scene_specs for a in sp["actors"] if a["id"] == main_id and a.get("hold")), "")
    others = [a for sp in scene_specs for a in sp["actors"] if a["id"] != main_id]
    other = others[0] if others else None
    title_card = next((sp["graphic"] for sp in specs if (sp.get("graphic") or {}).get("template") == "title_card"), None)
    badge = (title_card or {}).get("number") or (f"EP {manifest['series']['episode']}" if manifest.get("series", {}).get("episode") else "")
    tw, th = 1280, 720
    bg = THUMB_BG[sum(map(ord, manifest.get("title", "x"))) % len(THUMB_BG)]
    bg2 = THUMB_BG[(THUMB_BG.index(bg) + 3) % len(THUMB_BG)]
    hist_id, hist_spec, year = _historical(manifest, specs, main_id)
    key = _key_object(manifest, specs, main_id)
    variants = []
    if me:
        hero = dict(me, view="front", expression=expr, action="idle" if expr in ("shocked", "surprised", "scared") else me.get("action", "idle"),
                    talk=False, emote="", label="", slot="center", x=1000, pose="stand", seat=None, at_table=False)
        hero.pop("walk_to", None)
        # A: SHOCK + OBJECT - a huge shocked face, the key object of the story circled in red, huge words, an arrow
        props_a = []
        if key:
            big = key in _BIG_ITEMS
            props_a = [{"kind": key, "x": 760, "y": 1175 if big else 1110, "scale": 0.95 if big else 1.8, "layer": "front", "force_front": True},
                       {"kind": "thumb_circle", "x": 760, "y": 1075 if big else 1165, "w": 190 if big else 125, "h": 150 if big else 115, "layer": "front", "force_front": True}]
        variants.append(dict(base, W=tw, H=th, duration=3, actors=[hero], dof=16, bg_dim=0.38, glow="#ffd98a", sticker=7, props=props_a,
                             camera={"shot": "close", "focus": hero["id"], "move": "static", "offset": -0.22},
                             thumb={"style": "pop", "text": text, "highlight": hl, "side": "left", "badge": badge, "width": 0.46, "size": 150,
                                    "mark": "!" if not key else "", "mark_x": 0.42, "mark_y": 0.18}))
        # B: VERSUS - the hero against the historical figure (or the rival), split colours, medallions, VS badge, a year tag
        rival = None
        if hist_spec:
            rival = dict(hist_spec, view="three_quarter", expression="smug", talk=False, emote="", label="", slot="right", x=1215, pose="stand",
                         seat=None, at_table=False, action="point", hold2="")
        elif others:
            rival = dict(others[0], view="three_quarter", expression="angry" if expr != "angry" else "shocked", talk=False, emote="", label="", slot="right",
                         x=1215, pose="stand", seat=None, at_table=False, action="point", hold="", hold2="")
        if rival:
            rival.pop("walk_to", None)
            h2 = dict(hero, view="three_quarter", slot="left", x=785, action="idle")
            tags = [{"text": year, "x": 0.71, "y": 0.78, "color": "#e23b2e"}, {"text": "TODAY" if not re.search(r"[ঀ-৿]", text) else "আজ", "x": 0.29, "y": 0.78, "color": "#111", "rot": 4}] if year else []
            variants.append({"W": tw, "H": th, "duration": 3, "palette": base.get("palette"), "set": {"name": "paper"}, "bg_color": bg, "split_color": bg2, "split_dx": 0.0,
                             "actors": [h2, rival], "sticker": 7, "no_front": True,
                             "props": [{"kind": "thumb_medallion", "x": 785, "y": 1110, "r": 200, "color": shade_hex(bg, 0.12), "layer": "behind"},
                                       {"kind": "thumb_medallion", "x": 1215, "y": 1110, "r": 200, "color": shade_hex(bg2, 0.12), "layer": "behind"}],
                             "camera": {"shot": "close", "focus_x": 1000, "move": "static", "zoom": 1.18},
                             "thumb": {"style": "pop", "text": text, "highlight": hl, "side": "left", "width": 0.36, "size": 110, "vs": True, "vs_y": 0.56, "tags": tags}})
        # C: HISTORY HOOK - the historical figure big on a medallion, a "?" sticker, the hero shocked at the side
        if hist_spec:
            hb = dict(hist_spec, view="front", expression="smug", talk=False, emote="", label="", slot="center", x=1080, pose="stand", seat=None, at_table=False,
                      action="present" if hist_spec.get("hold") else "idle")
            hb.pop("walk_to", None)
            hs = next((sp for sp in scene_specs if any(a["id"] == hist_id for a in sp["actors"])), home)
            variants.append(dict({k: v for k, v in hs.items() if k in ("palette", "set", "time", "weather", "assets")}, no_front=True, W=tw, H=th, duration=3,
                                 actors=[hb], dof=16, bg_dim=0.42, glow="#ffcf6a", sticker=7,
                                 props=[{"kind": "thumb_medallion", "x": 1080, "y": 1230, "r": 300, "color": bg, "layer": "behind"}],
                                 camera={"shot": "close", "focus": hb["id"], "move": "static", "offset": -0.16, "zoom": 1.1},
                                 thumb={"style": "pop", "text": text, "highlight": hl, "side": "left", "width": 0.44, "size": 140, "mark": "?", "mark_x": 0.8, "mark_y": 0.06,
                                        "mark_size": 260, "tags": [{"text": year, "x": 0.5, "y": 0.6, "color": "#e23b2e", "size": 70}] if year else []}))
        elif others:
            o = dict(others[0], view="three_quarter", expression="angry" if expr != "angry" else "shocked", talk=False, emote="", label="", slot="right",
                     x=1165, pose="stand", seat=None, at_table=False, action="point", hold="", hold2="")
            h3 = dict(hero, view="three_quarter", slot="left", x=835)
            variants.append(dict(base, W=tw, H=th, duration=3, actors=[h3, o], dof=12, bg_dim=0.4, glow="#ff8a5a", sticker=6,
                                 camera={"shot": "close", "focus_x": 1000, "move": "static", "offset": -0.2, "zoom": 0.95},
                                 thumb={"style": "pop", "text": text, "highlight": hl, "side": "left", "width": 0.4, "size": 140}))
    if len(variants) < 3 and title_card:
        variants.append({"W": tw, "H": th, "duration": 3, "palette": home.get("palette"), "set": {"name": "maroon"},
                         "graphic": dict(title_card, lead="")})
    while len(variants) < 3:
        variants.append({"W": tw, "H": th, "duration": 3, "palette": home.get("palette"), "set": {"name": "paper"}, "bg_color": bg,
                         "thumb": {"style": "pop", "text": text, "highlight": hl, "side": "left", "width": 0.9, "badge": badge}})
    pw, browser, page = _open_page(tw, th)
    out = []
    try:
        for name, v in zip(["thumbnail.jpg", "thumbnail_B.jpg", "thumbnail_C.jpg"], variants):
            page.set_viewport_size({"width": tw, "height": th})
            _build(page, v)
            page.evaluate("FS.seek(2.6)")
            png = WORK / (name + ".png")
            page.screenshot(path=str(png), type="png")
            from PIL import Image
            Image.open(png).convert("RGB").save(OUTPUT / name, quality=92, optimize=True)
            out.append(OUTPUT / name)
    finally:
        browser.close()
        pw.stop()
    return out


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
    starts = [sp["t0"] for sp in specs]
    total = starts[-1] + specs[-1]["_D"] + 0.6
    specs[-1]["duration"] = round(specs[-1]["_D"] + 0.6, 3)  # hold the last card a moment
    specs[-1]["_D"] = specs[-1]["duration"]
    log(f"Flat 2D: {len(specs)} beats, {total:.1f}s, {W}x{H}")
    plan_cameras(specs, W, H)
    save_json(WORK / "specs.json", specs)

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


if __name__ == "__main__":
    main()
