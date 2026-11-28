"""
Prints the complete script prompt (with the JSON format), filled in with the form's idea, type, language and length,
into the workflow run's Summary page inside a code box - GitHub puts a COPY button on it.
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import prompt_kit as K  # noqa: E402
from director import parse_settings  # noqa: E402

os.environ.setdefault("STORY_TOPIC", "")
s = parse_settings()
topic = os.environ.get("STORY_TOPIC", "").strip()
shape = "vertical Shorts (9:16)" if s["format"] == "shorts" else "landscape (16:9)"
prompt = K.human_prompt(s["video_type"], topic=topic, language=s["language"], seconds=s["duration_seconds"], fmt=shape,
                        series=os.environ.get("SERIES_NAME", "").strip())
(ROOT / "build").mkdir(exist_ok=True)
(ROOT / "build" / "prompt.txt").write_text(prompt, encoding="utf-8")
fence = "~~~~~~"
summary = (f"## Your script prompt - {s['video_type']} - {s['duration_seconds']} s - {s['language']}\n\n"
           "1. Click the **copy button** at the top-right of the grey box (it copies the prompt AND the JSON format).\n"
           "2. Paste it into Gemini, ChatGPT or Claude" + ("" if topic else " and replace `[describe your video idea here]` with your idea") + ".\n"
           "3. Copy the AI's JSON answer → **Actions → Make a video** → *Who writes the script?* = **Use my script from the box below** → paste → "
           "*What to do with your script* = **It is a finished plan from the prompt kit**.\n\n"
           f"{fence}text\n{prompt}\n{fence}\n")
if os.environ.get("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
        f.write(summary)
print(prompt)
