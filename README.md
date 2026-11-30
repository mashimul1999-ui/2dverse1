# Flat Studio v9 — Studio Production Edition (100% Free · Zero Credit Card)

> **100% Free & Zero Credit Card Guarantee:** Every single feature in Flat Studio v9 runs completely free on your laptop or GitHub Actions free tier—no paid subscriptions, no credit card, no proprietary plugins.
>
> **New in v9 (Studio Production Edition):**
> - **Ultra-Natural Free Voice Engine (`src/voice_gemini.py`, `src/tts_gen.py`, `src/voice_engines.py`, `src/audio.py`):**
>   - Removed retired `gemini-3.1-flash-tts-preview`; wired Bangladeshi drama acting personas (`drama_delivery_style`) directly into `gemini-3.8-flash-tts` / `gemini-3.8-flash-lite-tts` + native 2-speaker `MultiSpeakerVoiceConfig` helper (`build_multispeaker_payload`).
>   - Upgraded unlimited free **Microsoft Edge Neural TTS (`edge-tts`)** with natural breath-boundary phrase splitting (`split_natural_phrases`), formant-safe studio character timbre EQ (`character_timbre_af`, differentiating multiple Bangla speakers cleanly without robotic pitch warping), broadcast warm vocal mastering (`POLISH`), location-matched acoustic room EQ (`ACOUSTIC_SPACE`), drama-aware breath pacing (`drama_tail_seconds`), and instant disk caching (`.voice_cache/`).
>   - Enforced zero-cost / no-card default voice fallback chain (`Gemini Free -> Gemini Live Free -> Free Local Open-Source Neural -> Unlimited Free Edge Neural -> gTTS`).
> - **Cinema L/J-Cuts & Subtle Stereo Panning (`src/audio.py`, `src/render.py`):** Natural `-0.22s` J-cut dialogue lead-ins and speaker-position stereo panning (`-26%` left to `+26%` right).
> - **Gemini 3.1 Native Image Backplates (`src/asset_factory.py`):** Migrated off retired Imagen 3 to `gemini-3.1-flash-image` with multi-turn room-consistency anchoring (optional when `ASSET_IMAGE_GEN=1`; 100% free 3-layer SVG stages remain default).
> - **3–5x Faster Rendering & Cinema Camera Upgrades (`flat/flat.js`, `flat/front.js`, `src/render.py`):** Persistent SVG DOM background caching (`#fs-bg-far` / `#fs-bg-mid`), SHA-256 incremental beat-level clip caching (`build/clip_cache/`), Over-the-Shoulder (`ots`) framing, smooth mid-beat head turns (`turn_from` -> `turn_to`), dynamic mid-beat rack focus (`rack_blur_from` -> `rack_blur_to`), word-level kinetic Bangla captions (conjunct-safe), and `--both-formats` (9:16 + 16:9) dual export.
> - **Automated Green-Screen & Magenta-Dot Cut-Out Puppet Importer (`tools/import_puppet.py`):** 100% free Pillow+NumPy tool that chroma-keys `#00FF00` sheets, detects & cleans `#FF00FF` joint dots, slices transparent PNG parts, and builds `rig_map.json` into `assets/library/puppets/`.
> - **Zero-Install Offline Visual Director (`tools/studio_editor.html`) + Automated Self-Healing Visual QA (`src/visual_qa.py`) + Ready-to-Run `.github/workflows/` (`make_video.yml`, `previs_board.yml`, `get_prompt.yml`, `ci_tests.yml`).**

---

# Flat Studio v8 — Cinema Drama 2D Animation Edition

> **New in v8 (Cinema Drama Edition):**
> - **Lineless Editorial Paper-Cut Character Style (`flat/anatomy.js`, `flat/front.js`, `flat/rig.js`):** Soft directional paper-cut shadows (`#v8_papercut`), grounded `~1:5.5` Bangladeshi proportions, elder facial craftsmanship, animated dual teardrops, rack-focus character blur (`blur_px`), winter shawl drapes, and 7 high-emotion drama poses (`plead_hands`, `sip_teacup`, `finger_lecture`, `lap_clasp`, `hand_on_chest`, `phone_ear`, `over_shoulder_study`).
> - **3000px Continuous Multi-Angle Bangladeshi Architectural Stages (`src/asset_factory.py`, `assets/library/`):** Seamless wide stages (`bangla_living_room`, `relative_veranda`, `night_study_desk`, `collapsible_gate`, `night_bedroom`) featuring iron window grills, floral curtains, kitchen plate-rack doorway, cane rattan chairs, desk-lamp cones, and contact shadows.
> - **Top-Down / Macro POV Insert Engine (`flat/inserts.js`):** 5 animated tactile editorial close-ups (`table_topdown`, `admit_card_or_form` with live SVG pen-signing, `exam_sheet` with animated red teacher marks & circled score, `merit_list` with POV pointing finger, and `pov_hands_emotion`).
> - **Drama-First Default Book/Lesson Storytelling (`src/story_engine.py`, `src/prompt_kit.py`, `src/script_validator.py`, `flat/graphics.js`):** Opens *in medias res* with ticking stakes (`deadline` pill, `hook_banner`, `stat_pills`), dark-emerald time-jump bookmark ribbons (`◀◀ ৪ দিন আগে`), compact floating charcoal pill captions, and attributes the book/author/bias cleanly at the end via `outro_credit` (keeping classic mid-video `title_card` supported as an option).
> - **Multi-Voice Acting, Act-Driven Felt Piano/Strings Score & Synchronized Foley (`src/voice_gemini.py`, `src/music_gen.py`, `src/sfx.py`, `src/render.py`):** 6 Bangladeshi drama acting personas, dynamic act-transitioning felt piano + cello/strings scoring (`compose_drama_score`), and 6 synthesized Cinema Foley cues (`sub_thud`, `paper_slide`, `pen_scribble`, `teacup_clink`, `red_mark`, `door_creak`).

---

# Flat Studio v7 — Professional 2D Animation Studio

> **New in v7:**
> - **28-Beat High-Retention Life Lesson / Book Explainer Formula:** Strict `Looping Hook + Concrete Cost -> Flashback Mistake -> Book Reveal -> Smart Contrast -> Looping Payoff -> Comment CTA` structure (`src/story_engine.py`, `src/prompt_kit.py`, `prompts/genres/lesson.md`).
> - **Automated Script Validator & Originality Guard (`src/script_validator.py`, `src/blacklist.json`):** Blocks recycled clichés/names, converts raw Bangla digits to spoken words, enforces `highlight` keywords and shot variety, and exports a readable Bangla/English production script (`build/readable_script.md`).
> - **Storyboarding Engine (`src/storyboarder.py`):** Generates `build/storyboard.json` and `build/storyboard.md` with 5-act lighting/color scripts, floor/seat anchors, foreground occluders, and 3-tier actor blocking (`FOCAL_SPEAKER`, `FOCAL_LISTENER`, `BACKGROUND_NPC`).
> - **Story-Accurate 3-Layer Asset Factory (`src/asset_factory.py`, `assets/library/`):** Builds and caches reusable 3-layer (`bg_far`, `bg_mid`, `fg_occluder`) scenes for 12 cultural archetypes (fish bazaar, tailor shop, tea stall, coaching classroom, corporate office, bank, pharmacy, home, village courtyard, Dhaka street, grocery shop, bookshop) + optional Imagen backplate support (`ASSET_IMAGE_GEN=1`).
> - **Deterministic 8-Layer Renderer & Calm NPC Engine (`flat/flat.js`):** 2.5D parallax far/mid backgrounds, foreground counter/desk occluders, desaturated/blurred far-plane NPCs with focal head-clearance, and act-matched color grading.
> - **Upgraded Characters, Bangladeshi Wardrobe, Rigs & Cut-Out Puppet Loader (`flat/anatomy.js`, `flat/motion.js`, `flat/front.js`, `flat/custom.js`):** Analytical 2-bone IK + damped spring overshoot + anticipation frames, articulated Panjabi/Saree/Salwar-Dupatta/Office-ID clothing with secondary cloth sway, and a hybrid PNG/SVG cut-out puppet loader (`assets/library/puppets/`).
> - **High-CTR Thumbnail Studio & Pre-Vis Contact Sheet (`src/thumbnail_studio.py`, `src/render.py --previs`):** Semantic shock/cost Bangla word highlighting, exaggerated `thumbnail_mode` rigs, 3-point rim lighting, YouTube bottom-right safe-zone guards, 9:16 Shorts cover output, and HTML visual QA boards.

---

# 🎬 Flat Studio — a free 2D animation video factory

Type one sentence (or paste your own script) → get a **finished, upload-ready animated video**: script, voices,
characters, costumes, places, props, animals, camera moves, captions, infographics, maps, sound effects, music,
3 thumbnails and a YouTube description. **5 kinds of video:** stories (drama, comedy, mystery, fantasy, series), book / life lessons told through a story,
history & biography, explainers & facts, and kids' stories & fables.

**Free. No credit card. No GPU. No Kaggle.** Everything runs on GitHub's free computers and takes about 5–15 minutes.

| Free service | Its job |
|---|---|
| **GitHub** (Actions) | Runs the whole studio and stores your videos and memory |
| **Google Gemini** (free key - needed for AI-written videos) | The screenwriter, director and designer. **Groq / OpenRouter / Cerebras** (free) are automatic backups - see [docs/AI_KEYS.md](docs/AI_KEYS.md) |
| **Gemini voices** (same free key) | Natural, acted voice performances in Bangla, English and many more languages |
| **Gemini Live voices** (same free key) | Second choice: Google's very natural "native audio" voices, with their own free limit |
| **ElevenLabs / Sarvam / local open models** (optional) | More backup voice actors - see [docs/AI_KEYS.md](docs/AI_KEYS.md#more-voices) |
| **Microsoft Edge voices** | Last backup voice actors |
| **Rhubarb Lip Sync** (open source) | Mouth shapes that match every sound of the voice |
| **Wikipedia** | Real facts for history, biography, science and news videos |
| **Chromium + FFmpeg** | The drawing studio and the film editor |

### New in version 6
* **Stories with depth.**
  * The AI now writes in **two small steps**: first the story, then the staging.
  * The story step makes a full story bible: a hook, a named hero, what they want, the obstacle, the stakes, two
    incidents that make it worse, a twist and a payoff.
  * It also describes every place once (walls, floor, light, objects and where they stand, the extras who are there)
    and gives every person a head-to-toe outfit.
  * The staging step plans every 8 beats: who stands where, which way they face, the pose, action and expression,
    what is in their hands, who walks where, the objects, the shot, the camera move and the graphic.
  * Small answers are reliable answers, so this works **even with Gemini Flash-Lite**. Imperfect answers are
    **repaired** instead of thrown away, and a video never shrinks to a few beats again.
  * With no AI at all, a short topic like "History of Dhaka City" now becomes a full narrated video from Wikipedia
    facts.
* **Only 5 kinds of video:** Story · Book / life lesson told through a story · History & biography ·
  Explainer & facts · Kids story & fable (plus series episodes). Each has a story shape modelled on the best Bangla
  channels: hook, story, book card, meaning, 3 steps for tomorrow, and a question to the viewer.
* **Everything in the right layer.**
  * Boards, screens, posters, clocks and pictures hang on the back wall, behind everyone, a little smaller because
    they are further away. They are spread out so they never overlap.
  * Cabinets, shelves, coolers, plants and stalls stand behind the people.
  * Only bars, tape and lasers may be in front of a person.
  * Tall things (standards, flags, spears, brooms, placards) are held at the side, not across the chest.
* **Looks like the reference channels.**
  * Close-ups have a strong soft-focus background, with colourful **bokeh lights** in markets, streets and halls.
  * When "everyone laughed", you see a tight crowd of reacting faces, with big faces right in front of the camera.
* **Better clothes and people.**
  * A real saree, with the pallu over the shoulder, pleats, a wide border and a short-sleeved blouse.
  * Long hair now falls behind the shoulders instead of covering the body like a veil.
  * The checked **gamchha** on the shoulder, aprons, and warmer cheeks.
  * A new **"show"** action proudly holds a coin, a note or a phone up next to the face.
  * Outfit words land on the right piece: "green checked lungi, white vest" means a white top and a green lungi.
  * A written outfit always beats a guessed costume.
* **Background generator:** a place the engine does not know is built from its own description (indoor, outdoor or
  street; wall and floor colours; a window; a lived-in wall with a clock, a calendar and a photo), then its objects
  are placed where the script says ("back wall", "floor left", "on the table").

### Also in version 5
* **The picture follows the story.**
  * A new **scene intelligence** reads every line. When a line names an object ("he cracked the heavy steel safe",
    "one sip of my magic drink"), that object is drawn in the scene: in a hand, on the table, or on the floor right
    next to the person, and the camera keeps it in the frame. Big objects stay in the room for the next shots, and a
    safe that was opened stays open.
  * Narration that talks about another place now shows that place. "They staged healings in public squares" shows a
    square full of people, not the office again.
  * People named in a line join the scene.
* **Places are described once and stay the same.** The AI now writes a `places` list: what each place looks like, the
  objects that must be there, and the unnamed people who belong there. Every beat set there gets all of it.
* **Real crowds that do real things.**
  * A bazar has sellers standing behind their stalls, shoppers browsing and people walking through. The walkers keep
    walking across cuts.
  * A cult hall has robed followers kneeling in rows. A bank has tellers behind the counter and a queue. A station has
    travellers with luggage. A classroom or seminar has the backs of heads in front of the camera.
  * People far behind are softly out of focus, like with a real camera.
* **A big item library: 188 new things** (300 props in all). Safes, vault doors, gold bars, cash stacks, CCTV, lasers,
  altars, candles, cult banners, fruit, fish and spice stalls, shelves full of goods, shop fronts, escalators, ATMs,
  hospital beds, drips, school desks, blackboards, buses, CNG rickshaws, electric poles, trains, crates, forklifts,
  food and more. **18 new places** are built from them: bank vault, bank hall, cult hall, shopping mall, supermarket,
  police station, prison cell, hospital ward, mosque, train station, jewellery shop, warehouse, night alley, dining
  room, village home, museum, a real market street, and a **"composed" place** for anything else.
* **Better people.**
  * Clean cartoon hands with short, thick fingers and one outline. A fist is a proper fist.
  * **Cloth patterns**: checks, stripes, plaid, dots, floral, print and pinstripes.
  * **New outfits**: burglar (black turtleneck, gloves, beanie), security guard, hooded cult robe, the cult leader's
    robe, market seller with a checked gamchha, leather jacket, track jacket, sweater vest and shopkeeper's vest.
  * Every cast member gets an `outfit` in plain words, so a thief no longer wears a business suit.
* **Click-worthy thumbnails.**
  * A: a huge shocked face and the key object of the story, circled in red.
  * B: "versus", with the hero against the **historical figure** of the video, split colours, a VS badge and a year tag.
  * C: the historical figure big on a coloured medallion, with a "?" sticker.
* **Gemini 4 Hydrogen** (Google's newest Flash model) is now used as a Flash writer.
* **More voices, never mixed.** Gemini voices → Gemini Live voices → ElevenLabs → Sarvam → free local open models →
  Microsoft. Each backup records the **whole** video, so voices never change halfway. Recorded lines are cached and
  reused.
* **Fixes.**
  * "vs" is read as "versus" (Bangla: বনাম).
  * List numbers are never read twice ("1. 1.").
  * Captions stay readable at night. The night look is lighter, and there are no more big hard light triangles and
    circles over people.
  * List and step graphics are now big, readable cards.

### Also in version 4
* **Gemini voices fixed.**
  * Google changed how its newest voice models (Gemini 3.8 Flash TTS) must be called. Version 3 used the old way, so
    every request failed and the studio fell back to the Microsoft voices.
  * The studio now uses the new format, finds every voice model your key has, and handles Google's occasional
    "403" and "blocked" answers.
  * Every line is recorded on its own, so cuts are clean. The narrator speaks in a warm, calm, soothing storytelling
    voice (Algieba; change it in `studio_config.json`).
  * If voices ever fail, the production report shows Google's exact error message. **Check my AI keys** also saves a
    voice sample you can listen to.
* **New character design.**
  * Real hairstyles with volume, a fringe, strands and shine.
  * Ears, a visible neck, a natural jaw and chin, and soft face shading.
  * Expressive eyes with lids and lashes.
  * Shirts with real collars, button plackets, pockets, folds and belts.
  * Solid sleeves with creases (no more see-through arms), slimmer natural hands, better shoes.
  * The side view (walking, fighting) now matches: a real profile face, an ear, outlined hair and limbs.
* **Calmer movement.** Speakers gesture only on one to three important words per line; short lines often have no
  gesture at all. Pointing, waving or shrugging happen once and the hand goes back to rest. Listeners nod less.
* **Armies and crowds.**
  * Battles automatically get two armies of the right era: fighting pairs, a charging line, a far-away army with
    banners, flying arrows and dust. Plassey gets Mughal soldiers against redcoats; Rome gets legions against Gauls.
  * Markets, courts, forums, streets and stadiums get a crowd of the right era.
* **The narrator reads what is on screen.** If a graphic shows items (a list, steps, "this vs that"), the narration
  says every one of them. Each item pops up exactly when it is spoken.
* **A bigger history library.**
  * 11 new eras: Renaissance Italy, the French court of Louis XIV, Tudor England, Napoleon, imperial China, the
    Ottomans, the Mongols, Persia, the Bengal Nawabs and Plassey, Russian tsars, and 1920s con men.
  * 28 new ready-made characters, 14 new costumes, 15 new hats and 9 new places (Versailles, Florence, a cathedral,
    an Ottoman palace, the steppe, a Mughal fort, a 1920s city, the Chinese imperial court, a war council).
  * Better weapons, shields, scrolls and books in hands.

### Also in version 3
* **Natural voices.** Every line is now performed by a Gemini voice with an acting direction from the script
  (e.g. "whispering, scared" or "proud and loud"), so it sounds human instead of robotic. Bangla numbers, money and years
  are read correctly (২৫,০০,০০০ টাকা → "পঁচিশ লাখ টাকা", ১৯৭১ সালে → "উনিশশো একাত্তর সালে"). If Gemini voices are
  unavailable, the Microsoft voices read the whole video, with the robotic pitch tricks removed and Bangladeshi voices only.
* **Real lip-sync.** The mouths follow the actual sounds: closed for m/b/p, wide for "aa", round for "o/u", teeth for f/v.
  There are 9 mouth shapes with lips, teeth and tongue.
* **Hands with fingers, better faces, calmer bodies.**
  * Hands have five articulated fingers that open, point, grip, wave and make fists.
  * Arms and legs are shaped limbs with elbows and knees.
  * Eyes have irises, eyelids and lashes, and blink.
  * Eyebrows are shaped, and clothes have shading, cuffs and seams.
  * People rest calmly and gesture only on stressed words in their line, then return to rest, instead of waving their
    hands non-stop.
* **No empty or frozen screens.**
  * Title cards, lesson cards and infographics appear over the living story scene (blurred behind them).
  * A place with nobody in it gets the story's characters.
  * The camera always moves a little.
* **Gemini Flash first.** The writer uses only Gemini Flash models. If one fails, it waits 3 seconds and switches to
  another, shuffling between them until the script is written. Only after every Flash model has failed 10 times does it
  move to Flash-Lite.
* **Copy a prompt in one click.**
  * **Actions → Get a script prompt** builds the full prompt plus the JSON format for your video type, idea, language
    and length, in a box with a copy button.
  * Every file in [prompts/COPY_PROMPTS.md](prompts/COPY_PROMPTS.md) also has a copy button.
  * Or open [prompts/PROMPT_STUDIO.html](prompts/PROMPT_STUDIO.html) for a page with a big **Copy Prompt with Format** button.

### Also in version 2
* **Characters face the camera.** People are drawn from the **front**, turned **three-quarter** towards whoever they
  talk to, from the **side** (walking, riding, fighting) or from the **back**, like the reference book-explainer
  channels. Close-ups show people from the waist up, with the background softly blurred like a real camera.
* **Name tags.** The first time you meet someone, a small tag with their name appears above their head.
* **It designs what it doesn't have.** The script can ask for *anything*, for example "a cracked clay pot",
  "an old leather wallet", "a legal notice for 25 lakh taka", "a senator's toga with a purple border" or "a white prayer cap".
  The studio matches it to its own drawings, or designs a new flat drawing (with the AI, or with its offline
  shape-maker). It saves each new design in `memory/assets.json`, so the next video reuses it.
* **Smarter screenwriting.** The writer first writes a real story with named characters and dialogue, following the
  structure of each genre. Book lessons follow the reference channels: a hook, a relatable story, the book card, the
  lesson, then a question for the comments. The studio then plans every shot.
* **Never silently fails.** If no AI answers, the run says so in big letters and explains why. The **Check my AI keys**
  workflow tests your keys in one minute.
* **Click-worthy thumbnails.** You get 3 versions:
  * a big expressive face beside huge outlined words;
  * the key object on a bold colour, with an arrow;
  * two characters facing off.

### What it can draw
* **84 places** — bank vaults, cult halls, malls, supermarkets, police stations, prisons, hospital wards, mosques, train stations, jewellery shops, warehouses, night alleys, village homes, museums, market streets, Roman forum, Colosseum, Egyptian pyramids and temples, ancient Greece, Mount Olympus, ancient China,
  army camps, battlefields, WW trenches, castles, throne rooms, Mughal palaces, medieval villages, pirate ships,
  beaches, under the sea, jungles, forests, deserts, snowy mountains, caves, farms, Bengal riversides, prehistoric
  volcano lands, outer space, spaceships, alien planets, future cities, cyberpunk streets, labs, courtrooms, libraries,
  bazaars, the Wild West, stages, news studios, stadiums, offices, kitchens, tea stalls, classrooms … (+ day, sunset,
  night, dawn, storm and rain, snow, fog, embers, petals, fireflies, sandstorms)
* **87 costumes + 52 hats/helmets** (with cloth patterns: checks, stripes, plaid, dots, floral) — Roman armour and togas, Greek hoplites, gods with divine auras, pharaohs,
  knights, kings and queens, vikings, samurai, ninjas, pirates, cowboys, Mughal emperors, lungi and saree,
  WW2 soldiers, generals, astronauts, sci-fi suits, cyborgs, superheroes, wizards, witches, fairies, doctors, chefs …
  **91 ready-made characters** (presets) and robots, aliens, ghosts, zombies and animal-headed people
* **46 animals** — cats, dogs, horses (people can ride them), lions, tigers, elephants, cows, camels, giraffes,
  rabbits, mice, bears, pandas, monkeys, crocodiles, turtles, birds, penguins, fish, sharks, whales, snakes, bees,
  dinosaurs, a T-rex, unicorns and fire-breathing dragons — all can talk
* **300 props** (the item library: shop goods, furniture, street things, heist gear, ritual objects, hospital and school things, vehicles, food …), **110 things to hold** (flashlights, crowbars, lockpicks, keys, cash, shopping bags, swords, shields, spears, staffs, lightning bolts, torches, scrolls, ray guns …),
  armies and crowds, **23 animated infographics** (counters, bars, maps of any year, timelines, clocks, checklists …)

See the pictures: [front & three-quarter views](docs/gallery/views.jpg) · [characters](docs/gallery/characters.jpg) · [animals](docs/gallery/animals.jpg) ·
[places](docs/gallery/sets.jpg) · [armies, riders, weather](docs/gallery/crowds_riders_weather.jpg) ·
[v6 style: saree, gamchha, bokeh, crowds](docs/gallery/v6_style.jpg) · [v6 layers](docs/gallery/v6_layers.jpg) · [v5 places](docs/gallery/places_v5.jpg) · [v5 item library](docs/gallery/library.jpg) · [v5 outfits and patterns](docs/gallery/outfits_v5.jpg)

Because every frame is **drawn by code from the same character recipe**, nothing ever glitches: a face can't change,
a hand can't melt, and a character looks the same in every episode.

---

## 1. One-time setup (10 minutes)

**Step 1 — Put the project on GitHub.** Free account at github.com → **+** → **New repository** → name it →
**Public** (unlimited free minutes) or Private (2,000 free minutes a month) → **Create**. Then **uploading an existing
file** → drag in **all files and folders** of this project → **Commit changes**.
> ⚠️ Upload the hidden folder **`.github`** too (it holds the button you press). Windows: File Explorer → View → tick
> *Hidden items*. Mac: `Cmd + Shift + .` in Finder. Easiest: the free **GitHub Desktop** app.

**Step 2 — Free AI key (needed).** aistudio.google.com → **Get API key** → **Create API key** → copy.
Repository → **Settings → Secrets and variables → Actions → New repository secret** → name `GEMINI_API_KEY`, paste.
Recommended backup: a free Groq key as `GROQ_API_KEY` (console.groq.com). Then run **Actions → Check my AI keys**.
Without any key, only the simple offline planner can make videos. Details: [docs/AI_KEYS.md](docs/AI_KEYS.md).

**Step 3 — Switch it on.** **Actions** tab → *I understand my workflows, go ahead and enable them*. Then
**Settings → Actions → General → Workflow permissions → Read and write permissions → Save** (needed to publish the
video and save the memory).

**Step 4 — Your channel name.** Open `studio_config.json` → ✏️ → set `"channel_name": "your channel"` → Commit.

---

## 2. Make a video
**Actions** → **Make a video** → **Run workflow** → fill in → green **Run workflow**. About 5–15 minutes later the
video is on your repository's **Releases** page (right side of the main page) → newest → **Assets**.

| Field | What to write |
|---|---|
| **What is the video about?** | One or two specific sentences. Ideas: [prompts/IDEAS.md](prompts/IDEAS.md) |
| **Type of video** | Story, series episode, comedy, history, mythology, biography, life lesson, explainer, kids, fable, sci-fi, fantasy, mystery, motivational, top facts, news, nature |
| **Length / Shape / Language** | 30 s – 10 min · vertical Shorts or landscape · any language |
| **Who writes the script?** | The AI from your topic · your script in the box · your file in `scripts/` |
| **Your own script** | Optional. `Name: line` = that person speaks, `[army camp, 52 BC]` = scene notes, lines separated by ` / ` |
| **What to do with your script** | Polish it · **Keep my exact words** · Rewrite fully · It is a finished plan |
| **Series name** | Optional. Type the same name every time → the next episode continues the story |
| **Music / Subtitle file / YouTube upload / Extra wishes** | As named |

### Three ways to make a video
1. **Topic only** — the AI director researches (for history and science), writes, casts, dresses, places and films
   everything. For *"the Roman Empire"* it picks Roman sets, legionaries, togas, the Colosseum, a map of 117 AD …
2. **Your own script** — keep every word, polish it or rewrite it; the AI plans the pictures. See [scripts/](scripts/README.md).
3. **The prompt kit** — copy a prompt from [prompts/](prompts/README.md) into ChatGPT, Gemini, Claude or any AI chat.
   You get a complete screenplay (characters with looks, dialogue, places, objects, camera shots), which you can check
   or change. Paste it into the form and choose **It is a finished plan**. The studio draws exactly that and designs
   any object it doesn't have yet.

### It remembers
* **Characters** keep their name, face, body and **voice** in every future video ([memory/characters.json](memory/README.md)).
  A remembered character can still change clothes when the story needs it (Marcus in armour, Marcus in a toga) — but
  never their face or voice. Edit names, aliases and voices yourself any time.
* **Series** remember every episode's summary and cliffhanger, the main cast, home places and running jokes.

---

## 3. Learn more
* [docs/AI_KEYS.md](docs/AI_KEYS.md) — the free AI keys (read first)
* [docs/CHARACTERS_AND_MEMORY.md](docs/CHARACTERS_AND_MEMORY.md) — presets, looks, views, animals, voices, memory, designed objects
* [docs/WORLDS_AND_ERAS.md](docs/WORLDS_AND_ERAS.md) — every place, era, prop, infographic
* [prompts/README.md](prompts/README.md) — the prompt kit · [scripts/README.md](scripts/README.md) — your scripts
* [docs/SETTINGS.md](docs/SETTINGS.md) · [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md) · [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) · [docs/YOUTUBE_SETUP.md](docs/YOUTUBE_SETUP.md)

## Licences
All characters, places, props and icons are original drawings made for this project — free to use in your videos,
including monetised ones. Fonts: SIL Open Font Licence. Historical borders on maps: *historical-basemaps* (GPL-3.0,
credited automatically in the description). Voices are synthetic; uploads are marked as altered/synthetic content.
