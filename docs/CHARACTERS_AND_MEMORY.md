# Characters, voices and memory

## How a character is made
Every character is a small **recipe** - the engine draws the same recipe the same way in every frame, every video.
You (or the AI) write it in the plan's `cast`:

```json
{"id": "marcus", "name": "Marcus", "gender": "male", "age_group": "adult", "role": "young legionary",
 "voice_style": "warm, brave", "preset": "roman_soldier", "look": {"skin": "tan", "hair": "curly"}}
```

* **preset** = a ready-made character (91 of them: `roman_soldier`, `pharaoh`... see [WORLDS_AND_ERAS](WORLDS_AND_ERAS.md#ready-made-characters-presets)).
* **look** = anything you want different: `skin`, `hair`, `hair_color`, `beard`, `glasses`, `build`, `height`, `costume`,
  `top_color`, `trim_color`, `pants_color`, `headwear`, `headwear_color`, `cape`, `aura`, `accessory`.
* **Animals**: `"look": {"species": "horse", "color": "brown"}` (46 kinds, they talk too). People can **ride** them
  (`"ride": "horse_id"` on the person in a beat).
* **Fantasy people**: `"species": "robot" | "alien" | "ghost" | "zombie"`; gods get `"aura": "divine"`; wizards `"magic"`.
* **Talking-animal people**: `"head": "fox"` puts a fox head on a person (fox detective, bear chef, owl teacher).
* **Age**: `child`, `teen`, `adult`, `elder` changes the body (children are smaller with bigger heads) **and the voice**.
* **Anything else in plain words**: `"costume": "striped lungi"`, `"headwear": "white prayer cap"`, `"costume": "senator toga
  with a purple border"`. The studio matches it to its wardrobe. If it has nothing similar, it designs a new piece of
  clothing and keeps it in `memory/assets.json`.
* Bangladeshi everyday wear is built in: `panjabi`, `kurta`, `lungi`, `saree`, `salwar` (with orna/dupatta), `abaya`, `fatua`,
  `blazer`, plus the headwear `tupi` (prayer cap), `hijab` and `headscarf` (orna over the head).

## Bodies, hands, faces and movement
* **Faces**:
  * a natural jaw and rounded chin with soft shading;
  * ears with inner detail, and a visible neck;
  * eyes with iris, highlights, a lid crease and a thick upper lash line (lashes for women);
  * shaped eyebrows that move with the emotion.

  In the three-quarter view the face turns like a ball: the far eye gets narrower, the nose shows its profile, and the
  ear behind is visible.
* **Hair** has volume, a fringe, strands and shine. Short hair stays close at the sides with lift on top; long hair
  frames the face; hijabs frame the face below the eyebrows.
* **Clothes**:
  * shirts have a real pointed collar, a button placket, a chest pocket, folds and a belt;
  * suits have notched lapels, a tie and a pocket square;
  * panjabis have a band collar and a long button placket;
  * sleeves are solid, with creases at the elbow and a cuff.
* **Hands** have a palm, four fingers with three joints each, and a thumb. They are slim and natural, and blend
  smoothly between poses: relaxed, open, offering, waving, fist, gripping, pointing, thumbs-up, chin, pinch.
* **Mouths** are lip-synced: Rhubarb Lip Sync listens to the voice and chooses one of 9 mouth shapes per frame.
* **Movement**:
  * People rest calmly: arms at the sides, hands clasped, on the table or in the lap.
  * A speaker gestures only on one to three IMPORTANT words of a line (long or highlighted words). Short lines often
    have no hand gesture at all, just the head and eyebrows.
  * Pointing, waving, shrugging, saluting and facepalms happen once, then the hand goes back to rest.
  * Listeners nod now and then.
* **Side view** (walking, running, riding, fighting) uses the same style: a real profile (forehead, nose, lips, chin),
  an ear, outlined hair, and limbs with knees and elbows.

## History library (ready-made characters)
Besides Romans, Greeks, Egyptians, knights, samurai, Vikings and Mughals, version 4 adds:

| Era | Ready-made characters |
|---|---|
| Renaissance Italy (Medici, Borgia, Machiavelli) | `renaissance_noble`, `renaissance_lady`, `cardinal`, `pope` |
| French court (Louis XIV, Richelieu, Versailles) | `french_king`, `french_courtier`, `french_lady`, `cardinal`, `french_soldier` |
| Tudor England | `tudor_king`, `tudor_queen` |
| Napoleon | `napoleon_general`, `french_soldier`, `british_redcoat` |
| Imperial China (Sun Tzu) | `chinese_emperor`, `chinese_minister`, `chinese_general`, `chinese_soldier` |
| Ottoman Empire | `ottoman_sultan`, `janissary` |
| Mongol Empire (Genghis Khan) | `mongol_khan`, `mongol_warrior` |
| Persian Empire | `persian_king`, `persian_immortal` |
| Bengal Nawabs, Plassey 1757 | `nawab`, `mughal_soldier`, `rajput_warrior`, `british_redcoat`, `east_india_officer` |
| Russian Empire | `tsar` |
| 1920s (con men, gangsters) | `gangster_1920s`, `con_man` |
| Indian independence | `gandhi_like` |

New costumes: `court_coat`, `ermine_robe`, `doublet`, `tudor_gown`, `cardinal_robe`, `redcoat`, `napoleon_coat`,
`mughal_armor`, `lamellar_armor`, `deel`, `kaftan`, `pinstripe_suit`, `persian_robe`, `dhoti`.

New hats: `bicorne`, `tricorn`, `fedora`, `periwig`, `ottoman_turban`, `official_hat`, `mongol_hat`, `shako`,
`spiked_helmet`, `zucchetto`, `mitre`, `persian_cap`, `chinese_helmet`, `beret`, `gandhi_cap`.

New places: `versailles_hall`, `renaissance_city`, `cathedral`, `ottoman_palace`, `steppe`, `mughal_fort`,
`city_1920s`, `chinese_court`, `war_council`.

**Armies and crowds** are added by themselves:
* **Battles** get two armies of the beat's own era: fighting pairs, a charging line, a far army with banners, arrows
  and dust.
* **Markets, courts, forums, streets and stadiums** get a crowd of that era.
* A history example inside a modern story keeps its own era (Plassey 1757 shows Mughal soldiers and redcoats, not
  modern soldiers).

## Outfits, patterns and extras (version 5)

* Every cast member can have an **`outfit`** in plain words: "black turtleneck, black gloves, black beanie",
  "blue checked shirt, grey trousers", "white and gold robe, red cape". The studio picks the clothes, colours, hat and
  **cloth pattern** from it (checks, stripes, plaid, dots, floral, print, pinstripe).
* New ready-made characters: `burglar` (also `thief`), `security_guard`, `cult_member`, `cult_leader`, `vendor`,
  `shopkeeper`, `shopper_man`, `shopper_woman`, `bank_teller`, `banker`, `worshipper`, `traveler`, `tea_seller`,
  `prisoner`, `biker`.
* **Extras** are the unnamed people of a place: sellers behind their stalls, shoppers, people walking through,
  followers kneeling in rows, tellers, travellers, students seen from behind. Describe them in the plan's `places`
  (or a beat's `extras`); for well-known places (bazar, mall, bank, station, hospital, mosque, office, class, court,
  wedding, cult hall, public square) the studio adds the right extras by itself.

## Version 6 additions

* Accessories `gamchha` (checked cloth on the shoulder) and `apron`; the outfit words "gamchha", "apron", "earrings",
  "necklace", "tie" and "dupatta" are understood. Colours go to the garment they are written next to ("green checked
  lungi, white vest", "saree with a red border").
* A real saree (pallu over the shoulder, pleats, border, blouse); long hair falls behind the shoulders.
* Action `show`: holds the object up next to the face (a coin, a note, a phone, a letter).
* Tall things in a hand (standard, flag, spear, staff, broom, placard, umbrella) are held at the side of the body.
* Beat positions can say which way a person faces: `"facing": "left"` or `"right"`.

## Which way a character faces (views)
In each beat, every person has a **view** (the AI picks it; you can set it in a plan):

| view | when it is used |
|---|---|
| `three_quarter` | talking to someone - turned half-way towards them (the usual choice) |
| `front` | one person on screen, speaking to us, or a reaction close-up |
| `side` | walking, running, riding, fighting, marching - moving across the screen |
| `back` | walking away, looking at something, being banished ... |

Close-ups of people seen from the front frame them from the waist up and blur the background softly, like the
reference channels. All views draw the same recipe, so the face, clothes and colours never change.

## Name tags
The first time a character appears, a small tag with their name (or role) pops up above their head, like
"Rafi" or "the student's mother". You can switch this off with `"name_tags": false` in `studio_config.json`, or
set your own tag on any person in a plan with `"label": "Rafi"`.

## Objects the studio designs itself
Scripts can mention any object ("an old leather wallet", "a legal notice: 25,00,000 taka", "a Roman wax tablet",
"a Mars rover"). The studio:
1. uses its own drawing if it has one (also from synonyms and Bangla words: চা, টাকা, দলিল, ছাতা ...),
2. otherwise asks the AI to design it as simple flat shapes, or uses its offline shape-maker (paper, card, box,
   bottle, tool, food, plant, screen, vehicle, building ...), and writes the text from the script on it,
3. saves the design in `memory/assets.json` - the next video reuses it for free.

Modern things never stand in for old ones: a "Roman wax tablet" is designed fresh, never drawn as an iPad.
Delete an entry from `memory/assets.json` to have it designed again.

## Voices
**Gemini voices (first choice, needs the free `GEMINI_API_KEY`).**
* Every character gets one of 30 Gemini voice actors that fits their gender, age and `voice_style`.
* Every line is performed with an **acting note**. The note comes from the script (`"acting": "whispering, scared"`)
  or from the line's emotion.
* Two people talking are recorded together in one take, so the conversation flows naturally.
* Before speaking, the text is cleaned up: numbers, money, percentages and years are written out as words
  (২৫,০০,০০০ টাকা → "পঁচিশ লাখ টাকা"), and stage directions and emojis are removed.
* Bangla uses Bangladeshi pronunciation.

Gemini voices you can choose:

| Female | Male |
|---|---|
| Zephyr (bright), Kore (firm), Leda (youthful), Aoede (breezy), Callirrhoe (easy-going), Autonoe (bright), Despina (smooth), Erinome (clear), Laomedeia (upbeat), Achernar (soft), Gacrux (mature), Pulcherrima (forward), Vindemiatrix (gentle), Sulafat (warm) | Puck (upbeat), Charon (informative), Fenrir (excitable), Orus (firm), Enceladus (breathy), Iapetus (clear), Umbriel (easy-going), Algieba (smooth), Algenib (gravelly), Rasalgethi (informative), Alnilam (firm), Schedar (even), Achird (friendly), Zubenelgenubi (casual), Sadachbia (lively), Sadaltager (knowledgeable) |

**Microsoft voices (backup).** If Gemini voices can't be used, a natural Microsoft voice that fits the language,
gender and age reads the whole video.
* Children get a child voice, and elders a slower one.
* The old robotic pitch-shifting has been removed.
* Bangla uses only the Bangladeshi voices (`bn-BD-PradeepNeural`, `bn-BD-NabanitaNeural`).

Robots, aliens, ghosts, monsters, dragons, mice, lions ... get a matching voice effect automatically.
Each character's voice is **remembered per language**.

To choose a voice yourself: open `memory/characters.json`, find the character, and set
`"voices": {"bangla_gemini": "Achird", "bangla": "bn-BD-PradeepNeural", "english_gemini": "Charon", "english": "en-GB-RyanNeural"}`.
The `_gemini` entry is the Gemini voice; the plain entry is the Microsoft backup voice.

More Microsoft voices: English `en-US-AndrewMultilingualNeural`, `en-US-AvaMultilingualNeural`, `en-GB-RyanNeural`,
`en-GB-SoniaNeural`; Hindi `hi-IN-MadhurNeural`, `hi-IN-SwaraNeural`; Urdu `ur-PK-AsadNeural`, `ur-PK-UzmaNeural`.

## Memory - which name is which character, with which voice
After every video, every character is saved in `memory/characters.json` with its **id, name, other names (aliases),
look and voice per language**. Next time the name appears - in your topic, your script (`Marcus: ...`) or an AI plan -
the studio finds them (also by alias, any capital letters) and brings them back:
* **face, skin, hair, beard, body, species and voice never change**;
* **clothes may change** if that video gives them a costume (Marcus in armour, later in a toga); otherwise they wear
  what they wore last time.

Edit the file on GitHub any time:
* rename someone (`"name"`), add other spellings (`"aliases": ["Markus", "মার্কাস"]`),
* change their look or voice,
* `"locked": true` = the studio never changes this character again,
* delete a character's block to make the studio forget them.

## Series memory
Type a **series name** in the form. Episode 1 creates `memory/series/<name>.json`; every next run with the same name:
* gets the story so far (episode summaries and the last cliffhanger), the main cast, home places and running jokes,
* starts with a short "previously" recap, continues the story and ends on a new cliffhanger,
* shows an "EPISODE n" title card after the hook,
* keeps the same characters, voices, colours and music mood - so it feels like one show.
