# AI keys - the free "writers" of your videos

The studio needs **at least one free AI key** to write good scripts (story, dialogue, characters, shots).
Without a key it can only use the simple **offline planner**, which just reads your topic text aloud over a few
pictures. That is what happened in the run where the video showed the Roman army in every scene: no AI answered,
so the offline planner made the whole video.

All of these are **free and need no credit card**. Add one or more. The studio tries them in this order and moves on
by itself when one is busy or out of free requests.

| Order | Service | Secret name | Free amount (late 2026, can change) | Get the key |
|---|---|---|---|---|
| 1 | Google Gemini (best - writes the script AND speaks the voices) | `GEMINI_API_KEY` | Gemini Flash ≈ 20 requests/day per model, Flash-Lite ≈ 500/day; voice (TTS) models have their own small daily amount | aistudio.google.com → **Get API key** → **Create API key** |
| 2 | Groq (very fast) | `GROQ_API_KEY` | ≈ 1,000 requests/day | console.groq.com → **API Keys** → **Create API Key** |
| 3 | OpenRouter | `OPENROUTER_API_KEY` | 50 requests/day on the ":free" models | openrouter.ai → **Keys** → **Create key** |
| 4 | Cerebras | `CEREBRAS_API_KEY` | ≈ 1 million tokens/day | cloud.cerebras.ai → **API Keys** |
| 5 | Mistral | `MISTRAL_API_KEY` | free "Experiment" plan (needs a phone number) | console.mistral.ai → **API Keys** |

One video uses about **2-4 requests** (writing + designing new objects + a fact check for history).
With Gemini alone you can make several videos a day. Adding Groq as a backup is a good idea.

> GitHub Models, which the old version used as its backup writer, **was shut down by GitHub on 30 July 2026**.
> The studio no longer uses it.

## How the studio switches between Gemini models

The writer uses **only Gemini Flash models** first, with these rules:

1. It finds every Gemini **Flash** model your key can use (newest first, up to 4) and shuffles them.
2. It asks one. If that model is busy, out of free requests, or gives a bad script (for example too few beats or an
   empty line), the studio **waits 3 seconds and switches to the next model**. A bad script is sent back with the
   list of problems, so the next model can fix them.
3. It keeps shuffling between the Flash models until the script is written.
4. Only when **every** Flash model has failed **10 times** does it switch to the **Flash-Lite** models, with the same
   rules (3 seconds, shuffle, 10 tries each).
5. A model that does not exist for your key ("404") or has no free amount ("limit: 0") is skipped at once.
6. Only if Flash-Lite also fails are the backup services (Groq, OpenRouter, Cerebras, Mistral) tried, and last of all
   the offline planner.

Gemini **Pro** and Gemma models are never used, because they have no useful free amount for this job.

**Gemini 4 Hydrogen** (released November 2026) is a Flash-class model even though "flash" is not in its name, so the
studio counts it as a Flash model and uses it. If Google adds more Flash-class code names later, list them in the
repository variable `GEMINI_FLASH_NAMES` (for example `helium,lithium`) and the studio will use them too. (Argon and
Carbon are Pro-class and are never used.)

You can change the numbers with repository **variables** (Settings → Secrets and variables → Actions → Variables):

| Variable | Default | Meaning |
|---|---|---|
| `GEMINI_SWITCH_SECONDS` | `3` | seconds to wait before switching to another model |
| `GEMINI_MAX_FAILS` | `10` | failures per model before moving on to Flash-Lite |

## Gemini voices (same key)

The same `GEMINI_API_KEY` also gives the studio **Gemini voices**: natural voice actors that follow a delivery style
such as "warm, calm storyteller" or "whispering, scared".

How the studio uses them:

- **Every voice model is found.** All models whose name contains "tts" are used, for example `gemini-3.8-flash-tts`,
  `gemini-3.8-flash-lite-tts` and `gemini-3.1-flash-tts-preview`.
- **The right request format for each model.**
  - New models (3.8 and later) read the text word for word. The delivery goes in a separate "style" field, and the
    answer comes back as a WAV file.
  - Older models get the older format.
  - If a model refuses one format, the next one is tried, including Google's newer "Interactions" API.
- **One line per request, 3 at a time.** The lines never need to be cut apart, so the timing is exact.
- **Same switching rules as the writer:** Flash voice models first, shuffled, a 3-second wait before switching, then
  Flash-Lite after 10 failures in a row.
- **Hiccups don't stop it.** A "403" from Google, or a line refused as "blocked", is tried on another model. A line
  that keeps being refused is split into sentences.
- **Backup voices.** If the Gemini voices really cannot be used, the Microsoft voices read the whole video. The
  production report then lists Google's exact error messages under **Voice engine**.

Why version 3 used the Microsoft voices: Google changed the voice API for its newest models. The old request (one text
with "DIRECTOR'S NOTES" and "Name:" lines) was refused, and the newest voice models were sometimes missing from the
model list. Version 4 uses the new format.

**Test it:** **Actions** → **Check my AI keys** → **Run workflow**.
- The table has one line per voice model, with **WORKS** or Google's exact error.
- The run's files (**voice-test**) contain a short Bangla sample from each working model, so you can listen.

To always use the Microsoft voices instead, set `"voice_engine": "microsoft"` in `studio_config.json` (see
[SETTINGS.md](SETTINGS.md)).

| Variable (optional) | Default | Meaning |
|---|---|---|
| `GEMINI_TTS_MODEL` | - | use this voice model first |
| `GEMINI_TTS_PARALLEL` | `3` | lines recorded at the same time (use 1 if you get many "429" answers) |

## How to add a key to your repository (2 minutes)

1. Get the key from the website in the table and copy it (a long line of letters and numbers).
2. Open your repository on GitHub → **Settings** → **Secrets and variables** → **Actions**.
3. Click **New repository secret**.
4. **Name**: exactly the secret name from the table, e.g. `GEMINI_API_KEY`. **Secret**: paste the key.
5. Click **Add secret**.

## Check that it works

**Actions** tab → **Check my AI keys** → **Run workflow**. After about a minute, open the run. It shows a table like this:

| Service | Models | Result |
|---|---|---|
| Gemini Flash (writer) | gemini-3.6-flash, gemini-3.5-flash | WORKS |
| Gemini Flash-Lite (writer backup) | gemini-3.5-flash-lite | WORKS |
| Gemini voices | gemini-3.8-flash-tts | WORKS |
| Groq | llama-3.3-70b-versatile | WORKS |
| OpenRouter | - | not set (optional) |

If a line says **FAILED**, the message tells you why. The usual reasons are:

- the key was copied with a missing letter;
- the secret name is spelled differently;
- the free requests for today are used up (wait until tomorrow or add another service).

## How do I know which writer made my video?

Every video's **production_report.md** (in the Release and the downloaded zip) has a line **Writer note**, for example:

- `Written by Gemini gemini-3.6-flash.` - all good.
- `NO AI KEY FOUND - the offline planner made this video...` - add a key (above).
- `All AI services failed (Gemini, Groq); last error: HTTP 429 ...` - the free requests ran out. Try later or add another service.

The run's **Summary** page shows the same note at the top.

## More voices

When the Gemini voices cannot record **every** line of a video, the studio tries the next voice engine for the
**whole** video. A video never mixes voices. The order is:

| # | Engine | What you need | Notes |
|---|---|---|---|
| 1 | Gemini voices (TTS models) | `GEMINI_API_KEY` | best acting; free daily limit |
| 2 | **Gemini Live voices** (native audio) | the same `GEMINI_API_KEY` | very natural; has its **own** free limit. It is a conversation model, so the studio tells it to read the line word for word and checks its transcript. A recording that does not match the line is thrown away. |
| 3 | **ElevenLabs** | secret `ELEVENLABS_API_KEY` (free account, no card) | about 10 minutes a month free; Bangla works with the `eleven_v3` model |
| 4 | **Sarvam Bulbul** | secret `SARVAM_API_KEY` (free starter credit) | Indian voices, including Bangla (bn-IN) |
| 5 | **Local open models** | repository variable `LOCAL_VOICES` = `true` | run on GitHub's computer: Kokoro (English) and AI4Bharat Indic Parler-TTS (Bangla). No key, no limit, but slower (a 2-minute Bangla video can take 20-40 minutes). |
| 6 | Microsoft voices | nothing | the last backup |

* `studio_config.json` → `"voice_engine_backups"`: `"auto"` (all that are set up) or a list such as `"gemini_live,sarvam"`.
* Optional variables: `GEMINI_LIVE_MODEL`, `ELEVENLABS_NARRATOR_VOICE` (a voice id), `ELEVENLABS_MODEL`, `SARVAM_MODEL`,
  `LOCAL_VOICE_MINUTES` (time limit for local voices, default 40).
* Every recorded line is kept in a free cache (`.voice_cache`). Making the same video again records nothing twice.
* **Check my AI keys** tests every engine you set up and saves a sample for each (`voice_test_gemini_live.wav` …).

## Optional: choose a model yourself

Add a repository **variable** (Settings → Secrets and variables → Actions → **Variables** tab), for example
`GEMINI_MODEL` = `gemini-3.5-flash-lite`, or `GEMINI_TTS_MODEL` for the voices. For other services, add a secret such as `GROQ_MODEL` (and add it to the
workflow's `env:` list). Usually you never need this: the studio picks the best free model it can reach.
