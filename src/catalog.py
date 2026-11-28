"""
The studio's catalogue: video types, visual styles, shot vocabulary, character types and
voice effects. Everything the AI director is allowed to choose from lives here, so the
writer, the GPU worker and the editing room always speak the same language.
"""
from __future__ import annotations

# ---------------------------------------------------------------------------
# Video types (the "Type of video" choice in the form)
# ---------------------------------------------------------------------------
VIDEO_TYPES = {
    "story": {
        "label": "Story / drama",
        "guide": "A character-driven short film. Mostly dialogue between characters in real locations, with "
                 "action shots and reaction shots. Hook in the first 3 seconds, rising tension, a twist, a payoff.",
        "narration": "optional", "graphics": "few", "theme": "cinematic", "music": "uplifting",
        "shot_mix": "65% dialogue, 25% action/establishing, 10% b-roll. 0-1 graphics (only a title or a caption).",
    },
    "comedy": {
        "label": "Comedy skit",
        "guide": "A punchy comedy sketch. Fast back-and-forth dialogue, misunderstandings, escalating absurdity, "
                 "reaction shots after jokes, physical comedy with props and sound effects, a final punchline.",
        "narration": "rare", "graphics": "few", "theme": "pop", "music": "comedic",
        "shot_mix": "60% dialogue, 30% reactions/action (props, slapstick + SFX), 10% other.",
    },
    "history": {
        "label": "History documentary",
        "guide": "A narrated documentary. A narrator tells the true story with exact dates, places and numbers. "
                 "Visuals alternate between period-accurate maps of that exact year, timelines, archival images, "
                 "data graphics and dramatised re-enactment shots of historical characters in authentic settings "
                 "(correct clothing, architecture, tools and props for the era).",
        "narration": "main", "graphics": "many", "theme": "parchment", "music": "epic",
        "shot_mix": "about 30% maps/timelines/data graphics, 20% archival images, 50% re-enactment and b-roll.",
    },
    "explainer": {
        "label": "Explainer / education",
        "guide": "A clear, engaging lesson. A narrator (and optionally a friendly host character on camera) explains "
                 "the idea step by step with animated diagrams, bullet points, numbers, charts, comparisons and "
                 "real-world b-roll examples. One idea per shot. End with a short recap.",
        "narration": "main", "graphics": "many", "theme": "modern", "music": "calm",
        "shot_mix": "50% motion graphics (steps, charts, big numbers, comparisons), 30% host/b-roll, 20% other.",
    },
    "kids": {
        "label": "Kids story",
        "guide": "A warm, simple, colourful story for children aged 4-9. Friendly characters (often animals or kids), "
                 "short sentences, gentle humour, a clear lesson at the end, lots of sound effects. Narrator plus dialogue.",
        "narration": "some", "graphics": "some", "theme": "playful", "music": "uplifting",
        "shot_mix": "50% dialogue, 30% action with sound effects, 20% narrator over scenery or playful graphics.",
    },
    "facts": {
        "label": "Top facts / list video",
        "guide": "A fast countdown or list of surprising, TRUE facts. Each fact gets a big number/title graphic, a "
                 "visual example (b-roll or re-enactment) and a punchy narrated line. Keep momentum high.",
        "narration": "main", "graphics": "many", "theme": "neon", "music": "epic",
        "shot_mix": "40% graphics (numbers, titles, data), 60% b-roll / action shots.",
    },
    "motivational": {
        "label": "Motivational / inspiring",
        "guide": "An emotional, inspiring narrated piece: a struggle, a turning point and a powerful message. "
                 "Cinematic b-roll of characters in action, slow camera moves, kinetic typography for key lines.",
        "narration": "main", "graphics": "some", "theme": "cinematic", "music": "epic",
        "shot_mix": "60% cinematic action/b-roll, 25% kinetic text, 15% dialogue.",
    },
    "mystery": {
        "label": "Mystery / spooky",
        "guide": "A suspenseful mystery with atmosphere: shadows, sounds in the dark, clues found with close-ups on "
                 "props, rising dread and a reveal. Family-friendly scares only.",
        "narration": "some", "graphics": "few", "theme": "dark", "music": "mysterious",
        "shot_mix": "50% dialogue, 35% suspense/action with sound effects, 15% establishing shots.",
    },
}

# ---------------------------------------------------------------------------
# Visual styles
# ---------------------------------------------------------------------------
STYLES = {
    "cinematic": "cinematic film still, photorealistic, natural skin texture, motivated lighting, shallow depth of field, 35mm film look",
    "3d": "3D animated feature film style, Pixar-like stylized characters, soft global illumination, rich detail",
    "anime": "high quality anime style, clean line art, cel shading, vibrant colours, detailed painted background",
    "cartoon": "2D cartoon style, bold clean outlines, flat vibrant colours, expressive exaggerated faces",
    "clay": "claymation stop-motion style, handmade plasticine characters and miniature sets, soft studio light",
    "storybook": "hand-painted storybook illustration, soft watercolour textures, warm gentle colours",
    "comic": "comic book style, inked outlines, halftone shading, dynamic bold colours",
}
STYLE_WORDS = {"3d": ["3d", "pixar"], "anime": ["anime"], "cartoon": ["cartoon", "2d"], "clay": ["clay", "stop"],
               "storybook": ["storybook", "watercolor", "watercolour"], "comic": ["comic"]}

# ---------------------------------------------------------------------------
# Shot vocabulary
# ---------------------------------------------------------------------------
SHOT_KINDS = ["dialogue", "action", "establishing", "broll", "graphic", "map", "archival"]
FRAMINGS = ["extreme-wide", "wide", "full-body", "medium", "medium-close", "close-up", "over-the-shoulder",
            "two-shot", "insert"]
CAMERA_MOVES = ["static", "slow push-in", "pull-out", "pan left", "pan right", "tilt up", "tilt down",
                "orbit", "tracking", "handheld", "crane up", "dolly zoom"]
TRANSITIONS = ["cut", "fade", "flash", "whip", "slide", "zoom"]
EMOTIONS = ["neutral", "happy", "excited", "amused", "laughing", "sad", "crying", "angry", "furious", "scared",
            "terrified", "surprised", "shocked", "confused", "serious", "sarcastic", "whispering", "worried",
            "confident", "tender", "proud", "disgusted", "bored", "nervous", "hopeful", "shouting", "mysterious"]
MUSIC_MOODS = ["uplifting", "comedic", "tense", "sad", "mysterious", "calm", "epic", "romantic", "action"]
SFX_TIMING = ["start", "middle", "end", "with_line", "throughout"]
GRAPHIC_TEMPLATES = {
    "title": "big animated title card (chapter titles, episode title)",
    "kinetic": "kinetic typography: a key sentence animated word by word, highlight words in 'items'",
    "bullets": "animated list of 2-5 short points ('items')",
    "big_number": "one huge number counting up ('numbers'[0]) with a label ('title') and context ('subtitle')",
    "bar_chart": "animated bar chart: 'labels' + 'numbers' (2-7 bars)",
    "line_chart": "animated line chart over time: 'labels' (years) + 'numbers'",
    "pie_chart": "animated donut chart: 'labels' + 'numbers' (percent parts)",
    "timeline": "timeline with events: 'labels' (dates/years) + 'items' (event text)",
    "comparison": "two-column versus comparison: 'labels' = [left name, right name], 'items' = facts alternating left/right",
    "quote": "quote card: 'title' = the quote, 'subtitle' = who said it",
    "fact": "'Did you know?' fact card: 'title' + 'subtitle' + an emoji in 'icon'",
    "steps": "process diagram with 2-5 steps connected by arrows ('items')",
    "map": "animated map of 'focus' (region/country) in 'year', highlighting 'highlights' (country/empire names) "
           "with optional 'points' (cities with lat/lon) and a route",
}
VOICE_EFFECTS = ["none", "robot", "monster", "tiny", "giant", "radio", "ghost", "alien", "echo", "old_record"]
SPECIES = ["human", "animal", "robot", "creature", "mascot"]
AGE_GROUPS = ["child", "teen", "adult", "elder"]

# Character ideas the director can draw from (shown in docs and given to the AI)
ARCHETYPES = [
    "chef", "waiter", "delivery rider", "detective", "scientist", "teacher", "student", "grandmother", "grandfather",
    "little girl", "little boy", "teenage gamer", "teenage athlete", "farmer", "pilot", "astronaut", "doctor", "nurse",
    "firefighter", "police officer", "shopkeeper", "street vendor", "king", "queen", "knight", "pirate captain",
    "wizard", "superhero", "villain", "ghost", "robot assistant", "alien visitor", "talking cat", "talking dog",
    "wise owl", "clumsy bear", "food mascot (e.g. a talking pizza slice)", "news reporter", "vlogger", "explorer",
    "historical general", "ancient emperor", "village elder", "musician", "dancer", "boxer", "mechanic",
]

# Colour themes for motion graphics, title cards and thumbnails
THEMES = {
    "cinematic": {"bg": "#0d1117", "bg2": "#1f2a3a", "fg": "#ffffff", "accent": "#f5b942", "accent2": "#e4572e", "font": "Montserrat"},
    "pop":       {"bg": "#1b1464", "bg2": "#6a11cb", "fg": "#ffffff", "accent": "#ffd400", "accent2": "#ff3d7f", "font": "Baloo 2"},
    "parchment": {"bg": "#2b1d0e", "bg2": "#5c4022", "fg": "#f6e7c8", "accent": "#d4a24c", "accent2": "#a33b20", "font": "Playfair Display"},
    "modern":    {"bg": "#0b1f3a", "bg2": "#11698e", "fg": "#ffffff", "accent": "#19d3da", "accent2": "#ffb703", "font": "Montserrat"},
    "playful":   {"bg": "#ff7b54", "bg2": "#ffb26b", "fg": "#ffffff", "accent": "#fff3b0", "accent2": "#4d96ff", "font": "Baloo 2"},
    "neon":      {"bg": "#05010f", "bg2": "#2a0a4a", "fg": "#ffffff", "accent": "#00f5d4", "accent2": "#f15bb5", "font": "Bebas Neue"},
    "dark":      {"bg": "#050608", "bg2": "#1a1f2b", "fg": "#e8e8e8", "accent": "#9bf6ff", "accent2": "#c1121f", "font": "Playfair Display"},
}


def pick_key(raw: str, table: dict, default: str) -> str:
    raw = (raw or "").lower()
    for key, words in table.items():
        if any(w in raw for w in words):
            return key
    return default
