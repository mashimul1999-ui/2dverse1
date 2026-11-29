"""
Self-checks (no internet, no AI key needed):  python tests/check_engine.py
  1. src/engine_vocab.json matches the drawing engine (run tools/sync_vocab.py if not)
  2. every preset, era and list in the catalogue uses things the engine can draw
  3. every item a hand can hold really draws something
  4. every example plan in prompts/examples/ turns into a valid video plan
  5. custom scripts keep every word; plans pasted with ``` fences are understood
  6. front / three-quarter / back views draw every costume and hat without errors; designed objects draw
  7. the asset intelligence and the offline planner behave
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import catalog as C  # noqa: E402
import director as D  # noqa: E402
import screenwriter as SW  # noqa: E402
from resolver import Resolver, offline_design  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

ok = True


def check(cond, msg):
    global ok
    print(("OK   " if cond else "FAIL ") + msg)
    ok &= bool(cond)


with sync_playwright() as p:
    b = p.chromium.launch(args=["--allow-file-access-from-files"])
    pg = b.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto((ROOT / "flat" / "flat.html").as_uri())
    pg.wait_for_function("window.FS && FS.gfx")
    live = pg.evaluate("""() => ({sets: FS.sets.NAMES, props: FS.props.KINDS, icons: FS.ICONS, expr: FS.rig.EXPRESSIONS, tmpl: FS.gfx.TEMPLATES,
                                  costumes: FS.wardrobe.COSTUMES, headwear: FS.wardrobe.HEADWEAR, animals: FS.animals.KINDS})""")
    empty = pg.evaluate("""(items) => { FS.P = FS.palette('warm_paper'); return items.filter(k => !FS.props.held(k, 0, 0, {T: 0, t: 0, frame: 0, spec: {duration: 1}}, {action: 'idle', _seed: 1})); }""",
                        [h for h in C.HOLD + C.HOLD2 if h])
    # every costume x view and every hat in front view, plus a designed object
    looks = [{"costume": c, "headwear": h, "hair": "long", "glasses": True, "beard": "full"} for c, h in
             zip(live["costumes"], (live["headwear"] * 3)[:len(live["costumes"])])]
    views_err = pg.evaluate("""(looks) => { const bad = [];
        FS.P = FS.palette('warm_paper');
        for (const v of ['front', 'three_quarter', 'back']) for (const L of looks) {
          try { const a = {id: 'x', look: L, view: v, pose: 'stand', action: 'talk', talk: true, expression: 'happy', hold: 'phone', _x: 1000, _facing: 1, _seed: 3};
                const svg = FS.rig.draw(a, {T: 1, t: 1, frame: 3, spec: {duration: 2, mouth: []}});
                if (!svg || svg.indexOf('NaN') >= 0) bad.push(v + ':' + L.costume); } catch (e) { bad.push(v + ':' + L.costume + ':' + e.message); } }
        return bad; }""", looks)
    custom = pg.evaluate("""(r) => { FS.ASSETS = {thing: r}; return FS.custom.held('thing', 0, 0, FS.P) + FS.custom.prop({kind: 'thing'}, FS.P); }""",
                         offline_design("legal notice", "hold", "25,00,000 taka"))
    b.close()
check(not views_err, f"front / three-quarter / back views draw every costume {views_err[:4]}")
check("<text" in custom and "25,00,000" in custom, "designed objects draw (with the text from the script)")
saved = json.loads((ROOT / "src" / "engine_vocab.json").read_text())
check(all(saved[k] == v for k, v in live.items()), "engine_vocab.json is up to date with flat/*.js")
check(not errs, "engine loads without JavaScript errors")
check(not empty, f"every hand-held item draws something {empty or ''}")
check(set(C.TEMPLATES) - {"map"} <= set(live["tmpl"]), "all infographic templates exist")
bad = []
for name, pr in C.PRESETS.items():
    for k, v in pr.items():
        lists = {"costume": C.COSTUMES, "headwear": C.HEADWEAR, "hair": C.LOOK["hair"], "beard": C.LOOK["beard"], "skin": C.LOOK["skin"],
                 "accessory": C.LOOK["accessory"], "aura": C.LOOK["aura"], "head": C.LOOK["head"], "species": C.LOOK["species"],
                 "hair_color": C.LOOK["hair_color"], "build": C.LOOK["build"]}
        if k in lists and v not in lists[k]:
            bad.append(f"{name}.{k}={v}")
check(not bad, f"all {len(C.PRESETS)} presets use valid parts {bad[:5]}")
bad = []
for era, e in C.ERAS.items():
    bad += [f"{era}: set {x}" for x in e.get("sets", []) if x not in C.SETS]
    bad += [f"{era}: preset {x}" for x in e.get("presets", []) if x not in C.PRESETS]
    bad += [f"{era}: prop {x}" for x in e.get("props", []) if x not in C.PROPS]
    bad += [f"{era}: hold {x}" for x in e.get("hold", []) + e.get("hold2", []) if x not in C.HOLD + C.HOLD2]
    bad += [f"{era}: animal {x}" for x in e.get("animals", []) if x not in C.ANIMALS]
check(not bad, f"all {len(C.ERAS)} eras reference real sets/presets/props {bad[:5]}")

s = {"video_type": "story", "language": "English", "duration_seconds": 60, "format": "shorts", "topic": "test", "extra_instructions": "", "series": ""}
for f in sorted((ROOT / "prompts" / "examples").glob("*.json")):
    plan = json.loads(f.read_text(encoding="utf-8"))
    if any("who" in b or "place" in b for b in plan["beats"]):
        plan = SW.to_story(plan, s, D.RES, plan.get("era") or "modern")
    final, issues = D.normalize(plan, dict(s, language="Bangla" if "bangla" in f.name else "English"), "my.channel", [], {"characters": []})
    cast = {c["id"] for c in final["cast"]}
    actors_ok = all(a["id"] in cast for b in final["scenes"] for a in b["flat"].get("actors", []))
    check(len(final["scenes"]) == len(plan["beats"]) and actors_ok and not [i for i in issues if "speaker" in i],
          f"example {f.name}: {len(final['scenes'])} beats, cast {len(cast)}")

# v4: battles get two armies of the beat's own era, markets get crowds, the narration reads the items on screen
plan = json.loads((ROOT / "tests" / "fixtures" / "law2_plassey.json").read_text(encoding="utf-8"))
plan = SW.to_story(plan, s, D.RES, plan.get("era") or "modern")
final, issues = D.normalize(plan, dict(s, language="English"), "my.channel", [], {"characters": []})
bat = [b["flat"]["battle"] for b in final["scenes"] if b["flat"].get("battle")]
check(bat and bat[0]["ally"]["look"].get("costume") == "mughal_armor" and bat[0]["enemy"]["look"].get("costume") == "redcoat",
      "a Plassey battle inside a modern story gets Mughal soldiers against redcoats")
check(any(b["flat"].get("crowds") for b in final["scenes"] if b["flat"]["set"]["name"] in ("bazaar", "market_street")), "the bazaar gets a crowd")

vs = next(b for b in final["scenes"] if (b["flat"].get("graphic") or {}).get("template") == "vs")
check("Knows your secrets" in vs["dialogue"] and "Must prove himself" in vs["dialogue"], "the narration reads every item the graphic shows")
import render as RD  # noqa: E402
rv = RD.reveal_times(["Talks a lot", "Seems ordinary"], [[0.2, 0.5, "Talks"], [0.5, 0.6, "a"], [0.6, 0.9, "lot."], [1.2, 1.5, "Seems"], [1.5, 2.0, "ordinary."]])
check(rv == [0.2, 1.2], "graphic items pop up exactly when they are spoken")

script = "[tea stall, today]\nNarrator: Three months. His friend had no job.\nArnob: Great news! But why did you quit?\nThe lesson: listen first."
beats = D.split_script(script)
check(" ".join(x["line"] for x in beats).split() == "Three months. His friend had no job. Great news! But why did you quit? listen first.".split(),
      "custom script split into beats without changing words")
check(D.parse_plan("Here you go:\n```json\n{\"title\": \"x\", \"cast\": [], \"beats\": [{\"line\": \"hi\"}],}\n```") is not None,
      "plans pasted from an AI chat (with ``` and trailing commas) are understood")
check(D.detect_era("How did the Roman legions win?") == "ancient_rome" and D.detect_era("Pharaoh Khufu") == "ancient_egypt", "eras are detected from topics")
R = Resolver("modern")
check(R.match("set", "Rafi's small kitchen") == "kitchen" and R.match("set", "Roman senate") == "roman_forum" and R.match("costume", "লুঙ্গি") == "lungi"
      and R.match("hold", "চা") == "cup" and R.match("preset", "Roman general") == "roman_centurion", "the asset intelligence understands plain words")
R2 = Resolver("ancient_rome")
check(R2.thing("hold", "Roman wax tablet") != "tablet", "modern objects never stand in for ancient ones")
topic = ("The 48 Laws of Power: Law 4 by Robert Greene. Always say less than necessary. The Ancient Roman military hero Coriolanus bragged "
         "about his victories, became unpopular, lost all the public support he once had and was banished from Rome.")
sp = SW.offline(dict(s, topic=topic, video_type="lesson"), [], "ancient_rome", R2)
crowds = sum(1 for b in sp["beats"] if b.get("crowd"))
check(len(sp["beats"]) >= 5 and sp["cast"][0]["name"] == "Coriolanus" and crowds <= 1 and sp["beats"][0]["graphic"]["template"] == "title_card",
      f"offline planner: {len(sp['beats'])} beats, hero {sp['cast'][0]['name']}, crowd in {crowds} beat(s), book card first")
# v5: places, outfits, extras and every object a line names
plan5 = json.loads((ROOT / "tests" / "fixtures" / "v5_magic_drink.json").read_text(encoding="utf-8"))
plan5 = SW.to_story(plan5, s, D.RES, "modern")
final5, _ = D.normalize(plan5, dict(s, language="English"), "my.channel", [], {"characters": []})
sc = {b["scene_id"]: b["flat"] for b in final5["scenes"]}
looks = {c["id"]: c["look"] for c in final5["cast"]}
check(looks["leo"]["costume"] == "burglar" and looks["baba"]["costume"] == "leader_robe" and looks["rafi"].get("top_pattern") == "checks",
      "outfits: the thief wears a burglar outfit (not a suit), the guru a robe, Rafi a checked shirt")
check(sc["s01"]["set"]["name"] == "market_street" and sum(g["count"] for g in sc["s01"].get("crowds", [])) >= 8 and any(g.get("motion") == "walk" for g in sc["s01"]["crowds"]),
      "the bazar has sellers, browsing shoppers and people walking through")
check(sc["s04"]["set"]["name"] == "cult_hall" and any(g.get("pose") == "kneel" for g in sc["s04"].get("crowds", [])), "the cult hall has robed followers kneeling")
check(any(p["kind"] == "safe" for p in sc["s09"]["props"]) and any(p["kind"] == "safe" and p.get("open") for p in sc["s12"]["props"]),
      "the safe is in the room when it is mentioned, and stays open once it was opened")
check(any(a.get("hold") == "lockpick" for a in sc["s10"]["actors"]) and any(a.get("hold") == "flashlight" for a in sc["s08"]["actors"]), "tools are in hands")
import items as IT  # noqa: E402
check(IT.place_of("They staged dramatic healings in public squares") == "square" and IT.place_of("The stock market crashed") == "" and IT.find("You're safe now") == [],
      "place and object words are understood without false alarms")
import speech_text as ST  # noqa: E402
check(ST.clean("Logic vs. emotion. One, 1. Keep it simple.", "English") == "Logic versus emotion. One, Keep it simple." and "বনাম" in ST.clean("যুক্তি vs আবেগ", "Bangla"),
      "the voice says 'versus' and never reads a list number twice")
import prompt_kit as K  # noqa: E402
check(K.validate_screenplay(K.EXAMPLE, 5) is True and K.validate_screenplay({"beats": [{"speaker": "x", "line": "hi"}]}, 20) is not True,
      "the screenplay checker accepts a good script and rejects a broken one")
studio = (ROOT / "prompts" / "PROMPT_STUDIO.html").read_text(encoding="utf-8")
check("/*DATA*/null" not in studio and all((ROOT / "prompts" / "genres" / f"{k}.md").is_file() for k in C.VIDEO_TYPES),
      "copy-ready prompts exist for every video type (+ the Prompt Studio page)")
sys.exit(0 if ok else 1)
