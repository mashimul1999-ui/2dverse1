"""
The studio's memory - so every character keeps the same name, face, clothes and VOICE in every video,
and story series remember what happened in earlier episodes.

  memory/characters.json      every character ever used: id, name, other names, look, voice per language
  memory/series/<name>.json   one file per series: premise, main cast, episode summaries, cliffhangers

You can open and edit these files on GitHub (pencil icon) - e.g. change a character's voice or rename them.
After every video the studio updates them and saves them back to your repository automatically.
"""
from __future__ import annotations

import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, language_key, load_json, log, save_json, slugify  # noqa: E402

MEM = ROOT / "memory"
CHAR_FILE = MEM / "characters.json"
SERIES_DIR = MEM / "series"
HELP = ("The studio's character memory. Every character keeps its look and voice in every video. You may edit: "
        "name, aliases (other names / spellings), look (see docs/CHARACTERS_AND_MEMORY.md), voice_style, voice_effect, and "
        "voices (one voice per language, e.g. {\"bangla_gemini\": \"Achird\", \"bangla\": \"bn-BD-PradeepNeural\"} - '_gemini' = the Gemini voice, "
        "without it = the Microsoft backup voice; Gemini voices: see docs/CHARACTERS_AND_MEMORY.md). "
        "Set \"locked\": true to stop the studio from changing a character.")


# placeholder names never become remembered characters (an old offline run saved "Hero" and "Friend")
GENERIC = {"hero", "friend", "man", "woman", "boy", "girl", "person", "character", "narrator", "someone", "guy", "lady", "protagonist",
           "c1", "c2", "c3", "c4", "speaker", "voice", "main"}

WARDROBE = ("costume", "top", "top_color", "trim_color", "pants_color", "headwear", "headwear_color", "cape", "aura", "accessory", "crest_color")


def norm(s: str) -> str:
    return re.sub(r"[\s_\-.'’]+", " ", str(s or "").strip().lower())


# ---------------------------------------------------------------------------
# Characters
# ---------------------------------------------------------------------------
def load_characters() -> dict:
    data = load_json(CHAR_FILE, {}) or {"_help": HELP, "characters": []}
    data.setdefault("characters", [])
    data["characters"] = [c for c in data["characters"] if norm(c.get("name")) not in GENERIC or c.get("locked")]
    data["_help"] = HELP
    return data


def find(data: dict, key: str) -> dict | None:
    k = norm(key)
    if not k or k in GENERIC:
        return None
    for c in data["characters"]:
        if k == norm(c.get("id")) or k == norm(c.get("name")) or k in [norm(a) for a in c.get("aliases", [])]:
            return c
    return None


def describe(c: dict) -> str:
    L = c.get("look") or {}
    if L.get("species") and L["species"] not in ("human",):
        what = L["species"] + (f" ({L.get('color')})" if L.get("color") else "")
    else:
        bits = [L.get("age_group", ""), L.get("gender", ""), f"{L.get('skin', '')} skin" if L.get("skin") else "",
                f"{L.get('hair_color', '')} {L.get('hair', '')} hair".strip() if L.get("hair") else "",
                f"{L.get('beard')} beard" if L.get("beard") not in (None, "none") else "",
                f"{L.get('top_color', '')} {L.get('costume') or L.get('top', '')}".strip(),
                L.get("headwear") if L.get("headwear") not in (None, "none") else "", "glasses" if L.get("glasses") else ""]
        what = ", ".join(b for b in bits if b)
    return what


def known_cast_text(data: dict, series: dict | None = None, limit: int = 40) -> str:
    chars = data["characters"]
    if not chars:
        return ""
    main = set((series or {}).get("main_cast", []))
    chars = sorted(chars, key=lambda c: (c["id"] not in main, -int(c.get("appearances", 0))))[:limit]
    lines = []
    for c in chars:
        al = f" (also called: {', '.join(c.get('aliases', [])[:4])})" if c.get("aliases") else ""
        tag = " [MAIN CAST of this series]" if c["id"] in main else ""
        lines.append(f'- id "{c["id"]}": {c["name"]}{al}{tag} - {describe(c)}' + (f". Role: {c['role']}" if c.get("role") else ""))
    return ("KNOWN CHARACTERS from earlier videos (the studio remembers their look and voice). If one of them appears, use "
            "EXACTLY this id and name and do not describe a new look for them:\n" + "\n".join(lines))


def apply_memory(cast: list[dict], data: dict, language: str) -> list[str]:
    """Known characters get their remembered id, look and voice back. Returns notes for the log."""
    notes = []
    lk = language_key(language)
    for c in cast:
        m = find(data, c["id"]) or find(data, c["name"])
        if not m:
            continue
        old_id = c["id"]
        c["id"] = m["id"]
        c["name"] = m["name"] if m.get("locked") or not c.get("name") else c["name"]
        if m.get("look"):
            # identity (face, skin, hair, body, species) always comes from memory; clothes too, unless this
            # story deliberately dresses them differently (a costume / preset was given for this video)
            keep = {k: v for k, v in (c.get("look") or {}).items() if k in WARDROBE} if c.get("_wardrobe_given") else {}
            c["look"] = dict(m["look"], **keep)
            if m.get("puppet_id") and not c["look"].get("puppet_id"):
                c["look"]["puppet_id"] = m["puppet_id"]
        for k in ("gender", "age_group", "voice_style", "voice_effect", "role", "drama_persona", "wardrobe_variants"):
            if m.get(k):
                c[k] = m[k]
        v = (m.get("voices") or {}).get(lk)
        if v:
            c["voice"] = v
            c["_voice_locked"] = True
        vg = (m.get("voices") or {}).get(lk + "_gemini")
        if vg:
            c["voice_gemini"] = vg
        c["_remembered"] = True
        c["_renamed_from"] = old_id if old_id != m["id"] else ""
        notes.append(f"Memory: {c['name']} looks and sounds the same as before" + (f" (voice {v})" if v else ""))
    return notes


def remember(manifest: dict) -> list[str]:
    """Save every character of this video (look + the voice they got in this language)."""
    data = load_characters()
    lk = language_key(manifest["settings"]["language"])
    voices = manifest.get("voices", {})
    series = manifest.get("series", {}).get("slug", "")
    today = time.strftime("%Y-%m-%d")
    added = []
    if manifest.get("offline"):
        log("Memory: offline-planner characters are not saved")
        save_json(CHAR_FILE, data)
        return []
    for c in manifest.get("cast", []):
        if norm(c.get("name")) in GENERIC:
            continue
        m = find(data, c["id"]) or find(data, c["name"])
        if m and m.get("locked"):
            if voices.get(c["id"]) and lk not in m.setdefault("voices", {}) and not str(voices[c["id"]]).startswith("gemini:"):
                m["voices"][lk] = voices[c["id"]]
            if (manifest.get("voices_gemini") or {}).get(c["id"]) and lk + "_gemini" not in m["voices"]:
                m["voices"][lk + "_gemini"] = manifest["voices_gemini"][c["id"]]
            continue
        if not m:
            cid = slugify(c["id"] or c["name"], 30).replace("-", "_") or f"c{len(data['characters']) + 1}"
            while any(x["id"] == cid for x in data["characters"]):
                cid += "_2"
            m = {"id": cid, "name": c["name"], "aliases": [], "look": {}, "voices": {}, "appearances": 0, "first_seen": today, "series": []}
            data["characters"].append(m)
            added.append(c["name"])
        if c["name"] and norm(c["name"]) != norm(m["name"]) and c["name"] not in m["aliases"]:
            m["aliases"].append(c["name"])
        if c["id"] != m["id"] and c["id"] not in m["aliases"]:
            m["aliases"].append(c["id"])
        m["look"] = c.get("look") or m.get("look", {})
        for k in ("gender", "age_group", "voice_style", "voice_effect", "role"):
            if c.get(k):
                m[k] = c[k]
        if voices.get(c["id"]) and not str(voices[c["id"]]).startswith("gemini:"):
            m.setdefault("voices", {})[lk] = voices[c["id"]]
        if (manifest.get("voices_gemini") or {}).get(c["id"]):
            m.setdefault("voices", {})[lk + "_gemini"] = manifest["voices_gemini"][c["id"]]
        m["appearances"] = int(m.get("appearances", 0)) + 1
        m["last_seen"] = today
        if series and series not in m.setdefault("series", []):
            m["series"].append(series)
    save_json(CHAR_FILE, data)
    if added:
        log(f"Memory: new characters saved - {', '.join(added)}")
    return added


# ---------------------------------------------------------------------------
# Series
# ---------------------------------------------------------------------------
def load_series(name: str) -> dict:
    slug = slugify(name, 40) or "series"
    path = SERIES_DIR / f"{slug}.json"
    s = load_json(path, {}) or {"name": name.strip(), "slug": slug, "premise": "", "main_cast": [], "home_sets": [],
                                  "palette": "", "music_mood": "", "running_jokes": [], "episodes": []}
    s["slug"] = slug
    return s


def series_context(s: dict) -> str:
    n = len(s.get("episodes", [])) + 1
    if n == 1:
        return (f"SERIES: this is EPISODE 1 of a new series called '{s['name']}'. Establish the main characters, their home "
                "place and the tone; end with a hook for episode 2. Also return a one-paragraph 'series_premise'.")
    eps = s["episodes"][-6:]
    hist = "\n".join(f"  Ep {e['number']}: {e['title']} - {e.get('summary', '')}" + (f" (ended on: {e['cliffhanger']})" if e.get("cliffhanger") else "")
                     for e in eps)
    return (f"SERIES: this is EPISODE {n} of '{s['name']}'.\nPremise: {s.get('premise', '')}\n"
            f"Main cast ids: {', '.join(s.get('main_cast', []))}. Home sets: {', '.join(s.get('home_sets', []))}.\n"
            f"Running jokes / recurring things: {'; '.join(s.get('running_jokes', [])) or '-'}\n"
            f"Story so far:\n{hist}\n"
            "Continue from where the last episode ended (answer its cliffhanger), keep characters consistent, start with a "
            "1-2 beat 'previously' recap, end with a new cliffhanger or teaser.")


def record_episode(s: dict, manifest: dict) -> dict:
    n = len(s.get("episodes", [])) + 1
    cast_ids = [c["id"] for c in manifest.get("cast", [])]
    s.setdefault("episodes", []).append({"number": n, "title": manifest.get("title", ""), "summary": manifest.get("episode_summary", ""),
                                         "cliffhanger": manifest.get("cliffhanger", ""), "date": time.strftime("%Y-%m-%d"),
                                         "characters": cast_ids, "run_id": manifest.get("run_id", "")})
    if manifest.get("series_premise") and not s.get("premise"):
        s["premise"] = manifest["series_premise"]
    if not s.get("main_cast"):
        s["main_cast"] = cast_ids[:4]
    sets = [b["flat"]["set"]["name"] for b in manifest.get("scenes", []) if b.get("flat", {}).get("actors")]
    for st in sets:
        if st not in s.setdefault("home_sets", []) and len(s["home_sets"]) < 6:
            s["home_sets"].append(st)
    for j in manifest.get("running_jokes", []) or []:
        if j not in s.setdefault("running_jokes", []):
            s["running_jokes"].append(j)
    s["palette"] = s.get("palette") or manifest.get("palette", "")
    s["music_mood"] = s.get("music_mood") or manifest.get("music_mood", "")
    save_json(SERIES_DIR / f"{s['slug']}.json", s)
    log(f"Series memory: '{s['name']}' now has {n} episode(s)")
    return s
