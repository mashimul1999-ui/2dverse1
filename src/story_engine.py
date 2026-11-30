"""
STORY ENGINE (v6) - how the AI writes a video, in two small, safe steps (works well even with Gemini Flash-Lite):

  STEP 1  THE STORY  - one JSON: the story bible (hook, hero, want, obstacle, stakes, twist, payoff, lesson), every PLACE
                       described once (walls, floor, light, objects and where they stand, extras), every PERSON with a
                       head-to-toe outfit, and the beats (who speaks, the line, how it is acted, where it happens).
  STEP 2  THE STAGING - for every 8 beats: exactly what we see - who stands where (left / centre / right), which way they
                       face, pose, action, expression, what is in their hands, who walks where, objects and where they are,
                       extras, the shot, the camera move and the on-screen graphic. Small answers = reliable answers.

The background and objects are built FIRST from the place description, then the people are placed in it (the engine
draws the layers in the right order). Every answer is checked and REPAIRED instead of thrown away: a missing person is
added to the cast, an unknown place falls back to the first place, a missing staging is filled in by the director's
scene intelligence. A video never collapses to a few beats.

The 5 kinds of video (v6):  story · lesson (book / life lesson told through a story) · history · explainer · kids
"""
from __future__ import annotations

import json
import re

import catalog as C
import prompt_kit as K
from common import log, warn

# ----------------------------------------------------------------------------------------------------------------------
# the 5 video kinds and their story shapes (share of the beats, what happens) - modelled on the best Bangla channels
# ----------------------------------------------------------------------------------------------------------------------
GENRES = {
    "story": {"label": "Story (drama, comedy, mystery, fantasy, series)", "narration": "20-40%", "music": "uplifting",
              "acts": [("HOOK", 0.06, "a shocking moment, number or question from the middle of the story (also the headline)"),
                       ("SETUP", 0.16, "the hero, where they live/work, what they WANT, a concrete detail (a number, an object, a habit)"),
                       ("TROUBLE", 0.2, "the obstacle or rival appears; a specific incident with dialogue; stakes become clear"),
                       ("WORSE", 0.2, "it gets worse twice: a second incident, a secret, a deadline, money or family pressure"),
                       ("TURN", 0.14, "a decision or a twist the viewer did not expect (set up earlier, paid off now)"),
                       ("PAYOFF", 0.16, "the result with feeling: who won/lost, a callback to the first detail, a final image"),
                       ("END", 0.08, "a one-line meaning + a question to the audience; a final card")]},
    "lesson": {"label": "Life lesson / book explainer (Drama-First)", "narration": "45%", "music": "tense",
               "exact_28": [
                   ("COLD OPEN & TICKING STAKES", 2,
                    "Beat 1: Drop straight IN MEDIAS RES into a tense family/office crisis or bizarre present habit (zoom_punch or close shot; include optional 'hook_banner' & 'stat_pills'). "
                    "Beat 2: Immediately plant the CONCRETE COST or TICKING DEADLINE (e.g., exact taka, years, or 'শেষ সময়: কাল দুপুর ১২টা' in 'deadline')."),
                   ("FLASHBACK & ESCALATING CONFLICT", 11,
                    "Jump back with dark-emerald ribbon 'tag' (e.g., '◀◀ ৪ দিন আগে' / '◀◀ তিন বছর আগে'). Stage 2-4 culturally authentic named Bangladeshi characters "
                    "(fresh names ONLY: Tariq, Farhana, Shafiq chacha, Nabila, Rubel, Mahbub) inside continuous architectural rooms. Write natural spoken colloquial Bangla dialogue (5-12 words/line; realistic honorifics & subtle everyday tone like কইছে/বুঝস/থাক). Include 2-3 tactile top-down POV 'insert' shots (table_topdown, admit_card_or_form, pov_hands_emotion)."),
                   ("NIGHT TURNING POINT & CLEVER COUNTER-TRAP", 3,
                    "Show the emotional low point (night bedroom/living room with soft piano mood) and the character's smart real-world counter-move inspired by the book's principle (e.g., sliding a blank paper & pen, quiet strategic silence) WITHOUT interrupting the drama with a mid-video lecture slide."),
                   ("REALISTIC SETBACK & EARNED TURNAROUND", 8,
                    "Show real grit: an honest early stumble (use 'exam_sheet' or setback insert) -> quiet late-night effort ('over_shoulder_study' at night_study_desk) -> decisive proof & turnaround ('merit_list' or 'admit_card_or_form' with live pen signing; update 'deadline' to '✅ সম্পন্ন ✓')."),
                   ("EMOTIONAL PAYOFF & CALLBACK", 2,
                    "Return to the PRESENT ('▶▶ এক মাস পর' / 'আজও') paying off Beat 1's hook with quiet dignity and emotional resonance."),
                   ("PUNCHLINE, SUBTLE OUTRO BOOK CREDIT & COMMENT CTA", 2,
                    "Beat 27: Razor-sharp 1-line emotional contrast takeaway + subtle 'outro_credit' bar (kicker='অনুপ্রেরণা / বইয়ের সূত্র', title='<Book Name> — <Author>', subtitle='<Principle / Psychological Bias in plain Bangla>'). "
                    "Beat 28: Direct personal question inviting viewers to share their own experience in the comments."),
               ],
               "acts": [("COLD OPEN & TICKING STAKES", 2 / 28, "In-medias-res emotional hook + exact concrete cost / ticking deadline"),
                        ("FLASHBACK & ESCALATING CONFLICT", 11 / 28, "Time-jump ribbon flashback with authentic Bangladeshi continuous room drama, colloquial dialogue, and macro POV inserts"),
                        ("NIGHT TURNING POINT & CLEVER COUNTER-TRAP", 3 / 28, "Emotional night realization + clever real-world counter-action inspired by the book principle"),
                        ("REALISTIC SETBACK & EARNED TURNAROUND", 8 / 28, "Realistic stumble insert -> late-night effort -> decisive turnaround proof"),
                        ("EMOTIONAL PAYOFF & CALLBACK", 2 / 28, "Present-day payoff completing the Beat 1 loop with quiet dignity"),
                        ("PUNCHLINE, SUBTLE OUTRO BOOK CREDIT & COMMENT CTA", 2 / 28, "1-line contrast punchline + subtle 'outro_credit' book attribution + personal comment question")]},
    "history": {"label": "History & biography (true stories, empires, wars, famous lives, myths)", "narration": "60-80%", "music": "epic",
                "acts": [("HOOK", 0.07, "the most dramatic moment, with its year (headline)"),
                         ("WORLD", 0.15, "the place and the time: what life looked like, who ruled, what people wore and did"),
                         ("PEOPLE", 0.15, "the main people with their real names, roles and goals; a scene of them talking"),
                         ("EVENTS", 0.35, "what happened, in order, with real dates, numbers and places; crowds and armies on screen"),
                         ("TURN", 0.12, "the turning point and its cause"),
                         ("LEGACY", 0.16, "what it changed, what we can learn; a final card")]},
    "explainer": {"label": "Explainer & facts (science, how things work, top lists, news)", "narration": "70-90%", "music": "calm",
                  "acts": [("HOOK", 0.08, "a surprising question or number"),
                           ("STORY", 0.2, "a relatable person meets the problem in daily life (a short scene)"),
                           ("EXPLAIN", 0.47, "step by step: each step is one idea + one picture or graphic (counter, bars, vs, steps, map)"),
                           ("USE", 0.15, "back to the person: they use what we learned; the result"),
                           ("END", 0.1, "one-line summary + a question to the viewer")]},
    "kids": {"label": "Kids story & animal fable", "narration": "40-60%", "music": "uplifting",
             "acts": [("HOOK", 0.08, "a funny or exciting moment"), ("FRIENDS", 0.18, "the heroes (kids or talking animals) and their wish"),
                      ("PROBLEM", 0.3, "a problem; a wrong try; a second try"), ("HELP", 0.2, "teamwork or a clever idea"),
                      ("HAPPY", 0.14, "the happy ending"), ("MORAL", 0.1, "the moral in one simple sentence")]},
}
# old video types still work (scheduled runs, saved settings)
OLD_TO_NEW = {"series": "story", "comedy": "story", "scifi": "story", "fantasy": "story", "mystery": "story", "lesson": "lesson",
              "motivational": "lesson", "history": "history", "mythology": "history", "biography": "history", "explainer": "explainer",
              "facts": "explainer", "news": "explainer", "documentary": "explainer", "kids": "kids", "fable": "kids", "story": "story"}


def genre_of(vtype: str) -> str:
    return OLD_TO_NEW.get(vtype, "story")


def beat_plan(genre: str, beats: int) -> str:
    g = GENRES[genre]
    if genre == "lesson" and beats == 28 and g.get("exact_28"):
        out, n = [], 1
        for name, c, what in g["exact_28"]:
            out.append(f"  beats {n}-{n + c - 1} ({c}) {name}:\n- {what}")
            n += c
        return "\n".join(out)
    acts = g["acts"]
    tot = sum(a[1] for a in acts)
    counts = [max(1, round(beats * a[1] / tot)) for a in acts]
    counts[-1] += beats - sum(counts)
    out, n = [], 1
    for (name, _, what), c in zip(acts, counts):
        c = max(1, c)
        out.append(f"  beats {n}-{n + c - 1} ({c}) {name}: {what}")
        n += c
    return "\n".join(out)


STORY_RULES = """STORY RULES (this is what makes viewers stay):
1. DEPTH: a hero with a NAME, a clear WANT, a real OBSTACLE (a person or a problem), STAKES (what is lost if they fail), two
   incidents that make it worse, a TURN the viewer did not expect, and a PAYOFF that calls back to an early detail.
2. CONCRETE: numbers (400 cups a day -> 60 cups; 12,000 taka debt), objects (an envelope, a coin, a ledger), places (a 30-year-old
   tea stall in the bazar), times ("2 AM", "6 months later"). Never vague.
3. DIALOGUE carries the story: people talk to each other with short, natural, emotional lines. The narrator only bridges.
   Never more than 3 narrator beats in a row in a story.
4. One beat = ONE short spoken sentence (4-16 words, about 3 seconds). Lines are written to be SPOKEN.
5. Every place is described ONCE in "places" (look, light, objects and where they stand, the extras who are there).
   Every person has an "outfit" from head to toe that fits their job, age, era and the moment.
6. A "headline" (2-5 words) on beats that start a new moment, like a chapter title on screen ("Rehana khala: danger!").
7. Family friendly; real names, dates and numbers only for true stories."""

STORY_FORMAT = """RETURN ONE JSON OBJECT:
{"title": "catchy title (max 70 chars)", "description": "2-3 sentences", "tags": ["8-12 tags"], "hashtags": ["#A", "#B", "#C"],
 "thumbnail_text": "2-4 punchy words", "thumbnail_face": {"id": "<cast id>", "expression": "shocked"},
 "music_mood": "calm|tense|uplifting|comedic|epic|mysterious|sad", "era": "modern or an ERA name",
 "bible": {"hook": "", "hero": "", "want": "", "obstacle": "", "stakes": "", "twist": "", "payoff": "", "lesson": ""},
 "places": [{"id": "short_id", "set": "closest PLACE name", "time": "day|night|sunset|dawn",
             "description": "one rich sentence: what it looks like",
             "walls": "colour / material / pattern", "floor": "tiles / wood / mud / carpet ...", "light": "warm morning sun / tube light / candles ...",
             "objects": [{"what": "steel safe", "where": "floor right"}, {"what": "wall clock", "where": "back wall"}],
             "extras": [{"who": "tea customers", "count": 4, "doing": "sipping tea on a bench", "where": "background"}]}],
 "cast": [{"id": "rakib", "name": "Rakib", "gender": "male|female", "age_group": "child|teen|adult|elder", "role": "job / relation",
           "voice_style": "young, eager", "outfit": "light blue panjabi with a checked gamchha on the shoulder, grey trousers",
           "look": {"skin": "tan", "hair": "short", "hair_color": "black", "beard": "none", "glasses": false}}],
 "beats": [{"speaker": "narrator or a cast id", "line": "spoken words", "acting": "how it is said (2-6 words)",
            "emotion": "EMOTION", "place": "a place id", "headline": "(optional)", "tag": "(optional) 6 months later",
            "highlight": ["1-2 words from the line"], "graphic": null}]}
Allowed "where" for objects: back wall, left wall, right wall, floor left, floor right, floor centre back, on the table, on the counter,
hanging from the ceiling, in front (only bars, ropes, glass).
"graphic" (only for book/meaning/steps/numbers/end beats): {"template": "title_card", "kicker": "author", "title": "book", "number": "LAW 3"}
or {"template": "steps", "title": "...", "items": ["...", "...", "..."]} or {"template": "counter", "number": "400", "label": "cups a day"}
or {"template": "vs", "left_label": "...", "right_label": "...", "items": ["...", "..."]} or {"template": "lesson_card", "text": "..."}
or {"template": "quote", "text": "...", "subtitle": "..."} or {"template": "list", "title": "...", "items": [...]}."""

STAGING_RULES = """STAGING RULES (you are the director and the layout artist):
1. COMPOSITION like the best animated channels: mostly MEDIUM and CLOSE shots of whoever speaks or reacts (head and shoulders,
   background softly blurred); a WIDE shot when a new place starts or for crowds; group shots of 2-3 people close together.
2. POSITIONS: give every person a position: far_left, left, center, right, far_right. Two people talking: left and right,
   facing each other. One person: center. A crowd scene: the hero center, extras around.
3. FACING: "right" or "left" (towards who they talk to) or "camera" (speaking to the viewer).
   VIEW: three_quarter when talking to someone, front for the viewer or a strong reaction, side only for walking/running/fighting,
   back when walking away.
4. EVERY BEAT HAS MOVEMENT OR ACTING: an action that shows the line (talk, explain, point, give, phone, think, celebrate,
   facepalm, cross_arms, read, write, drink, pray, wave, shrug, cry, hands_up, walk ...). Listeners: listen, nod, think.
   Someone entering: pose walk + walk_to a position. Use "hold" for objects that prove the story (money, envelope, phone, tea).
5. OBJECTS and their places: things on walls stay on the "back wall"; furniture against the wall; nothing stands between the
   camera and the people except bars, ropes or glass. Re-use the place's objects; add only what this beat needs.
6. EXTRAS: busy places always have extras doing real things (selling, buying, walking past with bags, praying, typing).
7. GRAPHICS: when a number, a list, a comparison, a receipt or a rule matters, add a graphic. Words on screen must be spoken.
8. CAMERA move: push_in for tension or emotion, pull_out to reveal, pan_left/pan_right for places, drift for calm, zoom_punch for shocks.
   Never the same shot 4 times in a row."""

STAGING_FORMAT = """RETURN ONE JSON OBJECT: {"shots": [ one entry per beat, same order ] } where each entry is
{"i": <beat number>, "shows": "one sentence: what we SEE (people, what they do, what is around them)",
 "shot": "wide|medium|close|extreme", "focus": "<cast id the camera frames, or empty>", "move": "push_in|pull_out|pan_left|pan_right|drift|zoom_punch",
 "who": [{"id": "<cast id>", "position": "left|center|right|far_left|far_right", "facing": "left|right|camera",
          "view": "front|three_quarter|side|back", "pose": "stand|sit|walk|kneel|lie", "action": "ACTION", "expression": "EXPRESSION",
          "hold": "(optional) object in the hand", "walk_to": "(optional) position"}],
 "props": [{"what": "object", "where": "back wall|floor left|floor right|on the table|near <id>"}],
 "extras": {"who": "", "count": 0, "doing": "", "where": "background|foreground"},
 "graphic": null, "sfx": ["(optional) SOUND"]}"""


def story_system(s: dict, genre: str, target: int, era: str) -> str:
    g = GENRES[genre]
    fmt = "vertical 9:16 Shorts (faces big in the centre)" if s.get("format") == "shorts" else "landscape 16:9"
    places = ", ".join(C.SETS)
    return "\n\n".join([
        "You are the head writer of a hit animated YouTube channel (flat 2D, like the best Bangla story and book-lesson channels). "
        "You write gripping, specific, emotional stories with real dialogue.",
        f"VIDEO KIND: {g['label']}. Narration share about {g['narration']}.",
        f"LENGTH: exactly {target} beats ({s['duration_seconds']} seconds). Format: {fmt}. Language of every line: {s['language']}.",
        K.ORIGINALITY_RULE,
        "BEAT PLAN (follow it strictly):\n" + beat_plan(genre, target),
        STORY_RULES, K.lang_rules(s["language"]), STORY_FORMAT,
        f"PLACE names you can use for \"set\": {places}",
        f"ERA names: {', '.join(C.ERAS)}" + (f" (this video: {era})" if era else ""),
    ])


def staging_system(s: dict, era: str) -> str:
    return "\n\n".join([
        "You are the director and layout artist of an animated video. The story is written; you decide exactly what every shot shows.",
        STAGING_RULES, STAGING_FORMAT,
        f"ACTIONS: {', '.join(C.ACTIONS)}\nEXPRESSIONS: {', '.join(C.EXPRESSIONS)}\nPOSES: {', '.join(C.POSES)}\n"
        f"GRAPHIC templates: {', '.join(C.TEMPLATES)}\nSOUNDS: {', '.join(C.SFX_NAMES)}\n"
        f"OBJECTS the engine draws (other words are designed for you): {', '.join(C.PROPS)}\n"
        f"THINGS TO HOLD: {', '.join(h for h in C.HOLD if h)}",
        "Format: " + ("vertical 9:16 - keep people near the centre" if s.get("format") == "shorts" else "landscape 16:9") + f". Era: {era or 'modern'}.",
    ])


# ----------------------------------------------------------------------------------------------------------------------
# checks and repairs
# ----------------------------------------------------------------------------------------------------------------------
def repair_story(o: dict, target: int) -> dict:
    """Make a story usable instead of rejecting it."""
    o = dict(o)
    beats = [b for b in (o.get("beats") or []) if isinstance(b, dict) and str(b.get("line") or "").strip() or (isinstance(b, dict) and b.get("graphic"))]
    cast = [c for c in (o.get("cast") or []) if isinstance(c, dict) and c.get("id")]
    ids = {str(c["id"]) for c in cast}
    names = {str(c.get("name", "")).lower(): str(c["id"]) for c in cast}
    for b in beats:
        sp = str(b.get("speaker") or "narrator").strip()
        if sp.lower() in ("narrator", "", "voice", "voiceover", "বর্ণনাকারী", "কথক"):
            b["speaker"] = "narrator"
            continue
        if sp in ids:
            continue
        if sp.lower() in names:
            b["speaker"] = names[sp.lower()]
            continue
        cid = re.sub(r"[^a-z0-9_]", "", sp.lower().replace(" ", "_")) or f"p{len(cast) + 1}"
        if cid not in ids:
            cast.append({"id": cid, "name": sp, "gender": "female" if re.search(r"\b(mrs|ms|miss|apa|khala|maa|amma|didi|ma'am|she)\b", sp.lower()) else "male",
                         "age_group": "adult", "role": "", "voice_style": "", "outfit": ""})
            ids.add(cid)
        b["speaker"] = cid
    places = [p for p in (o.get("places") or []) if isinstance(p, dict) and p.get("id")]
    pids = {str(p["id"]) for p in places}
    for b in beats:
        if b.get("place") and str(b["place"]) not in pids:
            # a place written as words instead of an id: becomes a new place
            pid = re.sub(r"[^a-z0-9_]", "", str(b["place"]).lower().replace(" ", "_"))[:24] or f"place{len(places) + 1}"
            if pid not in pids:
                places.append({"id": pid, "set": str(b["place"]), "description": str(b["place"])})
                pids.add(pid)
            b["place"] = pid
    if places:
        last = places[0]["id"]
        for b in beats:
            if not b.get("place"):
                b["place"] = last
            last = b["place"]
    o.update(beats=beats, cast=cast, places=places)
    return o


def check_story(o, target: int, language: str):
    if not isinstance(o, dict):
        return "the answer was not one JSON object"
    o = repair_story(o, target)
    beats = o["beats"]
    probs = []
    if len(beats) < max(5, int(target * 0.75)):
        probs.append(f"only {len(beats)} beats - write exactly {target}")
    if not o["places"]:
        probs.append('"places" is empty - describe every place once')
    if any(not str(c.get("outfit") or "").strip() for c in o["cast"]) and len(o["cast"]) > 0:
        missing = [c["id"] for c in o["cast"] if not str(c.get("outfit") or "").strip()]
        if len(missing) > len(o["cast"]) // 2:
            probs.append(f"cast members without an outfit: {', '.join(missing[:5])}")
    long = sum(1 for b in beats if len(str(b.get("line") or "").split()) > 30)
    if long > max(1, len(beats) // 8):
        probs.append(f"{long} lines are too long - one short sentence per beat")
    if language.lower().startswith(("bangla", "bengali")):
        latin = sum(1 for b in beats if len(re.findall(r"[A-Za-z]{3,}", str(b.get("line") or ""))) > 1)
        if latin > max(2, len(beats) // 5):
            probs.append(f"{latin} lines are not written in Bangla script")
    try:
        import script_validator as SV
        probs.extend(SV.check_originality(o))
    except Exception:
        pass
    return True if not probs else "; ".join(probs)


def check_staging(o, wanted: list[int]):
    if not isinstance(o, dict):
        return "the answer was not one JSON object"
    shots = [x for x in (o.get("shots") or o.get("beats") or []) if isinstance(x, dict)]
    got = {int(x.get("i")) for x in shots if str(x.get("i", "")).lstrip("-").isdigit()}
    if len(got & set(wanted)) < max(1, int(len(wanted) * 0.6)):
        return f"return one entry per beat with \"i\" = {wanted[0]}..{wanted[-1]}"
    return True


# ----------------------------------------------------------------------------------------------------------------------
# merge story + staging into the screenplay format (screenwriter.to_story understands it)
# ----------------------------------------------------------------------------------------------------------------------
POS = {"far_left": "far_left", "left": "left", "center": "center", "centre": "center", "middle": "center", "right": "right", "far_right": "far_right",
       "center_left": "center_left", "center_right": "center_right"}


def merge(story: dict, shots: dict[int, dict]) -> dict:
    out = {k: story.get(k) for k in ("title", "description", "tags", "hashtags", "thumbnail_text", "thumbnail_face", "music_mood", "palette", "era")
           if story.get(k) is not None}
    places = []
    for p in story.get("places") or []:
        objs = [ob for ob in (p.get("objects") or []) if (isinstance(ob, dict) and ob.get("what")) or isinstance(ob, str)]
        desc = " ".join(x for x in [str(p.get("description") or ""), f"Walls: {p['walls']}." if p.get("walls") else "",
                                    f"Floor: {p['floor']}." if p.get("floor") else "", f"Light: {p['light']}." if p.get("light") else ""] if x)
        places.append({"id": p["id"], "set": p.get("set") or p.get("description") or p["id"], "time": p.get("time") or "", "description": desc,
                       "dressing": (p.get("dressing") or []) + objs, "extras": p.get("extras") or [], "walls": p.get("walls") or "",
                       "floor": p.get("floor") or "", "light": p.get("light") or ""})
    out["places"] = places
    out["cast"] = story.get("cast") or []
    out["bible"] = story.get("bible") or {}
    beats = []
    for i, b in enumerate(story.get("beats") or [], start=1):
        nb = {k: b[k] for k in ("speaker", "line", "acting", "emotion", "place", "tag", "highlight", "graphic", "headline") if b.get(k) not in (None, "")}
        sh = shots.get(i) or {}
        if sh.get("shows"):
            nb["shows"] = str(sh["shows"])
        who = []
        for a in sh.get("who") or []:
            if not isinstance(a, dict) or not a.get("id"):
                continue
            w = {"id": a["id"], "slot": POS.get(str(a.get("position") or a.get("slot") or "").lower().replace(" ", "_"), ""),
                 "view": a.get("view") or "", "pose": a.get("pose") or "", "action": a.get("action") or "", "expression": a.get("expression") or ""}
            f = str(a.get("facing") or "").lower()
            if f in ("left", "right"):
                w["facing"] = f
            elif f == "camera" and not w["view"]:
                w["view"] = "front"
            for k in ("hold", "hold2", "walk_to", "emote", "label"):
                if a.get(k):
                    w[k] = POS.get(str(a[k]).lower(), a[k]) if k == "walk_to" else a[k]
            who.append(w)
        if who:
            nb["who"] = who
        props = []
        for p in sh.get("props") or []:
            if isinstance(p, dict) and p.get("what"):
                where = str(p.get("where") or "")
                props.append(f"{p['what']} on the wall" if "wall" in where else f"{p['what']} on the table" if re.search(r"table|counter|desk", where) else str(p["what"]))
            elif isinstance(p, str):
                props.append(p)
        if props:
            nb["props"] = props
        if isinstance(sh.get("extras"), dict) and sh["extras"].get("who") and int(sh["extras"].get("count") or 0) > 0:
            nb["extras"] = sh["extras"]
        for k in ("shot", "focus", "move", "sfx"):
            if sh.get(k):
                nb[k] = sh[k]
        if isinstance(sh.get("graphic"), dict) and sh["graphic"].get("template") and not nb.get("graphic"):
            nb["graphic"] = sh["graphic"]
        beats.append(nb)
    out["beats"] = beats
    return out


# ----------------------------------------------------------------------------------------------------------------------
def write(s: dict, writer, extra: str, facts: str, script: str, mode: str, era: str) -> dict | None:
    """The two-step writer. Returns a screenplay (or None when even the story could not be written)."""
    genre = genre_of(s["video_type"])
    target = K.target_beats(s["duration_seconds"])
    lang = s["language"]
    base = f"VIDEO IDEA / TOPIC:\n{s['topic']}\n" + (f"\nCREATOR'S WISHES: {s['extra_instructions']}\n" if s.get("extra_instructions") else "")
    if facts:
        base += f"\nFACTS TO RESPECT (never invent numbers or dates):\n{facts[:4500]}\n"
    if script:
        how = ("POLISH this script: keep its story, facts, order and voice; split it into short spoken beats." if mode == "polish" else
               "REWRITE this script for the video length, keeping its message and facts.")
        base += f"\n{how}\nTHE CREATOR'S SCRIPT:\n<<<\n{script[:10000]}\n>>>\n"
    if extra:
        base += f"\n{extra[:3000]}\n"
    system = story_system(s, genre, target, era)
    log(f"Story engine: step 1 - the story ({genre}, {target} beats)")
    story = writer.ask(system, base + f"\nWrite the story now: ONE JSON object with exactly {target} beats.", schema=True,
                       max_out=16000, validate=lambda o: check_story(o, target, lang))
    if not isinstance(story, dict) or not story.get("beats"):
        return None
    story = repair_story(story, target)
    # STEP 2: staging in small chunks
    sys2 = staging_system(s, story.get("era") or era)
    cast_txt = json.dumps([{k: c.get(k) for k in ("id", "name", "role", "outfit")} for c in story["cast"]], ensure_ascii=False)
    places_txt = json.dumps([{k: p.get(k) for k in ("id", "set", "description", "objects", "extras", "time")} for p in story["places"]], ensure_ascii=False)[:6000]
    shots: dict[int, dict] = {}
    beats = story["beats"]
    n = len(beats)
    step = 8
    prev = ""
    for a in range(0, n, step):
        idx = list(range(a + 1, min(n, a + step) + 1))
        listing = "\n".join(f"{i}. place={beats[i - 1].get('place', '')} speaker={beats[i - 1].get('speaker', 'narrator')} "
                            f"emotion={beats[i - 1].get('emotion', '')}{' GRAPHIC=' + beats[i - 1]['graphic'].get('template', '') if isinstance(beats[i - 1].get('graphic'), dict) else ''}: "
                            f"{beats[i - 1].get('line', '')}" for i in idx)
        user = (f"CAST: {cast_txt}\nPLACES: {places_txt}\n" + (f"THE SHOT BEFORE: {prev}\n" if prev else "") +
                f"\nStage beats {idx[0]}-{idx[-1]} (one entry each):\n{listing}")
        log(f"Story engine: step 2 - staging beats {idx[0]}-{idx[-1]}")
        got = writer.ask(sys2, user, schema=True, max_out=9000, validate=lambda o, w=idx: check_staging(o, w), quick=True)
        if isinstance(got, dict):
            for x in got.get("shots") or got.get("beats") or []:
                try:
                    shots[int(x.get("i"))] = x
                except (TypeError, ValueError):
                    continue
            last = shots.get(idx[-1]) or {}
            prev = json.dumps({k: last.get(k) for k in ("shows", "shot", "who")}, ensure_ascii=False)[:800]
        else:
            warn(f"Staging of beats {idx[0]}-{idx[-1]} failed - the director stages them by itself")
    log(f"Story engine: {len(shots)}/{n} beats staged by the AI")
    sp = merge(story, shots)
    sp["_engine"] = "two-step"
    return sp
