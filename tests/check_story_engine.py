"""
Offline checks for the v6 two-step story engine (story first, then staging in small parts) with a fake AI:
  * a normal answer becomes a complete, staged plan
  * a sloppy answer (speaker missing from the cast, a place written as words, no staging) is REPAIRED, not lost
  * the beat count survives; places, outfits, positions and facing reach the engine
Run: python tests/check_story_engine.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import director as D  # noqa: E402
import screenwriter as SW  # noqa: E402
import story_engine as SE  # noqa: E402

fails = 0


def check(ok, what):
    global fails
    print(("OK   " if ok else "FAIL ") + what)
    fails += 0 if ok else 1


STORY = {
    "title": "400 cups to 60", "description": "x", "tags": ["a"], "hashtags": ["#a"], "thumbnail_text": "400 TO 60", "music_mood": "calm", "era": "modern",
    "bible": {"hook": "400 cups a day became 60", "hero": "Rakib", "want": "save his father's stall"},
    "places": [{"id": "stall", "set": "tea stall", "time": "day", "description": "a 30-year-old tea stall in the bazar",
                "walls": "corrugated tin", "floor": "mud", "light": "morning sun",
                "objects": [{"what": "wall clock", "where": "back wall"}, {"what": "shelves of jars", "where": "floor left"}],
                "extras": [{"who": "tea customers", "count": 3, "doing": "sipping tea", "where": "background"}]}],
    "cast": [{"id": "rakib", "name": "Rakib", "gender": "male", "age_group": "adult", "role": "tea seller's son", "voice_style": "young",
              "outfit": "light blue panjabi, checked gamchha on the shoulder", "look": {"skin": "tan", "hair": "short"}},
             {"id": "harun", "name": "Harun", "gender": "male", "age_group": "elder", "role": "father", "voice_style": "old, warm",
              "outfit": "white panjabi and white tupi", "look": {"skin": "brown", "beard": "full"}}],
    "beats": [{"speaker": "narrator", "line": "Four hundred cups a day became sixty.", "emotion": "serious", "place": "stall", "headline": "400 to 60!"},
              {"speaker": "harun", "line": "Son, the stove is yours now.", "emotion": "tender", "place": "stall"},
              {"speaker": "rakib", "line": "I will make it exactly like you, Abba.", "emotion": "hopeful", "place": "stall"},
              {"speaker": "Karim", "line": "This tea is nothing like your father's!", "emotion": "angry", "place": "stall"},
              {"speaker": "narrator", "line": "The milkman's bill grew to twelve thousand taka.", "emotion": "worried", "place": "milk shop"},
              {"speaker": "rakib", "line": "Maybe I should not copy him at all.", "emotion": "thinking", "place": "stall"},
              {"speaker": "narrator", "line": "On Eid he served his own new tea.", "emotion": "hopeful", "place": "stall"},
              {"speaker": "harun", "line": "Now it is truly your stall.", "emotion": "proud", "place": "stall"},
              {"speaker": "narrator", "line": "Never step into a great man's shoes.", "emotion": "serious",
               "graphic": {"template": "title_card", "kicker": "Robert Greene", "title": "The 48 Laws of Power", "number": "LAW 41"}},
              {"speaker": "narrator", "line": "What will you make your own?", "emotion": "warm"}]}


class FakeWriter:
    available = ["Gemini"]

    def __init__(self, staging=True):
        self.staging = staging
        self.calls = []

    def ask(self, system, user, schema=None, max_out=0, validate=None, quick=False, **k):
        self.calls.append(user[:40])
        if "Write the story now" in user:
            out = json.loads(json.dumps(STORY))
            ok = validate(out) if validate else True
            return out if ok is True else None
        if "Stage beats" in user:
            if not self.staging:
                return None
            idx = [int(x.split(".")[0]) for x in user.split("one entry each):\n")[1].splitlines() if x.split(".")[0].isdigit()]
            shots = []
            for i in idx:
                shots.append({"i": i, "shows": f"shot {i}: Rakib at the stove, customers behind", "shot": "close" if i % 2 else "medium", "focus": "rakib",
                              "move": "push_in", "who": [{"id": "rakib", "position": "left", "facing": "right", "view": "three_quarter", "pose": "stand",
                                                          "action": "talk", "expression": "worried", "hold": "kettle" if i == 3 else ""},
                                                         {"id": "harun", "position": "right", "facing": "left", "view": "three_quarter", "action": "listen"}],
                              "props": [{"what": "glass of tea", "where": "on the table"}]})
            return {"shots": shots}
        return None


s = {"video_type": "lesson", "language": "English", "duration_seconds": 35, "format": "shorts", "topic": "Law 41", "extra_instructions": "", "series": ""}
w = FakeWriter()
sp = SE.write(s, w, "", "", "", "polish", "modern")
check(sp and len(sp["beats"]) == 10 and sum(1 for c in w.calls if c.startswith("CAST")) == 2, "story in 1 request, staging in 2 small requests (8 + 2 beats)")
check(any(c["id"] == "karim" for c in sp["cast"]), "a speaker missing from the cast is added (not rejected)")
check(any(p["id"] == "milkshop" or "milk" in p["id"] for p in sp["places"]), "a place written as words becomes a new place")
b3 = sp["beats"][2]
check(b3["who"][0]["slot"] == "left" and b3["who"][0]["facing"] == "right" and b3["who"][0]["hold"] == "kettle", "positions, facing and objects in hands reach the plan")
st = SW.to_story(sp, s, D.RES, "modern")
final, issues = D.normalize(st, s, "my.channel", [], {"characters": []})
check(len(final["scenes"]) == 10, f"the director keeps every beat ({len(final['scenes'])})")
f3 = final["scenes"][2]["flat"]
check(any(a.get("facing") == "right" for a in f3["actors"]), "facing survives into the engine plan")
props = [p for p in final["scenes"][1]["flat"].get("props", [])]
check(any(p.get("kind") == "clock_wall" or "clock" in p.get("kind", "") for p in props), f"the place's objects are in the scene ({[p['kind'] for p in props]})")
w2 = FakeWriter(staging=False)
sp2 = SE.write(s, w2, "", "", "", "polish", "modern")
st2 = SW.to_story(sp2, s, D.RES, "modern")
final2, _ = D.normalize(st2, s, "my.channel", [], {"characters": []})
check(len(final2["scenes"]) == 10 and all(b["flat"].get("actors") or b["flat"].get("graphic") or b["flat"].get("broll") for b in final2["scenes"]),
      "if the staging step fails, the director still stages every beat")
check(SE.genre_of("comedy") == "story" and SE.genre_of("biography") == "history" and SE.genre_of("fable") == "kids", "old video types map onto the 5 kinds")
print("all good" if not fails else f"{fails} problem(s)")
sys.exit(1 if fails else 0)
