"""
Comprehensive verification suite for Flat-Studio v7 upgrades:
  - 28-beat Life Lesson / Book Explainer structure & prompt sync
  - Script validator: originality blacklist, Bangla spoken purity, auto-repair, readable script export
  - Storyboarding engine: 5-act color script, 3-tier actor blocking, NPC clearance, foreground occluders
  - Story-accurate layered Asset Factory & cache reuse (assets/library/)
  - High-CTR Thumbnail Studio (semantic cost highlighting, thumbnail_mode, 3-point rim light, Shorts cover)
  - Render specs v7 passthrough & Pre-Vis HTML contact sheet generation
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import asset_factory as AF
import prompt_kit as PK
import render as RN
import script_validator as SV
import story_engine as SE
import storyboarder as SB
import thumbnail_studio as TS

ok_all = True


def check(name: str, cond: bool, detail: str = "") -> None:
    global ok_all
    print(("OK   " if cond else "FAIL ") + name + (f" ({detail})" if detail and not cond else ""))
    ok_all = ok_all and bool(cond)


# 1. 28-beat lesson prompt & beat plan
bp = SE.beat_plan("lesson", 28)
check("lesson 28-beat plan matches exact 6-act looping hook structure",
      "beats 1-2 (2) LOOPING HOOK" in bp and "beats 3-14 (12) FLASHBACK" in bp
      and "beats 15-16 (2) TURNING POINT" in bp and "beats 17-24 (8) SMART APPLICATION" in bp
      and "beats 25-26 (2) LOOPING PAYOFF" in bp and "beats 27-28 (2) PUNCHLINE" in bp)
hp = PK.human_prompt("lesson", topic="Law 4", language="Bangla", seconds=90, fmt="vertical Shorts")
check("generated lesson prompt includes ORIGINALITY RULE and HIGHLIGHT KEYWORDS",
      "ORIGINALITY RULE" in hp and "HIGHLIGHT KEYWORDS" in hp and "চার লক্ষ টাকা" in hp)

# 2. Script validator catches banned names, cliches, digits, Latin text, and structural misses
bad_sp = {
    "title": "রাফির ডিম ভাজি গল্প",
    "thumbnail_text": "চার লক্ষ টাকা শেষ",
    "cast": [{"id": "rafi", "name": "রাফি", "gender": "male", "role": "দোকানদার"}],
    "beats": [{"speaker": "rafi", "line": "আমার 400000 টাকা office এ নষ্ট হলো!", "shot": "close", "move": "static", "place": "shop"}] * 28,
}
v_err = SV.validate_screenplay_v7(bad_sp, 28, language="Bangla", video_type="lesson", strict_lesson=True)
check("validator rejects cliches, banned names, digits, English letters, missing cards & repeated shots",
      isinstance(v_err, str)
      and "ডিম ভাজি" in v_err and "রাফি" in v_err and "English letters" in v_err
      and "raw digits" in v_err and "title_card" in v_err and "lesson_card" in v_err)

repaired, notes = SV.auto_repair_screenplay(bad_sp, language="Bangla", video_type="lesson")
check("auto_repair renames banned characters, converts Bangla digits, adds highlights & varies shots",
      repaired["cast"][0]["name"] != "রাফি"
      and "400000" not in repaired["beats"][0]["line"]
      and bool(repaired["beats"][0].get("highlight"))
      and repaired["beats"][0]["move"] == "drift"
      and any(b["shot"] != "close" for b in repaired["beats"][:5]))

with tempfile.TemporaryDirectory() as td:
    md_out = SV.export_readable_script(repaired, Path(td) / "readable.md", language="Bangla")
    txt = md_out.read_text(encoding="utf-8")
    check("readable Bangla production script exports 3 titles, cast & scene table",
          "ভিডিও টাইটেল আইডিয়া" in txt and "[Visual Cue]" in txt and "[On-Screen Kinetic Text]" in txt)

# 3. Storyboarder + Asset Factory + cache hit test
sample_final = {
    "title": "তিন লক্ষ টাকার নীরব শিক্ষা",
    "thumbnail_text": "তিন লক্ষ টাকা হারালেন",
    "palette": "warm_paper",
    "era": "modern",
    "cast": [
        {"id": "tariq", "name": "তারিক", "gender": "male", "look": {"costume": "panjabi", "top_color": "sky"}},
        {"id": "shafiq", "name": "শফিক চাচা", "gender": "male", "look": {"costume": "shirt", "top_color": "cream"}},
    ],
    "scenes": [
        {"scene_id": f"s{i:02d}", "speaker": "tariq" if i % 2 else "narrator", "dialogue": "তিন লক্ষ টাকা হারিয়ে তারিক চুপ রইল।",
         "emotion": "shocked" if i == 1 else "serious", "duration": 3.2, "characters": ["tariq", "shafiq"],
         "flat": {
             "set": {"name": "bazaar" if i <= 14 else "shop", "description": "মাছের বাজার" if i <= 14 else "দর্জির দোকান"},
             "time": "day", "flashback": 3 <= i <= 14,
             "actors": [{"id": "tariq", "slot": "left", "pose": "sit" if i > 14 else "stand", "action": "talk", "expression": "shocked", "talk": i % 2 == 1, "hold": "money"},
                        {"id": "shafiq", "slot": "right", "pose": "stand", "action": "celebrate", "expression": "neutral", "talk": False}],
             "crowd": {"count": 6, "layer": "front", "motion": "walk"} if i == 4 else None,
             "camera": {"shot": "wide" if i in (1, 3, 15) else "medium", "move": "zoom_punch" if i == 1 else "push_in", "focus": "tariq"},
             "graphic": {"template": "title_card", "kicker": "Robert Greene", "title": "The 48 Laws of Power", "number": "LAW 4"} if i == 16 else (
                 {"template": "lesson_card", "text": "কম বলুন, বেশি জিতুন"} if i == 27 else None
             ),
             "caption": {"text": "তিন লক্ষ টাকা হারিয়ে তারিক চুপ রইল।", "highlight": ["তিন লক্ষ টাকা"]},
         }}
        for i in range(1, 29)
    ],
}
settings = {"video_type": "lesson", "language": "Bangla", "format": "shorts", "duration_seconds": 90}
sb = SB.build_storyboard(sample_final, None, settings)
check("storyboarder builds 28 shots across 5 lesson acts with story archetypes",
      len(sb["shots"]) == 28 and len(sb["story_arc"]) == 5
      and any(b["archetype"] == "fish_bazaar" for b in sb["required_assets"]["backgrounds"])
      and any(b["archetype"] == "tailor_shop" for b in sb["required_assets"]["backgrounds"]))

# Verify 3-tier actor discipline: listener 'celebrate' gets calmed, NPC gets forbid_front_layer
sh4 = sb["shots"][3]
listener_sh4 = next(a for a in sh4["actors"] if a["id"] == "shafiq")
check("storyboarder enforces 3-tier actor discipline & NPC far-plane head clearance",
      listener_sh4["tier"] == "FOCAL_LISTENER" and listener_sh4["action"] in SB.LISTENER_ALLOWED_ACTIONS
      and sh4["background_npcs"][0]["forbid_front_layer"] is True
      and sh4["background_npcs"][0]["head_clearance_px"] >= 150)

# Asset factory creates 3-layer SVGs and caches them
fa1 = AF.resolve_storyboard_assets(sb)
bgs = fa1["story_backgrounds"]
check("asset factory generates 3-layer SVGs (bg_far, bg_mid, fg_occluder) and persists manifest",
      "fish_bazaar_day" in bgs and "tailor_shop_day" in bgs
      and all(k in bgs["fish_bazaar_day"]["layers"] for k in ("bg_far", "bg_mid", "fg_occluder"))
      and (ROOT / "assets" / "library" / "manifest.json").is_file())

# 4. Thumbnail Studio v7
for sc, sh in zip(sample_final["scenes"], sb["shots"]):
    sc["flat"].update(bg_asset_id=sh["bg_asset_id"], lighting_mood=sh["lighting_mood"],
                      vignette_strength=sh["vignette"], foreground_occluders=sh["foreground_occluders"])
sample_final["assets"] = fa1
sample_final["settings"] = settings
specs = RN.build_specs(sample_final, 1080, 1920)
check("render.build_specs passes v7 storyboard fields (bg_asset_id, lighting_mood, fg_occluders)",
      specs[0].get("bg_asset_id") == "fish_bazaar_day" and specs[0].get("lighting_mood") == "dramatic_contrast")

hl_ctr = TS.pick_ctr_highlight("চার লক্ষ টাকা নষ্ট")
check("thumbnail studio semantically highlights shock/cost phrase", hl_ctr == ["চার লক্ষ"])

variants = TS.build_thumbnail_variants(sample_final, specs, portrait=True, key_object="money_bag")
names = [n for n, _ in variants]
check("thumbnail studio builds 3 x 16:9 variants + 1 x 9:16 Shorts cover with thumbnail_mode",
      names == ["thumbnail.jpg", "thumbnail_B.jpg", "thumbnail_C.jpg", "thumbnail_shorts.jpg"]
      and variants[0][1]["actors"][0].get("thumbnail_mode") is True
      and bool(variants[0][1].get("rim_color"))
      and variants[3][1]["W"] == 1080 and variants[3][1]["H"] == 1920)

# 5. Pre-Vis Contact Sheet HTML
with tempfile.TemporaryDirectory() as td:
    pv = RN.generate_previs_html(sample_final, specs, Path(td) / "previs_board.html")
    html = pv.read_text(encoding="utf-8")
    check("previs contact sheet renders all 28 beat cards cleanly",
          "Pre-Vis Contact Sheet" in html and html.count('class="card"') == 28)

print("\nALL V7 UPGRADE CHECKS PASSED!" if ok_all else "\nSOME V7 UPGRADE CHECKS FAILED")
sys.exit(0 if ok_all else 1)
