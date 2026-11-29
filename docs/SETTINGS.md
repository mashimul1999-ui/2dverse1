# Settings - `studio_config.json`

Open the file on GitHub, click ✏️, change a value, **Commit changes**. Keep the quotes around text; `true`/`false` for on/off.

| Setting | Default | What it does |
|---|---|---|
| `channel_name` | `""` | Shown in the top header and on the follow card. Empty = your GitHub user name |
| `default_language` | `"English"` | Used when the form's language box is empty |
| `music` | `true` | Background music on/off |
| `music_volume_db` | `-19` | Music level (it ducks under voices). `-25` quieter, `-15` louder |
| `target_loudness_lufs` | `-14` | Final loudness (YouTube's standard) |
| `film_grain` | `true` | Very fine grain for a premium, less "digital" look |
| `name_tags` | `true` | Show a name tag the first time each character appears |
| `ambience` | `true` | Quiet sound of each place (city, crowd, birds, room ...) |
| `ambience_volume_db` | `-26` | Ambience level |
| `flat_render_workers` | `0` | How many hidden browsers draw at once (`0` = one per CPU core, max 4) |
| `youtube_category_id` | `"1"` | `1` Film & Animation, `23` Comedy, `27` Education, `22` People & Blogs |
| `youtube_made_for_kids` | `false` | `true` only for videos made for children |
| `youtube_contains_synthetic_media` | `true` | Marks uploads as altered/synthetic content |
| `default_tags` | list | Tags added to every video |
| `voice_engine` | `"auto"` | `"auto"` = natural Gemini voices (with your free GEMINI_API_KEY), Microsoft voices if Gemini voices are unavailable; `"gemini"`; `"microsoft"` |
| `gemini_narrator_voice` | `""` | Force the Gemini narrator voice. Default is `"Algieba"` (smooth, soothing male). Others: `"Achird"` (friendly), `"Charon"` (deep, informative), `"Sadaltager"` (wise), `"Sulafat"` (warm female), `"Vindemiatrix"` (gentle female), `"Kore"` (firm female) |
| `narrator_delivery` | `""` | How the narrator should sound, in plain words. Empty = "warm, calm and soothing storyteller; unhurried, natural pace with gentle pauses; sincere and kind" |
| `narrator_voice` | `""` | Force a Microsoft narrator voice, e.g. `"en-GB-RyanNeural"` |
| `voice_overrides` | `{}` | Force voices by character id, e.g. `{"marcus": "en-GB-RyanNeural"}` (or edit memory/characters.json) |

## Your own music and sound effects
* `assets/music/` - put `.mp3`/`.wav` files here and choose *My music folder* in the form.
* `assets/sfx/` - name files after what they are (`sword_clash.wav`, `crowd_cheer.mp3`); when a beat asks for a sound,
  the best-matching file is used before the built-in ones.
* Optional secret `FREESOUND_API_KEY` (free at freesound.org) adds real recorded sound effects.

## Secrets (Settings → Secrets and variables → Actions)
| Name | Needed? |
|---|---|
| `GEMINI_API_KEY` | Recommended - the best free script writer |
| `FREESOUND_API_KEY` | Optional - extra real sound effects |
| `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` | Only for automatic YouTube upload ([YOUTUBE_SETUP](YOUTUBE_SETUP.md)) |

## Voices (version 5)

| Setting | Default | Meaning |
|---|---|---|
| `voice_engine` | `"auto"` | `"auto"` = Gemini voices first; `"microsoft"` = only the Microsoft voices |
| `voice_engine_backups` | `"auto"` | the engines tried when Gemini voices cannot voice the whole video: `"auto"` or a list like `"gemini_live,elevenlabs,sarvam,local"` |

Keys and variables for the extra voices are explained in [AI_KEYS.md](AI_KEYS.md#more-voices).

## How the AI writes (version 6)

| Repository variable | Default | Meaning |
|---|---|---|
| `STORY_ENGINE` | `two-step` | `two-step` = story first, then staging in small parts (reliable, even on Flash-Lite); `one-step` = the old single big answer |
