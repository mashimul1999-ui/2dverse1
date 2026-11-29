/*
 * PLACES (v5): more backgrounds, each one COMPOSED from the item library, so a bank vault really has a vault door,
 * a cult hall really has an altar, banners and candles, a market street has stalls with goods, and so on.
 *
 * Also the "composed" set: when a story needs a place we do not have, the director describes it with
 *   set = { name: "composed", kind: "indoor"|"outdoor"|"street", wall, floor, window: true, dressing: [...] }
 * and it is built here from a wall/floor/sky base plus library items (the dressing).
 */
(function () {
  const { shade, S, f, rng } = FS.util;
  const { bigRect, floor, buildings, tree, windowFrame, G } = FS.sets.helpers;
  const R = FS.sets.register;
  const SL = { left: 790, right: 1210, center: 1000, far_left: 560, far_right: 1440, center_left: 880, center_right: 1120 };
  const info = (label, extra = {}) => Object.assign({ slots: SL, label }, extra);
  const item = (kind, x, ctx, o = {}) => FS.props.draw(Object.assign({ kind, x }, o), ctx);
  const at = (svg, x, y, sc = 1, op = 1) => S.g(svg, { transform: `translate(${f(x)},${f(y)}) scale(${f(sc)})`, opacity: op });
  const lib = (kind, P, ctx, o = {}) => (FS.lib.draw[kind] ? FS.lib.draw[kind](P, ctx.T, o) : "");
  /** a plain wall with a skirting board and a soft band (indoor rooms) */
  const wall = (c, opts = {}) => bigRect(c) + (opts.band !== false ? S.rect(-1200, G - 420, 4400, 26, shade(c, -0.06)) : "") +
    (opts.panel ? S.rect(-1200, G - 400, 4400, 400, shade(c, -0.05)) : "") + S.rect(-1200, G - 30, 4400, 30, shade(c, -0.18));
  const sky = (top, bottom) => {
    const id = "psky" + Math.round(Math.random() * 1e9);
    return `<defs><linearGradient id="${id}" x1="0" y1="-1600" x2="0" y2="${G}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="${top}"/><stop offset="1" stop-color="${bottom}"/></linearGradient></defs>` +
      S.rect(-1200, -1600, 4400, 5000, `url(#${id})`);
  };
  const column = (x, c, h = 900) => S.rect(x - 40, G - h, 80, h, c) + S.rect(x - 56, G - h - 30, 112, 34, shade(c, -0.06)) + S.rect(x - 56, G - 40, 112, 40, shade(c, -0.06)) +
    [-20, 0, 20].map((d) => S.line(x + d, G - h + 10, x + d, G - 44, shade(c, -0.08), 3)).join("");

  // ---------------------------------------------------------------- bank vault: steel room, round vault door, gold, deposit boxes
  R("bank_vault", info("bank vault: steel walls, huge round vault door, deposit boxes, gold bars and cash on shelves", { dark: true }), (P, ctx) => {
    let s = wall("#4a535c", { band: false }) + floor(P, "#3b434b", "#46505a");
    for (let r = 0; r < 6; r++) for (let c = 0; c < 9; c++) s += S.rect(150 + c * 74, 500 + r * 74, 66, 66, "#7d868e", { rx: 4, stroke: "#5d6872", "stroke-width": 2 }) + S.circ(183 + c * 74, 533 + r * 74, 6, "#c9cfd4");
    s += at(lib("vault_door", P, ctx), 1430, G, 1);
    s += at(lib("gold_bars", P, ctx), 520, G, 1) + at(lib("cash_stack", P, ctx), 330, G, 1) + at(lib("money_bag", P, ctx), 1150, G, 1);
    s += S.glow(1000, 300, 700, "#cfe6ff", 0.18);
    return s;
  });
  // ---------------------------------------------------------------- bank hall
  R("bank_hall", info("bank hall: marble columns, counter with glass and tellers' windows, queue posts, ATM", { counter: { x: 1000, h: 280 } }), (P, ctx) => {
    let s = wall("#e9e4da", { panel: true }) + floor(P, "#dcd5c8", "#cfc6b6");
    s += column(250, "#f1ece2") + column(1750, "#f1ece2");
    s += at(lib("wall_clock_big", P, ctx), 1000, G - 200, 0.9) + at(lib("atm", P, ctx), 1600, G, 1) + at(lib("potted_palm", P, ctx), 420, G, 1);
    s += S.rect(560, 240, 880, 90, "#2f6f5a", { rx: 8 }) + `<text x="1000" y="300" font-size="54" font-weight="700" text-anchor="middle" fill="#f4ecdd" font-family="Lora,serif">NATIONAL BANK</text>`;
    if (!(ctx.spec.props || []).some((p) => p.kind === "bank_counter")) s += at(lib("bank_counter", P, ctx), 1000, G - 20, 1, 1);
    return s;
  }, (P, ctx) => at(lib("queue_posts", P, ctx), 1000, G + 120, 0.9));
  // ---------------------------------------------------------------- cult hall
  R("cult_hall", info("secret cult hall: dark stone hall, hanging eye banners, altar with candles, ritual circle, pillars, lanterns", { dark: true }), (P, ctx) => {
    let s = wall("#3a2a40", { band: false }) + floor(P, "#2e2234", "#3a2c42", { tiles: false });
    const r = rng(41);
    for (let i = 0; i < 40; i++) s += S.rect(-200 + (i % 10) * 260 + (Math.floor(i / 10) % 2) * 130, 300 + Math.floor(i / 10) * 160, 250, 150, shade("#3a2a40", (r() - 0.5) * 0.08), { opacity: 0.6 });
    s += column(260, "#5a4a5e", 1000) + column(1740, "#5a4a5e", 1000);
    s += at(lib("eye_banner", P, ctx), 620, G, 1) + at(lib("eye_banner", P, ctx), 1380, G, 1);
    s += at(lib("altar", P, ctx), 1000, G - 40, 1);
    s += at(lib("candle_stand", P, ctx), 420, G, 1) + at(lib("candle_stand", P, ctx), 1580, G, 1);
    s += at(lib("ritual_circle", P, ctx), 1000, G + 60, 1.2);
    s += S.glow(1000, G - 300, 700, "#ffb060", 0.22);
    return s;
  });
  // ---------------------------------------------------------------- shopping mall
  R("shopping_mall", info("shopping mall: shiny floor, glass shop fronts with mannequins, escalator, palms, sale banners"), (P, ctx) => {
    let s = wall("#efe9df", { band: false }) + floor(P, "#e9e4da", "#ddd6c8");
    s += S.rect(-1200, 0, 4400, 60, "#d8d0c2") + S.rect(-1200, 60, 4400, 16, "#c9c0b0");
    s += at(lib("store_front", P, ctx, { label: "FASHION", color: "#c94a20" }), 380, G, 0.95) + at(lib("store_front", P, ctx, { label: "SHOES", color: "#2f6f8f" }), 960, G, 0.95) +
      at(lib("store_front", P, ctx, { label: "PHONES", color: "#4c8a5a" }), 1540, G, 0.95);
    s += at(lib("escalator", P, ctx), 1950, G, 1) + at(lib("potted_palm", P, ctx), 670, G, 1) + at(lib("potted_palm", P, ctx), 1250, G, 1);
    s += S.rect(700, 130, 600, 70, "#d0402a", { rx: 10 }) + `<text x="1000" y="180" font-size="44" font-weight="700" text-anchor="middle" fill="#fff" font-family="Lora,serif">BIG SALE 50% OFF</text>`;
    return s;
  });
  // ---------------------------------------------------------------- supermarket
  R("supermarket", info("supermarket: long shelves full of goods, price signs, checkout, ceiling lights"), (P, ctx) => {
    let s = wall("#f1ede4", { band: false }) + floor(P, "#e6e1d6", "#d8d2c4");
    [260, 640, 1360, 1740].forEach((x, i) => { s += at(lib("supermarket_shelf", P, ctx, { seed: 31 + i }), x, G, 1); });
    s += at(lib("checkout", P, ctx), 1000, G, 0.9);
    for (let x = 200; x < 1900; x += 300) s += S.rect(x - 80, 120, 160, 16, "#fffbe8", { rx: 8 }) + S.glow(x, 140, 160, "#fffbe8", 0.25);
    return s;
  });
  // ---------------------------------------------------------------- police station
  R("police_station", info("police station: blue-grey walls, wanted posters, evidence board, filing cabinets, desk", { table: { x: 1250, w: 380, h: 210 } }), (P, ctx) => {
    let s = wall("#c9d2d8", { panel: true }) + floor(P, "#b8c0c6", "#a9b1b8");
    s += at(lib("evidence_board", P, ctx), 1000, G, 0.95) + at(lib("wanted_poster", P, ctx), 520, G, 1) + at(lib("wanted_poster", P, ctx), 680, G - 40, 0.9);
    s += at(lib("filing_cabinet", P, ctx), 260, G, 1) + at(lib("filing_cabinet", P, ctx), 1720, G, 1) + at(lib("water_cooler", P, ctx), 1560, G, 1);
    s += S.rect(860, 260, 280, 70, "#2c3e66", { rx: 6 }) + `<text x="1000" y="308" font-size="40" font-weight="700" text-anchor="middle" fill="#f4ecdd" font-family="Lora,serif">POLICE</text>`;
    return s;
  }, (P, ctx) => at(lib("police_desk", P, ctx), 1250, G, 1));
  // ---------------------------------------------------------------- prison cell
  R("prison_cell", info("prison cell: concrete walls, small barred window, metal bed; bars in front", { dark: true }), (P, ctx) => {
    let s = wall("#6a6e70", { band: false }) + floor(P, "#55595b", "#606466", { tiles: false });
    s += S.rect(880, 420, 240, 160, "#2b3047") + [910, 950, 990, 1030, 1070].map((x) => S.rect(x, 420, 10, 160, "#3a3f46")).join("") + S.glow(1000, 500, 300, "#cfe6ff", 0.2);
    s += S.rect(1300, G - 170, 420, 30, "#7d868e") + S.rect(1310, G - 210, 400, 44, "#c9c0b0", { rx: 10 }) + S.rect(1310, G - 140, 14, 140, "#4a4f55") + S.rect(1696, G - 140, 14, 140, "#4a4f55");
    return s;
  }, (P, ctx) => (ctx.spec.set || {}).bars === false ? "" : at(lib("jail_bars", P, ctx), 1000, G + 60, 1.25, 0.9));
  // ---------------------------------------------------------------- hospital ward
  R("hospital_ward", info("hospital ward: pale green walls, hospital beds, drip stand, heart monitor, curtain, window"), (P, ctx) => {
    let s = wall("#dfeae6", { panel: true }) + floor(P, "#e6ebe8", "#d5dcd8");
    s += at(lib("curtain_window", P, ctx), 1000, G, 1);
    s += at(lib("hospital_bed", P, ctx), 1420, G, 1) + at(lib("iv_drip", P, ctx), 1180, G, 1) + at(lib("heart_monitor", P, ctx), 1700, G, 1);
    s += S.rect(260, G - 760, 14, 760, "#c9cfd4") + S.path(`M180,${G - 740} Q230,${G - 400} 190,${G - 40} L380,${G - 40} Q340,${G - 400} 380,${G - 740} Z`, "#9fc9c0", { opacity: 0.9 });
    s += at(lib("medicine_cabinet", P, ctx), 620, G, 0.9);
    return s;
  });
  // ---------------------------------------------------------------- mosque interior (architecture only)
  R("mosque_interior", info("mosque interior: tall arches, patterned carpet, hanging lanterns, arched windows"), (P, ctx) => {
    let s = wall("#efe6d4", { band: false }) + floor(P, "#7a2a30", "#8a3a3a", { tiles: false });
    for (let x = -100; x < 2200; x += 360) s += S.path(`M${x},${G} L${x},${G - 700} Q${x + 180},${G - 1000} ${x + 360},${G - 700} L${x + 360},${G}`, "none", { stroke: "#d8c49c", "stroke-width": 30 });
    s += [600, 1000, 1400].map((x) => at(lib("arch_window", P, ctx), x, G - 60, 0.9)).join("") + [400, 800, 1200, 1600].map((x) => at(lib("lantern_hanging", P, ctx), x, G + 120, 1)).join("");
    for (let y = G + 60; y < G + 900; y += 120) s += S.line(-1200, y, 3200, y, "#c9a06a", 4, { opacity: 0.5 });
    return s;
  });
  // ---------------------------------------------------------------- train station
  R("train_station", info("railway station platform: a train waiting, departure board, clock, benches, luggage"), (P, ctx) => {
    let s = sky("#dfe7ea", "#eef1ee") + S.rect(-1200, -200, 4400, 140, "#5d6872");
    for (let x = -200; x < 2400; x += 400) s += S.rect(x - 14, -60, 28, G + 60, "#6f7880");
    s += at(lib("train", P, ctx), 1000, G - 120, 1) + S.rect(-1200, G - 120, 4400, 120, "#9aa3ab");
    s += at(lib("departure_board", P, ctx), 1000, G - 300, 0.9) + floor(P, "#c9c4b8", "#bab4a6") + at(lib("platform_edge", P, ctx), 1000, G + 6, 1);
    s += at(lib("bench", P, ctx), 360, G, 1) + at(lib("suitcase_trolley", P, ctx), 1640, G, 1);
    return s;
  });
  // ---------------------------------------------------------------- jewelry shop
  R("jewelry_shop", info("jewelry shop: dark red walls, glass display cases with necklaces and rings, mirrors, chandelier", { counter: { x: 1000, h: 260 } }), (P, ctx) => {
    let s = wall("#5a1f2a", { panel: true }) + floor(P, "#3a2a2a", "#4a3434");
    s += at(lib("mirror", P, ctx), 500, G, 1) + at(lib("mirror", P, ctx), 1500, G, 1) + at(lib("diamond_pedestal", P, ctx), 1760, G, 0.9);
    s += (FS.props.KINDS.includes("chandelier") ? item("chandelier", 1000, ctx, { y: 230 }) : "");
    if (!(ctx.spec.props || []).some((p) => p.kind === "jewelry_case")) s += at(lib("jewelry_case", P, ctx), 1000, G, 1.3);
    return s;
  });
  // ---------------------------------------------------------------- warehouse
  R("warehouse", info("warehouse: corrugated metal walls, stacked crates and boxes, forklift, hanging bulbs", { dark: true }), (P, ctx) => {
    let s = wall("#5d6872", { band: false }) + floor(P, "#4a4f55", "#55595d", { tiles: false });
    for (let x = -1200; x < 3200; x += 40) s += S.line(x, -1600, x, G, "#4f5a64", 6, { opacity: 0.5 });
    s += at(lib("crates_stack", P, ctx), 300, G, 1.2) + at(lib("pallet_boxes", P, ctx), 1700, G, 1.1) + at(lib("forklift", P, ctx), 1400, G, 1) + at(lib("oil_drum", P, ctx), 560, G, 1);
    s += [600, 1000, 1400].map((x) => at(lib("hanging_bulb", P, ctx), x, G + 200, 1)).join("");
    return s;
  });
  // ---------------------------------------------------------------- night alley
  R("night_alley", info("dark city alley at night: brick walls, street lamp, garbage bags, graffiti, fire escape, puddles", { dark: true }), (P, ctx) => {
    let s = sky("#141a33", "#2a3050") + FS.sets.helpers.buildings(Object.assign({}, P, { building: "#2a2f45", building2: "#30354d", window: "#3a4060" }), 9, 160, { night: true });
    s += at(lib("brick_wall", P, ctx), 400, G, 1.6) + at(lib("brick_wall", P, ctx), 1650, G, 1.6) + at(lib("graffiti", P, ctx), 400, G, 1);
    s += S.path("M1500,300 L1800,300 M1500,450 L1800,450 M1500,600 L1800,600", "none", { stroke: "#20232f", "stroke-width": 10 }) + S.path("M1520,300 L1780,450 M1520,450 L1780,600", "none", { stroke: "#20232f", "stroke-width": 6 });
    s += floor(P, "#272b3b", "#2f3446", { tiles: false }) + S.ell(800, G + 120, 160, 20, "#3a4a70", { opacity: 0.6 }) + S.ell(1300, G + 220, 120, 14, "#3a4a70", { opacity: 0.6 });
    s += at(lib("street_lamp", P, ctx), 1180, G, 1) + at(lib("garbage_bags", P, ctx), 1640, G, 1) + at(lib("dustbin", P, ctx), 1780, G, 1);
    return s;
  });
  // ---------------------------------------------------------------- dining room (home)
  R("dining_room", info("family dining room at home: dining table with food, family photo, curtains, fridge", { table: { x: 1000, w: 480, h: 200 }, seat: "chair", seatY: 168 }), (P, ctx) => {
    let s = wall("#efe2cf", { panel: true }) + floor(P, "#d8c4a6", "#c9b494");
    s += at(lib("curtain_window", P, ctx), 1000, G, 1) + at(lib("family_photo", P, ctx), 520, G, 1) + at(lib("fridge", P, ctx), 1680, G, 1) + at(lib("wall_clock_big", P, ctx), 1400, G + 40, 0.8);
    return s;
  }, (P, ctx) => (ctx.spec.set || {}).table === false ? "" : at(lib("dining_table", P, ctx), 1000, G + 10, 1));
  // ---------------------------------------------------------------- village home courtyard
  R("village_home", info("village home courtyard: mud hut with tin roof, tube well, clay pots, banana trees, hay", { }), (P, ctx) => {
    let s = sky("#cfe3ea", "#f1ead6") + FS.sets.helpers.tree(P, 150, G, 1.1, ctx.T);
    s += at(lib("banana_tree", P, ctx), 1820, G, 1) + at(lib("village_hut", P, ctx), 1000, G - 10, 1.4);
    s += floor(P, "#c9b48a", "#bba57a", { tiles: false }) + at(lib("tube_well", P, ctx), 520, G, 1) + at(lib("clay_pot_water", P, ctx), 620, G, 1) + at(lib("hay_cart", P, ctx), 1550, G, 0.8);
    return s;
  });
  // ---------------------------------------------------------------- museum
  R("museum", info("museum gallery: framed paintings, a diamond on a lit pedestal, rope posts, marble floor"), (P, ctx) => {
    let s = wall("#ece6da", { panel: true }) + floor(P, "#e2dbcc", "#d2c9b6");
    if (FS.props.KINDS.includes("painting")) s += [500, 1500].map((x) => item("painting", x, ctx, { y: G - 380 })).join("");
    s += at(lib("diamond_pedestal", P, ctx), 1000, G, 1) + at(lib("queue_posts", P, ctx), 1000, G + 40, 0.8) + S.glow(1000, G - 700, 400, "#fff6d8", 0.3);
    return s;
  });
  // ---------------------------------------------------------------- market street (a bazaar you can recognise: stalls, goods, signs)
  R("market_street", info("busy market street / bazar: rows of colourful stalls with fruit, vegetables, spices, fish, cloth and pots, shop signs, hanging lanterns, buildings behind"), (P, ctx) => {
    let s = sky("#e8dcc6", "#f1e8d6") + FS.sets.helpers.buildings(P, 3, 60);
    s += at(lib("hanging_lanterns", P, ctx), 1000, G - 120, 0.9);
    // the far row of stalls (smaller = further away)
    const far = [["tent_stall", 120, { color: "#c0392b" }], ["spice_sacks", 420], ["fruit_stall", 700, { color: "#2f6f8f" }], ["pottery_stack", 940], ["tent_stall", 1220, { color: "#4c8a5a" }],
                 ["fabric_rolls", 1500], ["fruit_stall", 1800, { color: "#d8a54a" }], ["vegetable_crates", 2050]];
    far.forEach(([k, x, o]) => { s += at(lib(k, P, ctx, o || {}), x, G - 150, 0.62); });
    s += at(lib("shop_sign", P, ctx, { label: "রহিম স্টোর", color: "#2f6f5a" }), 1220, G - 140, 0.45) + at(lib("clothes_rack", P, ctx), 1220, G - 150, 0.5);
    s += S.rect(-1200, G - 150, 4400, 150, "#d4c4a0") + S.rect(-1200, G - 154, 4400, 8, "#c4b48e");
    s += floor(P, "#d9caa8", "#cdbd98", { tiles: false });
    return s;
  });

  // ---------------------------------------------------------------- composed: any place, from a base + dressing
  R("composed", info("a place built from parts (wall/floor/sky + items) when no ready set fits"), (P, ctx) => {
    const o = ctx.spec.set || {};
    const kind = o.kind || "indoor";
    let s = "";
    if (kind === "outdoor") s = sky(o.sky || "#d8e6ea", o.horizon || "#f1ead6") + (o.hills !== false ? S.path(`M-1200,${G - 200} Q-400,${G - 420} 400,${G - 260} Q1200,${G - 120} 2000,${G - 300} Q2600,${G - 400} 3200,${G - 200} L3200,${G} L-1200,${G} Z`, o.hill || "#a9c08a") : "") +
      floor(P, o.floor || "#b8c88f", shade(o.floor || "#b8c88f", -0.06), { tiles: false });
    else if (kind === "street") s = sky(o.sky || "#e3e6e2", o.horizon || "#f1ece2") + FS.sets.helpers.buildings(P, o.seed || 5, 140, { night: ctx.spec.time === "night" }) + floor(P, o.floor || "#c9c4b8", "#bab4a6", { tiles: false });
    else {
      s = wall(o.wall || "#e9e2d4", { panel: o.panel !== false }) + floor(P, o.floor || "#d8cdb8", shade(o.floor || "#d8cdb8", -0.06), { tiles: o.tiles !== false });
      if (o.window !== false) s += at(lib("curtain_window", P, ctx), o.window_x || 1000, G, 0.85);
      // a lived-in room: if the plan put nothing on the walls, a clock, a calendar and a family photo (further back = smaller)
      const wallThings = (ctx.spec.props || []).some((p) => FS.lib.PLANE[p.kind] === "wall");
      if (!wallThings && o.decor !== false) s += at(lib("wall_clock_big", P, ctx), 1380, G - 40, 0.8) + at(lib("calendar_big", P, ctx), 560, G - 40, 0.8) +
        at(lib("family_photo", P, ctx), 1560, G - 40, 0.8);
      s += S.rect(-1200, G - 26, 4400, 26, shade(o.wall || "#e9e2d4", -0.25));
    }
    if (o.sign) s += S.rect(760, 150, 480, 80, "#2f6f5a", { rx: 8 }) + `<text x="1000" y="205" font-size="44" font-weight="700" text-anchor="middle" fill="#f4ecdd" font-family="'Hind Siliguri',Lora,serif">${FS.util.esc(o.sign)}</text>`;
    return s;
  });
})();
