"""
STEP 1 - The director: turns your idea (or your own script, or a finished plan from any AI chat) into a list of
short beats the engine can draw.

Three ways in:
  1. Just a topic        -> the AI director writes and plans everything.
  2. Your own script     -> kept word for word / polished / rewritten, then the AI plans the pictures.
  3. A finished plan     -> a JSON plan made with the prompt kit (prompts/) in ChatGPT, Gemini, Claude ...
                            is checked, repaired where needed and used exactly as written.
Everything is checked against what the engine can draw, characters are matched with the memory (same look, same
voice as last time) and series episodes continue the story so far.
"""
from __future__ import annotations

import difflib
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog as C  # noqa: E402
import items as ITEMS  # noqa: E402
import memory  # noqa: E402
import screenwriter  # noqa: E402
import script_validator  # noqa: E402
import storyboarder  # noqa: E402
import asset_factory  # noqa: E402
from resolver import GENERIC_NAMES, Resolver  # noqa: E402
from common import BUILD, BUNDLE, ROOT, env, load_config, load_json, log, save_json, warn  # noqa: E402

TEMPLATES = C.TEMPLATES
RES: Resolver = Resolver()  # the asset intelligence (replaced in main() with one that knows the era and the AI writer)
VIEWS = ["front", "three_quarter", "side", "back"]


def known(cat: str, v, opts, default):
    """An engine name, or a thing the asset intelligence can draw (designed if needed)."""
    if v in (None, "", "none"):
        return default
    if v in opts:
        return v
    return RES.thing(cat, v) or pick(v, opts, default)
SCRIPT_DIR = ROOT / "scripts"


# ---------------------------------------------------------------------------
# Settings from the form
# ---------------------------------------------------------------------------
def parse_settings() -> dict:
    cfg = load_config()
    try:
        dur = max(15, min(900, int(re.sub(r"[^0-9]", "", env("DURATION_SECONDS", "60")) or 60)))
    except ValueError:
        dur = 60
    vt = env("VIDEO_TYPE", "story").lower()
    # v6: 5 kinds of video (old names still work)
    order = [("series", ["series", "episode"]), ("lesson", ["lesson", "book", "law", "motivat", "inspir", "habit"]),
             ("history", ["history", "historical", "biograph", "life of", "myth", "legend", "empire", "war"]),
             ("explainer", ["explain", "educat", "fact", "list", "top ", "science", "documentary", "nature", "news", "current", "how "]),
             ("kids", ["kid", "child", "fable", "moral", "animal"]),
             ("story", ["story", "drama", "comedy", "funny", "skit", "sci", "space", "fantasy", "magic", "myster", "spooky"])]
    vtype = next((k for k, ws in order if any(w in vt for w in ws)), "story")
    series = env("SERIES_NAME").strip()
    if series and vtype not in ("series",):
        vtype = vtype if vtype != "story" else "series"
    return {
        "topic": env("STORY_TOPIC", "A curious kid discovers that the old tea seller is a retired time traveller"),
        "video_type": vtype,
        "duration_seconds": dur,
        "format": C.pick_key(env("VIDEO_FORMAT"), {"shorts": ["9:16", "vertical", "short", "reel", "tiktok"]}, "landscape"),
        "language": env("LANGUAGE", cfg.get("default_language", "English")),
        "script_source": C.pick_key(env("SCRIPT_SOURCE"), {"file": ["file", "my_script"], "box": ["box", "below", "paste"]}, "ai"),
        "script_mode": C.pick_key(env("SCRIPT_MODE"), {"plan": ["plan", "finished", "as it is", "json"], "exact": ["exact", "keep my"],
                                                       "rewrite": ["rewrite", "fully"]}, "polish"),
        "series": series,
        "subtitles": C.pick_key(env("SUBTITLES"), {"none": ["none", "no "]}, "file"),
        "youtube": C.pick_key(env("YOUTUBE_UPLOAD"), {"private": ["private"], "unlisted": ["unlisted"], "public": ["public"]}, "off"),
        "music_source": C.pick_key(env("MUSIC_SOURCE"), {"folder": ["folder", "my music"], "none": ["none", "no music"]}, "builtin"),
        "extra_instructions": env("EXTRA_INSTRUCTIONS", ""),
    }


# ---------------------------------------------------------------------------
# Your own script / plan
# ---------------------------------------------------------------------------
def custom_script(s: dict) -> str:
    """The creator's script or plan: from the form box, scripts/my_script.json or scripts/my_script.txt."""
    if s["script_source"] == "file" or (s["script_source"] == "box" and env("CUSTOM_SCRIPT").strip().lower() in ("file", "my_script")):
        for name in ("my_script.json", "my_script.txt", "my_script.md"):
            p = SCRIPT_DIR / name
            if p.is_file():
                text = p.read_text(encoding="utf-8")
                if name.endswith(".json") and text.strip():
                    return text.strip()
                text = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("#"))
                if text.strip():
                    return text.strip()
        warn("You chose 'my script file' but scripts/my_script.json / my_script.txt is empty or missing - the AI writes the script")
        return ""
    if s["script_source"] == "box":
        text = env("CUSTOM_SCRIPT").strip()
        return text if text.startswith("{") else re.sub(r"\s+[|/]\s+", "\n", text)
    return ""


def parse_plan(text: str) -> dict | None:
    """A JSON plan pasted from any AI chat (tolerates ``` fences and text around it)."""
    t = text.strip()
    t = re.sub(r"^```(?:json)?|```$", "", t, flags=re.M).strip()
    a, b = t.find("{"), t.rfind("}")
    if a < 0 or b <= a:
        return None
    try:
        d = json.loads(t[a:b + 1])
    except json.JSONDecodeError:
        try:
            d = json.loads(re.sub(r",\s*([}\]])", r"\1", t[a:b + 1]))  # trailing commas
        except json.JSONDecodeError:
            return None
    return d if isinstance(d, dict) and d.get("beats") else None


NARRATOR_WORDS = {"narrator", "narration", "voice", "voiceover", "voice over", "vo", "নেপথ্য", "কথক", "বর্ণনা", "সূত্রধর"}

SPEAKER_RE = re.compile(r"^\s*([^\s:\[\]][^:\[\]]{0,30}?)\s*[:：]\s*(.+)$")
SENT_RE = re.compile(r"(?<=[.!?।？！…])\s+")


def split_script(text: str, max_words: int = 14) -> list[dict]:
    """Split a script into short beats WITHOUT changing a single word.
    Understands 'Name: line' for dialogue and '[scene notes]' for visual hints."""
    beats, hint = [], ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = re.match(r"\[([^\]]+)\]\s*(.*)$", line)
        if m:  # [scene notes] on their own line or in front of a line
            hint = m.group(1).strip()
            line = m.group(2).strip()
            if not line:
                continue
        speaker = ""
        sm = SPEAKER_RE.match(line)
        if sm and len(sm.group(1).split()) <= 3 and not re.search(r"\d{1,2}:\d{2}", line[:8]):
            speaker, line = sm.group(1).strip(), sm.group(2).strip()
        for sent in [x for x in SENT_RE.split(line) if x.strip()]:
            words = sent.split()
            chunks = [sent]
            if len(words) > max_words:  # long sentence -> split at commas/dashes, else every ~max_words words
                parts = [p for p in re.split(r"(?<=[,;:—–])\s+", sent) if p.strip()]
                chunks, cur = [], ""
                for p in parts:
                    if cur and len((cur + " " + p).split()) > max_words:
                        chunks.append(cur)
                        cur = p
                    else:
                        cur = (cur + " " + p).strip()
                if cur:
                    chunks.append(cur)
                final = []
                for c in chunks:
                    w = c.split()
                    while len(w) > max_words + 4:
                        final.append(" ".join(w[:max_words]))
                        w = w[max_words:]
                    final.append(" ".join(w))
                chunks = final
            for c in chunks:
                if beats and len(c.split()) <= 2 and beats[-1]["speaker"] == speaker and len(beats[-1]["line"].split()) < max_words:
                    beats[-1]["line"] += " " + c  # glue tiny fragments to the previous beat
                else:
                    beats.append({"line": c.strip(), "speaker": speaker, "hint": hint})
                hint = ""
    return beats




def graphic_data(g: dict, lang: str, channel: str) -> dict:
    t = pick(g.get("template"), list(TEMPLATES), "big_text")
    items = [str(x) for x in (g.get("items") or []) if str(x).strip()]
    d: dict = {"template": t, "lang": "bn" if lang.lower().startswith(("bangla", "bengali")) else ""}
    if t == "clock":
        d.update(label=g.get("label") or g.get("title") or "", to_min=max(5, min(55, int(g.get("minutes") or 40))))
    elif t == "checklist":
        st = list(g.get("states") or [])
        d.update(title=g.get("title", ""), items=[{"label": x, "state": st[i] if i < len(st) else "ok"} for i, x in enumerate(items[:6])],
                 button=g.get("label", ""))
    elif t == "scale":
        d.update(left={"label": g.get("left_label", ""), "icon": g.get("left_icon") or "star"},
                 right={"label": g.get("right_label", ""), "icons": [g.get("right_icon") or "clock"] * 3},
                 tilt=g.get("tilt") or "right")
    elif t == "phone_chat":
        msgs = [m for m in (g.get("messages") or []) if isinstance(m, dict) and m.get("text")][:5]
        if msgs:
            msgs[-1] = dict(msgs[-1], highlight=True)
        d.update(title=g.get("title", ""), subtitle=g.get("subtitle", ""), messages=msgs)
    elif t == "card":
        d.update(title=g.get("title", ""), lines=items[:3], chip=g.get("label", ""))
    elif t == "note":
        d.update(title=g.get("title", ""), lines=items[:5])
    elif t == "bricks":
        d.update(labels=items[:9], top=g.get("label", ""))
    elif t == "compare":
        d.update(question=g.get("question", ""), wrong=g.get("wrong", ""), right=g.get("right", ""),
                 connector=g.get("connector", "×"), footer=g.get("footer", ""))
    elif t == "rating":
        d.update(icon=g.get("icon") or "star", label=g.get("label") or g.get("title", ""),
                 stars=int(float(g.get("number") or 5)) if re.fullmatch(r"[\d.]+", str(g.get("number") or "5")) else 5,
                 chip=g.get("subtitle", ""))
    elif t == "chips":
        d.update(title=g.get("title", ""), icons=g.get("icons") or ["food", "food", "food"], items=items[:4])
    elif t == "counter":
        num = g.get("number") or (g.get("values") or [0])[0]
        num = re.sub(r"[^\d.]", "", str(num))
        d.update(to=float(num or 0), label=g.get("label") or g.get("title", ""), prefix=g.get("prefix", ""), suffix=g.get("suffix", ""))
    elif t == "bars":
        d.update(title=g.get("title", ""), labels=items[:5] or g.get("labels", [])[:5], values=(g.get("values") or [])[:5])
    elif t in ("steps", "list"):
        d.update(title=g.get("title", ""), items=items[:6])
    elif t == "timeline":
        labels = g.get("labels") or []
        d.update(title=g.get("title", ""), items=[{"year": labels[i] if i < len(labels) else "", "text": x} for i, x in enumerate(items[:6])])
    elif t == "icon_big":
        d.update(icon=g.get("icon") or "idea", label=g.get("label", ""), title=g.get("title", ""))
    elif t == "icon_row":
        d.update(icons=(g.get("icons") or ["star"])[:5], labels=items[:5])
    elif t == "vs":
        d.update(left={"title": g.get("left_label", ""), "icon": g.get("left_icon") or "check", "points": items[0::2][:3]},
                 right={"title": g.get("right_label", ""), "icon": g.get("right_icon") or "cross", "points": items[1::2][:3]})
    elif t == "quote":
        d.update(text=g.get("text") or g.get("title", ""), author=g.get("subtitle", ""))
    elif t == "title_card":
        d.update(kicker=g.get("kicker", ""), title=g.get("title", ""), number=g.get("number", ""),
                 subtitle=g.get("subtitle", ""), lead=g.get("label", ""), icon=g.get("icon") or "target")
    elif t == "lesson_card":
        d.update(text=g.get("text") or g.get("title", ""), sub=g.get("subtitle", ""),
                 cta=g.get("label") or (f"Follow {channel}" if channel else ""), cta_highlight=[channel] if channel else [])
    elif t == "map":
        d.update(title=g.get("title", ""), year=int(g.get("year") or 1900), highlights=items[:6])
    else:  # big_text
        d.update(text=g.get("text") or g.get("title", ""), sub=g.get("subtitle", ""))
    return d



# ---------------------------------------------------------------------------
# Gemini structured-output schema (built from the catalogue)
# ---------------------------------------------------------------------------
S_, I_, N_, B_ = {"type": "STRING"}, {"type": "INTEGER"}, {"type": "NUMBER"}, {"type": "BOOLEAN"}


def enum(v):
    return {"type": "STRING", "enum": [x for x in v]}


def arr(x):
    return {"type": "ARRAY", "items": x}


def obj(p, req=None):
    return {"type": "OBJECT", "properties": p, "required": req if req is not None else list(p)}


LOOK_S = obj({"species": enum(C.LOOK["species"]), "skin": S_, "hair": S_, "hair_color": S_, "beard": S_, "glasses": B_,
              "costume": enum(C.COSTUMES), "top_color": S_, "trim_color": S_, "pants_color": S_, "headwear": enum(C.HEADWEAR),
              "headwear_color": S_, "cape": S_, "aura": S_, "accessory": S_, "build": S_, "head": S_, "color": S_, "size": N_, "height": N_,
              "top_pattern": S_, "pattern_color": S_}, [])
CAST_S = obj({"id": S_, "name": S_, "gender": enum(["male", "female"]), "age_group": enum(["child", "teen", "adult", "elder"]), "role": S_,
              "voice_style": S_, "preset": S_, "look": LOOK_S}, ["id", "name", "gender", "age_group"])
ACTOR_S = obj({"id": S_, "slot": enum(C.SLOTS), "pose": enum(C.POSES), "expression": enum(C.EXPRESSIONS), "action": S_, "hold": S_, "facing": S_,
               "hold2": S_, "emote": S_, "walk_to": S_, "ride": S_}, ["id", "slot", "pose", "expression", "action"])
GRAPHIC_S = obj({"template": enum(list(TEMPLATES)), "title": S_, "label": S_, "text": S_, "subtitle": S_, "kicker": S_, "number": S_,
                 "items": arr(S_), "states": arr(S_), "values": arr(N_), "labels": arr(S_), "icons": arr(S_), "icon": S_,
                 "left_label": S_, "right_label": S_, "left_icon": S_, "right_icon": S_, "tilt": S_, "minutes": I_, "year": I_,
                 "messages": arr(obj({"name": S_, "text": S_})), "question": S_, "wrong": S_, "right": S_, "connector": S_,
                 "footer": S_, "prefix": S_, "suffix": S_}, ["template"])
BEAT_P = {"part": S_, "speaker": S_, "line": S_, "emotion": enum(C.EMOTIONS), "acting": S_, "shows": S_, "place": S_, "caption": S_, "highlight": arr(S_),
          "visual": enum(["scene", "graphic"]), "set": enum(C.SETS), "sign": S_, "tag": S_, "flashback": B_, "time": S_, "weather": S_,
          "actors": arr(ACTOR_S), "crowd": obj({"preset": S_, "count": I_, "action": S_, "hold": S_, "hold2": S_}, []),
          "props": arr(obj({"kind": S_, "on": S_, "slot": S_, "appear": B_}, ["kind"])),
          "camera": obj({"shot": enum(C.SHOTS), "focus": S_, "move": enum(C.MOVES)}, ["shot", "move"]),
          "headline": S_, "headline_icons": arr(S_), "bubble_by": S_, "bubble_text": S_, "bubble_icons": arr(S_),
          "graphic": GRAPHIC_S, "stamp": S_, "sfx": arr(S_)}
TOP_P = {"title": S_, "description": S_, "tags": arr(S_), "hashtags": arr(S_), "thumbnail_text": S_, "music_mood": enum(C.MUSIC_MOODS),
         "palette": enum(C.PALETTES), "era": S_, "episode_summary": S_, "cliffhanger": S_, "series_premise": S_, "running_jokes": arr(S_),
         "cast": arr(CAST_S)}
SCRIPT_SCHEMA = obj(dict(TOP_P, beats=arr(obj(BEAT_P, ["speaker", "line", "emotion", "visual", "set", "camera"]))), ["title", "description", "cast", "beats"])
VISUALS_SCHEMA = obj(dict(TOP_P, beats=arr(obj(dict(BEAT_P, index=I_), ["index", "speaker", "emotion", "visual", "set", "camera"]))), ["title", "cast", "beats"])

NARRATED = {"history", "biography", "documentary", "news", "facts", "explainer", "mythology", "lesson"}


def research(s: dict, writer) -> tuple[str, list[str]]:
    if s["video_type"] not in NARRATED:
        return "", []
    try:
        from research import fact_pack
        text, sources = fact_pack(s["topic"])
    except Exception as e:
        warn(f"Research skipped ({e})")
        return "", []
    log(f"Research: {len(text)} characters from {len(sources)} Wikipedia article(s)")
    if writer.key and text:
        sheet = writer.ask("You are a meticulous fact-checker. Write a compact FACT SHEET (max 350 words) for a short video: key dates, "
                           "places, names, numbers, what people wore and used in that era, and 8-12 surprising but TRUE facts. Only "
                           "include facts you are sure of.", f"Topic: {s['topic']}\n\nReference:\n{text[:9000]}", None, search=True, quick=True)
        if isinstance(sheet, str) and len(sheet) > 200:
            return sheet + "\n\nSOURCE EXCERPTS:\n" + text[:4000], sources
    return text, sources


# ---------------------------------------------------------------------------
# Era detection + offline planner (works with no AI at all)
# ---------------------------------------------------------------------------
ERA_WORDS = [("bengal_nawabs", ["plassey", "siraj", "mir jafar", "robert clive", "east india company", "পলাশী", "সিরাজ", "মীর জাফর", "নবাব"]),
             ("napoleonic", ["napoleon", "bonaparte", "waterloo", "নেপোলিয়ন"]),
             ("baroque_france", ["louis xiv", "louis xv", "louis xvi", "versailles", "sun king", "richelieu", "talleyrand", "fouche", "fouché", "marie antoinette",
                                 "french court", "ninon de", "madame de pompadour", "লুই"]),
             ("renaissance_italy", ["medici", "borgia", "machiavelli", "michelangelo", "galileo", "florence", "renaissance", "da vinci", "leonardo", "venice",
                                    "castruccio", "aretino", "মেডিচি", "মাকিয়াভেলি"]),
             ("tudor_england", ["henry viii", "elizabeth i", "queen elizabeth", "tudor", "anne boleyn"]),
             ("ottoman_empire", ["ottoman", "sultan", "suleiman", "istanbul", "constantinople", "অটোমান"]),
             ("mongol_empire", ["genghis", "mongol", "kublai", "চেঙ্গিস", "মঙ্গোল"]),
             ("persian_empire", ["persia", "xerxes", "darius", "cyrus the", "পারস্য"]),
             ("russian_empire", ["tsar", "czar", "ivan the terrible", "catherine the great", "peter the great", "rasputin", "জার "]),
             ("roaring_twenties", ["1920s", "count lustig", "victor lustig", "yellow kid", "al capone", "gangster", "prohibition", "p.t. barnum", "barnum", "houdini"]),
             ("imperial_china", ["sun tzu", "art of war", "ming dynasty", "qing", "song dynasty", "forbidden city", "chinese emperor", "সান জু"]),
             ("ancient_rome", ["roman", "rome", "caesar", "gladiator", "legion", "colosseum", "augustus", "coriolanus", "রোম"]),
             ("ancient_egypt", ["egypt", "pharaoh", "pyramid", "cleopatra", "nile", "মিশর"]),
             ("mythology_greek", ["zeus", "olymp", "poseidon", "athena", "hercules", "greek god", "greek myth"]),
             ("ancient_greece", ["greek", "greece", "sparta", "athens", "socrates", "plato", "alexander"]),
             ("mythology_norse", ["thor", "odin", "loki", "norse"]), ("viking", ["viking"]),
             ("samurai_japan", ["samurai", "ninja", "shogun"]), ("ancient_china", ["china", "chinese", "dynasty", "great wall"]),
             ("mughal", ["mughal", "akbar", "shah jahan", "taj mahal", "babur", "aurangzeb", "মুঘল"]),
             ("colonial_bengal", ["nawab", "1857", "sepoy", "british raj", "ব্রিটিশ"]), ("liberation_1971", ["1971", "liberation war", "মুক্তিযুদ্ধ"]),
             ("world_war", ["world war", "ww1", "ww2", "hitler", "trench", "নাৎসি"]), ("medieval", ["medieval", "knight", "castle", "king arthur", "crusade"]),
             ("age_of_sail", ["pirate", "columbus", "explorer", "treasure"]), ("wild_west", ["cowboy", "wild west", "sheriff"]),
             ("victorian", ["victorian", "sherlock", "industrial revolution", "london 18"]), ("prehistoric", ["dinosaur", "stone age", "caveman", "ice age"]),
             ("space_age", ["space", "mars", "moon landing", "alien", "galaxy", "astronaut", "planet"]), ("near_future", ["robot", "ai ", "future", "cyber"]),
             ("fantasy", ["dragon", "wizard", "magic", "fairy", "elf"]), ("islamic_golden_age", ["baghdad", "golden age", "ibn ", "al-khwarizmi"])]


def detect_era(text: str) -> str:
    t = (text or "").lower()
    for era, words in ERA_WORDS:
        if any(w in t for w in words):
            return era
    return "modern"


# ---------------------------------------------------------------------------
# Cleaning looks
# ---------------------------------------------------------------------------
def pick(v, options, default):
    v = str(v if v is not None else "").strip().lower().replace(" ", "_").replace("-", "_")
    return v if v in options else default


def color(v, default=""):
    v = str(v or "").strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", v):
        return v
    return pick(v, C.LOOK["colors"], default)


WARDROBE_KEYS = ("costume", "top", "top_color", "trim_color", "pants_color", "headwear", "headwear_color", "cape", "aura", "accessory", "crest_color")


def clean_look(look: dict, gender: str, age_group: str, seed: int) -> dict:
    L = dict(look or {})
    sp = pick(L.get("species"), C.LOOK["species"], "human")
    if sp in C.ANIMALS:
        out = {"species": sp}
        if color(L.get("color")):
            out["color"] = color(L.get("color"))
        try:
            out["size"] = max(0.4, min(2.5, float(L.get("size") or 1)))
        except (TypeError, ValueError):
            out["size"] = 1
        if color(L.get("pattern_color")):
            out["pattern_color"] = color(L["pattern_color"])
        return out
    costumes_m = ["sweater", "shirt", "tshirt", "kurta", "panjabi", "hoodie"]
    costumes_f = ["salwar", "saree", "dress", "sweater", "kurta"]
    cols = ["teal", "orange", "mustard", "maroon", "slate", "olive", "blue", "rust", "green"]
    default_costume = {"robot": "robot_body", "alien": "spacesuit"}.get(sp) or (costumes_m if gender == "male" else costumes_f)[seed % 5]
    costume = known("costume", L.get("costume") or L.get("top"), C.COSTUMES, default_costume)
    out = {"species": sp, "gender": gender, "age_group": age_group,
           "skin": pick(L.get("skin"), C.LOOK["skin"], ["brown", "tan", "medium", "deep", "fair"][seed % 5]),
           "hair": pick(L.get("hair"), C.LOOK["hair"], "short" if gender == "male" else ["bun", "long", "braids", "ponytail"][seed % 4]),
           "hair_color": pick(L.get("hair_color"), C.LOOK["hair_color"], "grey" if age_group == "elder" else "black"),
           "beard": pick(L.get("beard"), C.LOOK["beard"], "none"),
           "glasses": bool(L.get("glasses")),
           "costume": costume,
           "build": pick(L.get("build"), C.LOOK["build"], "average"),
           "headwear": known("headwear", L.get("headwear"), C.HEADWEAR + ["tupi", "headscarf"], "none"),
           "accessory": pick(L.get("accessory"), C.LOOK["accessory"], "none"),
           "aura": pick(L.get("aura"), C.LOOK["aura"], "none")}
    for k in ("top_color", "trim_color", "pants_color", "headwear_color", "crest_color"):
        if color(L.get(k)):
            out[k] = color(L[k])
    if L.get("cape"):
        out["cape"] = color(L["cape"], "red") if L["cape"] is not True else True
    pat = str(L.get("top_pattern") or L.get("pattern") or "").lower().replace(" ", "_")
    pat = {"striped": "stripes", "stripe": "stripes", "checked": "checks", "checkered": "checks", "check": "checks", "gingham": "checks",
           "tartan": "plaid", "polka_dots": "dots", "dotted": "dots", "flowers": "floral", "flowery": "floral", "printed": "print",
           "pin_stripe": "pinstripe", "pinstriped": "pinstripe"}.get(pat, pat)
    if pat in ("stripes", "hstripes", "checks", "plaid", "dots", "floral", "print", "pinstripe"):
        out["top_pattern"] = pat
        if color(L.get("pattern_color")):
            out["pattern_color"] = color(L["pattern_color"])
    if pick(L.get("head"), C.LOOK["head"], ""):
        out["head"] = pick(L["head"], C.LOOK["head"], "")
    try:
        if L.get("height"):
            out["height"] = max(0.5, min(1.4, float(L["height"])))
    except (TypeError, ValueError):
        pass
    if out["beard"] != "none" and (gender == "female" or age_group in ("child", "teen")) and not look.get("beard"):
        out["beard"] = "none"
    if age_group == "elder" and out["hair_color"] == "black":
        out["hair_color"] = "grey"
    if "top_color" not in out and costume in ("sweater", "shirt", "tshirt", "kurta", "hoodie", "dress", "salwar", "saree", "polo"):
        out["top_color"] = cols[seed % len(cols)]
    return out


def resolve_preset(preset: str, look: dict) -> dict:
    base = dict(C.PRESETS.get(pick(preset, list(C.PRESETS), ""), {}))
    base.update({k: v for k, v in (look or {}).items() if v not in (None, "")})
    return base


# ---------------------------------------------------------------------------
# Normalisation - turns any plan into a safe, consistent beat list
# ---------------------------------------------------------------------------
STRIP_Q = re.compile(r'^[\s"“”\'‘’]+|[\s"“”\'‘’]+$')
SIT_SETS = {"tea_stall", "restaurant", "office", "study_night", "living_room", "park", "classroom", "clinic", "throne_room", "palace_hall"}
# where people sit unless the plan says otherwise (in an office or a study people may just as well be standing, sneaking, arguing)
SEATED_SETS = {"tea_stall", "restaurant", "living_room", "classroom", "dining_room"}
CARD_SETS = {"paper", "dark", "maroon", "night_plain"}
EMO_TO_EXPR = {"happy": "happy", "excited": "excited", "amused": "smile", "laughing": "laugh", "sad": "sad", "crying": "crying",
               "angry": "angry", "furious": "angry", "scared": "scared", "terrified": "scared", "surprised": "surprised",
               "shocked": "shocked", "confused": "confused", "serious": "determined", "sarcastic": "smug", "worried": "worried",
               "confident": "proud", "tender": "smile", "proud": "proud", "disgusted": "disgusted", "bored": "tired",
               "nervous": "nervous", "hopeful": "smile", "mysterious": "thinking", "shouting": "angry", "whispering": "nervous"}
UNIFORM_WORDS = ("soldier", "hoplite", "knight", "samurai", "legion", "centurion", "spartan", "sepoy", "ninja", "viking", "guard", "army")


for _k, _v in ITEMS.EXTRA_PRESETS.items():
    C.PRESETS.setdefault(_k, _v)


def extra_look(role: str, seed: int) -> dict:
    """a complete, varied look for an unnamed extra (seller, shopper, follower ...)."""
    raw = resolve_preset(role, {}) if role in C.PRESETS else {}
    gender = raw.get("gender") or ("female" if any(w in role for w in ("woman", "girl", "nurse", "lady", "queen")) else "male")
    ag = raw.get("age_group") or ("elder" if seed % 9 == 0 else "adult")
    lk = clean_look(dict(raw), gender, ag, seed)
    lk["gender"], lk["age_group"] = gender, ag
    if not raw.get("top_pattern") and seed % 4 == 1 and lk.get("costume") in ("shirt", "tshirt", "polo", "kurta", "panjabi", "salwar"):
        lk["top_pattern"] = ["checks", "stripes", "dots", "plaid", "print"][seed % 5]
    return {k: v for k, v in lk.items() if k not in ("name", "label")}


def normalize(story: dict, s: dict, channel: str, fixed: list[dict], mem: dict) -> tuple[dict, list[str]]:
    issues: list[str] = []
    # ---- cast
    cast, seen = [], set()
    for i, c in enumerate(story.get("cast") or []):
        cid = re.sub(r"[^a-z0-9_]", "", str(c.get("id", "")).lower().replace(" ", "_")) or f"c{i + 1}"
        if cid in seen:
            continue
        seen.add(cid)
        gender = pick(c.get("gender"), ["male", "female"], "male")
        ag = pick(c.get("age_group"), ["child", "teen", "adult", "elder"], "adult")
        raw = resolve_preset(c.get("preset", ""), c.get("look") or {})
        gender = raw.get("gender", gender) if c.get("preset") and not c.get("gender") else gender
        ag = raw.get("age_group", ag) if c.get("preset") and not c.get("age_group") else ag
        look = clean_look(raw, gender, ag, i)
        sp = look.get("species", "human")
        voice_fx = c.get("voice_effect") or C.SPECIES_VOICE.get(sp, "none")
        cast.append({"id": cid, "name": str(c.get("name") or cid.title())[:40], "gender": gender, "age_group": ag,
                     "age": {"child": 9, "teen": 15, "adult": 32, "elder": 70}[ag], "species": "animal" if sp in C.ANIMALS else ("robot" if sp == "robot" else "human"),
                     "role": str(c.get("role", ""))[:60], "voice_style": str(c.get("voice_style", ""))[:80], "voice_effect": voice_fx,
                     "voice": str(c.get("voice", "")), "look": look, "preset": c.get("preset", ""),
                     "_wardrobe_given": bool(c.get("preset") or any(k in (c.get("look") or {}) for k in WARDROBE_KEYS))})
    issues += memory.apply_memory(cast, mem, s["language"])
    ids = {c["id"] for c in cast}
    names = {c["name"].lower(): c["id"] for c in cast}
    animals = {c["id"] for c in cast if c["look"].get("species") in C.ANIMALS}

    def who(x) -> str:
        x = str(x or "").strip()
        xl = x.lower().replace(" ", "_")
        if xl in ids:
            return xl
        if x.lower() in names:
            return names[x.lower()]
        for c in cast:
            if c.get("_renamed_from") == xl:
                return c["id"]
        for n, cid in names.items():
            if x and (x.lower() in n or n in x.lower()):
                return cid
        return "narrator"

    raw_beats = story.get("beats") or []
    if fixed:  # keep-my-words mode: text forced back to the creator's words
        by_index = {}
        for b in raw_beats:
            try:
                by_index.setdefault(int(b.get("index")), b)
            except (TypeError, ValueError):
                continue
        merged = []
        for i, fl in enumerate(fixed):
            b = dict(by_index.get(i) or {"visual": "scene", "set": "", "camera": {"shot": "wide", "move": "push_in"}})
            b["line"] = b["caption"] = fl["line"]
            if fl["speaker"]:
                if who(fl["speaker"]) != "narrator" or fl["speaker"].lower() in NARRATOR_WORDS:
                    b["speaker"] = fl["speaker"]
                else:
                    b["line"] = b["caption"] = f"{fl['speaker']}: {fl['line']}"
            merged.append(b)
        if len(fixed) - len(by_index) > 0:
            issues.append(f"{len(fixed) - len(by_index)} of your lines got no visual plan - simple defaults used")
        raw_beats = merged

    era = pick(story.get("era"), list(C.ERAS), detect_era(s["topic"]))
    E = C.ERAS.get(era, {})
    plan_places = {str(p.get("id")): p for p in (story.get("places") or []) if isinstance(p, dict) and p.get("id")}
    default_set = (E.get("sets") or ["street"])[0]
    beats, prev = [], None
    lang = s["language"]
    for i, b in enumerate(raw_beats):
        if not isinstance(b, dict):
            continue
        line = re.sub(r"\s+", " ", re.sub(r"\([^)]*\)|\*[^*]*\*", " ", str(b.get("line") or ""))).strip()
        line = STRIP_Q.sub("", line) if not fixed else line
        if not line and b.get("visual") != "graphic":
            continue
        spk = who(b.get("speaker"))
        caption = STRIP_Q.sub("", str(b.get("caption") or line)).strip()
        if len(caption) > 150:
            caption = caption[:147].rsplit(" ", 1)[0] + "..."
        hls = [h for h in (b.get("highlight") or []) if isinstance(h, str) and h.strip() and h.strip() in caption][:2]
        emotion = pick(b.get("emotion"), C.EMOTIONS, "neutral")
        g = b.get("graphic") if isinstance(b.get("graphic"), dict) and b.get("graphic", {}).get("template") else None
        visual = "graphic" if (b.get("visual") == "graphic" and g) else "scene"
        prev_scene = prev if prev and not prev.get("graphic") else None
        st = pick(b.get("set"), C.SETS, "paper" if visual == "graphic" else (prev_scene["set"]["name"] if prev_scene else default_set))
        beat = {"scene_id": f"s{len(beats) + 1:02d}", "part": b.get("part") or "story", "speaker": spk, "dialogue": line,
                "emotion": emotion, "delivery": [], "characters": [], "route": "flat",
                "kind": "graphic" if visual == "graphic" else "dialogue" if spk != "narrator" else "broll"}
        if isinstance(b.get("acting"), str) and b["acting"].strip():
            beat["acting"] = b["acting"].strip()[:80]
        if isinstance(b.get("shows"), str) and b["shows"].strip():
            beat["shows"] = b["shows"].strip()[:400]
        if isinstance(b.get("place_id") or b.get("place"), str) and (b.get("place_id") or b.get("place")) in plan_places:
            beat["place_id"] = b.get("place_id") or b.get("place")
        flat: dict = {"set": {"name": st}}
        if st == "composed" and isinstance(b.get("set_params"), dict):
            flat["set"].update({k: v for k, v in b["set_params"].items() if k in ("kind", "wall", "floor", "tiles", "window", "panel", "sky", "horizon", "sign")})
        if b.get("sign"):
            flat["set"]["sign"] = str(b["sign"])[:30]
        if visual == "graphic":
            gd = graphic_data(g, lang, channel)
            flat["set"]["name"] = "maroon" if gd["template"] in ("title_card", "lesson_card") else (st if st in CARD_SETS else "paper")
            if gd["template"] == "map":
                gd["highlights"] = gd.get("highlights") or [str(x) for x in (g.get("items") or [])][:6]
            flat["graphic"] = gd
            if gd["template"] in ("title_card", "lesson_card"):
                caption = ""
            if gd["template"] == "big_text":
                gd["text"] = gd.get("text") or caption
                if gd["text"].strip() == caption.strip():
                    gd.setdefault("highlight", hls)
                    caption = ""
            if gd["template"] == "lesson_card":
                gd.setdefault("highlight", hls or ([line.split()[-1]] if line.split() else []))
        else:
            if st in CARD_SETS:
                st = prev_scene["set"]["name"] if prev_scene else default_set
                flat["set"]["name"] = st
            actors, used = [], set()
            for a in (b.get("actors") or [])[:4]:
                if not isinstance(a, dict):
                    continue
                aid = who(a.get("id"))
                if aid == "narrator" or aid in used:
                    continue
                used.add(aid)
                is_animal = aid in animals
                acts = C.ANIMAL_ACTIONS if is_animal else C.ACTIONS
                act = pick(a.get("action"), acts, "idle")
                standing_act = act in ("celebrate", "cheer", "dance", "jump", "walk", "run", "march", "wave", "hands_up", "bow", "salute", "attack", "lift")
                prev_pose = next((pa.get("pose") for pa in (prev_scene or {}).get("actors", []) if pa["id"] == aid), None) if prev_scene and prev_scene["set"]["name"] == st else None
                sit_default = st in SEATED_SETS or prev_pose == "sit"
                pose = pick(a.get("pose"), C.POSES, "sit" if sit_default and not is_animal and not standing_act else "stand")
                expr = pick(a.get("expression"), C.EXPRESSIONS, EMO_TO_EXPR.get(emotion, "neutral") if aid == spk else "neutral")
                actor = {"id": aid, "slot": pick(a.get("slot"), C.SLOTS, ["left", "right", "center", "far_right"][len(actors)]),
                         "pose": pose, "expression": expr, "action": act}
                if not is_animal:
                    for k in ("hold", "hold2"):
                        v = a.get(k)
                        if v and str(v).lower() not in ("none", "nothing", "empty"):
                            got = v if (v in C.HOLD or v in C.HOLD2) else RES.thing("hold", v)
                            if got:
                                actor[k] = got
                    vw = str(a.get("view") or "").lower().replace(" ", "_").replace("-", "_")
                    if vw in VIEWS:
                        actor["view"] = vw
                if a.get("label"):
                    actor["label"] = str(a["label"])[:28]
                if str(a.get("facing") or "") in ("left", "right"):
                    actor["facing"] = a["facing"]
                if pick(a.get("emote"), C.EMOTES, ""):
                    actor["emote"] = pick(a["emote"], C.EMOTES, "")
                if a.get("walk_to") and pick(a["walk_to"], C.SLOTS, ""):
                    actor["walk_to"] = pick(a["walk_to"], C.SLOTS, "")
                elif pose == "walk":
                    actor["walk_to"] = "center" if actor["slot"] in ("far_left", "left") else "center_right"
                if a.get("ride"):
                    actor["ride"] = who(a["ride"])
                actors.append(actor)
            if spk != "narrator" and spk not in used and len(actors) < 4:
                actors.append({"id": spk, "slot": "right" if any(x["slot"] == "left" for x in actors) else "left",
                               "pose": "sit" if st in SIT_SETS and spk not in animals else "stand",
                               "expression": EMO_TO_EXPR.get(emotion, "neutral"), "action": "talk" if spk not in animals else "idle"})
                used.add(spk)
                issues.append(f"{beat['scene_id']}: speaker was not in the scene - added")
            # continuity: people and props of the same moment stay in the room
            if prev_scene and prev_scene["set"]["name"] == st and bool(prev_scene.get("flashback")) == bool(b.get("flashback")) and prev is prev_scene:
                taken = {x["slot"] for x in actors}
                for pa in prev_scene.get("actors", []):
                    if pa["id"] not in used and pa["slot"] not in taken and len(actors) < 4 and not pa.get("ride"):
                        keep = {k: pa[k] for k in ("id", "slot", "pose", "hold", "hold2") if k in pa}
                        keep.update(expression=pa.get("expression", "neutral") if pa.get("expression") not in ("shocked", "laugh") else "neutral",
                                    action="idle" if pa.get("action") in ("talk", "explain", "give", "point", "wave", "attack", "throw") else pa.get("action", "idle"))
                        actors.append(keep)
                        used.add(pa["id"])
                        taken.add(pa["slot"])
            slots = set()
            for x in actors:
                if x["slot"] in slots:
                    x["slot"] = next((sl for sl in C.SLOTS if sl not in slots), x["slot"])
                slots.add(x["slot"])
                if x["id"] == spk:
                    x["talk"] = True
                    if x["action"] == "idle" and x["id"] not in animals:
                        x["action"] = "talk"
            for x in actors:  # riders need an animal in the same beat
                if x.get("ride") and (x["ride"] not in animals or x["ride"] not in used):
                    x.pop("ride")
            humans = [x for x in actors if x["id"] not in animals]
            for x in humans:  # which way each person faces the camera
                if x.get("view") in VIEWS:
                    continue
                side = x["pose"] in ("walk", "ride", "lie", "kneel", "sit_ground") or x["action"] in screenwriter.SIDE_ACTIONS or x.get("walk_to") or x.get("ride")
                x["view"] = "side" if side else ("front" if len(humans) == 1 else "three_quarter")
            flat["actors"] = actors
            beat["characters"] = [x["id"] for x in actors]
            props = []
            for p in (b.get("props") or [])[:6]:
                if not isinstance(p, dict):
                    continue
                kind = p.get("kind") if p.get("kind") in C.PROPS else RES.thing("prop", p.get("kind"))
                if kind:
                    pr = {"kind": kind, "on": pick(p.get("on"), ["table", "counter", "floor", "wall"], "floor"), "slot": pick(p.get("slot"), C.SLOTS, "far_right")}
                    if p.get("appear"):
                        pr["appear"] = 0.5
                    props.append(pr)
            if prev_scene and prev_scene["set"]["name"] == st and prev is prev_scene:
                have = {(p["kind"], p.get("slot")) for p in props}
                props += [{k: v for k, v in p.items() if k != "appear"} for p in prev_scene.get("props", []) if (p["kind"], p.get("slot")) not in have][:4]
            flat["props"] = props
            cr = b.get("crowd") if isinstance(b.get("crowd"), dict) else None
            if cr and (cr.get("preset") or cr.get("look")):
                pname = pick(cr.get("preset"), list(C.PRESETS), "")
                look = clean_look(resolve_preset(pname, cr.get("look") or {}), C.PRESETS.get(pname, {}).get("gender", "male"), "adult", 3)
                flat["crowd"] = {"look": look, "count": max(3, min(30, int(cr.get("count") or 10))),
                                 "action": pick(cr.get("action"), C.ACTIONS, "idle"), "uniform": any(w in pname for w in UNIFORM_WORDS)}
                for k, opts in (("hold", C.HOLD), ("hold2", C.HOLD2)):
                    if pick(cr.get(k), opts, ""):
                        flat["crowd"][k] = pick(cr[k], opts, "")
                if pick(cr.get("expression"), C.EXPRESSIONS, ""):
                    flat["crowd"]["expression"] = cr["expression"]
                # audiences face the camera; armies and processions move sideways
                if flat["crowd"]["action"] not in ("march", "walk", "run", "attack"):
                    flat["crowd"]["view"] = "front"
            elif cr is not None and str(cr.get("same") or "").lower() in ("true", "1", "yes") and prev_scene and prev_scene.get("crowd"):
                flat["crowd"] = dict(prev_scene["crowd"])  # a crowd only stays when the plan asks for it
            cam = b.get("camera") if isinstance(b.get("camera"), dict) else {}
            shot = pick(cam.get("shot"), C.SHOTS, "medium" if spk != "narrator" and spk in used else "wide")
            ids_here = [x["id"] for x in actors]
            focus = who(cam.get("focus")) if cam.get("focus") else (spk if spk in used else "")
            if shot in ("close", "medium", "extreme") and focus not in ids_here:
                focus = spk if spk in ids_here else (ids_here[0] if ids_here else "")
                if not focus:
                    shot = "wide"
            flat["camera"] = {"shot": shot, "focus": focus if shot not in ("wide", "establishing") else "",
                              "move": pick(cam.get("move"), C.MOVES, "push_in")}
            if b.get("headline"):
                flat["headline"] = {"text": str(b["headline"])[:60], "icons": [x for x in (b.get("headline_icons") or []) if x in C.ICONS][:3]}
            if b.get("bubble_text") or b.get("bubble_icons"):
                by = who(b.get("bubble_by"))
                if by in used:
                    flat["bubble"] = {"actor": by, "text": str(b.get("bubble_text") or "")[:70],
                                      "icons": [x for x in (b.get("bubble_icons") or []) if x in C.ICONS][:4]}
            tm = pick(b.get("time"), C.TIMES, "")
            wt = pick(b.get("weather"), C.WEATHER, "")
            if not b.get("time") and prev_scene and prev_scene["set"]["name"] == st:
                tm = prev_scene.get("time", "")
            if not b.get("weather") and prev_scene and prev_scene["set"]["name"] == st:
                wt = prev_scene.get("weather", "")
            if tm and tm != "day":
                flat["time"] = tm
            if wt:
                flat["weather"] = wt
        if b.get("stamp"):
            flat["stamp"] = {"text": str(b["stamp"])[:24]}
        tag = str(b.get("tag") or "").strip()[:30]
        if not tag and prev and prev.get("tag") and prev["set"]["name"] == flat["set"]["name"]:
            tag = prev["tag"]
        if tag and flat["set"]["name"] != "maroon":
            flat["tag"] = tag
        flat["flashback"] = bool(b.get("flashback")) and visual == "scene"
        if caption:
            flat["caption"] = {"text": caption, "highlight": hls}
            if spk != "narrator":
                flat["caption"]["speaker"] = next((c["name"] for c in cast if c["id"] == spk), "")
        flat["sfx"] = [x for x in (b.get("sfx") or []) if x in C.SFX_NAMES][:3]
        beat["flat"] = flat
        beats.append(beat)
        prev = flat

    if not beats:
        raise ValueError("no usable beats")
    # name tags the first time we meet each person (like the reference channels)
    if load_config().get("name_tags", True) and s["video_type"] not in ("facts", "news"):
        seen_tag = set()
        for b in beats:
            for x in b["flat"].get("actors", []):
                c = next((c for c in cast if c["id"] == x["id"]), None)
                if not c or x["id"] in seen_tag:
                    continue
                seen_tag.add(x["id"])
                nm = c["name"] if c["name"].lower() not in GENERIC_NAMES else c.get("role", "")
                if b["flat"].get("headline"):   # the headline owns the top of the screen; the name tag waits for the next shot
                    continue
                if nm and not x.get("label") and len(b["flat"].get("actors", [])) <= 3:
                    x["label"] = nm[:28]
    # ---- structure helpers
    if s["video_type"] == "lesson" and not any(b["flat"].get("graphic", {}).get("template") == "lesson_card" for b in beats):
        last = beats[-1]
        last["flat"] = {"set": {"name": "maroon"}, "graphic": {"template": "lesson_card", "text": last["dialogue"], "highlight": [],
                        "cta": f"Follow {channel}" if channel else "", "cta_highlight": [channel] if channel else []}}
        last["kind"], last["characters"] = "graphic", []
        issues.append("added a final lesson card")
    issues += ITEMS.stage(beats, cast, extra_look, plan_places, era)
    issues += fill_visuals(beats, cast, animals)
    issues += fill_crowds(beats, cast, era)
    issues += explain_graphics(beats, s.get("language", "English"))
    # ---- transitions and camera continuity
    for i, b in enumerate(beats):
        f = b["flat"]
        p = beats[i - 1]["flat"] if i else None
        same = p and p["set"]["name"] == f["set"]["name"] and p.get("flashback") == f.get("flashback") and not p.get("graphic") and not f.get("graphic")
        b["transition"] = "cut" if same else "fade"
        f["continue_camera"] = bool(same and p.get("camera") == f.get("camera") and f.get("camera", {}).get("move") != "zoom_punch")
    beats[0]["flat"]["fade_in"] = True
    vt = C.VIDEO_TYPES.get(s["video_type"], C.VIDEO_TYPES["story"])
    return {"title": str(story.get("title") or s["topic"])[:100], "description": str(story.get("description") or "")[:3000],
            "tags": [str(t) for t in (story.get("tags") or [])][:20], "hashtags": [str(h) for h in (story.get("hashtags") or [])][:5],
            "thumbnail_text": str(story.get("thumbnail_text") or "")[:40],
            "music_mood": pick(story.get("music_mood"), C.MUSIC_MOODS, vt["music"]),
            "palette": pick(story.get("palette"), C.PALETTES, vt["palette"]), "era": era,
            "episode_summary": str(story.get("episode_summary") or "")[:600], "cliffhanger": str(story.get("cliffhanger") or "")[:300],
            "series_premise": str(story.get("series_premise") or "")[:600], "running_jokes": [str(j) for j in (story.get("running_jokes") or [])][:5],
            "thumbnail_face": story.get("thumbnail_face") if isinstance(story.get("thumbnail_face"), dict) else {},
            "cast": cast, "scenes": beats, "locations": []}, issues


QUIET = {"talk": "idle", "explain": "idle", "point": "idle", "give": "idle", "wave": "idle", "attack": "idle", "throw": "idle",
         "celebrate": "idle", "cheer": "idle", "walk": "idle", "run": "idle", "march": "idle"}


ORDINALS = {"bn": ["এক", "দুই", "তিন", "চার", "পাঁচ", "ছয়"], "en": ["One", "Two", "Three", "Four", "Five", "Six"]}


def _toks(text: str) -> set:
    return {t[:4] for t in (re.sub(r"[^\wঀ-৿]+", "", w.lower()) for w in str(text).split()) if len(t) >= 3}


def tidy_graphic(g: dict) -> None:
    """Items on screen never carry their own '1.' / '•' - the card draws the numbers and badges itself
    (otherwise the screen shows '1  1. Keep it simple' and the voice says 'one, one ...')."""
    from speech_text import strip_numbering
    for key in ("items", "labels", "points"):
        raw = g.get(key)
        if isinstance(raw, list):
            for i, x in enumerate(raw):
                if isinstance(x, str):
                    raw[i] = strip_numbering(x)
                elif isinstance(x, dict):
                    for k in ("label", "text", "title"):
                        if isinstance(x.get(k), str):
                            x[k] = strip_numbering(x[k])
    for side in ("left", "right"):
        if isinstance(g.get(side), dict):
            tidy_graphic(g[side])


def explain_graphics(beats: list[dict], language: str) -> list[str]:
    """Words on screen are always spoken: if a graphic shows items (a list, steps, a 'this vs that' card ...) that the
    narration does not mention, the line is extended to read and name them - and render.py makes every item appear
    exactly when it is said."""
    notes = []
    bn = language.lower().startswith(("bangla", "bengali"))
    stop = "।" if bn else "."
    for b in beats:
        g = (b.get("flat") or {}).get("graphic") or {}
        if isinstance(g, dict):
            tidy_graphic(g)
        t = g.get("template")
        if t not in ("vs", "list", "steps", "checklist", "timeline", "chips", "bricks", "icon_row"):
            continue
        said = _toks(b.get("dialogue") or "")
        if t == "vs":
            L, R = g.get("left") or {}, g.get("right") or {}
            groups = [(L.get("title", ""), list(L.get("points") or [])), (R.get("title", ""), list(R.get("points") or []))]
            items = [x for ti, pts in groups for x in [ti] + pts if x]
        else:
            raw = g.get("items") or g.get("labels") or []
            items = [(x.get("label") or x.get("text") or "") if isinstance(x, dict) else str(x) for x in raw]
            items = [x for x in items if x]
        if not items:
            continue
        covered = sum(1 for x in items if _toks(x) & said or not _toks(x))
        if covered >= max(1, round(len(items) * 0.6)):
            continue
        if t == "vs":
            parts = []
            for ti, pts in groups:
                if ti or pts:
                    parts.append((f"{ti}: " if ti else "") + ", ".join(pts) + stop)
            extra = " ".join(parts)
        elif t == "steps":
            od = ORDINALS["bn" if bn else "en"]
            extra = " ".join(f"{od[i] if i < len(od) else i + 1}, {x}{stop}" for i, x in enumerate(items))
        elif t == "timeline":
            raw = g.get("items") or []
            extra = " ".join(f"{(x.get('year') + ', ') if isinstance(x, dict) and x.get('year') else ''}{(x.get('text') if isinstance(x, dict) else x)}{stop}" for x in raw)
        else:
            extra = " ".join(f"{x}{stop}" for x in items)
        line = (b.get("dialogue") or "").strip()
        b["dialogue"] = (line + (" " if line else "") + extra).strip()
        notes.append(f"{b['scene_id']}: the narration now reads the {len(items)} items shown on screen")
    return notes


WAR_WORDS = re.compile(r"\b(battles?|wars?|army|armies|fight(s|ing)?|fought|attack(ed|s)?|soldiers?|troops|legions?|invasion|invaded|siege|conquer(ed)?|charge[ds]?|warriors?|"
                       r"rebellion|revolt|massacre|defeat(ed)?)\b|যুদ্ধ|সৈন্য|সেনা|বাহিনী|লড়াই|আক্রমণ|হামলা|অভিযান|বিদ্রোহ|পরাজিত|জয় করে", re.I)
CROWD_WORDS = re.compile(r"\b(people|crowds?|everyone|everybody|public|citizens|nation|villagers|audience|court|courtiers|nobles|followers|masses|"
                         r"workers|students|guests|merchants|subjects)\b|মানুষ|লোক|জনতা|সবাই|প্রজা|দরবার|সভা|জনগণ|ভিড়|অতিথি", re.I)
OPEN_SETS = {"battlefield", "trenches", "desert", "egypt_desert", "snow_mountains", "night_plain", "forest", "army_camp", "steppe", "prehistoric",
             "riverside", "village", "medieval_village", "castle", "beach", "wild_west", "alien_planet", "jungle"}
# where a crowd naturally belongs: set -> (action, view, facing, count)
CROWD_SETS = {"bazaar": ("walk", "side", "mixed", 10), "roman_forum": ("idle", "front", "center", 12), "street": ("walk", "side", "mixed", 8),
              "palace_hall": ("idle", "three_quarter", "center", 10), "throne_room": ("idle", "three_quarter", "center", 10),
              "versailles_hall": ("idle", "three_quarter", "center", 12), "ottoman_palace": ("idle", "three_quarter", "center", 10),
              "chinese_court": ("idle", "front", "center", 12), "courtroom": ("idle", "front", "center", 10), "event_hall": ("clap", "front", "center", 12),
              "sports_field": ("cheer", "front", "center", 16), "colosseum": ("cheer", "front", "center", 16), "cathedral": ("idle", "back", "center", 12),
              "renaissance_city": ("walk", "side", "mixed", 9), "city_1920s": ("walk", "side", "mixed", 8), "medieval_village": ("walk", "side", "mixed", 8),
              "village": ("idle", "front", "center", 8), "stage": ("clap", "back", "center", 12), "ancient_greece": ("idle", "front", "center", 10)}


def fill_crowds(beats: list[dict], cast: list[dict], era: str) -> list[str]:
    """Big moments get people: battles get two armies (fighting pairs, a charging line, a far army with banners, arrows,
    dust) and markets, courts, forums and streets get a crowd of the right era - unless the plan already has one."""
    notes = []
    looks = {c["id"]: c.get("look") or {} for c in cast}
    preset_era = {pr: e for e, d in C.ERAS.items() for pr in d.get("presets", [])}
    cast_era = {c["id"]: preset_era.get(c.get("preset") or "", "") for c in cast}

    def era_of(b: dict, f: dict) -> str:
        """the era of THIS beat: a history example inside a modern story keeps its own era (Plassey 1757, Rome ...)"""
        e = detect_era(" ".join([b.get("dialogue") or "", str(f.get("tag") or "")]))
        if e != "modern":
            return e
        for a in f.get("actors", []):
            if cast_era.get(a["id"]):
                return cast_era[a["id"]]
        return era

    def preset_look(pre, color=""):
        if isinstance(pre, dict):
            lk = dict(pre)
        else:
            lk = resolve_preset(pre, {})
        lk.setdefault("gender", "male")
        lk.setdefault("age_group", "adult")
        if color:
            lk["top_color"] = color
        return {k: v for k, v in lk.items() if k not in ("name", "label")}

    soldierish = re.compile(r"armor|armour|military|uniform|redcoat|napoleon|lamellar|samurai|viking|knight|mughal_armor|general")
    last_crowd = None
    for i, b in enumerate(beats):
        f = b["flat"]
        if f.get("graphic") or f.get("battle"):
            continue
        st = f["set"]["name"]
        b_era = era_of(b, f)
        army = C.ARMIES.get(b_era) or C.ARMIES["modern"]
        text = " ".join([b.get("dialogue") or "", b.get("shows") or "", (f.get("caption") or {}).get("text", "") if isinstance(f.get("caption"), dict) else ""])
        acts = {a.get("action") for a in f.get("actors", [])}
        war = bool(WAR_WORDS.search(text)) or bool(acts & {"attack", "block", "sword_raise", "march"})
        if (st in ("battlefield", "trenches") or (war and st in OPEN_SETS)) and not f.get("crowd"):
            hero = next((a for a in f.get("actors", []) if soldierish.search(str(looks.get(a["id"], {}).get("costume", "")))), None)
            ally = {"look": preset_look(army["ally"], army.get("ally_color", "")), "hold": army.get("ally_hold", ""), "hold2": army.get("ally_hold2", "")}
            if hero:
                ally = {"look": {k: v for k, v in looks[hero["id"]].items() if k not in ("name", "label", "beard", "hair", "skin", "hair_color", "glasses")},
                        "hold": hero.get("hold") or army.get("ally_hold", ""), "hold2": hero.get("hold2") or army.get("ally_hold2", "")}
            enemy = {"look": preset_look(army["enemy"], army.get("enemy_color", "")), "hold": army.get("enemy_hold", ""), "hold2": army.get("enemy_hold2", "")}
            close = (f.get("camera") or {}).get("shot") in ("close", "extreme")
            f["battle"] = {"ally": ally, "enemy": enemy, "pairs": 2 if close else 3, "charge": 6 if close else 8, "far_weapon": army.get("far_weapon", "spear")}
            notes.append(f"{b['scene_id']}: added a battle ({b_era}: {army['ally'] if isinstance(army['ally'], str) else 'warriors'} vs "
                         f"{army['enemy'] if isinstance(army['enemy'], str) else 'warriors'})")
            continue
        if f.get("crowd") or f.get("crowds") or st not in CROWD_SETS or len(f.get("actors", [])) > 3:
            continue
        want = st in ("bazaar", "roman_forum", "colosseum", "versailles_hall", "chinese_court", "sports_field", "event_hall", "ottoman_palace") or bool(CROWD_WORDS.search(text))
        if not want:
            continue
        if last_crowd and last_crowd[0] == st:
            f["crowds"] = [dict(last_crowd[1])]
            continue
        act, view, facing, n = CROWD_SETS[st]
        folk = army.get("folk") or ["office_worker"]
        if st in ("palace_hall", "throne_room", "versailles_hall", "ottoman_palace", "chinese_court") and b_era not in ("modern", "near_future"):
            folk = [p for p in (C.ERAS.get(b_era) or {}).get("presets", []) if not re.search(r"king|emperor|sultan|khan|tsar|queen|empress|pharaoh|god", p)] or folk
        group = {"looks": [preset_look(p) for p in folk][:6], "count": n, "action": act, "view": view, "facing": facing, "scale": 0.5, "dy": 160, "rows": 2}
        f["crowds"] = [group]
        last_crowd = (st, group)
        notes.append(f"{b['scene_id']}: added a crowd of {n} ({', '.join(folk[:3])})")
    return notes


def fill_visuals(beats: list[dict], cast: list[dict], animals: set) -> list[str]:
    """No empty or frozen screens: empty places get the story's people, cards and graphics get the story scene behind them,
    and the camera always moves a little."""
    notes = []
    scenes = [i for i, b in enumerate(beats) if b["flat"].get("actors")]
    if not scenes:
        return notes

    def source(i: int, prefer_next: bool, set_name: str = "") -> dict:
        order = sorted(scenes, key=lambda j: (abs(j - i) + (0 if (j > i) == prefer_next else 0.5) - (2 if set_name and beats[j]["flat"]["set"]["name"] == set_name else 0)))
        return beats[order[0]]["flat"]

    def copy_people(src: dict, n: int, mood: str) -> list[dict]:
        people = []
        for a in src.get("actors", [])[:n]:
            x = {k: a[k] for k in ("id", "slot", "pose", "hold", "hold2", "view", "seat") if k in a}
            x["action"] = QUIET.get(a.get("action", "idle"), a.get("action", "idle"))
            x["expression"] = mood or a.get("expression", "neutral")
            if a["id"] not in animals and x.get("view") == "side" and x["pose"] in ("stand", "sit"):
                x["view"] = "three_quarter"
            people.append(x)
        if len(people) == 1 and people[0]["id"] not in animals:
            people[0].update(slot="center", view="front")
        return people

    n = len(beats)
    for i, b in enumerate(beats):
        f = b["flat"]
        mood = EMO_TO_EXPR.get(b.get("emotion", ""), "")
        if f.get("graphic"):
            if f["graphic"].get("template") == "map":
                continue
            src = source(i, i < n / 2)
            f["backdrop"] = {"set": dict(src["set"]), "actors": copy_people(src, 2, mood or "thinking"),
                             "time": src.get("time", ""), "weather": src.get("weather", ""), "props": src.get("props", [])[:3]}
            f["camera"] = {"shot": "medium", "focus": f["backdrop"]["actors"][0]["id"] if f["backdrop"]["actors"] else "", "move": "drift"}
        elif not f.get("actors") and f.get("broll"):
            f["camera"] = {"shot": "wide", "focus": "", "move": (f.get("camera") or {}).get("move") or "push_in"}
        elif not f.get("actors"):
            src = source(i, i < n / 2, f["set"]["name"])
            f["actors"] = copy_people(src, 2, mood or "thinking")
            b["characters"] = [a["id"] for a in f["actors"]]
            cam = f.get("camera") or {}
            f["camera"] = {"shot": cam.get("shot") if cam.get("shot") not in (None, "wide", "establishing") else "medium",
                           "focus": f["actors"][0]["id"], "move": cam.get("move") or "push_in"}
            notes.append(f"{b['scene_id']}: the empty place now shows {', '.join(a['id'] for a in f['actors'])}")
        cam = f.get("camera")
        if cam and cam.get("move") in (None, "", "static"):
            cam["move"] = "drift"
    return notes


def add_series_card(final: dict, series: dict, n: int) -> None:
    """Episode title card after the hook (silent, 2.4 s)."""
    if any(b["flat"].get("graphic", {}).get("template") == "title_card" for b in final["scenes"][:4]):
        return
    card = {"scene_id": "s00", "part": "title", "speaker": "narrator", "dialogue": "", "emotion": "neutral", "delivery": [], "characters": [],
            "route": "flat", "kind": "graphic", "transition": "fade",
            "flat": {"set": {"name": "maroon"}, "graphic": {"template": "title_card", "kicker": series["name"], "title": final["title"],
                                                             "number": f"EPISODE {n}", "subtitle": "", "lead": "", "icon": "star"}, "sfx": []}}
    src = next((b["flat"] for b in final["scenes"] if b["flat"].get("actors")), None)
    if src:  # the story scene stays visible behind the episode card
        card["flat"]["backdrop"] = {"set": dict(src["set"]), "actors": [dict(a, action="idle", talk=False) for a in src["actors"][:2]],
                                    "time": src.get("time", ""), "weather": src.get("weather", "")}
        card["flat"]["camera"] = {"shot": "medium", "focus": src["actors"][0]["id"], "move": "drift"}
    final["scenes"].insert(min(1, len(final["scenes"])), card)
    for i, b in enumerate(final["scenes"]):
        b["scene_id"] = f"s{i + 1:02d}"
        if i and b is not card and final["scenes"][i - 1] is card:
            b["transition"] = "fade"
            b["flat"]["continue_camera"] = False


def channel_name(cfg: dict) -> str:
    return str(cfg.get("channel_name") or "").strip() or env("GITHUB_REPOSITORY_OWNER")


def main() -> None:
    from writer import Writer
    s = parse_settings()
    cfg = load_config()
    run_id = env("RUN_ID", time.strftime("%Y%m%d-%H%M%S"))
    writer = Writer()
    channel = channel_name(cfg)
    mem = memory.load_characters()
    series = memory.load_series(s["series"]) if s["series"] else None
    script = custom_script(s)
    mode = s["script_mode"]
    plan = parse_plan(script) if script and (script.lstrip().startswith("{") or mode == "plan") else None
    log(f"Director: {s['duration_seconds']}s {C.VIDEO_TYPES[s['video_type']]['label']} in {s['language']}"
        + (f", series '{series['name']}' episode {len(series['episodes']) + 1}" if series else "")
        + (", using YOUR finished plan" if plan else f", using YOUR script ({len(script)} characters, mode: {mode})" if script else ""))
    extra = "\n\n".join(x for x in [memory.known_cast_text(mem, series), memory.series_context(series) if series else "",
                                    f"Channel name (for a follow invite at the end): {channel}" if channel else ""] if x)
    era = detect_era(s["topic"] + " " + script[:800])
    global RES
    RES = Resolver(era, writer, s["language"])
    if not plan and not env("SCRIPT_FIXTURE") and not writer.available:
        warn("NO AI KEY: add a free GEMINI_API_KEY (and/or GROQ_API_KEY) secret - see docs/AI_KEYS.md. Using the offline planner.")
    story, fixed, facts, sources, writer_name = None, [], "", [], ""
    if plan:
        story, writer_name = plan, "your plan"
        if any(isinstance(b, dict) and ("who" in b or "place" in b) for b in plan.get("beats", [])):
            era = pick(plan.get("era"), list(C.ERAS), era)
            RES.era = era
            story = screenwriter.to_story(plan, s, RES, era)
    elif env("SCRIPT_FIXTURE"):
        story, writer_name = load_json(Path(env("SCRIPT_FIXTURE"))), "test-fixture"
        if any("who" in b or "place" in b for b in story.get("beats", [])):
            story = screenwriter.to_story(story, s, RES, pick(story.get("era"), list(C.ERAS), era))
    elif writer.available:
        if not script:
            facts, sources = research(s, writer)
        fixed = split_script(script) if script and mode == "exact" else []
        sp = screenwriter.write(s, writer, extra, facts, script, mode, era, fixed)
        if sp:
            sp, _repair_notes = script_validator.auto_repair_screenplay(sp, language=s["language"], video_type=s["video_type"])
            era = pick(sp.get("era"), list(C.ERAS), era)
            RES.era = era
            story = screenwriter.to_story(sp, s, RES, era)
            save_json(BUILD / "screenplay.json", sp)
            script_validator.export_readable_script(sp, BUILD / "readable_script.md", language=s["language"])
            script_validator.record_episode_history(sp)
        writer_name = " -> ".join(dict.fromkeys(writer.used))
    final, issues = None, []
    if story:
        try:
            final, issues = normalize(story, s, channel, fixed, mem)
            if script and mode == "exact" and not plan:
                said = " ".join(b["dialogue"] for b in final["scenes"])
                log(f"Your words kept: {difflib.SequenceMatcher(None, re.sub(chr(92) + 's+', ' ', script), said).ratio() * 100:.0f}% identical")
        except Exception as e:
            warn(f"The plan was unusable ({e}); using the offline planner")
            final = None
    if final is None:
        writer_name = "offline-planner"
        lines = split_script(script) if script and not plan else []
        if not lines and not facts:
            try:
                from research import fact_pack
                facts, sources = fact_pack(s["topic"])
            except Exception as e:  # no internet / nothing found: the topic alone
                warn(f"No facts for the offline planner ({e})")
        sp = screenwriter.offline(s, lines, era, RES, facts=facts)
        final, issues = normalize(screenwriter.to_story(sp, s, RES, era), s, channel, lines if mode == "exact" else [], mem)
    issues = RES.design_pending() + issues
    final["assets"] = RES.assets_for_engine()
    # v7 Storyboarding + Story-Accurate Layered Asset Factory
    sb = storyboarder.build_storyboard(final, story, s, writer=writer)
    save_json(BUILD / "storyboard.json", sb)
    storyboarder.export_storyboard_md(sb, BUILD / "storyboard.md")
    try:
        script_validator.export_readable_script(
            {"title": final.get("title"), "thumbnail_text": final.get("thumbnail_text"), "music_mood": final.get("music_mood"),
             "cast": final.get("cast"), "beats": [{"speaker": b["speaker"], "line": b["dialogue"], "emotion": b.get("emotion"),
                                                   "place": (b["flat"].get("set") or {}).get("name"), "shot": (b["flat"].get("camera") or {}).get("shot"),
                                                   "move": (b["flat"].get("camera") or {}).get("move"), "who": b["flat"].get("actors") or [],
                                                   "highlight": (b["flat"].get("caption") or {}).get("highlight") or [],
                                                   "graphic": b["flat"].get("graphic"), "tag": b["flat"].get("tag"), "sfx": b["flat"].get("sfx")}
                                                  for b in final.get("scenes") or []]},
            BUILD / "readable_script.md",
            language=s["language"],
        )
    except Exception:
        pass
    factory_assets = asset_factory.resolve_storyboard_assets(sb)
    final["assets"].update(factory_assets)
    final["storyboard"] = {"version": sb["version"], "story_arc": sb["story_arc"], "culture": sb["culture"]}
    for sc, sh in zip(final.get("scenes") or [], sb.get("shots") or []):
        fl = sc["flat"]
        fl["bg_asset_id"] = sh["bg_asset_id"]
        fl["lighting_mood"] = sh["lighting_mood"]
        fl["vignette_strength"] = sh["vignette"]
        fl["foreground_occluders"] = sh["foreground_occluders"]
        fl["npc_rules"] = sh["background_npcs"]
        fl["style_mode"] = cfg.get("style_mode", "lineless")
        fl["caption_style"] = cfg.get("caption_style", "pill")
        if sh.get("insert"):
            fl["insert"] = sh["insert"]
        if sh.get("deadline"):
            fl["deadline"] = sh["deadline"]
        if sh.get("hook_banner"):
            fl["hook_banner"] = sh["hook_banner"]
        if sh.get("stat_pills"):
            fl["stat_pills"] = sh["stat_pills"]
        tier_map = {a["id"]: a for a in sh.get("actors") or []}
        for a in fl.get("actors") or []:
            info = tier_map.get(a.get("id"))
            if info:
                a["tier"] = info["tier"]
                a["gaze_target"] = info["gaze_target"]
                if info["tier"] == "FOCAL_LISTENER" and a.get("action") != info["action"]:
                    a["action"] = info["action"]
    final["writer_note"] = {"your plan": "Your finished plan was used.", "test-fixture": "A test plan was used."}.get(writer_name) or writer.explain()
    final["offline"] = writer_name == "offline-planner"
    if series:
        add_series_card(final, series, len(series["episodes"]) + 1)
    used = {c for b in final["scenes"] for c in b["characters"]} | {b["speaker"] for b in final["scenes"]}
    final["cast"] = [c for c in final["cast"] if c["id"] in used]
    if series and series.get("palette") and not plan:
        final["palette"] = series["palette"]
    manifest = {"run_id": run_id, "version": 8, "engine": "flat", "created": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
                "writer": writer_name, "settings": s, "sources": sources, "review_findings": issues, "channel": channel,
                "custom_script": bool(script), "script_mode": ("plan" if plan else mode) if script else "",
                "series": {"name": series["name"], "slug": series["slug"], "episode": len(series["episodes"]) + 1} if series else {}, **final}
    save_json(BUNDLE / "manifest.json", manifest)
    save_json(BUILD / "script_raw.json", {"story": story, "facts": facts[:20000], "script": script})
    log(f"Plan ready by {writer_name}: '{final['title']}' - {len(final['scenes'])} beats, era {final['era']}, cast: "
        f"{', '.join(c['name'] + (' (remembered)' if c.get('_remembered') else '') for c in final['cast']) or '-'}")
    for b in final["scenes"]:
        f = b["flat"]
        what = f.get("graphic", {}).get("template") or f"{f['set']['name']} {f.get('camera', {}).get('shot', '')}"
        log(f"  {b['scene_id']} {what:24} {b['speaker']:10} {b['dialogue'][:70]}")
    note = final.get("writer_note", "")
    if final.get("offline"):
        warn(note)
    if env("GITHUB_STEP_SUMMARY"):
        with open(env("GITHUB_STEP_SUMMARY"), "a", encoding="utf-8") as fh:
            fh.write(f"## {final['title']}\n\n**Script:** {note}\n\n{len(final['scenes'])} beats, era `{final['era']}`, cast: "
                     f"{', '.join(c['name'] for c in final['cast']) or '-'}\n\n" +
                     ("".join(f"- {x}\n" for x in issues[:12]) if issues else ""))


if __name__ == "__main__":
    main()
