"""
The prompt kit: the complete instructions an AI needs to write a video plan this engine can draw.

The same text is used in two places:
  * the built-in director (Gemini / GitHub Models) inside the workflow, and
  * the copy-paste prompts in prompts/ (made by tools/make_prompts.py) for ChatGPT, Gemini, Claude or any AI chat.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog as C  # noqa: E402


def _list(xs, per_line=14) -> str:
    xs = [x for x in xs if x]
    return "\n".join("  " + ", ".join(xs[i:i + per_line]) for i in range(0, len(xs), per_line))


def preset_line(name: str) -> str:
    p = C.PRESETS[name]
    bits = [f"{k}={v}" for k, v in p.items() if k not in ("gender",)]
    return f"  {name}: " + ", ".join(bits)


FORMAT = """THE PLAN FORMAT (return ONE JSON object, nothing else):
{
  "title": "catchy YouTube title", "description": "2-3 sentence YouTube description", "tags": ["..."], "hashtags": ["#..."],
  "thumbnail_text": "2-5 punchy words for the thumbnail", "music_mood": "calm", "palette": "warm_paper", "era": "ancient_rome",
  "episode_summary": "(series only) what happened", "cliffhanger": "(series only) how it ends", "series_premise": "(episode 1 only)",
  "running_jokes": ["(series only) recurring gags"],
  "cast": [
    {"id": "marcus", "name": "Marcus", "gender": "male", "age_group": "adult", "role": "young legionary",
     "voice_style": "warm, brave", "preset": "roman_soldier", "look": {"skin": "tan", "hair": "curly"}},
    {"id": "bucephalus", "name": "Swift", "gender": "male", "age_group": "adult", "look": {"species": "horse", "color": "brown"}}
  ],
  "beats": [
    {"part": "hook", "speaker": "narrator", "line": "Rome, 52 BC. One soldier was about to change history.", "emotion": "mysterious",
     "caption": "Rome, 52 BC. One soldier was about to change history.", "highlight": ["change history."],
     "visual": "scene", "set": "army_camp", "tag": "52 BC", "time": "dawn", "weather": "fog",
     "actors": [{"id": "marcus", "slot": "left", "pose": "stand", "expression": "determined", "action": "idle", "hold": "pilum", "hold2": "shield_roman"}],
     "crowd": {"preset": "roman_soldier", "count": 12, "action": "march", "hold": "pilum", "hold2": "shield_roman"},
     "props": [{"kind": "banner_standard", "on": "floor", "slot": "right"}],
     "camera": {"shot": "wide", "move": "push_in"}, "sfx": ["footsteps"]},
    {"speaker": "marcus", "line": "Today... we march to Alesia!", "emotion": "confident", "caption": "Today... we march to Alesia!",
     "highlight": ["Alesia!"], "visual": "scene", "set": "army_camp", "tag": "52 BC",
     "actors": [{"id": "marcus", "slot": "left", "pose": "stand", "expression": "determined", "action": "sword_raise", "hold": "gladius"}],
     "camera": {"shot": "close", "focus": "marcus", "move": "zoom_punch"}},
    {"speaker": "narrator", "line": "Caesar's army was outnumbered five to one.", "emotion": "serious", "visual": "graphic", "set": "paper",
     "caption": "Caesar's army was outnumbered five to one.", "highlight": ["five to one."],
     "graphic": {"template": "bars", "items": ["Romans", "Gauls"], "values": [60000, 300000]}, "camera": {"shot": "wide", "move": "static"}}
  ]
}
FIELDS:
- beats[].speaker: "narrator" or a cast id. line = exactly what the voice says. caption = the on-screen text (usually = line).
- highlight: 1-2 EXACT pieces of the caption to colour (the key words).
- visual: "scene" (a set with characters) or "graphic" (an infographic / title card on set paper, dark or maroon).
- actors (max 3 main characters per beat): slot, pose, expression, action, hold (right hand), hold2 (left hand/shield), emote,
  walk_to (a slot to walk to during the beat), ride (id of an animal actor in the same beat to sit on - horse, camel, elephant, dragon).
- crowd (optional): many background extras of one preset - an army, an audience, a market crowd. count 4-30.
- props: things placed in the set. on = table | counter | floor | wall. appear = true to pop in during the beat.
- camera: shot = wide | medium | close | extreme | establishing; focus = the cast id to frame; move = push_in | pull_out | pan_left |
  pan_right | drift | static | zoom_punch.
- tag = small time/place label shown at the top ("Rome, 52 BC", "3 months ago", "Episode 4"). flashback = true greys the picture.
- time = day | sunset | night | dawn | storm. weather = rain | snow | fog | storm | embers | leaves | petals | fireflies | sandstorm | bubbles.
- headline (+ headline_icons) = a big short text at the top of a scene. bubble_by + bubble_text (or bubble_icons) = speech bubble.
- stamp = a red rubber stamp text. sfx = sound effects for the beat. graphic = see INFOGRAPHICS."""

RULES = """HOW TO WRITE A GREAT PLAN
1. EVERY beat is ONE short spoken sentence of 4-16 words (2-4 seconds). Never long paragraphs. A 60-second video has ~18-22 beats.
2. The first beat is a HOOK (a question, a shock, a mystery, a funny moment) - viewers decide in 2 seconds.
3. Mix narration and dialogue. Dialogue beats: speaker = the character; that character MUST be in the beat's actors.
4. Put every character WHERE THE STORY HAPPENS, dressed for that time and place, doing what their role does: a chef cooks at the
   counter in the kitchen, Roman soldiers march in the army camp with pilum + shield, a pharaoh points at the pyramids, a king sits
   on the throne (pose sit), a pirate holds a sword on the ship deck, an astronaut floats in space.
5. Give each actor an expression AND an action that SHOWS the line (talk while speaking, point, give, phone, celebrate, facepalm,
   attack, cast magic ...). Use hold/hold2 for objects in hands. Use emotes (sweat, idea, heart, question ...) for feelings.
6. Keep characters CONSISTENT: define each character ONCE in cast (preset + look). Never change their look between beats.
   Use the same id everywhere. Animals are cast members too (look.species = horse, cat, dragon ...).
7. Keep the SAME set across beats of the same moment; change the set only when the story moves. Use 'tag' to show time jumps.
8. CAMERA: start a moment with a wide shot, then close-ups on whoever speaks or reacts (focus = their id), zoom_punch for shocks,
   pull_out at the end. Don't use the same shot more than 3 times in a row.
9. SOUND: give important actions a sound effect (a plate breaks -> glass_break, a door -> knock, a crowd -> applause, thunder ->
   impact, magic -> chime, a phone -> buzz, time jump -> whoosh).
10. INFOGRAPHICS make facts stick: numbers -> counter or bars, steps -> steps, comparisons -> vs or scale, dates -> timeline,
    countries/empires in a year -> map, rules -> note or checklist. Put them between scenes, 1 every 3-5 beats in explainers/history.
11. VOICE: write for text-to-speech - commas for breaths, '...' for pauses, '—' for sudden turns, '!' and '?' where they belong,
    numbers and years written as they are spoken in the video's language, no emojis, no stage directions inside the line.
12. ACCURACY: for history, biography, science and news, use real dates, names and numbers only. Use the ERA GUIDE for the right
    sets, clothes, weapons, props and animals of that time. If unsure of a fact, leave it out.
13. Family friendly: no gore, no real living politicians or celebrities, no hate. Battles are shown with marching, raised swords
    and smoke - never wounds."""


def vocabulary(compact: bool = False) -> str:
    sets = "\n".join(f"  {k}: {C.SET_TEXT.get(k, '')}" for k in C.SETS)
    presets = "\n".join(preset_line(k) for k in C.PRESETS) if not compact else _list(list(C.PRESETS))
    tmpl = "\n".join(f"  {k}: {v}" for k, v in C.TEMPLATES.items())
    L = C.LOOK
    return f"""SETS (backgrounds) - set name: what it is
{sets}

CHARACTER PRESETS (ready-made characters; use "preset" and only change what you need in "look"):
{presets}

LOOK FIELDS for people (all optional):
  species: human | robot | alien | ghost | zombie   (or an animal name - see ANIMALS)
  gender: male | female;  age_group: child | teen | adult | elder;  height: 0.6-1.3;  build: {' | '.join(L['build'])}
  skin: {', '.join(L['skin'])}
  hair: {', '.join(L['hair'])};  hair_color: {', '.join(L['hair_color'])}
  beard: {', '.join(L['beard'])};  glasses: true/false
  costume: {', '.join(C.COSTUMES)}
  top_color / trim_color / pants_color / headwear_color / cape: {', '.join(L['colors'])}  (or "#hex")
  headwear: {', '.join(C.HEADWEAR)}
  accessory: {', '.join(L['accessory'])}
  aura: {', '.join(L['aura'])}
  head (an animal head on a person, for talking-animal stories): {', '.join(x for x in L['head'] if x)}

ANIMALS (cast members with look.species; optional look.color, look.size 0.5-2):
{_list(C.ANIMALS)}
  Animals can talk (their mouths move), walk, run, sit, lie, sleep, eat, roar, fly (birds, dragon), attack; dragons breathe fire (action "fire").

POSES: {', '.join(C.POSES)}
ACTIONS: {', '.join(C.ACTIONS)}
EXPRESSIONS: {', '.join(C.EXPRESSIONS)}
EMOTES: {', '.join(x for x in C.EMOTES if x)}
HOLD (right hand): {', '.join(x for x in C.HOLD if x)}
HOLD2 (left hand): {', '.join(x for x in C.HOLD2 if x)}

PROPS (put in the set): {', '.join(C.PROPS)}

CAMERA shots: {', '.join(C.SHOTS)};  moves: {', '.join(C.MOVES)};  slots: {', '.join(C.SLOTS)}
TIME: {', '.join(C.TIMES)};  WEATHER: {', '.join(x for x in C.WEATHER if x)};  PALETTE: {', '.join(C.PALETTES)}
SOUND EFFECTS: {', '.join(C.SFX_NAMES)}
MUSIC MOODS: {', '.join(C.MUSIC_MOODS)};  EMOTIONS (voice acting): {', '.join(C.EMOTIONS)}

INFOGRAPHICS (visual = "graphic"; graphic.template and its fields):
{tmpl}
  ICONS for graphics: {', '.join(C.ICONS)}"""


def era_guide() -> str:
    out = ["ERA GUIDE (what to use for each time period):"]
    for k, e in C.ERAS.items():
        bits = [f"sets {', '.join(e.get('sets', []))}", f"people {', '.join(e.get('presets', []))}"]
        if e.get("props"):
            bits.append(f"props {', '.join(e['props'])}")
        if e.get("hold") or e.get("hold2"):
            bits.append(f"in hands {', '.join(e.get('hold', []) + e.get('hold2', []))}")
        if e.get("animals"):
            bits.append(f"animals {', '.join(e['animals'])}")
        if e.get("crowd"):
            bits.append(f"crowds: {e['crowd']}")
        out.append(f"- {k}: " + "; ".join(bits) + f". {e.get('notes', '')}")
    return "\n".join(out)


def genre_guide(vtype: str) -> str:
    v = C.VIDEO_TYPES.get(vtype, C.VIDEO_TYPES["story"])
    return (f"VIDEO TYPE: {v['label']}\n  Story: {v['guide']}\n  Camera: {v['camera']}\n  Sound: {v['sound']}\n"
            f"  Narration share: {v['narration']}. Default palette {v['palette']}, music {v['music']}.")


def system_prompt(s: dict, extra: str = "") -> str:
    """The built-in director's instructions for one run."""
    fmt = "vertical 9:16 Shorts (keep the action in the centre)" if s.get("format") == "shorts" else "landscape 16:9"
    beats = max(6, min(110, round((s["duration_seconds"] - 2) / 3.0)))
    return "\n\n".join([
        "You are the head writer, director and editor of a top animated YouTube channel that makes flat 2D vector videos.",
        genre_guide(s["video_type"]),
        f"Length: {s['duration_seconds']} seconds = about {beats} beats. Format: {fmt}. Language of every line, caption, "
        f"title and on-screen text: {s['language']} (names of sets, presets, props etc. stay in English).",
        RULES, FORMAT, vocabulary(), era_guide(), extra])


def schema_example() -> str:
    return FORMAT.split("\n", 1)[1].split("FIELDS:")[0]


# ===========================================================================
# THE SCREENPLAY PROMPT (v3) - one builder for the built-in AI writer AND the copy-paste prompts.
# Written so that even small, fast models (Gemini Flash-Lite) produce a complete, valid, well-directed script:
# short numbered rules, an exact beat plan, the allowed values for every field, one complete example, a checklist.
# ===========================================================================
# Structure of each video type: (act name, share of the beats, what happens). Shares are turned into beat counts.
STRUCTURES = {
    "lesson": [("COLD OPEN & TICKING STAKES", 2 / 28,
                "Beat 1: Drop straight IN MEDIAS RES into a tense argument/crisis or bizarre habit (zoom_punch/close; optional hook_banner & stat_pills). "
                "Beat 2: Immediately state the exact cost or ticking deadline (e.g. 'শেষ সময়: কাল দুপুর ১২টা', exact taka/years)."),
               ("FLASHBACK & ESCALATING CONFLICT", 11 / 28,
                "Jump back using dark-emerald ribbon 'tag' ('◀◀ ৪ দিন আগে' / '◀◀ তিন বছর আগে'). Show 2-4 authentic Bangladeshi characters (fresh names ONLY: Tariq, Farhana, Shafiq chacha, Nabila, Rubel, Mahbub) with crisp colloquial dialogue (5-12 words) and 2-3 macro POV 'insert' beats (table_topdown, admit_card_or_form, pov_hands_emotion)."),
               ("NIGHT TURNING POINT & CLEVER COUNTER-TRAP", 3 / 28,
                "Emotional night realization + clever real-world counter-action applying the book's principle directly in the story (keep drama uninterrupted — no mid-video lecture slide)."),
               ("REALISTIC SETBACK & EARNED TURNAROUND", 8 / 28,
                "Realistic stumble ('exam_sheet' insert) -> quiet late-night persistence ('over_shoulder_study' at night_study_desk) -> decisive proof ('merit_list' or signed 'admit_card_or_form')."),
               ("EMOTIONAL PAYOFF & CALLBACK", 2 / 28,
                "Return to PRESENT ('▶▶ এক মাস পর' / 'আজও') paying off Beat 1's hook with dignity and an 'Aha!' moment."),
               ("PUNCHLINE, SUBTLE OUTRO BOOK CREDIT & COMMENT CTA", 2 / 28,
                "Beat 27: Sharp 1-line contrast takeaway + subtle 'outro_credit' bar attributing book/author/bias cleanly at the end. Beat 28: Direct personal comment question.")],
    "story": [("HOOK", 0.08, "start in the middle of a moment that makes people ask 'what happens next?'"),
              ("SETUP", 0.2, "who wants what, where, and what stands in the way"),
              ("RISING", 0.42, "the problem gets worse; real dialogue; every beat moves the story"),
              ("TURN", 0.12, "the surprise or decision that changes everything"),
              ("PAYOFF", 0.18, "the emotional or funny result and a strong closing line")],
    "series": [("RECAP", 0.07, "(skip in episode 1) one or two 'previously' beats answering last episode's cliffhanger"),
               ("NEW PROBLEM", 0.25, "a fresh problem for the same main characters"),
               ("COMPLICATIONS", 0.4, "dialogue, a running joke, a twist"),
               ("CLIMAX", 0.15, "the big moment"),
               ("CLIFFHANGER", 0.13, "end on a question or shock that makes people wait for the next episode")],
    "comedy": [("SETUP", 0.2, "normal situation, clear characters"), ("ESCALATION", 0.45, "each beat funnier; misunderstandings; reactions"),
               ("TWIST", 0.2, "the unexpected punchline"), ("BUTTON", 0.15, "one last gag; reaction close-up; sound effect")],
    "history": [("HOOK", 0.08, "a shocking or surprising fact"), ("CONTEXT", 0.17, "when and where; a map or timeline graphic"),
                ("PEOPLE", 0.3, "the real people who made it happen, in their era's clothes and places, with short dialogue"),
                ("TURNING POINT", 0.2, "the decisive moment"), ("RESULT", 0.15, "what happened next; numbers in graphics"),
                ("WHY IT MATTERS", 0.1, "the meaning today; a question for the comments")],
}
STRUCTURES["mythology"] = STRUCTURES["history"]
STRUCTURES["biography"] = [("HOOK", 0.08, "one surprising moment of their life"), ("CHILDHOOD", 0.17, "where they came from"),
                           ("STRUGGLE", 0.3, "what stood in their way; dialogue"), ("BREAKTHROUGH", 0.25, "how they won; a timeline"),
                           ("LEGACY", 0.2, "what changed because of them; a closing quote")]
STRUCTURES["explainer"] = [("QUESTION", 0.08, "a question hook"), ("EXAMPLE", 0.25, "a relatable example with named characters"),
                           ("POINTS", 0.47, "3-5 clear points, one idea per beat, graphics (steps, counter, bars, vs)"),
                           ("RECAP", 0.12, "a short recap list"), ("TAKEAWAY", 0.08, "one line to remember")]
STRUCTURES["documentary"] = STRUCTURES["explainer"]
STRUCTURES["news"] = [("HEADLINE", 0.1, "what happened, neutrally"), ("BACKGROUND", 0.3, "why it happened; a host in the news studio"),
                      ("NUMBERS", 0.3, "key numbers as counter/bars graphics"), ("NEXT", 0.3, "what happens next and why it matters")]
STRUCTURES["facts"] = [("HOOK", 0.08, "the most surprising promise"), ("FACTS", 0.84, "a countdown: each fact = a number card + a scene + one punchy line"),
                       ("OUTRO", 0.08, "the best fact last and a question")]
STRUCTURES["motivational"] = [("STRUGGLE", 0.3, "a character fails again and again"), ("TURNING POINT", 0.25, "one decision or lesson"),
                              ("RISE", 0.3, "practice, progress, small wins"), ("MESSAGE", 0.15, "a big quote card and a closing line")]
for _k in ("kids", "fable", "scifi", "fantasy", "mystery"):
    STRUCTURES[_k] = STRUCTURES["story"]


def beat_plan(vtype: str, beats: int, series_ep: int = 0) -> str:
    if vtype in ("story", "lesson", "history", "explainer", "kids"):   # v6: the 5 kinds share the story engine's shapes
        from story_engine import beat_plan as bp2
        return bp2(vtype, beats)
    acts = STRUCTURES.get(vtype) or STRUCTURES["story"]
    if vtype == "series" and series_ep <= 1:
        acts = acts[1:]
    tot = sum(a[1] for a in acts)
    counts = [max(1, round(beats * a[1] / tot)) for a in acts]
    counts[-1] += beats - sum(counts)
    lines, n = [], 1
    for (name, _, what), c in zip(acts, counts):
        c = max(1, c)
        lines.append(f"  beats {n}-{n + c - 1} ({c}) {name}: {what}")
        n += c
    return "\n".join(lines)


ORIGINALITY_RULE = """ORIGINALITY RULE (CRITICAL):
- Create a 100% ORIGINAL story, new characters, and fresh everyday scenarios.
- NEVER reuse or copy plots, props, character names, or cliches from previous examples (NO fried eggs/ডিম ভাজি for scattered focus, NO serving tea at the gate/গেটে চেয়ার for false honesty, NO leaking land plot numbers/জমির দাগ নম্বর, NO late catering, NO friend hiding a layoff at a tea stall; NO recycled names like রাফি, মিজান, রঞ্জু চাচা, পার্থ, অর্ণব, সৌরভ). Invent completely new professions, family/office stakes, and clever twists."""

LANG_RULES = {
    "bangla": "BANGLA RULES (the voice actors read your text exactly, so write it to be SPOKEN):\n"
              "- Every line, caption, title, label and on-screen text in standard, natural spoken Bangla (চলিত ভাষা), Bangla script only.\n"
              "- No English letters inside Bangla lines. Write needed English words in Bangla script (অফিস, মোবাইল, বস, কোর্স, লোন).\n"
              "- Write numbers, years and money as words the way people say them (পাঁচশো টাকা, চার লক্ষ টাকা, তিন বছর, উনিশশো একাত্তর সালে).\n"
              "- Use । for full stops, commas for short breaths. Avoid long chains of ... ; one '—' at most per line.\n"
              "- Short, punchy, conversational sentences that sound like real Bangladeshi people talking, with accurate honorifics (আপনি / তুমি / তুই).",
    "english": "ENGLISH RULES: natural spoken English with contractions (I'm, don't), short sentences, numbers as people say them "
               "(five hundred, four hundred thousand, nineteen seventy-one). No abbreviations the voice could misread.",
}


def lang_rules(language: str) -> str:
    k = (language or "").strip().lower()
    if k.startswith(("bangla", "bengali", "বাংলা")):
        return LANG_RULES["bangla"]
    if k.startswith("english") or not k:
        return LANG_RULES["english"]
    return (f"{language.upper()} RULES: natural spoken {language} in its own script; numbers and years written as words the way people "
            "say them; no letters of another alphabet inside a line; short sentences.")


SCREENPLAY_FORMAT = """OUTPUT: ONE JSON object, nothing before or after it. Fields:
{
 "title": "catchy YouTube title (max 70 characters)",
 "description": "2-3 sentences for YouTube",
 "tags": ["8-12 search tags"], "hashtags": ["#Three", "#Hash", "#Tags"],
 "thumbnail_text": "2-4 PUNCHY words for the thumbnail (curiosity, not the title)",
 "thumbnail_face": {"id": "<cast id>", "expression": "shocked|surprised|angry|scared|happy|sad"},
 "music_mood": "calm|tense|uplifting|playful|epic|mysterious|sad|happy",
 "palette": "warm_paper|pastel|vivid|cool|night",
 "era": "<one ERA name>",
 "places": [ {"id": "short_id e.g. bazar", "set": "PLACE name (closest one)", "time": "day|night|sunset|dawn",
              "description": "ONE rich sentence: what the place looks like - walls/sky, what is on the shelves, stalls, tables, signs, light",
              "walls": "colour / material / pattern", "floor": "tiles / wood / mud / carpet", "light": "warm sun / tube light / candles",
              "dressing": [{"what": "steel safe", "where": "floor right"}, {"what": "wall clock", "where": "back wall"},
                           {"what": "glass of tea", "where": "on the table"}],
              "extras": [ {"who": "unnamed people, plain words: sellers / shoppers / robed followers / tellers / travellers",
                           "count": 6, "doing": "what they do: selling beside stalls / walking through with bags / kneeling in rows",
                           "where": "background|beside the stalls|behind the counter|foreground"} ]} ],
 "cast": [ {"id": "lowercase_id", "name": "Name as said in the story", "gender": "male|female",
            "age_group": "child|teen|adult|elder", "role": "who they are (job, relation)",
            "voice_style": "how they sound: e.g. deep, calm, elderly / fast, nervous, young",
            "outfit": "what they WEAR from head to toe, plain words: black turtleneck, black gloves, black beanie / blue checked shirt, grey trousers",
            "preset": "(optional) a READY-MADE CHARACTER name",
            "look": {"skin": "...", "hair": "...", "hair_color": "...", "beard": "none|full|mustache|stubble|long|goatee",
                     "glasses": false, "costume": "CLOTHES name or plain words", "top_color": "COLOUR",
                     "headwear": "none or HEADWEAR name or plain words", "accessory": "none"}} ],
 "beats": [ {"speaker": "narrator or a cast id",
             "line": "exactly what is SPOKEN (4-16 words)",
             "acting": "how it is spoken, 2-6 words: e.g. whispering, scared / proud and loud / gentle, smiling",
             "emotion": "one EMOTION",
             "highlight": ["1-2 key words copied exactly from the line"],
             "place": "a place id from places (or a PLACE name)", "tag": "(optional) small time/place label e.g. 5 years ago",
             "shows": "what we SEE in this shot: who does what, with which objects, who is around them (one sentence)",
             "time": "day|night|sunset|dawn",
             "who": [ {"id": "<cast id>", "view": "front|three_quarter|side|back", "facing": "left|right", "pose": "stand|sit|walk|kneel|lie",
                       "action": "ACTION", "expression": "EXPRESSION", "hold": "(optional) object in the hand, any words",
                       "slot": "left|right|center|far_left|far_right"} ],
             "props": ["objects the line or action needs that the place does not already have, any words"],
             "extras": "(optional) extra unnamed people for this shot only, same form as in places",
             "shot": "wide|medium|close|extreme", "focus": "<cast id the camera frames>",
             "move": "push_in|pull_out|pan_left|pan_right|drift|zoom_punch",
             "deadline": "(optional) ticking stakes pill e.g. ⏳ আর ৩ ঘণ্টা / ✅ ফর্ম জমা ✓",
             "insert": "(optional) macro POV shot: {kind: table_topdown|admit_card_or_form|exam_sheet|merit_list|pov_hands_emotion, title, rows, score, mode}",
             "graphic": null,
             "sfx": ["(optional) SOUND EFFECT"]} ]
}
A GRAPHIC beat shows an infographic over the story's place (still give "place" and "who" so the scene shows behind it):
 "graphic": {"template": "title_card", "kicker": "author", "title": "book or chapter", "number": "LAW 4", "subtitle": "the rule"}
 other templates: outro_credit {kicker, title, subtitle} (default Drama-First subtle book credit at Beat 27) | lesson_card {text, subtitle} | big_text {text} | quote {text, subtitle} | list {title, items} | steps {title, items} |
 vs {left_label, right_label, items} | compare {question, wrong, right} | counter {number, label, prefix, suffix} |
 bars {items, values} | timeline {items, labels} | map {title, year, items}"""


SCREENPLAY_RULES = """WRITING RULES
1. Write EXACTLY the number of beats given in the BEAT PLAN. One beat = ONE short spoken sentence (4-16 words, about 3 seconds).
2. Beat 1 is a HOOK that grabs attention in 3 seconds. The last beat lands the ending (lesson, punchline or cliffhanger).
3. Dialogue is the heart: named characters TALK to each other with natural, specific, emotional lines - not narration in quotes.
   Narration only bridges time and explains. Mix them: never more than 3 narrator beats in a row in a story.
4. "acting" tells the voice actor how to say the line (whispering, shouting, trembling, laughing, warm). Match the emotion.
5. A speaker that is a character MUST be in that beat's "who". Every scene beat has at least one person in "who" - even narration
   beats show the people the narration is about, doing something that fits (no empty places).
6. Graphic beats also keep "place" and "who" (the scene stays visible behind the graphic). Use about one graphic every 5-7 beats in
   lessons, explainers and history; fewer in stories.
6b. WORDS ON SCREEN ARE SPOKEN: a graphic beat's "line" must say every title and item the graphic shows, in the same order, and
   explain it in a few words ("Talk a lot, and you seem ordinary. Say little, and you seem powerful."). Keep items short (2-5 words).
   Never put words on screen that the narrator does not say - viewers listen more than they read.
6c. HIGHLIGHT KEYWORDS: In every beat, put the 1-2 most emotional, numeric, or shocking words (e.g. "চার লক্ষ টাকা", "চুপ রইল", "সাত গুণ") into "highlight" so the engine colors them on screen.

DIRECTING RULES
7. VIEW: "three_quarter" when people talk to each other (default); "front" for one person speaking to us or a reaction close-up;
   "side" ONLY for walking, running, riding, fighting; "back" for someone walking away.
8. CAMERA: open each new place with "wide", then "medium"/"close" on whoever speaks or reacts (focus = their id); "zoom_punch" for a
   shock. Never the same shot 4 times in a row. Never "static".
9. ACTION shows the line: talk/explain while speaking, point, give, phone, think, celebrate, facepalm, cross_arms, read, write,
   drink, pray, wave, shrug, cry. Listeners: idle, nod, think. Use "hold" for objects that prove the story (money, documents,
   phone, tea, food, tools, weapons).
10. CHARACTERS: define each person ONCE in cast with a complete look fitting their age, job, era and culture. Same id everywhere.
    Old people: age_group elder (grey hair). Clothes and objects may be plain words when they are not in the lists.
11. PLACES: the real place of the story for its time; stay in one place for a few beats, then move. Use "tag" for time jumps.
11b. BIG MOMENTS NEED PEOPLE: a battle shows two armies ("crowd" with the soldiers of that era, action "attack"/"march"), a market,
    court, forum, street, class or stadium shows a crowd of the right era. The engine adds armies and crowds by itself on battlefields
    and in such places, but say so in the scene when it matters ("the whole court laughed").
11c. HISTORY EXAMPLES: put the historical example in its real era and place with its real people (Louis XIV at Versailles, Napoleon,
    Cardinal Richelieu, the Medici in Florence, Sun Tzu in imperial China, Genghis Khan on the steppe, the Ottoman sultan, Siraj-ud-Daulah
    at Plassey, a 1920s con man ...). Describe their clothes in plain words if unsure - the engine designs anything it lacks.
11d. EVERYTHING THE STORY MENTIONS IS ON SCREEN: define every location ONCE in "places" with a rich "description", its "dressing"
    (the objects that make it recognisable: a heist needs the locked safe, a cult needs its altar and banners, a bazar needs stalls
    of fruit, fish and spices) and its "extras" (the unnamed people who live there and what they are doing). Beats then just say
    "place": "<id>" and everything carries over from shot to shot. When a line names an object ("he cracked the safe", "she sold
    the magic drink"), that object is in that beat - in a hand ("hold") or in the place ("props").
11e. CLOTHES TELL WHO SOMEONE IS: give every cast member an "outfit" that fits their job, the era, the place and the moment - a
    burglar in a black turtleneck, gloves and beanie (never a business suit), a guard in uniform, a seller in lungi and vest with a
    checked gamchha, a guru in a white and gold robe. Use patterns where real people wear them (checked shirt, striped kurta,
    floral salwar, saree border).
11f. NO LONELY PLACES: a bazar, mall, street, station, bank, court, class, temple hall or party always has extras doing what people
    really do there; a narration line about crowds, followers, customers or an audience shows them ("shows" + "extras").
12. Accuracy for history and science: real names, dates, numbers only. Family friendly: no gore, no real living politicians."""


EXAMPLE = {
    "title": "He Talked Too Much... and Lost Everything", "description": "Tariq could not stop bragging. Law 4 of The 48 Laws of Power, told as a story.",
    "tags": ["48 laws of power", "law 4", "say less"], "hashtags": ["#48Laws", "#LifeLessons"],
    "thumbnail_text": "He Talked Too Much", "thumbnail_face": {"id": "tariq", "expression": "shocked"},
    "music_mood": "tense", "palette": "warm_paper", "era": "modern",
    "cast": [{"id": "tariq", "name": "Tariq", "gender": "male", "age_group": "adult", "role": "office worker who loves to talk",
              "voice_style": "fast, excited", "look": {"skin": "brown", "hair": "side_part", "hair_color": "black", "beard": "none", "glasses": False,
                                                       "costume": "shirt", "top_color": "sky", "headwear": "none", "accessory": "none"}},
             {"id": "farhana", "name": "Farhana Apa", "gender": "female", "age_group": "adult", "role": "the boss", "voice_style": "calm, firm",
              "look": {"skin": "medium", "hair": "bun", "costume": "blazer", "top_color": "maroon", "headwear": "beige hijab"}}],
    "beats": [
        {"speaker": "tariq", "line": "Sir, I closed the biggest deal in company history!", "acting": "loud, bursting with pride", "emotion": "excited",
         "highlight": ["biggest deal"], "place": "office", "tag": "Monday", "time": "day",
         "who": [{"id": "tariq", "view": "front", "pose": "stand", "action": "celebrate", "expression": "excited", "hold": "signed contract", "slot": "center"}],
         "props": ["office desk with computer"], "shot": "medium", "focus": "tariq", "move": "zoom_punch", "graphic": None, "sfx": ["pop"]},
        {"speaker": "narrator", "line": "And he told everyone. Every single day.", "acting": "dry, a little amused", "emotion": "serious",
         "highlight": ["Every single day."], "place": "office", "time": "day",
         "who": [{"id": "tariq", "view": "three_quarter", "pose": "stand", "action": "explain", "expression": "smug", "slot": "left"},
                 {"id": "farhana", "view": "three_quarter", "pose": "stand", "action": "cross_arms", "expression": "annoyed", "slot": "right"}],
         "shot": "wide", "focus": "tariq", "move": "push_in", "graphic": None},
        {"speaker": "farhana", "line": "Tariq, we heard your deal. Nobody heard you listen.", "acting": "calm, cold, slow", "emotion": "serious",
         "highlight": ["listen."], "place": "office",
         "who": [{"id": "farhana", "view": "front", "pose": "stand", "action": "talk", "expression": "determined", "slot": "center"}],
         "shot": "close", "focus": "farhana", "move": "push_in", "graphic": None},
        {"speaker": "narrator", "line": "Robert Greene called it Law 4: always say less than necessary.", "acting": "serious, clear", "emotion": "serious",
         "highlight": ["say less"], "place": "office",
         "who": [{"id": "tariq", "view": "front", "pose": "stand", "action": "idle", "expression": "sad", "slot": "center"}],
         "shot": "medium", "focus": "tariq", "move": "drift",
         "graphic": {"template": "title_card", "kicker": "Robert Greene", "title": "The 48 Laws of Power", "number": "LAW 4", "subtitle": "Always say less than necessary"}},
        {"speaker": "narrator", "line": "Have you ever lost something by talking too much? Tell us below.", "acting": "warm, inviting", "emotion": "hopeful",
         "highlight": ["talking too much?"], "place": "office",
         "who": [{"id": "tariq", "view": "front", "pose": "stand", "action": "think", "expression": "thinking", "slot": "center"}],
         "shot": "medium", "focus": "tariq", "move": "pull_out",
         "graphic": {"template": "lesson_card", "text": "Say less. Let your work talk.", "subtitle": "Law 4"}}]}


# v5: the example shows places (described once, with dressing and extras), outfits and "shows"
EXAMPLE["places"] = [{"id": "office", "set": "office", "time": "day",
                      "description": "a busy open-plan office: desks with computers, window blinds, a water cooler, colleagues at work",
                      "dressing": ["water cooler", "filing cabinet", "whiteboard"],
                      "extras": [{"who": "office workers", "count": 3, "doing": "typing and talking on the phone", "where": "background"}]}]
EXAMPLE["cast"][0]["outfit"] = "light blue shirt with thin stripes, grey trousers, office ID card"
EXAMPLE["cast"][1]["outfit"] = "maroon blazer over a cream salwar, beige hijab"
EXAMPLE["beats"][0]["shows"] = "Tariq jumping with joy at his desk holding the signed contract, colleagues turning to look"
EXAMPLE["beats"][1]["shows"] = "Tariq bragging to Farhana Apa by the water cooler while colleagues roll their eyes in the background"


def engine_names(era: str = "") -> str:
    e = C.ERAS.get(era) or {}
    era_line = ""
    if e:
        era_line = (f"\nTHIS ERA ({era}): places {', '.join(e.get('sets', []))}; ready-made people {', '.join(e.get('presets', []))}; "
                    f"props {', '.join(e.get('props', []))}; in hands {', '.join(e.get('hold', []) + e.get('hold2', []))}. {e.get('notes', '')}")
    return ("ENGINE NAMES (use them when they fit; anything else may be written in plain words and will be drawn for you)\n"
            f"PLACES: {', '.join(C.SETS)}\nERAS: {', '.join(C.ERAS)}\n"
            f"READY-MADE CHARACTERS: {', '.join(C.PRESETS)}\n"
            f"CLOTHES: {', '.join(C.COSTUMES)}\nHEADWEAR: {', '.join(h for h in C.HEADWEAR if h != 'none')}, hijab\n"
            f"HAIR: {', '.join(C.LOOK['hair'])}\nSKIN: {', '.join(C.LOOK['skin'])}\nCOLOURS: {', '.join(C.LOOK['colors'])}\n"
            f"IN HANDS: {', '.join(x for x in C.HOLD if x)}, {', '.join(x for x in C.HOLD2 if x)}\nPROPS: {', '.join(C.PROPS)}\n"
            f"ANIMALS (cast members with look.species): {', '.join(C.ANIMALS)}\n"
            f"ACTIONS: {', '.join(C.ACTIONS)}\nEXPRESSIONS: {', '.join(C.EXPRESSIONS)}\nEMOTIONS: {', '.join(C.EMOTIONS)}\n"
            f"SOUND EFFECTS: {', '.join(C.SFX_NAMES)}" + era_line)


CHECKLIST = """FINAL CHECK before you answer (fix anything that fails):
[ ] exactly the number of beats in the BEAT PLAN, following its acts in order
[ ] 100% original story — zero recycled plots, cliches, or banned names from reference videos
[ ] every line is short, spoken, in the video's language, with an "acting" note
[ ] every character speaker appears in that beat's "who"; every scene has at least one person
[ ] views, shots and actions follow the DIRECTING RULES; no two identical shots 4 times in a row
[ ] every cast id used in beats exists in "cast"; each cast member has a full look AND an "outfit" that fits their job
[ ] every location is in "places" with description, dressing and extras; every object a line names is in that beat
[ ] the answer is ONE valid JSON object (double quotes, no comments, no trailing commas)"""


def target_beats(seconds: int) -> int:
    return max(6, min(120, round((int(seconds) - 2) / 3.2)))


def screenplay_system(s: dict, extra: str = "", era: str = "") -> str:
    vt = s["video_type"]
    fmt = "vertical 9:16 Shorts (people in the centre, many close-ups)" if s.get("format") == "shorts" else "landscape 16:9"
    beats = target_beats(s["duration_seconds"])
    ep = int(s.get("_episode", 0) or 0)
    return "\n\n".join(x for x in [
        "You are the head writer AND director of a hit animated YouTube channel (flat 2D cartoons, like the best Bangla and English "
        "story and book-explainer channels). You write gripping, specific, emotional scripts with real dialogue and plan every shot.",
        genre_guide(vt),
        f"VIDEO: about {s['duration_seconds']} seconds = EXACTLY {beats} beats. Format: {fmt}. Language: {s['language']}.",
        ORIGINALITY_RULE,
        "BEAT PLAN (follow it strictly):\n" + beat_plan(vt, beats, ep),
        lang_rules(s["language"]), SCREENPLAY_RULES, SCREENPLAY_FORMAT,
        "COMPLETE EXAMPLE (a short English one - yours must have the full number of beats and use the video's language):\n" +
        json.dumps(EXAMPLE, ensure_ascii=False),
        engine_names(era), extra, CHECKLIST] if x)


def human_prompt(vtype: str | None = None, topic: str = "", language: str = "", seconds: int = 0, fmt: str = "", series: str = "",
                 template: bool = False) -> str:
    """The complete prompt + JSON format for any AI chat (ChatGPT, Gemini, Claude ...).
    With topic / language / seconds it is filled in for you. template=True leaves {{TOKENS}} for the Prompt Studio page."""
    vt = vtype or "story"
    secs = int(seconds or 90)
    beats = target_beats(secs)
    if template:
        idea, lang, secs_s, beats_s, shape, plan, rules_lang = ("{{IDEA}}", "{{LANG}}", "{{SECONDS}}", "{{BEATS}}", "{{SHAPE}}",
                                                                 "{{BEAT_PLAN}}", "{{LANG_RULES}}")
        series_line = "{{SERIES}}"
    else:
        idea = topic or "[describe your video idea here]"
        lang = language or "[your language, e.g. Bangla or English]"
        secs_s, beats_s, shape = str(secs), str(beats), fmt or "[vertical Shorts / landscape]"
        plan = beat_plan(vt, beats)
        rules_lang = lang_rules(language) if language else (LANG_RULES["bangla"] + "\n" + LANG_RULES["english"])
        series_line = (f"- Series: {series} (continue the story; start with a short recap)" if series else
                       "- Series name and episode (optional): [name, episode number, what happened last time]")
    head = ("You are the head writer AND director of a hit animated YouTube channel (flat 2D cartoons). Write a complete screenplay for my "
            "animation engine: story, dialogue, characters with full looks, places, objects, camera shots and graphics.")
    my = ("MY VIDEO\n"
          f"- Idea: {idea}\n- Type: {C.VIDEO_TYPES[vt]['label']}\n- Language: {lang}\n"
          f"- Length: {secs_s} seconds = EXACTLY {beats_s} beats\n- Shape: {shape}\n"
          "- Characters I want (optional): [names, who they are, how they look]\n" + series_line)
    return "\n\n".join([
        head, my, genre_guide(vt), ORIGINALITY_RULE, "BEAT PLAN (follow it strictly):\n" + plan, rules_lang, SCREENPLAY_RULES, SCREENPLAY_FORMAT,
        "COMPLETE EXAMPLE (short, in English - yours must have the full number of beats and use my language):\n" + json.dumps(EXAMPLE, ensure_ascii=False, indent=1),
        engine_names(), CHECKLIST, "Now write my screenplay. Answer with the JSON object only."])


def studio_data() -> dict:
    """Everything the offline Prompt Studio page needs to build the same prompts in the browser."""
    return {"types": {k: {"label": v["label"], "template": human_prompt(k, template=True),
                          "acts": [[n, sh, w] for n, sh, w in (STRUCTURES.get(k) or STRUCTURES["story"])]} for k, v in C.VIDEO_TYPES.items()},
            "lang_rules": LANG_RULES}


def validate_screenplay(sp, target: int, language: str = "", video_type: str = "story", strict_lesson: bool = False):
    """True, or a short list of problems (sent back to the model so it can fix them)."""
    try:
        import script_validator as SV
        return SV.validate_screenplay_v7(sp, target, language=language, video_type=video_type, strict_lesson=strict_lesson)
    except Exception:
        pass
    if not isinstance(sp, dict):
        return "the answer was not a JSON object"
    probs = []
    beats = [b for b in (sp.get("beats") or []) if isinstance(b, dict)]
    cast = {str(c.get("id")) for c in (sp.get("cast") or []) if isinstance(c, dict) and c.get("id")}
    need = max(5, int(target * 0.7))
    if len(beats) < need:
        probs.append(f"only {len(beats)} beats - write {target} beats")
    if not cast and any(b.get("speaker") not in (None, "", "narrator") for b in beats):
        probs.append("the cast list is empty")
    empty = sum(1 for b in beats if not str(b.get("line") or "").strip())
    if empty > max(1, len(beats) // 10):
        probs.append(f"{empty} beats have no spoken line")
    unknown = sorted({str(b.get("speaker")) for b in beats if b.get("speaker") not in (None, "", "narrator") and str(b.get("speaker")) not in cast})
    if unknown:
        probs.append(f"speakers not in cast: {', '.join(unknown[:5])}")
    long = sum(1 for b in beats if len(str(b.get("line") or "").split()) > 30)
    if long > max(1, len(beats) // 8):
        probs.append(f"{long} lines are too long - split them into short beats")
    if language and language.lower().startswith(("bangla", "bengali")):
        latin = sum(1 for b in beats if len(re.findall(r"[A-Za-z]{3,}", str(b.get("line") or ""))) > 1)
        if latin > max(2, len(beats) // 5):
            probs.append(f"{latin} Bangla lines contain English words in English letters - write them in Bangla script")
    return True if not probs else "; ".join(probs)


if __name__ == "__main__":
    print(len(human_prompt()), "characters")
    print(json.dumps({"ok": True}))
