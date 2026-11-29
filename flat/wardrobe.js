/*
 * Wardrobe: costumes for every era and genre, headwear, capes, auras and small accessories.
 * Everything is drawn in a character's local space (facing right, feet at y = 0, hips at hipY < 0).
 *
 *   FS.wardrobe.costume(name) -> recipe { main, sleeves, legs, hem, shoes, skinTorso, front(c), back(c) ... }
 *   FS.wardrobe.headwear(name, R, T) -> SVG string in head space (head centre 0,0; face looks to +x)
 */
(function () {
  const { shade, S, f } = FS.util;
  const W = (FS.wardrobe = {});

  const METAL = "#b6bcc2", BRONZE = "#c4913f", GOLD = "#d9aa45", LEATHER = "#7a5232", WHITE = "#f1ece1";

  // helpers used by costume overlays -------------------------------------------------
  const bands = (c, x0, x1, y0, y1, n, color, w = 3) => {
    let s = "";
    for (let i = 1; i < n; i++) { const y = y0 + ((y1 - y0) * i) / n; s += S.line(x0, y, x1, y, color, w, { opacity: 0.7 }); }
    return s;
  };
  const belt = (c, color, buckle) => S.rect(-c.hw + 2, c.hipY - 6, c.hw * 2 + 2, 14, color, { rx: 4 }) +
    (buckle ? S.rect(c.hw * 0.35 + c.lean * 0.5, c.hipY - 8, 18, 18, buckle, { rx: 3 }) : "");
  const collarUsekh = (c) => {
    const x = 18 + c.lean, y = c.shY - 4;
    return S.path(`M${x - 34},${y} Q${x},${y + 46} ${x + 34},${y} Q${x},${y + 20} ${x - 34},${y} Z`, "#2f6f9f") +
      S.path(`M${x - 28},${y + 4} Q${x},${y + 32} ${x + 28},${y + 4}`, "none", { stroke: GOLD, "stroke-width": 5 }) +
      S.path(`M${x - 32},${y + 2} Q${x},${y + 40} ${x + 32},${y + 2}`, "none", { stroke: "#c9563a", "stroke-width": 3 });
  };
  const drape = (c, color, w = 22) => S.path(`M${16 + c.lean},${c.shY - 4} Q${-4},${(c.shY + c.hipY) / 2} ${-c.hw + 4},${c.hipY + 20}`,
    "none", { stroke: color, "stroke-width": w, "stroke-linecap": "round", opacity: 0.95 });
  const buttons = (c, x, y0, n, color, gap = 16) => { let s = ""; for (let i = 0; i < n; i++) s += S.circ(x, y0 + i * gap, 3, color); return s; };

  /** Costume recipes. main = main colour (top_color overrides), trim = second colour (trim_color overrides). */
  const C = {
    // ---- everyday --------------------------------------------------------------
    sweater: { main: "#2f5f5a", front: (c) => S.path(`M${4 + c.lean},${c.shY - 6} Q${20 + c.lean},${c.shY + 10} ${34 + c.lean},${c.shY - 6}`, "none", { stroke: c.mainD, "stroke-width": 5, opacity: 0.5 }) },
    shirt: { main: "#7fa7c9", collar: true },
    tshirt: { main: "#4f6f8f", sleeves: "short" },
    polo: { main: "#c9a24a", sleeves: "short", collar: true },
    hoodie: { main: "#6a4f7f", front: (c) => S.path(`M${-c.hw + 10},${c.shY + 4} Q${-c.hw - 10},${c.shY - 40} ${-c.hw + 30},${c.shY - 30}`, "none", { stroke: c.mainD, "stroke-width": 14, "stroke-linecap": "round" }) },
    suit: { main: "#33333a", collar: "suit", tie: true },
    uniform: { main: "#4f6f8f", collar: true },
    kurta: { main: "#e9e2d0", hem: "thigh", front: (c) => S.line(26 + c.lean, c.shY - 4, 24 + c.lean, c.shY + 52, c.mainD, 3) + buttons(c, 29 + c.lean, c.shY + 12, 3, c.mainD, 14) },
    panjabi: { main: "#f2efe8", hem: "knee", front: (c) => S.line(26 + c.lean, c.shY - 4, 24 + c.lean, c.shY + 52, c.mainD, 3) + buttons(c, 29 + c.lean, c.shY + 12, 3, c.mainD, 14) },
    saree: { main: "#7a2e3a", trim: "#d8a54a", legs: "robe", hem: "ankle", sleeves: "short", front: (c) => S.path(`M${c.hw - 4},${c.shY} L${-c.hw + 6},${c.hipY - 10} L${-c.hw + 30},${c.hipY} L${c.hw + 6},${c.shY + 40} Z`, c.trim, { opacity: 0.85 }), skirtBand: true },
    salwar: { main: "#d9622b", hem: "knee", trim: "#f2e3c4", front: (c) => drape(c, c.trim, 16) },
    dress: { main: "#4c7a52", legs: "skirt", hem: "knee" },
    abaya: { main: "#2b2b30", legs: "robe", hem: "ankle" },
    apron: { main: "#7fa7c9", trim: "#f4efe6", front: (c) => S.path(`M${-4},${c.shY + 26} L${c.hw - 2},${c.shY + 26} L${c.hw + 8},${c.hipY + 60} L${-8},${c.hipY + 60} Z`, c.trim) },
    coat: { main: "#5a4a3e", hem: "thigh", front: (c) => S.line(24 + c.lean, c.shY, 22 + c.lean, c.tb, c.mainD, 3) + buttons(c, 30 + c.lean, c.shY + 20, 4, c.mainD, 22) },
    school_uniform: { main: "#f2efe8", pants: "#26304a", collar: true, tie: true, tieColor: "#26304a" },
    jersey: { main: "#b8402e", sleeves: "short", front: (c) => `<text x="${f(c.hw * 0.1)}" y="${f(c.shY + 70)}" font-size="34" font-weight="700" fill="#fff" font-family="Lora,serif" text-anchor="middle">10</text>` },
    overalls: { main: "#c9a24a", pants: "#4f6f8f", front: (c) => S.rect(-c.hw * 0.6, c.shY + 40, c.hw * 1.3, c.hipY - c.shY - 30, "#4f6f8f", { rx: 6 }) + S.line(-c.hw * 0.5, c.shY, -c.hw * 0.4, c.shY + 44, "#4f6f8f", 7) + S.line(c.hw * 0.5, c.shY, c.hw * 0.55, c.shY + 44, "#4f6f8f", 7) },
    vest: { main: "#f2efe8", sleeves: "none" },
    // ---- ancient world ----------------------------------------------------------
    toga: { main: WHITE, trim: "#7b2d5c", legs: "robe", hem: "ankle", sleeves: "short", shoes: "sandals",
            front: (c) => drape(c, shade(c.main, -0.08), 30) + drape(c, c.trim, 6) },
    tunic: { main: "#b5452f", legs: "bare", hem: "knee", sleeves: "short", shoes: "sandals", front: (c) => belt(c, LEATHER) },
    roman_armor: { main: "#a7342b", legs: "bare", hem: "knee", sleeves: "short", shoes: "sandals",
      front: (c) => {
        let s = S.path(`M${-c.hw + 4},${c.hipY - 4} L${-c.hw + 2},${c.shY + 26} Q${-c.hw + 6},${c.shY + 6} ${-c.hw + 28},${c.shY + 4} L${c.hw - 18},${c.shY + 4} Q${c.hw + 4},${c.shY + 8} ${c.hw + 4},${c.shY + 34} L${c.hw + 2},${c.hipY - 4} Z`, METAL);
        s += bands(c, -c.hw + 2, c.hw + 4, c.shY + 30, c.hipY - 4, 6, shade(METAL, -0.3), 3);
        s += S.path(`M${-c.hw + 4},${c.shY + 30} Q${-c.hw + 10},${c.shY - 10} ${c.hw * 0.2},${c.shY + 4}`, "none", { stroke: shade(METAL, -0.1), "stroke-width": 16, "stroke-linecap": "round" });
        for (let i = 0; i < 7; i++) s += S.rect(-c.hw + 6 + i * ((c.hw * 2 - 8) / 7), c.hipY - 2, (c.hw * 2 - 8) / 7 - 3, 42, LEATHER, { rx: 3 });
        return s + belt(c, shade(LEATHER, -0.2), GOLD);
      } },
    greek_armor: { main: WHITE, legs: "bare", hem: "knee", sleeves: "short", shoes: "sandals", greaves: BRONZE,
      front: (c) => S.path(`M${-c.hw + 4},${c.hipY} L${-c.hw + 2},${c.shY + 24} Q${0},${c.shY - 2} ${c.hw + 4},${c.shY + 30} L${c.hw + 6},${c.hipY} Z`, BRONZE) +
        S.path(`M${c.hw * 0.1},${c.shY + 40} q${c.hw * 0.4},20 ${c.hw * 0.8},0 M${c.hw * 0.1},${c.shY + 70} q${c.hw * 0.4},12 ${c.hw * 0.8},0`, "none", { stroke: shade(BRONZE, -0.3), "stroke-width": 3 }) +
        belt(c, shade(BRONZE, -0.25)) },
    chiton: { main: "#f2eee4", trim: GOLD, legs: "robe", hem: "ankle", sleeves: "none", shoes: "sandals",
      front: (c) => belt(c, c.trim) + S.line(4, c.hipY + 20, -6, -40, c.mainD, 3, { opacity: 0.5 }) + S.line(c.hw * 0.6, c.hipY + 20, c.hw * 0.8, -40, c.mainD, 3, { opacity: 0.5 }) },
    himation: { main: "#e8e0cc", trim: "#4f6f8f", legs: "robe", hem: "ankle", sleeves: "short", shoes: "sandals", front: (c) => drape(c, c.trim, 34) },
    shendyt: { main: "#f4f0e6", skinTorso: true, legs: "bare", hem: "knee", sleeves: "none", shoes: "sandals",
      front: (c) => collarUsekh(c) + belt(c, GOLD) + bands(c, 0, 0, 0, 0, 0, "") },
    egyptian_dress: { main: "#f4f0e6", legs: "robe", hem: "ankle", sleeves: "none", shoes: "sandals", front: (c) => collarUsekh(c) + belt(c, GOLD) },
    caveman: { main: "#b08a52", legs: "bare", hem: "thigh", sleeves: "none", shoes: "bare", skinTorso: true,
      front: (c) => S.path(`M${c.hw},${c.shY + 6} L${-c.hw - 4},${c.hipY - 40} L${-c.hw},${c.hipY + 60} L${c.hw + 6},${c.hipY + 56} L${c.hw + 6},${c.shY + 20} Z`, c.main) +
        [[-10, -20], [14, 10], [-20, 40], [20, 60]].map(([x, y]) => S.ell(x, c.hipY + y - 40, 7, 5, shade(c.main, -0.3))).join("") },
    // ---- medieval & world history -----------------------------------------------
    peasant: { main: "#8a6a45", hem: "thigh", pants: "#5a4a3e", shoes: "shoes", front: (c) => belt(c, "#c9a24a") },
    robe: { main: "#5b3f7a", legs: "robe", hem: "ankle", sleeves: "wide", front: (c) => belt(c, "#c9a24a") + S.line(20 + c.lean, c.shY + 6, 20, c.hipY + 40, c.mainD, 3, { opacity: 0.5 }) },
    wizard_robe: { main: "#2f3f7f", trim: "#e2c25a", legs: "robe", hem: "ankle", sleeves: "wide",
      front: (c) => belt(c, c.trim) + [[-20, 40], [16, 80], [-6, 130], [20, 170], [-24, 200]].map(([x, y]) => S.circ(x, c.shY + y, 4, c.trim)).join("") },
    monk_robe: { main: "#d9862b", legs: "robe", hem: "ankle", sleeves: "none", front: (c) => drape(c, shade(c.main, -0.12), 30) },
    royal_robe: { main: "#7a1f2e", trim: GOLD, legs: "robe", hem: "ankle", sleeves: "long", cape: true,
      front: (c) => S.line(18 + c.lean, c.shY + 4, 16, c.hipY + 80, c.trim, 6) + belt(c, c.trim) +
        S.path(`M${-c.hw - 6},${c.shY + 4} Q${0},${c.shY + 40} ${c.hw + 8},${c.shY + 4} Q${0},${c.shY + 16} ${-c.hw - 6},${c.shY + 4} Z`, "#f5f2ea") +
        [-20, -4, 12, 28].map((x) => S.rect(x, c.shY + 10, 4, 7, "#232326")).join("") },
    knight_armor: { main: METAL, trim: "#2f4f8f", legs: "armor", sleeves: "armor", shoes: "boots", bootColor: shade(METAL, -0.2),
      front: (c) => S.path(`M${-c.hw * 0.7},${c.shY + 20} L${c.hw * 0.75},${c.shY + 20} L${c.hw * 0.7},${c.hipY + 60} L${-c.hw * 0.65},${c.hipY + 60} Z`, c.trim) +
        S.circ(c.hw * 0.05, c.shY + 70, 16, GOLD) + belt(c, LEATHER, GOLD) },
    chainmail: { main: "#9aa0a6", legs: "pants", pants: "#5a4a3e", sleeves: "long", shoes: "boots",
      front: (c) => { let s = ""; for (let y = c.shY + 16; y < c.hipY; y += 12) for (let x = -c.hw + 8; x < c.hw; x += 12) s += S.circ(x + ((y / 12) % 2) * 6, y, 2.4, shade(c.main, -0.25)); return s + belt(c, LEATHER); } },
    samurai_armor: { main: "#8f2a2a", pants: "#2b2b30", legs: "wide", sleeves: "long", shoes: "sandals",
      front: (c) => bands(c, -c.hw, c.hw + 4, c.shY + 20, c.hipY, 6, "#1d1d1f", 4) +
        S.rect(-c.hw - 10, c.shY + 6, 40, 60, shade(c.main, -0.1), { rx: 4 }) + bands({}, -c.hw - 10, -c.hw + 30, c.shY + 6, c.shY + 66, 4, "#1d1d1f", 3) +
        [0, 1, 2].map((i) => S.rect(-c.hw + i * (c.hw * 0.7), c.hipY, c.hw * 0.62, 60, c.main, { rx: 3, stroke: "#1d1d1f", "stroke-width": 3 })).join("") },
    kimono: { main: "#3f5f7f", trim: "#d9a441", legs: "robe", hem: "ankle", sleeves: "wide", shoes: "sandals",
      front: (c) => S.path(`M${0 + c.lean},${c.shY - 4} L${34 + c.lean},${c.shY + 70}`, "none", { stroke: "#f4efe6", "stroke-width": 8 }) + S.rect(-c.hw, c.hipY - 34, c.hw * 2 + 4, 30, c.trim) },
    viking: { main: "#6b5a3a", pants: "#6b6b70", hem: "thigh", shoes: "boots", bootColor: "#5a3a29",
      front: (c) => belt(c, LEATHER, METAL) + [-c.hw, -c.hw * 0.5, 0, c.hw * 0.5, c.hw].map((x) => S.circ(x, c.shY + 4, 18, "#8a6a45")).join("") },
    pirate: { main: "#8f2a2a", trim: "#f2efe8", pants: "#2b2b30", hem: "knee", shoes: "boots", bootColor: "#1d1a19",
      front: (c) => S.path(`M${4 + c.lean},${c.shY - 4} L${34 + c.lean},${c.shY - 4} L${30},${c.hipY} L${10},${c.hipY} Z`, c.trim) +
        buttons(c, 38 + c.lean, c.shY + 14, 5, GOLD, 22) + S.rect(-c.hw, c.hipY - 14, c.hw * 2 + 4, 16, "#c9a24a") },
    cowboy: { main: "#b8742f", pants: "#3f5f8f", shoes: "boots", bootColor: "#6d4631", trim: "#6d4631",
      front: (c) => S.path(`M${-c.hw + 4},${c.shY + 8} L${8},${c.shY + 8} L${10},${c.hipY} L${-c.hw + 2},${c.hipY} Z`, c.trim) +
        S.path(`M${c.hw * 0.6},${c.shY + 8} L${c.hw + 4},${c.shY + 12} L${c.hw + 2},${c.hipY} L${c.hw * 0.7},${c.hipY} Z`, c.trim) + belt(c, "#3a2a20", GOLD) +
        S.path(`M${4 + c.lean},${c.shY - 2} L${30 + c.lean},${c.shY - 2} L${18 + c.lean},${c.shY + 22} Z`, "#b8402e") },
    victorian_suit: { main: "#26262b", trim: "#8a8a8e", pants: "#4a4a50", hem: "knee",
      front: (c) => S.path(`M${4 + c.lean},${c.shY} L${36 + c.lean},${c.shY} L${32},${c.hipY + 10} L${8},${c.hipY + 10} Z`, c.trim) + S.circ(20 + c.lean, c.shY + 6, 9, "#f2efe8") + buttons(c, 22 + c.lean, c.shY + 26, 4, "#e2c25a", 18) },
    ballgown: { main: "#c97a9a", trim: "#f4e6d0", legs: "gown", hem: "ankle", sleeves: "short",
      front: (c) => S.path(`M${-c.hw + 6},${c.shY + 30} L${c.hw},${c.shY + 30}`, "none", { stroke: c.trim, "stroke-width": 6 }) + belt(c, c.trim) },
    victorian_dress: { main: "#4f3f6a", trim: "#efe2c8", legs: "gown", hem: "ankle", sleeves: "long", front: (c) => S.circ(18 + c.lean, c.shY + 6, 10, c.trim) + belt(c, c.trim) },
    sherwani: { main: "#e8d9b0", trim: GOLD, pants: "#f4efe6", hem: "knee", shoes: "shoes", shoeColor: GOLD,
      front: (c) => buttons(c, 24 + c.lean, c.shY + 10, 7, c.trim, 20) + S.line(24 + c.lean, c.shY - 6, 24, c.hipY + 70, shade(c.main, -0.15), 3) },
    jama: { main: "#f2ece0", trim: "#c94a20", legs: "gown", hem: "ankle", front: (c) => S.rect(-c.hw, c.hipY - 20, c.hw * 2 + 4, 18, c.trim) + drape(c, shade(c.main, -0.1), 12) },
    lungi: { main: "#f2efe8", trim: "#3f6f9f", sleeves: "none", legs: "lungi", hem: "hip", shoes: "sandals" },
    // ---- modern jobs -------------------------------------------------------------
    military: { main: "#5f6b45", pants: "#5f6b45", shoes: "boots", collar: true,
      front: (c) => belt(c, "#3a3a2a", GOLD) + S.rect(c.hw * 0.2, c.shY + 30, 26, 22, shade(c.main, -0.1), { rx: 3 }) },
    general: { main: "#4a5a3e", pants: "#4a5a3e", shoes: "boots", collar: true,
      front: (c) => belt(c, "#3a2a20", GOLD) + [0, 1, 2].map((i) => S.rect(c.hw * 0.1 + i * 10, c.shY + 26, 8, 14, ["#b8402e", "#2f6f9f", GOLD][i])).join("") + S.rect(-c.hw - 4, c.shY - 2, 34, 9, GOLD, { rx: 3 }) },
    lab_coat: { main: "#f6f4ef", trim: "#7fa7c9", hem: "knee", front: (c) => S.path(`M${8 + c.lean},${c.shY - 4} L${30 + c.lean},${c.shY - 4} L${22},${c.hipY} Z`, c.trim) + S.rect(c.hw * 0.4, c.shY + 40, 20, 24, "none", { stroke: "#d8d2c4", "stroke-width": 2 }) + S.line(c.hw * 0.5, c.shY + 36, c.hw * 0.5, c.shY + 50, "#2f4f8f", 3) },
    doctor: { main: "#f6f4ef", trim: "#7fbfb0", hem: "knee", front: (c) => S.path(`M${8 + c.lean},${c.shY - 4} L${30 + c.lean},${c.shY - 4} L${22},${c.hipY} Z`, c.trim) +
      S.path(`M${0 + c.lean},${c.shY} Q${-6},${c.shY + 60} ${20},${c.shY + 70} Q${44 + c.lean},${c.shY + 60} ${38 + c.lean},${c.shY}`, "none", { stroke: "#2b2b30", "stroke-width": 4 }) + S.circ(20, c.shY + 72, 7, METAL) },
    scrubs: { main: "#3f8f8a", pants: "#3f8f8a", sleeves: "short", front: (c) => S.path(`M${8 + c.lean},${c.shY - 4} L${22 + c.lean},${c.shY + 22} L${36 + c.lean},${c.shY - 4}`, "none", { stroke: shade(c.main, -0.25), "stroke-width": 4 }) },
    police: { main: "#2c3a5a", pants: "#26304a", collar: true, front: (c) => belt(c, "#1d1d1f", METAL) + S.path(`M${c.hw * 0.3},${c.shY + 30} l8,-8 l8,8 l-2,12 l-12,0 Z`, GOLD) },
    firefighter: { main: "#c9a24a", pants: "#c9a24a", shoes: "boots", front: (c) => S.rect(-c.hw + 2, c.shY + 60, c.hw * 2 + 2, 10, "#d7dbdc") + S.rect(-c.hw + 2, c.hipY - 30, c.hw * 2 + 2, 10, "#d7dbdc") + belt(c, "#2b2b30") },
    chef: { main: "#f6f4ef", pants: "#2b2b30", front: (c) => buttons(c, 14 + c.lean, c.shY + 16, 4, "#c9c3b5", 20) + buttons(c, 34 + c.lean, c.shY + 16, 4, "#c9c3b5", 20) },
    business: { main: "#26304a", collar: "suit", tie: true },
    blazer: { main: "#5a6f8f", collar: "suit", hem: "thigh" },
    fatua: { main: "#c9a24a", hem: "thigh", sleeves: "short", front: (c) => S.line(26 + c.lean, c.shY - 4, 24 + c.lean, c.shY + 40, c.mainD, 3) },
    // ---- future & fantasy -------------------------------------------------------
    astronaut: { main: "#eceae6", pants: "#eceae6", shoes: "boots", bootColor: "#d6d3cc", gloves: "#d6d3cc", bulky: 1.18,
      front: (c) => S.rect(-6, c.shY + 40, 46, 34, "#d6d3cc", { rx: 6 }) + S.circ(6, c.shY + 57, 5, "#d0402a") + S.circ(22, c.shY + 57, 5, "#2f6f9f") +
        S.rect(-c.hw + 6, c.shY + 30, 22, 14, "#2f4f8f") + belt(c, "#bdb9b0") },
    spacesuit: { main: "#2b3040", trim: "#4fe3ff", pants: "#2b3040", shoes: "boots", bootColor: "#1d2030", gloves: "#1d2030",
      front: (c) => S.path(`M${c.hw * 0.1},${c.shY + 10} L${c.hw * 0.1},${c.hipY} M${-c.hw + 6},${c.shY + 50} L${c.hw},${c.shY + 50}`, "none", { stroke: c.trim, "stroke-width": 4, opacity: 0.9 + 0.1 * Math.sin(c.T * 4) }) +
        S.path(`M${-c.hw},${c.shY + 30} Q${-c.hw + 10},${c.shY - 6} ${c.hw * 0.2},${c.shY}`, "none", { stroke: shade(c.main, 0.15), "stroke-width": 18, "stroke-linecap": "round" }) },
    cyber: { main: "#1d1d24", trim: "#ff3d9a", pants: "#2b2b33", shoes: "boots",
      front: (c) => S.line(-c.hw + 4, c.hipY - 10, c.hw, c.shY + 20, c.trim, 4, { opacity: 0.9 }) + S.line(22 + c.lean, c.shY, 22, c.hipY, "#4fe3ff", 3) },
    superhero: { main: "#2f5fbf", trim: "#e2b23c", pants: "#2f5fbf", shoes: "boots", bootColor: "#b8402e", gloves: "#b8402e", cape: true, capeColor: "#b8402e",
      front: (c) => S.circ(c.hw * 0.15, c.shY + 50, 22, c.trim) + S.path(`M${c.hw * 0.15 - 10},${c.shY + 40} l20,0 l-20,20 l20,0`, "none", { stroke: "#b8402e", "stroke-width": 5 }) + belt(c, c.trim) },
    ninja: { main: "#1f1f24", pants: "#1f1f24", shoes: "sandals", front: (c) => belt(c, "#6a2e2e") + S.path(`M${4 + c.lean},${c.shY - 4} L${34 + c.lean},${c.shY + 30}`, "none", { stroke: "#2c2c33", "stroke-width": 6 }) },
    robot_body: { main: "#aab3ba", pants: "#8d969d", shoes: "boots", bootColor: "#6f777e", gloves: "#8d969d", sleeves: "armor",
      front: (c) => S.rect(-c.hw * 0.5, c.shY + 30, c.hw * 1.1, 50, "#2b3040", { rx: 8 }) + S.circ(-c.hw * 0.2, c.shY + 55, 7, "#4fe3ff", { opacity: 0.6 + 0.4 * Math.sin(c.T * 3) }) +
        S.rect(c.hw * 0.05, c.shY + 48, 20, 6, "#ffd23f") + S.rect(c.hw * 0.05, c.shY + 60, 20, 6, "#ff6b4a") },
    fairy: { main: "#8fd1c1", legs: "skirt", hem: "knee", sleeves: "none", front: (c) => belt(c, "#f4d35e") }
  };
  W.COSTUMES = Object.keys(C);
  const baseCostume = (name) => Object.assign({ main: "#2f5f5a", sleeves: "long", legs: "pants", hem: "hip", shoes: "shoes", skinTorso: false }, C[name] || C.sweater);
  W.costume = (name) => (C[name] ? baseCostume(name) : (FS.custom && FS.custom.costume(name, baseCostume)) || baseCostume("sweater"));

  // ---- capes (behind the body) ------------------------------------------------------
  W.cape = function (c, color, T) {
    const sw = Math.sin(T * 1.3) * 10;
    return S.path(`M${-c.hw + 6},${c.shY + 4} Q${-c.hw - 30 + sw},${c.hipY} ${-c.hw - 50 + sw * 1.5},-30 L${c.hw * 0.4},-24 Q${c.hw * 0.2},${c.hipY} ${c.hw * 0.4},${c.shY + 6} Z`, color) +
      S.path(`M${-c.hw - 30 + sw},-28 L${c.hw * 0.3},-22`, "none", { stroke: shade(color, -0.2), "stroke-width": 6 });
  };

  // ---- auras (drawn behind the character, local space) ------------------------------
  W.aura = function (kind, top, T) {
    const pulse = 0.85 + 0.15 * Math.sin(T * 2.4);
    switch (kind) {
      case "glow": return S.ell(0, top / 2, 150, -top * 0.75, "#ffe7a3", { opacity: 0.28 * pulse });
      case "divine": {
        let s = S.ell(0, top / 2, 190, -top * 0.82, "#ffe7a3", { opacity: 0.34 * pulse });
        for (let i = 0; i < 12; i++) {
          const a = (i / 12) * Math.PI * 2 + T * 0.15;
          s += S.line(0, top * 0.75, Math.cos(a) * 260, top * 0.75 + Math.sin(a) * 260, "#ffe7a3", 10, { opacity: 0.18 });
        }
        return s;
      }
      case "magic": {
        let s = S.ell(0, top / 2, 140, -top * 0.7, "#c8a2ff", { opacity: 0.18 * pulse });
        for (let i = 0; i < 9; i++) {
          const a = i * 0.7 + T * 1.2;
          s += S.circ(Math.cos(a) * 110, top / 2 + Math.sin(a * 1.3) * -top * 0.5, 4 + (i % 3), "#e9d6ff", { opacity: 0.9 });
        }
        return s;
      }
      case "fire": return [0, 1, 2].map((i) => S.ell(Math.sin(T * 5 + i) * 10, top / 2, 120 - i * 25, -top * (0.7 - i * 0.12), ["#ff7a3a", "#ffae4a", "#ffe08a"][i], { opacity: 0.22 })).join("");
      case "electric": {
        let s = S.ell(0, top / 2, 140, -top * 0.7, "#8fd8ff", { opacity: 0.18 * pulse });
        const k = Math.floor(T * 12) % 4;
        s += S.path(`M${-90 + k * 10},${top * 0.3} l30,40 l-20,10 l40,60`, "none", { stroke: "#cfefff", "stroke-width": 4, opacity: 0.9 });
        return s;
      }
      case "dark": return S.ell(0, top / 2, 150, -top * 0.75, "#2b1d36", { opacity: 0.3 * pulse });
      case "hologram": return S.ell(0, top / 2, 120, -top * 0.7, "#4fe3ff", { opacity: 0.12 });
      default: return "";
    }
  };

  // ---- headwear (head space) -------------------------------------------------------
  const H = {
    roman_helmet: (R) => {
      const crest = R.L.crest_color ? R.L.crest_color : "#b8302a";
      return S.path("M-54,6 Q-58,-66 0,-66 Q52,-64 50,-14 L36,-14 Q34,-46 0,-48 Q-36,-46 -38,0 L-44,30 L-56,26 Z", METAL) +
        S.rect(-40, -20, 82, 9, shade(METAL, -0.2), { rx: 3 }) + S.path("M24,-14 L40,-14 L36,24 Q30,32 22,26 Z", METAL) +
        S.path("M-50,-50 Q-10,-120 44,-52 Q0,-84 -50,-50 Z", crest) + S.line(-40, -62, 34, -60, shade(crest, -0.25), 3);
    },
    greek_helmet: (R) => S.path("M-54,30 Q-60,-70 0,-68 Q56,-66 52,-6 L52,40 L30,40 L28,8 L14,8 L14,-10 L52,-10 L52,-24 Q30,-20 10,-22 Q-40,-20 -40,30 Z", BRONZE) +
      S.path("M-40,-58 Q0,-140 40,-60 Q0,-96 -40,-58 Z", R.L.crest_color || "#2b2b30"),
    laurel: () => { let s = ""; for (let i = 0; i < 9; i++) { const a = Math.PI * (0.95 + i * 0.13); s += S.ell(Math.cos(a) * 50, Math.sin(a) * 50 - 6, 11, 5, i % 2 ? "#c9a240" : "#e2c25a", { transform: `rotate(${f(a * 57 + 90)} ${f(Math.cos(a) * 50)} ${f(Math.sin(a) * 50 - 6)})` }); } return s; },
    crown: () => S.path("M-38,-46 L-38,-82 L-22,-62 L-6,-92 L10,-62 L26,-86 L36,-48 Z", GOLD) + S.rect(-40, -52, 78, 12, shade(GOLD, -0.15), { rx: 3 }) +
      S.circ(-6, -46, 5, "#b8302a") + S.circ(16, -46, 4, "#2f6f9f") + S.circ(-24, -46, 4, "#3f8f5a"),
    tiara: () => S.path("M-30,-50 L-14,-62 L0,-76 L14,-62 L30,-50 Z", GOLD) + S.circ(0, -62, 5, "#7fd0e6"),
    nemes: () => S.path("M-58,60 Q-66,-66 0,-66 Q50,-64 48,-16 L36,-16 L36,-28 Q0,-40 -36,-26 L-36,60 Z", "#e2c25a") +
      [-54, -46, -38, -30, -22].map((x) => S.line(x, -40, x - 4, 58, "#2f5f9f", 4, { opacity: 0.85 })).join("") +
      [-56, -48, -40].map((y) => S.path(`M-50,${y + 10} Q0,${y - 12} 40,${y + 14}`, "none", { stroke: "#2f5f9f", "stroke-width": 4, opacity: 0.85 })).join("") +
      S.rect(-38, -30, 80, 10, "#2f5f9f") + S.path("M36,-34 q8,-14 2,-24 q-8,4 -6,16 Z", GOLD),
    turban: (R) => { const c = R.L.headwear_color || "#efe6d2"; return S.path("M-54,-6 Q-62,-80 0,-82 Q60,-80 52,-12 Q20,-34 -14,-30 Q-42,-26 -54,-6 Z", c) +
      S.path("M-48,-30 Q0,-70 46,-28 M-50,-50 Q0,-86 40,-56", "none", { stroke: shade(c, -0.15), "stroke-width": 4 }) + S.circ(30, -40, 7, "#b8302a") + S.path("M30,-46 q4,-24 14,-28", "none", { stroke: "#f4f0e6", "stroke-width": 4 }); },
    fez: () => S.path("M-30,-40 L-24,-92 L26,-92 L32,-40 Z", "#b8302a") + S.line(0, -92, -28, -66, "#1d1d1f", 3) + S.circ(-28, -64, 5, "#1d1d1f"),
    conical_helmet: () => S.path("M-52,-2 Q-50,-70 0,-96 Q50,-70 50,-2 Q0,-20 -52,-2 Z", METAL) + S.rect(32, -18, 10, 40, METAL, { rx: 3 }) + S.line(-50, -6, 50, -6, shade(METAL, -0.25), 6),
    knight_helmet: () => S.path("M-56,46 L-56,-56 Q0,-80 56,-56 L56,46 Z", METAL) + S.rect(10, -14, 46, 9, "#1d1d1f") + S.rect(10, 4, 46, 6, "#1d1d1f", { opacity: 0.6 }) +
      S.line(54, -56, 54, 46, shade(METAL, -0.3), 4) + S.path("M-8,-70 q-30,-40 10,-56 q4,30 -10,56", "#b8302a"),
    kabuto: () => S.path("M-56,30 Q-62,-60 0,-62 Q58,-60 54,-8 L58,10 Q20,-6 -20,0 L-66,40 Z", "#2b2b30") +
      S.path("M8,-60 Q-4,-120 -30,-120 M8,-60 Q30,-120 56,-116", "none", { stroke: GOLD, "stroke-width": 7, "stroke-linecap": "round" }) + S.rect(-50, -14, 100, 8, GOLD),
    pirate_hat: () => S.path("M-74,-36 Q0,-56 74,-36 Q50,-90 0,-96 Q-50,-90 -74,-36 Z", "#1f1c1b") + S.path("M-74,-36 Q0,-56 74,-36", "none", { stroke: GOLD, "stroke-width": 4 }) +
      S.circ(0, -70, 9, "#f2efe8"),
    cowboy_hat: () => S.ell(0, -40, 84, 14, "#8a5a32") + S.path("M-40,-42 Q-42,-94 0,-92 Q42,-94 40,-42 Z", "#9a6a3c") + S.rect(-40, -52, 80, 10, "#3a2a20"),
    top_hat: () => S.ell(0, -44, 64, 10, "#1d1d1f") + S.rect(-38, -130, 76, 88, "#26262b", { rx: 4 }) + S.rect(-38, -62, 76, 12, "#7a2e3a"),
    bowler: () => S.ell(0, -42, 62, 10, "#26262b") + S.path("M-42,-42 Q-42,-100 0,-100 Q42,-100 42,-42 Z", "#26262b"),
    wizard_hat: (R) => { const c = R.L.headwear_color || "#2f3f7f"; return S.ell(0, -42, 80, 14, shade(c, -0.15)) + S.path("M-46,-44 L10,-200 L46,-44 Z", c) + S.circ(-6, -100, 6, "#e2c25a") + S.circ(14, -140, 4, "#e2c25a") + S.circ(-12, -70, 5, "#e2c25a"); },
    witch_hat: () => S.ell(0, -42, 84, 14, "#1d1d1f") + S.path("M-44,-44 Q-10,-150 40,-190 Q20,-140 46,-44 Z", "#26262b") + S.rect(-44, -60, 90, 12, "#6a3f8f"),
    chef_hat: () => S.path("M-40,-40 L-36,-74 Q-64,-100 -34,-118 Q-10,-140 14,-118 Q50,-104 36,-74 L40,-40 Z", "#fbfaf6") + S.rect(-41, -52, 82, 14, "#ece8e0", { rx: 4 }),
    cap: (R) => { const c = R.L.headwear_color || "#b8402e"; return S.path("M-50,-4 Q-52,-64 0,-64 Q44,-62 46,-26 Z", c) + S.path("M30,-30 L84,-24 Q84,-16 76,-15 L30,-18 Z", shade(c, -0.25)); },
    beanie: (R) => { const c = R.L.headwear_color || "#d9622b"; return S.path("M-52,-14 Q-56,-78 0,-78 Q56,-78 50,-14 Z", c) + S.rect(-54, -24, 106, 16, shade(c, -0.15), { rx: 6 }) + S.circ(0, -84, 10, shade(c, 0.2)); },
    hard_hat: () => S.path("M-54,-20 Q-54,-82 0,-82 Q54,-82 54,-20 Z", "#f2c230") + S.rect(-62, -26, 124, 10, "#e0ae20", { rx: 4 }),
    police_cap: () => S.path("M-50,-34 L-56,-70 Q0,-90 56,-70 L50,-34 Z", "#26304a") + S.path("M26,-36 L72,-30 L30,-24 Z", "#1d1d1f") + S.circ(0, -56, 8, GOLD),
    military_cap: () => S.path("M-50,-34 L-56,-66 Q0,-86 56,-66 L50,-34 Z", "#4a5a3e") + S.path("M26,-36 L70,-30 L30,-24 Z", "#2b2b20") + S.circ(0, -54, 7, GOLD),
    army_helmet: () => S.path("M-58,-8 Q-58,-82 0,-82 Q58,-82 58,-8 Z", "#5a6648") + S.line(-62, -8, 62, -8, "#4a5638", 7),
    astronaut_helmet: () => S.circ(4, -6, 84, "rgba(190,225,240,0.25)", { stroke: "#eceae6", "stroke-width": 8 }) + S.path("M40,-60 Q60,-40 62,-10", "none", { stroke: "#ffffff", "stroke-width": 8, opacity: 0.6 }),
    space_visor: (R, T) => S.rect(4, -24, 56, 26, "#4fe3ff", { rx: 13, opacity: 0.75 + 0.2 * Math.sin(T * 3) }) + S.rect(-52, -18, 60, 12, "#2b3040", { rx: 6 }),
    halo: (R, T) => S.ell(0, -86 + Math.sin(T * 2) * 3, 40, 10, "none", { stroke: "#f2d36b", "stroke-width": 7 }),
    horns: () => S.path("M-26,-50 Q-50,-90 -30,-104 Q-36,-80 -12,-56 Z", "#b8302a") + S.path("M20,-54 Q34,-94 14,-108 Q18,-80 4,-58 Z", "#b8302a"),
    headband: (R) => S.rect(-52, -32, 104, 12, R.L.headwear_color || "#b8302a", { rx: 4 }) + S.path("M-50,-28 q-30,10 -40,30 M-50,-24 q-24,16 -26,34", "none", { stroke: R.L.headwear_color || "#b8302a", "stroke-width": 6 }),
    ninja_mask: () => S.path("M-56,40 Q-62,-70 0,-68 Q56,-66 54,-30 L54,-24 L0,-24 L0,4 L54,4 L54,50 Q0,70 -56,40 Z", "#1f1f24"),
    hood: (R) => { const c = R.L.headwear_color || "#3a2f45"; return S.path("M-64,60 Q-74,-80 4,-80 Q64,-76 56,-20 L44,-20 Q40,-56 0,-58 Q-40,-56 -44,0 L-40,60 Z", c); },
    graduation_cap: () => S.path("M-70,-60 L0,-84 L70,-60 L0,-38 Z", "#1d1d1f") + S.rect(-36, -58, 72, 18, "#1d1d1f") + S.line(60, -62, 64, -20, GOLD, 3) + S.circ(64, -18, 5, GOLD),
    bandana: (R) => S.path("M-54,-10 Q-56,-70 0,-70 Q54,-70 52,-18 Z", R.L.headwear_color || "#b8302a") + S.path("M-52,-14 L-80,10 L-70,-20 Z", R.L.headwear_color || "#b8302a") + [[-20, -50], [10, -40], [-30, -30]].map(([x, y]) => S.circ(x, y, 4, "#f2efe8")).join(""),
    santa_hat: () => S.path("M-50,-30 Q-20,-110 40,-100 Q60,-70 70,-40 L50,-30 Z", "#c0302a") + S.rect(-56, -40, 112, 18, "#f6f4ef", { rx: 9 }) + S.circ(72, -38, 12, "#f6f4ef"),
    tupi: (R) => { const c = R.L.headwear_color && R.L.headwear_color[0] === "#" ? R.L.headwear_color : ({ white: "#f4f1ea", cream: "#efe6d2", black: "#26262b", green: "#2f7a5f" }[R.L.headwear_color] || "#f4f1ea");
      return S.path("M-48,-30 Q-50,-74 0,-74 Q48,-72 46,-32 Q0,-42 -48,-30 Z", c, { stroke: shade(c, -0.18), "stroke-width": 3 }); },
    headscarf: (R) => { const c = R.L.headwear_color && R.L.headwear_color[0] === "#" ? R.L.headwear_color : ({ green: "#2f7a5f", red: "#b8302a", maroon: "#7a2e3a", blue: "#2f4f8f", pink: "#d98a9a", black: "#26262b", white: "#f2efe8" }[R.L.headwear_color] || "#2f7a5f");
      return S.path("M-60,100 Q-74,-82 4,-80 Q56,-76 50,-30 Q20,-52 -6,-48 Q-40,-40 -44,10 Q-40,60 -30,100 Z", c) + S.path("M50,-30 Q20,-52 -6,-48 Q-40,-40 -44,10 Q-40,60 -30,100", "none", { stroke: "#b8302a", "stroke-width": 6 }); },
    flower_crown: () => [-40, -20, 0, 20, 38].map((x, i) => S.circ(x, -54 + Math.abs(x) * 0.2, 9, ["#e58a8a", "#f2d36b", "#9fd1e6", "#e58a8a", "#c8a2ff"][i])).join("")
  };
  W.hidesHair = new Set(["roman_helmet", "greek_helmet", "nemes", "turban", "conical_helmet", "knight_helmet", "kabuto", "ninja_mask", "hood",
                         "hard_hat", "army_helmet", "police_cap", "military_cap", "bandana", "beanie", "pirate_hat", "headscarf", "dupatta", "orna", "scarf"]);
  W.hidesFace = new Set(["knight_helmet"]);
  W.HEADWEAR = Object.keys(H);
  H.taqiyah = H.tupi; H.prayer_cap = H.tupi; H.dupatta = H.headscarf; H.orna = H.headscarf; H.scarf = H.headscarf;
  W.headwear = (name, R, T) => (H[name] ? H[name](R, T || 0) : (FS.custom ? FS.custom.headwear(name, FS.P) : ""));
  /** add a costume / a hat from another file (history.js ...) */
  /** cloth patterns drawn over a garment shape: stripes, checks, plaid, dots, floral, print, pinstripe (v5) */
  let patN = 0;
  W.PATTERNS = ["stripes", "hstripes", "checks", "plaid", "dots", "floral", "print", "pinstripe", "border"];
  W.patternFill = function (d, kind, base, color, seed) {
    const id = `pt${seed || 0}_${++patN}`;
    const dk = color || shade(base, -0.22), lt = shade(base, 0.22);
    let tile = "", sz = 16;
    switch (kind) {
      case "stripes": sz = 18; tile = S.rect(0, 0, 7, sz, dk, { opacity: 0.55 }); break;
      case "pinstripe": sz = 14; tile = S.rect(0, 0, 1.6, sz, color || shade(base, 0.35), { opacity: 0.7 }); break;
      case "hstripes": sz = 18; tile = S.rect(0, 0, sz, 7, dk, { opacity: 0.55 }); break;
      case "checks": sz = 20; tile = S.rect(0, 0, 10, 10, dk, { opacity: 0.35 }) + S.rect(10, 10, 10, 10, dk, { opacity: 0.35 }) + S.rect(0, 10, 10, 10, dk, { opacity: 0.12 }) + S.rect(10, 0, 10, 10, dk, { opacity: 0.12 }); break;
      case "plaid": sz = 28; tile = S.rect(0, 9, sz, 6, dk, { opacity: 0.4 }) + S.rect(9, 0, 6, sz, dk, { opacity: 0.4 }) + S.rect(0, 22, sz, 2, lt, { opacity: 0.6 }) + S.rect(22, 0, 2, sz, lt, { opacity: 0.6 }); break;
      case "dots": sz = 16; tile = S.circ(4, 4, 2.6, lt, { opacity: 0.85 }) + S.circ(12, 12, 2.6, lt, { opacity: 0.85 }); break;
      case "floral": sz = 30; tile = [[8, 8], [22, 22]].map(([x, y]) => [0, 72, 144, 216, 288].map((a) => S.circ(x + Math.cos(a * Math.PI / 180) * 3.4, y + Math.sin(a * Math.PI / 180) * 3.4, 2.6, lt, { opacity: 0.9 })).join("") + S.circ(x, y, 1.8, color || "#e8c64a")).join(""); break;
      case "print": sz = 32; tile = S.path("M4,10 Q10,2 16,10 Q10,18 4,10 Z M18,24 Q24,16 30,24 Q24,32 18,24 Z", dk, { opacity: 0.45 }) + S.circ(26, 6, 2.5, lt, { opacity: 0.8 }); break;
      case "border": return `<defs><clipPath id="${id}"><path d="${d}"/></clipPath></defs><g clip-path="url(#${id})">${S.rect(-200, 60, 400, 400, color || "#d8a54a", { opacity: 0 })}</g>`;
      default: return "";
    }
    return `<defs><pattern id="${id}" width="${sz}" height="${sz}" patternUnits="userSpaceOnUse">${tile}</pattern></defs>` + S.path(d, `url(#${id})`);
  };
  W.addCostume = (name, recipe) => { C[name] = recipe; if (!W.COSTUMES.includes(name)) W.COSTUMES.push(name); };
  W.addHeadwear = (name, fn, hidesHair) => { H[name] = fn; if (!W.HEADWEAR.includes(name)) W.HEADWEAR.push(name); if (hidesHair) W.hidesHair.add(name); };
})();
