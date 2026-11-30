"""
Comprehensive verification suite for Flat-Studio v9 (Studio Production Edition — 100% Free, Zero Credit Card):
  1. Voice quality & zero-card chain:
     - Retired gemini-3.1-flash-tts-preview removed from DEFAULT_TTS
     - Native 2-speaker MultiSpeakerVoiceConfig payload builder works
     - Enriched Bangladeshi drama_delivery_style + acoustic_filter_for room presets
     - Natural phrase breath splitting + formant-safe character timbre EQ + drama tail pacing
     - Free-only zero-card default chain in voice_engines.py
  2. Cinema audio editing:
     - L/J-cut dialogue offset & stereo spatial panning (place_stereo)
  3. Asset Factory v9:
     - Migrated off Imagen 3 -> Gemini 3.1 native image gen + auto puppet loader
  4. Automated green-screen (#00FF00) + magenta-dot (#FF00FF) cut-out puppet importer (tools/import_puppet.py)
  5. Visual QA self-healing pass (actor collision separation, dangling focus repair, caption trim, close-up rack blur)
  6. Interactive offline Visual Director (tools/studio_editor.html) & all 4 GitHub Actions workflows (.github/workflows/*.yml)
  7. Series Cast Bible memory fields (puppet_id, drama_persona, wardrobe_variants)
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

import asset_factory as AF
import audio as AUD
import import_puppet as IP
import memory as MEM
import tts_gen as TTS
import visual_qa as VQA
import voice_engines as VE
import voice_gemini as VG

ok_all = True


def check(name: str, cond: bool, detail: str = "") -> None:
    global ok_all
    print(("OK   " if cond else "FAIL ") + name + (f" ({detail})" if detail and not cond else ""))
    ok_all = ok_all and bool(cond)


# 1. Gemini 3.8 TTS modernization & 2-speaker dialogue payload
check("retired gemini-3.1-flash-tts-preview removed from DEFAULT_TTS",
      "gemini-3.1-flash-tts-preview" not in VG.DEFAULT_TTS["flash"]
      and "gemini-3.8-flash-tts" in VG.DEFAULT_TTS["flash"])

url, payload = VG.build_multispeaker_payload(
    "gemini-3.8-flash-tts",
    [("Tariq", "আব্বু, আর মাত্র তিন ঘণ্টা আছে!"), ("Abbu", "চুপ কর, আমি ভাবছি।")],
    {"Tariq": "Puck", "Abbu": "Orus"},
    style="tense Bangladeshi family drama",
)
ms_cfgs = payload["generationConfig"]["speechConfig"]["multiSpeakerVoiceConfig"]["speakerVoiceConfigs"]
check("native 2-speaker MultiSpeakerVoiceConfig payload builds cleanly",
      "gemini-3.8-flash-tts:generateContent" in url and len(ms_cfgs) == 2 and ms_cfgs[0]["voiceConfig"]["voice"] == "Puck")

# 2. Enriched drama acting style & room acoustic presets
sad_style = VG.drama_delivery_style({"name": "আম্মু", "role": "mother", "gender": "female", "age_group": "adult"}, emotion="crying", acting="softly")
check("drama_delivery_style adds natural emotional breath cues", "trembling breath" in sad_style and "mother" in sad_style)
check("acoustic_filter_for maps rooms to distinct subtle acoustics",
      bool(VG.acoustic_filter_for("bangla_living_room_day"))
      and bool(VG.acoustic_filter_for("collapsible_gate_day"))
      and VG.acoustic_filter_for("bangla_living_room_day") != VG.acoustic_filter_for("collapsible_gate_day"))

# 3. Ultra-natural free Edge Neural voice helpers (phrase splitting, timbre EQ, drama pacing)
phrases = TTS.split_natural_phrases("কাল দুপুর বারোটার মধ্যে ফর্ম জমা না দিলে, আমার সারা বছরের পরিশ্রম শেষ হয়ে যাবে।")
check("split_natural_phrases breaks long Bangla sentence at natural comma breath", len(phrases) == 2, str(phrases))
af_elder = TTS.character_timbre_af({"age_group": "elder", "role": "uncle"}, is_narrator=False, place="bangla_living_room_day")
af_youth = TTS.character_timbre_af({"age_group": "teen", "role": "student"}, is_narrator=False, place="night_study_desk_night")
check("character_timbre_af gives distinct formant-safe EQ & room acoustics per character",
      "highpass=" in af_elder and af_elder != af_youth and "aecho=" in af_elder)
check("drama_tail_seconds speeds up heated arguments and holds emotional pauses",
      TTS.drama_tail_seconds({"emotion": "angry"}) < TTS.drama_tail_seconds({"emotion": "sad"}))

# 4. Zero-cost / No-credit-card default voice chain
chain_names = [e.name for e in VE.chain("auto", "Bangla", "")]
check("default voice engine chain excludes paid/card engines (elevenlabs/sarvam)",
      "elevenlabs" not in chain_names and "sarvam" not in chain_names and "gemini_live" in chain_names)

# 5. L/J-Cut timing & Stereo Spatial Panning
lj = AUD.lj_cut_offset({"speaker": "tariq", "transition": "cut"}, {"speaker": "chacha"})
check("lj_cut_offset applies -0.22s J-cut on back-and-forth dialogue", lj == -0.22)
stereo_buf = np.zeros((48000, 2), dtype=np.float32)
mono_clip = np.ones(4800, dtype=np.float32) * 0.5
AUD.place_stereo(stereo_buf, mono_clip, 0.1, gain=1.0, pan=-0.25)
check("place_stereo pans left-slot speaker stronger in left channel",
      float(stereo_buf[6000, 0]) > float(stereo_buf[6000, 1]) > 0.0)

# 6. Asset Factory v9 migrated off Imagen 3
af_src = (ROOT / "src" / "asset_factory.py").read_text(encoding="utf-8")
check("asset_factory migrated from retired Imagen 3 to Gemini 3.1 native image generation",
      "imagen-3.0" not in af_src and "gemini-3.1-flash-image" in af_src)

# 7. Automated green-screen (#00FF00) + magenta-dot (#FF00FF) cut-out puppet importer
with tempfile.TemporaryDirectory() as td:
    tdp = Path(td)
    sheet = tdp / "rakib_sheet.png"
    im = Image.new("RGB", (400, 300), (0, 255, 0))
    dr = ImageDraw.Draw(im)
    # Row 1: Head & Torso with magenta joint dots
    dr.ellipse([30, 20, 120, 110], fill=(185, 122, 79))
    dr.ellipse([70, 95, 80, 105], fill=(255, 0, 255))
    dr.rectangle([180, 20, 310, 120], fill=(127, 167, 201))
    dr.ellipse([240, 25, 250, 35], fill=(255, 0, 255))
    # Row 2: Left & Right Upper Arms
    dr.rectangle([40, 150, 95, 250], fill=(127, 167, 201))
    dr.ellipse([62, 155, 72, 165], fill=(255, 0, 255))
    dr.rectangle([200, 150, 255, 250], fill=(127, 167, 201))
    dr.ellipse([222, 155, 232, 165], fill=(255, 0, 255))
    im.save(sheet)
    rig = IP.import_puppet_sheet(sheet, "rakib_test", out_root=tdp / "puppets")
    check("import_puppet chroma-keys green screen, detects 4 magenta joints & slices 4 PNG parts",
          len(rig["parts"]) == 4 and rig["total_joints_detected"] == 4
          and (tdp / "puppets" / "rakib_test" / "rig_map.json").is_file()
          and (tdp / "puppets" / "rakib_test" / "head.png").is_file())
    # Verify background corners became transparent
    head_im = Image.open(tdp / "puppets" / "rakib_test" / "head.png").convert("RGBA")
    check("imported puppet PNG has clean transparent alpha background", head_im.getpixel((0, 0))[3] == 0)

# 8. Visual QA self-healing pass
bad_specs = [{
    "_beat": "s05",
    "actors": [
        {"id": "a1", "x": 960, "talk": True, "tier": "FOCAL_SPEAKER"},
        {"id": "a2", "x": 1020, "talk": False, "tier": "FOCAL_LISTENER"},
    ],
    "camera": {"shot": "close", "focus": "ghost_id", "move": "static"},
    "caption": {"text": "অতি দীর্ঘ বাংলা বাক্য " * 12},
}]
fixes = VQA.audit_specs(bad_specs)
check("visual_qa separates overlapping actors, fixes dangling focus, replaces static & applies close-up rack blur",
      abs(bad_specs[0]["actors"][1]["x"] - bad_specs[0]["actors"][0]["x"]) >= 210
      and bad_specs[0]["camera"]["focus"] == "a1"
      and bad_specs[0]["camera"]["move"] == "drift"
      and len(bad_specs[0]["caption"]["text"]) <= 116
      and bad_specs[0]["actors"][1].get("blur_px") == 1.4
      and len(fixes) >= 4)

# 9. Interactive offline Studio Editor & 4 Free GitHub Actions Workflows
ed = ROOT / "tools" / "studio_editor.html"
check("offline Visual Director tools/studio_editor.html exists with live FS.build preview",
      ed.is_file() and "FS.build" in ed.read_text(encoding="utf-8"))

wf_files = ["make_video.yml", "previs_board.yml", "get_prompt.yml", "ci_tests.yml"]
check("all 4 free GitHub Actions workflows present in .github/workflows/",
      all((ROOT / ".github" / "workflows" / f).is_file() for f in wf_files))

# 10. Series Cast Bible memory fields
mem_data = {"characters": [{"id": "rakib", "name": "Rakib", "puppet_id": "rakib", "drama_persona": "trembling_youth",
                            "wardrobe_variants": {"home": "panjabi", "office": "shirt"}, "look": {"skin": "tan"}}]}
cast = [{"id": "rakib", "name": "Rakib", "look": {}}]
MEM.apply_memory(cast, mem_data, "Bangla")
check("Series Cast Bible preserves puppet_id, drama_persona & wardrobe_variants",
      cast[0]["look"].get("puppet_id") == "rakib" and cast[0].get("drama_persona") == "trembling_youth"
      and cast[0].get("wardrobe_variants", {}).get("home") == "panjabi")

# 11. flat/flat.js v9 features present (persistent DOM cache, OTS shot, kinetic word spans)
flat_js = (ROOT / "flat" / "flat.js").read_text(encoding="utf-8")
check("flat/flat.js includes persistent DOM cache, OTS framing & kinetic word captions",
      "fs-bg-far" in flat_js and 'shot === "ots"' in flat_js and 'class="kw' in flat_js)

print("\nALL V9 STUDIO PRODUCTION CHECKS PASSED!" if ok_all else "\nSOME V9 CHECKS FAILED")
sys.exit(0 if ok_all else 1)
