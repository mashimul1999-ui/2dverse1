# Troubleshooting

* **The Make a video button is missing** - the hidden `.github` folder was not uploaded. Upload it (see README step 1).
* **"Permission denied" when publishing / memory not saved** - Settings → Actions → General → Workflow permissions →
  *Read and write permissions* → Save.
* **The video only shows one place (e.g. the Roman army) and reads my topic aloud** - no AI wrote it; the offline
  planner did. Open `production_report.md` → **Writer note** to see why. Usually you need a free AI key, or the free
  requests for today ran out. Add `GEMINI_API_KEY` (and a backup `GROQ_API_KEY`) and run **Check my AI keys** - see
  [AI_KEYS.md](AI_KEYS.md).
* **A strange object looks too simple** - it was designed by the offline shape-maker. With an AI key it is designed
  properly next time: delete its entry from `memory/assets.json`.
* **My JSON plan was not used** - check the log of Step 1. Paste the AI's answer exactly (it must start with `{`). The
  studio repairs small mistakes (unknown names are replaced by the closest valid ones) and lists what it changed in the
  production report under "Director notes".
* **A character looks different from last time** - check `memory/characters.json`: the name must match the `name` or
  one of the `aliases`. Add the spelling you used to `aliases`.
* **The voice sounds robotic / flat** - open `production_report.md` and look at **Voice engine**.
  * If it says `microsoft (backup: ...)`, the Gemini voices could not be used. The lines below it show Google's exact
    error messages. Common ones:
    * `API key not valid`: fix the secret.
    * `429`: too many requests; set the variable `GEMINI_TTS_PARALLEL` = `1`.
    * `404`: that voice model doesn't exist for your key.
  * Run **Check my AI keys**: it tests every voice model, shows the error and saves a sample you can listen to.
  * If it says `eSpeak`, even the Microsoft voices were unreachable. Run again.
* **The narrator should sound different** - set `gemini_narrator_voice` (e.g. `"Achird"`, `"Sulafat"`) and/or
  `narrator_delivery` (e.g. `"calm, deep documentary voice"`) in `studio_config.json`.
* **A Bangla word is pronounced wrongly** - write it the way it is spoken, in Bangla letters (not English letters).
  Numbers, money (৳), years and percentages are turned into words automatically. Add an acting note to the line
  (`"acting": "slow, clear"`) for difficult names.
* **The mouths don't move exactly with the words** - the log of **Step 2b - Lip-sync** says
  `by Rhubarb` or `estimated`. "Estimated" means the free Rhubarb tool could not be downloaded this time; run again.
* **Bangla / Hindi / Arabic text** - the workflow installs the needed fonts; captions use Hind Siliguri and Noto fonts.
* **The header shows my GitHub name** - set `channel_name` in `studio_config.json`.
* **Long videos (5-10 minutes)** take 20-40 minutes to draw. That's normal; the job may run up to 2 hours.
* **The map beat shows text instead of a map** - the free map data could not be downloaded; run again.
* **A battle shows only one person** - name the place a battlefield (or use a war word in the line). The studio then adds
  two armies of the right era. Write the era's people in the cast (e.g. `"preset": "mughal_soldier"`), so it knows which
  armies to draw.
* **The narrator doesn't read the list on screen** - since version 4 the studio adds the items to the narration itself. If you
  wrote the plan yourself, follow rule 6b in the prompt: say every item the graphic shows.

## The voice says "v s" or reads a number twice
Fixed in version 5: "vs" is read as "versus" (বনাম in Bangla), and list numbers such as "1." are removed from the
items on screen (the card draws its own numbers), so the voice never says "one, one".

## An object the story talks about is missing / people in the wrong clothes
Version 5 reads every line. Objects that are named (safe, flashlight, magic drink, gold, altar …) are drawn in the
scene, and every cast member gets an outfit that fits their job. For the best result, use the copy prompt in
`prompts/`: it asks the AI for a `places` list (description, objects, extras) and an `outfit` for every person.

## The night scene is too dark / captions are hard to read at night
Fixed in version 5: captions always keep dark text on their light card, and the night look is lighter.
