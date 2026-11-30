"""
The writers' room: writes the screenplay (story, dialogue, shots) with the AI - or, with no AI at all, builds a
sensible one from your topic or script - and turns it into the engine's plan (places, people, clothes, props, camera),
with every unknown thing designed by the asset intelligence (resolver.py).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog as C  # noqa: E402
import prompt_kit  # noqa: E402
from common import env, warn  # noqa: E402
import story_engine  # noqa: E402
import items as ITEMS  # noqa: E402
from resolver import GENERIC_NAMES, Resolver, norm  # noqa: E402

VIEWS = ["front", "three_quarter", "side", "back"]
SIDE_ACTIONS = {"walk", "run", "march", "attack", "throw", "fly", "push", "pull", "dig", "fish", "block", "sword_raise"}


# ---------------------------------------------------------------------------
# 1. Writing with the AI
# ---------------------------------------------------------------------------
def write(s: dict, writer, extra: str, facts: str, script: str, mode: str, era: str, fixed: list[dict]) -> dict | None:
    # v6: the two-step story engine (story first, then staging in small parts) - reliable even on Flash-Lite
    if not fixed and (env("STORY_ENGINE", "two-step") or "two-step") != "one-step":
        try:
            sp = story_engine.write(s, writer, extra, facts, script, mode, era)
        except Exception as e:  # never lose the video because of the new engine
            warn(f"Story engine error ({e}) - using the one-step screenplay")
            sp = None
        if sp and sp.get("beats"):
            return sp
        warn("The two-step story engine could not write the story - trying the one-step screenplay")
    system = prompt_kit.screenplay_system(s, extra, era)
    target = prompt_kit.target_beats(s["duration_seconds"])
    lang = s["language"]
    base = f"VIDEO IDEA / TOPIC:\n{s['topic']}\n" + (f"\nCREATOR'S WISHES: {s['extra_instructions']}\n" if s["extra_instructions"] else "")
    if facts:
        base += f"\nFACTS TO RESPECT (never invent numbers or dates):\n{facts[:5000]}\n"
    if fixed:
        listing = "\n".join(f'{i}. [{b["speaker"] or "?"}] {b["line"]}' + (f'   (scene note: {b["hint"]})' if b["hint"] else "") for i, b in enumerate(fixed))
        user = (base + "\nTHE CREATOR WROTE THE SCRIPT - these numbered lines are FINAL. Return exactly one beat per line, in order, with "
                "\"index\" = the line number and \"line\" = the same words. [Name] means that character speaks. You decide everything else "
                "(cast, acting notes, places, who is on screen, views, actions, objects, shots, graphics).\n\n" + listing)
        n = len(fixed)

        def ok_fixed(o):
            got = len([b for b in (o or {}).get("beats", []) if isinstance(b, dict)]) if isinstance(o, dict) else 0
            return True if got >= max(1, int(n * 0.9)) else f"you returned {got} beats - return exactly {n}, one per numbered line"
        out = writer.ask(system, user, schema=True, max_out=16000, validate=ok_fixed)
        return out if isinstance(out, dict) and out.get("beats") else None
    if script:
        how = ("POLISH this script: keep its story, facts, order and voice; tighten the wording, add natural dialogue where it helps, "
               "split into short beats and plan all visuals." if mode == "polish" else
               "REWRITE this script completely for the video length (keep its message and facts), then plan all visuals.")
        base += f"\n{how}\nTHE CREATOR'S SCRIPT:\n<<<\n{script[:12000]}\n>>>\n"
    if target <= 45:
        out = writer.ask(system, base + f"\nWrite the complete screenplay now: ONE JSON object with exactly {target} beats.", schema=True,
                         max_out=20000, validate=lambda o: prompt_kit.validate_screenplay(o, target, lang, video_type=s.get("video_type", "story"), strict_lesson=(s.get("video_type") == "lesson" and target == 28)))
        return out if isinstance(out, dict) and out.get("beats") else None
    # long videos: write in parts so every answer stays small and complete
    parts = (target + 39) // 40
    per = target // parts
    first = writer.ask(system, base + f"\nThis is a long video ({target} beats). Write the FULL cast and metadata, an \"outline\" list of {parts} "
                                     f"short part summaries, and the beats of PART 1 only (exactly {per} beats).", schema=True, max_out=20000,
                       validate=lambda o: prompt_kit.validate_screenplay(o, per, lang))
    if not isinstance(first, dict) or not first.get("beats"):
        return None
    outline = first.get("outline") or []
    beats = list(first["beats"])
    for k in range(2, parts + 1):
        cast_txt = json.dumps([{x: c.get(x) for x in ("id", "name", "role")} for c in first.get("cast", [])], ensure_ascii=False)
        prev = json.dumps(beats[-4:], ensure_ascii=False)[:3000]
        user = (base + f"\nCONTINUE the screenplay. Cast: {cast_txt}\nOutline: {json.dumps(outline, ensure_ascii=False)}\n"
                f"Last beats so far: {prev}\nWrite ONLY the beats of PART {k} of {parts} (exactly {per} beats) as "
                "{\"cast\": <same cast>, \"beats\": [...]}" + (" - the final part must end the video properly." if k == parts else "."))
        more = writer.ask(system, user, schema=True, max_out=20000,
                          validate=lambda o: prompt_kit.validate_screenplay(dict(o, cast=first.get("cast", [])) if isinstance(o, dict) else o, per, lang))
        if isinstance(more, dict) and more.get("beats"):
            beats += more["beats"]
        else:
            warn(f"Part {k} of the long script failed - the video will be shorter")
            break
    first["beats"] = beats
    return first


# ---------------------------------------------------------------------------
# 2. Offline planner (no AI available): a real video from the topic or script alone
# ---------------------------------------------------------------------------
STOP_CAPS = {"the", "a", "an", "and", "but", "or", "he", "she", "it", "they", "we", "i", "you", "his", "her", "their", "this", "that",
             "law", "laws", "power", "book", "chapter", "always", "never", "when", "then", "after", "before", "in", "on", "at", "of",
             "ancient", "roman", "greek", "egyptian", "medieval", "modern", "english", "bangla", "today", "one", "two", "three"}
NAMES = {"bangla": {"male": ["Tariq", "Rubel", "Mahbub", "Hasib", "Imran"], "female": ["Farhana", "Nabila", "Sadia", "Tahmina", "Tasnima"]},
         "default": {"male": ["Sam", "Leo", "Omar", "Daniel", "Arjun"], "female": ["Maya", "Sara", "Lina", "Nora", "Priya"]}}
KEY_EXPR = [(r"brag|boast|arrogan|proud|glory|victor|won|win", "smug", "explain"), (r"angry|furious|rage|hate|fight|attack", "angry", "point"),
            (r"lost|loss|banish|exile|fail|died|death|sad|alone|unpopular|cry", "sad", "idle"), (r"shock|sudden|surpris|discover", "shocked", "idle"),
            (r"think|wonder|idea|plan|secret", "thinking", "think"), (r"happy|joy|celebrat|success|love", "happy", "celebrate"),
            (r"fear|afraid|scared|danger", "scared", "scared_hide"), (r"money|rich|wealth|pay|gold|taka|টাকা", "excited", "present"),
            (r"speak|said|say|talk|told|tell|word|silence|less", "neutral", "talk")]
CROWD_WORDS = r"public|people|crowd|citizens|army|soldiers|everyone|nation|mob|audience|support|জনগণ|মানুষ"


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?।])\s+", re.sub(r"\s+", " ", text.strip()))
    return [p.strip() for p in parts if len(p.split()) >= 2]


def offline(s: dict, script_lines: list[dict], era: str, R: Resolver, facts: str = "") -> dict:
    topic = s["topic"].strip()
    lang = "bangla" if s["language"].lower().startswith(("bangla", "bengali")) else "default"
    E = C.ERAS.get(era) or C.ERAS["modern"]
    # people named in the text
    text = topic + " " + " ".join(b["line"] for b in script_lines)
    book = re.search(r"^(.*?)\s+by\s+([A-Z][\w.]+(?:\s+[A-Z][\w.]+)?)", topic)
    author = book.group(2) if book else ""
    law = re.search(r"\b(?:law|rule|lesson|chapter)\s*(\d+)", topic, re.I)
    names = []
    for m in re.finditer(r"(?<![.!?]\s)(?<!^)\b([A-Z][a-z]{3,}(?:\s[A-Z][a-z]+)?)\b", text):
        w = m.group(1)
        if w.lower() in STOP_CAPS or w.split()[0].lower() in STOP_CAPS or (author and w in author) or w in names:
            continue
        if any(w.lower() in x for x in ("rome", "greece", "egypt", "china", "india", "bangladesh", "dhaka", "greene", "robert")):
            continue
        names.append(w)
    names = names[:3]
    presets = E.get("presets") or ["office_worker", "teacher"]
    cast = []
    for i, n in enumerate(names):
        role_preset = R.match("preset", re.search(rf"([\w\s]{{0,40}}){re.escape(n)}", text).group(1) if re.search(rf"([\w\s]{{0,40}}){re.escape(n)}", text) else "") or presets[i % len(presets)]
        cast.append({"id": norm(n).replace(" ", "_"), "name": n, "gender": C.PRESETS.get(role_preset, {}).get("gender", "male"),
                     "age_group": C.PRESETS.get(role_preset, {}).get("age_group", "adult"), "preset": role_preset, "look": {}})
    if not cast:
        g = "male"
        cast.append({"id": "main", "name": NAMES[lang][g][0], "gender": g, "age_group": "adult", "preset": presets[0], "look": {}})
    hero = cast[0]["id"]
    sets = E.get("sets") or ["street"]
    beats: list[dict] = []
    if script_lines:
        lines = script_lines
    else:
        from director import split_script  # same splitter as for your own scripts (keeps every word)
        src = topic
        if facts and len(split_script(topic, max_words=14)) < 5:
            # a short topic ("History of Dhaka City") becomes a real narrated video from the researched facts
            want = prompt_kit.target_beats(s["duration_seconds"])
            sents = [x.strip() for x in re.split(r"(?<=[.!?।])\s+", re.sub(r"\s+", " ", facts))
                     if 6 <= len(x.split()) <= 30 and not re.match(r"(https?:|source|reference|\W)", x.strip(), re.I)]
            src = topic.rstrip(".!?") + ". " + " ".join(sents[:max(6, want - 3)])
        lines = split_script(src, max_words=14)
    law_line = ""
    start = 0
    if book and not script_lines and lines:
        beats.append({"speaker": "narrator", "line": lines[0]["line"], "emotion": "mysterious",
                      "graphic": {"template": "title_card", "kicker": author, "title": book.group(1).split(":")[0].strip(),
                                  "number": f"LAW {law.group(1)}" if law else "", "subtitle": ""}})
        start = 1
        if len(lines) > 1:
            law_line = lines[1]["line"]
            beats.append({"speaker": "narrator", "line": law_line, "emotion": "serious", "graphic": {"template": "big_text", "text": law_line}})
            start = 2
    crowd_used, story_on, n_scene = False, False, 0
    names_low = [c["name"].lower() for c in cast]
    for i, b in enumerate(lines[start:], start):
        ln = b["line"]
        low = ln.lower()
        spk = "narrator"
        if b.get("speaker"):
            match = next((c["id"] for c in cast if norm(c["name"]) == norm(b["speaker"])), None)
            if not match and norm(b["speaker"]) not in GENERIC_NAMES and len(cast) < 5:
                cast.append({"id": norm(b["speaker"]).replace(" ", "_") or f"p{len(cast)}", "name": b["speaker"], "gender": "male",
                             "age_group": "adult", "preset": presets[len(cast) % len(presets)], "look": {}})
                match = cast[-1]["id"]
            spk = match or "narrator"
        if any(n in low for n in names_low) or spk != "narrator":
            story_on = True
        if i == start and not book and len(lines) > 3:
            beats.append({"speaker": spk, "line": ln, "emotion": "mysterious", "graphic": {"template": "big_text", "text": ln}})
            continue
        if not story_on and not script_lines and i % 3 == 0:
            beats.append({"speaker": "narrator", "line": ln, "emotion": "serious", "graphic": {"template": "quote" if '"' in ln or "“" in ln else "big_text", "text": ln}})
            continue
        expr, act = "neutral", "talk" if spk != "narrator" else "idle"
        for pat, e, a in KEY_EXPR:
            if re.search(pat, low):
                expr, act = e, a
                break
        who_id = spk if spk != "narrator" else next((c["id"] for c in cast if c["name"].lower() in low), hero)
        place = b.get("hint") or sets[(n_scene // 3) % len(sets)]
        shots = ["wide", "close", "medium", "close", "wide", "medium"]
        beat = {"speaker": spk, "line": ln, "emotion": {"smug": "proud", "angry": "angry", "sad": "sad", "shocked": "shocked"}.get(expr, "serious"),
                "place": place, "who": [{"id": who_id, "view": "front" if n_scene % 2 else "three_quarter", "pose": "stand", "action": act, "expression": expr,
                                         "hold": (E.get("hold") or [""])[n_scene % max(1, len(E.get("hold") or [""]))] if act in ("present", "explain") else ""}],
                "shot": shots[n_scene % len(shots)], "focus": who_id, "move": "zoom_punch" if expr == "shocked" else "push_in"}
        if re.search(CROWD_WORDS, low) and not crowd_used and E.get("presets"):
            citizen = next((p for p in E["presets"] if "citizen" in p or "peasant" in p or "village" in p), E["presets"][-1])
            beat["crowd"] = {"preset": citizen, "count": 10, "action": "idle", "expression": "angry" if re.search(r"unpopular|lost|against|banish", low) else "neutral"}
            beat["shot"] = "wide"
            crowd_used = True
        if len(cast) > 1 and n_scene % 2 == 1:
            other = cast[1]["id"] if who_id == cast[0]["id"] else cast[0]["id"]
            beat["who"].append({"id": other, "view": "three_quarter", "pose": "stand", "action": "idle", "expression": "neutral"})
        if E.get("props") and n_scene % 3 == 0:
            beat["props"] = [E["props"][n_scene % len(E["props"])]]
        n_scene += 1
        beats.append(beat)
    end_line = law_line or (lines[-1]["line"] if lines else topic)
    if beats and not beats[-1].get("graphic"):
        beats.append({"speaker": "narrator", "line": end_line, "emotion": "confident", "graphic": {"template": "lesson_card", "text": end_line}})
    words = topic.split()
    if book and law_line:
        title = f"{book.group(1).split(':')[0].strip()}: Law {law.group(1) if law else ''} - {law_line.rstrip('.')}".replace("Law  -", "-")
    else:
        title = lines[0]["line"] if lines and len(lines[0]["line"]) < 90 else " ".join(words[:12]) + "..."
    return {"title": title[:95], "description": topic[:500],
            "tags": [w.strip(".,:").lower() for w in words if len(w) > 3][:10], "hashtags": [],
            "thumbnail_text": (f"LAW {law.group(1)}" if law else " ".join(words[:3])), "music_mood": C.VIDEO_TYPES[s["video_type"]]["music"],
            "era": era, "cast": cast, "beats": beats, "_offline": True}


# ---------------------------------------------------------------------------
# 3. Screenplay -> engine plan (the format director.normalize() understands)
# ---------------------------------------------------------------------------
def _count(text: str, default: int = 10) -> int:
    m = re.search(r"(\d+)", str(text or ""))
    return max(3, min(30, int(m.group(1)))) if m else default


def to_story(sp: dict, s: dict, R: Resolver, era: str) -> dict:
    """Map the screenplay's plain words onto the engine (designing unknown things), returning a plan for normalize()."""
    E = C.ERAS.get(era) or C.ERAS["modern"]
    default_set = (E.get("sets") or ["street"])[0]
    cast = []
    for i, c in enumerate(sp.get("cast") or []):
        if not isinstance(c, dict):
            continue
        look = dict(c.get("look") or {})
        sp_ = R.match("animal", look.get("species") or "") or (look.get("species") if look.get("species") in C.LOOK["species"] else "")
        if not sp_ and R.match("animal", f"{c.get('role', '')} {c.get('name', '')}") and not c.get("preset"):
            role_words = norm(c.get("role", ""))
            if any(w in role_words.split() for w in ("cat", "dog", "lion", "horse", "dragon", "owl", "fox", "rabbit", "tortoise", "turtle", "crow")):
                sp_ = R.match("animal", role_words)
        if sp_:
            look["species"] = sp_
        explicit = R.match("preset", c.get("preset") or "")
        # a written outfit beats a preset guessed from the job title ("rickshaw garage OWNER" is not a rickshaw puller)
        preset = explicit or ("" if sp_ in C.ANIMALS or str(c.get("outfit") or "").strip() else R.match("preset", c.get("role") or ""))
        if look.get("costume"):
            look["costume"] = R.thing("costume", look["costume"])
        if look.get("headwear") and norm(look["headwear"]) not in ("none", "no", ""):
            hw = R.thing("headwear", look["headwear"])
            if hw == "hijab":
                look["hair"] = "hijab"
            look["headwear"] = hw
        elif "headwear" in look:
            look["headwear"] = "none"
        if look.get("hair") and look["hair"] not in C.LOOK["hair"]:
            hn = norm(look["hair"]).replace(" ", "_")
            look["hair"] = next((h for h in sorted(C.LOOK["hair"], key=len, reverse=True) if h in hn), "")
            if not look["hair"]:
                look.pop("hair")
        if c.get("outfit"):
            look = outfit_to_look(str(c["outfit"]), look, R, has_preset=bool(explicit))
        if not preset and not c.get("look") and c.get("outfit"):
            preset = R.match("preset", c.get("outfit") or "")
        cast.append(dict(c, look=look, preset=preset))
    places = {str(p.get("id")): p for p in (sp.get("places") or []) if isinstance(p, dict) and p.get("id")}
    beats = []
    for i, b in enumerate(sp.get("beats") or []):
        if not isinstance(b, dict):
            continue
        g = b.get("graphic") if isinstance(b.get("graphic"), dict) and b["graphic"].get("template") else None
        nb = {k: b[k] for k in ("index", "part", "speaker", "line", "emotion", "caption", "highlight", "tag", "time", "weather", "flashback", "headline",
                                "sfx", "headline", "stamp", "bubble_by", "bubble_text", "sign", "acting") if k in b}
        if g:
            nb.update(visual="graphic", graphic=g, set=b.get("place") if b.get("place") in ("paper", "dark", "maroon") else "paper",
                      camera={"shot": "wide", "move": "static"})
            beats.append(nb)
            continue
        place = b.get("place") or b.get("set") or ""
        pl = places.get(str(place)) if isinstance(place, str) else None
        if pl:   # a place defined once at the top: its background, time and objects carry over to every beat set there
            nb["place_id"] = str(place)
            place = pl.get("set") or pl.get("description") or place
            if pl.get("time") and not nb.get("time"):
                nb["time"] = pl["time"]
        st = R.match("set", place) or (R.match("set", items_place_set(pl.get("description", ""))) if pl else "")
        if not st and pl:   # no ready background fits: the background generator builds one from the description
            st, nb["set_params"] = "composed", compose_params(pl)
        st = st or default_set
        nb.update(visual="scene", set=st)
        actors = []
        for a in (b.get("who") or b.get("actors") or [])[:4]:
            if isinstance(a, str):
                a = {"id": a}
            if not isinstance(a, dict):
                continue
            act = R.match("action", a.get("action") or "", "idle")
            na = {"id": a.get("id"), "slot": a.get("slot") or "", "pose": a.get("pose") or "", "action": act,
                  "expression": R.match("expression", a.get("expression") or "", "")}
            v = norm(a.get("view") or "").replace(" ", "_")
            na["view"] = {"3/4": "three_quarter", "three_quarters": "three_quarter", "profile": "side", "frontal": "front"}.get(v, v)
            for k in ("hold", "hold2"):
                if a.get(k) and norm(a[k]) not in ("none", "nothing"):
                    na[k] = R.thing("hold", re.sub(r"['\"“‘][^'\"”’]*['\"”’]", "", str(a[k])).strip() or a[k], label=_label_from(a[k]))
                    if _label_from(a[k]):
                        na["hold_label"] = _label_from(a[k])
            for k in ("emote", "walk_to", "ride", "label", "facing"):
                if a.get(k):
                    na[k] = a[k]
            actors.append(na)
        nb["actors"] = actors
        props = []
        for p in (b.get("props") or [])[:5]:
            word = p.get("kind") if isinstance(p, dict) else p
            if not word:
                continue
            on = "table" if re.search(r"\b(on|at) (the )?table|desk\b", norm(word)) else ("wall" if re.search(r"wall|hanging|calendar|clock|frame|poster", norm(word)) else "floor")
            clean = re.sub(r"\b(on|at) (the )?(table|desk|wall|floor)\b", "", str(word)).strip() or word
            k = next(iter(ITEMS.find(clean)), "") or R.thing("prop", clean, label=_label_from(word))
            if k:
                props.append({"kind": k, "on": p.get("on", on) if isinstance(p, dict) else on,
                              "slot": (p.get("slot") if isinstance(p, dict) else None) or ["far_right", "far_left", "center", "right", "left"][len(props) % 5]})
        if pl:
            props += place_dressing(pl, R, {p["kind"] for p in props})
        nb["props"] = props
        if b.get("shows"):
            nb["shows"] = str(b["shows"])
        place_extras = (pl or {}).get("extras") if pl and not ITEMS.place_of(json.dumps(pl, ensure_ascii=False)) else None
        if not b.get("crowd") and (b.get("extras") or place_extras):
            ex = b.get("extras") or place_extras
            ex = ex[0] if isinstance(ex, list) and ex else ex
            if isinstance(ex, dict) and (ex.get("who") or ex.get("preset") or ex.get("look")):
                b = dict(b, crowd={"preset": ex.get("preset") or ex.get("who") or ex.get("look"), "count": ex.get("count") or 6,
                                   "action": ex.get("doing") or ex.get("action") or "idle"})
        if b.get("crowd"):
            cr = b["crowd"] if isinstance(b["crowd"], dict) else {"preset": str(b["crowd"]), "count": _count(b["crowd"])}
            from director import detect_era
            E2 = C.ERAS.get(detect_era(f"{place} {cr.get('preset', '')}"), E) if detect_era(f"{place} {cr.get('preset', '')}") != "modern" else E
            pr = R.match("preset", cr.get("preset") or "") or next((x for x in (E2.get("presets") or []) if "citizen" in x or "peasant" in x or "village" in x),
                                                                  (E2.get("presets") or ["office_worker"])[-1])
            nb["crowd"] = {"preset": pr, "count": cr.get("count") or _count(cr.get("preset")), "action": R.match("action", cr.get("action") or "", "idle")}
            if re.search(r"angry|furious|protest|riot|shout", norm(json.dumps(cr))):
                nb["crowd"]["expression"] = "angry"
        cam = b.get("camera") if isinstance(b.get("camera"), dict) else {}
        nb["camera"] = {"shot": b.get("shot") or cam.get("shot") or "", "focus": b.get("focus") or cam.get("focus") or "",
                        "move": b.get("move") or cam.get("move") or ""}
        for _vk in ("insert", "deadline", "hook_banner", "stat_pills", "style_mode", "caption_style"):
            if b.get(_vk):
                nb[_vk] = b[_vk]
        beats.append(nb)
    out = {k: sp.get(k) for k in ("title", "description", "tags", "hashtags", "thumbnail_text", "thumbnail_face", "music_mood", "palette",
                                  "episode_summary", "cliffhanger", "series_premise", "running_jokes") if sp.get(k) is not None}
    out.update(era=era, cast=cast, beats=beats, places=list(places.values()))
    return out


# where an object stands in a place -> world x (the engine draws wall things on the back wall, furniture behind people)
WHERE_X = [(r"back wall.*left|left.*back wall|left wall", 430), (r"back wall.*right|right.*back wall|right wall", 1570), (r"back wall|wall", None),
           (r"floor left|left corner|on the left|\bleft\b", 470), (r"floor right|right corner|on the right|\bright\b", 1530),
           (r"centre back|center back|middle|centre|center", 1000)]


def place_dressing(pl: dict, R: Resolver, have: set) -> list[dict]:
    """A place's objects, each in its own spot: wall things spread along the back wall, floor things in the corners."""
    out, wall_x = [], [700, 1300, 1000, 430, 1570]
    for ob in (pl.get("dressing") or [])[:7]:
        what, where = (ob.get("what", ""), str(ob.get("where", "")).lower()) if isinstance(ob, dict) else (str(ob), "")
        if not what:
            continue
        k = next(iter(ITEMS.find(str(what))), "") or R.match("prop", what) or R.thing("prop", what)
        if not k or k in have:
            continue
        p = {"kind": k}
        if re.search(r"table|counter|desk", where) or re.search(r"\bon the (table|counter|desk)\b", what.lower()):
            p.update(on="table", slot=["left", "right", "center"][len(out) % 3])
        else:
            x = None
            for rx, xx in WHERE_X:
                if re.search(rx, where):
                    x = xx
                    break
            if x is None:
                x = wall_x[len([q for q in out if q.get("_wall")]) % len(wall_x)] if "wall" in where else [470, 1530, 1000, 300, 1700][len(out) % 5]
            p["x"] = x
            if "wall" in where:
                p["_wall"] = True
        out.append(p)
        have.add(k)
    for p in out:
        p.pop("_wall", None)
    return out


COLOURS = {"white": "#efebe4", "cream": "#efe2cf", "beige": "#e6d8bf", "yellow": "#efd88f", "green": "#cfe0c8", "mint": "#d3e8dc", "blue": "#cddbe8",
           "sky": "#d8e6ef", "pink": "#efd3d6", "red": "#c9746a", "maroon": "#7a3a40", "brown": "#b08a68", "wood": "#a8784e", "grey": "#d4d4d0",
           "gray": "#d4d4d0", "orange": "#efc29a", "purple": "#d6cbe3", "tin": "#9aa3ab", "brick": "#b0654c", "mud": "#c4a77c", "stone": "#bdb5a6",
           "dark": "#3a3f4a", "black": "#3a3a3e", "teal": "#a9cfc8", "lime": "#dcebb4"}


def _colour(text: str, default: str) -> str:
    for w, c in COLOURS.items():
        if re.search(rf"\b{w}", str(text or "").lower()):
            return c
    return default


def compose_params(pl: dict) -> dict:
    """place words -> the background generator's settings (inside / outside / street, wall and floor colour, window, light)."""
    text = " ".join(str(pl.get(k) or "") for k in ("set", "description", "walls", "floor", "light")).lower()
    kind = "street" if re.search(r"street|road|lane|alley|city|town|footpath|রাস্তা|গলি", text) else \
        "outdoor" if re.search(r"field|river|garden|park|forest|beach|village|courtyard|yard|sky|hill|lake|pond|মাঠ|নদী|বাগান|উঠোন", text) else "indoor"
    out = {"kind": kind}
    if kind == "indoor":
        out["wall"] = _colour(pl.get("walls") or text, "#e9e2d4")
        out["floor"] = _colour(pl.get("floor") or "", "#d8cdb8")
        out["tiles"] = bool(re.search(r"tile|marble|mosaic", str(pl.get("floor") or "")))
        out["window"] = not re.search(r"no window|windowless|basement|cell", text)
        out["panel"] = not re.search(r"plain wall", text)
    elif kind == "outdoor":
        out["floor"] = _colour(pl.get("floor") or text, "#b8c88f")
    if re.search(r"night|dark|candle", str(pl.get("light") or "") + " " + str(pl.get("time") or "")):
        out["night"] = True
    return out


def items_place_set(text: str) -> str:
    """'a crowded fish bazar with tin-roof stalls' -> market_street (the place recipe's background)."""
    k = ITEMS.place_of(text)
    return ITEMS.PLACES[k]["set"] if k else ""


COLOR_WORDS = ("black", "white", "grey", "gray", "red", "maroon", "blue", "navy", "green", "olive", "yellow", "mustard", "orange", "brown",
               "beige", "cream", "pink", "purple", "teal", "gold", "silver")
PATTERN_WORDS = {"striped": "stripes", "stripes": "stripes", "pinstripe": "pinstripe", "checked": "checks", "checkered": "checks", "check": "checks",
                 "plaid": "plaid", "tartan": "plaid", "polka": "dots", "dotted": "dots", "floral": "floral", "flowery": "floral", "printed": "print"}


def outfit_to_look(text: str, look: dict, R: Resolver, has_preset: bool = False) -> dict:
    """'black turtleneck, dark gloves, black beanie' -> costume burglar-like, colours, headwear, pattern.
    Plain words are mapped onto the engine; anything unknown is designed by the resolver."""
    t = norm(text)
    out = dict(look or {})
    for rx, acc in ((r"gamchha|gamcha|গামছা|checked (cloth|towel|scarf) on", "gamchha"), (r"apron|এপ্রন", "apron"), (r"\bnecktie\b|\btie\b", "tie"),
                    (r"earring|দুল", "earrings"), (r"necklace|হার", "necklace"), (r"stethoscope", "stethoscope"), (r"\bscarf\b|dupatta|orna|ওড়না", "scarf")):
        if not out.get("accessory") and re.search(rx, t):
            out["accessory"] = acc if acc != "scarf" or not re.search(r"dupatta|orna|ওড়না", t) else "dupatta"
            break
    t = re.sub(r"(checked|checkered|striped)\s+(gamchha|gamcha|cloth|towel|scarf|lungi)", r"\2", t)   # the pattern belongs to that piece, not the shirt
    if has_preset:   # the ready-made character already has the right clothes: take only the pattern and glasses from the words
        for w, pat in PATTERN_WORDS.items():
            if re.search(rf"\b{w}\b", t):
                out.setdefault("top_pattern", pat)
                break
        if re.search(r"glasses|spectacles|চশমা", t):
            out["glasses"] = True
        return out
    if not out.get("costume"):
        guess = R.match("preset", text)
        if guess and guess in C.PRESETS and C.PRESETS[guess].get("costume"):
            for k, v in C.PRESETS[guess].items():
                out.setdefault(k, v)
        else:
            k = R.match("costume", text)
            if k:
                out["costume"] = k
    words = t.split()
    # a colour belongs to the garment right after it: "green checked lungi, white vest" = white top, green lungi
    TOP = r"shirt|t-?shirt|vest|panjabi|punjabi|kurta|blouse|saree|sari|sweater|jacket|blazer|coat|hoodie|robe|top|uniform|dress|fatua|suit|kameez"
    BOTTOM = r"lungi|trousers|pants|jeans|skirt|salwar|shorts|dhoti"
    HEAD = r"cap|hat|tupi|turban|scarf|hijab|headscarf|beanie|helmet|hood"
    for m in re.finditer(rf"\b({'|'.join(COLOR_WORDS)})\b(?:\s+(?:and\s+\w+|checked|striped|plaid|floral|dotted|printed|light|dark|thin|thick|long|short|cotton|silk|old|new))*\s+({TOP}|{BOTTOM}|{HEAD})\b", t):
        col = {"gray": "grey"}.get(m.group(1), m.group(1))
        g = m.group(2)
        if re.fullmatch(TOP, g) and not out.get("top_color"):
            out["top_color"] = col
        elif re.fullmatch(BOTTOM, g):
            out.setdefault("pants_color", col)
            if g == "lungi":
                out.setdefault("trim_color", col)
        elif re.fullmatch(HEAD, g):
            out.setdefault("headwear_color", col)
    mb = re.search(rf"\b({'|'.join(COLOR_WORDS)})\s+(border|trim|edge|piping|buttons)\b", t)
    if mb:
        out.setdefault("trim_color", {"gray": "grey"}.get(mb.group(1), mb.group(1)))
    cols = [w for w in words if w in COLOR_WORDS]
    if cols and not out.get("top_color") and not out.get("pants_color"):
        out["top_color"] = {"gray": "grey"}.get(cols[0], cols[0])
    for w, pat in PATTERN_WORDS.items():
        if re.search(rf"\b{w}\b", t):
            out.setdefault("top_pattern", pat)
            break
    if not out.get("headwear"):
        hw = R.match("headwear", text)
        if hw and re.search(r"hat|cap|beanie|hood|turban|helmet|scarf|tupi|crown|mask|bandana|beret|fez|hijab|টুপি|পাগড়ি", t):
            out["headwear"] = hw
    if re.search(r"glasses|spectacles|চশমা", t):
        out["glasses"] = True
    return out


def _label_from(word) -> str:
    """'wall calendar 2024' -> '2024'; 'notice: 25,00,000 taka' -> '25,00,000 taka' (text written on the object)."""
    w = str(word)
    m = re.search(r"['\"“‘]([^'\"”’]{1,20})['\"”’]", w) or re.search(r":\s*(.{1,20})$", w) or re.search(r"\b(1[0-9]{3}|20[0-9]{2})\b", w)
    return m.group(1).strip() if m else ""
