"""
Flat-Studio v7 Storyboarding Engine (src/storyboarder.py).

Generates a complete, story-accurate visual blueprint (storyboard.json + storyboard.md) BEFORE rendering:
  1. Story Arc & Color Script: maps every beat to its narrative act, lighting mood, and palette shift.
  2. Asset Manifest: extracts every unique story location and key prop with style-locked generation prompts,
     3-layer depth structure (bg_far, bg_mid, fg_occluder), and normalized floor/seat anchor points.
  3. 3-Tier Actor Blocking: classifies every on-screen character as FOCAL_SPEAKER, FOCAL_LISTENER, or
     BACKGROUND_NPC with strict z-plane rules, gaze targets, whitelisted actions, and head-clearance bounds.
  4. Layering Plan: explicitly assigns wall props, midground furniture, hand-bone props, and foreground
     occluders so characters never clip through desks, counters, or floating props.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import BUILD, log, save_json, slugify  # noqa: E402

NPC_ALLOWED_ACTIONS = ("slow_walk_path", "quiet_tea_sip", "distant_chat_nod", "seated_read", "idle")
LISTENER_ALLOWED_ACTIONS = ("idle", "nod", "think", "cross_arms", "shrug", "listen")

DEFAULT_ANCHORS = {
    "counter": {"left_stand": [680, 1300], "center_focal": [1000, 1300], "right_stand": [1320, 1300],
                "counter_seat": [780, 1275], "customer_stand": [1260, 1300], "npc_far_lane": [420, 1140], "table_surface": [1000, 1085]},
    "indoor": {"left_stand": [740, 1300], "center_focal": [1000, 1300], "right_stand": [1260, 1300],
               "counter_seat": [780, 1270], "customer_stand": [1240, 1300], "npc_far_lane": [450, 1165], "table_surface": [1000, 1090]},
    "outdoor": {"left_stand": [720, 1300], "center_focal": [1000, 1300], "right_stand": [1280, 1300],
                "counter_seat": [760, 1280], "customer_stand": [1260, 1300], "npc_far_lane": [360, 1120], "table_surface": [1000, 1120]},
}

LOCATION_ARCHETYPES = [
    ("night_study_desk", r"study\s*desk|coding|computer|exam\s*prep|পড়ার\s*টেবিল|কম্পিউটার|রাত\s*জেগে\s*পড়া|টেবিলে\s*বসে", "counter",
     "Late-night Bangladeshi student study desk with glowing code monitor, desk lamp warm cone, yellow sticky note, bookshelf, trophy, moonlit window grill",
     ["bg_far", "bg_mid", "fg_study_desk"]),
    ("relative_veranda", r"veranda|balcony|বারান্দা|বেতের\s*চেয়ার|চাচার\s*বাসা|relative|porch", "outdoor",
     "Sunlit Bangladeshi middle-class veranda with cane rattan armchair, iron balcony grill, terracotta potted plants, warm tiles",
     ["bg_far", "bg_mid", "fg_veranda_table"]),
    ("collapsible_gate", r"gate|doorstep|entrance|গেট|দরজা|কলাপসিবল|সিঁড়ি", "outdoor",
     "Dhaka middle-class apartment entrance with green diamond collapsible iron gate and stairwell",
     ["bg_far", "bg_mid", "fg_gate_edge"]),
    ("night_bedroom", r"bedroom|night\s*room|শোবার\s*ঘর|গভীর\s*রাতে|বিছানায়|রাতের\s*ঘর", "indoor",
     "Quiet moonlit Bangladeshi bedroom at night with navy ambient walls, iron window grill, wooden bed headboard",
     ["bg_far", "bg_mid", "fg_nightstand"]),
    ("bangla_living_room", r"living\s*room|drawing\s*room|home|house|family|dining|বাসা|বাড়ি|ঘর|ড্রয়িং\s*রুম|বসার\s*ঘর|সোফা", "indoor",
     "Continuous 3000px Bangladeshi middle-class living room with iron window grill, floral curtains, wooden sofa with teal cushions, rear kitchen doorway with plate rack, wall clock, ceiling fan, coffee table with lace doily",
     ["bg_far", "bg_mid", "fg_coffee_table"]),

    ("fish_bazaar", r"fish\s*market|fish\s*baza|মাছের\s*বাজার|মাছ\s*বাজার|কাঁচাবাজার|বাজার|bazaar|bazar|market", "outdoor",
     "Busy Bangladeshi open-air bazaar with corrugated tin awnings, hanging woven baskets, wooden fish/produce stalls, warm morning dust haze",
     ["bg_far", "bg_mid", "fg_stall_counter"]),
    ("tailor_shop", r"tailor|দর্জি|সেলাই|panjabi\s*shop|cloth\s*shop|কাপড়ের\s*দোকান|গার্মেন্ট", "counter",
     "Modest Bangladeshi neighborhood tailoring shop with hanging stitched panjabis, rolled fabric bolts on wooden shelves, sewing machine counter, wall calendar",
     ["bg_far", "bg_mid", "fg_tailor_counter"]),
    ("tea_stall", r"tea\s*stall|tea\s*shop|tong|চায়ের\s*দোকান|টং|টঙ|চা\s*দোকান", "counter",
     "Authentic Bangladeshi roadside tea stall (tong) with boiling brass kettle, biscuit jars, wooden benches, hanging banana bunch, evening warm bulb",
     ["bg_far", "bg_mid", "fg_tea_counter"]),
    ("coaching_classroom", r"tuition|coaching|classroom|school|college|কোচিং|টিউশন|ক্লাস|স্কুল|কলেজ|বিশ্ববিদ্যালয়", "indoor",
     "Bangladeshi coaching center / classroom with green chalkboard, wall clock, ceiling fan, wooden student benches, books and notes",
     ["bg_far", "bg_mid", "fg_desk_row"]),
    ("corporate_office", r"office|meeting|company|boss|desk|অফিস|কোম্পানি|মিটিং|বস|কর্পোরেট", "counter",
     "Clean modern Dhaka corporate office with glass partition, whiteboard chart, potted indoor plant, wooden desk with laptop and files",
     ["bg_far", "bg_mid", "fg_office_desk"]),
    ("bank_counter", r"bank|loan|cashier|atm|ব্যাংক|লোন|ঋণ|কাউন্টার", "counter",
     "Modern Bangladeshi bank branch hall with teller counter glass, digital token display, queue stanchions, clean tiled floor",
     ["bg_far", "bg_mid", "fg_bank_counter"]),
    ("pharmacy_clinic", r"pharmacy|clinic|hospital|doctor|medicine|ফার্মেসি|ওষুধের\s*দোকান|ক্লিনিক|হাসপাতাল|ডাক্তার", "counter",
     "Neighborhood Bangladeshi pharmacy/clinic with neatly stacked medicine shelves, glass display counter, health poster, bright clean lighting",
     ["bg_far", "bg_mid", "fg_glass_counter"]),
    ("middle_class_home", r"living\s*room|home|house|family|dining|bedroom|বাসা|বাড়ি|ঘর|ড্রয়িং\s*রুম|খাবার\s*টেবিল|পরিবার", "indoor",
     "Warm Bangladeshi middle-class home interior with cream plaster walls, framed calligraphy/landscape art, window curtains, wooden dining/sofa set, wall calendar",
     ["bg_far", "bg_mid", "fg_dining_table"]),
    ("village_courtyard", r"village|courtyard|pond|farm|gram|গ্রাম|উঠোন|পুকুর|ক্ষেত|বাগান|নদী", "outdoor",
     "Lush rural Bangladeshi village courtyard with tin-roof veranda, banana and mango trees, clay courtyard floor, distant paddy field and soft golden sky",
     ["bg_far", "bg_mid", "fg_veranda_rail"]),
    ("dhaka_street", r"street|road|bus\s*stand|rickshaw|footpath|dhaka|রাস্তা|বাস\s*স্ট্যান্ড|রিকশা|ফুটপাত|শহর|ঢাকা|গলি", "outdoor",
     "Lively Dhaka city street with mid-rise brick/pastel buildings, colorful rickshaw silhouettes in far lane, street lamp, roadside trees, clean footpath",
     ["bg_far", "bg_mid", "fg_street_rail"]),
    ("grocery_shop", r"shop|store|grocery|dokan|মুদি|দোকান|বিক্রেতা|ব্যবসা", "counter",
     "Neighborhood Bangladeshi grocery shop with wooden shelves stacked with jars and sacks, hanging scale, cash counter, warm overhead bulb",
     ["bg_far", "bg_mid", "fg_shop_counter"]),
    ("bookshop_library", r"library|bookshop|study|লাইব্রেরি|বইয়ের\s*দোকান|পড়ার\s*ঘর", "indoor",
     "Warm study/bookshop lined with tall wooden bookshelves, reading lamp, stacked notebooks, quiet focused atmosphere",
     ["bg_far", "bg_mid", "fg_study_desk"]),
]

SLOT_TO_X = {"far_left": 560, "left": 760, "center_left": 880, "center": 1000, "center_right": 1120, "right": 1240, "far_right": 1440}


def _detect_archetype(text: str, fallback_set: str = "living_room") -> tuple[str, str, str, list[str]]:
    blob = f"{text} {fallback_set}".lower()
    for arch_id, rx, cat, desc, layers in LOCATION_ARCHETYPES:
        if re.search(rx, blob):
            return arch_id, cat, desc, layers
    cat = "outdoor" if fallback_set in ("street", "bazaar", "village", "park", "riverside", "farm", "beach", "forest", "rooftop") else "indoor"
    desc = f"Story-accurate flat 2D cel-shaded {fallback_set.replace('_', ' ')} setting matching {text[:120]}" if text else f"Clean flat 2D {fallback_set.replace('_', ' ')} environment"
    return slugify(fallback_set, 28).replace("-", "_"), cat, desc, ["bg_far", "bg_mid", "fg_table_edge"]


def _act_for_beat(idx: int, total: int, video_type: str, is_flashback: bool, has_title_card: bool, has_lesson_card: bool) -> dict:
    if video_type == "lesson" and total >= 20:
        if idx <= 2:
            return {"act": "act_1_hook", "label": "Looping Hook & Concrete Cost", "lighting": "dramatic_contrast", "palette_shift": "warm_paper", "energy": "high", "vignette": 0.22}
        if has_title_card or idx in (15, 16):
            return {"act": "act_3_bottom_reveal", "label": "Turning Point & Book Reveal", "lighting": "dim_spotlight", "palette_shift": "warm_paper", "energy": "focused", "vignette": 0.34}
        if idx <= 14 or is_flashback:
            return {"act": "act_2_flashback", "label": "Flashback & Mistake", "lighting": "warm_nostalgic", "palette_shift": "warm_paper", "energy": "narrative", "vignette": 0.28}
        if idx <= 24:
            return {"act": "act_4_comeback", "label": "Smart Application & Contrast", "lighting": "crisp_daylight", "palette_shift": "vivid", "energy": "rising", "vignette": 0.12}
        if has_lesson_card or idx >= total - 1:
            return {"act": "act_5_loop_payoff", "label": "Looping Payoff & CTA", "lighting": "warm_golden", "palette_shift": "warm_paper", "energy": "punchy", "vignette": 0.16}
        return {"act": "act_5_loop_payoff", "label": "Looping Payoff", "lighting": "warm_golden", "palette_shift": "warm_paper", "energy": "satisfying", "vignette": 0.14}
    frac = idx / max(1, total)
    if frac <= 0.15:
        return {"act": "act_1_hook", "label": "Hook & Setup", "lighting": "crisp_daylight", "palette_shift": "warm_paper", "energy": "high", "vignette": 0.14}
    if frac <= 0.65:
        return {"act": "act_2_conflict", "label": "Rising Conflict", "lighting": "tense_contrast", "palette_shift": "warm_paper", "energy": "narrative", "vignette": 0.20}
    if frac <= 0.85:
        return {"act": "act_3_turn", "label": "Turning Point", "lighting": "dramatic_contrast", "palette_shift": "vivid", "energy": "high", "vignette": 0.24}
    return {"act": "act_4_payoff", "label": "Payoff & Ending", "lighting": "warm_golden", "palette_shift": "warm_paper", "energy": "warm", "vignette": 0.12}


def _classify_prop_layer(prop: dict, has_table: bool) -> str:
    kind = str(prop.get("kind") or "").lower()
    if prop.get("layer") in ("wall", "back", "behind", "mid", "front"):
        if prop["layer"] == "front" and not prop.get("force_front"):
            return "mid" if has_table else "back"
        return prop["layer"]
    if any(w in kind for w in ("clock", "calendar", "frame", "painting", "sign", "whiteboard", "blackboard", "poster", "window", "door")):
        return "wall"
    if prop.get("on") in ("table", "counter", "desk") or any(w in kind for w in ("cup", "tea_glass", "mug", "plate", "laptop", "book", "document", "money", "sweet_box", "kettle")):
        return "table" if has_table else "back"
    if any(w in kind for w in ("table", "counter", "desk", "stall", "podium")):
        return "fg_occluder"
    return "back"



def _plan_macro_insert(sc: dict, idx: int, total: int, cast_map: dict, existing_inserts: int) -> dict | None:
    """Detect or pass through high-retention top-down/macro POV insert shots (~25-35% of drama beats)."""
    flat = sc.get("flat") or {}
    if isinstance(flat.get("insert"), dict) and flat["insert"].get("kind"):
        return flat["insert"]
    if flat.get("graphic"):
        return None
    # Keep insert density tasteful (~25-35% max, never back-to-back)
    if existing_inserts >= max(2, int(total * 0.32)):
        return None
    txt = (str(sc.get("dialogue") or "") + " " + str(sc.get("shows") or "")).lower()
    hero_name = next((c.get("name", "") for c in cast_map.values()), "তারিক")
    if re.search(r"স্বাক্ষর|সই|ফর্ম|অ্যাডমিট|চুক্তি|দলিল|admit|form|sign|contract|agreement", txt):
        return {"kind": "admit_card_or_form", "title": "অনুমোদন ফর্ম / নথি", "name": hero_name, "sign": True, "stamp_text": "জমা ✓" if idx > total * 0.55 else ""}
    if re.search(r"পরীক্ষা|খাতা|নম্বর|ফেল|আট|৮/২০|exam|test|grade|score|failed", txt):
        return {"kind": "exam_sheet", "title": "প্রথম পরীক্ষার খাতা", "score": "৮/২০", "comment": "আবার চেষ্টা করো!"}
    if re.search(r"মেধাক্রম|রেজাল্ট|তালিকা|প্রথম|টপ|merit|result|rank|topper|list", txt):
        return {"kind": "merit_list", "title": "চূড়ান্ত ফলাফল তালিকা", "highlight_row": 0,
                "rows": [["১", hero_name, "১৯.৫ / ২০"], ["২", "নাবিলা ইসলাম", "১৮.০ / ২০"], ["৩", "মাহবুব আলম", "১৭.৫ / ২০"]]}
    if re.search(r"মিষ্টি|মিষ্টিমুখ|sweet|box|গিফট|উপহার", txt):
        return {"kind": "pov_hands_emotion", "mode": "sweet_box", "title": "মিষ্টিমুখ"}
    if re.search(r"সাদা\s*কাগজ|কাগজ\s*আর\s*কলম|blank\s*paper|paper\s*and\s*pen", txt):
        return {"kind": "pov_hands_emotion", "mode": "blank_paper_pen", "title": ""}
    if re.search(r"পায়ে\s*ধরে|পা\s*ছুঁয়ে|অনুরোধ|হাতজোড়|beg|plead|feet", txt):
        return {"kind": "pov_hands_emotion", "mode": "plead_feet"}
    if idx == 3 and re.search(r"চা|বিস্কুট|পত্রিকা|টেবিল|tea|table|newspaper", txt):
        return {"kind": "table_topdown", "title": "নথি", "newspaper": "দৈনিক প্রতিদিন"}
    return None


def build_storyboard(final: dict, story: dict | None, settings: dict, writer=None) -> dict:
    scenes = final.get("scenes") or []
    cast_map = {c["id"]: c for c in (final.get("cast") or [])}
    raw_places = {p.get("id"): p for p in ((story or {}).get("places") or []) if isinstance(p, dict) and p.get("id")}
    video_type = settings.get("video_type", "story")
    language = settings.get("language", "English")
    is_bn = language.lower().startswith(("bangla", "bengali", "বাংলা"))
    culture = "bangladesh_middle_class" if is_bn else ("historical_" + str(final.get("era") or "modern") if final.get("era") not in (None, "", "modern") else "modern_everyday")

    backgrounds: dict[str, dict] = {}
    props_manifest: dict[str, dict] = {}
    shots: list[dict] = []
    insert_count = 0
    prev_was_insert = False
    act_buckets: dict[str, dict] = {}

    total = len(scenes)
    for idx, sc in enumerate(scenes, start=1):
        flat = sc.get("flat") or {}
        set_obj = flat.get("set") or {"name": "living_room"}
        set_name = str(set_obj.get("name") or "living_room")
        tod = str(flat.get("time") or "day")
        is_fb = bool(flat.get("flashback"))
        graphic = flat.get("graphic") or {}
        g_tmpl = graphic.get("template") or ""

        act_info = _act_for_beat(idx, total, video_type, is_fb, g_tmpl == "title_card", g_tmpl == "lesson_card")
        ab = act_buckets.setdefault(act_info["act"], {
            "label": act_info["label"], "beats": [], "lighting": act_info["lighting"], "palette_shift": act_info["palette_shift"]
        })
        ab["beats"].append(idx)

        place_id_hint = str(sc.get("place_id") or set_obj.get("place_id") or "")
        raw_pl = raw_places.get(place_id_hint) or {}
        place_desc_blob = " ".join(x for x in [
            str(raw_pl.get("description") or ""), str(raw_pl.get("set") or ""),
            str(raw_pl.get("walls") or ""), str(raw_pl.get("floor") or ""),
            str(set_obj.get("description") or ""), str(sc.get("shows") or ""), str(sc.get("dialogue") or "")[:90],
        ] if x)

        if set_name in ("paper", "dark", "maroon", "night_plain") and not flat.get("backdrop"):
            bg_asset_id = f"solid_{set_name}"
            arch_cat = "indoor"
            occluders: list[str] = []
        else:
            eff_set = (flat.get("backdrop") or {}).get("set", set_obj)
            eff_name = str(eff_set.get("name") or set_name)
            arch_id, arch_cat, arch_desc, layers = _detect_archetype(place_desc_blob, eff_name)
            bg_asset_id = f"{arch_id}_{tod}"
            occluders = [l for l in layers if l.startswith("fg_")]
            if bg_asset_id not in backgrounds:
                style_prompt = (
                    f"Flat 2D vector cartoon background, cel-shaded warm paper style, clean dark-brown outlines, "
                    f"no characters, no text, eye-level horizon at 65% height. Scene: {arch_desc}. "
                    f"Culture/era: {culture.replace('_', ' ')}. Time of day: {tod}. "
                    f"Lighting mood: {act_info['lighting'].replace('_', ' ')}."
                )
                if raw_pl.get("description"):
                    style_prompt += f" Specific story details: {raw_pl['description']}."
                backgrounds[bg_asset_id] = {
                    "asset_id": bg_asset_id, "archetype": arch_id, "base_set": eff_name, "category": arch_cat,
                    "culture": culture, "time": tod, "story_context": raw_pl.get("description") or arch_desc,
                    "generation_prompt": style_prompt, "layers_needed": layers,
                    "anchor_points": dict(DEFAULT_ANCHORS.get(arch_cat, DEFAULT_ANCHORS["indoor"])),
                    "walls": raw_pl.get("walls") or "", "floor": raw_pl.get("floor") or "", "light": raw_pl.get("light") or tod,
                }

        speaker_id = str(sc.get("speaker") or "narrator")
        raw_actors = (flat.get("backdrop") or {}).get("actors") if flat.get("backdrop") else (flat.get("actors") or [])
        cam = flat.get("camera") or {"shot": "medium", "move": "push_in"}
        focus_id = cam.get("focus") or (speaker_id if speaker_id != "narrator" else (raw_actors[0]["id"] if raw_actors else ""))

        blocked_actors: list[dict] = []
        focal_xs: list[float] = []
        for ai, a in enumerate(raw_actors):
            aid = str(a.get("id") or f"actor_{ai}")
            is_speaker = bool(a.get("talk")) or aid == speaker_id
            tier = "FOCAL_SPEAKER" if is_speaker else "FOCAL_LISTENER"
            slot = str(a.get("slot") or ("center" if len(raw_actors) == 1 else ("left" if ai == 0 else "right")))
            ax = float(a.get("x") if isinstance(a.get("x"), (int, float)) else SLOT_TO_X.get(slot, 1000))
            focal_xs.append(ax)
            action = str(a.get("action") or "idle")
            if tier == "FOCAL_LISTENER" and action not in LISTENER_ALLOWED_ACTIONS and not a.get("walk_to") and not a.get("hold"):
                action = "nod" if sc.get("emotion") in ("happy", "hopeful", "confident", "tender") else "idle"
            facing = str(a.get("facing") or ("right" if ax < 1000 else "left"))
            blocked_actors.append({
                "id": aid, "name": cast_map.get(aid, {}).get("name", aid), "tier": tier, "z_plane": "focal",
                "slot": slot, "x": ax,
                "anchor": "counter_seat" if a.get("pose") == "sit" else ("center_focal" if slot == "center" else f"{slot}_stand"),
                "view": str(a.get("view") or ("front" if len(raw_actors) == 1 else "three_quarter")),
                "pose": str(a.get("pose") or "stand"), "action": action, "expression": str(a.get("expression") or "neutral"),
                "facing": facing,
                "gaze_target": "camera" if tier == "FOCAL_SPEAKER" and len(raw_actors) == 1 else (speaker_id if tier == "FOCAL_LISTENER" and speaker_id != "narrator" else "partner"),
                "hold": str(a.get("hold") or ""), "hold2": str(a.get("hold2") or ""),
            })
            for h_key in ("hold", "hold2"):
                hk = str(a.get(h_key) or "").strip()
                if hk and hk not in props_manifest:
                    props_manifest[hk] = {
                        "asset_id": hk, "usage": "hand_bone_attached", "layer": "focal_hand_bone", "style": "flat_2d_warm_paper",
                        "generation_prompt": f"Flat 2D vector handheld prop '{hk.replace('_', ' ')}', clean dark outline, transparent background, warm paper palette",
                    }

        npc_groups = []
        raw_crowds = []
        if flat.get("crowd") and isinstance(flat["crowd"], dict):
            raw_crowds.append(flat["crowd"])
        for cg in (flat.get("crowds") or []):
            if isinstance(cg, dict):
                raw_crowds.append(cg)
        for gi, cg in enumerate(raw_crowds):
            cnt = min(12, int(cg.get("count") or 0))
            if cnt <= 0:
                continue
            npc_groups.append({
                "group_id": f"npc_grp_{gi}", "tier": "BACKGROUND_NPC", "z_plane": "far", "count": cnt,
                "allowed_action": "slow_walk_path" if cg.get("motion") == "walk" or cg.get("action") == "walk" else "idle",
                "speed_scale": 0.48, "desaturate": 0.22, "blur_px": 1.6, "scale_range": [0.52, 0.68],
                "avoid_focal_xs": focal_xs, "head_clearance_px": 180, "forbid_front_layer": True,
            })

        has_table = arch_cat == "counter" or any(a.get("pose") == "sit" for a in raw_actors)
        props_plan = []
        for p in (flat.get("props") or []):
            if not isinstance(p, dict) or not p.get("kind"):
                continue
            pk = str(p["kind"])
            layer = _classify_prop_layer(p, has_table)
            props_plan.append({"kind": pk, "layer": layer, "x": p.get("x"), "on": p.get("on", "")})
            if pk not in props_manifest:
                props_manifest[pk] = {
                    "asset_id": pk, "usage": layer, "layer": layer, "style": "flat_2d_warm_paper",
                    "generation_prompt": f"Flat 2D vector scene prop '{pk.replace('_', ' ')}', clean cel-shaded warm paper style, transparent background",
                }

        planned_insert = None if prev_was_insert else _plan_macro_insert(sc, idx, total, cast_map, insert_count)
        if planned_insert:
            insert_count += 1
            prev_was_insert = True
        else:
            prev_was_insert = False
        shots.append({
            "beat": idx,
            "insert": planned_insert,
            "deadline": flat.get("deadline") or "",
            "hook_banner": flat.get("hook_banner") or "",
            "stat_pills": flat.get("stat_pills") or [], "scene_id": sc.get("scene_id", f"s{idx:02d}"), "act": act_info["act"],
            "bg_asset_id": bg_asset_id, "base_set": set_name, "time": tod, "flashback": is_fb,
            "lighting_mood": act_info["lighting"], "palette_shift": act_info["palette_shift"], "vignette": act_info["vignette"],
            "camera": {"shot": cam.get("shot", "medium"), "move": cam.get("move", "push_in"), "focus": focus_id,
                       "dof": 8 if g_tmpl else (9 if cam.get("shot") in ("close", "extreme") else (5 if cam.get("shot") == "medium" else 0))},
            "actors": blocked_actors, "background_npcs": npc_groups,
            "foreground_occluders": occluders if any(a["pose"] == "sit" for a in blocked_actors) or arch_cat == "counter" else [],
            "props_plan": props_plan, "graphic": g_tmpl or None, "speaker": speaker_id, "line": str(sc.get("dialogue") or ""),
            "visual_summary": (
                f"[{act_info['label']}] {bg_asset_id} ({cam.get('shot', 'medium')}/{cam.get('move', 'push_in')}) | "
                + ", ".join(f"{a['name']}[{a['tier']}:{a['action']}/{a['expression']}]" for a in blocked_actors)
                + (f" | NPCs:{sum(g['count'] for g in npc_groups)}" if npc_groups else "")
                + (f" | Graphic:{g_tmpl}" if g_tmpl else "")
            ),
        })

    sb = {
        "version": 7, "title": final.get("title", ""), "video_type": video_type, "language": language,
        "culture": culture, "format": settings.get("format", "shorts"), "story_arc": act_buckets,
        "required_assets": {"backgrounds": list(backgrounds.values()), "props": list(props_manifest.values())},
        "shots": shots,
    }
    log(f"Storyboarder: {len(shots)} shots planned, {len(backgrounds)} story backgrounds, {len(props_manifest)} props across {len(act_buckets)} acts")
    return sb


def export_storyboard_md(sb: dict, out_path: Path) -> Path:
    lines = [
        f"# Visual Storyboard — {sb.get('title', 'Untitled')}", "",
        f"- **Format:** `{sb.get('format')}` | **Type:** `{sb.get('video_type')}` | **Culture:** `{sb.get('culture')}`",
        f"- **Story Backgrounds:** {len(sb.get('required_assets', {}).get('backgrounds', []))} | **Props:** {len(sb.get('required_assets', {}).get('props', []))}",
        "", "## 1. Story Arc & Color Script", "", "| Act | Beats | Lighting Mood | Palette Shift |", "|---|---|---|---|",
    ]
    for act_id, info in (sb.get("story_arc") or {}).items():
        bs = info.get("beats") or []
        span = f"{bs[0]}–{bs[-1]}" if bs else "-"
        lines.append(f"| `{act_id}` ({info.get('label', '')}) | {span} | `{info.get('lighting')}` | `{info.get('palette_shift')}` |")

    lines += ["", "## 2. Story-Accurate Background Prompts & Layers", "", "| Asset ID | Archetype | Time | Layers | Generation Prompt |", "|---|---|---|---|---|"]
    for bg in sb.get("required_assets", {}).get("backgrounds", []):
        lines.append(f"| `{bg['asset_id']}` | `{bg['archetype']}` | `{bg['time']}` | {', '.join(bg['layers_needed'])} | {bg['generation_prompt'].replace('|', '/')} |")

    lines += ["", "## 3. Shot-by-Shot Blocking (8-Layer Depth & 3-Tier Actors)", "",
              "| Beat | Background | Camera | Focal Actors (Tier / Action) | NPCs | Foreground Occluder | Line |", "|---|---|---|---|---|---|---|"]
    for sh in sb.get("shots") or []:
        cam = f"{sh['camera']['shot']} / {sh['camera']['move']}"
        actors = ", ".join(f"{a['name']} ({a['tier'].replace('FOCAL_', '')}: {a['action']})" for a in sh.get("actors") or []) or "-"
        npcs = str(sum(g["count"] for g in (sh.get("background_npcs") or []))) + " far-plane" if sh.get("background_npcs") else "-"
        occ = ", ".join(sh.get("foreground_occluders") or []) or "-"
        line = sh.get("line", "").replace("|", "/")[:65]
        lines.append(f"| {sh['beat']:02d} | `{sh['bg_asset_id']}` | {cam} | {actors} | {npcs} | {occ} | {line} |")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path
