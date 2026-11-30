"""
The studio's catalogue - everything the director (AI or you) can ask for, in one place.

* What the engine can DRAW (sets, props, costumes, headwear, animals, icons, expressions, infographics) is read
  from src/engine_vocab.json, which tools/sync_vocab.py generates from the drawing engine itself.
* What it MEANS (video genres, eras, ready-made character presets, actions, camera language) is written here.
"""
from __future__ import annotations

import json
from pathlib import Path

_V = json.loads((Path(__file__).resolve().parent / "engine_vocab.json").read_text(encoding="utf-8"))
SETS: list[str] = _V["sets"]
SET_TEXT: dict[str, str] = _V["labels"]
PROPS: list[str] = _V["props"]
ICONS: list[str] = _V["icons"]
EXPRESSIONS: list[str] = _V["expr"]
TEMPLATES_JS: list[str] = _V["tmpl"]
COSTUMES: list[str] = _V["costumes"]
HEADWEAR: list[str] = ["none"] + _V["headwear"]
ANIMALS: list[str] = _V["animals"]

# ---------------------------------------------------------------------------
# Video genres
# ---------------------------------------------------------------------------
VIDEO_TYPES = {
    "story": {"label": "Story / drama",
              "guide": "A character-driven short film: hook in 3 seconds, rising tension, a turning point, an emotional payoff. Mostly dialogue and action, a little narration.",
              "camera": "wide to set the place, close-ups on whoever speaks or reacts, push-in on emotional lines, pull-out at the end.",
              "sound": "ambience of the place, sound effects for every action, music rising at the turning point.",
              "palette": "warm_paper", "music": "uplifting", "narration": "20-40%"},
    "series": {"label": "Story series episode",
               "guide": "One episode of an ongoing series: open with a 1-2 beat 'previously' recap (if not episode 1), a fresh problem for the same main characters, character growth, running jokes, and end on a cliffhanger or a teaser for the next episode.",
               "camera": "same sets and framing language every episode so it feels like one show; establishing wide shot of the home set at the start.",
               "sound": "the same music mood every episode (it becomes the show's identity).",
               "palette": "warm_paper", "music": "uplifting", "narration": "20-40%"},
    "comedy": {"label": "Comedy skit",
               "guide": "Fast, punchy comedy: set-up, misunderstanding, escalation, a twist and a final punchline. Reaction shots after jokes, physical comedy with props and sound effects, comic timing with short lines and pauses ('...').",
               "camera": "quick cuts, zoom_punch on reactions, close-ups on deadpan faces.",
               "sound": "boing, record_scratch, pop, thud at every gag; light comedic music.",
               "palette": "vivid", "music": "comedic", "narration": "0-20%"},
    "lesson": {"label": "Life lesson / book explainer (Drama-First)",
               "guide": (
                   "A cinematic, Drama-First Bangladeshi short film that teaches one book principle or psychological insight WITHOUT breaking immersion mid-story: "
                   "1) COLD OPEN & TICKING STAKES (drop straight into a high-tension family/work argument or crisis + concrete deadline/money/seat at stake + hook_banner/stat_pills) -> "
                   "2) FLASHBACK & ESCALATING CONFLICT (◀◀ time-jump ribbon, authentic middle-class continuous rooms, natural colloquial dialogue, emotional night turning point, tactile top-down POV inserts) -> "
                   "3) CLEVER REAL-WORLD COUNTER-TRAP (applying the principle in action — e.g. sliding a blank sheet & pen, quiet dignity — without stopping for a lecture slide) -> "
                   "4) REALISTIC SETBACK & EARNED TURNAROUND (initial stumble e.g. exam_sheet insert -> late-night grit at study desk -> decisive proof/merit_list turnaround) -> "
                   "5) LOOPING EMOTIONAL PAYOFF + SUBTLE OUTRO BOOK CREDIT (outro_credit bar attributing book/author/bias cleanly at the end + relatable comment question)."
               ),
               "camera": "continuous multi-angle room pans, zoom_punch on shocks, rack-focus reactions, and 25-35% macro top-down POV inserts (admit_card_or_form, table_topdown, exam_sheet, merit_list, pov_hands_emotion).",
               "sound": "act-driven emotional score (tension cello -> warm dialogue bed -> stripped solo felt piano -> triumphant strings), multi-voice acting, synchronized Foley (sub_thud, paper_slide, pen_scribble, teacup_clink, tick).",
               "palette": "warm_paper", "music": "tense", "narration": "45%"},
    "explainer": {"label": "Explainer / education",
                  "guide": "A clear lesson: a question hook, then one idea per beat with a host or characters showing the idea in a real setting, plus infographics (steps, counters, bars, comparisons), and a short recap.",
                  "camera": "host in news_studio or a fitting set, cut to infographics, back to the host.",
                  "sound": "calm music, pops and dings when facts appear.",
                  "palette": "warm_paper", "music": "calm", "narration": "70%"},
    "history": {"label": "History documentary",
                "guide": "A narrated true story with exact dates, places and numbers. Re-enact key moments with period-correct costumes, sets and props (choose them from the ERA GUIDE), add maps of that year, timelines and counters. Start with a dramatic hook, end with why it still matters.",
                "camera": "establishing wide shots of the era's place, close-ups on leaders, crowds/armies in the background.",
                "sound": "epic or tense music, ambience, battle/crowd sounds where they happen.",
                "palette": "warm_paper", "music": "epic", "narration": "80%"},
    "mythology": {"label": "Mythology / legends",
                  "guide": "Gods, heroes and monsters from myths (Greek, Norse, Egyptian, Hindu epics, folk legends), told as an exciting story with a narrator and the characters' own voices. Use divine auras, floating gods, magical effects and grand sets.",
                  "camera": "low, grand wide shots of gods; close-ups for emotion; zoom_punch for divine power.",
                  "sound": "epic music, chimes for magic, impact for thunder.",
                  "palette": "warm_paper", "music": "epic", "narration": "60%"},
    "biography": {"label": "Biography / famous life",
                  "guide": "The life of a historical person (no living politicians/celebrities): childhood, struggle, breakthrough, legacy. Use a timeline, their era's costume and sets, and 2-3 dramatised moments with dialogue.",
                  "camera": "same character look across all ages (child -> adult -> elder), time tags on every beat.",
                  "sound": "inspiring music that grows.",
                  "palette": "warm_paper", "music": "uplifting", "narration": "70%"},
    "kids": {"label": "Kids story",
             "guide": "A warm, simple story for ages 4-9: friendly animals or kids, short sentences, gentle humour, repetition, a clear lesson at the end. Lots of sound effects and happy expressions.",
             "camera": "simple wide shots, close-ups for feelings.",
             "sound": "playful music, boing, pop, chime.",
             "palette": "pastel", "music": "uplifting", "narration": "50%"},
    "fable": {"label": "Animal fable / moral story",
              "guide": "Talking animals in nature (forest, farm, jungle, river) act out a classic-style fable with a clear moral stated at the end.",
              "camera": "wide shots of the animals' home, close-ups when they talk.",
              "sound": "birds, wind, gentle music.",
              "palette": "pastel", "music": "calm", "narration": "50%"},
    "scifi": {"label": "Sci-fi adventure",
              "guide": "A future or space story: spaceships, alien planets, robots, aliens, future cities, a mystery or danger and clever teamwork. Explain the cool tech simply.",
              "camera": "wide shots of spectacular places, close-ups on screens and faces.",
              "sound": "beeps, whooshes, drone ambience, epic synth-like music.",
              "palette": "cool", "music": "epic", "narration": "30%"},
    "fantasy": {"label": "Fantasy adventure",
                "guide": "Wizards, knights, dragons, fairies, castles and caves: a quest, a magical problem, courage and friendship.",
                "camera": "grand establishing shots, magic effects (aura), close-ups on heroes.",
                "sound": "chimes for magic, epic music, roars.",
                "palette": "warm_paper", "music": "epic", "narration": "40%"},
    "mystery": {"label": "Mystery / spooky (family friendly)",
                "guide": "A suspenseful mystery: strange event, clues shown with props and close-ups, rising tension, a smart reveal. Night time, fog, lanterns, ghosts that turn out friendly. No gore.",
                "camera": "slow push-ins, drift, night time sets.",
                "sound": "drone ambience, heartbeat, creaks, sudden stings.",
                "palette": "night", "music": "mysterious", "narration": "40%"},
    "motivational": {"label": "Motivational / inspiring",
                     "guide": "Struggle -> turning point -> powerful message. A character fails, keeps going and wins; big centred quote lines between scenes.",
                     "camera": "slow push-ins, sunrise/sunset times of day, big_text cards.",
                     "sound": "building music, a riser before the big line.",
                     "palette": "warm_paper", "music": "uplifting", "narration": "70%"},
    "facts": {"label": "Top facts / list video",
              "guide": "A fast countdown of surprising TRUE facts: each fact = a number card or counter + a scene that shows it + one punchy line.",
              "camera": "quick cuts, zoom_punch on numbers.",
              "sound": "whoosh between facts, ding on reveals.",
              "palette": "cool", "music": "epic", "narration": "90%"},
    "news": {"label": "News / current topic explainer",
             "guide": "A clear, neutral explainer of a topic: what happened, why it matters, the key numbers, what happens next. A host in the news studio + infographics. Stay factual and balanced.",
             "camera": "host at the desk, cut to bars/counters/maps, back to the host.",
             "sound": "light news-style music, pops on data.",
             "palette": "cool", "music": "calm", "narration": "90%"},
    "documentary": {"label": "Nature / science documentary",
                    "guide": "Animals, nature or science told with wonder: real facts, animals in their true habitats (ocean, jungle, desert, snow), simple diagrams.",
                    "camera": "wide habitat shots, close-ups on animals.",
                    "sound": "habitat ambience, calm music.",
                    "palette": "warm_paper", "music": "calm", "narration": "80%"},
}

PALETTES = ["warm_paper", "pastel", "night", "vivid", "cool"]
MUSIC_MOODS = ["uplifting", "comedic", "tense", "sad", "mysterious", "calm", "epic"]
EMOTIONS = ["neutral", "happy", "excited", "amused", "laughing", "sad", "crying", "angry", "furious", "scared",
            "terrified", "surprised", "shocked", "confused", "serious", "sarcastic", "whispering", "worried",
            "confident", "tender", "proud", "disgusted", "bored", "nervous", "hopeful", "shouting", "mysterious"]

# ---------------------------------------------------------------------------
# What characters can do
# ---------------------------------------------------------------------------
POSES = ["stand", "sit", "walk", "kneel", "sit_ground", "lie", "float", "fly", "ride"]
ACTIONS = ["idle", "talk", "show", "explain", "phone", "phone_look", "hold", "give", "point", "wave", "think", "shrug", "facepalm", "plead_hands", "sip_teacup", "finger_lecture", "lap_clasp", "hand_on_chest", "phone_ear", "over_shoulder_study",
           "celebrate", "cheer", "drink", "cross_arms", "write", "type", "read", "cry", "cook", "serve", "clap", "hands_up",
           "sleep", "nod", "shake", "walk", "run", "march", "attack", "block", "salute", "bow", "present", "cast", "throw",
           "dig", "eat", "dance", "lift", "greet", "fly", "sword_raise", "pray", "pull", "push", "fish", "scared_hide", "jump"]
ANIMAL_ACTIONS = ["idle", "walk", "run", "sit", "lie", "sleep", "eat", "roar", "attack", "fire", "talk", "fly"]
HOLD = ["", "phone", "cup", "mug", "pot", "handi", "book", "box", "sweet_box", "gift", "letter", "newspaper", "bag", "flowers",
        "tray", "plate", "pizza", "umbrella", "cane", "pen", "money", "laptop", "microphone", "sign",
        "sword", "gladius", "spear", "pilum", "trident", "lightning", "staff", "wand", "bow", "torch", "scroll", "quill",
        "scepter", "lantern", "rifle", "ray_gun", "energy_sword", "magnifier", "map", "tablet", "guitar", "broom", "basket",
        "fishing_rod", "hammer", "pickaxe", "axe", "club", "banner", "flag", "crystal", "potion", "briefcase", "camera",
        "wallet", "passport", "document", "katana", "dagger", "musket", "goblet"]
HOLD2 = ["", "shield", "shield_round", "shield_roman", "shield_greek", "shield_knight", "torch", "lantern", "book", "scroll", "bag", "flowers", "basket"]
EMOTES = ["", "sweat", "heart", "question", "exclaim", "idea", "anger", "zzz", "sparkle", "music", "think", "tear", "money",
          "clock", "check", "cross"]
SLOTS = ["left", "right", "center", "far_left", "far_right", "center_left", "center_right"]
SHOTS = ["wide", "medium", "close", "extreme", "establishing"]
MOVES = ["push_in", "pull_out", "pan_left", "pan_right", "drift", "static", "zoom_punch"]
TIMES = ["day", "sunset", "night", "dawn", "storm"]
WEATHER = ["", "rain", "snow", "fog", "storm", "embers", "leaves", "petals", "fireflies", "sandstorm", "bubbles"]

LOOK = {
    "species": ["human", "robot", "alien", "ghost", "zombie"] + ANIMALS,
    "skin": ["light", "fair", "medium", "tan", "brown", "deep", "dark", "pale", "green", "blue", "grey", "gold", "purple", "red", "zombie"],
    "hair": ["short", "buzz", "side_part", "curly", "spiky", "bald", "long", "long_male", "wavy", "bob", "bun", "ponytail", "braids",
             "afro", "mohawk", "topknot", "hijab"],
    "hair_color": ["black", "dark_brown", "brown", "auburn", "blonde", "grey", "white", "red", "blue", "pink", "green", "purple"],
    "beard": ["none", "full", "long", "stubble", "mustache", "goatee"],
    "colors": ["teal", "orange", "brown", "blue", "slate", "mustard", "maroon", "olive", "cream", "white", "green", "red", "navy",
               "charcoal", "grey", "pink", "purple", "yellow", "black", "beige", "sky", "rust", "khaki", "lilac", "gold", "silver",
               "crimson", "royal_blue", "emerald", "saffron"],
    "build": ["slim", "average", "heavy", "muscular"],
    "accessory": ["none", "tie", "scarf", "gamchha", "apron", "bag", "flower", "sunglasses", "eyepatch", "monocle", "necklace", "medals", "bow_tie",
                  "earrings", "backpack", "quiver", "sword_belt", "stethoscope", "wings"],
    "aura": ["none", "glow", "divine", "magic", "fire", "electric", "dark", "hologram"],
    "head": [""] + ["cat", "dog", "fox", "bear", "rabbit", "lion", "tiger", "pig", "mouse", "owl", "wolf", "panda", "monkey", "horse",
                    "elephant", "cow", "goat", "sheep", "deer"],
}

# ---------------------------------------------------------------------------
# Ready-made characters ("preset") - pick one and change only what you need
# ---------------------------------------------------------------------------
P = lambda **k: k  # noqa: E731
PRESETS = {
    # everyday
    "office_worker": P(costume="shirt", top_color="sky", hair="side_part", accessory="tie"),
    "businessman": P(costume="business", hair="side_part"),
    "businesswoman": P(costume="business", gender="female", hair="bob"),
    "student_boy": P(costume="school_uniform", age_group="teen", hair="short", accessory="backpack"),
    "student_girl": P(costume="school_uniform", age_group="teen", gender="female", hair="ponytail", accessory="backpack"),
    "little_boy": P(costume="tshirt", age_group="child", hair="spiky", top_color="red"),
    "little_girl": P(costume="dress", age_group="child", gender="female", hair="ponytail", top_color="pink"),
    "grandmother": P(costume="saree", age_group="elder", gender="female", hair="bun", hair_color="grey", glasses=True),
    "grandfather": P(costume="panjabi", age_group="elder", hair="short", hair_color="white", beard="mustache", glasses=True),
    "teacher": P(costume="shirt", top_color="olive", glasses=True, hair="side_part"),
    "doctor": P(costume="doctor"), "nurse": P(costume="scrubs", gender="female", hair="bun"),
    "scientist": P(costume="lab_coat", glasses=True, hair="curly"), "chef": P(costume="chef", headwear="chef_hat"),
    "waiter": P(costume="shirt", top_color="white", accessory="bow_tie"), "police_officer": P(costume="police", headwear="police_cap"),
    "firefighter": P(costume="firefighter", headwear="hard_hat"), "builder": P(costume="overalls", headwear="hard_hat"),
    "farmer": P(costume="overalls", headwear="cap", headwear_color="red"), "news_anchor": P(costume="suit", hair="side_part"),
    "vlogger": P(costume="hoodie", hair="mohawk", hair_color="blue"), "athlete": P(costume="jersey", build="muscular"),
    "delivery_rider": P(costume="tshirt", top_color="orange", headwear="cap", accessory="bag"),
    "detective": P(costume="coat", headwear="bowler", top_color="khaki"),
    # South Asia
    "bengali_village_man": P(costume="lungi", skin="brown", beard="stubble"), "bengali_woman": P(costume="saree", gender="female", hair="bun", skin="brown"),
    "rickshaw_puller": P(costume="lungi", trim_color="green", skin="deep", headwear="headband", headwear_color="red"),
    "mughal_emperor": P(costume="sherwani", headwear="turban", beard="full", accessory="necklace"),
    "mughal_empress": P(costume="jama", gender="female", hair="long", headwear="tiara", accessory="necklace"),
    "nawab": P(costume="sherwani", top_color="cream", headwear="turban", headwear_color="#e8c88a", beard="full"),
    "sepoy_1857": P(costume="military", top_color="crimson", headwear="turban", headwear_color="white", beard="mustache"),
    # ancient world
    "caveman": P(costume="caveman", hair="long_male", beard="full", build="heavy"), "cavewoman": P(costume="caveman", gender="female", hair="long"),
    "egyptian_pharaoh": P(costume="shendyt", headwear="nemes", skin="brown"), "egyptian_queen": P(costume="egyptian_dress", gender="female", hair="bob", skin="brown", accessory="necklace"),
    "egyptian_worker": P(costume="shendyt", skin="brown", hair="buzz"), "egyptian_priest": P(costume="egyptian_dress", hair="bald", skin="brown"),
    "roman_soldier": P(costume="roman_armor", headwear="roman_helmet", build="muscular"), "roman_centurion": P(costume="roman_armor", headwear="roman_helmet", cape="red", build="muscular"),
    "roman_senator": P(costume="toga", hair="short", hair_color="grey", age_group="elder"), "roman_emperor": P(costume="toga", trim_color="purple", headwear="laurel", hair="curly"),
    "roman_citizen": P(costume="tunic", top_color="mustard", hair="curly"), "gladiator": P(costume="tunic", top_color="rust", headwear="greek_helmet", build="muscular"),
    "greek_philosopher": P(costume="himation", beard="long", hair_color="grey", age_group="elder"), "greek_hoplite": P(costume="greek_armor", headwear="greek_helmet"),
    "spartan": P(costume="greek_armor", headwear="greek_helmet", cape="red", build="muscular", beard="full"),
    "greek_god": P(costume="chiton", hair="long_male", hair_color="white", beard="long", build="muscular", aura="divine", skin="light"),
    "greek_goddess": P(costume="chiton", gender="female", hair="long", hair_color="blonde", headwear="laurel", aura="glow"),
    "chinese_emperor": P(costume="robe", top_color="yellow", trim_color="red", headwear="crown", beard="long"),
    "samurai": P(costume="samurai_armor", headwear="kabuto"), "ninja": P(costume="ninja", headwear="ninja_mask"),
    # medieval & early modern
    "medieval_king": P(costume="royal_robe", headwear="crown", beard="full"), "medieval_queen": P(costume="ballgown", gender="female", headwear="tiara", hair="bun", top_color="royal_blue"),
    "knight": P(costume="knight_armor", headwear="knight_helmet"), "knight_no_helmet": P(costume="knight_armor", beard="stubble"),
    "peasant": P(costume="peasant"), "monk": P(costume="monk_robe", hair="bald"), "viking": P(costume="viking", headwear="conical_helmet", beard="full", hair="braids", hair_color="red", build="heavy"),
    "pirate_captain": P(costume="pirate", headwear="pirate_hat", beard="full", accessory="eyepatch"), "pirate": P(costume="tshirt", top_color="white", headwear="bandana"),
    "cowboy": P(costume="cowboy", headwear="cowboy_hat"), "sheriff": P(costume="cowboy", headwear="cowboy_hat", accessory="medals", beard="mustache"),
    "victorian_gentleman": P(costume="victorian_suit", headwear="top_hat", beard="mustache"), "victorian_lady": P(costume="victorian_dress", gender="female", hair="bun"),
    "explorer": P(costume="coat", top_color="khaki", headwear="cowboy_hat", accessory="bag"),
    # modern history
    "ww2_soldier": P(costume="military", headwear="army_helmet"), "army_general": P(costume="general", headwear="military_cap", accessory="medals", age_group="elder"),
    "freedom_fighter": P(costume="panjabi", top_color="cream", headwear="headband", headwear_color="red"),
    # courts and empires (history library v4)
    "french_king": P(costume="ermine_robe", headwear="periwig", hair_color="dark_brown", top_color="royal_blue", skin="light"),
    "french_courtier": P(costume="court_coat", headwear="tricorn", top_color="maroon", skin="fair"),
    "french_lady": P(costume="ballgown", gender="female", hair="bun", hair_color="brown", top_color="pink", accessory="necklace", skin="light"),
    "cardinal": P(costume="cardinal_robe", headwear="zucchetto", hair="bald", age_group="elder", beard="goatee", hair_color="grey", skin="light"),
    "pope": P(costume="robe", top_color="white", trim_color="gold", headwear="mitre", age_group="elder", skin="light"),
    "napoleon_general": P(costume="napoleon_coat", headwear="bicorne", hair="short", skin="fair"),
    "french_soldier": P(costume="redcoat", top_color="#2f4f8f", headwear="shako", skin="fair"),
    "british_redcoat": P(costume="redcoat", headwear="tricorn", skin="fair"),
    "east_india_officer": P(costume="redcoat", headwear="tricorn", accessory="medals", skin="light", beard="mustache"),
    "mughal_soldier": P(costume="mughal_armor", headwear="spiked_helmet", beard="mustache", skin="brown"),
    "rajput_warrior": P(costume="mughal_armor", top_color="saffron", headwear="turban", headwear_color="#d9622b", beard="mustache", skin="tan"),
    "chinese_minister": P(costume="robe", top_color="#2f2f6a", headwear="official_hat", beard="long", age_group="elder", skin="light"),
    "chinese_general": P(costume="lamellar_armor", headwear="chinese_helmet", beard="mustache", skin="light"),
    "chinese_soldier": P(costume="lamellar_armor", top_color="#5a2a2a", headwear="chinese_helmet", skin="light"),
    "ottoman_sultan": P(costume="kaftan", headwear="ottoman_turban", beard="full", skin="tan"),
    "janissary": P(costume="kaftan", top_color="#2f4f8f", headwear="ottoman_turban", headwear_color="#f4f1ea", beard="mustache", skin="tan"),
    "mongol_warrior": P(costume="deel", headwear="mongol_hat", beard="mustache", skin="tan"),
    "mongol_khan": P(costume="deel", top_color="#b8902a", headwear="mongol_hat", beard="long", skin="tan", build="heavy"),
    "persian_king": P(costume="persian_robe", headwear="persian_cap", beard="long", skin="tan"),
    "persian_immortal": P(costume="persian_robe", hem="knee", top_color="#4a3a7a", headwear="persian_cap", headwear_color="#efe6d2", beard="full", skin="tan"),
    "renaissance_noble": P(costume="doublet", headwear="beret", beard="goatee", skin="light"),
    "renaissance_lady": P(costume="ballgown", gender="female", top_color="emerald", hair="bun", hair_color="auburn", skin="light"),
    "tudor_king": P(costume="doublet", headwear="beret", beard="full", hair_color="auburn", build="heavy", skin="light"),
    "tudor_queen": P(costume="tudor_gown", gender="female", headwear="tiara", hair="bun", hair_color="red", skin="fair"),
    "tsar": P(costume="ermine_robe", top_color="crimson", headwear="crown", beard="long", skin="light"),
    "gangster_1920s": P(costume="pinstripe_suit", headwear="fedora", skin="fair"),
    "con_man": P(costume="pinstripe_suit", top_color="#5a4a3a", headwear="fedora", beard="mustache", skin="light"),
    "gandhi_like": P(costume="dhoti", hair="bald", glasses=True, age_group="elder", skin="brown"),
    # future & fantasy
    "astronaut": P(costume="astronaut", headwear="astronaut_helmet"), "astronaut_no_helmet": P(costume="astronaut"),
    "space_pilot": P(costume="spacesuit", headwear="space_visor"), "cyborg": P(costume="cyber", headwear="space_visor", aura="hologram"),
    "robot": P(species="robot"), "alien": P(species="alien", costume="spacesuit"), "ghost": P(species="ghost"), "zombie": P(species="zombie", costume="shirt", top_color="grey"),
    "superhero": P(costume="superhero", build="muscular"), "villain": P(costume="superhero", top_color="black", trim_color="crimson", cape="black", aura="dark"),
    "wizard": P(costume="wizard_robe", headwear="wizard_hat", beard="long", hair_color="white", age_group="elder"),
    "witch": P(costume="robe", top_color="purple", headwear="witch_hat", gender="female", hair="long"),
    "fairy": P(costume="fairy", gender="female", accessory="wings", headwear="flower_crown", hair="bun"),
    "angel_like": P(costume="chiton", accessory="wings", headwear="halo", aura="glow"),
    "elf": P(costume="tunic", top_color="emerald", hair="long_male", hair_color="blonde", headwear="none"),
    "dwarf": P(costume="viking", height=0.75, build="heavy", beard="long", hair_color="red", headwear="conical_helmet"),
    "santa_like": P(costume="robe", top_color="red", headwear="santa_hat", beard="long", hair_color="white", build="heavy"),
    # talking animals (an animal head on a person)
    "fox_detective": P(head="fox", costume="coat", headwear="bowler"), "bear_chef": P(head="bear", costume="chef", headwear="chef_hat"),
    "cat_student": P(head="cat", costume="school_uniform"), "owl_teacher": P(head="owl", costume="shirt", glasses=True),
    "rabbit_kid": P(head="rabbit", costume="tshirt", age_group="child"), "lion_king": P(head="lion", costume="royal_robe", headwear="crown"),
}

# ---------------------------------------------------------------------------
# Era guide - so a "Roman Empire" video gets Roman sets, clothes, props and armies automatically
# ---------------------------------------------------------------------------
ERAS = {
    "prehistoric": {"sets": ["prehistoric", "cave", "forest", "snow_mountains"], "presets": ["caveman", "cavewoman"],
                    "props": ["campfire", "rock", "bush"], "hold": ["club", "spear", "torch"], "animals": ["dinosaur", "trex", "wolf", "bear"],
                    "notes": "No metal, no writing. Fur clothes, stone tools, fire."},
    "ancient_egypt": {"sets": ["egypt_desert", "egypt_temple", "riverside"], "presets": ["egyptian_pharaoh", "egyptian_queen", "egyptian_worker", "egyptian_priest"],
                      "props": ["obelisk", "pyramid_small", "amphora", "scroll", "torch_wall", "chariot"], "hold": ["scepter", "scroll", "staff", "spear"],
                      "animals": ["camel", "cat", "crocodile", "snake"], "notes": "Nile, pyramids (built c. 2600-2500 BCE), papyrus scrolls, white linen, gold collars."},
    "ancient_greece": {"sets": ["ancient_greece", "olympus", "roman_forum", "army_camp"], "presets": ["greek_philosopher", "greek_hoplite", "spartan", "greek_god", "greek_goddess"],
                       "props": ["column", "amphora", "statue", "scroll"], "hold": ["spear", "scroll", "lightning", "trident"], "hold2": ["shield_greek"],
                       "notes": "City-states, temples, philosophers in himation, bronze hoplite armour and round shields."},
    "ancient_rome": {"sets": ["roman_forum", "colosseum", "army_camp", "battlefield", "palace_hall"],
                     "presets": ["roman_soldier", "roman_centurion", "roman_senator", "roman_emperor", "roman_citizen", "gladiator"],
                     "props": ["column", "broken_column", "statue", "amphora", "banner_standard", "chariot", "scroll"],
                     "hold": ["pilum", "gladius", "scroll", "banner"], "hold2": ["shield_roman"], "animals": ["horse", "lion"],
                     "crowd": "legions of roman_soldier marching with pilum + shield_roman; crowds of roman_citizen in the forum or colosseum",
                     "notes": "Republic (509-27 BCE) -> Empire (27 BCE - 476 CE in the West). Togas for citizens/senators (purple trim = emperor/senator), lorica segmentata armour, red tunics and capes, SPQR standards, Latin names."},
    "ancient_china": {"sets": ["ancient_china", "palace_hall", "battlefield"], "presets": ["chinese_emperor"], "props": ["lantern", "scroll"],
                      "hold": ["scroll", "sword", "spear"], "notes": "Dynasties, the Great Wall, silk robes, paper, lanterns."},
    "ancient_india": {"sets": ["palace_hall", "riverside", "battlefield", "medieval_village"], "presets": ["nawab"], "props": ["lantern", "scroll"],
                      "animals": ["elephant", "horse"], "notes": "Maurya/Gupta empires: kurtas, dhotis, turbans, war elephants."},
    "medieval": {"sets": ["castle", "throne_room", "medieval_village", "battlefield", "forest"],
                 "presets": ["medieval_king", "medieval_queen", "knight", "peasant", "monk"], "props": ["banner_standard", "barrel", "cart", "well", "torch_wall", "throne"],
                 "hold": ["sword", "spear", "torch", "scroll", "lantern"], "hold2": ["shield_knight"], "animals": ["horse", "dog", "chicken"],
                 "notes": "Castles, knights in plate or chainmail, peasants in tunics, kings and queens."},
    "viking": {"sets": ["beach", "forest", "snow_mountains", "medieval_village"], "presets": ["viking"], "props": ["longship", "campfire", "barrel"],
               "hold": ["axe", "spear"], "hold2": ["shield_round"], "notes": "793-1066 CE. Longships, round shields, NO horned helmets (that is a myth)."},
    "islamic_golden_age": {"sets": ["palace_hall", "bazaar", "library", "desert"], "presets": ["nawab"], "props": ["globe", "telescope", "scroll", "lantern"],
                           "notes": "8th-14th century: Baghdad's House of Wisdom, astronomy, algebra, bazaars."},
    "mughal": {"sets": ["palace_hall", "riverside", "bazaar", "battlefield"], "presets": ["mughal_emperor", "mughal_empress", "nawab", "bengali_village_man"],
               "props": ["lantern", "throne", "scroll"], "hold": ["sword", "scroll"], "animals": ["elephant", "horse"],
               "notes": "1526-1857. Sherwanis/jama, turbans with jewels, marble arches, Taj Mahal era, Bengal subah."},
    "samurai_japan": {"sets": ["ancient_china", "forest", "battlefield"], "presets": ["samurai", "ninja"], "hold": ["sword", "bow"],
                      "notes": "Feudal Japan: samurai armour and kabuto helmets, katanas, cherry blossoms (use weather 'petals')."},
    "age_of_sail": {"sets": ["pirate_ship", "beach"], "presets": ["pirate_captain", "pirate", "explorer"], "props": ["treasure_chest", "anchor", "ship_wheel", "cannon", "barrel", "map_table"],
                    "hold": ["sword", "map", "lantern"], "animals": ["parrot", "shark"], "notes": "Pirates (1650-1730), explorers, maps, treasure."},
    "wild_west": {"sets": ["wild_west", "desert", "farm"], "presets": ["cowboy", "sheriff"], "props": ["barrel", "cart", "cactus", "signpost"],
                  "animals": ["horse", "donkey", "snake"], "notes": "1865-1895 American frontier: saloons, sheriffs, horses."},
    "victorian": {"sets": ["street", "library", "living_room", "lab"], "presets": ["victorian_gentleman", "victorian_lady", "detective"],
                  "props": ["lantern", "newspaper", "globe"], "time": "night", "weather": "fog", "notes": "1837-1901: top hats, gas lamps, fog, steam age."},
    "colonial_bengal": {"sets": ["riverside", "street", "palace_hall", "battlefield"], "presets": ["nawab", "sepoy_1857", "bengali_village_man", "bengali_woman"],
                        "notes": "Battle of Plassey 1757, Company rule, 1857 uprising, Bengal Renaissance."},
    "world_war": {"sets": ["trenches", "battlefield", "army_camp", "office"], "presets": ["ww2_soldier", "army_general"], "props": ["map_table", "flag", "barrel"],
                  "hold": ["rifle", "map"], "crowd": "rows of ww2_soldier marching", "notes": "WW1 1914-1918 (trenches), WW2 1939-1945. Keep it educational, no gore."},
    "liberation_1971": {"sets": ["riverside", "street", "battlefield", "trenches"], "presets": ["freedom_fighter", "bengali_village_man", "bengali_woman"],
                        "props": ["flag"], "notes": "Bangladesh Liberation War, 26 March - 16 December 1971. Respectful, factual, no gore."},
    "modern": {"sets": ["street", "office", "tea_stall", "kitchen", "living_room", "classroom", "news_studio"], "presets": ["office_worker", "student_boy", "teacher", "doctor"],
               "notes": "Today: phones, laptops, cafes, offices."},
    "near_future": {"sets": ["future_city", "lab", "cyber_street"], "presets": ["cyborg", "robot", "space_pilot"], "props": ["hologram", "drone", "flying_car"],
                    "hold": ["tablet", "ray_gun"], "notes": "AI, robots, holograms, flying cars."},
    "space_age": {"sets": ["space", "spaceship", "alien_planet"], "presets": ["astronaut", "space_pilot", "alien", "robot"], "props": ["rocket", "ufo", "hologram", "crystal"],
                  "hold": ["ray_gun", "tablet", "energy_sword"], "notes": "Space travel, aliens, other planets (people float in 'space')."},
    "fantasy": {"sets": ["castle", "forest", "cave", "throne_room", "medieval_village"], "presets": ["wizard", "witch", "fairy", "knight", "elf", "dwarf"],
                "props": ["cauldron", "potion", "magic_book", "crystal", "treasure_chest"], "hold": ["staff", "wand", "sword", "potion"], "animals": ["dragon", "unicorn", "owl"],
                "notes": "Magic auras, dragons breathing fire (action 'fire'), quests."},
    "mythology_greek": {"sets": ["olympus", "ancient_greece", "underwater", "cave"], "presets": ["greek_god", "greek_goddess", "greek_hoplite"],
                        "hold": ["lightning", "trident", "spear"], "notes": "Zeus (lightning), Poseidon (trident, underwater), Athena (spear, owl), heroes and monsters."},
    "mythology_norse": {"sets": ["snow_mountains", "forest", "beach"], "presets": ["viking"], "hold": ["hammer", "axe"], "animals": ["wolf", "crow"],
                        "notes": "Odin, Thor (hammer, electric aura), Loki; Asgard, giants."},
    # ---- history library v4: courts, empires and armies (many 48 Laws of Power stories happen here)
    "renaissance_italy": {"sets": ["renaissance_city", "cathedral", "palace_hall", "war_council"], "presets": ["renaissance_noble", "renaissance_lady", "cardinal", "pope", "monk", "knight_no_helmet"],
                          "props": ["painting", "easel", "candelabra", "chessboard", "goblet", "coins", "scroll", "statue"], "hold": ["scroll", "quill", "sword", "money", "letter"],
                          "crowd": "townsfolk (peasant, renaissance_noble) in the piazza; mercenary knights for wars",
                          "notes": "1400-1600: Florence, Venice, Rome; the Medici, the Borgias, Machiavelli, Michelangelo, Galileo. Doublets, berets, gowns, cardinals in red."},
    "baroque_france": {"sets": ["versailles_hall", "cathedral", "palace_hall", "castle", "war_council"], "presets": ["french_king", "french_courtier", "french_lady", "cardinal", "french_soldier"],
                       "props": ["chandelier", "candelabra", "painting", "mask", "goblet", "chessboard", "letter", "throne"], "hold": ["letter", "scroll", "quill", "money", "cane"],
                       "crowd": "courtiers (french_courtier, french_lady) lining the hall of mirrors",
                       "notes": "1600-1789: Louis XIV the Sun King at Versailles, Cardinal Richelieu, Fouche, Talleyrand, Marie Antoinette; wigs, tricorns, gold-trimmed coats."},
    "tudor_england": {"sets": ["throne_room", "castle", "cathedral", "medieval_village"], "presets": ["tudor_king", "tudor_queen", "renaissance_noble", "knight", "peasant"],
                      "props": ["throne", "banner_standard", "candelabra", "goblet", "scroll"], "hold": ["scepter", "scroll", "letter", "sword"],
                      "notes": "1485-1603: Henry VIII, Elizabeth I; ruffs, doublets, jewelled gowns."},
    "napoleonic": {"sets": ["battlefield", "war_council", "versailles_hall", "snow_mountains"], "presets": ["napoleon_general", "french_soldier", "british_redcoat", "french_courtier"],
                   "props": ["cannon", "map_table", "banner_standard", "flag", "war_drum"], "hold": ["sword", "rifle", "map", "letter"],
                   "crowd": "lines of french_soldier with rifles against british_redcoat lines",
                   "notes": "1799-1815: Napoleon Bonaparte, bicorne hat, blue coats, red coats, cannons, Waterloo."},
    "imperial_china": {"sets": ["chinese_court", "ancient_china", "battlefield", "war_council"], "presets": ["chinese_emperor", "chinese_minister", "chinese_general", "chinese_soldier", "monk"],
                       "props": ["lantern", "scroll", "chessboard", "war_drum", "banner_standard"], "hold": ["scroll", "sword", "spear", "bow", "banner"],
                       "crowd": "ranks of chinese_soldier with spears; ministers (chinese_minister) at court",
                       "notes": "Qin to Qing dynasties, Sun Tzu's Art of War, the Forbidden City, officials' winged hats, lamellar armour."},
    "ottoman_empire": {"sets": ["ottoman_palace", "bazaar", "desert", "battlefield"], "presets": ["ottoman_sultan", "janissary"], "props": ["lantern", "throne", "coins", "scroll"],
                       "hold": ["scroll", "sword", "money"], "crowd": "janissary guards; merchants in the bazaar",
                       "notes": "1299-1922: Suleiman the Magnificent, Topkapi palace, Iznik tiles, great turbans, kaftans."},
    "mongol_empire": {"sets": ["steppe", "battlefield", "war_council", "snow_mountains"], "presets": ["mongol_khan", "mongol_warrior"], "props": ["yurt", "war_drum", "banner_standard", "campfire"],
                      "hold": ["bow", "sword", "spear", "banner"], "animals": ["horse", "eagle"], "crowd": "mongol_warrior horse archers",
                      "notes": "1206-1368: Genghis Khan, Kublai Khan; steppe, yurts, horse archers, fur-trimmed deels."},
    "persian_empire": {"sets": ["palace_hall", "desert", "battlefield"], "presets": ["persian_king", "persian_immortal"], "props": ["column", "throne", "amphora", "chariot"],
                       "hold": ["spear", "bow", "scepter"], "hold2": ["shield_round"], "crowd": "ranks of persian_immortal with spears",
                       "notes": "550-330 BCE: Cyrus, Darius, Xerxes, the Immortals, Persepolis."},
    "bengal_nawabs": {"sets": ["palace_hall", "mughal_fort", "riverside", "battlefield", "war_council"], "presets": ["nawab", "mughal_soldier", "british_redcoat", "east_india_officer", "bengali_village_man"],
                      "props": ["cannon", "map_table", "banner_standard", "throne", "coins"], "hold": ["sword", "rifle", "scroll", "letter"], "hold2": ["shield_round"],
                      "crowd": "mughal_soldier ranks against british_redcoat lines (Plassey 1757)",
                      "notes": "1700s Bengal: Nawab Siraj-ud-Daulah, Mir Jafar's betrayal, Robert Clive and the East India Company, the Battle of Plassey (1757)."},
    "russian_empire": {"sets": ["versailles_hall", "cathedral", "snow_mountains", "palace_hall"], "presets": ["tsar", "french_courtier", "french_lady", "peasant"],
                       "props": ["chandelier", "candelabra", "throne", "painting"], "hold": ["scepter", "letter"], "notes": "Ivan the Terrible, Peter the Great, Catherine the Great; fur, gold, onion domes."},
    "roaring_twenties": {"sets": ["city_1920s", "restaurant", "office", "street"], "presets": ["gangster_1920s", "con_man", "detective", "victorian_lady", "businessman"],
                         "props": ["car", "newspaper", "money", "suitcase", "coins"], "hold": ["newspaper", "money", "document", "briefcase", "cane"],
                         "notes": "1920s USA/Europe: con men like Count Lustig and the Yellow Kid, gangsters, fedoras, pinstripes, old cars."},
}
# armies and crowds for every era: who fights on each side, and who fills a street or a court (used to fill battle and crowd scenes)
ARMIES = {
    "prehistoric": {"ally": "caveman", "ally_hold": "club", "enemy": "caveman", "enemy_hold": "spear", "enemy_color": "#6a5a3a", "folk": ["caveman", "cavewoman"]},
    "ancient_egypt": {"ally": "egyptian_worker", "ally_hold": "spear", "ally_hold2": "shield_round", "enemy": "egyptian_worker", "enemy_hold": "bow", "enemy_color": "#7a3a2a",
                      "folk": ["egyptian_worker", "egyptian_priest", "egyptian_queen"]},
    "ancient_greece": {"ally": "greek_hoplite", "ally_hold": "spear", "ally_hold2": "shield_greek", "enemy": "persian_immortal", "enemy_hold": "spear", "enemy_hold2": "shield_round",
                       "folk": ["greek_philosopher", "roman_citizen"]},
    "mythology_greek": {"ally": "greek_hoplite", "ally_hold": "spear", "ally_hold2": "shield_greek", "enemy": "spartan", "enemy_hold": "spear", "enemy_hold2": "shield_greek", "folk": ["greek_philosopher"]},
    "ancient_rome": {"ally": "roman_soldier", "ally_hold": "gladius", "ally_hold2": "shield_roman", "enemy": {"costume": "viking", "hair": "long_male", "beard": "full", "hair_color": "red",
                     "top_color": "olive", "pants_color": "brown"}, "enemy_hold": "axe", "enemy_hold2": "shield_round", "folk": ["roman_citizen", "roman_senator"]},
    "ancient_china": {"ally": "chinese_soldier", "ally_hold": "spear", "enemy": "chinese_soldier", "enemy_hold": "sword", "enemy_color": "#2f3f5a", "folk": ["chinese_minister", "peasant"]},
    "imperial_china": {"ally": "chinese_soldier", "ally_hold": "spear", "enemy": "mongol_warrior", "enemy_hold": "bow", "folk": ["chinese_minister", "peasant"]},
    "ancient_india": {"ally": "rajput_warrior", "ally_hold": "sword", "ally_hold2": "shield_round", "enemy": "rajput_warrior", "enemy_hold": "spear", "enemy_color": "#2f6f5a", "folk": ["bengali_village_man", "bengali_woman"]},
    "medieval": {"ally": "knight", "ally_hold": "sword", "ally_hold2": "shield_knight", "enemy": "knight", "enemy_hold": "spear", "enemy_hold2": "shield_knight", "enemy_color": "#8f1f2e",
                 "folk": ["peasant", "monk"]},
    "tudor_england": {"ally": "knight", "ally_hold": "sword", "ally_hold2": "shield_knight", "enemy": "knight", "enemy_hold": "spear", "enemy_color": "#2f4f8f", "folk": ["peasant", "renaissance_noble"]},
    "renaissance_italy": {"ally": "knight_no_helmet", "ally_hold": "sword", "ally_hold2": "shield_knight", "enemy": "knight", "enemy_hold": "spear", "folk": ["peasant", "renaissance_noble", "renaissance_lady"]},
    "viking": {"ally": "viking", "ally_hold": "axe", "ally_hold2": "shield_round", "enemy": "knight", "enemy_hold": "sword", "enemy_hold2": "shield_knight", "folk": ["peasant"]},
    "mythology_norse": {"ally": "viking", "ally_hold": "axe", "ally_hold2": "shield_round", "enemy": "viking", "enemy_hold": "spear", "enemy_color": "#3a4a6a", "folk": ["viking"]},
    "islamic_golden_age": {"ally": "mughal_soldier", "ally_hold": "sword", "ally_hold2": "shield_round", "enemy": "knight", "enemy_hold": "sword", "enemy_hold2": "shield_knight", "folk": ["nawab"]},
    "mughal": {"ally": "mughal_soldier", "ally_hold": "sword", "ally_hold2": "shield_round", "enemy": "rajput_warrior", "enemy_hold": "spear", "enemy_hold2": "shield_round",
               "folk": ["bengali_village_man", "bengali_woman", "nawab"]},
    "bengal_nawabs": {"ally": "mughal_soldier", "ally_hold": "sword", "ally_hold2": "shield_round", "enemy": "british_redcoat", "enemy_hold": "rifle", "far_weapon": "gun",
                      "folk": ["bengali_village_man", "bengali_woman"]},
    "colonial_bengal": {"ally": "sepoy_1857", "ally_hold": "rifle", "enemy": "british_redcoat", "enemy_hold": "rifle", "far_weapon": "gun", "folk": ["bengali_village_man", "bengali_woman"]},
    "samurai_japan": {"ally": "samurai", "ally_hold": "sword", "enemy": "samurai", "enemy_hold": "spear", "enemy_color": "#2f3f5a", "folk": ["peasant", "monk"]},
    "ottoman_empire": {"ally": "janissary", "ally_hold": "sword", "enemy": "knight", "enemy_hold": "spear", "enemy_hold2": "shield_knight", "folk": ["ottoman_sultan", "peasant"]},
    "mongol_empire": {"ally": "mongol_warrior", "ally_hold": "bow", "enemy": "chinese_soldier", "enemy_hold": "spear", "folk": ["mongol_warrior"]},
    "persian_empire": {"ally": "persian_immortal", "ally_hold": "spear", "ally_hold2": "shield_round", "enemy": "greek_hoplite", "enemy_hold": "spear", "enemy_hold2": "shield_greek", "folk": ["persian_king"]},
    "age_of_sail": {"ally": "pirate", "ally_hold": "sword", "enemy": "british_redcoat", "enemy_hold": "rifle", "folk": ["pirate"]},
    "baroque_france": {"ally": "french_soldier", "ally_hold": "rifle", "enemy": "british_redcoat", "enemy_hold": "rifle", "far_weapon": "gun", "folk": ["french_courtier", "french_lady"]},
    "napoleonic": {"ally": "french_soldier", "ally_hold": "rifle", "enemy": "british_redcoat", "enemy_hold": "rifle", "far_weapon": "gun", "folk": ["french_courtier", "peasant"]},
    "russian_empire": {"ally": "french_soldier", "ally_hold": "rifle", "ally_color": "#2f5f3a", "enemy": "french_soldier", "enemy_hold": "rifle", "far_weapon": "gun", "folk": ["peasant", "french_lady"]},
    "wild_west": {"ally": "cowboy", "ally_hold": "rifle", "enemy": "cowboy", "enemy_hold": "rifle", "enemy_color": "#5a3a2a", "far_weapon": "gun", "folk": ["cowboy", "victorian_lady"]},
    "victorian": {"ally": "british_redcoat", "ally_hold": "rifle", "enemy": "british_redcoat", "enemy_hold": "rifle", "enemy_color": "#2f4f8f", "far_weapon": "gun", "folk": ["victorian_gentleman", "victorian_lady"]},
    "world_war": {"ally": "ww2_soldier", "ally_hold": "rifle", "enemy": "ww2_soldier", "enemy_hold": "rifle", "enemy_color": "#6a6a6a", "far_weapon": "gun", "folk": ["office_worker", "peasant"]},
    "liberation_1971": {"ally": "freedom_fighter", "ally_hold": "rifle", "enemy": "ww2_soldier", "enemy_hold": "rifle", "enemy_color": "#6a6a4a", "far_weapon": "gun",
                        "folk": ["bengali_village_man", "bengali_woman"]},
    "roaring_twenties": {"ally": "gangster_1920s", "ally_hold": "rifle", "enemy": "police_officer", "enemy_hold": "rifle", "far_weapon": "gun", "folk": ["gangster_1920s", "victorian_lady", "businessman"]},
    "modern": {"ally": "ww2_soldier", "ally_hold": "rifle", "enemy": "ww2_soldier", "enemy_hold": "rifle", "enemy_color": "#5a5a5a", "far_weapon": "gun",
               "folk": ["office_worker", "student_boy", "student_girl", "bengali_woman", "businessman", "bengali_village_man"]},
    "near_future": {"ally": "cyborg", "ally_hold": "ray_gun", "enemy": "robot", "enemy_hold": "energy_sword", "far_weapon": "gun", "folk": ["office_worker", "cyborg"]},
    "space_age": {"ally": "space_pilot", "ally_hold": "ray_gun", "enemy": "alien", "enemy_hold": "ray_gun", "far_weapon": "gun", "folk": ["astronaut", "alien"]},
    "fantasy": {"ally": "knight", "ally_hold": "sword", "ally_hold2": "shield_knight", "enemy": "zombie", "enemy_hold": "club", "folk": ["peasant", "elf", "dwarf"]},
}

# Colour themes for map graphics (motion/mg.js)
THEMES = {
    "paper": {"bg": "#ece6da", "bg2": "#e0d6c4", "fg": "#2a2421", "accent": "#c94a20", "accent2": "#d8a54a", "font": "Playfair Display"},
    "modern": {"bg": "#0b1f3a", "bg2": "#11698e", "fg": "#ffffff", "accent": "#19d3da", "accent2": "#ffb703", "font": "Montserrat"},
}

# Infographic templates and the fields to fill
TEMPLATES = {
    "clock": "clock whose hand sweeps forward (lateness, time passing): label, minutes",
    "checklist": "card with rows and check/cross marks: title, items (row labels), states (ok|bad|fix per row)",
    "scale": "balance scale tipping: left_label+left_icon vs right_label+right_icon, tilt (left|right|even = heavier side)",
    "phone_chat": "phone showing a group chat: title (group name), subtitle, messages [{name,text}] (last one is highlighted)",
    "card": "invitation / document card: title, items (2-3 lines), label (small chip)",
    "note": "lined note paper written line by line: title, items (rules / lines)",
    "bricks": "bricks stacking into a pyramid: items (brick labels, 3-8), label (the thing they build)",
    "compare": "wrong vs right answer boxes: question, wrong, right, connector (e.g. 'No'), footer",
    "rating": "big icon + 5 stars + chip: icon, label, number (stars 1-5), subtitle (chip)",
    "chips": "plates/icons with floating speech chips (what people say): title, icons, items (chips)",
    "big_text": "one big centred sentence (use on 'dark' or 'paper'): text, subtitle",
    "counter": "a number counting up: number, label, prefix, suffix",
    "bars": "bar comparison: items (labels) + values",
    "steps": "numbered steps: title, items",
    "list": "bullet list: title, items",
    "timeline": "timeline: items (events) + labels (years)",
    "icon_big": "one big icon with a label chip (door, idea, key ...): icon, label, title",
    "icon_row": "row of 2-5 icons with labels: icons, items",
    "vs": "two columns side by side: left_label, right_label, left_icon, right_icon, items (points, alternating left/right)",
    "quote": "quote card: text, subtitle (author)",
    "title_card": "maroon title / chapter / book card: kicker (author or series), title, number (e.g. LAW 05 / EPISODE 3), subtitle, label (small lead line)",
    "outro_credit": "{kicker, title, subtitle} (subtle editorial book/bias attribution at the end)",
    "lesson_card": "maroon final card: text (the one-line lesson or ending), subtitle (small line), label (follow invite)",
    "map": "animated historical map: title, year, items (highlighted countries/empires of that year)",
}

SFX_NAMES = ["whoosh", "swoosh_down", "glass_break", "impact", "knock", "footsteps", "thud", "sub_thud", "paper_slide", "pen_scribble", "teacup_clink", "red_mark", "door_creak", "pop", "ding", "chime", "riser", "typing",
             "shutter", "click", "heartbeat", "boing", "record_scratch", "beep", "glitch", "buzz", "tick", "applause"]
# voice effects by species (people keep their own voice; these colour animals and creatures)
SPECIES_VOICE = {"robot": "robot", "alien": "alien", "ghost": "ghost", "zombie": "monster", "dragon": "monster", "trex": "monster",
                 "lion": "giant", "bear": "giant", "elephant": "giant", "dinosaur": "giant", "mouse": "tiny", "rabbit": "tiny", "kitten": "tiny",
                 "cat": "tiny", "puppy": "tiny", "parrot": "tiny", "bee": "tiny", "butterfly": "tiny", "chicken": "tiny", "duck": "tiny"}


def pick_key(raw: str, table: dict, default: str) -> str:
    raw = (raw or "").lower()
    for key, words in table.items():
        if any(w in raw for w in words):
            return key
    return default


# v5: the item library (flat/library.js) - things people can carry, and the extras' outfits
try:
    from items import HELD_KINDS as _HK, EXTRA_PRESETS as _EP
    HOLD += [k for k in _HK if k not in HOLD]
    for _k, _v in _EP.items():
        PRESETS.setdefault(_k, _v)
except ImportError:  # pragma: no cover
    pass


# v6: only 5 kinds of video (plus "series" = a story with an ongoing series name). The old kinds map onto them.
OLD_VIDEO_TYPES = VIDEO_TYPES
VIDEO_TYPES = {
    "story": dict(OLD_VIDEO_TYPES["story"], label="Story (drama, comedy, mystery, fantasy)",
                  guide="A character-driven short film with depth: a named hero who wants something, a real obstacle, stakes, two incidents "
                        "that make it worse, a twist and a payoff that calls back to the start. Concrete numbers, objects and places."),
    "series": dict(OLD_VIDEO_TYPES["series"], label="Story series episode"),
    "lesson": dict(OLD_VIDEO_TYPES["lesson"], label="Book / life lesson told through a story",
                   guide="Like the best Bangla book-lesson channels: a full mini-story from everyday life (family, shop, office, bazar) with "
                         "a headline hook, numbers and a twist; then the book card, the idea in 2-3 points tied to the story, 3 steps to do "
                         "from tomorrow, a question to the viewer."),
    "history": dict(OLD_VIDEO_TYPES["history"], label="History & biography",
                    guide="A true story told like a film: the most dramatic moment first, the world of that time (clothes, places, crowds), "
                          "the real people talking, events with real dates and numbers, the turning point, the legacy."),
    "explainer": dict(OLD_VIDEO_TYPES["explainer"], label="Explainer & facts",
                      guide="A surprising question, a relatable person who meets the problem, then step-by-step explanation with a picture "
                            "or graphic for every idea, back to the person, a one-line summary."),
    "kids": dict(OLD_VIDEO_TYPES["kids"], label="Kids story & animal fable"),
}
