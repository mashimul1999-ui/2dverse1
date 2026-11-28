"""
STEP 1 - The AI director (writer + storyboard artist + set designer + sound designer).

Turns your one-line idea into a complete production plan:
  * research (Wikipedia facts for history / explainer / fact videos, so dates and numbers are real)
  * a beat sheet (hook, build-up, twist, payoff) and then a full shot list
  * the cast (your characters and/or new ones of any age or species), with age-correct voices
  * the locations (sets) where the story really happens, with props and lighting
  * every shot: kind (dialogue / action / establishing / b-roll / motion graphic / map / archival),
    who is in it (1-3 characters), who speaks, the line WITH expressive punctuation and emotion
    segments, body action, facial expression, framing (wide, full body, close-up ...), camera
    movement, props, sound effects with timing, on-screen text and transition
  * YouTube title, description, tags, hashtags, thumbnail idea and the music brief

To get great results even from the smallest free model it works in passes:
  research -> beat sheet -> shot list -> strict self-review & rewrite -> automatic validation/repair.
Writers tried in order: Google Gemini (free key) -> GitHub Models (free) -> offline template.
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import (AGE_GROUPS, ARCHETYPES, CAMERA_MOVES, EMOTIONS, FRAMINGS, GRAPHIC_TEMPLATES,  # noqa: E402
                     MUSIC_MOODS, SFX_TIMING, SHOT_KINDS, SPECIES, STYLE_WORDS, STYLES, TRANSITIONS, VIDEO_TYPES,
                     VOICE_EFFECTS, pick_key)
from common import BUILD, BUNDLE, CHAR_DIR, env, load_config, load_json, log, save_json, warn  # noqa: E402

NARRATED_TYPES = {"history", "explainer", "facts", "motivational"}


# ---------------------------------------------------------------------------
# Settings from the GitHub "Run workflow" form
# ---------------------------------------------------------------------------
def parse_settings() -> dict:
    cfg = load_config()
    duration = env("DURATION_SECONDS", "60")
    try:
        duration_s = max(15, min(600, int(re.sub(r"[^0-9]", "", duration) or 60)))
    except ValueError:
        duration_s = 60
    # order matters: "history" contains the word "story"
    vt_words = {"history": ["history", "documentary"], "explainer": ["explainer", "educat", "lesson"],
                "kids": ["kid", "child"], "facts": ["fact", "list", "top "], "comedy": ["comedy", "skit", "funny"],
                "motivational": ["motivat", "inspir"], "mystery": ["mystery", "spooky", "horror"],
                "story": ["story", "drama"]}
    return {
        "topic": env("STORY_TOPIC", "Mara and Jun open a tiny pizza shop, but their first customer is a very picky robot"),
        "video_type": pick_key(env("VIDEO_TYPE"), vt_words, "story"),
        "duration_seconds": duration_s,
        "format": pick_key(env("VIDEO_FORMAT"), {"shorts": ["9:16", "vertical", "short", "reel", "tiktok"]}, "landscape"),
        "language": env("LANGUAGE", cfg.get("default_language", "English")),
        "cast_mode": pick_key(env("CAST_MODE"), {"mixed": ["mix", "both"],
                                                 "auto": ["ai invents", "auto", "new"]}, "library"),
        "style": pick_key(env("VISUAL_STYLE"), STYLE_WORDS, "cinematic"),
        "render_quality": pick_key(env("RENDER_QUALITY"), {"preview": ["preview", "no gpu"], "draft": ["draft"],
                                                           "high": ["high"]}, "standard"),
        "subtitles": pick_key(env("SUBTITLES"), {"file": ["only", "file only"], "none": ["none", "no subtitles"]}, "burn"),
        "youtube": pick_key(env("YOUTUBE_UPLOAD"), {"private": ["private"], "unlisted": ["unlisted"],
                                                    "public": ["public"]}, "off"),
        "music_source": pick_key(env("MUSIC_SOURCE"), {"builtin": ["built-in", "builtin", "composer"],
                                                       "folder": ["folder", "my music"], "none": ["none", "no music"]}, "ai"),
        "extra_instructions": env("EXTRA_INSTRUCTIONS", ""),
        "smooth_motion": bool(cfg.get("smooth_motion", True)),
        "kaggle_time_budget_hours": float(cfg.get("kaggle_time_budget_hours", 11)),
        "max_gpus": int(cfg.get("max_gpus", 2)),
    }


# ---------------------------------------------------------------------------
# JSON schemas (Gemini structured output)
# ---------------------------------------------------------------------------
S, I, N, B = {"type": "STRING"}, {"type": "INTEGER"}, {"type": "NUMBER"}, {"type": "BOOLEAN"}


def enum(values):
    return {"type": "STRING", "format": "enum", "enum": list(values)}


def arr(item):
    return {"type": "ARRAY", "items": item}


def obj(props: dict, required: list | None = None):
    o = {"type": "OBJECT", "properties": props}
    if required:
        o["required"] = required
    return o


CAST_ITEM = obj({"id": S, "name": S, "gender": enum(["male", "female", "neutral"]), "age": I,
                 "species": enum(SPECIES), "appearance": S, "personality": S, "role": S, "voice_style": S,
                 "voice_effect": enum(VOICE_EFFECTS)},
                ["id", "name", "gender", "age", "species", "appearance", "personality", "role", "voice_effect"])
LOCATION_ITEM = obj({"id": S, "name": S, "description": S, "ambience": S}, ["id", "name", "description", "ambience"])
BRIEF_SCHEMA = obj({
    "logline": S, "hook": S, "beats": arr(obj({"beat": S, "seconds": I}, ["beat", "seconds"])),
    "twist": S, "ending": S, "visual_motifs": arr(S), "locations": arr(LOCATION_ITEM), "cast": arr(CAST_ITEM),
    "music_mood": enum(MUSIC_MOODS), "music_prompt": S},
    ["logline", "hook", "beats", "twist", "ending", "locations", "cast", "music_mood", "music_prompt"])
GRAPHIC = obj({"template": enum(GRAPHIC_TEMPLATES), "title": S, "subtitle": S, "items": arr(S), "labels": arr(S),
               "numbers": arr(N), "year": I, "focus": S, "highlights": arr(S), "icon": S,
               "points": arr(obj({"name": S, "lat": N, "lon": N}, ["name", "lat", "lon"]))}, ["template", "title"])
SHOT_ITEM = obj({
    "kind": enum(SHOT_KINDS), "location": S, "characters": arr(S), "speaker": S, "dialogue": S,
    "delivery": arr(obj({"text": S, "emotion": enum(EMOTIONS)}, ["text", "emotion"])),
    "emotion": enum(EMOTIONS), "action": S, "expression": S, "framing": enum(FRAMINGS), "camera": enum(CAMERA_MOVES),
    "props": arr(S), "image_prompt": S, "motion_prompt": S,
    "sfx": arr(obj({"prompt": S, "timing": enum(SFX_TIMING)}, ["prompt", "timing"])),
    "on_screen_text": S, "graphic": GRAPHIC, "archival_query": S, "transition": enum(TRANSITIONS)},
    ["kind", "location", "characters", "speaker", "dialogue", "emotion", "action", "framing", "camera", "props",
     "image_prompt", "sfx", "transition"])
SCRIPT_SCHEMA = obj({
    "title": S, "description": S, "tags": arr(S), "hashtags": arr(S), "thumbnail_text": S, "thumbnail_idea": S,
    "music_mood": enum(MUSIC_MOODS), "music_prompt": S, "locations": arr(LOCATION_ITEM), "cast": arr(CAST_ITEM),
    "shots": arr(SHOT_ITEM)},
    ["title", "description", "tags", "hashtags", "thumbnail_text", "thumbnail_idea", "music_mood", "music_prompt",
     "locations", "cast", "shots"])


# ---------------------------------------------------------------------------
# LLM access (Gemini first, GitHub Models second)
# ---------------------------------------------------------------------------
def http_json(url: str, payload: dict | None = None, headers: dict | None = None, timeout: int = 240) -> dict:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **(headers or {})},
                                 method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def parse_json_loose(text: str) -> dict:
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        return json.loads(text[start:end + 1])


def version_key(name: str) -> tuple:
    m = re.search(r"(\d+)(?:\.(\d+))?", name)
    major, minor = (int(m.group(1)), int(m.group(2) or 0)) if m else (0, 0)
    stable = 0 if any(t in name for t in ("preview", "exp")) else 1
    tier = 3 if "flash" in name and "lite" not in name else (2 if "pro" in name else (1 if "lite" in name else 0))
    return (major, minor, tier, stable)


class Writer:
    """Remembers which model works and reuses it for every pass."""

    def __init__(self):
        self.key = env("GEMINI_API_KEY")
        self.gh_token = env("GITHUB_TOKEN")
        self.models: list[str] | None = None
        self.used: list[str] = []
        self.dead: set[str] = set()

    # -- Gemini -----------------------------------------------------------
    def gemini_models(self) -> list[str]:
        if self.models is not None:
            return self.models
        names: list[str] = []
        try:
            data = http_json("https://generativelanguage.googleapis.com/v1beta/models?pageSize=1000",
                             headers={"x-goog-api-key": self.key}, timeout=30)
            bad = ("image", "tts", "audio", "live", "embedding", "robotics", "computer", "veo", "imagen", "gemma",
                   "learnlm", "aqa", "native", "thinking-exp", "nano", "banana")
            for m in data.get("models", []):
                n = m.get("name", "").replace("models/", "")
                if "generateContent" in m.get("supportedGenerationMethods", []) and "gemini" in n \
                        and not any(b in n for b in bad):
                    names.append(n)
        except Exception as e:
            warn(f"Could not list Gemini models ({e}); using built-in list")
        if not names:
            names = ["gemini-flash-latest", "gemini-2.5-flash", "gemini-flash-lite-latest"]
        names = sorted(set(names), key=version_key, reverse=True)[:7]
        forced = env("GEMINI_MODEL")
        self.models = ([forced] if forced else []) + names
        return self.models

    def gemini(self, system: str, user: str, schema: dict | None, search: bool = False) -> dict | str | None:
        for model in self.gemini_models():
            if model in self.dead:
                continue
            for variant in ("full", "plain"):
                cfg: dict = {}
                if schema is not None:
                    cfg["responseMimeType"] = "application/json"
                    if variant == "full":
                        cfg["responseSchema"] = schema
                if variant == "full":  # ask for deeper reasoning where the model supports it
                    cfg["thinkingConfig"] = ({"thinkingLevel": "high"} if re.search(r"gemini-[3-9]", model)
                                             else {"thinkingBudget": 4096})
                payload = {"systemInstruction": {"parts": [{"text": system}]},
                           "contents": [{"role": "user", "parts": [{"text": user}]}], "generationConfig": cfg}
                if search:
                    payload["tools"] = [{"google_search": {}}]
                    cfg.pop("responseMimeType", None)
                    cfg.pop("responseSchema", None)
                for attempt in range(3):
                    try:
                        log(f"   Gemini {model} ({variant}{', web search' if search else ''}) try {attempt + 1}")
                        data = http_json(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                         payload, headers={"x-goog-api-key": self.key})
                        parts = data["candidates"][0]["content"]["parts"]
                        text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
                        self.used.append(model)
                        return parse_json_loose(text) if schema is not None else text
                    except urllib.error.HTTPError as e:
                        body = e.read().decode(errors="ignore")[:500]
                        log(f"   Gemini {model}: HTTP {e.code} {body[:200]}")
                        if e.code == 400:
                            break  # try the "plain" variant (some models reject schema/thinking options)
                        if e.code in (403, 404):
                            if "API_KEY" in body.upper() or "PERMISSION" in body.upper() and e.code == 403:
                                self.key = ""
                                return None
                            self.dead.add(model)
                            break
                        if e.code == 429:
                            if "limit: 0" in body or "PerDay" in body:
                                self.dead.add(model)
                                break
                            m = re.search(r'"retryDelay":\s*"(\d+)', body)
                            time.sleep(min(65, int(m.group(1)) + 2) if m else 20 * (attempt + 1))
                            continue
                        time.sleep(6 * (attempt + 1))
                    except Exception as e:
                        log(f"   Gemini {model}: {str(e)[:200]}")
                        time.sleep(4 * (attempt + 1))
                if model in self.dead:
                    break
        return None

    # -- GitHub Models -----------------------------------------------------
    def github(self, system: str, user: str, schema: dict | None, example: str) -> dict | str | None:
        if not self.gh_token:
            return None
        for model in [env("GITHUB_MODEL") or "openai/gpt-4.1", "openai/gpt-4.1-mini", "openai/gpt-4o-mini"]:
            if model in self.dead:
                continue
            for attempt in range(2):
                try:
                    log(f"   GitHub Models {model} try {attempt + 1}")
                    payload = {"model": model, "messages": [
                        {"role": "system", "content": system + (f"\n\nReturn ONLY JSON shaped like:\n{example}" if schema else "")},
                        {"role": "user", "content": user}]}
                    if schema is not None:
                        payload["response_format"] = {"type": "json_object"}
                    data = http_json("https://models.github.ai/inference/chat/completions", payload,
                                     headers={"Authorization": f"Bearer {self.gh_token}"})
                    text = data["choices"][0]["message"]["content"]
                    self.used.append(model)
                    return parse_json_loose(text) if schema is not None else text
                except urllib.error.HTTPError as e:
                    log(f"   GitHub Models {model}: HTTP {e.code} {e.read().decode(errors='ignore')[:200]}")
                    if e.code in (400, 401, 403, 404, 413):
                        self.dead.add(model)
                        break
                    time.sleep(15 * (attempt + 1))
                except Exception as e:
                    log(f"   GitHub Models {model}: {str(e)[:200]}")
                    time.sleep(5)
        return None

    def ask(self, system: str, user: str, schema: dict | None = None, example: str = "", search: bool = False):
        out = None
        if self.key:
            out = self.gemini(system, user, schema, search=search)
            if out is None and search:
                out = self.gemini(system, user, schema, search=False)
        if out is None:
            out = self.github(system, user, schema, example)
        return out


# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------
TTS_RULES = """DIALOGUE IS READ BY A TEXT-TO-SPEECH VOICE, so write it for the ear:
- Use punctuation to direct the performance: commas for short breaths, '...' for hesitation or trailing off,
  an em dash (—) for interruptions or sudden turns, '!' for energy, '?' for real questions, short sentences for impact.
- Write numbers, dates, symbols and abbreviations the way they are SPOKEN ("nineteen forty-five", "ten percent",
  "Doctor Lee"), no emojis, no ALL-CAPS words, no stage directions inside the words.
- Natural spoken language: contractions, interjections ("Oh!", "Wait...", "Hmm,", "Wow!"), people interrupting.
- When the feeling changes inside one line, split it into 'delivery' segments, e.g.
  [{"text": "We did it!", "emotion": "excited"}, {"text": "But... where is the cat?", "emotion": "worried"}]."""

VISUAL_RULES = """VISUAL DIRECTION (this decides how good the video looks):
- PUT CHARACTERS WHERE THE STORY HAPPENS, doing what their role does: a chef cooks at the stove in a busy restaurant
  kitchen, a waiter carries plates between tables in the dining room, a pilot sits in a cockpit, a farmer works in a
  field. Every location must be specific, visual and fit the topic (era, culture, weather, time of day).
- Vary the FRAMING like a real film: open each new location with an 'establishing' or 'wide' shot, use 'full-body'
  for physical action and entrances, 'medium' for conversation, 'two-shot' when two characters interact, 'close-up'
  for punchlines, emotions and reactions, 'insert' for close-ups of important props, 'over-the-shoulder' in arguments.
- Give most shots a CAMERA MOVE that serves the moment (slow push-in for tension or revelations, pull-out to reveal,
  pan/tracking to follow movement, orbit for heroic moments, handheld for chaos). Use 'static' rarely.
- 'action' = big, readable body movement (walks in, slams the table, spins the pizza dough, drops a plate, hugs,
  points, jumps back); 'expression' = a strong facial expression. Characters should feel ALIVE, never stiff.
- 'props' = 1-4 concrete story objects visible in the frame (pizza peel, steaming pizza, order notepad, smartphone).
- 'image_prompt' (English) = a complete, vivid description of the frame as a film still: who is where, pose,
  expression, props, background details, lighting, colours. Mention every character in the shot by name.
- 'characters' = who is VISIBLE (1-3 ids). Use 2-3 characters together in two-shots / group shots whenever they share
  a moment. 'speaker' = who talks (a cast id, "narrator", or "none"). For a reaction shot the speaker is off screen.
- SOUND EFFECTS: whenever something makes a noise, add an 'sfx' with a precise, physical description and timing:
  "ceramic plate falls and shatters on a tile floor" (timing: middle), "door creaks open", "footsteps on wooden floor",
  "whoosh" for fast moves, "crowd gasps", "phone vibrates on a table", "oven door clanks shut". Also add subtle
  ones for comedy (boing, record scratch) and mood (distant thunder). Use 'throughout' for continuous sounds.
- 'transition': mostly 'cut'; 'whip' or 'flash' for energetic jumps, 'fade' for time passing."""

GRAPHIC_RULES = "MOTION GRAPHICS ('graphic' / 'map' shots) - available templates:\n" + "\n".join(
    f"  - {k}: {v}" for k, v in GRAPHIC_TEMPLATES.items()) + """
- Graphics are narrated (speaker "narrator") and must contain REAL data. Keep text short (max ~6 words per item).
- 'map' shots: set graphic.template = "map", graphic.year (negative for BC), graphic.focus (region, e.g. "Europe",
  "Bengal", "Mediterranean"), graphic.highlights = names of states/empires AS THEY WERE CALLED IN THAT YEAR, and
  graphic.points = important cities/battles with real latitude/longitude.
- 'archival' shots show real historical paintings/photos: set 'archival_query' to a precise Wikimedia Commons search
  (e.g. "Battle of Plassey 1757 painting"). Use them for real people and events.
- 'on_screen_text' = an optional short caption (a date, a place name, a key word) shown on top of the shot."""


def build_cast_text(s: dict, library: dict) -> str:
    if s["cast_mode"] == "auto":
        return ("CAST: invent the characters the story needs (usually 2-4; documentaries may have historical figures "
                'and a narrator). Use ids "c1", "c2", ... Give each a vivid, specific HEAD-TO-TOE appearance (age, face, '
                "hair, body type, outfit and colours, era-correct clothing) so an artist can draw them consistently. Any "
                "age (child, teen, adult, elder) and any species (human, animal, robot, creature, mascot) is allowed. "
                f"Ideas: {', '.join(ARCHETYPES[:30])} ...")
    lines = [f'- id "{c["id"]}": {c["name"]}, {c.get("gender", "")}, age {c.get("age", "adult")}, '
             f'{c.get("species", "human")}. Looks: {c.get("appearance", "")}. Personality: {c.get("personality", "")}'
             for c in library["characters"]]
    extra = ("You may add up to 2 extra minor characters (ids \"x1\", \"x2\") if the story needs them (customer, "
             "boss, pet ...)." if s["cast_mode"] in ("library", "mixed") else "")
    return ("CAST - the main characters are (copy them into 'cast' unchanged, but you may give them a 'role' that fits "
            "this story, e.g. chef or waiter):\n" + "\n".join(lines) + "\n" + extra +
            "\nPlace them in locations that fit THIS story (not their old photo background).")


def shot_count(s: dict) -> int:
    usable = s["duration_seconds"] - 6
    per = 5.0 if s["video_type"] in NARRATED_TYPES else 4.2
    return max(4, min(70, round(usable / per)))


def base_rules(s: dict, library: dict) -> str:
    vt = VIDEO_TYPES[s["video_type"]]
    return f"""You are an award-winning director, screenwriter and editor of viral YouTube videos.
VIDEO TYPE: {vt['label']} - {vt['guide']}
Target length: {s['duration_seconds']} seconds = about {shot_count(s)} shots. Shot mix: {vt['shot_mix']}
Narration: {vt['narration']}. Spoken language: {s['language']} (all dialogue, title, description, thumbnail text,
on-screen text and graphic text in {s['language']}; image/motion/sfx prompts always in English).
Visual style: {s['style']} ({STYLES[s['style']]}). Format: {'vertical 9:16 Shorts - keep subjects centered' if s['format'] == 'shorts' else 'landscape 16:9'}.
{build_cast_text(s, library)}
Family friendly. Never depict real living celebrities or politicians. Historical figures are fine."""


def research(s: dict, writer: Writer) -> tuple[str, list[str]]:
    if s["video_type"] not in NARRATED_TYPES | {"kids"}:
        return "", []
    from research import fact_pack
    text, sources = fact_pack(s["topic"])
    log(f"Research: {len(text)} characters from {len(sources)} Wikipedia article(s)")
    if writer.key:
        sys_p = ("You are a meticulous fact-checker and researcher. Produce a compact FACT SHEET (max 350 words) for a "
                 "short video: key dates, places (with latitude/longitude for maps), names, numbers and 8-12 "
                 "surprising but TRUE facts. Only include facts you are confident about; mark anything uncertain.")
        user = f"Topic: {s['topic']}\n\nReference material from Wikipedia:\n{text[:9000]}"
        sheet = writer.ask(sys_p, user, None, search=True)
        if isinstance(sheet, str) and len(sheet) > 200:
            return sheet + "\n\nSOURCE EXCERPTS:\n" + text[:4000], sources
    return text, sources


def make_brief(s: dict, library: dict, facts: str, writer: Writer) -> dict | None:
    system = base_rules(s, library) + "\n\nFirst plan the episode. Return the beat sheet, the locations (sets) with rich " \
        "visual descriptions incl. props, lighting and era, the cast, the music mood and a detailed music prompt " \
        "(instruments, tempo, feel; instrumental only)."
    user = f"Episode idea: {s['topic']}\n" + (f"Creator's wishes: {s['extra_instructions']}\n" if s["extra_instructions"] else "")
    if facts:
        user += f"\nFACTS YOU MUST RESPECT:\n{facts[:9000]}"
    out = writer.ask(system, user, BRIEF_SCHEMA, json.dumps({"logline": "", "hook": "", "beats": [{"beat": "", "seconds": 5}],
                                                               "twist": "", "ending": "", "locations": [], "cast": [],
                                                               "music_mood": "uplifting", "music_prompt": ""}))
    return out if isinstance(out, dict) else None


EXAMPLE_SHOTS = [
    {"kind": "establishing", "location": "kitchen", "characters": [], "speaker": "none", "dialogue": "",
     "emotion": "neutral", "action": "steam rises from the wood-fired oven", "framing": "wide", "camera": "slow push-in",
     "props": ["wood-fired oven", "flour sacks", "hanging copper pans"],
     "image_prompt": "Wide shot of a small, busy Neapolitan pizza kitchen at night, glowing wood-fired oven, flour dust in warm light, copper pans hanging",
     "sfx": [{"prompt": "crackling wood fire and kitchen bustle", "timing": "throughout"}], "transition": "fade"},
    {"kind": "dialogue", "location": "kitchen", "characters": ["c1"], "speaker": "c1",
     "dialogue": "Okay... deep breath. The robot ordered — wait for it — a pizza with NO cheese?!",
     "delivery": [{"text": "Okay... deep breath.", "emotion": "nervous"},
                  {"text": "The robot ordered — wait for it — a pizza with no cheese?!", "emotion": "shocked"}],
     "emotion": "shocked", "action": "Mara slaps the order ticket onto the counter and throws her hands up",
     "expression": "eyes wide, jaw dropped", "framing": "medium", "camera": "slow push-in",
     "props": ["order ticket", "pizza peel"], "image_prompt": "Medium shot of Mara in a flour-dusted apron at the steel counter, slapping an order ticket down, eyes wide, oven glowing behind her",
     "sfx": [{"prompt": "palm slaps a metal counter", "timing": "start"}], "transition": "cut"},
    {"kind": "action", "location": "dining_room", "characters": ["c2", "c3"], "speaker": "none", "dialogue": "",
     "emotion": "scared", "action": "Jun trips while serving, the plate flies off the tray and shatters as the robot watches",
     "framing": "full-body", "camera": "handheld", "props": ["tray", "ceramic plate", "pizza slice"],
     "image_prompt": "Full-body shot in a cosy pizzeria dining room: Jun the waiter stumbling mid-step, a plate sliding off his tray toward the floor, a shiny retro robot customer at a checkered table staring",
     "sfx": [{"prompt": "ceramic plate falls and shatters on a tile floor", "timing": "middle"}], "transition": "whip"},
]


def make_script(s: dict, library: dict, facts: str, brief: dict | None, writer: Writer) -> dict | None:
    n = shot_count(s)
    system = "\n\n".join([base_rules(s, library), TTS_RULES, VISUAL_RULES,
                          GRAPHIC_RULES if s["video_type"] in NARRATED_TYPES | {"kids"} else
                          "Graphics: at most 1 'graphic' shot (e.g. a title or a time-jump caption).",
                          f"Write EXACTLY about {n} shots. Example of the quality expected (style only, different story):\n"
                          + json.dumps(EXAMPLE_SHOTS, ensure_ascii=False)])
    user = f"Episode idea: {s['topic']}\n" + (f"Creator's wishes: {s['extra_instructions']}\n" if s["extra_instructions"] else "")
    if brief:
        user += "\nAPPROVED PLAN (follow it, keep its locations and cast ids):\n" + json.dumps(brief, ensure_ascii=False)[:9000]
    if facts:
        user += f"\n\nFACTS YOU MUST RESPECT (do not invent dates or numbers):\n{facts[:8000]}"
    user += "\n\nNow write the complete episode as JSON: title, description, tags, hashtags, thumbnail_text, " \
            "thumbnail_idea (who is on the thumbnail and with what exaggerated expression), music_mood, music_prompt, " \
            "locations, cast, shots."
    out = writer.ask(system, user, SCRIPT_SCHEMA, json.dumps({"title": "", "description": "", "tags": [], "hashtags": [],
                                                                "thumbnail_text": "", "thumbnail_idea": "", "music_mood": "",
                                                                "music_prompt": "", "locations": [], "cast": [],
                                                                "shots": EXAMPLE_SHOTS[:1]}))
    return out if isinstance(out, dict) and out.get("shots") else None


REVIEW_CHECKLIST = """CHECKLIST - fix every failure:
1. Shot 1 is a strong HOOK (question, shock, mystery or funny moment) within 3 seconds.
2. Clear story arc / logical explanation, a twist or reveal, and a satisfying ending or punchline. No filler lines.
3. Every line is punctuated for expressive text-to-speech (commas, '...', '—', '!', '?'), numbers written as spoken,
   no stage directions in dialogue; emotional changes use 'delivery' segments.
4. Characters are in locations that fit the story and their role, doing role-appropriate actions with props.
5. Framing variety (establishing/wide, full-body, medium, two-shot, close-up, insert) and purposeful camera moves.
6. Several shots show 2-3 characters together when they interact.
7. Every noisy action has a precise sound effect with correct timing.
8. Big expressive body language and facial expressions - nothing stiff.
9. Graphics (if any) contain real, correct data; maps have the right year, region and era-correct names.
10. Title is irresistible but honest (max 70 characters); description hooks without spoiling; 10-15 tags.
11. Roughly the requested number of shots and length; children/teens/elders have correct ages in 'cast'."""


def review_script(s: dict, library: dict, script: dict, issues: list[str], facts: str, writer: Writer) -> dict | None:
    system = base_rules(s, library) + "\n\n" + TTS_RULES + "\n\n" + VISUAL_RULES + "\n\nYou are now the STRICT SCRIPT " \
        "EDITOR. Improve the episode so it would go viral, then return the COMPLETE improved JSON in exactly the same " \
        "structure (all fields, all shots).\n" + REVIEW_CHECKLIST
    user = "EPISODE JSON:\n" + json.dumps(script, ensure_ascii=False)[:30000]
    if issues:
        user += "\n\nAUTOMATIC CHECKER FOUND THESE PROBLEMS (fix them):\n- " + "\n- ".join(issues[:25])
    if facts:
        user += f"\n\nFACTS (do not contradict):\n{facts[:5000]}"
    out = writer.ask(system, user, SCRIPT_SCHEMA, "same structure as the input JSON")
    if isinstance(out, dict) and len(out.get("shots") or []) >= max(3, len(script.get("shots", [])) // 2):
        return out
    return None


# ---------------------------------------------------------------------------
# Offline template (never fails)
# ---------------------------------------------------------------------------
def write_offline(s: dict, library: dict, facts: str) -> dict:
    topic = s["topic"].rstrip(".")
    n = shot_count(s)
    if s["video_type"] in NARRATED_TYPES:
        sentences = [x.strip() for x in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", facts or "")) if 40 < len(x) < 220][:n]
        if not sentences:
            sentences = [f"Today we look at {topic}.", "It is a story with surprising twists.",
                         "Here are the key moments you need to know.", "And the ending changes everything."]
        years = [int(y) for y in re.findall(r"\b(1[0-9]{3}|20[0-2][0-9])\b", facts or "")][:6]
        shots = [{"kind": "graphic", "speaker": "narrator", "dialogue": sentences[0], "emotion": "mysterious",
                  "graphic": {"template": "title", "title": topic[:60], "subtitle": ""}, "transition": "fade"}]
        for i, sent in enumerate(sentences[1:], 1):
            if i % 4 == 1 and years:
                shots.append({"kind": "map", "speaker": "narrator", "dialogue": sent, "emotion": "serious",
                              "graphic": {"template": "map", "title": topic[:40], "year": years[0], "focus": "World"}})
            elif i % 4 == 2 and len(years) >= 2:
                shots.append({"kind": "graphic", "speaker": "narrator", "dialogue": sent, "emotion": "serious",
                              "graphic": {"template": "timeline", "title": topic[:40], "labels": [str(y) for y in years[:4]],
                                          "items": [f"{topic[:20]}" for _ in years[:4]]}})
            elif i % 4 == 3:
                shots.append({"kind": "graphic", "speaker": "narrator", "dialogue": sent, "emotion": "neutral",
                              "graphic": {"template": "kinetic", "title": sent[:70], "items": sent.split()[:2]}})
            else:
                shots.append({"kind": "broll", "location": "loc1", "speaker": "narrator", "dialogue": sent,
                              "emotion": "neutral", "framing": "wide", "camera": "slow push-in",
                              "image_prompt": f"Cinematic illustration of: {sent[:160]}"})
        return {"title": topic[:70].title(), "description": f"The story of {topic}, explained.",
                "tags": topic.lower().split()[:10], "hashtags": ["#history", "#explained", "#facts"],
                "thumbnail_text": "The Real Story", "music_mood": "epic", "music_prompt": "",
                "locations": [{"id": "loc1", "name": topic[:40], "description": f"A setting that illustrates {topic}",
                               "ambience": "soft wind"}], "cast": [], "shots": shots}
    if s["cast_mode"] == "auto":
        cast = [{"id": "c1", "name": "Nova", "gender": "female", "age": 28, "species": "human", "role": "chef",
                 "personality": "bold, curious", "appearance": "young woman, short curly red hair, green eyes, white chef jacket, checkered trousers, red sneakers"},
                {"id": "c2", "name": "Theo", "gender": "male", "age": 15, "species": "human", "role": "helper",
                 "personality": "cautious, funny", "appearance": "lanky teenage boy, messy brown hair, round glasses, blue hoodie, jeans, white sneakers"}]
    else:
        cast = [dict(c) for c in library["characters"][:2]]
    a, b = cast[0]["id"], cast[-1]["id"]
    loc = [{"id": "set1", "name": "Main set", "ambience": "quiet room tone",
            "description": f"A warm, detailed place that fits the story about {topic}, with relevant props"}]
    L = [
        ("establishing", [], "none", "", "neutral", "wide", "slow push-in", "", "cut"),
        ("dialogue", [a], a, f"Okay... promise you won't laugh. It's about this: {topic}!", "nervous", "medium", "slow push-in", "", "cut"),
        ("dialogue", [b], b, "I'm already smiling. That's... never a good sign.", "amused", "close-up", "static", "", "cut"),
        ("dialogue", [a, b], a, "I'm serious! This could change everything — for both of us.", "excited", "two-shot", "orbit", "", "cut"),
        ("action", [b], "none", "", "surprised", "full-body", "handheld", "a glass falls and shatters on the floor", "whip"),
        ("dialogue", [b], b, "Fine. Walk me through it... slowly.", "sarcastic", "medium", "slow push-in", "", "cut"),
        ("dialogue", [a], a, "Step one: we stop overthinking. Step two: we just try it!", "confident", "medium", "pan right", "", "cut"),
        ("dialogue", [b], b, "And step three?", "worried", "close-up", "slow push-in", "", "cut"),
        ("dialogue", [a, b], a, "Step three... is where you trust me.", "happy", "two-shot", "pull-out", "", "fade"),
    ]
    shots = []
    for kind, chars, spk, line, emo, fr, cam, sfx, tr in (L * 8)[:n]:
        shots.append({"kind": kind, "location": "set1", "characters": chars, "speaker": spk, "dialogue": line,
                      "emotion": emo, "framing": fr, "camera": cam, "transition": tr,
                      "action": "expressive gestures", "sfx": [{"prompt": sfx, "timing": "middle"}] if sfx else []})
    return {"title": topic[:70].title(), "description": f"A short animated story about {topic}.",
            "tags": topic.lower().split()[:10], "hashtags": ["#animation", "#shorts", "#story"],
            "thumbnail_text": "You Won't Believe It", "music_mood": "comedic", "music_prompt": "",
            "locations": loc, "cast": cast, "shots": shots}


# ---------------------------------------------------------------------------
# Clean-up, validation and routing
# ---------------------------------------------------------------------------
EMOJI = re.compile("[\U0001F000-\U0001FFFF☀-➿️]")


def clean_line(text: str, names: list[str]) -> str:
    t = str(text or "")
    t = re.sub(r"\([^)]*\)|\[[^\]]*\]|\*[^*]*\*", " ", t)
    for n in names:
        t = re.sub(rf"^\s*{re.escape(n)}\s*:\s*", "", t, flags=re.I)
    t = EMOJI.sub("", t).replace('"', "").replace("“", "").replace("”", "")
    t = re.sub(r"\b([A-Z]{3,})\b", lambda m: m.group(1).capitalize() if m.group(1) not in ("NASA", "USA", "UK", "UN") else m.group(1), t)
    t = t.replace("&", " and ").replace("%", " percent")
    return re.sub(r"\s+", " ", t).strip()


def word_count(text: str) -> int:
    words = len(text.split())
    return max(words, len(re.sub(r"\s", "", text)) // 2 if words <= 2 else words)


def fuzzy(value, options: list[str], default: str) -> str:
    raw = str(value or "").lower().strip()
    if raw in options:
        return raw
    v = raw.replace("_", "-")
    if v in options:
        return v
    if raw.replace("-", "_") in options:
        return raw.replace("-", "_")
    for o in options:
        if v and (o.startswith(v[:5]) or v in o or o in v):
            return o
    return default


def age_group(age: int) -> str:
    return "child" if age < 13 else "teen" if age < 18 else "elder" if age >= 62 else "adult"


def norm_id(raw, fallback: str) -> str:
    return re.sub(r"[^a-z0-9_]", "", str(raw or "").lower().replace("-", "_")) or fallback


def normalize(story: dict, s: dict, library: dict) -> tuple[dict, list[str]]:
    issues: list[str] = []
    # ---- cast
    cast, seen = [], set()
    if s["cast_mode"] in ("library", "mixed"):
        for c in library["characters"]:
            cast.append(dict(c))
            seen.add(c["id"])
    roles = {norm_id(c.get("id"), ""): c for c in story.get("cast") or []}
    for c in cast:  # adopt roles the writer gave to library characters
        if c["id"] in roles and roles[c["id"]].get("role"):
            c["role"] = str(roles[c["id"]]["role"])[:40]
    max_new = 5 if s["cast_mode"] == "auto" else 2
    for i, c in enumerate(story.get("cast") or []):
        cid = norm_id(c.get("id"), f"c{i + 1}")
        if cid in seen or max_new <= 0:
            continue
        seen.add(cid)
        max_new -= 1
        try:
            age = int(c.get("age") or 30)
        except (TypeError, ValueError):
            age = 30
        cast.append({"id": cid, "name": str(c.get("name") or cid.title())[:40],
                     "gender": fuzzy(c.get("gender"), ["male", "female", "neutral"], "male"), "age": age,
                     "species": fuzzy(c.get("species"), SPECIES, "human"),
                     "appearance": str(c.get("appearance") or "a friendly person")[:600],
                     "personality": str(c.get("personality") or "")[:200], "role": str(c.get("role") or "")[:40],
                     "voice_style": str(c.get("voice_style") or "")[:120],
                     "voice_effect": fuzzy(c.get("voice_effect"), VOICE_EFFECTS, "none")})
    for c in cast:
        try:
            c["age"] = int(c.get("age") or 30)
        except (TypeError, ValueError):
            c["age"] = 30
        c.setdefault("species", "human")
        c.setdefault("voice_effect", "none")
        c["age_group"] = c.get("age_group") if c.get("age_group") in AGE_GROUPS else age_group(c["age"])
        if c["species"] in ("robot", "creature") and c["age_group"] == "child":
            c["age_group"] = "adult"  # a robot's "age" is not a child's voice; effects handle the sound
    ids = [c["id"] for c in cast]
    by_name = {c["name"].lower(): c["id"] for c in cast}
    names = [c["name"] for c in cast] + ["Narrator"]

    # ---- locations
    locs, lseen = [], set()
    for i, l in enumerate(story.get("locations") or []):
        lid = norm_id(l.get("id"), f"loc{i + 1}")
        if lid in lseen:
            continue
        lseen.add(lid)
        locs.append({"id": lid, "name": str(l.get("name") or lid)[:60],
                     "description": str(l.get("description") or l.get("name") or "")[:700],
                     "ambience": str(l.get("ambience") or "")[:200]})
    if not locs:
        locs = [{"id": "set1", "name": "Main set", "description": library.get("setting", "a detailed, story-appropriate place"),
                 "ambience": "quiet room tone"}]
    loc_ids = [l["id"] for l in locs]

    def who(x: str, default: str) -> str:
        w = str(x or "").strip()
        if w.lower() in ("narrator", "voiceover", "voice-over", "voice over"):
            return "narrator"
        if w.lower() in ("none", "", "nobody", "-"):
            return default
        k = norm_id(w, "")
        if k in ids:
            return k
        return by_name.get(w.lower(), default)

    # ---- shots
    shots = []
    for idx, raw in enumerate(story.get("shots") or story.get("scenes") or []):
        kind = fuzzy(raw.get("kind"), SHOT_KINDS, "dialogue")
        chars = []
        for x in raw.get("characters") or []:
            k = who(x, "")
            if k in ids and k not in chars:
                chars.append(k)
        chars = chars[:3]
        speaker = who(raw.get("speaker"), "none")
        delivery = []
        for seg in raw.get("delivery") or []:
            t = clean_line(seg.get("text", ""), names)
            if t:
                delivery.append({"text": t, "emotion": fuzzy(seg.get("emotion"), EMOTIONS, "neutral")})
        dialogue = " ".join(d["text"] for d in delivery) if delivery else clean_line(raw.get("dialogue", ""), names)
        if dialogue and speaker == "none":
            speaker = chars[0] if chars else "narrator"
        if not dialogue:
            speaker = "none"
        if kind == "dialogue" and not chars and speaker in ids:
            chars = [speaker]
        if kind in ("dialogue", "action") and not chars:
            kind = "broll"
        g = raw.get("graphic") or {}
        if kind in ("graphic", "map") or (g and g.get("template") and kind not in ("dialogue", "action")):
            template = "map" if kind == "map" else fuzzy(g.get("template"), list(GRAPHIC_TEMPLATES), "title")
            kind = "map" if template == "map" else "graphic"
            def nums(v):
                out = []
                for x in v or []:
                    try:
                        out.append(float(x))
                    except (TypeError, ValueError):
                        pass
                return out
            year = g.get("year")
            try:
                year = int(year) if year not in (None, "") else None
            except (TypeError, ValueError):
                year = None
            g = {"template": template, "title": clean_line(g.get("title", ""), [])[:120],
                 "subtitle": clean_line(g.get("subtitle", ""), [])[:160],
                 "items": [clean_line(x, [])[:80] for x in (g.get("items") or []) if str(x).strip()][:8],
                 "labels": [str(x)[:30] for x in (g.get("labels") or [])][:10], "numbers": nums(g.get("numbers"))[:10],
                 "year": year, "focus": str(g.get("focus") or "")[:60],
                 "highlights": [str(x)[:60] for x in (g.get("highlights") or [])][:8],
                 "points": [p for p in (g.get("points") or []) if isinstance(p, dict) and "lat" in p and "lon" in p][:8],
                 "icon": EMOJI.findall(str(g.get("icon") or ""))[0] if EMOJI.findall(str(g.get("icon") or "")) else ""}
            if template == "map" and g["year"] is None:
                issues.append(f"shot {idx + 1}: map without a year")
        else:
            g = None
        location = norm_id(raw.get("location"), "")
        if location not in loc_ids:
            location = loc_ids[0]
        framing = fuzzy(raw.get("framing"), FRAMINGS, "medium")
        if len(chars) >= 2 and framing in ("close-up", "medium-close"):
            framing = "two-shot"
        sfx = []
        for x in raw.get("sfx") or []:
            if isinstance(x, dict) and str(x.get("prompt", "")).strip():
                sfx.append({"prompt": str(x["prompt"])[:160], "timing": fuzzy(x.get("timing"), SFX_TIMING, "middle")})
        shot = {
            "kind": kind, "location": location, "characters": chars, "speaker": speaker, "dialogue": dialogue,
            "delivery": delivery, "emotion": fuzzy(raw.get("emotion"), EMOTIONS, "neutral"),
            "action": str(raw.get("action") or "")[:300], "expression": str(raw.get("expression") or "")[:160],
            "framing": framing, "camera": fuzzy(raw.get("camera"), CAMERA_MOVES, "slow push-in"),
            "props": [str(p)[:60] for p in (raw.get("props") or [])][:5],
            "image_prompt": str(raw.get("image_prompt") or "")[:900], "motion_prompt": str(raw.get("motion_prompt") or "")[:400],
            "sfx": sfx[:4], "on_screen_text": clean_line(raw.get("on_screen_text", ""), [])[:70], "graphic": g,
            "archival_query": str(raw.get("archival_query") or "")[:120],
            "transition": fuzzy(raw.get("transition"), TRANSITIONS, "cut"),
        }
        if kind == "archival" and not shot["archival_query"]:
            shot["archival_query"] = shot["image_prompt"][:100] or s["topic"]
        # very long lines -> split in two shots (second one becomes a closer framing)
        if word_count(dialogue) > 34 and not delivery:
            parts = re.split(r"(?<=[.!?…])\s+", dialogue)
            half = max(1, len(parts) // 2)
            first, second = " ".join(parts[:half]), " ".join(parts[half:])
            if second:
                shots.append({**shot, "dialogue": first})
                shot = {**shot, "dialogue": second, "sfx": [], "transition": "cut",
                        "framing": "close-up" if framing not in ("close-up", "insert") and len(chars) == 1 else framing}
        shots.append(shot)
        if kind in ("dialogue", "action") and not shot["props"]:
            issues.append(f"shot {idx + 1}: no props listed")
        if kind == "dialogue" and not dialogue:
            issues.append(f"shot {idx + 1}: dialogue shot without a line")
    if len(shots) < 3:
        raise ValueError("the script had fewer than 3 usable shots")
    if shots[0]["speaker"] == "none" and len(shots) > 1 and shots[1]["dialogue"] and s["video_type"] in NARRATED_TYPES:
        issues.append("shot 1 has no spoken hook")
    framings = {sh["framing"] for sh in shots if sh["characters"]}
    if len(framings) < 3 and len(shots) > 6:
        issues.append("too little framing variety - use wide, full-body, medium, two-shot and close-up")
    if s["video_type"] in ("story", "comedy", "kids", "mystery") and not any(len(sh["characters"]) > 1 for sh in shots):
        issues.append("no shot shows two characters together")
    for i, sh in enumerate(shots, 1):
        sh["scene_id"] = f"s{i:02d}"
        sh["route"] = route_for(sh)

    tags = [re.sub(r"[<>,#]", "", str(t)).strip()[:30] for t in (story.get("tags") or []) if str(t).strip()]
    hashtags = ["#" + re.sub(r"[^\w]", "", str(h)) for h in (story.get("hashtags") or []) if str(h).strip()][:5]
    title = re.sub(r"<[^>]*>|[<>]", "", str(story.get("title") or s["topic"]))[:95].strip()
    return {
        "title": title, "description": str(story.get("description") or "")[:3000], "tags": tags[:20],
        "hashtags": hashtags, "thumbnail_text": clean_line(story.get("thumbnail_text") or title, [])[:40],
        "thumbnail_idea": str(story.get("thumbnail_idea") or "")[:300],
        "music_mood": fuzzy(story.get("music_mood"), MUSIC_MOODS, VIDEO_TYPES[s["video_type"]]["music"]),
        "music_prompt": str(story.get("music_prompt") or "")[:400],
        "locations": locs, "cast": cast, "scenes": shots,
    }, issues


def route_for(sh: dict) -> str:
    """Which engine animates the shot."""
    if sh["kind"] in ("graphic", "map"):
        return "graphic"
    if sh["kind"] == "archival":
        return "archival"
    talking_on_screen = sh["speaker"] in sh["characters"] and sh["dialogue"]
    if (sh["kind"] == "dialogue" and talking_on_screen and len(sh["characters"]) == 1
            and sh["framing"] in ("medium", "medium-close", "close-up", "over-the-shoulder")):
        return "s2v"  # lip-sync engine
    return "i2v"      # motion + camera-move engine


# ---------------------------------------------------------------------------
# Prompts for the GPU (image painter, video engines)
# ---------------------------------------------------------------------------
FRAMING_TEXT = {
    "extreme-wide": "extreme wide shot, tiny figures in a vast environment", "wide": "wide shot showing the whole scene",
    "full-body": "full-body shot, characters visible from head to toe", "medium": "medium shot from the waist up",
    "medium-close": "medium close-up from the chest up", "close-up": "close-up on the face and shoulders",
    "over-the-shoulder": "over-the-shoulder shot", "two-shot": "two-shot, both characters clearly visible interacting",
    "insert": "insert close-up of an important object",
}
CAMERA_TEXT = {
    "static": "locked-off camera", "slow push-in": "the camera slowly dollies in toward the subject",
    "pull-out": "the camera slowly pulls back to reveal the scene", "pan left": "the camera pans smoothly to the left",
    "pan right": "the camera pans smoothly to the right", "tilt up": "the camera tilts up", "tilt down": "the camera tilts down",
    "orbit": "the camera orbits around the subject", "tracking": "the camera tracks alongside the moving subject",
    "handheld": "handheld camera with natural shake", "crane up": "the camera cranes up and rises above the scene",
    "dolly zoom": "dramatic dolly zoom",
}
FACE = {
    "neutral": "relaxed natural expression", "happy": "warm genuine smile", "excited": "wide eyes, huge energetic smile",
    "amused": "playful smirk", "laughing": "laughing out loud, head tilted back", "sad": "sad downcast eyes",
    "crying": "teary eyes, trembling lips", "angry": "furrowed brows, clenched jaw", "furious": "furious red face, shouting",
    "scared": "fearful wide eyes", "terrified": "terrified, mouth open in panic", "surprised": "raised eyebrows, open mouth",
    "shocked": "jaw dropped in shock", "confused": "puzzled frown, head tilted", "serious": "focused serious look",
    "sarcastic": "deadpan look, one raised eyebrow", "whispering": "leaning close, secretive look",
    "worried": "anxious frown", "confident": "confident grin, chin up", "tender": "soft caring gaze",
    "proud": "proud beaming smile", "disgusted": "disgusted grimace", "bored": "bored half-closed eyes",
    "nervous": "nervous smile, darting eyes", "hopeful": "hopeful bright eyes", "shouting": "shouting with wide-open mouth",
    "mysterious": "mysterious half-smile",
}


def char_desc(c: dict) -> str:
    kind = "" if c.get("species", "human") == "human" else f"{c['species']} "
    role = f", {c['role']}" if c.get("role") else ""
    return f"{c['name']} ({kind}{c.get('age', '')} y/o{role}: {c.get('appearance', '')})"


def keyframe_prompt(sh: dict, cast: dict, locs: dict, style: str, fmt: str) -> str:
    loc = locs.get(sh["location"], {})
    who = [cast[c] for c in sh["characters"] if c in cast]
    refs = [f"{c['name']} is the character shown in reference image {i + 1}" for i, c in enumerate(who)]
    parts = [STYLES[style], FRAMING_TEXT.get(sh["framing"], "")]
    parts.append(sh["image_prompt"] or f"{', '.join(char_desc(c) for c in who)} {sh['action']}")
    if who:
        parts.append("Characters: " + "; ".join(char_desc(c) for c in who))
        parts.append(". ".join(refs) + ". Keep their faces, hairstyles, body shapes and outfits exactly as in the references")
        parts.append("Expressions: " + (sh["expression"] or FACE.get(sh["emotion"], "")))
        parts.append("Pose and action: " + (sh["action"] or "natural lively pose"))
    if sh["props"]:
        parts.append("Visible props: " + ", ".join(sh["props"]))
    if loc:
        parts.append(f"Location: {loc['name']} - {loc['description']}")
    parts.append(("Vertical 9:16 composition, subjects centered" if fmt == "shorts" else "Cinematic 16:9 composition")
                 + ", rich background detail, coherent lighting, sharp focus, no text, no captions, no watermark")
    return ". ".join(p.strip(". ") for p in parts if p)


def motion_prompt(sh: dict, cast: dict, style: str) -> str:
    who = [cast[c] for c in sh["characters"] if c in cast]
    names = " and ".join(c["name"] for c in who) or "The scene"
    if sh["route"] == "s2v":
        talk = ("talking expressively to someone just off camera with clear lip movements, lively eyebrows and eyes, "
                "natural head movement and animated hand gestures")
    elif sh["speaker"] in sh["characters"] and sh["dialogue"]:
        spk = cast[sh["speaker"]]["name"]
        talk = f"{spk} is talking animatedly with clear mouth movement while the others react"
    elif sh["dialogue"] and who:
        talk = "listening and reacting with visible facial expressions, mouths closed"
    else:
        talk = ""
    bits = [f"{names} {sh['action'] or 'moves naturally'}", FACE.get(sh["emotion"], ""), sh["expression"], talk,
            sh["motion_prompt"], CAMERA_TEXT.get(sh["camera"], ""),
            "fluid natural motion, expressive faces, dynamic body language, consistent identity, high detail"]
    return ". ".join(b.strip(". ") for b in bits if b)


def reference_prompt(c: dict, style: str) -> str:
    return (f"{STYLES[style]}. Full-body character reference of {char_desc(c)}. Standing, facing the camera, relaxed "
            "natural pose, arms slightly away from the body, the whole body from head to feet visible and centered, "
            "plain light grey studio background, soft even lighting, sharp details, no text")


def location_prompt(l: dict, style: str, fmt: str) -> str:
    comp = "vertical 9:16 composition" if fmt == "shorts" else "wide 16:9 composition"
    return (f"{STYLES[style]}. Establishing shot of {l['name']}: {l['description']}. Empty of people, rich props and "
            f"set dressing, depth, atmospheric cinematic lighting, {comp}, no text")


def thumbnail_prompts(final: dict, style: str) -> list[dict]:
    """Expressive cut-out poses for the thumbnail (painted on plain backgrounds for easy cut-out)."""
    cast = final["cast"]
    stars = []
    for sh in final["scenes"]:
        for c in sh["characters"]:
            if c not in stars:
                stars.append(c)
    stars = stars[:3]
    by = {c["id"]: c for c in cast}
    emos = ["shocked", "excited", "laughing"]
    out = []
    for i, cid in enumerate(stars):
        c = by[cid]
        out.append({"id": f"thumb_{cid}", "character": cid,
                    "prompt": f"{STYLES[style]}. Upper-body portrait of {char_desc(c)} with an EXAGGERATED "
                              f"{FACE[emos[i % 3]]}, dynamic pose, hands visible near the face, looking at the camera. "
                              + (f"{final['thumbnail_idea'].rstrip('.')}. " if final.get("thumbnail_idea") else "")
                              + "Plain flat light grey background, bright studio "
                              "lighting, sharp, high contrast, no text"})
    return out


# ---------------------------------------------------------------------------
def main() -> None:
    s = parse_settings()
    run_id = env("RUN_ID", time.strftime("%Y%m%d-%H%M%S"))
    library = load_json(CHAR_DIR / "characters.json")
    writer = Writer()
    log(f"Directing a {s['duration_seconds']}s {VIDEO_TYPES[s['video_type']]['label']} ({shot_count(s)} shots) in "
        f"{s['language']}, style {s['style']}: {s['topic']}")
    if not writer.key:
        log("No GEMINI_API_KEY secret - using the free GitHub Models writer (add the free Gemini key for best results)")

    facts, sources = research(s, writer)
    log("Pass 1/3: beat sheet")
    brief = make_brief(s, library, facts, writer)
    log("Pass 2/3: full shot list")
    story = make_script(s, library, facts, brief, writer) if not env("SCRIPT_FIXTURE") else \
        load_json(Path(env("SCRIPT_FIXTURE")))  # developer tests can inject a prepared script
    if env("SCRIPT_FIXTURE"):
        writer.used.append("test-fixture")
    final, issues, writer_name = None, [], ""
    if story:
        try:
            final, issues = normalize(story, s, library)
            log(f"Pass 3/3: strict self-review ({len(issues)} automatic findings)")
            revised = review_script(s, library, story, issues, facts, writer)
            if revised:
                try:
                    final2, issues2 = normalize(revised, s, library)
                    if len(final2["scenes"]) >= len(final["scenes"]) * 0.6:
                        final, issues = final2, issues2
                except Exception as e:
                    warn(f"Review pass unusable ({e}); keeping pass 2")
            writer_name = " -> ".join(dict.fromkeys(writer.used))
        except Exception as e:
            warn(f"The AI script was unusable ({e}); using the offline template")
            final = None
    if final is None:
        warn("All AI writers were unavailable - using the built-in offline template")
        writer_name = "offline-template"
        final, issues = normalize(write_offline(s, library, facts), s, library)

    used = {c for sh in final["scenes"] for c in sh["characters"]} | {sh["speaker"] for sh in final["scenes"]}
    final["cast"] = [c for c in final["cast"] if c["id"] in used]  # nobody gets painted or voiced for nothing
    cast = {c["id"]: c for c in final["cast"]}
    locs = {l["id"]: l for l in final["locations"]}
    for c in final["cast"]:
        img = c.get("image")
        c["needs_portrait"] = not (img and (CHAR_DIR / img).exists())
        c["reference_prompt"] = reference_prompt(c, s["style"])
    for l in final["locations"]:
        l["plate_prompt"] = location_prompt(l, s["style"], s["format"])
    for sh in final["scenes"]:
        if sh["route"] in ("s2v", "i2v", "archival"):
            sh["keyframe_prompt"] = keyframe_prompt(sh, cast, locs, s["style"], s["format"])
            sh["render_prompt"] = motion_prompt(sh, cast, s["style"])
    final["thumbnail_art"] = thumbnail_prompts(final, s["style"])
    manifest = {"run_id": run_id, "version": 3, "created": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
                "writer": writer_name, "settings": s, "sources": sources, "review_findings": issues, **final}
    save_json(BUNDLE / "manifest.json", manifest)
    save_json(BUILD / "script_raw.json", {"brief": brief, "story": story, "facts": facts[:20000]})
    routes = {}
    for sh in final["scenes"]:
        routes[sh["route"]] = routes.get(sh["route"], 0) + 1
    log(f"Script ready by {writer_name}: '{final['title']}' - {len(final['scenes'])} shots {routes}, "
        f"cast: {', '.join(c['name'] for c in final['cast']) or '-'}, locations: {', '.join(l['name'] for l in final['locations'])}")
    for sh in final["scenes"]:
        who_ = "Narrator" if sh["speaker"] == "narrator" else (cast[sh["speaker"]]["name"] if sh["speaker"] in cast else "-")
        log(f"  {sh['scene_id']} {sh['kind']:12} {sh['framing']:12} {sh['camera']:12} [{','.join(sh['characters'])}] "
            f"{who_}: {sh['dialogue'][:70] or '(no line)'}")


if __name__ == "__main__":
    main()
