"""
SCENE INTELLIGENCE (v5): reads what is said and shown in every beat and makes the picture match it.

  * ITEMS  - ~200 things the engine can draw (flat/library.js + props.js), with the words people use for them in English
             and Bangla, and where each one belongs (floor, table, wall, hand). "Leo cracked the heavy steel safe" puts a
             safe next to Leo; "she held the old envelope" puts an envelope in her hand.
  * PLACES - recipes for real places: which background, what dressing, and which EXTRAS (unnamed people) live there and what
             they do: a bazar has sellers beside their stalls, shoppers browsing and people walking through; a cult hall has
             robed followers kneeling in rows; a bank has tellers and a queue; a station has travellers with luggage ...
  * stage() - runs over the whole plan: picks the right place for narration beats that describe somewhere else
             ("they staged healings in public squares" is a square with a crowd, not the office again), adds extras, puts every
             object that is mentioned into the scene, brings in cast members who are named in the line, and keeps big
             objects in their place for the following beats (continuity).
"""
from __future__ import annotations

import re

# ----------------------------------------------------------------------------------------------------------------------
# ITEMS: kind | where | regex (English, word boundaries added) | Bangla words (substring)
# where: floor (stands on the floor), table (small, on a table/counter), wall (hangs on the wall), hand (carried),
#        front (in front of the people)
# ----------------------------------------------------------------------------------------------------------------------
_T = r"""
safe|floor|(the|a|an|steel|heavy|iron|old|locked|open|bank|wall|his|her|their|big|huge|giant|metal)\s+safes?|safe\s+(door|dial|code|combination|lock)|strongbox|strong box|সিন্দুক|লোহার আলমারি
vault_door|wall|vault door|bank vault|(the|a)\s+vault|ভল্ট
gold_bars|floor|gold bars?|gold bricks?|bullion|সোনার বার|স্বর্ণের বার
cash_stack|table|stacks? of (cash|money|notes)|piles? of (cash|money)|bundles of (cash|money)|টাকার বান্ডিল|টাকার স্তূপ
money_bag|floor|money ?bags?|sacks? of (money|gold|coins)|টাকার বস্তা|টাকার ব্যাগ
duffel_bag|floor|duffel|duffle|gym bag|kit bag
jewelry_case|floor|display case|jewel(le)?ry (case|counter|display)|showcase|গয়নার শোকেস
diamond_pedestal|floor|diamond|jewel on display|হীরা|হীরে
cctv|wall|cctv|security cameras?|surveillance cameras?|সিসি ক্যামেরা
alarm_bell|wall|alarm|siren|এলার্ম|অ্যালার্ম
keypad|wall|keypad|pin pad|passcode panel|কিপ্যাড
laser_grid|front|lasers?|laser beams?|লেজার
wanted_poster|wall|wanted poster|wanted sign
police_tape|front|police tape|crime scene tape|caution tape
jail_bars|front|(jail|prison|iron) bars|behind bars|গরাদ
police_car|floor|police car|patrol car|cop car|পুলিশের গাড়ি
evidence_board|wall|evidence board|crime board|investigation board
ladder|floor|ladder|মই
rope_coil|floor|rope|দড়ি
altar|floor|altar|shrine|বেদি|বেদী
candles_group|table|candles|মোমবাতিগুলো
candle_stand|floor|candle ?stands?|candelabr|tall candles?
ritual_circle|floor|ritual circle|magic circle|pentagram|symbol on the floor|ritual
eye_banner|wall|cult (banner|symbol|flag)|all.seeing eye|eye symbol|sect banner
incense|table|incense|agarbatti|ধূপ|আগরবাতি
crystal_ball|table|crystal ball|fortune.?teller
drink_crate|floor|crates? of (bottles|drinks?)|boxes of (bottles|drinks?)|thousands of bottles|bottles? stacked|বোতলের বাক্স
magic_drink|table|magic (drink|potion|water|juice|tonic)|miracle (drink|water|tonic|oil|cure)|holy water|energy drink|elixir|জাদুর পানীয়|পবিত্র পানি
donation_box|floor|donation box|donations?|offering box|দানবাক্স|দান বাক্স
gong|floor|gong
prayer_mat|floor|prayer mats?|জায়নামাজ
leader_chair|floor|throne.like chair|leader's chair|big chair|সিংহাসনের মতো চেয়ার
fruit_stall|floor|fruit (stall|stand|shop|seller|vendor)|ফলের দোকান|ফল বিক্রেতা
vegetable_crates|floor|vegetables?|veggies|সবজি|তরকারি
spice_sacks|floor|spices?|masala|মসলা|মশলা
rice_sacks|floor|rice sacks?|sacks? of rice|চালের বস্তা
fish_stall|floor|fish (stall|market|seller)|fishmonger|মাছের বাজার|মাছ বিক্রেতা
clothes_rack|floor|clothes|clothing (rack|stall|shop)|garments|কাপড়ের দোকান|জামাকাপড়
fabric_rolls|floor|fabric|cloth rolls|saree shop|শাড়ির দোকান|কাপড়ের থান
hanging_lanterns|wall|lanterns hanging|paper lanterns|fairy lights
weighing_scale|table|weighing scale|scales? to weigh|দাঁড়িপাল্লা|পাল্লা
shop_counter|floor|shop counter|counter|কাউন্টার
goods_shelf|floor|shelves|grocery shop|grocery store|corner shop|মুদি দোকান|তাক
sweets_display|floor|sweet shop|sweets|mishti|মিষ্টির দোকান|মিষ্টি
pottery_stack|floor|pots|pottery|clay pots|হাঁড়ি|মাটির পাত্র
flower_basket|table|flower (basket|seller)|ফুলের ঝুড়ি
banana_bunch|wall|bananas?|কলার কাঁদি|কলা
coconut_pile|floor|coconuts?|নারকেল|ডাব
handcart|floor|hand ?cart|pushcart|thela|ঠেলাগাড়ি|ভ্যান গাড়ি
tea_kettle_stove|table|tea stall stove|clay stove|চুলা
price_board|floor|price (board|list|tag)|দামের তালিকা
cash_box|table|cash ?box|till|ক্যাশ বাক্স
store_front|wall|shop windows?|storefronts?|showroom|শোরুম
mannequin|floor|mannequins?|dummy in the window
shopping_bags|floor|shopping bags|শপিং ব্যাগগুলো
escalator|floor|escalator|চলন্ত সিঁড়ি
potted_palm|floor|potted (palm|plant)|indoor plant|টবের গাছ
fountain|floor|fountain|ফোয়ারা
atm|floor|atm|cash machine|এটিএম
bank_counter|floor|bank counter|teller window|cashier window|ব্যাংকের কাউন্টার
queue_posts|floor|queue|line of people|লাইন|সারি
shopping_cart|floor|shopping (cart|trolley)|ট্রলি
checkout|floor|checkout|cash counter|billing counter|বিল কাউন্টার
piggy_bank|table|piggy ?bank|savings (box|jar)|মাটির ব্যাংক|পিগি ব্যাংক
coin_stack|table|coins?|পয়সা|কয়েন
filing_cabinet|floor|filing cabinets?|files cabinet|ফাইল কেবিনেট
water_cooler|floor|water cooler|water dispenser
whiteboard|wall|whiteboard|হোয়াইটবোর্ড
blackboard|wall|blackboard|chalkboard|ব্ল্যাকবোর্ড|বোর্ডে
student_desk|floor|school desks?|student desks?|বেঞ্চ
bench|floor|bench(es)?|বেঞ্চি
bookshelf|floor|bookshel(f|ves)|library shelf|বইয়ের তাক|বুকশেলফ
printer|table|printer|photocopier|প্রিন্টার
office_chair|floor|office chair
projector_screen|wall|projector|presentation screen|slides? on the screen|প্রজেক্টর
conference_table|floor|conference table|meeting table|board ?room|মিটিং
school_bag|floor|school ?bag|backpack|স্কুল ব্যাগ
bed|floor|bed|খাট|বিছানা
sofa|floor|sofa|couch|সোফা
wardrobe|floor|wardrobe|almirah|cupboard|আলমারি
fridge|floor|fridge|refrigerator|ফ্রিজ
stove|floor|stove|gas burner|কুকার|গ্যাসের চুলা
dining_table|floor|dining table|dinner table|খাবার টেবিল
rug|floor|rug|carpet|কার্পেট|মাদুর
cradle|floor|cradle|crib|দোলনা
mirror|wall|mirror|আয়না
curtain_window|wall|curtains?|পর্দা
ceiling_fan|wall|ceiling fan|ফ্যান|পাখা
pressure_cooker|table|pressure cooker|প্রেশার কুকার
water_filter|floor|water filter|ফিল্টার
tv_stand|floor|tv|television|টিভি|টেলিভিশন
family_photo|wall|family (photo|picture|portrait)|পরিবারের ছবি
hospital_bed|floor|hospital bed|patient('s)? bed|হাসপাতালের বেড
iv_drip|floor|drip|saline|iv (bag|stand)|স্যালাইন
heart_monitor|floor|heart monitor|ecg|monitor beeping|beeping machine
wheelchair|floor|wheelchair|হুইলচেয়ার
medicine_cabinet|wall|medicine (cabinet|shelf)|pharmacy shelf|ওষুধের তাক
pill_bottles|table|pills?|tablets? bottle|medicines?|ওষুধ
xray_board|wall|x.?ray|এক্সরে
stretcher|floor|stretcher|স্ট্রেচার
first_aid|table|first.?aid|ফার্স্ট এইড
street_lamp|floor|street ?lamps?|lamp ?post|ল্যাম্পপোস্ট|রাস্তার বাতি
electric_pole|floor|electric poles?|power lines|বিদ্যুতের খুঁটি
traffic_light|floor|traffic lights?|signal light|ট্রাফিক সিগন্যাল
bus|floor|bus(es)?|বাস
truck|floor|trucks?|lorry|ট্রাক
ambulance|floor|ambulance|অ্যাম্বুলেন্স
cng_rickshaw|floor|cng|auto ?rickshaw|tuk.?tuk|সিএনজি
motorbike|floor|motor ?(bike|cycle)|scooter|মোটরসাইকেল|বাইক
van|floor|van|মাইক্রোবাস
bus_stop|floor|bus stop|বাস স্টপ|বাসস্ট্যান্ড
road_sign|floor|road sign|signboard|সাইনবোর্ড
dustbin|floor|dust ?bin|trash ?can|garbage can|ডাস্টবিন
billboard|floor|billboard|hoarding|advertisement board|বিলবোর্ড
phone_booth|floor|phone booth
mailbox|floor|mail ?box|post ?box|ডাকবাক্স
brick_wall|wall|brick wall|ইটের দেয়াল
graffiti|wall|graffiti|দেয়াল লিখন
garbage_bags|floor|garbage|trash bags|rubbish|ময়লা|আবর্জনা
crates_stack|floor|crates?|wooden boxes|কাঠের বাক্স
pallet_boxes|floor|cartons|cardboard boxes|boxes stacked|কার্টন
forklift|floor|forklift
hanging_bulb|wall|bare bulb|hanging (bulb|light)|বাল্ব
oil_drum|floor|oil drums?|barrels?|ড্রাম|ব্যারেল
train|floor|trains?|railway|ট্রেন|রেলগাড়ি
departure_board|wall|departure board|timetable board|train schedule
suitcase_trolley|floor|luggage trolley|suitcases?|luggage|লাগেজ|স্যুটকেস
clock_tower|floor|clock tower|ঘড়ি ঘর
ticket_counter|floor|ticket (counter|window|office)|টিকিট কাউন্টার
flower_bed|floor|flower ?beds?|garden flowers|ফুলের বাগান
bamboo|floor|bamboo|বাঁশ
banana_tree|floor|banana trees?|কলাগাছ
paddy_field|floor|paddy|rice fields?|crop fields?|ধানক্ষেত|ধান
pond|floor|pond|lake|পুকুর|দিঘি
log|floor|logs?|fallen tree|গাছের গুঁড়ি
scarecrow|floor|scarecrow|কাকতাড়ুয়া
hay_cart|floor|hay ?cart|bullock cart|গরুর গাড়ি
village_hut|floor|hut|mud house|কুঁড়েঘর|মাটির ঘর
tube_well|floor|tube ?well|hand pump|টিউবওয়েল|নলকূপ
clay_pot_water|floor|water pot|kolshi|কলসি
bird_flock|wall|birds flying|flock of birds|পাখি উড়ে
arch_window|wall|arched windows?|মসজিদের জানালা
lantern_hanging|wall|hanging lamps?|ঝাড়বাতি
burger|table|burgers?|fast food|বার্গার
fruit_bowl|table|fruit bowl|bowl of fruit|ফলের ঝুড়ি
soda_bottles|table|soda|cola|soft drinks?|কোল্ড ড্রিংকস
biryani_pot|table|biryani|bir[iy]ani|বিরিয়ানি
samosa_plate|table|samosas?|singara|সিঙ্গারা|সমুচা
jalebi_plate|table|jalebi|জিলাপি
tea_cups_tray|table|cups of tea|tea cups|চায়ের কাপ
fish_platter|table|fish curry|fried fish|মাছ ভাজা|মাছের তরকারি
birthday_cake|table|birthday cake|cake|কেক
toolbox|floor|toolbox|tool ?kit|যন্ত্রপাতি
sack|floor|sacks?|bags of grain|বস্তা
chains|floor|chains?|শিকল
padlock|table|padlock|locked with a lock|তালা
notice_board|wall|notice ?board|নোটিশ বোর্ড
poster|wall|posters?|পোস্টার
loudspeaker|floor|loudspeaker|speakers on a pole|মাইক
stage_spotlight|wall|spotlight|stage light|স্পটলাইট
trophy_shelf|wall|trophies|awards shelf|ট্রফি
globe_stand|table|globe|গ্লোব
wall_clock_big|wall|wall clock|clock on the wall|দেয়াল ঘড়ি
calendar_big|wall|calendar|ক্যালেন্ডার
stack_papers|table|papers|files|documents piled|কাগজপত্র|ফাইল
fire_barrel|floor|fire barrel|burning barrel
tent_stall|floor|stalls?|market stalls?|দোকানপাট|স্টল
"""

# things people carry (FS.props.HELD + the classic list) - kind | regex | Bangla
_H = r"""
flashlight|flash ?light|torch ?light|টর্চ
crowbar|crowbar|crow bar|শাবল
lockpick|lock ?picks?|picking the lock|pick(ed|s|ing)? the lock|লকপিক
keys|keys|key ?ring|(the|a|his|her|spare|car|house|door|safe|golden|master|stolen) key|চাবি
coin|(a|one|the|single|gold|shiny|silver|ten.taka|one.taka|his|her) coin|এক টাকার কয়েন|কয়েন|পয়সাটা
cash_bundle|(the|some|stolen|bundle of|wad of|pile of) cash|wad of (money|notes|cash)|bundle of (money|notes|cash)|নগদ টাকা
money_bag|money ?bag|bag of (money|gold|coins)|টাকার থলে
duffel_bag|duffel|duffle
shopping_bags|shopping bags|শপিং ব্যাগ
grocery_bag|grocer(y|ies)|bag of vegetables|বাজারের ব্যাগ|বাজারের থলে
clipboard|clipboard
baton|baton|night ?stick|লাঠি
walkie_talkie|walkie.?talkie|radio set|ওয়াকিটকি
handcuffs|handcuffs?|cuffs|হাতকড়া
envelope|envelopes?|খাম
ticket|tickets?|টিকিট
notebook|notebook|diary|notepad|খাতা|ডায়েরি
magic_drink|magic (drink|potion|water)|miracle (drink|water|tonic|cure)|bottle of (hope|magic)|elixir|জাদুর পানীয়
bottle|bottles?|বোতল
water_bottle|water bottle|পানির বোতল
candle|candle|মোমবাতি
prayer_beads|prayer beads|rosary|tasbih|তসবিহ
syringe|syringe|injection|ইনজেকশন
stethoscope|stethoscope|স্টেথোস্কোপ
ladle|ladle|হাতা
spatula|spatula|খুন্তি
kitchen_knife|kitchen knife|বঁটি|ছুরি
wrench|wrench|spanner|রেঞ্চ
screwdriver|screwdriver|স্ক্রু ড্রাইভার
shovel|shovel|spade|কোদাল|বেলচা
rake|rake
sickle|sickle|কাস্তে
bucket|bucket|বালতি
water_jug|water jug|kolshi|কলসি
football|football|soccer ball|ফুটবল
cricket_bat|cricket bat|ক্রিকেট ব্যাট
megaphone|megaphone|bullhorn|মাইকে ঘোষণা
placard|placards?|protest signs?|banners? saying|প্ল্যাকার্ড
baby|(a|the|her|his|their) baby|newborn|infant|শিশু কোলে|বাচ্চা কোলে
ice_cream|ice ?cream|আইসক্রিম
kite|kite|ঘুড়ি
necklace|necklace|গলার হার|নেকলেস
diamond|diamond|হীরা|হীরে
gold_bar|gold bar|সোনার বার
remote|remote control|রিমোট
umbrella_open|umbrella|ছাতা
phone|phone|mobile|smartphone|ফোন|মোবাইল
money|money|taka|টাকা
document|documents?|contract|legal notice|deed|দলিল|কাগজ
letter|letter|চিঠি
book|book|বই
newspaper|newspaper|পত্রিকা|খবরের কাগজ
briefcase|briefcase|ব্রিফকেস
wallet|wallet|মানিব্যাগ
passport|passport|visa|পাসপোর্ট|ভিসা
cup|cup of tea|tea|চা
laptop|laptop|ল্যাপটপ
"""


def _table(src: str, held: bool = False) -> list[tuple]:
    out = []
    for line in src.strip().splitlines():
        parts = line.split("|")
        if held:
            kind, rx = parts[0], "|".join(parts[1:])
            where = "hand"
        else:
            kind, where, rx = parts[0], parts[1], "|".join(parts[2:])
        latin = "|".join(p for p in rx.split("|") if not re.search(r"[ঀ-৿]", p))
        bangla = [p for p in rx.split("|") if re.search(r"[ঀ-৿]", p)]
        out.append((kind, where, re.compile(rf"\b(?:{latin})\b", re.I) if latin else None, bangla))
    return out


ITEMS = _table(_T)
HELD = _table(_H, held=True)
ITEM_WHERE = {k: w for k, w, _, _ in ITEMS}
HELD_KINDS = [k for k, *_ in HELD]


def find(text: str, table=None) -> list[str]:
    """kinds mentioned in a text, in order of appearance, no duplicates."""
    t = str(text or "")
    hits = []
    for kind, _w, rx, bn in (table or ITEMS):
        pos = None
        if rx:
            m = rx.search(t)
            if m:
                pos = m.start()
        for w in bn:
            i = t.find(w)
            if i >= 0 and (pos is None or i < pos):
                pos = i
        if pos is not None:
            hits.append((pos, kind))
    seen, out = set(), []
    for _p, k in sorted(hits):
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out


def find_held(text: str) -> list[str]:
    return find(text, HELD)


# ----------------------------------------------------------------------------------------------------------------------
# PLACES: words -> background + dressing + the extras who belong there
# extras group: role presets (picked in turn), count, what they do and where they are:
#   layer back = far behind (small, soft focus), mid = beside the stalls / behind counters, front = backs of heads near the lens
# ----------------------------------------------------------------------------------------------------------------------
G_WALK = {"motion": "walk", "view": "side", "action": "walk", "layer": "back", "dy": 95, "scale": 0.62}
PLACES = {
    "bazaar": {"set": "market_street", "words": r"baza+r|(?<!stock )(?<!black )market(?! value| share| price| cap)|marketplace|haat|kacha ?bazar|souk|বাজারে|বাজার|হাটে",
               "props": [{"kind": "fruit_stall", "x": 300, "layer": "behind", "scale": 0.92}, {"kind": "fish_stall", "x": 1720, "layer": "behind", "scale": 0.95}],
               "extras": [dict(roles=["vendor", "shopkeeper"], count=2, action="talk", view="front", layer="mid", dy=34, scale=0.84, x=[300, 1720], blur=0),
                          dict(roles=["shopper_woman", "shopper_man", "shopper_woman"], count=5, action="idle", view="back", layer="back", dy=150, scale=0.52, holds=["grocery_bag", "", "shopping_bag"]),
                          dict(G_WALK, roles=["shopper_man", "shopper_woman", "vendor"], count=5, holds=["grocery_bag", "", "basket"])]},
    "street": {"set": "street", "words": r"street|road|footpath|sidewalk|city|town|downtown|রাস্তা|শহর|ফুটপাত",
               "extras": [dict(G_WALK, roles=["shopper_man", "office_worker", "shopper_woman", "student_boy"], count=6)]},
    "square": {"set": "street", "words": r"public squares?|town squares?|plaza|rally|rallies|stage shows?|healings?|preach(ed|ing)? to (the )?crowds?|crowds?|huge audiences?|চত্বর|মঞ্চে|সমাবেশ|ভিড়",
               "extras": [dict(roles=["shopper_man", "shopper_woman", "bengali_village_man", "student_girl"], count=7, action=["idle", "cheer", "idle", "clap"], view="back", layer="front", dy=-210, scale=1.05, blur=3),
                          dict(roles=["shopper_man", "shopper_woman", "bengali_woman", "farmer"], count=10, action=["idle", "clap", "cheer"], view="three_quarter", facing="center", layer="back", dy=150, scale=0.5)]},
    "cult": {"set": "cult_hall", "words": r"cults?|cult.like|sect|secret society|rituals?|worship(ped|pers)? (him|the leader)|congregation|godman|ধর্মগুরু|ভণ্ড গুরু|কাল্ট|গোপন সংঘ",
             "extras": [dict(roles=["cult_member"], count=8, action="pray", pose="kneel", view="back", layer="back", dy=40, scale=0.62, rows=2, x0=640, x1=1360),
                        dict(roles=["cult_member"], count=2, action="idle", view="three_quarter", facing="center", layer="mid", dy=60, scale=0.78, x=[430, 1570])]},
    "bank": {"set": "bank_hall", "words": r"bank|loan office|teller|ব্যাংক|ব্যাঙ্ক",
             "props": [{"kind": "bank_counter", "x": 1000, "layer": "behind", "y": 1280}],
             "extras": [dict(roles=["bank_teller"], count=2, action="talk", view="front", layer="mid", dy=70, scale=0.74, x=[870, 1130]),
                        dict(roles=["shopper_man", "office_worker", "shopper_woman"], count=3, action="idle", view="side", facing="right", layer="back", dy=120, scale=0.58, x0=300, x1=620)]},
    "vault": {"set": "bank_vault", "words": r"vault|strong ?room|ভল্ট", "extras": []},
    "mall": {"set": "shopping_mall", "words": r"shopping (mall|center|centre)|mall|plaza shop|boutique|শপিং মল|মার্কেট",
             "extras": [dict(G_WALK, roles=["shopper_woman", "shopper_man", "student_girl"], count=6, holds=["shopping_bags", "shopping_bag", ""]),
                        dict(roles=["shopper_woman", "shopper_man"], count=2, action="point", view="back", layer="back", dy=130, scale=0.56, x=[380, 1540])]},
    "supermarket": {"set": "supermarket", "words": r"supermarket|super shop|grocery store|superstore|সুপারশপ|সুপার শপ",
                    "extras": [dict(G_WALK, roles=["shopper_woman", "shopper_man"], count=4, holds=["grocery_bag"]), dict(roles=["shopkeeper"], count=1, action="idle", view="front", layer="mid", dy=40, scale=0.72, x=[1000])]},
    "police": {"set": "police_station", "words": r"police station|thana|interrogat|precinct|থানা|পুলিশ স্টেশন",
               "extras": [dict(roles=["police_officer"], count=2, action=["talk", "idle"], view="three_quarter", facing="center", layer="back", dy=110, scale=0.6, x=[420, 1600])]},
    "prison": {"set": "prison_cell", "words": r"prison|jail|prison cell|jail cell|lock ?up|behind bars|কারাগার|জেলে|হাজত", "extras": []},
    "hospital": {"set": "hospital_ward", "words": r"hospital|ward|clinic bed|icu|emergency room|হাসপাতাল|ক্লিনিক",
                 "extras": [dict(G_WALK, roles=["nurse", "doctor"], count=2, speed=45)]},
    "mosque": {"set": "mosque_interior", "words": r"mosque|masjid|মসজিদ",
               "extras": [dict(roles=["worshipper"], count=8, action="pray", pose="sit_ground", view="back", layer="back", dy=60, scale=0.6, rows=2, x0=500, x1=1500)]},
    "station": {"set": "train_station", "words": r"(train|railway) station|platform|kamalapur|স্টেশন|প্ল্যাটফর্ম|রেলস্টেশন",
                "extras": [dict(G_WALK, roles=["traveler", "shopper_woman", "office_worker"], count=5, holds=["briefcase", "bag", ""]),
                           dict(roles=["traveler"], count=2, action="phone_look", view="three_quarter", layer="back", dy=120, scale=0.58, x=[420, 1580])]},
    "jewelry": {"set": "jewelry_shop", "words": r"jewel(le)?ry (shop|store)|jewel(l)?er|gold shop|গয়নার দোকান|জুয়েলারি|স্বর্ণের দোকান",
                "props": [{"kind": "jewelry_case", "x": 1000, "layer": "behind", "scale": 1.3}],
                "extras": [dict(roles=["shopkeeper"], count=1, action="talk", view="front", layer="mid", dy=70, scale=0.74, x=[1000])]},
    "warehouse": {"set": "warehouse", "words": r"warehouse|godown|depot|গুদাম", "extras": []},
    "alley": {"set": "night_alley", "words": r"alley|back ?street|dark lane|গলি", "extras": []},
    "office": {"set": "office", "words": r"office|workplace|company|cubicle|অফিস|দপ্তর",
               "extras": [dict(roles=["office_worker", "businesswoman"], count=2, action=["phone", "read"], view="three_quarter", layer="back", dy=130, scale=0.55, x=[380, 1620])]},
    "classroom": {"set": "classroom", "words": r"class ?room|lecture|school|ক্লাসে|ক্লাসরুম|স্কুলে|শ্রেণিকক্ষ",
                  "extras": [dict(roles=["student_boy", "student_girl"], count=4, action="idle", view="back", layer="front", dy=-230, scale=1.08, blur=3, x0=560, x1=1440)]},
    "seminar": {"set": "event_hall", "words": r"seminar|conference|audience|auditorium|lecture hall|সেমিনার|দর্শক",
                "extras": [dict(roles=["office_worker", "businesswoman", "student_boy", "student_girl"], count=5, action="idle", view="back", layer="front", dy=-220, scale=1.05, blur=3, x0=420, x1=1580)]},
    "restaurant": {"set": "restaurant", "words": r"restaurant|cafe|café|hotel|dhaba|রেস্টুরেন্ট|হোটেল|ক্যাফে",
                   "extras": [dict(G_WALK, roles=["waiter"], count=1, speed=50, holds=["tray"]), dict(roles=["shopper_man", "shopper_woman"], count=2, action="talk", pose="sit", view="three_quarter", layer="back", dy=120, scale=0.55, x=[360, 1640])]},
    "home": {"set": "living_room", "words": r"home|house|living room|drawing room|বাসা|বাড়ি|ঘরে", "extras": []},
    "dining": {"set": "dining_room", "words": r"dinner|dining|family meal|lunch together|খাবার টেবিল|রাতের খাবার", "extras": []},
    "village": {"set": "village_home", "words": r"village|countryside|rural|গ্রাম|উঠোন|উঠান",
                "extras": [dict(G_WALK, roles=["farmer", "bengali_woman", "bengali_village_man"], count=3, speed=40, holds=["sickle", "water_jug", ""])]},
    "museum": {"set": "museum", "words": r"museum|gallery|exhibition|জাদুঘর", "extras": [dict(G_WALK, roles=["shopper_man", "shopper_woman"], count=3, speed=35)]},
    "court": {"set": "courtroom", "words": r"court ?room|courthouse|on trial|the trial|the judge|আদালত|বিচারক",
              "extras": [dict(roles=["office_worker", "shopper_woman", "shopper_man"], count=5, action="idle", view="back", layer="front", dy=-220, scale=1.0, blur=3, x0=420, x1=1580)]},
    "wedding": {"set": "event_hall", "words": r"wedding|reception|party|celebration|বিয়ে|অনুষ্ঠান|দাওয়াত",
                "extras": [dict(roles=["bengali_woman", "shopper_man", "shopper_woman", "bengali_village_man"], count=8, action=["clap", "talk", "idle"], view="three_quarter", facing="center", layer="back", dy=140, scale=0.55)]},
}
PLACE_RX = {k: re.compile(rf"\b(?:{'|'.join(p for p in v['words'].split('|') if not re.search(r'[ঀ-৿]', p))})\b", re.I) for k, v in PLACES.items()}
PLACE_BN = {k: [p for p in v["words"].split("|") if re.search(r"[ঀ-৿]", p)] for k, v in PLACES.items()}
SET_TO_PLACE = {}
for _k, _v in PLACES.items():
    SET_TO_PLACE.setdefault(_v["set"], _k)
SET_TO_PLACE.update({"bazaar": "bazaar", "tea_stall": "street", "event_hall": "wedding", "classroom": "classroom"})
REACT = re.compile(r"\b(everyone|everybody|the (whole|entire) (bazaa?r|market|room|class|crowd|village|office|street)|the crowd|people around|all of them)\b.{0,40}"
                   r"\b(laugh|laughed|cheer|cheered|clap|clapped|gasp|gasped|shout|shouted|stared|went silent|burst)|সবাই.{0,20}(হেসে|হাসল|তালি|চিৎকার|চুপ)|চারপাশের লোকজন", re.I)
# tables drawn in front of people (x, width) - a big object is never hidden behind one
TABLES = {"study_night": (1180, 420), "tea_stall": (1000, 380), "restaurant": (1000, 380), "clinic": (1240, 320), "office": (1000, 460),
          "dining_room": (1000, 480), "police_station": (1250, 380), "living_room": (760, 150)}
# things a background already shows (never drawn twice)
SET_HAS = {"cult_hall": ("altar", "candle_stand", "eye_banner", "ritual_circle", "candles_group"), "bank_vault": ("vault_door", "gold_bars", "cash_stack", "money_bag"),
           "market_street": ("tent_stall", "spice_sacks", "fruit_stall", "vegetable_crates", "pottery_stack", "fabric_rolls", "clothes_rack", "hanging_lanterns"),
           "bank_hall": ("atm", "bank_counter", "queue_posts", "potted_palm"), "shopping_mall": ("store_front", "escalator", "mannequin", "potted_palm"),
           "supermarket": ("goods_shelf", "supermarket_shelf", "checkout"), "police_station": ("evidence_board", "wanted_poster", "filing_cabinet", "police_desk"),
           "prison_cell": ("jail_bars",), "hospital_ward": ("hospital_bed", "iv_drip", "heart_monitor", "medicine_cabinet"), "train_station": ("train", "departure_board", "bench"),
           "jewelry_shop": ("jewelry_case", "mirror", "diamond_pedestal"), "warehouse": ("crates_stack", "pallet_boxes", "forklift", "oil_drum"),
           "night_alley": ("street_lamp", "garbage_bags", "dustbin", "graffiti", "brick_wall"), "museum": ("diamond_pedestal", "queue_posts"),
           "dining_room": ("dining_table", "family_photo", "fridge"), "village_home": ("village_hut", "tube_well", "clay_pot_water", "hay_cart", "banana_tree"),
           "study_night": ("desk_lamp",), "office": ("monitor_desk",), "tea_stall": ("tent_stall", "tea_kettle_stove", "shop_counter"),
           "bazaar": ("tent_stall",), "restaurant": ("tent_stall",)}
GENERIC_SETS = {"office", "living_room", "street", "paper", "study_night", "park", "rooftop", "shop", "tea_stall"}

# extras who are not ready-made characters yet (added to catalog.PRESETS by catalog.py)
EXTRA_PRESETS = {
    "vendor": {"costume": "vendor", "beard": "stubble"},
    "shopkeeper": {"costume": "panjabi", "headwear": "tupi", "accessory": "gamchha", "top_color": "#e8dcc6"},
    "butcher": {"costume": "tshirt", "top_color": "#f2efe8", "accessory": "apron", "beard": "full"},
    "tea_seller_old": {"costume": "panjabi", "headwear": "tupi", "beard": "full", "age_group": "elder", "accessory": "gamchha"},
    "shopper_man": {"costume": "shirt", "top_pattern": "checks"},
    "shopper_woman": {"gender": "female", "costume": "salwar", "top_pattern": "floral", "hair": "bun"},
    "security_guard": {"costume": "security_guard", "headwear": "police_cap"},
    "burglar": {"costume": "burglar", "headwear": "beanie", "headwear_color": "#26262b"},
    "thief": {"costume": "burglar", "headwear": "beanie", "headwear_color": "#26262b"},
    "cult_member": {"costume": "cult_robe", "headwear": "hood", "headwear_color": "#4a1f3a"},
    "cult_leader": {"costume": "leader_robe", "hair": "long", "beard": "full"},
    "bank_teller": {"costume": "shirt", "top_color": "#e9eef5", "accessory": "tie"},
    "banker": {"costume": "suit", "top_color": "#2c3e50"},
    "worshipper": {"costume": "panjabi", "headwear": "tupi", "top_color": "#f2efe8"},
    "traveler": {"costume": "track_jacket"},
    "tea_seller": {"costume": "panjabi", "beard": "stubble", "accessory": "gamchha", "top_color": "#9fc0d8"},
    "prisoner": {"costume": "tshirt", "top_color": "#e07a2a"},
    "biker": {"costume": "leather_jacket"},
}


def place_of(text: str, prefer_set: str = "") -> str:
    """the place a text talks about (first mention wins; a place whose background is prefer_set wins over all), or ''."""
    t = str(text or "")
    if prefer_set:
        for k, v in PLACES.items():
            if v["set"] == prefer_set and (PLACE_RX[k].search(t) or any(w in t for w in PLACE_BN[k])):
                return k
    best = None
    for k, rx in PLACE_RX.items():
        m = rx.search(t)
        p = m.start() if m else None
        for w in PLACE_BN[k]:
            i = t.find(w)
            if i >= 0 and (p is None or i < p):
                p = i
        if p is not None and (best is None or p < best[0]):
            best = (p, k)
    return best[1] if best else ""


# ----------------------------------------------------------------------------------------------------------------------
# staging
# ----------------------------------------------------------------------------------------------------------------------
SLOT_X = {"far_left": 560, "left": 770, "center_left": 880, "center": 1000, "center_right": 1120, "right": 1230, "far_right": 1440}
NARRATOR_IDS = {"narrator", ""}


def _x(a: dict) -> float:
    return a.get("x") if isinstance(a.get("x"), (int, float)) else SLOT_X.get(a.get("slot", "center"), 1000)


def _named(text: str, cast: list[dict]) -> list[str]:
    t = str(text or "").lower()
    out = []
    for c in cast:
        nm = str(c.get("name") or "").lower()
        if nm and len(nm) > 1 and re.search(rf"(?<![\w]){re.escape(nm)}(?![\w])", t):
            out.append(c["id"])
        elif c.get("role") and len(c["role"]) > 3 and re.search(rf"\bthe {re.escape(c['role'].lower())}\b", t):
            out.append(c["id"])
    return out


def extras_groups(place: str, look_fn, seed: int, shot: str = "wide", busy: float = 1.0) -> list[dict]:
    """flat.js crowd groups for the extras of a place. look_fn(preset_name, seed) -> look dict."""
    rec = PLACES.get(place) or {}
    out = []
    for gi, g in enumerate(rec.get("extras") or []):
        g = dict(g)
        n = max(1, round(g.pop("count", 3) * busy))
        if shot in ("close", "extreme") and g.get("layer") == "front":
            continue                     # no foreground heads in a close-up
        roles = g.pop("roles", ["shopper_man"])
        looks = [look_fn(roles[i % len(roles)], seed + gi * 31 + i * 7) for i in range(n)]
        grp = {"looks": looks, "count": n, "action": g.pop("action", "idle"), "view": g.pop("view", "front"), "layer": g.pop("layer", "back"),
               "dy": g.pop("dy", 140), "scale": g.pop("scale", 0.55)}
        xs = g.pop("x", None)
        if xs:   # people at fixed spots (sellers beside their stalls, tellers behind the counter)
            for i, x in enumerate(xs[:n]):
                out.append(dict(grp, looks=[looks[i % len(looks)]], count=1, x0=x, x1=x, **{k: v for k, v in g.items() if k not in ("x0", "x1")}))
            continue
        grp.update(g)
        out.append(grp)
    return out


def stage(beats: list[dict], cast: list[dict], look_fn, plan_places: dict | None = None, era: str = "modern") -> list[str]:
    """Make every scene show what its line talks about. Returns notes for the report."""
    notes = []
    plan_places = plan_places or {}
    cast_ids = {c["id"] for c in cast}
    remembered: dict[str, list[dict]] = {}       # big objects that stay in a place (set name -> props)
    held_by: dict[str, str] = {}                 # who keeps carrying what
    opened: dict[str, set] = {}                  # safes, boxes ... that were opened stay open
    prev_place = ""
    for bi, b in enumerate(beats):
        f = b.get("flat") or {}
        if f.get("graphic") or f.get("set", {}).get("name") in ("paper", "dark", "maroon", "night_plain"):
            continue
        line = " ".join(str(b.get(k) or "") for k in ("dialogue", "shows", "acting"))
        pid = b.get("place_id") or ""
        pdesc = plan_places.get(pid) or {}
        # 1. the right place: an explicit plan place, else what a narration line describes
        cur0 = "market_street" if f["set"]["name"] == "bazaar" else f["set"]["name"]
        place = place_of(" ".join([str(pdesc.get("set", "")), pdesc.get("description", ""), pdesc.get("name", ""), pid]), cur0) if pdesc or pid else ""
        said = place_of(" ".join(str(b.get(k) or "") for k in ("dialogue", "shows")))
        cur = f["set"]["name"]
        if cur == "bazaar":                       # the richer market street replaces the old bazaar picture
            cur = f["set"]["name"] = "market_street"
        narr = b.get("speaker", "narrator") in NARRATOR_IDS
        modern = era in ("modern", "", None)
        if not place and said and narr and modern and (cur in GENERIC_SETS or b.get("shows")):
            want = PLACES[said]["set"]
            if want != cur and SET_TO_PLACE.get(cur) != said:
                notes.append(f"{b['scene_id']}: the line talks about a {said} - the scene now shows one ({want}) instead of {cur}")
                f["set"] = {"name": want}
                f.pop("props", None)
                f["camera"] = {"shot": "wide", "focus": "", "move": "push_in"}
                cur = want
                # people who are not in this line leave; people named in it stay
                named = set(_named(line, cast))
                f["actors"] = [a for a in f.get("actors", []) if a["id"] in named]
                b["characters"] = [a["id"] for a in f["actors"]]
                f["_restaged"] = True
            place = said
        elif not place:
            place = SET_TO_PLACE.get(cur, "")
            if place and PLACES[place]["set"] != cur and cur not in ("bazaar", "event_hall", "classroom", "tea_stall"):
                place = ""
        # 2. cast members named in the line join the scene
        acts = f.setdefault("actors", [])
        here = {a["id"] for a in acts}
        for cid in _named(line, cast):
            if cid in here or cid not in cast_ids or len(acts) >= 4:
                continue
            taken = {a.get("slot") for a in acts}
            slot = next(s for s in ("right", "left", "center", "far_right", "far_left") if s not in taken)
            acts.append({"id": cid, "slot": slot, "pose": "stand", "expression": "neutral", "action": "idle", "view": "three_quarter"})
            here.add(cid)
            b.setdefault("characters", []).append(cid)
            notes.append(f"{b['scene_id']}: {cid} is named in the line - now in the scene")
        # 3. things in hands
        humans = [a for a in acts if a.get("view") != "animal"]
        owner = None
        named_here = [x for x in _named(line, cast) if x in here]
        if named_here:
            owner = next(a for a in acts if a["id"] == named_here[0])
        elif b.get("speaker") in here:
            owner = next(a for a in acts if a["id"] == b.get("speaker"))
        elif humans:
            owner = humans[0]
        for kind in find_held(line)[:2]:
            if kind in ("money", "phone", "book", "cup", "document", "letter") and not re.search(r"\b(hold|holds|holding|held|carr(y|ies|ied|ying)|grab|took|takes|gave|give|hands?|showed|shows|pulled out|waved|counted|opened|read)\b|হাতে|ধরে|দিল|নিল|দেখাল", line, re.I):
                continue                               # a passing mention of money is not money in a hand
            if owner and not owner.get("hold") and kind not in ITEM_WHERE:
                owner["hold"] = kind
                held_by[owner["id"]] = kind
                notes.append(f"{b['scene_id']}: {owner['id']} now holds {kind}")
            elif owner and not owner.get("hold") and kind in ITEM_WHERE and ITEM_WHERE[kind] == "table":
                owner["hold"] = kind
        # 4. things in the place (floor / wall / table / in front)
        props = f.setdefault("props", [])
        have = {p["kind"] for p in props}
        for kind in remembered.get(cur, []):    # continuity: the safe is still there in the next shot of the room
            if kind["kind"] not in have:
                props.append(dict(kind))
                have.add(kind["kind"])
        carried = {a.get("hold") for a in acts} | {a.get("hold2") for a in acts}
        if carried & {"coin", "coins", "money", "cash", "cash_bundle"}:
            carried |= {"coin_stack", "cash_stack"}       # the money is in the hand, not piled on the floor
        found = [k for k in find(line) if k not in have and k not in carried and k not in SET_HAS.get(cur, ())]
        for p in props:   # the safe is open once someone gets inside it
            if p["kind"] in ("safe", "safe_small") and re.search(r"\b(open(ed|s)?|inside|cracked|empty|stacks? of cash|cash|money|gold)\b|খুল|ভেতরে", line, re.I):
                p["open"] = True
                for q in remembered.get(cur, []):
                    if q.get("kind") == p["kind"]:
                        q["open"] = True
        if PLACES.get(place, {}).get("set") == cur:
            found = [k for k in found if k not in ("tent_stall", "queue_posts", "shop_counter") or cur not in ("market_street", "bank_hall")]
        for kind in found[:3]:
            where = ITEM_WHERE.get(kind, "floor")
            if where == "hand":
                continue
            p = {"kind": kind, "layer": "back" if where in ("wall", "floor") else "mid"}
            xs = [_x(a) for a in acts]
            if where == "front":
                p["layer"] = "front"
                p["x"] = 1000
            elif where == "table":
                p.update(on="table", slot="right" if owner and _x(owner) >= 1000 else "left", layer="mid")
            else:
                if owner is not None:
                    ox = _x(owner)
                    side = 1 if (len(acts) == 1 or ox >= 1000) else -1
                    if len(acts) == 1:
                        owner["facing"] = "right"
                    p["x"] = ox + side * (300 if where == "floor" else 360)
                    p["near"] = where == "floor"
                else:
                    free = [x for x in (1440, 560, 1650, 350) if all(abs(x - y) > 220 for y in xs)] or [1500]
                    p["x"] = free[0]
                if where == "wall":
                    p["layer"] = "back"
            props.append(p)
            have.add(kind)
            if where in ("floor", "wall", "front") and kind not in ("police_car", "bus", "truck", "ambulance", "train"):
                remembered.setdefault(cur, []).append({k: v for k, v in p.items()})
            notes.append(f"{b['scene_id']}: '{kind}' is mentioned - drawn in the scene")
        # 4b. an object the line talks about is in the picture: next to the person it belongs to, and inside the frame
        talked = set(find(line))
        state = opened.setdefault(cur, set())
        for p in props:
            if p["kind"] in state:
                p["open"] = True
            if p.get("open"):
                state.add(p["kind"])
        if owner is not None:
            for p in props:
                if p["kind"] not in talked or ITEM_WHERE.get(p["kind"]) != "floor" or p.get("layer") == "behind":
                    continue
                ox = _x(owner)
                side = 1 if (len(acts) == 1 or ox >= 1000) else -1
                gap = 250 if owner.get("pose") == "kneel" else 290
                tb = TABLES.get(cur)
                if tb and abs(ox + side * gap - tb[0]) < tb[1] / 2 + 120:
                    if abs(ox - side * gap - tb[0]) >= tb[1] / 2 + 120 and len(acts) == 1:
                        side = -side
                    else:
                        f["set"]["table"] = False          # the desk steps aside for the safe
                p["x"] = ox + side * gap
                p["near"] = True
                p.pop("slot", None)
                if len(acts) == 1:
                    owner["facing"] = "right" if side > 0 else "left"
                cam = f.get("camera") or {}
                if cam.get("shot") in ("close", "medium", "extreme"):
                    cam["shot"] = "medium"
                    cam["focus"] = owner["id"]
                    cam["offset"] = 0.17 * side
                    f["camera"] = cam
                break
        # 5. extras who belong in this place (unless the plan already has a crowd/army there)
        if place and PLACES.get(place, {}).get("set") == cur:
            for rp in PLACES[place].get("props", []):
                if rp["kind"] not in {p["kind"] for p in f.setdefault("props", [])}:
                    f["props"].append(dict(rp))
        if place and not f.get("crowd") and not f.get("crowds") and not f.get("battle") and PLACES.get(place, {}).get("set") == cur:
            busy = 1.0 if f.get("_restaged") or (f.get("camera") or {}).get("shot") in ("wide", "establishing") else 0.7
            groups = extras_groups(place, look_fn, 100 + bi * 13, (f.get("camera") or {}).get("shot", "wide"), busy)
            if groups:
                f["crowds"] = groups
                if place != prev_place:
                    notes.append(f"{b['scene_id']}: {sum(g['count'] for g in groups)} extras fill the {place}")
        # 5b. "everyone laughed / the whole bazar cheered": a tight stack of faces reacting (like the reference channels)
        if REACT.search(line) and not f.get("battle"):
            mood = "laugh" if re.search(r"laugh|হাস", line, re.I) else "shocked" if re.search(r"shock|gasp|stunn|চমকে|অবাক", line, re.I) else \
                "angry" if re.search(r"angry|shout|protest|রেগে|চিৎকার", line, re.I) else "happy"
            roles = ["shopper_man", "shopper_woman", "vendor", "shopkeeper", "student_boy", "bengali_woman", "office_worker", "farmer", "student_girl"]
            looks = [look_fn(roles[(bi + k) % len(roles)], 300 + bi * 17 + k * 5) for k in range(9)]
            stack = {"looks": looks, "count": 9, "rows": 3, "row_gap": 70, "view": "front", "action": "cheer" if mood == "happy" else "idle",
                     "expression": mood, "layer": "mid", "dy": 20, "scale": 0.92, "x0": 790, "x1": 1210}
            near = {"looks": [look_fn(roles[(bi + k + 4) % len(roles)], 700 + bi * 11 + k * 7) for k in range(3)], "count": 3, "rows": 1, "view": "front",
                    "action": stack["action"], "expression": mood, "layer": "front", "dy": -250, "scale": 1.22, "x0": 760, "x1": 1240}
            f["crowds"] = [stack, near] + [g for g in (f.get("crowds") or []) if g.get("layer") == "back"][:1]
            if not f.get("actors"):
                f["camera"] = {"shot": "medium", "focus_x": 1000, "focus_y": 900, "move": "push_in"}
                f["broll"] = True
            notes.append(f"{b['scene_id']}: a crowd reacts ({mood})")
        # 6. a re-staged narration beat with nobody named still needs a subject: the extras carry it
        if f.get("_restaged") and not f.get("actors") and f.get("crowds"):
            f["broll"] = True
        prev_place = place or prev_place
    return notes
