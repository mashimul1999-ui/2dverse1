"""
Flat-Studio v7 High-CTR Thumbnail Studio (src/thumbnail_studio.py).

Upgrades v6 thumbnails with:
  1. Semantic shock/cost keyword highlighting (numbers, money, pain/power words in Bangla & English)
     instead of naive longest-word highlighting.
  2. Exaggerated thumbnail_mode facial rigs (enlarged focal head, dynamic tilt, high-contrast expressions).
  3. 3-point directional rim lighting (warm gold key glow + contrasting secondary rim color) over blurred
     story-accurate backgrounds pulled directly from assets/library/.
  4. Three psychological CTR layouts (A: Shock + Hero Object, B: Before vs After Split, C: Tension Two-Faces)
     PLUS an automatic 1080x1920 Shorts cover variant when format == 'shorts'.
  5. YouTube bottom-right duration-badge safe-zone guard.
"""
from __future__ import annotations

import re

THUMB_BG = ["#184e68", "#c84623", "#562f8c", "#176e4a", "#b82948", "#1f3f9e"]
RIM_PAIR = {
    "#184e68": "#ffd23f",
    "#c84623": "#5ef2ff",
    "#562f8c": "#ffd23f",
    "#176e4a": "#ffcf56",
    "#b82948": "#ffe066",
    "#1f3f9e": "#ff9e3d",
}

SHOCK_WORDS = (
    "টাকা", "লাখ", "লক্ষ", "কোটি", "হাজার", "বছর", "ভুল", "শেষ", "সাবধান", "চুপ", "হারালেন",
    "নষ্ট", "ঠকবেন", "গোপন", "সত্য", "ধ্বংস", "সাত", "চার", "তিন", "দশ",
    "lost", "cost", "mistake", "secret", "never", "rule", "law", "million", "trap", "truth", "silent", "stop",
)

BIG_ITEMS = {
    "safe", "vault_door", "altar", "drink_crate", "money_bag", "gold_bars", "cash_stack",
    "jewelry_case", "diamond_pedestal", "treasure_chest", "duffel_bag", "police_car", "atm",
    "crystal_ball", "goods_shelf", "fruit_stall", "spice_sacks", "hospital_bed", "throne", "cannon",
}


def shade_hex(c: str, k: float) -> str:
    try:
        n = int(c.lstrip("#"), 16)
        r, g, b = n >> 16, (n >> 8) & 255, n & 255
        f = (lambda v: int(v + (255 - v) * k)) if k > 0 else (lambda v: int(v * (1 + k)))
        return "#%02x%02x%02x" % (f(r), f(g), f(b))
    except ValueError:
        return c


def pick_ctr_highlight(text: str) -> list[str]:
    """Select the highest-CTR shock/cost phrase (1-2 words) to color bright yellow/red."""
    words = [w.strip() for w in str(text or "").split() if w.strip()]
    if not words:
        return []
    for i, w in enumerate(words):
        clean = re.sub(r"[^\wঀ-৿]", "", w).lower()
        if any(ch.isdigit() or "০" <= ch <= "৯" for ch in w) or clean in SHOCK_WORDS:
            if i + 1 < len(words) and re.sub(r"[^\wঀ-৿]", "", words[i + 1]).lower() in ("টাকা", "লাখ", "লক্ষ", "হাজার", "বছর", "মাস", "taka", "years", "dollars"):
                return [f"{w} {words[i + 1]}"]
            return [w]
    # Prefer the punchiest last or longest word (max 2 words)
    return [max(words, key=len)]


def trim_thumb_text(raw: str, max_words: int = 4) -> str:
    words = str(raw or "").strip().split()
    return " ".join(words[:max_words])


def build_thumbnail_variants(
    manifest: dict,
    specs: list[dict],
    portrait: bool,
    key_object: str = "",
    hist_id=None,
    hist_spec=None,
    year: str = "",
) -> list[tuple[str, dict]]:
    """Return list of (filename, flat_engine_spec) tuples: 3 x 16:9 variants + optional 9:16 Shorts cover."""
    text = trim_thumb_text(manifest.get("thumbnail_text") or manifest.get("title") or "গোপন নিয়ম", max_words=4)
    hl = pick_ctr_highlight(text)
    is_bn = bool(re.search(r"[ঀ-৿]", text))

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
    base = {k: v for k, v in home.items() if k in ("palette", "set", "time", "weather", "assets", "bg_asset_id")}
    base["no_front"] = True
    me = next((a for a in home.get("actors", []) if a["id"] == main_id), None)
    others = [a for sp in scene_specs for a in sp["actors"] if a["id"] != main_id]
    title_card = next((sp["graphic"] for sp in specs if (sp.get("graphic") or {}).get("template") == "title_card"), None)
    badge = (title_card or {}).get("number") or (f"EP {manifest['series']['episode']}" if manifest.get("series", {}).get("episode") else "")

    tw, th = 1280, 720
    bg = THUMB_BG[sum(map(ord, manifest.get("title", "x"))) % len(THUMB_BG)]
    bg2 = THUMB_BG[(THUMB_BG.index(bg) + 3) % len(THUMB_BG)]
    rim = RIM_PAIR.get(bg, "#ffd23f")

    out: list[tuple[str, dict]] = []
    if me:
        hero = dict(
            me, view="front", expression=expr, thumbnail_mode=True,
            action="facepalm" if expr in ("shocked", "scared") and not key_object else ("idle" if expr in ("shocked", "surprised", "scared") else me.get("action", "idle")),
            talk=False, emote="sweat" if expr in ("shocked", "scared", "nervous") else "",
            label="", slot="center", x=1010, pose="stand", seat=None, at_table=False,
        )
        hero.pop("walk_to", None)

        # Variant A: SHOCK + HERO PROP (High-contrast blurred story BG, 3-point rim light, curved arrow, safe-zone text)
        props_a = []
        if key_object:
            big = key_object in BIG_ITEMS
            props_a = [
                {"kind": key_object, "x": 740, "y": 1170 if big else 1105, "scale": 0.95 if big else 1.85, "layer": "front", "force_front": True},
                {"kind": "thumb_circle", "x": 740, "y": 1070 if big else 1155, "w": 195 if big else 130, "h": 155 if big else 120, "layer": "front", "force_front": True},
            ]
        out.append(("thumbnail.jpg", dict(
            base, W=tw, H=th, duration=3, actors=[hero], dof=14, bg_dim=0.44, glow="#ffd98a", rim_color=rim, sticker=8, props=props_a,
            camera={"shot": "close", "focus": hero["id"], "move": "static", "offset": -0.22, "zoom": 0.94},
            thumb={"style": "pop", "text": text, "highlight": hl, "hl_color": "#ffd400", "side": "left", "badge": badge,
                   "badge_color": "#e62117", "width": 0.46, "size": 156, "arrow": bool(key_object),
                   "mark": "!" if not key_object else "", "mark_x": 0.43, "mark_y": 0.16},
        )))

        # Variant B: BEFORE vs AFTER / VERSUS SPLIT (Diagonal lightning split, clear color contrast, safe-zone tags)
        rival = None
        if hist_spec:
            rival = dict(hist_spec, view="three_quarter", expression="smug", thumbnail_mode=True, talk=False, emote="", label="",
                         slot="right", x=1225, pose="stand", seat=None, at_table=False, action="point", hold2="")
        elif others:
            rival = dict(others[0], view="three_quarter", expression="smug" if expr != "angry" else "shocked", thumbnail_mode=True,
                         talk=False, emote="", label="", slot="right", x=1225, pose="stand", seat=None, at_table=False, action="point", hold="", hold2="")
        if rival:
            rival.pop("walk_to", None)
            h2 = dict(hero, view="three_quarter", slot="left", x=775, action="idle", emote="")
            tags = (
                [{"text": "আগে" if is_bn else "BEFORE", "x": 0.25, "y": 0.72, "color": "#263238", "rot": -4},
                 {"text": year or ("পরে" if is_bn else "AFTER"), "x": 0.68, "y": 0.70, "color": "#e62117", "rot": 4}]
            )
            out.append(("thumbnail_B.jpg", {
                "W": tw, "H": th, "duration": 3, "palette": base.get("palette"), "set": {"name": "paper"},
                "bg_color": bg, "split_color": bg2, "split_dx": 0.0, "actors": [h2, rival], "sticker": 8, "no_front": True,
                "props": [
                    {"kind": "thumb_medallion", "x": 775, "y": 1110, "r": 210, "color": shade_hex(bg, 0.14), "layer": "behind"},
                    {"kind": "thumb_medallion", "x": 1225, "y": 1110, "r": 210, "color": shade_hex(bg2, 0.14), "layer": "behind"},
                ],
                "camera": {"shot": "close", "focus_x": 1000, "move": "static", "zoom": 1.15},
                "thumb": {"style": "pop", "text": text, "highlight": hl, "hl_color": "#ffd400", "side": "left", "width": 0.38,
                          "size": 114, "vs": True, "vs_y": 0.54, "tags": tags},
            }))

        # Variant C: TENSION TWO-FACES / SECRET HOOK
        if hist_spec:
            hb = dict(hist_spec, view="front", expression="smug", thumbnail_mode=True, talk=False, emote="", label="",
                      slot="center", x=1080, pose="stand", seat=None, at_table=False, action="present" if hist_spec.get("hold") else "idle")
            hb.pop("walk_to", None)
            hs = next((sp for sp in scene_specs if any(a["id"] == hist_id for a in sp["actors"])), home)
            out.append(("thumbnail_C.jpg", dict(
                {k: v for k, v in hs.items() if k in ("palette", "set", "time", "weather", "assets", "bg_asset_id")},
                no_front=True, W=tw, H=th, duration=3, actors=[hb], dof=14, bg_dim=0.45, glow="#ffcf6a", rim_color="#ff5e5e", sticker=8,
                props=[{"kind": "thumb_medallion", "x": 1080, "y": 1230, "r": 300, "color": bg, "layer": "behind"}],
                camera={"shot": "close", "focus": hb["id"], "move": "static", "offset": -0.16, "zoom": 1.08},
                thumb={"style": "pop", "text": text, "highlight": hl, "hl_color": "#ffd400", "side": "left", "width": 0.44, "size": 144,
                       "mark": "?", "mark_x": 0.80, "mark_y": 0.06, "mark_size": 250,
                       "tags": [{"text": year, "x": 0.50, "y": 0.64, "color": "#e62117", "size": 68}] if year else []},
            )))
        elif others:
            o = dict(others[0], view="three_quarter", expression="angry" if expr != "angry" else "shocked", thumbnail_mode=True,
                     talk=False, emote="", label="", slot="right", x=1170, pose="stand", seat=None, at_table=False, action="point", hold="", hold2="")
            h3 = dict(hero, view="three_quarter", slot="left", x=830, emote="")
            out.append(("thumbnail_C.jpg", dict(
                base, W=tw, H=th, duration=3, actors=[h3, o], dof=12, bg_dim=0.45, glow="#ff9e5a", rim_color="#5ef2ff", sticker=7,
                camera={"shot": "close", "focus_x": 1000, "move": "static", "offset": -0.18, "zoom": 0.94},
                thumb={"style": "pop", "text": text, "highlight": hl, "hl_color": "#ffd400", "side": "left", "width": 0.42, "size": 142, "badge": badge},
            )))

    # Pad to 3 landscape variants if cast was minimal
    if len(out) < 3 and title_card:
        out.append((f"thumbnail_{'BC'[len(out)-1] if len(out)>0 else 'A'}.jpg",
                    {"W": tw, "H": th, "duration": 3, "palette": home.get("palette"), "set": {"name": "maroon"}, "graphic": dict(title_card, lead="")}))
    names_fallback = ["thumbnail.jpg", "thumbnail_B.jpg", "thumbnail_C.jpg"]
    while len(out) < 3:
        nm = names_fallback[len(out)]
        out.append((nm, {"W": tw, "H": th, "duration": 3, "palette": home.get("palette"), "set": {"name": "paper"}, "bg_color": bg,
                         "thumb": {"style": "pop", "text": text, "highlight": hl, "hl_color": "#ffd400", "side": "left", "width": 0.86, "badge": badge}}))

    # Optional 9:16 Vertical Shorts Cover Thumbnail
    if portrait and me:
        hero_s = dict(me, view="front", expression=expr, thumbnail_mode=True, talk=False, emote="sweat" if expr in ("shocked", "scared") else "",
                      label="", slot="center", x=1000, pose="stand", seat=None, at_table=False, action="idle")
        hero_s.pop("walk_to", None)
        out.append(("thumbnail_shorts.jpg", dict(
            base, W=1080, H=1920, duration=3, actors=[hero_s], dof=12, bg_dim=0.42, glow="#ffd98a", rim_color=rim, sticker=8,
            camera={"shot": "close", "focus": hero_s["id"], "move": "static", "zoom": 0.96},
            thumb={"style": "pop", "text": text, "highlight": hl, "hl_color": "#ffd400", "side": "left", "width": 0.90, "size": 148, "badge": badge},
        )))

    return out
