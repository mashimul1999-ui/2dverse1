# How it works - without technical words

```
Your idea / your script / your AI plan
 └─ 1 WRITERS    src/writer.py     asks Gemini Flash models (shuffled, 3 s switch, 10 tries each, then Flash-Lite;
 │                                 backups Groq, OpenRouter, Cerebras, Mistral) and logs
 │    ROOM       src/screenwriter  what happened. STORY ENGINE (src/story_engine.py, v6): step 1 writes the story bible,
 │                                 places (walls, floor, light, objects + where), outfits and lines; step 2 stages every 8
 │                                 beats (positions, facing, actions, hands, shots, graphics). Answers are repaired, not lost.
 │               src/resolver.py   The asset intelligence turns every word into something drawable (and designs new
 │                                 objects/clothes/hats, saved in memory/assets.json).
 │               src/director.py   checks everything, picks views and name tags, applies the MEMORY (same faces and
 │                                 voices as before), adds armies to battles and crowds to markets/courts (right era),
 │                                 and makes the narration read every item a graphic shows.
 │               src/items.py      SCENE INTELLIGENCE (v5): reads every line and the "shows" note; puts every named
 │                                 object in the scene (hand / table / floor next to its owner, kept in frame and kept in
 │                                 the room), moves narration to the place it talks about, fills places with extras
 │                                 (sellers, shoppers, followers, tellers, travellers ...), brings named people in.
 │                                 No AI? The offline planner builds a simple video from your text.
 └─ 2 VOICES     src/tts_gen.py +  Gemini voice actors perform each line with its delivery style (one line per request,
 │               voice_gemini.py   3 at a time; new and old Gemini voice APIs). Backups, each for the WHOLE video:
 │               voice_engines.py  Gemini Live, ElevenLabs, Sarvam, local open models, then Microsoft. Numbers, money
 │               speech_text.py    and years are turned into words first. Remembered characters keep their voice.
 └─ 2b LIP-SYNC  src/lipsync.py    Rhubarb Lip Sync listens to every line and picks one of 9 mouth shapes per frame.
 └─ 3 DRAWING    src/render.py +   a hidden browser draws every frame (30 per second) from the recipes:
 │               flat/*.js         characters (rig.js + wardrobe.js), animals (animals.js), places (sets.js, world.js),
 │                                 props (props.js, items.js, library.js = 188-item library), places built from them
 │                                 (places.js), outfits and cloth patterns (outfits.js), infographics (graphics.js), history (history.js:
 │                                 courts, empires, armies). Bodies, hands, eyes and mouths come from anatomy.js; calm
 │                                 gestures on key words from motion.js; battles and crowds from flat.js.
 │                                 Graphic items pop up when the narrator says them.
 │                                 Maps of any year come from motion/ (historical borders).
 └─ 4 EDITING    src/render.py     soft cross-fades between moments, invisible cuts inside a moment, sound effects
 │                                 placed automatically, ambience, music, loudness, subtitles file, 3 thumbnails.
 └─ 5 DELIVERY   src/publish.py    Release page with everything, optional YouTube upload, memory saved to the repository.
```

The prompt kit (`prompts/`) and the built-in director use the same instructions (`src/prompt_kit.py`), built from the
catalogue (`src/catalog.py`) and the engine's own list of what it can draw (`src/engine_vocab.json`).

## Glossary
| Word | Meaning |
|---|---|
| **GitHub Actions** | Free cloud computers that run the "Make a video" button |
| **Secret** | A locked box in your repository settings for keys |
| **Beat** | One short moment of the video: one line + one picture (2-4 seconds) |
| **Viseme** | A mouth shape (closed for m/b/p, wide for "aa", round for "o" ...) |
| **Acting note** | A few words in the script that tell the voice actor how to say a line ("whispering, scared") |
| **Preset** | A ready-made character recipe (roman_soldier, wizard, chef ...) |
| **Plan** | The full list of beats in JSON - written by the AI director or by any AI chat using the prompt kit |
| **Release** | The download page of a finished video on GitHub |
| **LUFS** | How loud a video feels; YouTube uses -14 |
