# Worlds, eras and everything the engine can draw

This page is generated from the engine (`python tools/make_prompts.py`). Pictures: [places](gallery/sets.jpg) · [characters](gallery/characters.jpg) · [animals](gallery/animals.jpg) · [armies, riders, weather](gallery/crowds_riders_weather.jpg)

## Eras - what the director uses for each time period

| Era | Places | People (presets) | Props / in hands / animals | Notes |
|---|---|---|---|---|
| `prehistoric` | prehistoric, cave, forest, snow_mountains | caveman, cavewoman | campfire, rock, bush, club, spear, torch, dinosaur, trex, wolf, bear | No metal, no writing. Fur clothes, stone tools, fire. |
| `ancient_egypt` | egypt_desert, egypt_temple, riverside | egyptian_pharaoh, egyptian_queen, egyptian_worker, egyptian_priest | obelisk, pyramid_small, amphora, scroll, torch_wall, chariot, scepter, scroll, staff, spear, camel, cat, crocodile, snake | Nile, pyramids (built c. 2600-2500 BCE), papyrus scrolls, white linen, gold collars. |
| `ancient_greece` | ancient_greece, olympus, roman_forum, army_camp | greek_philosopher, greek_hoplite, spartan, greek_god, greek_goddess | column, amphora, statue, scroll, spear, scroll, lightning, trident, shield_greek | City-states, temples, philosophers in himation, bronze hoplite armour and round shields. |
| `ancient_rome` | roman_forum, colosseum, army_camp, battlefield, palace_hall | roman_soldier, roman_centurion, roman_senator, roman_emperor, roman_citizen, gladiator | column, broken_column, statue, amphora, banner_standard, chariot, scroll, pilum, gladius, scroll, banner, shield_roman, horse, lion | Republic (509-27 BCE) -> Empire (27 BCE - 476 CE in the West). Togas for citizens/senators (purple trim = emperor/senator), lorica segmentata armour, red tunics and capes, SPQR standards, Latin names. |
| `ancient_china` | ancient_china, palace_hall, battlefield | chinese_emperor | lantern, scroll, scroll, sword, spear | Dynasties, the Great Wall, silk robes, paper, lanterns. |
| `ancient_india` | palace_hall, riverside, battlefield, medieval_village | nawab | lantern, scroll, elephant, horse | Maurya/Gupta empires: kurtas, dhotis, turbans, war elephants. |
| `medieval` | castle, throne_room, medieval_village, battlefield, forest | medieval_king, medieval_queen, knight, peasant, monk | banner_standard, barrel, cart, well, torch_wall, throne, sword, spear, torch, scroll, lantern, shield_knight, horse, dog, chicken | Castles, knights in plate or chainmail, peasants in tunics, kings and queens. |
| `viking` | beach, forest, snow_mountains, medieval_village | viking | longship, campfire, barrel, axe, spear, shield_round | 793-1066 CE. Longships, round shields, NO horned helmets (that is a myth). |
| `islamic_golden_age` | palace_hall, bazaar, library, desert | nawab | globe, telescope, scroll, lantern | 8th-14th century: Baghdad's House of Wisdom, astronomy, algebra, bazaars. |
| `mughal` | palace_hall, riverside, bazaar, battlefield | mughal_emperor, mughal_empress, nawab, bengali_village_man | lantern, throne, scroll, sword, scroll, elephant, horse | 1526-1857. Sherwanis/jama, turbans with jewels, marble arches, Taj Mahal era, Bengal subah. |
| `samurai_japan` | ancient_china, forest, battlefield | samurai, ninja | sword, bow | Feudal Japan: samurai armour and kabuto helmets, katanas, cherry blossoms (use weather 'petals'). |
| `age_of_sail` | pirate_ship, beach | pirate_captain, pirate, explorer | treasure_chest, anchor, ship_wheel, cannon, barrel, map_table, sword, map, lantern, parrot, shark | Pirates (1650-1730), explorers, maps, treasure. |
| `wild_west` | wild_west, desert, farm | cowboy, sheriff | barrel, cart, cactus, signpost, horse, donkey, snake | 1865-1895 American frontier: saloons, sheriffs, horses. |
| `victorian` | street, library, living_room, lab | victorian_gentleman, victorian_lady, detective | lantern, newspaper, globe | 1837-1901: top hats, gas lamps, fog, steam age. |
| `colonial_bengal` | riverside, street, palace_hall, battlefield | nawab, sepoy_1857, bengali_village_man, bengali_woman |  | Battle of Plassey 1757, Company rule, 1857 uprising, Bengal Renaissance. |
| `world_war` | trenches, battlefield, army_camp, office | ww2_soldier, army_general | map_table, flag, barrel, rifle, map | WW1 1914-1918 (trenches), WW2 1939-1945. Keep it educational, no gore. |
| `liberation_1971` | riverside, street, battlefield, trenches | freedom_fighter, bengali_village_man, bengali_woman | flag | Bangladesh Liberation War, 26 March - 16 December 1971. Respectful, factual, no gore. |
| `modern` | street, office, tea_stall, kitchen, living_room, classroom, news_studio | office_worker, student_boy, teacher, doctor |  | Today: phones, laptops, cafes, offices. |
| `near_future` | future_city, lab, cyber_street | cyborg, robot, space_pilot | hologram, drone, flying_car, tablet, ray_gun | AI, robots, holograms, flying cars. |
| `space_age` | space, spaceship, alien_planet | astronaut, space_pilot, alien, robot | rocket, ufo, hologram, crystal, ray_gun, tablet, energy_sword | Space travel, aliens, other planets (people float in 'space'). |
| `fantasy` | castle, forest, cave, throne_room, medieval_village | wizard, witch, fairy, knight, elf, dwarf | cauldron, potion, magic_book, crystal, treasure_chest, staff, wand, sword, potion, dragon, unicorn, owl | Magic auras, dragons breathing fire (action 'fire'), quests. |
| `mythology_greek` | olympus, ancient_greece, underwater, cave | greek_god, greek_goddess, greek_hoplite | lightning, trident, spear | Zeus (lightning), Poseidon (trident, underwater), Athena (spear, owl), heroes and monsters. |
| `mythology_norse` | snow_mountains, forest, beach | viking | hammer, axe, wolf, crow | Odin, Thor (hammer, electric aura), Loki; Asgard, giants. |
| `renaissance_italy` | renaissance_city, cathedral, palace_hall, war_council | renaissance_noble, renaissance_lady, cardinal, pope, monk, knight_no_helmet | painting, easel, candelabra, chessboard, goblet, coins, scroll, statue, scroll, quill, sword, money, letter | 1400-1600: Florence, Venice, Rome; the Medici, the Borgias, Machiavelli, Michelangelo, Galileo. Doublets, berets, gowns, cardinals in red. |
| `baroque_france` | versailles_hall, cathedral, palace_hall, castle, war_council | french_king, french_courtier, french_lady, cardinal, french_soldier | chandelier, candelabra, painting, mask, goblet, chessboard, letter, throne, letter, scroll, quill, money, cane | 1600-1789: Louis XIV the Sun King at Versailles, Cardinal Richelieu, Fouche, Talleyrand, Marie Antoinette; wigs, tricorns, gold-trimmed coats. |
| `tudor_england` | throne_room, castle, cathedral, medieval_village | tudor_king, tudor_queen, renaissance_noble, knight, peasant | throne, banner_standard, candelabra, goblet, scroll, scepter, scroll, letter, sword | 1485-1603: Henry VIII, Elizabeth I; ruffs, doublets, jewelled gowns. |
| `napoleonic` | battlefield, war_council, versailles_hall, snow_mountains | napoleon_general, french_soldier, british_redcoat, french_courtier | cannon, map_table, banner_standard, flag, war_drum, sword, rifle, map, letter | 1799-1815: Napoleon Bonaparte, bicorne hat, blue coats, red coats, cannons, Waterloo. |
| `imperial_china` | chinese_court, ancient_china, battlefield, war_council | chinese_emperor, chinese_minister, chinese_general, chinese_soldier, monk | lantern, scroll, chessboard, war_drum, banner_standard, scroll, sword, spear, bow, banner | Qin to Qing dynasties, Sun Tzu's Art of War, the Forbidden City, officials' winged hats, lamellar armour. |
| `ottoman_empire` | ottoman_palace, bazaar, desert, battlefield | ottoman_sultan, janissary | lantern, throne, coins, scroll, scroll, sword, money | 1299-1922: Suleiman the Magnificent, Topkapi palace, Iznik tiles, great turbans, kaftans. |
| `mongol_empire` | steppe, battlefield, war_council, snow_mountains | mongol_khan, mongol_warrior | yurt, war_drum, banner_standard, campfire, bow, sword, spear, banner, horse, eagle | 1206-1368: Genghis Khan, Kublai Khan; steppe, yurts, horse archers, fur-trimmed deels. |
| `persian_empire` | palace_hall, desert, battlefield | persian_king, persian_immortal | column, throne, amphora, chariot, spear, bow, scepter, shield_round | 550-330 BCE: Cyrus, Darius, Xerxes, the Immortals, Persepolis. |
| `bengal_nawabs` | palace_hall, mughal_fort, riverside, battlefield, war_council | nawab, mughal_soldier, british_redcoat, east_india_officer, bengali_village_man | cannon, map_table, banner_standard, throne, coins, sword, rifle, scroll, letter, shield_round | 1700s Bengal: Nawab Siraj-ud-Daulah, Mir Jafar's betrayal, Robert Clive and the East India Company, the Battle of Plassey (1757). |
| `russian_empire` | versailles_hall, cathedral, snow_mountains, palace_hall | tsar, french_courtier, french_lady, peasant | chandelier, candelabra, throne, painting, scepter, letter | Ivan the Terrible, Peter the Great, Catherine the Great; fur, gold, onion domes. |
| `roaring_twenties` | city_1920s, restaurant, office, street | gangster_1920s, con_man, detective, victorian_lady, businessman | car, newspaper, money, suitcase, coins, newspaper, money, document, briefcase, cane | 1920s USA/Europe: con men like Count Lustig and the Yellow Kid, gangsters, fedoras, pinstripes, old cars. |

## Places (sets)

| Name | What it is |
|---|---|
| `tea_stall` | street tea stall / roadside cafe |
| `kitchen` | kitchen with tiles, shelves and a stove counter |
| `event_hall` | event / wedding / party hall with garland arch and a banner |
| `living_room` | living room with sofa, window and pictures |
| `study_night` | study room at night with desk lamp and window moon |
| `office` | office with desks, computer and window blinds |
| `classroom` | classroom with board and desks |
| `shop` | small shop / grocery with shelves and counter |
| `street` | city street with buildings, lamp post and pavement |
| `park` | park with trees, bench and grass |
| `bedroom` | bedroom with bed, window and lamp |
| `village` | village with huts, palm trees and fields |
| `restaurant` | restaurant / cafe with hanging lamps and tables |
| `clinic` | doctor's clinic / hospital room |
| `rooftop` | rooftop at sunset with city skyline |
| `paper` | plain warm paper (for graphics and big text) |
| `dark` | dark charcoal background (dramatic text) |
| `maroon` | deep maroon card (book title, final lesson) |
| `night_plain` | plain night blue |
| `roman_forum` | ancient Rome: forum with temple columns, arches, statues, cypress trees, stone paving |
| `colosseum` | the Colosseum arena: sand floor, curved stone tiers of arches, cheering crowd |
| `ancient_greece` | ancient Greece: Parthenon-style temple on a hill, olive trees, Aegean sea |
| `olympus` | Mount Olympus / heaven: golden light, marble columns on clouds, divine glow |
| `egypt_desert` | ancient Egypt: pyramids, sphinx, golden dunes, palm trees, hot sun |
| `egypt_temple` | ancient Egyptian temple hall: giant painted lotus columns, hieroglyphs, statues, torches |
| `ancient_china` | ancient China / East Asia: pagoda roofs, red pillars, lanterns, bamboo, misty mountains |
| `army_camp` | military camp: rows of tents, wooden palisade, banners, campfire, hills |
| `battlefield` | battlefield: open field, smoke columns, distant armies, broken spears, grey sky |
| `throne_room` | royal throne room: stone walls, tall windows, red carpet, banners, throne, torches |
| `castle` | medieval castle exterior: stone walls, towers with flags, gate, moat, green hills |
| `medieval_village` | medieval village: timber-framed houses, thatched roofs, well, dirt road |
| `palace_hall` | Mughal / Islamic-style palace hall: scalloped arches, marble, carpets, lanterns, jali screens |
| `pirate_ship` | pirate ship deck: wooden planks, mast and sails, ropes, cannon, open sea |
| `beach` | tropical beach: turquoise sea, sand, palm trees, sun, gentle waves |
| `underwater` | under the sea: blue water, light rays, seaweed, corals, bubbles (characters float) |
| `jungle` | rainforest jungle: giant leaves, vines, deep greens, filtered light |
| `forest` | forest: pine and oak trees in layers, soft light, dirt path, ferns |
| `desert` | desert: rolling dunes, cactus, hot sun, heat haze (also Wild West, Arabia) |
| `snow_mountains` | snowy mountains: white peaks, snow-covered pines, cold blue sky, snow ground |
| `cave` | cave: dark rock walls, stalactites, glowing crystals, torch light |
| `farm` | farm: red barn, wooden fence, crop rows, haystack, sunny fields |
| `riverside` | riverside village (Bengal style): calm river, wooden boat, palm and banana trees, green fields |
| `prehistoric` | prehistoric world: smoking volcano, giant ferns, rocks, primeval sky (dinosaurs, cavemen) |
| `space` | outer space: stars, a big planet, a distant galaxy (characters float) |
| `spaceship` | spaceship bridge: metal panels, glowing consoles, big round window with stars |
| `alien_planet` | alien planet: purple sky, two moons, glowing mushroom plants, crater ground |
| `future_city` | futuristic city: sleek glass towers, flying cars, hologram signs, clean plaza |
| `cyber_street` | cyberpunk street at night: neon signs, rain, wet reflective street, dark towers |
| `lab` | science lab: benches with beakers, machines with lights, whiteboard with formulas |
| `courtroom` | courtroom: high judge's bench, wood panels, witness stand, gallery |
| `library` | library: tall bookshelves full of colourful books, ladder, reading table, lamps |
| `bazaar` | busy market / bazaar: stalls with colourful awnings, fruit crates, hanging lanterns, crowd |
| `wild_west` | Wild West town: saloon facades, desert dust, hitching post, cactus, big sky |
| `stage` | theatre / comedy stage: red velvet curtains, spotlights, wooden stage floor (talk shows, concerts) |
| `news_studio` | TV news / explainer studio: anchor desk, big screen with a globe, blue lights |
| `sports_field` | stadium / sports field: green pitch with lines, stands full of fans, floodlights |
| `trenches` | World War trench: dug earth walls, sandbags, barbed wire, smoky grey sky |
| `versailles_hall` | baroque royal palace (Versailles style): hall of mirrors, gold mouldings, chandeliers, marble floor, painted ceiling |
| `renaissance_city` | Renaissance Italian city (Florence/Rome): terracotta dome, stone towers, arcades, piazza with a fountain |
| `cathedral` | cathedral / church interior: tall gothic arches, stained-glass windows, candles, stone pillars, pews |
| `ottoman_palace` | Ottoman palace (Topkapi style): Iznik blue tile walls, pointed arches, domes, carpets, cushions |
| `steppe` | open steppe (Mongol grasslands): endless grass, rolling hills, round felt tents (yurts), horses, huge sky |
| `mughal_fort` | Mughal fort (Red Fort / Lalbagh style): red sandstone walls, white marble domes and chhatris, gardens, water channel |
| `city_1920s` | 1920s city street (Chicago / New York): brick buildings, shop signs, gas street lamps, old cars, newspaper boy corner |
| `chinese_court` | imperial Chinese court (Forbidden City): red lacquered pillars, golden roof beams, dragon throne, lanterns, stone courtyard |
| `war_council` | war tent / council: canvas tent walls, a big map table, banners, candles, weapons rack |
| `bank_vault` | bank vault: steel walls, huge round vault door, deposit boxes, gold bars and cash on shelves |
| `bank_hall` | bank hall: marble columns, counter with glass and tellers' windows, queue posts, ATM |
| `cult_hall` | secret cult hall: dark stone hall, hanging eye banners, altar with candles, ritual circle, pillars, lanterns |
| `shopping_mall` | shopping mall: shiny floor, glass shop fronts with mannequins, escalator, palms, sale banners |
| `supermarket` | supermarket: long shelves full of goods, price signs, checkout, ceiling lights |
| `police_station` | police station: blue-grey walls, wanted posters, evidence board, filing cabinets, desk |
| `prison_cell` | prison cell: concrete walls, small barred window, metal bed; bars in front |
| `hospital_ward` | hospital ward: pale green walls, hospital beds, drip stand, heart monitor, curtain, window |
| `mosque_interior` | mosque interior: tall arches, patterned carpet, hanging lanterns, arched windows |
| `train_station` | railway station platform: a train waiting, departure board, clock, benches, luggage |
| `jewelry_shop` | jewelry shop: dark red walls, glass display cases with necklaces and rings, mirrors, chandelier |
| `warehouse` | warehouse: corrugated metal walls, stacked crates and boxes, forklift, hanging bulbs |
| `night_alley` | dark city alley at night: brick walls, street lamp, garbage bags, graffiti, fire escape, puddles |
| `dining_room` | family dining room at home: dining table with food, family photo, curtains, fridge |
| `village_home` | village home courtyard: mud hut with tin roof, tube well, clay pots, banana trees, hay |
| `museum` | museum gallery: framed paintings, a diamond on a lit pedestal, rope posts, marble floor |
| `market_street` | busy market street / bazar: rows of colourful stalls with fruit, vegetables, spices, fish, cloth and pots, shop signs, hanging lanterns, buildings behind |
| `composed` | a place built from parts (wall/floor/sky + items) when no ready set fits |

Every place also works at `"time"`: day, sunset, night, dawn, storm and with `"weather"`: rain, snow, fog, storm, embers, leaves, petals, fireflies, sandstorm, bubbles.

## Ready-made characters (presets)

| Preset | What it is made of |
|---|---|
| `office_worker` | costume=shirt, top_color=sky, hair=side_part, accessory=tie |
| `businessman` | costume=business, hair=side_part |
| `businesswoman` | costume=business, gender=female, hair=bob |
| `student_boy` | costume=school_uniform, age_group=teen, hair=short, accessory=backpack |
| `student_girl` | costume=school_uniform, age_group=teen, gender=female, hair=ponytail, accessory=backpack |
| `little_boy` | costume=tshirt, age_group=child, hair=spiky, top_color=red |
| `little_girl` | costume=dress, age_group=child, gender=female, hair=ponytail, top_color=pink |
| `grandmother` | costume=saree, age_group=elder, gender=female, hair=bun, hair_color=grey, glasses=True |
| `grandfather` | costume=panjabi, age_group=elder, hair=short, hair_color=white, beard=mustache, glasses=True |
| `teacher` | costume=shirt, top_color=olive, glasses=True, hair=side_part |
| `doctor` | costume=doctor |
| `nurse` | costume=scrubs, gender=female, hair=bun |
| `scientist` | costume=lab_coat, glasses=True, hair=curly |
| `chef` | costume=chef, headwear=chef_hat |
| `waiter` | costume=shirt, top_color=white, accessory=bow_tie |
| `police_officer` | costume=police, headwear=police_cap |
| `firefighter` | costume=firefighter, headwear=hard_hat |
| `builder` | costume=overalls, headwear=hard_hat |
| `farmer` | costume=overalls, headwear=cap, headwear_color=red |
| `news_anchor` | costume=suit, hair=side_part |
| `vlogger` | costume=hoodie, hair=mohawk, hair_color=blue |
| `athlete` | costume=jersey, build=muscular |
| `delivery_rider` | costume=tshirt, top_color=orange, headwear=cap, accessory=bag |
| `detective` | costume=coat, headwear=bowler, top_color=khaki |
| `bengali_village_man` | costume=lungi, skin=brown, beard=stubble |
| `bengali_woman` | costume=saree, gender=female, hair=bun, skin=brown |
| `rickshaw_puller` | costume=lungi, trim_color=green, skin=deep, headwear=headband, headwear_color=red |
| `mughal_emperor` | costume=sherwani, headwear=turban, beard=full, accessory=necklace |
| `mughal_empress` | costume=jama, gender=female, hair=long, headwear=tiara, accessory=necklace |
| `nawab` | costume=sherwani, top_color=cream, headwear=turban, headwear_color=#e8c88a, beard=full |
| `sepoy_1857` | costume=military, top_color=crimson, headwear=turban, headwear_color=white, beard=mustache |
| `caveman` | costume=caveman, hair=long_male, beard=full, build=heavy |
| `cavewoman` | costume=caveman, gender=female, hair=long |
| `egyptian_pharaoh` | costume=shendyt, headwear=nemes, skin=brown |
| `egyptian_queen` | costume=egyptian_dress, gender=female, hair=bob, skin=brown, accessory=necklace |
| `egyptian_worker` | costume=shendyt, skin=brown, hair=buzz |
| `egyptian_priest` | costume=egyptian_dress, hair=bald, skin=brown |
| `roman_soldier` | costume=roman_armor, headwear=roman_helmet, build=muscular |
| `roman_centurion` | costume=roman_armor, headwear=roman_helmet, cape=red, build=muscular |
| `roman_senator` | costume=toga, hair=short, hair_color=grey, age_group=elder |
| `roman_emperor` | costume=toga, trim_color=purple, headwear=laurel, hair=curly |
| `roman_citizen` | costume=tunic, top_color=mustard, hair=curly |
| `gladiator` | costume=tunic, top_color=rust, headwear=greek_helmet, build=muscular |
| `greek_philosopher` | costume=himation, beard=long, hair_color=grey, age_group=elder |
| `greek_hoplite` | costume=greek_armor, headwear=greek_helmet |
| `spartan` | costume=greek_armor, headwear=greek_helmet, cape=red, build=muscular, beard=full |
| `greek_god` | costume=chiton, hair=long_male, hair_color=white, beard=long, build=muscular, aura=divine, skin=light |
| `greek_goddess` | costume=chiton, gender=female, hair=long, hair_color=blonde, headwear=laurel, aura=glow |
| `chinese_emperor` | costume=robe, top_color=yellow, trim_color=red, headwear=crown, beard=long |
| `samurai` | costume=samurai_armor, headwear=kabuto |
| `ninja` | costume=ninja, headwear=ninja_mask |
| `medieval_king` | costume=royal_robe, headwear=crown, beard=full |
| `medieval_queen` | costume=ballgown, gender=female, headwear=tiara, hair=bun, top_color=royal_blue |
| `knight` | costume=knight_armor, headwear=knight_helmet |
| `knight_no_helmet` | costume=knight_armor, beard=stubble |
| `peasant` | costume=peasant |
| `monk` | costume=monk_robe, hair=bald |
| `viking` | costume=viking, headwear=conical_helmet, beard=full, hair=braids, hair_color=red, build=heavy |
| `pirate_captain` | costume=pirate, headwear=pirate_hat, beard=full, accessory=eyepatch |
| `pirate` | costume=tshirt, top_color=white, headwear=bandana |
| `cowboy` | costume=cowboy, headwear=cowboy_hat |
| `sheriff` | costume=cowboy, headwear=cowboy_hat, accessory=medals, beard=mustache |
| `victorian_gentleman` | costume=victorian_suit, headwear=top_hat, beard=mustache |
| `victorian_lady` | costume=victorian_dress, gender=female, hair=bun |
| `explorer` | costume=coat, top_color=khaki, headwear=cowboy_hat, accessory=bag |
| `ww2_soldier` | costume=military, headwear=army_helmet |
| `army_general` | costume=general, headwear=military_cap, accessory=medals, age_group=elder |
| `freedom_fighter` | costume=panjabi, top_color=cream, headwear=headband, headwear_color=red |
| `french_king` | costume=ermine_robe, headwear=periwig, hair_color=dark_brown, top_color=royal_blue, skin=light |
| `french_courtier` | costume=court_coat, headwear=tricorn, top_color=maroon, skin=fair |
| `french_lady` | costume=ballgown, gender=female, hair=bun, hair_color=brown, top_color=pink, accessory=necklace, skin=light |
| `cardinal` | costume=cardinal_robe, headwear=zucchetto, hair=bald, age_group=elder, beard=goatee, hair_color=grey, skin=light |
| `pope` | costume=robe, top_color=white, trim_color=gold, headwear=mitre, age_group=elder, skin=light |
| `napoleon_general` | costume=napoleon_coat, headwear=bicorne, hair=short, skin=fair |
| `french_soldier` | costume=redcoat, top_color=#2f4f8f, headwear=shako, skin=fair |
| `british_redcoat` | costume=redcoat, headwear=tricorn, skin=fair |
| `east_india_officer` | costume=redcoat, headwear=tricorn, accessory=medals, skin=light, beard=mustache |
| `mughal_soldier` | costume=mughal_armor, headwear=spiked_helmet, beard=mustache, skin=brown |
| `rajput_warrior` | costume=mughal_armor, top_color=saffron, headwear=turban, headwear_color=#d9622b, beard=mustache, skin=tan |
| `chinese_minister` | costume=robe, top_color=#2f2f6a, headwear=official_hat, beard=long, age_group=elder, skin=light |
| `chinese_general` | costume=lamellar_armor, headwear=chinese_helmet, beard=mustache, skin=light |
| `chinese_soldier` | costume=lamellar_armor, top_color=#5a2a2a, headwear=chinese_helmet, skin=light |
| `ottoman_sultan` | costume=kaftan, headwear=ottoman_turban, beard=full, skin=tan |
| `janissary` | costume=kaftan, top_color=#2f4f8f, headwear=ottoman_turban, headwear_color=#f4f1ea, beard=mustache, skin=tan |
| `mongol_warrior` | costume=deel, headwear=mongol_hat, beard=mustache, skin=tan |
| `mongol_khan` | costume=deel, top_color=#b8902a, headwear=mongol_hat, beard=long, skin=tan, build=heavy |
| `persian_king` | costume=persian_robe, headwear=persian_cap, beard=long, skin=tan |
| `persian_immortal` | costume=persian_robe, hem=knee, top_color=#4a3a7a, headwear=persian_cap, headwear_color=#efe6d2, beard=full, skin=tan |
| `renaissance_noble` | costume=doublet, headwear=beret, beard=goatee, skin=light |
| `renaissance_lady` | costume=ballgown, gender=female, top_color=emerald, hair=bun, hair_color=auburn, skin=light |
| `tudor_king` | costume=doublet, headwear=beret, beard=full, hair_color=auburn, build=heavy, skin=light |
| `tudor_queen` | costume=tudor_gown, gender=female, headwear=tiara, hair=bun, hair_color=red, skin=fair |
| `tsar` | costume=ermine_robe, top_color=crimson, headwear=crown, beard=long, skin=light |
| `gangster_1920s` | costume=pinstripe_suit, headwear=fedora, skin=fair |
| `con_man` | costume=pinstripe_suit, top_color=#5a4a3a, headwear=fedora, beard=mustache, skin=light |
| `gandhi_like` | costume=dhoti, hair=bald, glasses=True, age_group=elder, skin=brown |
| `astronaut` | costume=astronaut, headwear=astronaut_helmet |
| `astronaut_no_helmet` | costume=astronaut |
| `space_pilot` | costume=spacesuit, headwear=space_visor |
| `cyborg` | costume=cyber, headwear=space_visor, aura=hologram |
| `robot` | species=robot |
| `alien` | species=alien, costume=spacesuit |
| `ghost` | species=ghost |
| `zombie` | species=zombie, costume=shirt, top_color=grey |
| `superhero` | costume=superhero, build=muscular |
| `villain` | costume=superhero, top_color=black, trim_color=crimson, cape=black, aura=dark |
| `wizard` | costume=wizard_robe, headwear=wizard_hat, beard=long, hair_color=white, age_group=elder |
| `witch` | costume=robe, top_color=purple, headwear=witch_hat, gender=female, hair=long |
| `fairy` | costume=fairy, gender=female, accessory=wings, headwear=flower_crown, hair=bun |
| `angel_like` | costume=chiton, accessory=wings, headwear=halo, aura=glow |
| `elf` | costume=tunic, top_color=emerald, hair=long_male, hair_color=blonde, headwear=none |
| `dwarf` | costume=viking, height=0.75, build=heavy, beard=long, hair_color=red, headwear=conical_helmet |
| `santa_like` | costume=robe, top_color=red, headwear=santa_hat, beard=long, hair_color=white, build=heavy |
| `fox_detective` | head=fox, costume=coat, headwear=bowler |
| `bear_chef` | head=bear, costume=chef, headwear=chef_hat |
| `cat_student` | head=cat, costume=school_uniform |
| `owl_teacher` | head=owl, costume=shirt, glasses=True |
| `rabbit_kid` | head=rabbit, costume=tshirt, age_group=child |
| `lion_king` | head=lion, costume=royal_robe, headwear=crown |
| `vendor` | costume=vendor, beard=stubble |
| `shopkeeper` | costume=panjabi, headwear=tupi, accessory=gamchha, top_color=#e8dcc6 |
| `butcher` | costume=tshirt, top_color=#f2efe8, accessory=apron, beard=full |
| `tea_seller_old` | costume=panjabi, headwear=tupi, beard=full, age_group=elder, accessory=gamchha |
| `shopper_man` | costume=shirt, top_pattern=checks |
| `shopper_woman` | gender=female, costume=salwar, top_pattern=floral, hair=bun |
| `security_guard` | costume=security_guard, headwear=police_cap |
| `burglar` | costume=burglar, headwear=beanie, headwear_color=#26262b |
| `thief` | costume=burglar, headwear=beanie, headwear_color=#26262b |
| `cult_member` | costume=cult_robe, headwear=hood, headwear_color=#4a1f3a |
| `cult_leader` | costume=leader_robe, hair=long, beard=full |
| `bank_teller` | costume=shirt, top_color=#e9eef5, accessory=tie |
| `banker` | costume=suit, top_color=#2c3e50 |
| `worshipper` | costume=panjabi, headwear=tupi, top_color=#f2efe8 |
| `traveler` | costume=track_jacket |
| `tea_seller` | costume=panjabi, beard=stubble, accessory=gamchha, top_color=#9fc0d8 |
| `prisoner` | costume=tshirt, top_color=#e07a2a |
| `biker` | costume=leather_jacket |

## Costumes

`sweater`, `shirt`, `tshirt`, `polo`, `hoodie`, `suit`, `uniform`, `kurta`, `panjabi`, `saree`, `salwar`, `dress`, `abaya`, `apron`, `coat`, `school_uniform`, `jersey`, `overalls`, `vest`, `toga`, `tunic`, `roman_armor`, `greek_armor`, `chiton`, `himation`, `shendyt`, `egyptian_dress`, `caveman`, `peasant`, `robe`, `wizard_robe`, `monk_robe`, `royal_robe`, `knight_armor`, `chainmail`, `samurai_armor`, `kimono`, `viking`, `pirate`, `cowboy`, `victorian_suit`, `ballgown`, `victorian_dress`, `sherwani`, `jama`, `lungi`, `military`, `general`, `lab_coat`, `doctor`, `scrubs`, `police`, `firefighter`, `chef`, `business`, `blazer`, `fatua`, `astronaut`, `spacesuit`, `cyber`, `superhero`, `ninja`, `robot_body`, `fairy`, `court_coat`, `ermine_robe`, `doublet`, `tudor_gown`, `cardinal_robe`, `redcoat`, `napoleon_coat`, `mughal_armor`, `lamellar_armor`, `deel`, `kaftan`, `pinstripe_suit`, `persian_robe`, `dhoti`, `burglar`, `security_guard`, `cult_robe`, `leader_robe`, `vendor`, `leather_jacket`, `track_jacket`, `sweater_vest`, `shopkeeper_vest`

## Hats, helmets and headdresses

`none`, `roman_helmet`, `greek_helmet`, `laurel`, `crown`, `tiara`, `nemes`, `turban`, `fez`, `conical_helmet`, `knight_helmet`, `kabuto`, `pirate_hat`, `cowboy_hat`, `top_hat`, `bowler`, `wizard_hat`, `witch_hat`, `chef_hat`, `cap`, `beanie`, `hard_hat`, `police_cap`, `military_cap`, `army_helmet`, `astronaut_helmet`, `space_visor`, `halo`, `horns`, `headband`, `ninja_mask`, `hood`, `graduation_cap`, `bandana`, `santa_hat`, `tupi`, `headscarf`, `flower_crown`, `bicorne`, `tricorn`, `fedora`, `periwig`, `ottoman_turban`, `official_hat`, `mongol_hat`, `shako`, `spiked_helmet`, `zucchetto`, `mitre`, `persian_cap`, `chinese_helmet`, `beret`, `gandhi_cap`

## Animals

`cat`, `kitten`, `dog`, `puppy`, `wolf`, `fox`, `lion`, `tiger`, `leopard`, `bear`, `panda`, `horse`, `zebra`, `unicorn`, `donkey`, `cow`, `goat`, `sheep`, `pig`, `deer`, `camel`, `elephant`, `giraffe`, `rabbit`, `mouse`, `monkey`, `crocodile`, `turtle`, `dragon`, `dinosaur`, `trex`, `parrot`, `owl`, `crow`, `eagle`, `chicken`, `rooster`, `duck`, `pigeon`, `penguin`, `fish`, `shark`, `whale`, `snake`, `butterfly`, `bee`

## Things to hold

Right hand: `phone`, `cup`, `mug`, `pot`, `handi`, `book`, `box`, `sweet_box`, `gift`, `letter`, `newspaper`, `bag`, `flowers`, `tray`, `plate`, `pizza`, `umbrella`, `cane`, `pen`, `money`, `laptop`, `microphone`, `sign`, `sword`, `gladius`, `spear`, `pilum`, `trident`, `lightning`, `staff`, `wand`, `bow`, `torch`, `scroll`, `quill`, `scepter`, `lantern`, `rifle`, `ray_gun`, `energy_sword`, `magnifier`, `map`, `tablet`, `guitar`, `broom`, `basket`, `fishing_rod`, `hammer`, `pickaxe`, `axe`, `club`, `banner`, `flag`, `crystal`, `potion`, `briefcase`, `camera`, `wallet`, `passport`, `document`, `katana`, `dagger`, `musket`, `goblet`, `flashlight`, `crowbar`, `lockpick`, `keys`, `coin`, `cash_bundle`, `money_bag`, `duffel_bag`, `shopping_bags`, `grocery_bag`, `clipboard`, `baton`, `walkie_talkie`, `handcuffs`, `envelope`, `ticket`, `notebook`, `magic_drink`, `bottle`, `water_bottle`, `candle`, `prayer_beads`, `syringe`, `stethoscope`, `ladle`, `spatula`, `kitchen_knife`, `wrench`, `screwdriver`, `shovel`, `rake`, `sickle`, `bucket`, `water_jug`, `football`, `cricket_bat`, `megaphone`, `placard`, `baby`, `ice_cream`, `kite`, `necklace`, `diamond`, `gold_bar`, `remote`, `umbrella_open`

Left hand: `shield`, `shield_round`, `shield_roman`, `shield_greek`, `shield_knight`, `torch`, `lantern`, `book`, `scroll`, `bag`, `flowers`, `basket`

## Props

`tea_glass`, `cup`, `mug`, `kettle`, `sweet_box`, `gift`, `pot`, `handi`, `plate_food`, `bowl`, `book`, `books`, `laptop`, `phone`, `wallet`, `passport`, `document`, `letter`, `plant`, `lamp`, `desk_lamp`, `balloons`, `cake`, `flowers`, `money`, `coins`, `trophy`, `bag`, `suitcase`, `box`, `boxes`, `bottle`, `pizza`, `newspaper`, `tv`, `clock_wall`, `calendar_wall`, `frame`, `door`, `candle`, `sign`, `chair`, `stool`, `table`, `umbrella`, `cane`, `fan`, `scooter`, `rickshaw`, `column`, `broken_column`, `statue`, `amphora`, `throne`, `chariot`, `treasure_chest`, `cannon`, `barrel`, `anchor`, `ship_wheel`, `boat`, `longship`, `sailboat`, `campfire`, `tent`, `cart`, `well`, `haystack`, `fence`, `signpost`, `cactus`, `palm`, `pine`, `tree`, `bush`, `rock`, `crystal`, `cauldron`, `potion`, `magic_book`, `globe`, `telescope`, `hourglass`, `lantern`, `torch_wall`, `banner_standard`, `flag`, `hologram`, `drone`, `flying_car`, `rocket`, `ufo`, `car`, `bicycle`, `computer`, `podium`, `microphone_stand`, `easel`, `obelisk`, `pyramid_small`, `scroll`, `map_table`, `sword_rack`, `chandelier`, `candelabra`, `chessboard`, `goblet`, `mask`, `war_drum`, `yurt`, `crown_cushion`, `painting`, `safe`, `safe_small`, `vault_door`, `gold_bars`, `cash_stack`, `money_bag`, `duffel_bag`, `jewelry_case`, `diamond_pedestal`, `cctv`, `alarm_bell`, `keypad`, `laser_grid`, `wanted_poster`, `police_tape`, `jail_bars`, `police_car`, `handcuffs`, `evidence_board`, `police_desk`, `crowbar_floor`, `lockpick_set`, `ladder`, `rope_coil`, `altar`, `candles_group`, `candle_stand`, `ritual_circle`, `eye_banner`, `incense`, `crystal_ball`, `drink_crate`, `magic_drink`, `donation_box`, `gong`, `prayer_mat`, `leader_chair`, `skull_candle`, `rehal`, `fruit_stall`, `vegetable_crates`, `spice_sacks`, `rice_sacks`, `fish_stall`, `clothes_rack`, `fabric_rolls`, `hanging_lanterns`, `weighing_scale`, `shop_counter`, `goods_shelf`, `sweets_display`, `pottery_stack`, `flower_basket`, `banana_bunch`, `coconut_pile`, `handcart`, `tea_kettle_stove`, `price_board`, `shop_sign`, `cash_box`, `store_front`, `mannequin`, `shopping_bags`, `escalator`, `potted_palm`, `fountain`, `atm`, `bank_counter`, `queue_posts`, `supermarket_shelf`, `shopping_cart`, `checkout`, `piggy_bank`, `coin_stack`, `filing_cabinet`, `water_cooler`, `whiteboard`, `blackboard`, `student_desk`, `bench`, `bookshelf`, `printer`, `office_chair`, `monitor_desk`, `projector_screen`, `conference_table`, `coat_rack`, `school_bag`, `alphabet_chart`, `bed`, `sofa`, `wardrobe`, `fridge`, `stove`, `sink`, `dining_table`, `rug`, `cradle`, `mirror`, `curtain_window`, `ceiling_fan`, `pressure_cooker`, `water_filter`, `floor_cushion`, `tv_stand`, `family_photo`, `hospital_bed`, `iv_drip`, `heart_monitor`, `wheelchair`, `medicine_cabinet`, `pill_bottles`, `xray_board`, `stretcher`, `first_aid`, `street_lamp`, `electric_pole`, `traffic_light`, `bus`, `truck`, `ambulance`, `cng_rickshaw`, `motorbike`, `van`, `bus_stop`, `road_sign`, `dustbin`, `fire_hydrant`, `billboard`, `phone_booth`, `mailbox`, `brick_wall`, `graffiti`, `garbage_bags`, `manhole`, `crates_stack`, `pallet_boxes`, `forklift`, `hanging_bulb`, `oil_drum`, `train`, `platform_edge`, `departure_board`, `suitcase_trolley`, `clock_tower`, `ticket_counter`, `flower_bed`, `grass_tuft`, `bamboo`, `banana_tree`, `paddy_field`, `pond`, `log`, `mushrooms`, `scarecrow`, `hay_cart`, `village_hut`, `tube_well`, `clay_pot_water`, `bird_flock`, `arch_window`, `lantern_hanging`, `minbar_steps`, `burger`, `fruit_bowl`, `water_bottle`, `soda_bottles`, `biryani_pot`, `samosa_plate`, `jalebi_plate`, `tea_cups_tray`, `fish_platter`, `birthday_cake`, `toolbox`, `sack`, `chains`, `padlock`, `notice_board`, `poster`, `loudspeaker`, `stage_spotlight`, `trophy_shelf`, `globe_stand`, `wall_clock_big`, `calendar_big`, `stack_papers`, `fire_barrel`, `thumb_medallion`, `thumb_circle`, `tent_stall`

## Poses, actions, faces

Poses: stand, sit, walk, kneel, sit_ground, lie, float, fly, ride

Actions: idle, talk, show, explain, phone, phone_look, hold, give, point, wave, think, shrug, facepalm, plead_hands, sip_teacup, finger_lecture, lap_clasp, hand_on_chest, phone_ear, over_shoulder_study, celebrate, cheer, drink, cross_arms, write, type, read, cry, cook, serve, clap, hands_up, sleep, nod, shake, walk, run, march, attack, block, salute, bow, present, cast, throw, dig, eat, dance, lift, greet, fly, sword_raise, pray, pull, push, fish, scared_hide, jump

Animal actions: idle, walk, run, sit, lie, sleep, eat, roar, attack, fire, talk, fly

Expressions: neutral, happy, smile, laugh, excited, proud, sad, crying, worried, nervous, scared, surprised, shocked, angry, annoyed, thinking, confused, smug, embarrassed, tired, determined, calm, disgusted, sleeping, love

Emotes: sweat, heart, question, exclaim, idea, anger, zzz, sparkle, music, think, tear, money, clock, check, cross

## Infographics

| Template | Fields |
|---|---|
| `clock` | clock whose hand sweeps forward (lateness, time passing): label, minutes |
| `checklist` | card with rows and check/cross marks: title, items (row labels), states (ok|bad|fix per row) |
| `scale` | balance scale tipping: left_label+left_icon vs right_label+right_icon, tilt (left|right|even = heavier side) |
| `phone_chat` | phone showing a group chat: title (group name), subtitle, messages [{name,text}] (last one is highlighted) |
| `card` | invitation / document card: title, items (2-3 lines), label (small chip) |
| `note` | lined note paper written line by line: title, items (rules / lines) |
| `bricks` | bricks stacking into a pyramid: items (brick labels, 3-8), label (the thing they build) |
| `compare` | wrong vs right answer boxes: question, wrong, right, connector (e.g. 'No'), footer |
| `rating` | big icon + 5 stars + chip: icon, label, number (stars 1-5), subtitle (chip) |
| `chips` | plates/icons with floating speech chips (what people say): title, icons, items (chips) |
| `big_text` | one big centred sentence (use on 'dark' or 'paper'): text, subtitle |
| `counter` | a number counting up: number, label, prefix, suffix |
| `bars` | bar comparison: items (labels) + values |
| `steps` | numbered steps: title, items |
| `list` | bullet list: title, items |
| `timeline` | timeline: items (events) + labels (years) |
| `icon_big` | one big icon with a label chip (door, idea, key ...): icon, label, title |
| `icon_row` | row of 2-5 icons with labels: icons, items |
| `vs` | two columns side by side: left_label, right_label, left_icon, right_icon, items (points, alternating left/right) |
| `quote` | quote card: text, subtitle (author) |
| `title_card` | maroon title / chapter / book card: kicker (author or series), title, number (e.g. LAW 05 / EPISODE 3), subtitle, label (small lead line) |
| `outro_credit` | {kicker, title, subtitle} (subtle editorial book/bias attribution at the end) |
| `lesson_card` | maroon final card: text (the one-line lesson or ending), subtitle (small line), label (follow invite) |
| `map` | animated historical map: title, year, items (highlighted countries/empires of that year) |

## Camera

Shots: wide, medium, close, extreme, establishing. Moves: push_in, pull_out, pan_left, pan_right, drift, static, zoom_punch. Slots (positions): left, right, center, far_left, far_right, center_left, center_right.

## Sound effects

whoosh, swoosh_down, glass_break, impact, knock, footsteps, thud, sub_thud, paper_slide, pen_scribble, teacup_clink, red_mark, door_creak, pop, ding, chime, riser, typing, shutter, click, heartbeat, boing, record_scratch, beep, glitch, buzz, tick, applause - plus your own files in `assets/sfx/` (matched by file name).
