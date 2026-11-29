# The prompt kit - make any video with any AI chat

Want full control of every scene, or want to use Gemini / ChatGPT / Claude / Copilot (the free versions work)? Use
these prompts. Each one teaches the AI how to write a strong screenplay for one type of video and what this engine can
draw: hook, story, dialogue, acting notes for the voices, places, costumes, animals, props, views, camera moves, sounds
and infographics. Every prompt already contains the **JSON format** the studio needs, so the AI's answer can be used
as it is.
Anything the engine does not have yet can simply be described in words ("a cracked clay pot", "a red headscarf with a
gold border"). The studio designs it automatically and remembers the design for later videos.

The prompts are written so that even the small free models (Gemini Flash-Lite) give a usable script. They have:

- an exact beat plan ("beats 3-15 STORY ...");
- a short worked example;
- a checklist the AI must go through before answering.

## Three ways to copy a prompt (with its format) in one click

| Way | How |
|---|---|
| **1. Get a script prompt (easiest)** | **Actions** tab → **Get a script prompt** → **Run workflow**. Pick the video type, type your idea, language and length → green button. Open the finished run: the prompt is in a grey box with a **copy button** (two squares) at its top-right. It is already filled in with your idea. |
| **2. One page per video type** | Open [COPY_PROMPTS.md](COPY_PROMPTS.md) → click your video type → click the **copy button** at the top-right of the grey box. Replace the `[square brackets]` with your idea after pasting. |
| **3. Prompt Studio page** | Download [PROMPT_STUDIO.html](PROMPT_STUDIO.html) (open it, then the **download raw file** button) and double-click it. Choose the type, idea, language and length, then press **Copy Prompt with Format**. Works offline. |

> Why not a copy button inside the **Make a video** form? GitHub's Run workflow form only allows plain text boxes and
> lists - it cannot show buttons. The three ways above are the closest one-click options GitHub allows.

## Then make the video

1. Paste the prompt into your AI chat and send it.
2. The AI answers with one block of JSON (text that starts with `{`). Copy all of it.
3. **Actions** → **Make a video** → **Run workflow**, and fill in the form:
   - *Who writes the script?* = **Use my script from the box below**;
   - paste the JSON into the script box;
   - *What to do with your script* = **It is a finished plan from the prompt kit - use it as it is**;
   - press the green button.

Long scripts can also be saved as `scripts/my_script.json` (**Add file → Create new file** → paste → **Commit**). Then
choose *Use my script file*.

Tip: ask the AI for changes in the same chat ("make beat 4 funnier", "add a dragon", "make it 90 seconds"), then copy
the new JSON.

## Which prompt?
| File | For |
|---|---|
| `genres/story.md` | short films and drama |
| `genres/series.md` | one episode of a series (tell the AI what happened before, or let the studio remember it) |
| `genres/comedy.md` | comedy skits |
| `genres/history.md` | history documentaries (Roman Empire, Mughals, World Wars, 1971 ...) |
| `genres/mythology.md` | gods, heroes and legends |
| `genres/biography.md` | the life of a famous historical person |
| `genres/lesson.md` | life lessons / book explainers |
| `genres/explainer.md` | education and how-things-work |
| `genres/kids.md`, `genres/fable.md` | children's stories and animal fables |
| `genres/scifi.md`, `genres/fantasy.md` | space, robots, aliens; wizards, knights, dragons |
| `genres/mystery.md` | family-friendly spooky mysteries |
| `genres/motivational.md`, `genres/facts.md`, `genres/news.md`, `genres/documentary.md` | inspiring, top-10, news, nature/science |
| `MASTER_PROMPT.md` | any type (you describe the type yourself) |

## What the director does with your finished JSON

When you paste a complete plan (JSON), the AI writer is **not** asked to write anything. Your words stay yours.
The director only makes the plan drawable and complete:
1. **Repairs** it: AI-chat extras (```, trailing commas) are removed, missing fields get sensible values, and
   unknown ids are matched to your cast.
2. **Translates plain words into drawings**: places, clothes and outfits, hats, props and things in hands. Anything
   the engine does not have yet is **designed** (with Gemini if you have a key, otherwise by the offline designer)
   and remembered.
3. **Stages every beat** (scene intelligence): named objects appear, narration moves to the place it describes,
   extras fill busy places, battles get armies, named people join, and big objects stay in the room.
4. **Keeps faces and voices** from memory, adds name tags, picks views and cameras, and plans cuts.
5. **Words on screen are spoken**: if a graphic shows items the line does not say, the line is extended to read them.

## Examples
`examples/` has finished plans you can run as they are or show to your AI as a model:

- `lesson_law4_screenplay.json` - the screenplay format: a modern office story, then ancient Rome, front and
  three-quarter views, objects described in words;
- `history_roman_empire.json`, `comedy_robot_waiter.json`, `kids_fable_tortoise.json`;
- `bangla_lesson_atomic_habits.json` - the older, more detailed format, which still works.

## Even easier
You don't need the prompt kit at all. Type a topic in the form, and the built-in AI writer (a free Gemini key, see
[../docs/AI_KEYS.md](../docs/AI_KEYS.md)) uses the very same instructions. The prompt kit is for when you want to see and
edit every beat before the video is made.

These prompt files are generated by `python tools/make_prompts.py` from the engine's catalogue, so they always match
what the engine can draw.
