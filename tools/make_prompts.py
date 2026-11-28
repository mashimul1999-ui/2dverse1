"""
Writes the copy-paste prompt kit into prompts/ from the live catalogue (so the prompts always match what the
engine can draw). Run after changing the catalogue or the engine:   python tools/make_prompts.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import catalog as C  # noqa: E402
import prompt_kit as K  # noqa: E402

out = ROOT / "prompts"
(out / "genres").mkdir(parents=True, exist_ok=True)
for old in (out / "genres").glob("*.md"):
    old.unlink()


def page(title: str, prompt: str) -> str:
    """A markdown page whose prompt sits in ONE code block - GitHub shows a copy button at its top-right corner."""
    fence = "~~~~~~"
    return (f"# {title}\n\n"
            "**How to use:** click the **copy button** (two squares) at the top-right of the grey box below - it copies the whole "
            "prompt WITH the JSON format. Paste it into Gemini, ChatGPT, Claude or any AI chat, fill in the `MY VIDEO` part "
            "(idea, language, length), send it, then paste the AI's JSON answer into the **Make a video** form "
            "(*Who writes the script?* = **Use my script from the box below**, *What to do with your script* = "
            "**It is a finished plan from the prompt kit**).\n\n"
            "Easier: **Actions → Get a script prompt → Run workflow** fills in your idea, language and length for you.\n\n"
            f"{fence}text\n{prompt}\n{fence}\n")


(out / "MASTER_PROMPT.md").write_text(page("Script prompt - any video type", K.human_prompt("story")), encoding="utf-8")
index = ["# Copy a script prompt (with the JSON format)", "",
         "Pick your video type. Each page has ONE grey box with a **copy button** - it copies the prompt and the format together.",
         "Or run **Actions → Get a script prompt** to get it already filled in with your idea, language and length.",
         "Or open **[PROMPT_STUDIO.html](PROMPT_STUDIO.html)** (download it and double-click) for a page with a big Copy button.", "",
         "| Video type | Prompt |", "|---|---|"]
data = {}
for key, v in C.VIDEO_TYPES.items():
    (out / "genres" / f"{key}.md").write_text(page(f"Script prompt - {v['label']}", K.human_prompt(key)), encoding="utf-8")
    index.append(f"| {v['label']} | [copy prompt with format](genres/{key}.md) |")
    data[key] = {"label": v["label"], "prompt": K.human_prompt(key)}
(out / "COPY_PROMPTS.md").write_text("\n".join(index) + "\n", encoding="utf-8")
# Prompt Studio: one offline page with a type picker, fill-in fields and a Copy button
tpl = (ROOT / "tools" / "prompt_studio_template.html").read_text(encoding="utf-8")
import json  # noqa: E402
(out / "PROMPT_STUDIO.html").write_text(tpl.replace("/*DATA*/null", json.dumps(K.studio_data(), ensure_ascii=False)), encoding="utf-8")
print(f"wrote prompts/COPY_PROMPTS.md, MASTER_PROMPT.md, PROMPT_STUDIO.html and {len(C.VIDEO_TYPES)} genre prompts")

# ---- docs/WORLDS_AND_ERAS.md (reference of everything the engine can draw)
doc = ["# Worlds, eras and everything the engine can draw", "",
       "This page is generated from the engine (`python tools/make_prompts.py`). Pictures: "
       "[places](gallery/sets.jpg) · [characters](gallery/characters.jpg) · [animals](gallery/animals.jpg) · "
       "[armies, riders, weather](gallery/crowds_riders_weather.jpg)", "",
       "## Eras - what the director uses for each time period", "", "| Era | Places | People (presets) | Props / in hands / animals | Notes |", "|---|---|---|---|---|"]
for k, e in C.ERAS.items():
    doc.append(f"| `{k}` | {', '.join(e.get('sets', []))} | {', '.join(e.get('presets', []))} | "
               f"{', '.join(e.get('props', []) + e.get('hold', []) + e.get('hold2', []) + e.get('animals', []))} | {e.get('notes', '')} |")
doc += ["", "## Places (sets)", "", "| Name | What it is |", "|---|---|"] + [f"| `{k}` | {C.SET_TEXT.get(k, '')} |" for k in C.SETS]
doc += ["", "Every place also works at `\"time\"`: " + ", ".join(C.TIMES) + " and with `\"weather\"`: " + ", ".join(w for w in C.WEATHER if w) + "."]
doc += ["", "## Ready-made characters (presets)", "", "| Preset | What it is made of |", "|---|---|"] + \
       [f"| `{k}` | {', '.join(f'{a}={b}' for a, b in v.items())} |" for k, v in C.PRESETS.items()]
doc += ["", "## Costumes", "", ", ".join(f"`{x}`" for x in C.COSTUMES), "", "## Hats, helmets and headdresses", "", ", ".join(f"`{x}`" for x in C.HEADWEAR),
        "", "## Animals", "", ", ".join(f"`{x}`" for x in C.ANIMALS), "", "## Things to hold", "", "Right hand: " + ", ".join(f"`{x}`" for x in C.HOLD if x),
        "", "Left hand: " + ", ".join(f"`{x}`" for x in C.HOLD2 if x), "", "## Props", "", ", ".join(f"`{x}`" for x in C.PROPS),
        "", "## Poses, actions, faces", "", "Poses: " + ", ".join(C.POSES), "", "Actions: " + ", ".join(C.ACTIONS), "",
        "Animal actions: " + ", ".join(C.ANIMAL_ACTIONS), "", "Expressions: " + ", ".join(C.EXPRESSIONS), "", "Emotes: " + ", ".join(x for x in C.EMOTES if x),
        "", "## Infographics", "", "| Template | Fields |", "|---|---|"] + [f"| `{k}` | {v} |" for k, v in C.TEMPLATES.items()]
doc += ["", "## Camera", "", "Shots: " + ", ".join(C.SHOTS) + ". Moves: " + ", ".join(C.MOVES) + ". Slots (positions): " + ", ".join(C.SLOTS) + ".",
        "", "## Sound effects", "", ", ".join(C.SFX_NAMES) + " - plus your own files in `assets/sfx/` (matched by file name)."]
(ROOT / "docs" / "WORLDS_AND_ERAS.md").write_text("\n".join(doc) + "\n", encoding="utf-8")
print("wrote docs/WORLDS_AND_ERAS.md")
