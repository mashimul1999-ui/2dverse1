"""
The asset intelligence: turns ANY words a script uses ("Roman senator", "a cracked clay pot", "the Pharaoh's
throne room", "লুঙ্গি", "a passport", "Mars rover") into something the engine can draw.

For every thing it asks, in this order:
  1. exact engine name                         "gladius"            -> gladius
  2. dictionary of synonyms (English + Bangla)  "sword of a legion"  -> gladius,  "চা" -> tea_glass, "senate" -> roman_forum
  3. close spelling / word overlap              "colloseum"          -> colosseum
  4. the asset memory (memory/assets.json)      things designed in earlier videos
  5. NEW DESIGN: the AI designer draws it as simple flat shapes (or the offline shape-maker does, from the
     object's type: paper, bottle, box, tool, food, plant, screen, vehicle ...). The design is saved to memory so
     it is reused free next time.

Characters work the same way: a role ("Roman senator", "village doctor", "Greek god of the sea", "cyborg cop")
becomes a ready-made preset plus look changes.
"""
from __future__ import annotations

import difflib
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog as C  # noqa: E402
from common import ROOT, load_json, log, save_json, slugify, warn  # noqa: E402

ASSET_FILE = ROOT / "memory" / "assets.json"

# ---------------------------------------------------------------------------
# Synonyms. Keys are words people write; values are engine names. Matching is by whole word(s), longest first.
# ---------------------------------------------------------------------------
SYN = {
    "set": {
        "home": "living_room", "house": "living_room", "drawing room": "living_room", "sitting room": "living_room", "lounge": "living_room",
        "family": "living_room", "dining": "living_room", "dinner table": "living_room", "ঘর": "living_room", "বাড়ি": "living_room", "বাসা": "living_room",
        "kitchen": "kitchen", "রান্নাঘর": "kitchen", "cook": "kitchen", "bedroom": "bedroom", "bed": "bedroom", "শোবার": "bedroom",
        "study": "study_night", "desk at night": "study_night", "late night": "study_night", "office": "office", "workplace": "office", "company": "office",
        "boss": "office", "meeting": "office", "অফিস": "office", "school": "classroom", "class": "classroom", "college": "classroom", "university": "classroom",
        "coaching": "classroom", "lecture": "classroom", "স্কুল": "classroom", "ক্লাস": "classroom", "shop": "shop", "store": "shop", "grocery": "shop",
        "dokan": "shop", "দোকান": "shop", "market": "bazaar", "bazaar": "bazaar", "bazar": "bazaar", "বাজার": "bazaar", "mall": "shop",
        "street": "street", "road": "street", "city": "street", "town": "street", "outside": "street", "রাস্তা": "street", "শহর": "street",
        "versailles": "versailles_hall", "hall of mirrors": "versailles_hall", "royal court": "versailles_hall", "florence": "renaissance_city",
        "venice": "renaissance_city", "renaissance city": "renaissance_city", "piazza": "renaissance_city", "church": "cathedral", "cathedral": "cathedral",
        "chapel": "cathedral", "গির্জা": "cathedral", "ottoman palace": "ottoman_palace", "topkapi": "ottoman_palace", "sultan's palace": "ottoman_palace",
        "steppe": "steppe", "grassland": "steppe", "mongolia": "steppe", "fort": "mughal_fort", "red fort": "mughal_fort", "lalbagh": "mughal_fort",
        "কেল্লা": "mughal_fort", "দুর্গ": "mughal_fort", "1920s": "city_1920s", "chicago": "city_1920s", "forbidden city": "chinese_court",
        "chinese palace": "chinese_court", "imperial court": "chinese_court", "war tent": "war_council", "war room": "war_council",
        "council of war": "war_council", "headquarters": "war_council", "generals' tent": "war_council", "battle": "battlefield", "war": "battlefield",
        "যুদ্ধক্ষেত্র": "battlefield", "যুদ্ধ": "battlefield", "রণক্ষেত্র": "battlefield",
        "dhaka": "street", "park": "park", "garden": "park", "পার্ক": "park", "village": "village", "গ্রাম": "village", "countryside": "village",
        "rural": "village", "restaurant": "restaurant", "cafe": "restaurant", "café": "restaurant", "hotel": "restaurant", "রেস্টুরেন্ট": "restaurant",
        "tea stall": "tea_stall", "tea shop": "tea_stall", "tong": "tea_stall", "চায়ের দোকান": "tea_stall", "hospital": "clinic", "clinic": "clinic",
        "doctor": "clinic", "হাসপাতাল": "clinic", "rooftop": "rooftop", "roof": "rooftop", "ছাদ": "rooftop", "wedding": "event_hall",
        "party": "event_hall", "birthday": "event_hall", "eid": "event_hall", "বিয়ে": "event_hall", "court": "courtroom", "judge": "courtroom",
        "lawyer": "courtroom", "আদালত": "courtroom", "library": "library", "লাইব্রেরি": "library", "lab": "lab", "laboratory": "lab",
        "science": "lab", "stage": "stage", "theatre": "stage", "theater": "stage", "concert": "stage", "comedy club": "stage", "talk show": "stage",
        "news": "news_studio", "studio": "news_studio", "tv": "news_studio", "stadium": "sports_field", "field": "sports_field", "cricket": "sports_field",
        "football": "sports_field", "river": "riverside", "নদী": "riverside", "boat": "riverside", "farm": "farm", "field crops": "farm", "খামার": "farm",
        "beach": "beach", "sea": "beach", "ocean": "beach", "সমুদ্র": "beach", "underwater": "underwater", "under the sea": "underwater",
        "forest": "forest", "woods": "forest", "বন": "forest", "jungle": "jungle", "rainforest": "jungle", "জঙ্গল": "jungle", "desert": "desert",
        "মরুভূমি": "desert", "snow": "snow_mountains", "mountain": "snow_mountains", "himalaya": "snow_mountains", "পাহাড়": "snow_mountains",
        "cave": "cave", "গুহা": "cave", "space": "space", "planet": "alien_planet", "mars": "alien_planet", "moon": "space", "galaxy": "space",
        "spaceship": "spaceship", "rocket": "spaceship", "station": "spaceship", "future": "future_city", "futuristic": "future_city",
        "cyberpunk": "cyber_street", "neon": "cyber_street", "rome": "roman_forum", "roman": "roman_forum", "forum": "roman_forum",
        "senate": "roman_forum", "colosseum": "colosseum", "arena": "colosseum", "gladiator": "colosseum", "greece": "ancient_greece",
        "athens": "ancient_greece", "sparta": "ancient_greece", "olympus": "olympus", "heaven": "olympus", "gods": "olympus",
        "egypt": "egypt_desert", "pyramid": "egypt_desert", "nile": "egypt_desert", "temple": "egypt_temple", "pharaoh": "egypt_temple",
        "china": "ancient_china", "japan": "ancient_china", "pagoda": "ancient_china", "camp": "army_camp", "tent": "army_camp",
        "battle": "battlefield", "war": "battlefield", "battlefield": "battlefield", "যুদ্ধ": "battlefield", "trench": "trenches",
        "throne": "throne_room", "king": "throne_room", "court of the king": "throne_room", "royal": "throne_room", "castle": "castle",
        "fort": "castle", "kingdom": "castle", "medieval": "medieval_village", "palace": "palace_hall", "mughal": "palace_hall",
        "nawab": "palace_hall", "রাজপ্রাসাদ": "palace_hall", "pirate": "pirate_ship", "ship": "pirate_ship", "deck": "pirate_ship",
        "wild west": "wild_west", "saloon": "wild_west", "cowboy": "wild_west", "dinosaur": "prehistoric", "prehistoric": "prehistoric",
        "stone age": "prehistoric", "volcano": "prehistoric",
    },
    "costume": {
        "panjabi": "panjabi", "punjabi": "panjabi", "পাঞ্জাবি": "panjabi", "kurta": "kurta", "pajama": "panjabi", "jubba": "panjabi", "thobe": "panjabi",
        "saree": "saree", "sari": "saree", "শাড়ি": "saree", "salwar": "salwar", "kameez": "salwar", "সালোয়ার": "salwar", "lungi": "lungi",
        "লুঙ্গি": "lungi", "gamchha": "lungi", "burqa": "abaya", "abaya": "abaya", "বোরকা": "abaya", "shirt": "shirt", "শার্ট": "shirt",
        "t-shirt": "tshirt", "tshirt": "tshirt", "tee": "tshirt", "polo": "polo", "hoodie": "hoodie", "sweater": "sweater", "jumper": "sweater",
        "suit": "suit", "tuxedo": "suit", "blazer": "blazer", "jacket": "blazer", "business": "business", "ceo": "business", "uniform": "uniform",
        "school uniform": "school_uniform", "student": "school_uniform", "dress": "dress", "frock": "dress", "gown": "ballgown", "apron": "apron",
        "coat": "coat", "overcoat": "coat", "vest": "vest", "jersey": "jersey", "sports": "jersey", "overalls": "overalls", "fatua": "fatua",
        "toga": "toga", "senator": "toga", "tunic": "tunic", "roman armor": "roman_armor", "roman armour": "roman_armor", "legionary": "roman_armor",
        "legion": "roman_armor", "centurion": "roman_armor", "lorica": "roman_armor", "greek armor": "greek_armor", "hoplite": "greek_armor",
        "spartan": "greek_armor", "chiton": "chiton", "himation": "himation", "pharaoh": "shendyt", "egyptian": "egyptian_dress", "caveman": "caveman",
        "fur": "caveman", "peasant": "peasant", "farmer": "lungi", "robe": "robe", "wizard": "wizard_robe", "monk": "monk_robe", "king": "royal_robe",
        "queen": "royal_robe", "royal": "royal_robe", "emperor": "royal_robe", "knight": "knight_armor", "armor": "knight_armor", "armour": "knight_armor",
        "chainmail": "chainmail", "samurai": "samurai_armor", "kimono": "kimono", "viking": "viking", "pirate": "pirate", "cowboy": "cowboy",
        "victorian": "victorian_suit", "ballgown": "ballgown", "sherwani": "sherwani", "groom": "sherwani", "jama": "jama", "mughal": "jama",
        "soldier": "military", "army": "military", "military": "military", "general": "general", "lab coat": "lab_coat", "scientist": "lab_coat",
        "doctor": "doctor", "nurse": "scrubs", "scrubs": "scrubs", "police": "police", "cop": "police", "firefighter": "firefighter",
        "chef": "chef", "cook": "chef", "astronaut": "astronaut", "spacesuit": "spacesuit", "cyber": "cyber", "cyborg": "cyber",
        "superhero": "superhero", "hero suit": "superhero", "ninja": "ninja", "robot": "robot_body", "fairy": "fairy",
    },
    "headwear": {
        "tupi": "tupi", "টুপি": "tupi", "prayer cap": "tupi", "taqiyah": "tupi", "kufi": "tupi", "skull cap": "tupi", "hijab": "hijab",
        "হিজাব": "hijab", "headscarf": "headscarf", "scarf on head": "headscarf", "orna": "headscarf", "ওড়না": "headscarf", "dupatta": "headscarf",
        "ghomta": "headscarf", "ঘোমটা": "headscarf", "veil": "headscarf", "cap": "cap", "baseball cap": "cap", "helmet": "army_helmet",
        "roman helmet": "roman_helmet", "galea": "roman_helmet", "greek helmet": "greek_helmet", "corinthian": "greek_helmet", "laurel": "laurel",
        "wreath": "laurel", "crown": "crown", "মুকুট": "crown", "tiara": "tiara", "nemes": "nemes", "pharaoh": "nemes", "turban": "turban",
        "পাগড়ি": "turban", "pagri": "turban", "fez": "fez", "knight helmet": "knight_helmet", "kabuto": "kabuto", "pirate hat": "pirate_hat",
        "tricorn": "pirate_hat", "cowboy hat": "cowboy_hat", "top hat": "top_hat", "bowler": "bowler", "wizard hat": "wizard_hat",
        "witch hat": "witch_hat", "chef hat": "chef_hat", "toque": "chef_hat", "beanie": "beanie", "hard hat": "hard_hat", "police cap": "police_cap",
        "military cap": "military_cap", "army helmet": "army_helmet", "space helmet": "astronaut_helmet", "visor": "space_visor", "halo": "halo",
        "horns": "horns", "headband": "headband", "hood": "hood", "graduation": "graduation_cap", "mortarboard": "graduation_cap", "bandana": "bandana",
        "santa": "santa_hat", "flower crown": "flower_crown",
    },
    "hold": {
        "phone": "phone", "mobile": "phone", "smartphone": "phone", "ফোন": "phone", "মোবাইল": "phone", "cup": "cup", "tea": "cup", "চা": "cup",
        "coffee": "mug", "mug": "mug", "pot": "pot", "handi": "handi", "book": "book", "বই": "book", "novel": "book", "box": "box", "parcel": "box",
        "package": "box", "sweets": "sweet_box", "mishti": "sweet_box", "মিষ্টি": "sweet_box", "gift": "gift", "present": "gift", "উপহার": "gift",
        "letter": "letter", "envelope": "letter", "চিঠি": "letter", "খাম": "letter", "newspaper": "newspaper", "পত্রিকা": "newspaper", "bag": "bag",
        "flowers": "flowers", "bouquet": "flowers", "ফুল": "flowers", "tray": "tray", "plate": "plate", "food": "plate", "rice": "plate", "ভাত": "plate",
        "pizza": "pizza", "umbrella": "umbrella", "ছাতা": "umbrella", "cane": "cane", "walking stick": "cane", "লাঠি": "cane", "pen": "pen", "কলম": "pen",
        "money": "money", "cash": "money", "taka": "money", "টাকা": "money", "notes": "money", "laptop": "laptop", "computer": "laptop",
        "microphone": "microphone", "mic": "microphone", "sign": "sign", "placard": "sign", "sword": "sword", "তলোয়ার": "sword", "gladius": "gladius",
        "spear": "spear", "বর্শা": "spear", "javelin": "pilum", "pilum": "pilum", "trident": "trident", "thunderbolt": "lightning",
        "lightning": "lightning", "staff": "staff", "wand": "wand", "bow": "bow", "arrow": "bow", "torch": "torch", "মশাল": "torch", "scroll": "scroll",
        "quill": "quill", "scepter": "scepter", "sceptre": "scepter", "lantern": "lantern", "হারিকেন": "lantern", "gun": "rifle", "rifle": "rifle",
        "musket": "rifle", "blaster": "ray_gun", "ray gun": "ray_gun", "laser": "ray_gun", "lightsaber": "energy_sword", "magnifying glass": "magnifier",
        "map": "map", "tablet": "tablet", "ipad": "tablet", "guitar": "guitar", "broom": "broom", "ঝাড়ু": "broom", "basket": "basket", "ঝুড়ি": "basket",
        "fishing rod": "fishing_rod", "hammer": "hammer", "pickaxe": "pickaxe", "axe": "axe", "কুড়াল": "axe", "club": "club", "banner": "banner",
        "standard": "banner", "flag": "flag", "পতাকা": "flag", "crystal": "crystal", "potion": "potion", "briefcase": "briefcase", "camera": "camera",
        "shield": "shield", "ঢাল": "shield", "roman shield": "shield_roman", "scutum": "shield_roman", "greek shield": "shield_greek",
        "hoplon": "shield_greek", "knight shield": "shield_knight", "round shield": "shield_round", "wallet": "wallet", "মানিব্যাগ": "wallet",
        "passport": "passport", "পাসপোর্ট": "passport", "document": "document", "deed": "document", "দলিল": "document", "contract": "document",
        "certificate": "document", "notice": "document", "receipt": "document", "রসিদ": "document", "file": "document", "visa": "passport",
    },
    "prop": {
        "table": "table", "টেবিল": "table", "chair": "chair", "চেয়ার": "chair", "stool": "stool", "sofa": "chair", "door": "door", "দরজা": "door",
        "tv": "tv", "television": "tv", "clock": "clock_wall", "ঘড়ি": "clock_wall", "calendar": "calendar_wall", "photo": "frame", "picture": "frame",
        "frame": "frame", "plant": "plant", "lamp": "lamp", "fan": "fan", "ফ্যান": "fan", "cake": "cake", "balloons": "balloons", "candle": "candle",
        "money": "money", "coins": "coins", "trophy": "trophy", "suitcase": "suitcase", "bottle": "bottle", "laptop": "laptop", "computer": "computer",
        "book": "books", "books": "books", "kettle": "kettle", "tea": "tea_glass", "rickshaw": "rickshaw", "রিকশা": "rickshaw", "scooter": "scooter",
        "bike": "bicycle", "bicycle": "bicycle", "car": "car", "গাড়ি": "car", "column": "column", "pillar": "column", "statue": "statue",
        "amphora": "amphora", "vase": "amphora", "jar": "amphora", "throne": "throne", "chariot": "chariot", "treasure": "treasure_chest",
        "chest": "treasure_chest", "cannon": "cannon", "barrel": "barrel", "anchor": "anchor", "boat": "boat", "নৌকা": "boat", "ship": "sailboat",
        "longship": "longship", "fire": "campfire", "campfire": "campfire", "tent": "tent", "cart": "cart", "well": "well", "hay": "haystack",
        "fence": "fence", "signpost": "signpost", "cactus": "cactus", "palm": "palm", "tree": "tree", "গাছ": "tree", "bush": "bush", "rock": "rock",
        "stone": "rock", "crystal": "crystal", "cauldron": "cauldron", "potion": "potion", "spellbook": "magic_book", "globe": "globe",
        "telescope": "telescope", "hourglass": "hourglass", "lantern": "lantern", "torch": "torch_wall", "banner": "banner_standard",
        "standard": "banner_standard", "spqr": "banner_standard", "flag": "flag", "hologram": "hologram", "drone": "drone", "flying car": "flying_car",
        "rocket": "rocket", "ufo": "ufo", "podium": "podium", "microphone": "microphone_stand", "easel": "easel", "obelisk": "obelisk",
        "pyramid": "pyramid_small", "scroll": "scroll", "map": "map_table", "weapons": "sword_rack", "swords": "sword_rack", "gift": "gift",
        "flowers": "flowers", "sweets": "sweet_box", "food": "plate_food", "pizza": "pizza", "newspaper": "newspaper", "letter": "letter",
        "phone": "phone", "umbrella": "umbrella", "box": "box", "boxes": "boxes", "bag": "bag", "pot": "pot", "cup": "cup", "mug": "mug",
    },
    "animal": {
        "cat": "cat", "বিড়াল": "cat", "kitten": "kitten", "dog": "dog", "কুকুর": "dog", "puppy": "puppy", "wolf": "wolf", "fox": "fox",
        "শিয়াল": "fox", "lion": "lion", "সিংহ": "lion", "tiger": "tiger", "বাঘ": "tiger", "leopard": "leopard", "cheetah": "leopard",
        "bear": "bear", "ভালুক": "bear", "panda": "panda", "horse": "horse", "ঘোড়া": "horse", "pony": "horse", "zebra": "zebra",
        "unicorn": "unicorn", "donkey": "donkey", "গাধা": "donkey", "cow": "cow", "গরু": "cow", "bull": "cow", "ox": "cow", "buffalo": "cow",
        "goat": "goat", "ছাগল": "goat", "sheep": "sheep", "ভেড়া": "sheep", "pig": "pig", "deer": "deer", "হরিণ": "deer", "camel": "camel",
        "উট": "camel", "elephant": "elephant", "হাতি": "elephant", "giraffe": "giraffe", "rabbit": "rabbit", "খরগোশ": "rabbit", "hare": "rabbit",
        "mouse": "mouse", "rat": "mouse", "ইঁদুর": "mouse", "monkey": "monkey", "বানর": "monkey", "ape": "monkey", "crocodile": "crocodile",
        "কুমির": "crocodile", "turtle": "turtle", "tortoise": "turtle", "কচ্ছপ": "turtle", "dragon": "dragon", "dinosaur": "dinosaur",
        "t-rex": "trex", "trex": "trex", "parrot": "parrot", "টিয়া": "parrot", "owl": "owl", "পেঁচা": "owl", "crow": "crow", "কাক": "crow",
        "raven": "crow", "eagle": "eagle", "ঈগল": "eagle", "hawk": "eagle", "chicken": "chicken", "মুরগি": "chicken", "hen": "chicken",
        "rooster": "rooster", "duck": "duck", "হাঁস": "duck", "pigeon": "pigeon", "dove": "pigeon", "penguin": "penguin", "fish": "fish",
        "মাছ": "fish", "shark": "shark", "whale": "whale", "snake": "snake", "সাপ": "snake", "cobra": "snake", "butterfly": "butterfly",
        "প্রজাপতি": "butterfly", "bee": "bee", "মৌমাছি": "bee",
    },
    "action": {
        "speaks": "talk", "says": "talk", "talking": "talk", "explains": "explain", "teaching": "explain", "calls": "phone", "on the phone": "phone",
        "texting": "phone_look", "scrolling": "phone_look", "looks at phone": "phone_look", "holds": "hold", "carrying": "hold", "gives": "give",
        "hands over": "give", "offers": "give", "points": "point", "waves": "wave", "thinks": "think", "wonders": "think", "shrugs": "shrug",
        "facepalm": "facepalm", "celebrates": "celebrate", "cheers": "cheer", "drinks": "drink", "sips": "drink", "crosses arms": "cross_arms",
        "arms crossed": "cross_arms", "writes": "write", "signs": "write", "types": "type", "reads": "read", "cries": "cry", "weeps": "cry",
        "cooks": "cook", "serves": "serve", "claps": "clap", "surrenders": "hands_up", "sleeps": "sleep", "nods": "nod", "shakes head": "shake",
        "walks": "walk", "runs": "run", "marches": "march", "attacks": "attack", "fights": "attack", "strikes": "attack", "blocks": "block",
        "salutes": "salute", "bows": "bow", "presents": "present", "shows": "present", "casts": "cast", "throws": "throw", "digs": "dig",
        "eats": "eat", "dances": "dance", "lifts": "lift", "greets": "greet", "salam": "greet", "flies": "fly", "raises sword": "sword_raise",
        "prays": "pray", "pulls": "pull", "pushes": "push", "fishes": "fish", "hides": "scared_hide", "jumps": "jump", "brags": "explain",
        "boasts": "explain", "shouts": "explain", "argues": "explain", "whispers": "talk", "listens": "idle", "waits": "idle", "stands": "idle",
    },
    "expression": {
        "smiling": "smile", "grinning": "happy", "joyful": "happy", "glad": "happy", "laughing": "laugh", "thrilled": "excited", "proud": "proud",
        "arrogant": "smug", "boastful": "smug", "smug": "smug", "unhappy": "sad", "upset": "sad", "heartbroken": "crying", "tearful": "crying",
        "anxious": "worried", "worried": "worried", "nervous": "nervous", "afraid": "scared", "terrified": "scared", "surprised": "surprised",
        "amazed": "surprised", "shocked": "shocked", "stunned": "shocked", "furious": "angry", "mad": "angry", "irritated": "annoyed",
        "thoughtful": "thinking", "puzzled": "confused", "ashamed": "embarrassed", "shy": "embarrassed", "exhausted": "tired", "sleepy": "tired",
        "serious": "determined", "focused": "determined", "peaceful": "calm", "relaxed": "calm", "grossed out": "disgusted", "asleep": "sleeping",
        "in love": "love", "loving": "love", "neutral": "neutral",
    },
}
# roles -> ready-made presets (people the script mentions)
ROLE = {
    "louis xiv": "french_king", "sun king": "french_king", "french king": "french_king", "courtier": "french_courtier", "noblewoman": "french_lady",
    "cardinal": "cardinal", "richelieu": "cardinal", "pope": "pope", "napoleon": "napoleon_general", "bonaparte": "napoleon_general",
    "redcoat": "british_redcoat", "british soldier": "british_redcoat", "robert clive": "east_india_officer", "clive": "east_india_officer",
    "east india": "east_india_officer", "siraj": "nawab", "mir jafar": "nawab", "mughal soldier": "mughal_soldier", "rajput": "rajput_warrior",
    "mandarin": "chinese_minister", "chinese minister": "chinese_minister", "sun tzu": "chinese_general", "chinese general": "chinese_general",
    "chinese soldier": "chinese_soldier", "sultan": "ottoman_sultan", "suleiman": "ottoman_sultan", "janissary": "janissary", "genghis": "mongol_khan",
    "khan": "mongol_khan", "mongol": "mongol_warrior", "xerxes": "persian_king", "darius": "persian_king", "persian king": "persian_king",
    "immortal": "persian_immortal", "medici": "renaissance_noble", "machiavelli": "renaissance_noble", "borgia": "renaissance_noble",
    "michelangelo": "renaissance_noble", "galileo": "renaissance_noble", "henry viii": "tudor_king", "queen elizabeth": "tudor_queen",
    "elizabeth i": "tudor_queen", "tsar": "tsar", "czar": "tsar", "ivan": "tsar", "gangster": "gangster_1920s", "con man": "con_man",
    "conman": "con_man", "swindler": "con_man", "lustig": "con_man", "fraudster": "con_man", "gandhi": "gandhi_like", "সম্রাট নেপোলিয়ন": "napoleon_general",
    "নবাব": "nawab", "সুলতান": "ottoman_sultan", "চেঙ্গিস": "mongol_khan", "সৈনিক": "ww2_soldier", "সেনাপতি": "army_general",
    "roman soldier": "roman_soldier", "legionary": "roman_soldier", "legion": "roman_soldier", "centurion": "roman_centurion", "general": "army_general",
    "senator": "roman_senator", "roman emperor": "roman_emperor", "caesar": "roman_emperor", "emperor": "roman_emperor", "citizen": "roman_citizen",
    "plebeian": "roman_citizen", "gladiator": "gladiator", "philosopher": "greek_philosopher", "socrates": "greek_philosopher", "plato": "greek_philosopher",
    "hoplite": "greek_hoplite", "spartan": "spartan", "zeus": "greek_god", "poseidon": "greek_god", "god": "greek_god", "athena": "greek_goddess",
    "goddess": "greek_goddess", "pharaoh": "egyptian_pharaoh", "cleopatra": "egyptian_queen", "priest": "egyptian_priest", "pyramid worker": "egyptian_worker",
    "samurai": "samurai", "ninja": "ninja", "king": "medieval_king", "queen": "medieval_queen", "knight": "knight", "peasant": "peasant", "monk": "monk",
    "viking": "viking", "pirate captain": "pirate_captain", "captain": "pirate_captain", "pirate": "pirate", "cowboy": "cowboy", "sheriff": "sheriff",
    "gentleman": "victorian_gentleman", "lady": "victorian_lady", "explorer": "explorer", "soldier": "ww2_soldier", "freedom fighter": "freedom_fighter",
    "muktijoddha": "freedom_fighter", "মুক্তিযোদ্ধা": "freedom_fighter", "astronaut": "astronaut", "pilot": "space_pilot", "cyborg": "cyborg", "robot": "robot",
    "alien": "alien", "ghost": "ghost", "zombie": "zombie", "superhero": "superhero", "villain": "villain", "wizard": "wizard", "witch": "witch",
    "fairy": "fairy", "angel": "angel_like", "elf": "elf", "dwarf": "dwarf", "santa": "santa_like", "mughal emperor": "mughal_emperor", "akbar": "mughal_emperor",
    "empress": "mughal_empress", "nawab": "nawab", "sepoy": "sepoy_1857", "caveman": "caveman", "cavewoman": "cavewoman", "office": "office_worker",
    "employee": "office_worker", "clerk": "office_worker", "businessman": "businessman", "boss": "businessman", "ceo": "businessman",
    "businesswoman": "businesswoman", "student": "student_boy", "schoolboy": "student_boy", "schoolgirl": "student_girl", "boy": "little_boy",
    "girl": "little_girl", "grandmother": "grandmother", "grandma": "grandmother", "দাদি": "grandmother", "নানি": "grandmother",
    "grandfather": "grandfather", "grandpa": "grandfather", "দাদা": "grandfather", "নানা": "grandfather", "teacher": "teacher", "স্যার": "teacher",
    "doctor": "doctor", "ডাক্তার": "doctor", "nurse": "nurse", "scientist": "scientist", "chef": "chef", "cook": "chef", "waiter": "waiter",
    "police": "police_officer", "cop": "police_officer", "firefighter": "firefighter", "builder": "builder", "worker": "builder", "farmer": "farmer",
    "কৃষক": "farmer", "anchor": "news_anchor", "reporter": "news_anchor", "vlogger": "vlogger", "youtuber": "vlogger", "athlete": "athlete",
    "rider": "delivery_rider", "warrior": "knight", "commander": "army_general", "guard": "knight", "slave": "egyptian_worker", "detective": "detective", "rickshaw": "rickshaw_puller", "villager": "bengali_village_man",
}
# modern objects never stand in for old ones ("Roman wax tablet" is not an iPad)
MODERN_ONLY = {"phone", "laptop", "tablet", "camera", "computer", "tv", "ray_gun", "car", "scooter", "drone", "microphone", "briefcase", "rifle"}
OLD_ERAS = {"prehistoric", "ancient_egypt", "ancient_greece", "ancient_rome", "ancient_china", "ancient_india", "medieval", "viking",
            "islamic_golden_age", "mughal", "samurai_japan", "mythology_greek", "mythology_norse", "fantasy"}
GENERIC_NAMES = {"hero", "friend", "man", "woman", "boy", "girl", "person", "character", "narrator", "someone", "people", "guy", "lady",
                 "protagonist", "villain", "c1", "c2", "c3", "c4", "speaker", "voice"}


def norm(s) -> str:
    s = str(s or "").strip().lower()
    s = re.sub(r"[_\-]+", " ", s)
    return re.sub(r"\s+", " ", re.sub(r"[^\w\sঀ-৿]", " ", s)).strip()


def options(cat: str) -> list[str]:
    return {"set": C.SETS, "costume": C.COSTUMES + ["blazer", "fatua"], "headwear": [h for h in C.HEADWEAR if h != "none"] + ["tupi", "hijab", "headscarf"],
            "hold": [h for h in C.HOLD if h] + [h for h in C.HOLD2 if h] + ["wallet", "passport", "document"], "prop": C.PROPS,
            "animal": C.ANIMALS, "action": C.ACTIONS, "expression": C.EXPRESSIONS, "preset": list(C.PRESETS)}[cat]


# ---------------------------------------------------------------------------
# Offline shape-maker: a decent drawing for an unknown object from its TYPE
# ---------------------------------------------------------------------------
def _c(text: str, default: str) -> str:
    for word, hexc in (("gold", "#d9aa45"), ("silver", "#b6bcc2"), ("red", "#c0402e"), ("blue", "#3f6fbf"), ("green", "#3f8f5a"), ("black", "#2b2b30"),
                       ("white", "#f2efe8"), ("brown", "#8a5a32"), ("wood", "#8a5a32"), ("clay", "#c0703a"), ("yellow", "#e2b23c"), ("pink", "#e07aa8"),
                       ("purple", "#6a4f9f"), ("orange", "#e0782b"), ("glass", "#9fd0ef"), ("stone", "#9a9086"), ("iron", "#6f777e"), ("bronze", "#c4913f")):
        if word in text:
            return hexc
    return default


SHAPE_TYPES = [
    (("wreath", "garland", "laurel", "medal", "badge", "মালা"), "wreath"),
    (("document", "paper", "deed", "notice", "receipt", "certificate", "contract", "letter", "form", "ticket", "report", "will", "bill",
      "list", "note", "menu", "invoice", "resume", "cv", "exam", "result", "diploma", "newspaper", "poster", "sign",
      "দলিল", "নোটিশ", "রসিদ", "কাগজ", "চিঠি"), "paper"),
    (("passport", "visa", "id card", "card", "license", "licence", "ভিসা", "পাসপোর্ট"), "card"),
    (("wallet", "purse", "মানিব্যাগ"), "wallet"),
    (("bottle", "jar", "flask", "vial", "medicine", "ওষুধ"), "bottle"),
    (("box", "crate", "chest", "package", "parcel", "carton", "বাক্স"), "box"),
    (("sword", "knife", "dagger", "blade", "stick", "rod", "staff", "pole", "spear", "pen", "brush", "key", "tool", "wrench", "spoon"), "stick"),
    (("ball", "orb", "egg", "fruit", "apple", "orange", "mango", "coin", "planet", "globe", "আম", "ডিম", "বল"), "round"),
    (("phone", "tablet", "screen", "monitor", "tv", "device", "remote", "calculator"), "screen"),
    (("plate", "food", "dish", "biryani", "rice", "cake", "bread", "meal", "খাবার", "বিরিয়ানি", "পিঠা"), "food"),
    (("plant", "tree", "flower", "bush", "leaf", "grass", "crop", "গাছ", "ফুল"), "plant"),
    (("car", "truck", "bus", "van", "cart", "wagon", "vehicle", "rover", "train", "bike", "বাস", "ট্রাক"), "vehicle"),
    (("bag", "sack", "backpack", "pouch", "ব্যাগ"), "bag"),
    (("house", "hut", "building", "tower", "shop", "temple", "statue", "monument", "gate"), "building"),
    (("hat", "helmet", "cap", "crown", "headband", "veil"), "hat"),
]


def shape_type(name: str) -> str:
    t = norm(name)
    for words, kind in SHAPE_TYPES:
        if any(re.search(rf"(^|\s){re.escape(w)}", t) for w in words):
            return kind
    return "generic"


def offline_design(name: str, cat: str, label: str = "") -> dict:
    """Simple flat drawing (100x100 box, bottom centre on the floor / in the hand) for an unknown thing."""
    t = norm(name)
    kind = "headwear" if cat == "headwear" else ("hold" if cat == "hold" else "prop")
    st = "hat" if cat == "headwear" else shape_type(name)
    col = _c(t, {"paper": "#fbf7ee", "card": "#2f6f5a", "wallet": "#6d4631", "bottle": "#7fb8d8", "box": "#c9a06a", "stick": "#8a5a32",
                 "round": "#e0782b", "screen": "#2b2b30", "food": "#f2efe8", "plant": "#3f8f5a", "vehicle": "#c0402e", "bag": "#8a5a32",
                 "building": "#d7ccb8", "hat": "#3f6fbf"}.get(st, "#c9a06a"))
    dark = "#2a2421"
    S: list[dict] = []
    size = 70
    lab = (label or name).strip()[:18]
    if st == "paper":
        S = [{"t": "rect", "x": 18, "y": 6, "w": 64, "h": 90, "r": 3, "fill": "#fbf7ee", "stroke": "#cfc6b4", "sw": 2},
             {"t": "text", "x": 50, "y": 26, "text": lab, "size": 9, "fill": "#b8302a"},
             {"t": "line", "x1": 28, "y1": 40, "x2": 72, "y2": 40, "width": 3, "color": "#cfc6b4"}, {"t": "line", "x1": 28, "y1": 52, "x2": 72, "y2": 52, "width": 3, "color": "#cfc6b4"},
             {"t": "line", "x1": 28, "y1": 64, "x2": 60, "y2": 64, "width": 3, "color": "#cfc6b4"}, {"t": "circle", "cx": 66, "cy": 80, "r": 8, "fill": "none", "stroke": "#b8302a", "sw": 2}]
        size = 80
    elif st == "wreath":
        leaves = []
        import math
        for i in range(14):
            a = math.pi * (0.15 + i * 0.12)
            leaves.append({"t": "ellipse", "cx": round(50 + math.cos(a) * 30, 1), "cy": round(60 - math.sin(a) * 30, 1), "rx": 9, "ry": 5,
                           "fill": "#d9aa45" if "gold" in t or "laurel" in t or "medal" in t else "#3f8f5a"})
        S = leaves + [{"t": "circle", "cx": 50, "cy": 86, "r": 6, "fill": "#b8302a"}]
        size = 60
    elif st == "card":
        S = [{"t": "rect", "x": 20, "y": 20, "w": 60, "h": 78, "r": 5, "fill": col}, {"t": "circle", "cx": 50, "cy": 50, "r": 12, "fill": "none", "stroke": "#d9aa45", "sw": 3},
             {"t": "text", "x": 50, "y": 84, "text": lab, "size": 8, "fill": "#d9aa45"}]
        size = 60
    elif st == "wallet":
        S = [{"t": "rect", "x": 10, "y": 40, "w": 80, "h": 56, "r": 8, "fill": col}, {"t": "rect", "x": 10, "y": 40, "w": 80, "h": 16, "r": 6, "fill": "#5a3a22"},
             {"t": "rect", "x": 60, "y": 62, "w": 30, "h": 18, "r": 4, "fill": "#5a3a22"}, {"t": "circle", "cx": 70, "cy": 71, "r": 3, "fill": "#d9aa45"}]
        size = 50
    elif st == "bottle":
        S = [{"t": "rect", "x": 40, "y": 6, "w": 20, "h": 10, "r": 2, "fill": "#5a3a22"}, {"t": "rect", "x": 43, "y": 14, "w": 14, "h": 16, "fill": col},
             {"t": "rect", "x": 28, "y": 28, "w": 44, "h": 70, "r": 10, "fill": col}, {"t": "rect", "x": 32, "y": 50, "w": 36, "h": 24, "r": 3, "fill": "#fbf7ee"}]
    elif st == "box":
        S = [{"t": "rect", "x": 10, "y": 30, "w": 80, "h": 68, "r": 4, "fill": col}, {"t": "rect", "x": 6, "y": 24, "w": 88, "h": 16, "r": 4, "fill": "#a8835a"},
             {"t": "line", "x1": 50, "y1": 24, "x2": 50, "y2": 98, "width": 6, "color": "#a8835a"}]
    elif st == "stick":
        S = [{"t": "rect", "x": 46, "y": 4, "w": 8, "h": 94, "r": 3, "fill": col}, {"t": "rect", "x": 38, "y": 60, "w": 24, "h": 8, "r": 2, "fill": dark}]
        size = 110
    elif st == "round":
        S = [{"t": "circle", "cx": 50, "cy": 62, "r": 36, "fill": col}, {"t": "circle", "cx": 38, "cy": 48, "r": 10, "fill": "#ffffff", "opacity": 0.35}]
        size = 50
    elif st == "screen":
        S = [{"t": "rect", "x": 24, "y": 8, "w": 52, "h": 90, "r": 8, "fill": "#2b2b30"}, {"t": "rect", "x": 29, "y": 16, "w": 42, "h": 72, "r": 3, "fill": "#7fd0e6"}]
        size = 60
    elif st == "food":
        S = [{"t": "ellipse", "cx": 50, "cy": 88, "rx": 46, "ry": 10, "fill": "#f2efe8", "stroke": "#cfc6b4", "sw": 2},
             {"t": "ellipse", "cx": 50, "cy": 78, "rx": 32, "ry": 14, "fill": _c(t, "#e2a43a")}, {"t": "circle", "cx": 40, "cy": 72, "r": 6, "fill": "#c0402e"},
             {"t": "circle", "cx": 60, "cy": 74, "r": 5, "fill": "#3f8f5a"}]
        size = 50
    elif st == "plant":
        S = [{"t": "rect", "x": 34, "y": 70, "w": 32, "h": 28, "r": 4, "fill": "#c0703a"}, {"t": "ellipse", "cx": 50, "cy": 46, "rx": 26, "ry": 30, "fill": col},
             {"t": "ellipse", "cx": 34, "cy": 58, "rx": 14, "ry": 18, "fill": "#2f7a4a"}, {"t": "ellipse", "cx": 66, "cy": 58, "rx": 14, "ry": 18, "fill": "#2f7a4a"}]
        size = 120
    elif st == "vehicle":
        S = [{"t": "rect", "x": 4, "y": 46, "w": 92, "h": 34, "r": 10, "fill": col}, {"t": "rect", "x": 24, "y": 26, "w": 50, "h": 26, "r": 8, "fill": col},
             {"t": "rect", "x": 30, "y": 30, "w": 18, "h": 16, "r": 3, "fill": "#9fd0ef"}, {"t": "rect", "x": 52, "y": 30, "w": 18, "h": 16, "r": 3, "fill": "#9fd0ef"},
             {"t": "circle", "cx": 24, "cy": 84, "r": 12, "fill": dark}, {"t": "circle", "cx": 76, "cy": 84, "r": 12, "fill": dark}]
        size = 260
    elif st == "bag":
        S = [{"t": "path", "d": "M30,40 Q30,16 50,16 Q70,16 70,40", "fill": "none", "stroke": "#5a3a22", "sw": 5},
             {"t": "rect", "x": 18, "y": 38, "w": 64, "h": 60, "r": 10, "fill": col}]
        size = 60
    elif st == "building":
        S = [{"t": "rect", "x": 14, "y": 30, "w": 72, "h": 68, "fill": col}, {"t": "poly", "points": [[8, 32], [50, 4], [92, 32]], "fill": "#a7342b"},
             {"t": "rect", "x": 42, "y": 64, "w": 16, "h": 34, "fill": "#6d4631"}, {"t": "rect", "x": 22, "y": 44, "w": 14, "h": 12, "fill": "#9fd0ef"},
             {"t": "rect", "x": 64, "y": 44, "w": 14, "h": 12, "fill": "#9fd0ef"}]
        size = 300
    elif st == "hat":
        S = [{"t": "path", "d": "M14,80 Q14,30 50,30 Q86,30 86,80 Z", "fill": col}, {"t": "rect", "x": 8, "y": 74, "w": 84, "h": 10, "r": 4, "fill": "#2a2421", "opacity": 0.4}]
    else:  # a labelled object card - always readable
        S = [{"t": "rect", "x": 8, "y": 34, "w": 84, "h": 64, "r": 10, "fill": col, "stroke": dark, "sw": 2},
             {"t": "text", "x": 50, "y": 72, "text": lab, "size": 11, "fill": dark}]
    return {"kind": kind, "name": name, "size": size, "shapes": S, "by": "offline", "type": st}


DESIGN_SYSTEM = """You are a flat-vector illustrator for a 2D cartoon engine (style: flat colours, no outlines or thin dark outlines,
simple rounded shapes, warm muted palette, like modern explainer videos). Design each requested object as a SMALL list of shapes inside a
100 x 100 box (x to the right, y DOWN). The bottom centre (50,100) is where the object stands on the floor or is held.
Shapes: {"t":"rect","x":..,"y":..,"w":..,"h":..,"r":corner,"fill":"#hex"} | {"t":"circle","cx":..,"cy":..,"r":..,"fill":..} |
{"t":"ellipse","cx":..,"cy":..,"rx":..,"ry":..,"fill":..} | {"t":"poly","points":[[x,y],...],"fill":..} |
{"t":"line","x1":..,"y1":..,"x2":..,"y2":..,"width":..,"color":..} | {"t":"text","x":..,"y":..,"text":"short","size":..,"fill":..} |
{"t":"path","d":"M.. Q.. L.. Z","fill":..}. Optional "stroke" and "sw" on any shape. 4-16 shapes per object. Use the object's real era-
accurate look and colours. "size" = its real height in world units (a person is 430, a cup 40, a door 300, a car 260, a house 600).
For "costume" items return instead: {"base": closest of [CLOTHES], "main":"#hex","trim":"#hex","pants":"#hex","sleeves":"long|short|none|wide",
"legs":"pants|robe|gown|skirt|bare|lungi|wide","hem":"hip|thigh|knee|ankle","pattern":"none|stripes|checks|dots","details":[shapes on a 100x100 torso box]}.
For "headwear": shapes in a 100x100 box where the head fills x 8..92, y 30..100 (draw only the hat/helmet/veil around it)."""


class Resolver:
    def __init__(self, era: str = "modern", writer=None, lang: str = "English"):
        self.era = era
        self.writer = writer
        self.lang = lang
        self.mem = load_json(ASSET_FILE, {}) or {}
        self.mem.setdefault("_help", "Objects, clothes and hats the studio designed itself. Each one is reused in later videos. "
                                     "Delete an entry to have it designed again.")
        self.mem.setdefault("assets", {})
        self.used: dict[str, dict] = {}
        self.pending: dict[str, tuple[str, str]] = {}
        self.log: list[str] = []
        self._syn = {cat: sorted(d.items(), key=lambda kv: -len(kv[0])) for cat, d in SYN.items()}

    # -- matching -------------------------------------------------------------
    def match(self, cat: str, text, default: str = "") -> str:
        """Best engine name for `text` in a category, or '' (or default)."""
        if text is None or text == "":
            return default
        raw = str(text)
        n = norm(raw)
        opts = options(cat)
        key = n.replace(" ", "_")
        if key in opts:
            return key
        sing = " ".join(w[:-3] + "y" if w.endswith("ies") and len(w) > 4 else (w[:-1] if w.endswith("s") and not w.endswith("ss") and len(w) > 3 else w) for w in n.split())
        if sing != n:
            n = f"{n} | {sing}"
        if cat in SYN:
            padded = f" {n} "
            for word, val in self._syn[cat]:
                if f" {norm(word)} " in padded and val in opts + ["wallet", "passport", "document", "hijab", "headscarf", "tupi", "blazer", "fatua"]:
                    return val
        if cat == "preset":
            padded = f" {n} "
            for word, val in sorted(ROLE.items(), key=lambda kv: -len(kv[0])):
                if f" {norm(word)} " in padded:
                    return self.era_equivalent(val, raw)
        close = difflib.get_close_matches(key, opts, n=1, cutoff=0.82)
        if close:
            return close[0]
        # word overlap with the names (e.g. "small wooden table" -> table)
        words = set(n.split())
        for o in sorted(opts, key=len, reverse=True):
            if set(o.split("_")) <= words:
                return o
        slug = slugify(raw, 32).replace("-", "_")
        if cat in ("hold", "prop", "headwear", "costume") and slug in self.mem["assets"]:
            self.used[slug] = self.mem["assets"][slug]
            return slug
        return default

    def thing(self, cat: str, text, label: str = "") -> str:
        """Like match(), but anything unknown is DESIGNED (AI or offline) instead of dropped."""
        if not text:
            return ""
        got = self.match(cat, text)
        if got and not (got in MODERN_ONLY and self.era in OLD_ERAS and norm(text).replace(" ", "_") != got):
            return got
        if cat not in ("hold", "prop", "headwear", "costume"):
            return ""
        slug = slugify(str(text), 32).replace("-", "_") or "thing"
        if slug in self.pending or slug in self.used:  # already asked for (keep the first, richer description)
            return slug
        if slug in self.mem["assets"]:
            self.used[slug] = self.mem["assets"][slug]
            return slug
        self.pending[slug] = (cat, str(text), label)
        return slug

    def era_equivalent(self, preset: str, text: str) -> str:
        """'general' in ancient Rome is a centurion, not a WW2 general; 'king' in Egypt is a pharaoh."""
        try:
            from director import detect_era
            era = detect_era(text)
        except Exception:
            era = "modern"
        era = era if era != "modern" else self.era
        pres = (C.ERAS.get(era) or {}).get("presets") or []
        if not pres or preset in pres or era in ("modern", "near_future"):
            return preset
        groups = [("soldier general warrior sepoy hoplite legion captain army guard fighter", ("soldier", "centurion", "hoplite", "spartan", "samurai", "knight", "viking", "sepoy",
                                                                                            "ww2", "freedom", "gladiator", "redcoat", "janissary", "immortal", "warrior")),
                  ("king emperor ruler pharaoh queen empress nawab lord sultan khan tsar", ("emperor", "king", "pharaoh", "queen", "empress", "nawab", "sultan", "khan", "tsar", "god")),
                  ("citizen villager worker peasant farmer people", ("citizen", "peasant", "worker", "village", "farmer", "monk"))]
        if re.search(r"general|commander|captain|chief", norm(text)):
            groups.insert(0, ("general commander captain chief", ("centurion", "general", "pirate_captain", "samurai", "knight", "emperor")))
        for words, keys in groups:
            if any(w in preset or w in norm(text).split() for w in words.split()):
                hit = next((p for k in keys for p in pres if k in p), None)
                if hit:
                    return hit
        return preset

    # -- designing new things -------------------------------------------------
    def design_pending(self) -> list[str]:
        """Design every unknown thing in ONE AI call (offline shapes if the AI is unavailable). Returns notes."""
        if not self.pending:
            return []
        items = list(self.pending.items())[:16]
        notes = []
        designed: dict[str, dict] = {}
        if self.writer is not None and getattr(self.writer, "available", []):
            req = [{"id": slug, "type": cat if cat != "hold" else "handheld object", "what": text, "label_text": lab}
                   for slug, (cat, text, lab) in items]
            user = (f"Era / setting: {self.era}. Design these {len(req)} items. Return {{\"items\": {{\"<id>\": <design>}}}}. "
                    "For costumes use the costume format; for everything else {\"size\": n, \"shapes\": [...]}. If label_text is given, "
                    "write it on the object with a text shape.\n" + json.dumps(req, ensure_ascii=False))
            sys_p = DESIGN_SYSTEM.replace("[CLOTHES]", ", ".join(C.COSTUMES))
            try:
                out = self.writer.ask(sys_p, user, schema=True, max_out=8000, quick=True,
                                      validate=lambda o: True if isinstance(o, dict) and o.get("items") else "return {\"items\": {...}}")
                got = (out or {}).get("items") if isinstance(out, dict) else None
                if isinstance(got, list):
                    got = {d.get("id"): d for d in got if isinstance(d, dict)}
                for slug, d in (got or {}).items():
                    if slug in self.pending and isinstance(d, dict) and self._valid(d, self.pending[slug][0]):
                        designed[slug] = d
            except Exception as e:  # never let the designer break a run
                warn(f"AI designer failed ({e}); using the offline shape-maker")
        for slug, (cat, text, lab) in items:
            d = designed.get(slug)
            if d:
                d = dict(d, kind="hold" if cat == "hold" else cat, name=text, by="ai")
                notes.append(f"Designed a new {cat}: {text}")
            else:
                if cat == "costume":
                    d = {"kind": "costume", "name": text, "base": self.match("costume", text) or "shirt", "by": "offline"}
                else:
                    d = offline_design(text, cat, lab)
                notes.append(f"Made a simple {d.get('type', cat)} drawing for: {text}")
            d["created"] = time.strftime("%Y-%m-%d")
            self.mem["assets"][slug] = d
            self.used[slug] = d
        self.pending.clear()
        try:
            save_json(ASSET_FILE, self.mem)
        except OSError:
            pass
        for n in notes:
            log("   " + n)
        self.log += notes
        return notes

    @staticmethod
    def _valid(d: dict, cat: str) -> bool:
        if cat == "costume":
            return isinstance(d.get("base") or d.get("main"), str)
        sh = d.get("shapes")
        return isinstance(sh, list) and 2 <= len(sh) <= 40 and all(isinstance(x, dict) for x in sh)

    def assets_for_engine(self) -> dict:
        return {k: {kk: vv for kk, vv in v.items() if kk not in ("created", "by", "name")} for k, v in self.used.items()}
