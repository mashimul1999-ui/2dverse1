"""
Flat-Studio v7 Story-Accurate Layered Asset Factory & Reusable Library (src/asset_factory.py).
"""
from __future__ import annotations

import base64
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, env, load_json, log, save_json, warn  # noqa: E402

LIB_DIR = ROOT / "assets" / "library"
BG_DIR = LIB_DIR / "backgrounds"
PROP_DIR = LIB_DIR / "props"
PUPPET_DIR = LIB_DIR / "puppets"
MANIFEST_FILE = LIB_DIR / "manifest.json"

TOD_COLORS = {
    "day": {"sky1": "#d9e8f2", "sky2": "#f2e8d5", "wall": "#ece4d4", "wall2": "#ded4c1", "floor": "#d5c7b2", "accent": "#c94a20", "trim": "#6b4a36", "sun": "#fff2c2", "window": "#cde2ef"},
    "sunset": {"sky1": "#e89f6b", "sky2": "#f4c88c", "wall": "#e8d5be", "wall2": "#d7bf9f", "floor": "#c7ad90", "accent": "#c94a20", "trim": "#5d3b29", "sun": "#ffd180", "window": "#f2b880"},
    "dawn": {"sky1": "#c9d4e8", "sky2": "#f2d6c4", "wall": "#e8dfd5", "wall2": "#dad0c4", "floor": "#cdc3b6", "accent": "#c94a20", "trim": "#634636", "sun": "#ffe4c4", "window": "#e2d4dc"},
    "night": {"sky1": "#1d243b", "sky2": "#2c3654", "wall": "#383e54", "wall2": "#2e3347", "floor": "#3d4256", "accent": "#e8983e", "trim": "#232635", "sun": "#f6ebc1", "window": "#232a42"},
}


def ensure_library() -> dict:
    for d in (LIB_DIR, BG_DIR, PROP_DIR, PUPPET_DIR):
        d.mkdir(parents=True, exist_ok=True)
    if MANIFEST_FILE.is_file():
        data = load_json(MANIFEST_FILE)
        data.setdefault("backgrounds", {})
        data.setdefault("props", {})
        data.setdefault("puppets", {})
        return data
    data = {
        "version": 7,
        "description": "Reusable story-accurate backgrounds, props, and custom cut-out puppets for Flat-Studio v7.",
        "backgrounds": {}, "props": {}, "puppets": {},
    }
    save_json(MANIFEST_FILE, data)
    return data


def _tod_palette(tod: str) -> dict:
    return dict(TOD_COLORS.get(tod if tod in TOD_COLORS else "day", TOD_COLORS["day"]))


def _indoor_shell(c: dict, wall_tint: str = "", floor_tint: str = "", window_x: int = 1340, fan: bool = True) -> tuple[str, str]:
    wall = wall_tint or c["wall"]
    wall2 = c["wall2"]
    floor = floor_tint or c["floor"]
    far = (
        f'<rect x="-600" y="0" width="3200" height="1300" fill="{wall}"/>'
        f'<rect x="-600" y="1060" width="3200" height="240" fill="{wall2}" opacity="0.65"/>'
        f'<rect x="-600" y="1052" width="3200" height="12" fill="{c["trim"]}" opacity="0.35"/>'
        f'<rect x="{window_x}" y="540" width="300" height="310" rx="8" fill="{c["window"]}" stroke="{c["trim"]}" stroke-width="10"/>'
        f'<line x1="{window_x + 150}" y1="540" x2="{window_x + 150}" y2="850" stroke="{c["trim"]}" stroke-width="8"/>'
        f'<line x1="{window_x}" y1="695" x2="{window_x + 300}" y2="695" stroke="{c["trim"]}" stroke-width="8"/>'
        f'<polygon points="{window_x},850 {window_x + 300},850 {window_x + 160},1300 {window_x - 160},1300" fill="{c["sun"]}" opacity="0.14"/>'
    )
    mid = (
        f'<rect x="-600" y="1300" width="3200" height="750" fill="{floor}"/>'
        f'<line x1="-600" y1="1300" x2="2600" y2="1300" stroke="{c["trim"]}" stroke-width="6" opacity="0.4"/>'
    )
    if fan:
        mid += (
            '<line x1="1000" y1="360" x2="1000" y2="470" stroke="#5a524c" stroke-width="8"/>'
            '<ellipse cx="1000" cy="476" rx="34" ry="12" fill="#d8cfc0" stroke="#4a403a" stroke-width="4"/>'
            '<rect x="820" y="468" width="150" height="14" rx="7" fill="#efe9dc" stroke="#4a403a" stroke-width="3"/>'
            '<rect x="1030" y="468" width="150" height="14" rx="7" fill="#efe9dc" stroke="#4a403a" stroke-width="3"/>'
        )
    return far, mid


def _outdoor_sky(c: dict, tod: str) -> str:
    stars = ""
    if tod == "night":
        stars = "".join(f'<circle cx="{180 + i * 137 % 1750}" cy="{320 + (i * 89) % 340}" r="{3 + i % 3}" fill="#fff6d6" opacity="0.75"/>' for i in range(18))
    return (
        f'<rect x="-600" y="0" width="3200" height="1300" fill="{c["sky1"]}"/>'
        f'<rect x="-600" y="720" width="3200" height="580" fill="{c["sky2"]}" opacity="0.65"/>'
        f'<circle cx="1560" cy="520" r="78" fill="{c["sun"]}" opacity="0.9"/>'
        f'<ellipse cx="520" cy="510" rx="140" ry="38" fill="#ffffff" opacity="{0.15 if tod == "night" else 0.45}"/>'
        f'<ellipse cx="1180" cy="460" rx="115" ry="30" fill="#ffffff" opacity="{0.12 if tod == "night" else 0.40}"/>'
        + stars
    )


def build_layered_svg(archetype: str, tod: str = "day", req: dict | None = None) -> dict:
    c = _tod_palette(tod)

    # ---- v8 Continuous 3000px Multi-Angle Bangladeshi Cinema Stages (x: -500..2500) ----
    if archetype in ("bangla_living_room", "middle_class_home"):
        # Master Bangladeshi Middle-Class Living Room:
        # Left: iron security window grill + floral curtains + wooden sofa with teal cushions
        # Center: rear open kitchen doorway showing white plate rack + switchboard + wall clock + family photo
        # Right: wooden armchair + bookshelf corner; Foreground: coffee table with white lace doily
        sky_w = "#1f2b48" if tod == "night" else ("#f0b37a" if tod == "sunset" else "#cde2ef")
        wall_m = "#383f54" if tod == "night" else "#efe6d6"
        wall_low = "#2c3245" if tod == "night" else "#e0d4be"
        flr = "#2d303f" if tod == "night" else "#d9cbb5"
        far = (
            f'<rect x="-600" y="0" width="3200" height="1300" fill="{wall_m}"/>'
            f'<rect x="-600" y="1065" width="3200" height="235" fill="{wall_low}" opacity="0.72"/>'
            f'<rect x="-600" y="1058" width="3200" height="10" fill="#8b7358" opacity="0.35"/>'
            # Left window with authentic Bangladeshi iron security grill + neighboring Dhaka apartment blocks
            f'<rect x="140" y="510" width="420" height="360" rx="6" fill="{sky_w}"/>'
            '<rect x="170" y="690" width="90" height="180" fill="#b7aa97" opacity="0.7"/>'
            '<rect x="285" y="640" width="120" height="230" fill="#a89b8a" opacity="0.7"/>'
            '<rect x="425" y="715" width="110" height="155" fill="#bfb29f" opacity="0.7"/>'
            # Iron window grill grid
            + "".join(f'<line x1="{140 + gx * 60}" y1="510" x2="{140 + gx * 60}" y2="870" stroke="#36424a" stroke-width="5"/>' for gx in range(1, 7))
            + "".join(f'<line x1="140" y1="{510 + gy * 60}" x2="560" y2="{510 + gy * 60}" stroke="#36424a" stroke-width="4"/>' for gy in range(1, 6))
            + '<rect x="140" y="510" width="420" height="360" rx="6" fill="none" stroke="#634532" stroke-width="14"/>'
            # Floral patterned curtains + top valance
            '<path d="M122,498 L578,498 L578,546 Q460,572 350,546 Q240,572 122,546 Z" fill="#2f665d"/>'
            '<path d="M124,540 L215,540 Q190,740 205,945 L124,945 Z" fill="#3b7a6f" opacity="0.92"/>'
            '<path d="M485,540 L576,540 L576,945 L495,945 Q510,740 485,540 Z" fill="#3b7a6f" opacity="0.92"/>'
            # Soft warm daylight shaft from window
            f'<polygon points="150,870 550,870 760,1300 40,1300" fill="{c["sun"]}" opacity="{0.05 if tod == "night" else 0.14}"/>'
            # Center rear open kitchen doorway showing white dish/plate rack
            '<rect x="920" y="610" width="270" height="690" fill="#d9cebc"/>'
            '<rect x="920" y="610" width="270" height="690" fill="none" stroke="#6b4b36" stroke-width="14"/>'
            '<rect x="955" y="720" width="195" height="190" rx="6" fill="#ebe3d5" stroke="#a69884" stroke-width="4"/>'
            + "".join(f'<circle cx="{990 + k * 38}" cy="780" r="16" fill="#fbfaf6" stroke="#c7bfb2" stroke-width="2"/>' for k in range(4))
            + "".join(f'<circle cx="{990 + k * 38}" cy="860" r="16" fill="#fbfaf6" stroke="#c7bfb2" stroke-width="2"/>' for k in range(4))
            # Electric switchboard + framed family photo + wall clock
            + '<rect x="1235" y="925" width="44" height="66" rx="5" fill="#f7f4ee" stroke="#999287" stroke-width="2.5"/>'
            '<rect x="1246" y="942" width="8" height="12" fill="#d5cfc4"/><rect x="1260" y="942" width="8" height="12" fill="#d5cfc4"/>'
            '<rect x="650" y="590" width="210" height="155" rx="6" fill="#fbf8f2" stroke="#6a4731" stroke-width="10"/>'
            '<circle cx="725" cy="655" r="20" fill="#d49e76"/><circle cx="785" cy="660" r="18" fill="#c98e68"/>'
            '<path d="M695,730 Q725,685 755,730 M755,730 Q785,690 815,730" fill="#2f665d"/>'
            '<circle cx="1370" cy="610" r="54" fill="#fbf8f2" stroke="#5b3e2b" stroke-width="8"/>'
            '<line x1="1370" y1="610" x2="1370" y2="574" stroke="#2a2421" stroke-width="5" stroke-linecap="round"/>'
            '<line x1="1370" y1="610" x2="1398" y2="622" stroke="#c94a20" stroke-width="4" stroke-linecap="round"/>'
            # Right wall wooden display cabinet
            '<rect x="1550" y="640" width="380" height="660" rx="8" fill="#7c5237" stroke="#472d1c" stroke-width="5"/>'
            '<rect x="1580" y="675" width="320" height="240" rx="4" fill="#e6eff2" opacity="0.45"/>'
            '<rect x="1605" y="830" width="70" height="75" rx="6" fill="#d9a441"/>'
            '<rect x="1710" y="805" width="60" height="100" rx="6" fill="#3b7a6f"/>'
        )
        mid = (
            f'<rect x="-600" y="1300" width="3200" height="750" fill="{flr}"/>'
            # Subtle floor tile lines
            + "".join(f'<line x1="{tx}" y1="1300" x2="{tx - 120}" y2="1950" stroke="#8f7e68" stroke-width="2" opacity="0.18"/>' for tx in range(-200, 2400, 260))
            + '<line x1="-600" y1="1300" x2="2600" y2="1300" stroke="#6d5642" stroke-width="4" opacity="0.35"/>'
            # Wooden sofa with teal cushions on left-center + contact shadow
            '<ellipse cx="520" cy="1306" rx="285" ry="18" fill="rgba(40,26,16,0.18)"/>'
            '<rect x="255" y="1065" width="530" height="185" rx="18" fill="#784d33"/>'
            '<rect x="275" y="1085" width="235" height="110" rx="14" fill="#2f6b64"/>'
            '<rect x="530" y="1085" width="235" height="110" rx="14" fill="#2f6b64"/>'
            '<rect x="270" y="1185" width="500" height="62" rx="12" fill="#3a7f76"/>'
            '<rect x="270" y="1245" width="22" height="55" fill="#54331f"/><rect x="748" y="1245" width="22" height="55" fill="#54331f"/>'
            # Ceiling fan overhead
            '<line x1="1000" y1="320" x2="1000" y2="430" stroke="#5a524c" stroke-width="8"/>'
            '<ellipse cx="1000" cy="436" rx="34" ry="12" fill="#d8cfc0"/>'
            '<rect x="810" y="428" width="160" height="14" rx="7" fill="#efe9dc"/>'
            '<rect x="1030" y="428" width="160" height="14" rx="7" fill="#efe9dc"/>'
        )
        fg = (
            # Foreground wooden coffee table with white lace doily, teacup & folded newspaper
            '<ellipse cx="1000" cy="1365" rx="460" ry="24" fill="rgba(30,20,12,0.16)"/>'
            '<rect x="560" y="1160" width="880" height="190" rx="10" fill="#6f462d"/>'
            '<rect x="535" y="1144" width="930" height="24" rx="7" fill="#8f5d3e"/>'
            '<polygon points="880,1144 1120,1144 1165,1220 835,1220" fill="#fbf8f2" opacity="0.92"/>'
            '<ellipse cx="740" cy="1136" rx="42" ry="9" fill="#efeae0"/><rect x="718" y="1096" width="44" height="40" rx="8" fill="#fbf8f2"/>'
        )
        return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}

    if archetype == "relative_veranda":
        far = _outdoor_sky(c, tod) + (
            # Balcony/veranda iron grill & neighboring greenery
            '<rect x="-600" y="920" width="3200" height="380" fill="#d9cfbe"/>'
            + "".join(f'<line x1="{gx}" y1="540" x2="{gx}" y2="920" stroke="#36424a" stroke-width="5"/>' for gx in range(-200, 2300, 90))
            + '<line x1="-600" y1="540" x2="2600" y2="540" stroke="#36424a" stroke-width="10"/>'
            + '<line x1="-600" y1="920" x2="2600" y2="920" stroke="#6d5642" stroke-width="10"/>'
            + '<circle cx="280" cy="760" r="120" fill="#4f7e58" opacity="0.85"/><circle cx="1760" cy="740" r="135" fill="#44734d" opacity="0.85"/>'
        )
        mid = (
            '<rect x="-600" y="1300" width="3200" height="750" fill="#cfc3b0"/>'
            # Terracotta potted veranda plants
            '<polygon points="290,1170 390,1170 370,1300 310,1300" fill="#b86042"/>'
            '<ellipse cx="340" cy="1115" rx="68" ry="82" fill="#3f7a52"/>'
            # Cane rattan armchair (বেতের চেয়ার)
            '<ellipse cx="1320" cy="1304" rx="130" ry="16" fill="rgba(40,26,16,0.16)"/>'
            '<path d="M1205,1070 Q1320,1010 1435,1070 L1420,1245 L1220,1245 Z" fill="#c79e63" stroke="#7d5c32" stroke-width="5"/>'
            '<rect x="1225" y="1175" width="190" height="58" rx="14" fill="#a84332"/>'
            '<line x1="1235" y1="1245" x2="1225" y2="1300" stroke="#7d5c32" stroke-width="9"/>'
            '<line x1="1405" y1="1245" x2="1415" y2="1300" stroke="#7d5c32" stroke-width="9"/>'
        )
        fg = (
            '<rect x="640" y="1158" width="440" height="160" rx="10" fill="#b58d54"/>'
            '<rect x="620" y="1142" width="480" height="22" rx="8" fill="#cda367"/>'
        )
        return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}

    if archetype == "night_study_desk":
        far = (
            '<rect x="-600" y="0" width="3200" height="1300" fill="#1e2438"/>'
            '<rect x="-600" y="1060" width="3200" height="240" fill="#171c2d"/>'
            # Night window with moonlight & iron grill
            '<rect x="1420" y="520" width="340" height="340" rx="6" fill="#13192b" stroke="#394059" stroke-width="10"/>'
            '<circle cx="1660" cy="610" r="36" fill="#f6ebc1" opacity="0.88"/>'
            + "".join(f'<line x1="{1420 + k * 68}" y1="520" x2="{1420 + k * 68}" y2="860" stroke="#2c334a" stroke-width="4"/>' for k in range(1, 5))
            # Yellow motivation sticky note & bookshelf on back wall
            + '<rect x="520" y="680" width="92" height="92" rx="4" fill="#f7d65a" transform="rotate(-4 566 726)"/>'
            + '<line x1="538" y1="712" x2="594" y2="710" stroke="#6b5614" stroke-width="4"/><line x1="538" y1="734" x2="584" y2="732" stroke="#6b5614" stroke-width="4"/>'
            + '<rect x="220" y="560" width="240" height="440" rx="6" fill="#3a2b24"/>'
            + "".join(f'<rect x="{238 + (i % 5) * 40}" y="{600 + (i // 5) * 115}" width="28" height="82" rx="3" fill="{["#457b9d", "#c94a20", "#d8a54a", "#3f7a5a", "#8c5a72"][i % 5]}"/>' for i in range(15))
            # Warm radial desk-lamp cone glow
            + '<defs><radialGradient id="lamp_cone"><stop offset="0" stop-color="#ffd98a" stop-opacity="0.46"/><stop offset="0.6" stop-color="#ffb85c" stop-opacity="0.14"/><stop offset="1" stop-color="#ffb85c" stop-opacity="0"/></radialGradient></defs>'
            + '<ellipse cx="1010" cy="1020" rx="440" ry="320" fill="url(#lamp_cone)"/>'
        )
        mid = (
            '<rect x="-600" y="1300" width="3200" height="750" fill="#202536"/>'
            # Glowing computer monitor + trophy + desk lamp
            '<rect x="860" y="840" width="320" height="210" rx="12" fill="#2c3342"/>'
            '<rect x="876" y="856" width="288" height="176" rx="6" fill="#172436"/>'
            '<line x1="900" y1="892" x2="1040" y2="892" stroke="#5ef2a8" stroke-width="5" stroke-linecap="round"/>'
            '<line x1="920" y1="920" x2="1110" y2="920" stroke="#69b8ff" stroke-width="5" stroke-linecap="round"/>'
            '<line x1="920" y1="948" x2="1065" y2="948" stroke="#ffd466" stroke-width="5" stroke-linecap="round"/>'
            '<line x1="900" y1="976" x2="1020" y2="976" stroke="#5ef2a8" stroke-width="5" stroke-linecap="round"/>'
            '<rect x="998" y="1050" width="44" height="72" fill="#3a4252"/>'
            # Study lamp on left
            '<path d="M720,1120 L745,930 L815,910" fill="none" stroke="#4d5666" stroke-width="10" stroke-linecap="round"/>'
            '<polygon points="790,895 855,895 875,945 770,945" fill="#d9a441"/>'
            # Trophy on right
            '<path d="M1260,1040 L1305,1040 L1295,1095 L1270,1095 Z" fill="#e5b84b"/>'
            '<rect x="1264" y="1095" width="38" height="24" rx="3" fill="#4f3624"/>'
        )
        fg = (
            '<rect x="460" y="1120" width="1080" height="240" rx="8" fill="#5e3e29"/>'
            '<rect x="440" y="1104" width="1120" height="24" rx="6" fill="#7a5136"/>'
        )
        return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}

    if archetype == "collapsible_gate":
        far = _outdoor_sky(c, tod) + (
            '<rect x="-600" y="420" width="3200" height="880" fill="#d7cec0"/>'
            '<rect x="520" y="540" width="960" height="760" fill="#ebe3d5" stroke="#63584b" stroke-width="14"/>'
            # Classic Dhaka apartment diamond collapsible iron gate lattice
            + "".join(f'<line x1="{540 + i * 80}" y1="545" x2="{540 + i * 80}" y2="1295" stroke="#2f4a48" stroke-width="7"/>' for i in range(12))
            + "".join(f'<line x1="{540 + i * 80}" y1="560" x2="{620 + i * 80}" y2="690" stroke="#2f4a48" stroke-width="4"/>'
                      f'<line x1="{620 + i * 80}" y1="560" x2="{540 + i * 80}" y2="690" stroke="#2f4a48" stroke-width="4"/>'
                      f'<line x1="{540 + i * 80}" y1="860" x2="{620 + i * 80}" y2="990" stroke="#2f4a48" stroke-width="4"/>'
                      f'<line x1="{620 + i * 80}" y1="860" x2="{540 + i * 80}" y2="990" stroke="#2f4a48" stroke-width="4"/>' for i in range(11))
        )
        mid = '<rect x="-600" y="1300" width="3200" height="750" fill="#c7bfb2"/>'
        fg = '<rect x="460" y="1260" width="1080" height="18" fill="#4f4840" opacity="0.4"/>'
        return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}

    if archetype == "night_bedroom":
        far = (
            '<rect x="-600" y="0" width="3200" height="1300" fill="#232b42"/>'
            '<rect x="-600" y="1065" width="3200" height="235" fill="#1a2135"/>'
            '<rect x="1320" y="530" width="340" height="320" rx="6" fill="#141b2e" stroke="#454e6b" stroke-width="10"/>'
            '<circle cx="1555" cy="615" r="34" fill="#f7ecc4" opacity="0.86"/>'
            '<polygon points="1325,850 1655,850 1420,1300 980,1300" fill="#c7d8ff" opacity="0.08"/>'
        )
        mid = (
            '<rect x="-600" y="1300" width="3200" height="750" fill="#262c3e"/>'
            '<rect x="340" y="1020" width="760" height="280" rx="14" fill="#5c3e2b"/>'
            '<rect x="365" y="1140" width="710" height="120" rx="14" fill="#3a526e"/>'
            '<rect x="395" y="1095" width="190" height="62" rx="18" fill="#d9e0e8"/>'
        )
        fg = '<rect x="1160" y="1150" width="210" height="160" rx="8" fill="#4c3323"/>'
        return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}

    if archetype == "fish_bazaar":
        far = _outdoor_sky(c, tod) + (
            '<rect x="-120" y="740" width="460" height="560" fill="#cbbca4" stroke="#5a493c" stroke-width="4"/>'
            '<rect x="380" y="790" width="520" height="510" fill="#d5c6ae" stroke="#5a493c" stroke-width="4"/>'
            '<rect x="1160" y="760" width="480" height="540" fill="#c7b79f" stroke="#5a493c" stroke-width="4"/>'
            '<rect x="1660" y="810" width="440" height="490" fill="#d4c3aa" stroke="#5a493c" stroke-width="4"/>'
            '<polygon points="120,860 880,820 920,910 80,910" fill="#7c8f99" stroke="#3c4950" stroke-width="5"/>'
            '<polygon points="1080,830 1860,860 1900,920 1040,920" fill="#b85a3a" stroke="#5a2b1c" stroke-width="5"/>'
        )
        mid = (
            '<rect x="-600" y="1300" width="3200" height="750" fill="#c5b49b"/>'
            '<ellipse cx="640" cy="1340" rx="190" ry="22" fill="#9fb2ba" opacity="0.45"/>'
            '<ellipse cx="1420" cy="1355" rx="220" ry="24" fill="#9fb2ba" opacity="0.4"/>'
            '<rect x="260" y="890" width="24" height="410" fill="#6d4631"/>'
            '<rect x="1720" y="890" width="24" height="410" fill="#6d4631"/>'
            '<path d="M270,920 Q1000,980 1730,920" fill="none" stroke="#3d3530" stroke-width="4"/>'
            '<circle cx="620" cy="948" r="14" fill="#ffe28a"/><circle cx="1000" cy="960" r="14" fill="#ffe28a"/><circle cx="1380" cy="948" r="14" fill="#ffe28a"/>'
            '<ellipse cx="420" cy="1265" rx="76" ry="52" fill="#b8986b" stroke="#5a452c" stroke-width="4"/>'
            '<ellipse cx="520" cy="1272" rx="68" ry="46" fill="#c9a574" stroke="#5a452c" stroke-width="4"/>'
            '<ellipse cx="1540" cy="1270" rx="84" ry="44" fill="#8b6b4a" stroke="#4a3520" stroke-width="4"/>'
            '<ellipse cx="1540" cy="1256" rx="68" ry="18" fill="#8aa9b5"/>'
        )
        fg = (
            '<rect x="520" y="1145" width="960" height="220" rx="10" fill="#7d5236" stroke="#3e2718" stroke-width="6"/>'
            '<rect x="500" y="1132" width="1000" height="26" rx="8" fill="#9a6846" stroke="#3e2718" stroke-width="5"/>'
            '<ellipse cx="780" cy="1126" rx="125" ry="24" fill="#b7c3c9" stroke="#4a555c" stroke-width="4"/>'
            '<path d="M710,1122 Q765,1102 825,1122 Q765,1136 710,1122 Z" fill="#dce6eb" stroke="#5a6c75" stroke-width="3"/>'
            '<path d="M760,1128 Q810,1112 865,1128 Q810,1140 760,1128 Z" fill="#cfdce3" stroke="#5a6c75" stroke-width="3"/>'
            '<line x1="1260" y1="1030" x2="1260" y2="1132" stroke="#5a4832" stroke-width="6"/>'
            '<line x1="1210" y1="1055" x2="1310" y2="1055" stroke="#c79b42" stroke-width="5"/>'
            '<ellipse cx="1210" cy="1105" rx="34" ry="10" fill="#d8a84a" stroke="#5a4318" stroke-width="3"/>'
            '<ellipse cx="1310" cy="1105" rx="34" ry="10" fill="#d8a84a" stroke="#5a4318" stroke-width="3"/>'
        )
        return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}

    if archetype == "tailor_shop":
        far, mid = _indoor_shell(c, wall_tint="#eee4d2", window_x=1480, fan=True)
        mid += (
            '<rect x="240" y="560" width="540" height="520" rx="8" fill="#7a5136" stroke="#3f2819" stroke-width="5"/>'
            + "".join(
                f'<rect x="{264 + (i % 4) * 124}" y="{590 + (i // 4) * 120}" width="108" height="72" rx="10" '
                f'fill="{["#3b7a8c", "#c95a3a", "#d9a441", "#588157", "#7f4f6d", "#4a6fa5", "#c97b63", "#8a9a5b"][i % 8]}" stroke="#3a2c24" stroke-width="3"/>'
                for i in range(12)
            )
            + '<line x1="840" y1="620" x2="1380" y2="620" stroke="#4a403a" stroke-width="8"/>'
            + '<path d="M900,645 L970,645 L985,845 L885,845 Z" fill="#89b8d4" stroke="#3c4c57" stroke-width="4"/>'
            + '<path d="M1040,645 L1110,645 L1125,845 L1025,845 Z" fill="#f2e6cf" stroke="#5a4e3c" stroke-width="4"/>'
            + '<path d="M1180,645 L1250,645 L1265,845 L1165,845 Z" fill="#c96b53" stroke="#572c21" stroke-width="4"/>'
            + '<rect x="860" y="900" width="110" height="130" rx="6" fill="#fbf8f2" stroke="#4a403a" stroke-width="3"/>'
            + '<rect x="860" y="900" width="110" height="32" rx="4" fill="#c94a20"/>'
        )
        fg = (
            '<rect x="460" y="1135" width="1080" height="230" rx="8" fill="#8a5a3a" stroke="#3e2718" stroke-width="6"/>'
            '<rect x="440" y="1120" width="1120" height="26" rx="6" fill="#a8724d" stroke="#3e2718" stroke-width="5"/>'
            '<rect x="520" y="1090" width="150" height="30" rx="5" fill="#2c2a29"/>'
            '<path d="M645,1090 L645,1015 Q645,995 620,995 L540,995 L540,1045 L560,1045 L560,1020 L615,1020 L615,1090 Z" fill="#222022" stroke="#d8a54a" stroke-width="3"/>'
            '<path d="M1180,1122 Q1220,1165 1210,1240" fill="none" stroke="#f0c43c" stroke-width="12" stroke-linecap="round"/>'
        )
        return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}

    if archetype == "tea_stall":
        far = _outdoor_sky(c, tod) + (
            '<rect x="-100" y="760" width="600" height="540" fill="#d0c2ab" stroke="#5a4b3d" stroke-width="4"/>'
            '<rect x="1480" y="780" width="640" height="520" fill="#cbbca5" stroke="#5a4b3d" stroke-width="4"/>'
            '<rect x="420" y="680" width="1160" height="620" fill="#8ea3ad" stroke="#3b4950" stroke-width="6"/>'
            '<polygon points="340,680 1660,680 1720,760 280,760" fill="#b84a2b" stroke="#522114" stroke-width="6"/>'
        )
        mid = (
            f'<rect x="-600" y="1300" width="3200" height="750" fill="{c["floor"]}"/>'
            '<rect x="500" y="810" width="980" height="18" fill="#6b452d"/>'
            + "".join(f'<rect x="{540 + i * 115}" y="730" width="76" height="80" rx="14" fill="#f2e4c8" stroke="#4a392c" stroke-width="4"/>' for i in range(6))
            + '<path d="M1360,770 Q1390,820 1350,860 Q1410,840 1420,780 Z" fill="#e5bf3a" stroke="#6b5212" stroke-width="4"/>'
            + '<rect x="1320" y="1190" width="380" height="24" rx="5" fill="#7d5236" stroke="#3c2618" stroke-width="4"/>'
            + '<rect x="1360" y="1214" width="20" height="86" fill="#5e3c26"/><rect x="1640" y="1214" width="20" height="86" fill="#5e3c26"/>'
        )
        fg = (
            '<rect x="480" y="1140" width="920" height="225" rx="8" fill="#6f482f" stroke="#382214" stroke-width="6"/>'
            '<rect x="460" y="1124" width="960" height="26" rx="6" fill="#8f6041" stroke="#382214" stroke-width="5"/>'
            '<ellipse cx="620" cy="1094" rx="46" ry="34" fill="#c7953c" stroke="#4d3712" stroke-width="4"/>'
            '<path d="M620,1050 Q608,1022 624,995 M640,1054 Q652,1026 636,1000" fill="none" stroke="#ffffff" stroke-width="5" opacity="0.65"/>'
            '<rect x="1160" y="1080" width="36" height="44" rx="5" fill="#e6eff2" stroke="#4b5a61" stroke-width="3"/>'
            '<rect x="1212" y="1080" width="36" height="44" rx="5" fill="#e6eff2" stroke="#4b5a61" stroke-width="3"/>'
        )
        return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}

    if archetype == "coaching_classroom":
        far, mid = _indoor_shell(c, wall_tint="#edf1eb", window_x=1520, fan=True)
        mid += (
            '<rect x="460" y="560" width="960" height="390" rx="10" fill="#2c5947" stroke="#6d4631" stroke-width="18"/>'
            '<line x1="540" y1="650" x2="960" y2="650" stroke="#e9f2ec" stroke-width="6" opacity="0.55" stroke-dasharray="24 14"/>'
            '<line x1="540" y1="730" x2="1120" y2="730" stroke="#e9f2ec" stroke-width="5" opacity="0.4" stroke-dasharray="18 12"/>'
            '<circle cx="310" cy="640" r="56" fill="#fbf8f2" stroke="#4a403a" stroke-width="6"/>'
            '<line x1="310" y1="640" x2="310" y2="604" stroke="#2a2421" stroke-width="6" stroke-linecap="round"/>'
            '<line x1="310" y1="640" x2="340" y2="652" stroke="#c94a20" stroke-width="5" stroke-linecap="round"/>'
        )
        fg = (
            '<rect x="420" y="1145" width="1160" height="210" rx="8" fill="#8b5e3c" stroke="#3e2718" stroke-width="6"/>'
            '<rect x="400" y="1130" width="1200" height="24" rx="6" fill="#a8754d" stroke="#3e2718" stroke-width="5"/>'
            '<rect x="520" y="1102" width="120" height="28" rx="4" fill="#2f6690" stroke="#1e3d57" stroke-width="3"/>'
            '<rect x="530" y="1080" width="105" height="24" rx="4" fill="#c94a20" stroke="#5e210e" stroke-width="3"/>'
        )
        return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}

    if archetype == "corporate_office":
        far, mid = _indoor_shell(c, wall_tint="#e6eaee", floor_tint="#cfd5da", window_x=1360, fan=False)
        mid += (
            '<rect x="240" y="540" width="460" height="760" fill="#d3e3ec" opacity="0.45" stroke="#5d7280" stroke-width="8"/>'
            '<line x1="470" y1="540" x2="470" y2="1300" stroke="#5d7280" stroke-width="6"/>'
            '<rect x="760" y="580" width="520" height="310" rx="8" fill="#fbfcfd" stroke="#6f7c85" stroke-width="8"/>'
            '<polyline points="820,820 920,750 1010,780 1120,660 1220,630" fill="none" stroke="#2a7f62" stroke-width="8" stroke-linecap="round"/>'
            '<rect x="1690" y="1160" width="90" height="140" rx="10" fill="#b56547" stroke="#542e20" stroke-width="4"/>'
            '<ellipse cx="1735" cy="1110" rx="68" ry="86" fill="#3f7a5a" stroke="#234733" stroke-width="4"/>'
        )
        fg = (
            '<rect x="440" y="1140" width="1120" height="225" rx="8" fill="#7c563c" stroke="#3a2619" stroke-width="6"/>'
            '<rect x="420" y="1122" width="1160" height="26" rx="6" fill="#9a6d4e" stroke="#3a2619" stroke-width="5"/>'
            '<polygon points="620,1122 760,1122 740,1025 600,1025" fill="#464d56" stroke="#22262b" stroke-width="4"/>'
            '<rect x="1280" y="1096" width="130" height="26" rx="4" fill="#d9a441" stroke="#5a4318" stroke-width="3"/>'
        )
        return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}

    if archetype == "bank_counter":
        far, mid = _indoor_shell(c, wall_tint="#e5ebf0", floor_tint="#d9dfe4", window_x=1520, fan=False)
        mid += (
            '<rect x="380" y="520" width="1060" height="110" rx="10" fill="#1e4d6b" stroke="#122f42" stroke-width="5"/>'
            '<rect x="780" y="548" width="260" height="54" rx="8" fill="#0f2533"/>'
            '<circle cx="840" cy="575" r="10" fill="#ffd23f"/><circle cx="910" cy="575" r="10" fill="#52d681"/><circle cx="980" cy="575" r="10" fill="#ffd23f"/>'
            '<rect x="380" y="680" width="1060" height="440" fill="#cde0eb" opacity="0.28" stroke="#587080" stroke-width="6"/>'
        )
        fg = (
            '<rect x="380" y="1135" width="1240" height="230" rx="8" fill="#2c5364" stroke="#182f3a" stroke-width="6"/>'
            '<rect x="360" y="1118" width="1280" height="26" rx="6" fill="#e8e2d5" stroke="#4a443c" stroke-width="5"/>'
        )
        return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}

    if archetype == "pharmacy_clinic":
        far, mid = _indoor_shell(c, wall_tint="#edf5f3", floor_tint="#dce5e3", window_x=1540, fan=True)
        mid += (
            '<rect x="240" y="540" width="1140" height="560" rx="8" fill="#f7fbfa" stroke="#5d7a75" stroke-width="6"/>'
            + "".join(
                f'<line x1="260" y1="{650 + r * 110}" x2="1360" y2="{650 + r * 110}" stroke="#5d7a75" stroke-width="6"/>'
                + "".join(
                    f'<rect x="{285 + col * 118}" y="{592 + r * 110}" width="84" height="56" rx="6" '
                    f'fill="{["#4ea898", "#e07a5f", "#457b9d", "#e9c46a", "#81b29a"][(r + col) % 5]}" stroke="#334845" stroke-width="3"/>'
                    for col in range(9)
                )
                for r in range(4)
            )
            + '<circle cx="1520" cy="640" r="56" fill="#ffffff" stroke="#c94a20" stroke-width="6"/>'
            + '<rect x="1504" y="608" width="32" height="64" rx="4" fill="#c94a20"/>'
            + '<rect x="1488" y="624" width="64" height="32" rx="4" fill="#c94a20"/>'
        )
        fg = (
            '<rect x="440" y="1135" width="1120" height="225" rx="8" fill="#d9ece8" stroke="#3b5e57" stroke-width="6"/>'
            '<rect x="420" y="1120" width="1160" height="24" rx="6" fill="#ffffff" stroke="#3b5e57" stroke-width="5"/>'
        )
        return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}

    if archetype == "village_courtyard":
        far = _outdoor_sky(c, tod) + (
            '<path d="M-400,1150 Q300,1040 900,1120 T2400,1110 L2400,1300 L-400,1300 Z" fill="#89a86b"/>'
            '<circle cx="340" cy="960" r="140" fill="#4f7d57"/><circle cx="520" cy="990" r="115" fill="#5e8d62"/>'
            '<circle cx="1640" cy="940" r="150" fill="#497551"/><circle cx="1470" cy="1000" r="110" fill="#5b8a60"/>'
        )
        mid = (
            '<rect x="-600" y="1300" width="3200" height="750" fill="#cbb38e"/>'
            '<rect x="340" y="840" width="840" height="460" fill="#dfd2bc" stroke="#5a4938" stroke-width="5"/>'
            '<polygon points="260,840 1260,840 1160,720 360,720" fill="#8498a3" stroke="#3e4b52" stroke-width="6"/>'
            '<rect x="540" y="960" width="140" height="340" fill="#734c33" stroke="#3d2618" stroke-width="5"/>'
            '<rect x="860" y="960" width="150" height="140" fill="#6b4a36" stroke="#3d2618" stroke-width="5"/>'
        )
        fg = '<rect x="180" y="1210" width="1640" height="20" rx="5" fill="#7a5337" stroke="#3e2819" stroke-width="4"/>'
        return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}

    if archetype == "dhaka_street":
        far = _outdoor_sky(c, tod) + (
            '<rect x="40" y="640" width="360" height="660" fill="#d9c6b0" stroke="#5b4c3e" stroke-width="5"/>'
            '<rect x="430" y="540" width="420" height="760" fill="#c7d1d6" stroke="#4f5b61" stroke-width="5"/>'
            '<rect x="920" y="680" width="380" height="620" fill="#dfc4a8" stroke="#5b4c3e" stroke-width="5"/>'
            '<rect x="1360" y="590" width="460" height="710" fill="#cfd6c8" stroke="#4e5948" stroke-width="5"/>'
            + "".join(
                f'<rect x="{475 + (i % 4) * 86}" y="{600 + (i // 4) * 95}" width="52" height="58" rx="4" fill="{c["window"]}" stroke="#4f5b61" stroke-width="3"/>'
                for i in range(12)
            )
        )
        mid = (
            '<rect x="-600" y="1300" width="3200" height="750" fill="#9c9891"/>'
            '<rect x="-600" y="1300" width="3200" height="90" fill="#c7bfb2"/>'
            '<line x1="-400" y1="1390" x2="2400" y2="1390" stroke="#6b655d" stroke-width="6"/>'
            '<rect x="1610" y="760" width="16" height="540" fill="#4d5359"/>'
            '<path d="M1618,765 L1540,765" stroke="#4d5359" stroke-width="12" stroke-linecap="round"/>'
            '<circle cx="1540" cy="778" r="18" fill="#ffe499"/>'
            '<rect x="270" y="1020" width="34" height="280" fill="#6b4a36"/>'
            '<circle cx="288" cy="970" r="115" fill="#4f805e" stroke="#2c4a35" stroke-width="4"/>'
        )
        fg = '<rect x="140" y="1245" width="1720" height="16" rx="4" fill="#6f777d" opacity="0.75"/>'
        return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}

    if archetype in ("grocery_shop", "bookshop_library"):
        far, mid = _indoor_shell(c, wall_tint="#eee5d6", window_x=1520, fan=True)
        mid += (
            '<rect x="260" y="540" width="1140" height="580" rx="8" fill="#7c5236" stroke="#3c2618" stroke-width="6"/>'
            + "".join(
                f'<line x1="280" y1="{665 + r * 115}" x2="1380" y2="{665 + r * 115}" stroke="#3c2618" stroke-width="6"/>'
                + "".join(
                    f'<rect x="{300 + k * 96}" y="{595 + r * 115}" width="72" height="66" rx="6" '
                    f'fill="{["#c94a20", "#2f6690", "#d8a54a", "#4a7a66", "#8c4a62", "#6b705c"][(r + k) % 6]}" stroke="#2a2421" stroke-width="3"/>'
                    for k in range(11)
                )
                for r in range(4)
            )
        )
        fg = (
            '<rect x="440" y="1140" width="1120" height="225" rx="8" fill="#7a4f34" stroke="#3a2315" stroke-width="6"/>'
            '<rect x="420" y="1124" width="1160" height="26" rx="6" fill="#9a6847" stroke="#3a2315" stroke-width="5"/>'
        )
        return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}

    far, mid = _indoor_shell(c, wall_tint=c["wall"], floor_tint=c["floor"], window_x=1400, fan=True)
    mid += (
        '<rect x="420" y="610" width="240" height="180" rx="8" fill="#fbf8f2" stroke="#6d4631" stroke-width="10"/>'
        '<path d="M445,755 L515,675 L575,730 L615,695 L635,755 Z" fill="#5e8c6a"/>'
        '<circle cx="595" cy="660" r="20" fill="#e5b94c"/>'
        '<rect x="750" y="630" width="120" height="145" rx="6" fill="#fbf8f2" stroke="#4a403a" stroke-width="4"/>'
        '<rect x="750" y="630" width="120" height="34" rx="4" fill="#c94a20"/>'
        '<rect x="420" y="1100" width="520" height="200" rx="22" fill="#4f6d7a" stroke="#283940" stroke-width="5"/>'
        '<rect x="440" y="1185" width="480" height="75" rx="14" fill="#5e808f"/>'
    )
    fg = (
        '<rect x="480" y="1150" width="1040" height="215" rx="10" fill="#7d5338" stroke="#3d2718" stroke-width="6"/>'
        '<rect x="460" y="1136" width="1080" height="24" rx="6" fill="#9c6a49" stroke="#3d2718" stroke-width="5"/>'
    )
    return {"bg_far": far, "bg_mid": mid, "fg_occluder": fg}


def _try_gemini_image_backplate(prompt: str, out_png: Path, style_anchor_png: Path | None = None) -> bool:
    """v9 Native Gemini 3.1 Image Generation (optional, free-tier compatible, zero credit card when ASSET_IMAGE_GEN=1).
    Supports passing a style_anchor_png so reverse-angle or night variations match the exact master room."""
    if env("ASSET_IMAGE_GEN", "0") != "1":
        return False
    api_key = env("GEMINI_API_KEY")
    if not api_key:
        return False
    model = env("GEMINI_IMAGE_MODEL", "gemini-3.1-flash-image")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    parts: list[dict] = []
    if style_anchor_png and style_anchor_png.is_file():
        parts.append({"inlineData": {"mimeType": "image/png", "data": base64.b64encode(style_anchor_png.read_bytes()).decode("ascii")}})
        parts.append({"text": "Match the exact lineless editorial 2D paper-cut art direction, color palette, and architectural room of this reference image. " + prompt})
    else:
        parts.append({"text": prompt})
    payload = json.dumps({
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {"responseModalities": ["IMAGE"]},
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json", "x-goog-api-key": api_key}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for cand in data.get("candidates") or []:
            for part in (cand.get("content") or {}).get("parts") or []:
                inl = part.get("inlineData") or part.get("inline_data")
                if inl and inl.get("data"):
                    out_png.write_bytes(base64.b64decode(inl["data"]))
                    return True
        return False
    except Exception as e:
        warn(f"Asset Factory Gemini 3.1 image backplate skipped ({e}); using 100% free 3-layer vector set")
        return False


def resolve_storyboard_assets(storyboard: dict) -> dict:
    lib = ensure_library()
    used_bgs: dict[str, dict] = {}
    reused_count = 0
    created_count = 0

    for req in (storyboard.get("required_assets") or {}).get("backgrounds") or []:
        aid = str(req["asset_id"])
        entry = lib["backgrounds"].get(aid)
        bg_file = BG_DIR / f"{aid}.json"
        if entry and bg_file.is_file():
            bg_data = load_json(bg_file)
            reused_count += 1
        else:
            layers = build_layered_svg(req.get("archetype", "middle_class_home"), req.get("time", "day"), req)
            png_path = BG_DIR / f"{aid}.png"
            anchor_png = BG_DIR / f"{req.get('archetype', '')}_day.png"
            has_png = _try_gemini_image_backplate(req.get("generation_prompt", ""), png_path, style_anchor_png=anchor_png if anchor_png.is_file() and anchor_png != png_path else None)
            bg_data = {
                "asset_id": aid, "archetype": req.get("archetype", "middle_class_home"), "base_set": req.get("base_set", "living_room"),
                "category": req.get("category", "indoor"), "culture": req.get("culture", "modern"), "time": req.get("time", "day"),
                "story_context": req.get("story_context", ""), "generation_prompt": req.get("generation_prompt", ""),
                "anchor_points": req.get("anchor_points", {}), "layers": layers,
                "image_file": f"backgrounds/{aid}.png" if has_png else "", "created": time.strftime("%Y-%m-%d"),
            }
            save_json(bg_file, bg_data)
            lib["backgrounds"][aid] = {
                "asset_id": aid, "archetype": bg_data["archetype"], "culture": bg_data["culture"],
                "time": bg_data["time"], "file": f"backgrounds/{aid}.json", "image_file": bg_data["image_file"], "created": bg_data["created"],
            }
            created_count += 1
        used_bgs[aid] = {
            "archetype": bg_data["archetype"], "time": bg_data["time"],
            "anchor_points": bg_data.get("anchor_points", {}), "layers": bg_data["layers"],
            "image_uri": (BG_DIR / f"{aid}.png").resolve().as_uri() if bg_data.get("image_file") and (BG_DIR / f"{aid}.png").is_file() else "",
        }

    for preq in (storyboard.get("required_assets") or {}).get("props") or []:
        pid = str(preq["asset_id"])
        if pid not in lib["props"]:
            lib["props"][pid] = {
                "asset_id": pid, "layer": preq.get("layer", "back"), "usage": preq.get("usage", "scene"),
                "generation_prompt": preq.get("generation_prompt", ""), "created": time.strftime("%Y-%m-%d"),
            }

    save_json(MANIFEST_FILE, lib)
    log(f"Asset Factory: {len(used_bgs)} story backgrounds ready ({reused_count} reused from cache, {created_count} newly built & saved)")
    puppets_loaded: dict[str, dict] = {}
    if PUPPET_DIR.is_dir():
        for rmap in PUPPET_DIR.glob("*/rig_map.json"):
            try:
                rd = load_json(rmap)
                pid = str(rd.get("puppet_id") or rmap.parent.name)
                puppets_loaded[pid] = rd
            except Exception:
                pass
    return {"story_backgrounds": used_bgs, "puppets": puppets_loaded}
