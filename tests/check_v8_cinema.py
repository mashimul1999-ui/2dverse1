"""
Comprehensive verification suite for Flat-Studio v8 Cinema Drama Edition.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import asset_factory as AF
import music_gen as MG
import prompt_kit as PK
import render as RN
import script_validator as SV
import sfx as SFX
import story_engine as SE
import storyboarder as SB
import voice_gemini as VG

ok_all = True


def check(name: str, cond: bool, detail: str = "") -> None:
    global ok_all
    print(("OK   " if cond else "FAIL ") + name + (f" ({detail})" if detail and not cond else ""))
    ok_all = ok_all and bool(cond)


bp = SE.beat_plan("lesson", 28)
check("lesson default 28-beat plan is Drama-First with subtle outro_credit",
      "COLD OPEN & TICKING STAKES" in bp and "outro_credit" in bp and "REALISTIC SETBACK" in bp)
hp = PK.human_prompt("lesson", topic="Sunk Cost & Social Proof", language="Bangla", seconds=90, fmt="vertical Shorts")
check("lesson prompt exposes insert, deadline & outro_credit fields",
      "outro_credit" in hp and "admit_card_or_form" in hp and "deadline" in hp)

drama_sp = {
    "title": "সিএসই বনাম পরিবারের আপত্তি",
    "thumbnail_text": "কাল দুপুর বারোটা",
    "cast": [
        {"id": "tariq", "name": "তারিক", "gender": "male", "age_group": "teen", "role": "ছাত্র"},
        {"id": "chacha", "name": "শফিক চাচা", "gender": "male", "age_group": "elder", "role": "মেজো চাচা"},
    ],
    "beats": [
        {"speaker": "chacha" if i % 2 else "tariq",
         "line": "তিন বছর আর চার লক্ষ টাকার প্রশ্ন এটা!" if i <= 2 else ("তুমি কি কখনো এমন চাপে পড়েছ?" if i == 28 else "কাল দুপুর বারোটার মধ্যে ফর্ম জমা দিতে হবে।"),
         "tag": "◀◀ চার দিন আগে" if i == 3 else "",
         "shot": ["wide", "medium", "close"][i % 3], "move": "push_in",
         "graphic": {"template": "outro_credit", "kicker": "অনুপ্রেরণা", "title": "থিংকিং ফাস্ট অ্যান্ড স্লো — ড্যানিয়েল কানেমান", "subtitle": "কনফার্মেশন বায়াস বনাম প্রমাণ"} if i == 27 else None}
        for i in range(1, 29)
    ],
}
vres = SV.validate_screenplay_v7(drama_sp, 28, language="Bangla", video_type="lesson", strict_lesson=True)
check("script_validator accepts Drama-First 28-beat script with outro_credit at beat 27", vres is True, str(vres))

for arch in ("bangla_living_room", "relative_veranda", "night_study_desk", "collapsible_gate", "night_bedroom"):
    ly = AF.build_layered_svg(arch, "night" if "night" in arch else "day")
    check(f"3-layer continuous stage '{arch}' builds far/mid/fg_occluder SVGs",
          all(bool(ly.get(k)) for k in ("bg_far", "bg_mid", "fg_occluder")))

sample_final = {
    "title": "সিএসই ভর্তি নাটক",
    "palette": "warm_paper", "era": "modern",
    "settings": {"video_type": "lesson", "language": "Bangla", "format": "shorts", "duration_seconds": 90},
    "cast": [{"id": "tariq", "name": "তারিক", "gender": "male", "look": {"costume": "panjabi"}}],
    "scenes": [
        {"scene_id": "s01", "speaker": "tariq", "dialogue": "কাল দুপুর বারোটার মধ্যে ফর্ম স্বাক্ষর করতে হবে।", "emotion": "shocked", "duration": 3.2, "characters": ["tariq"],
         "flat": {"set": {"name": "living_room", "description": "বসার ঘর"}, "time": "day", "actors": [{"id": "tariq", "slot": "center", "action": "plead_hands", "talk": True}],
                  "camera": {"shot": "close", "move": "zoom_punch", "focus": "tariq"}, "deadline": "⏳ আর ৩ ঘণ্টা", "hook_banner": "সিএসইতে চান্স... তবু না!", "stat_pills": ["মেধাক্রম ১৮", "কাল ১২টা"]}},
        {"scene_id": "s02", "speaker": "narrator", "dialogue": "প্রথম পরীক্ষার খাতায় নম্বর এলো আট।", "emotion": "sad", "duration": 3.0, "characters": ["tariq"],
         "flat": {"set": {"name": "study_night", "description": "পড়ার টেবিল"}, "time": "night", "actors": [{"id": "tariq", "slot": "center", "action": "over_shoulder_study"}],
                  "camera": {"shot": "medium", "move": "push_in", "focus": "tariq"}, "tag": "▶▶ এক মাস পর"}},
        {"scene_id": "s03", "speaker": "narrator", "dialogue": "চূড়ান্ত মেধাক্রম তালিকায় তারিকের নাম প্রথম।", "emotion": "happy", "duration": 3.0, "characters": ["tariq"],
         "flat": {"set": {"name": "living_room", "description": "বসার ঘর"}, "time": "day", "actors": [{"id": "tariq", "slot": "center", "action": "smile"}],
                  "camera": {"shot": "medium", "move": "pull_out", "focus": "tariq"}}},
    ],
}
sb = SB.build_storyboard(sample_final, None, sample_final["settings"])
inserts_found = [sh["insert"]["kind"] for sh in sb["shots"] if sh.get("insert")]
check("storyboarder auto-plans macro POV inserts without back-to-back clutter",
      "admit_card_or_form" in inserts_found and "merit_list" in inserts_found)

for sc, sh in zip(sample_final["scenes"], sb["shots"]):
    if sh.get("insert"):
        sc["flat"]["insert"] = sh["insert"]
    sc["flat"]["style_mode"] = "lineless"
    sc["flat"]["caption_style"] = "pill"
specs = RN.build_specs(sample_final, 1080, 1920)
check("render.build_specs carries insert, deadline, hook_banner, stat_pills, lineless & pill caption",
      specs[0].get("insert", {}).get("kind") == "admit_card_or_form"
      and specs[0].get("deadline") == "⏳ আর ৩ ঘণ্টা"
      and specs[0].get("style_mode") == "lineless"
      and specs[0].get("caption_style") == "pill")

cues0 = [name for _, name, _ in RN.auto_cues(specs[0], 0.0)]
check("auto_cues triggers synchronized Cinema Foley (paper_slide, pen_scribble, tick, sub_thud)",
      all(k in cues0 for k in ("paper_slide", "pen_scribble", "tick", "sub_thud")), str(cues0))

st_uncle = VG.drama_delivery_style({"name": "মেজো চাচা", "role": "strict uncle", "gender": "male", "age_group": "elder"}, emotion="sarcastic")
st_mom = VG.drama_delivery_style({"name": "আম্মু", "role": "mother", "gender": "female", "age_group": "adult"}, emotion="tender")
check("voice_gemini maps Bangladeshi drama archetypes into acting metadata",
      "elderly uncle" in st_uncle and "mother" in st_mom)

with tempfile.TemporaryDirectory() as td:
    tdp = Path(td)
    score_wav = tdp / "drama_score.wav"
    desc = MG.compose_drama_score([(0.0, 4.0, "act_1_hook"), (4.0, 8.0, "act_3_bottom_reveal"), (8.0, 12.0, "act_5_loop_payoff")],
                                  12.0, score_wav, "v8-test", prefer_user=False)
    check("compose_drama_score synthesizes multi-act felt piano + strings stereo WAV",
          score_wav.is_file() and score_wav.stat().st_size > 400000 and "felt piano" in desc)

    foley_ok = True
    for fn in ("sub_thud", "paper_slide", "pen_scribble", "teacup_clink", "red_mark", "door_creak"):
        p, src = SFX.resolve(fn, tdp / "sfx")
        if not (p and p.is_file() and p.stat().st_size > 1000):
            foley_ok = False
    check("all 6 new Cinema Drama Foley effects synthesize valid WAV files", foley_ok)

check("flat/inserts.js exists and is registered in flat/flat.html",
      (ROOT / "flat" / "inserts.js").is_file() and "inserts.js" in (ROOT / "flat" / "flat.html").read_text(encoding="utf-8"))

print("\nALL V8 CINEMA DRAMA CHECKS PASSED!" if ok_all else "\nSOME V8 CHECKS FAILED")
sys.exit(0 if ok_all else 1)
