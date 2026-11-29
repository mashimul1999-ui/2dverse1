/*
 * History library: courts, empires and armies across the world - so the "historical example" part of a video
 * (48 Laws of Power stories, history explainers, biographies) can show the right era with the right people.
 *
 *   headwear  bicorne, tricorn, fedora, periwig, ottoman_turban, official_hat, mongol_hat, shako, spiked_helmet,
 *             zucchetto, mitre, persian_cap, chinese_helmet, beret, gandhi_cap
 *   costumes  court_coat, ermine_robe, doublet, tudor_gown, cardinal_robe, redcoat, napoleon_coat, mughal_armor,
 *             lamellar_armor, deel, kaftan, pinstripe_suit, persian_robe, dhoti
 *   places    versailles_hall, renaissance_city, cathedral, ottoman_palace, steppe, mughal_fort, city_1920s,
 *             chinese_court, war_council
 *   props     chandelier, candelabra, chessboard, goblet, mask, war_drum, yurt, crown_cushion, painting
 * Every hat and costume is drawn for both the side view (rig.js) and the front / three-quarter view (front.js).
 */
(function () {
  const { shade, S, f, rng } = FS.util;
  const GOLD = "#d9aa45", METAL = "#b6bcc2", WHITE = "#f4f1ea", INK = "#1d1a19";
  const ol = (c, w = 2.2) => ({ stroke: shade(c, -0.4), "stroke-width": w, "stroke-linejoin": "round" });
  const col = (v, d) => (FS.rig && FS.rig._int ? FS.rig._int.col(v, d) : (v || d));
  const hwC = (R, d) => col(R.L.headwear_color, d);

  // =================================================================== HEADWEAR
  // side view: head space, face looks to +x, skull top about y = -62
  const HS = {
    bicorne: (R) => { const c = hwC(R, "#1d1d22"); return S.path("M-84,-38 Q-40,-50 0,-48 Q44,-50 84,-38 Q60,-118 0,-122 Q-60,-118 -84,-38 Z", c, ol(c)) +
      S.path("M-80,-40 Q0,-56 80,-40", "none", { stroke: GOLD, "stroke-width": 4 }) + S.circ(10, -72, 12, "#2f4f9f", ol("#2f4f9f", 1.5)) + S.circ(10, -72, 6, WHITE) + S.circ(10, -72, 3, "#b8202a"); },
    tricorn: (R) => { const c = hwC(R, "#1d1d22"); return S.path("M-70,-36 Q0,-26 70,-40 Q56,-58 40,-56 Q30,-100 -6,-100 Q-40,-98 -50,-58 Q-64,-56 -70,-36 Z", c, ol(c)) +
      S.path("M-68,-38 Q0,-28 68,-42", "none", { stroke: GOLD, "stroke-width": 3.5 }); },
    fedora: (R) => { const c = hwC(R, "#3a3a40"); return S.path("M-74,-40 Q0,-30 78,-44 Q70,-34 40,-32 L-50,-30 Q-70,-32 -74,-40 Z", shade(c, -0.1), ol(c)) +
      S.path("M-46,-40 Q-50,-98 -6,-100 Q38,-100 42,-44 Q0,-36 -46,-40 Z", c, ol(c)) + S.path("M-46,-50 Q0,-44 42,-54 L42,-44 Q0,-36 -46,-40 Z", "#1d1d22") +
      S.path("M-10,-98 Q0,-84 6,-98", "none", { stroke: shade(c, -0.3), "stroke-width": 2 }); },
    periwig: (R) => { const c = col(R.L.hair_color === "white" || R.L.hair_color === "grey" ? "white" : R.L.hair_color, "#4a3020"), cc = R.L.hair_color === "white" ? "#eeeae2" : c;
      let s = ""; for (let i = 0; i < 9; i++) s += S.circ(-44 + (i % 3) * 8, -40 + i * 18, 17, cc, ol(cc, 1.6));
      for (let i = 0; i < 6; i++) s += S.circ(-30 + i * 14, -62 + Math.abs(i - 2.5) * 4, 16, cc, ol(cc, 1.6));
      return s; },
    ottoman_turban: (R) => { const c = hwC(R, "#f4f1ea"); return S.path("M-50,-20 C-70,-80 -40,-128 0,-128 C44,-128 66,-80 46,-20 Q0,-40 -50,-20 Z", c, ol(c)) +
      S.path("M-46,-40 Q0,-70 44,-40 M-50,-62 Q0,-96 46,-64 M-36,-90 Q0,-112 34,-92", "none", { stroke: shade(c, -0.14), "stroke-width": 3 }) +
      S.path("M-12,-128 Q0,-150 12,-128 Z", "#b8202a") + S.circ(24, -64, 9, GOLD, ol(GOLD, 1.5)) + S.circ(24, -64, 4, "#2f8f6a") + S.path("M24,-72 Q30,-118 50,-130", "none", { stroke: WHITE, "stroke-width": 5, "stroke-linecap": "round" }); },
    official_hat: (R) => { const c = hwC(R, "#1d1d22"); return S.path("M-48,-24 Q-50,-80 0,-80 Q48,-80 46,-24 Z", c, ol(c)) + S.rect(-18, -96, 36, 24, c, { rx: 6 }) +
      S.rect(-96, -58, 46, 8, c, { rx: 4 }) + S.rect(46, -58, 30, 8, c, { rx: 4 }) + S.rect(-48, -34, 96, 8, GOLD); },
    mongol_hat: (R) => { const c = hwC(R, "#b8302a"); return S.path("M-44,-36 Q-40,-110 6,-118 Q44,-104 46,-36 Z", c, ol(c)) + S.path("M-58,-22 Q-60,-50 -40,-52 L48,-52 Q64,-50 60,-22 Q0,-34 -58,-22 Z", "#8a6a45", ol("#8a6a45")) +
      [-44, -28, -12, 4, 20, 36, 52].map((x) => S.line(x, -48, x - 4, -28, "#6d5236", 2, { opacity: 0.6 })).join("") + S.circ(6, -122, 8, GOLD) + S.path("M6,-118 q-20,10 -26,40", "none", { stroke: "#b8202a", "stroke-width": 4 }); },
    shako: (R) => { const c = hwC(R, "#1d1d22"); return S.path("M-38,-34 L-44,-126 L42,-130 L40,-34 Z", c, ol(c)) + S.rect(-42, -130, 86, 10, GOLD) + S.path("M30,-36 L74,-28 Q72,-20 60,-20 L30,-26 Z", INK) +
      S.path("M30,-110 l10,-8 l10,8 l-4,16 l-12,0 Z", GOLD) + S.ell(-4, -152, 10, 24, "#f4f1ea", ol("#f4f1ea", 1.5)) + S.circ(-4, -128, 7, "#b8202a"); },
    spiked_helmet: () => S.path("M-50,-20 Q-52,-84 0,-88 Q52,-84 50,-20 Z", METAL, ol(METAL)) + S.path("M-4,-88 L0,-128 L4,-88 Z", METAL, ol(METAL, 1.5)) + S.rect(-52, -26, 104, 10, GOLD, { rx: 3 }) +
      S.rect(38, -22, 8, 38, METAL, ol(METAL, 1.5)) + S.path("M-52,-18 Q-60,40 -30,60 L10,60 Q-20,30 -20,-16 Z", "#9aa1a7", ol("#9aa1a7", 1.5)) +
      [0, 1, 2, 3].map((i) => S.path(`M${-52 + i * 4},${-6 + i * 16} q10,4 22,0`, "none", { stroke: "#7c838a", "stroke-width": 2 })).join(""),
    zucchetto: (R) => { const c = hwC(R, "#b8202a"); return S.path("M-34,-56 Q0,-80 30,-60 Q0,-62 -34,-56 Z", c, ol(c)); },
    mitre: () => S.path("M-40,-40 L-30,-150 Q0,-120 0,-166 Q0,-120 30,-150 L38,-40 Q0,-50 -40,-40 Z", WHITE, ol(WHITE)) + S.path("M-4,-150 L-4,-46 M-30,-90 L36,-90", "none", { stroke: GOLD, "stroke-width": 6 }),
    persian_cap: (R) => { const c = hwC(R, "#d9aa45"); return S.path("M-44,-30 L-38,-130 Q0,-140 38,-130 L44,-30 Q0,-40 -44,-30 Z", c, ol(c)) +
      [-28, -14, 0, 14, 28].map((x) => S.line(x, -128, x * 1.1, -36, shade(c, -0.2), 2.5)).join("") + S.rect(-46, -44, 92, 12, "#2f4f9f"); },
    chinese_helmet: () => S.path("M-52,-10 Q-54,-90 0,-92 Q52,-90 50,-10 Z", "#5a5f66", ol("#5a5f66")) + S.path("M-58,-8 L-58,40 L-30,40 L-30,-8 Z", "#7a2a2a", ol("#7a2a2a")) +
      S.path("M-2,-92 Q4,-130 -24,-150 Q14,-140 10,-92 Z", "#b8202a") + S.rect(-52, -20, 102, 10, GOLD, { rx: 3 }),
    beret: (R) => { const c = hwC(R, "#2b2b30"); return S.path("M-56,-42 Q-60,-86 0,-90 Q66,-88 60,-50 Q20,-40 -56,-42 Z", c, ol(c)) + S.circ(6, -90, 6, c) +
      (R.L.accessory === "feather" || !R.L.headwear_color ? S.path("M20,-80 Q40,-120 70,-120", "none", { stroke: WHITE, "stroke-width": 5, "stroke-linecap": "round" }) : ""); },
    gandhi_cap: (R) => { const c = hwC(R, WHITE); return S.path("M-40,-36 L-30,-74 L36,-70 L40,-36 Z", c, ol(c)) + S.line(-30, -72, 36, -68, shade(c, -0.2), 2); },
  };
  // front / three-quarter view: head space, face centre moves by ox, hairline about y = -36
  const HFv = {
    bicorne: (R, ox) => { const c = hwC(R, "#1d1d22"); return S.path(`M-96,-30 Q0,-58 96,-30 Q80,-60 50,-66 Q30,-112 0,-114 Q-30,-112 -50,-66 Q-80,-60 -96,-30 Z`, c, ol(c)) +
      S.path("M-92,-32 Q0,-60 92,-32", "none", { stroke: GOLD, "stroke-width": 4 }) + S.circ(ox + 20, -78, 13, "#2f4f9f", ol("#2f4f9f", 1.5)) + S.circ(ox + 20, -78, 7, WHITE) + S.circ(ox + 20, -78, 3, "#b8202a"); },
    tricorn: (R, ox) => { const c = hwC(R, "#1d1d22"); return S.path(`M-74,-44 Q${ox},-24 74,-44 L58,-62 Q46,-104 ${ox},-106 Q-46,-104 -58,-62 Z`, c, ol(c)) +
      S.path(`M-72,-46 Q${ox},-26 72,-46`, "none", { stroke: GOLD, "stroke-width": 3.5 }); },
    fedora: (R, ox) => { const c = hwC(R, "#3a3a40"); return S.ell(ox * 0.3, -44, 82, 14, shade(c, -0.1), ol(c)) + S.path("M-46,-44 Q-48,-104 0,-106 Q48,-104 46,-44 Z", c, ol(c)) +
      S.rect(-46, -58, 92, 14, "#1d1d22") + S.path(`M${ox - 8},-104 Q${ox},-90 ${ox + 8},-104`, "none", { stroke: shade(c, -0.3), "stroke-width": 2 }); },
    periwig: (R, ox) => { const cc = R.L.hair_color === "white" || R.L.hair_color === "grey" ? "#eeeae2" : col(R.L.hair_color, "#4a3020");
      let s = "";
      for (let side of [-1, 1]) for (let i = 0; i < 7; i++) s += S.circ(side * (52 + (i % 2) * 6) + ox * 0.2, -40 + i * 20, 18, cc, ol(cc, 1.6));
      for (let i = 0; i < 7; i++) s += S.circ(-48 + i * 16 + ox * 0.3, -66 - Math.sin((i / 6) * Math.PI) * 10, 18, cc, ol(cc, 1.6));
      return s; },
    ottoman_turban: (R, ox) => { const c = hwC(R, "#f4f1ea"); return S.path("M-58,-30 C-80,-90 -46,-140 0,-140 C46,-140 80,-90 58,-30 Q0,-50 -58,-30 Z", c, ol(c)) +
      S.path("M-56,-52 Q0,-84 56,-52 M-56,-76 Q0,-110 56,-76 M-40,-104 Q0,-126 40,-104", "none", { stroke: shade(c, -0.14), "stroke-width": 3 }) +
      S.path("M-12,-140 Q0,-162 12,-140 Z", "#b8202a") + S.circ(ox, -72, 10, GOLD, ol(GOLD, 1.5)) + S.circ(ox, -72, 4.5, "#2f8f6a") + S.path(`M${ox},-82 Q${ox + 8},-128 ${ox + 24},-146`, "none", { stroke: WHITE, "stroke-width": 5, "stroke-linecap": "round" }); },
    official_hat: (R) => { const c = hwC(R, "#1d1d22"); return S.path("M-50,-30 Q-52,-84 0,-86 Q52,-84 50,-30 Z", c, ol(c)) + S.rect(-22, -104, 44, 26, c, { rx: 6 }) +
      S.rect(-110, -66, 62, 9, c, { rx: 4 }) + S.rect(48, -66, 62, 9, c, { rx: 4 }) + S.rect(-50, -40, 100, 9, GOLD); },
    mongol_hat: (R) => { const c = hwC(R, "#b8302a"); return S.path("M-46,-44 Q-40,-116 0,-124 Q40,-116 46,-44 Z", c, ol(c)) + S.path("M-62,-26 Q-64,-58 -44,-60 L44,-60 Q64,-58 62,-26 Q0,-40 -62,-26 Z", "#8a6a45", ol("#8a6a45")) +
      [-50, -34, -18, -2, 14, 30, 46].map((x) => S.line(x, -56, x - 3, -34, "#6d5236", 2, { opacity: 0.6 })).join("") + S.circ(0, -128, 8, GOLD); },
    shako: (R) => { const c = hwC(R, "#1d1d22"); return S.path("M-42,-40 L-46,-134 L46,-134 L42,-40 Z", c, ol(c)) + S.rect(-46, -136, 92, 10, GOLD) + S.path("M-46,-44 Q0,-26 46,-44 L46,-36 Q0,-18 -46,-36 Z", INK) +
      S.path("M-12,-112 l12,-10 l12,10 l-4,18 l-16,0 Z", GOLD) + S.ell(0, -158, 11, 26, "#f4f1ea", ol("#f4f1ea", 1.5)) + S.circ(0, -134, 8, "#b8202a"); },
    spiked_helmet: (R, ox) => S.path("M-62,40 Q-66,-10 -52,-24 L52,-24 Q66,-10 62,40 Q30,60 22,40 L22,-10 L-22,-10 L-22,40 Q-30,60 -62,40 Z", "#9aa1a7", ol("#9aa1a7", 1.5)) +
      S.path("M-54,-24 Q-56,-92 0,-96 Q56,-92 54,-24 Z", METAL, ol(METAL)) + S.path("M-4,-96 L0,-138 L4,-96 Z", METAL, ol(METAL, 1.5)) + S.rect(-56, -32, 112, 11, GOLD, { rx: 3 }) +
      S.rect(ox - 4, -28, 8, 42, METAL, ol(METAL, 1.5)),
    zucchetto: (R) => { const c = hwC(R, "#b8202a"); return S.path("M-34,-58 Q0,-84 34,-58 Q0,-66 -34,-58 Z", c, ol(c)); },
    mitre: () => S.path("M-42,-46 L-34,-160 Q0,-128 0,-176 Q0,-128 34,-160 L42,-46 Q0,-58 -42,-46 Z", WHITE, ol(WHITE)) + S.path("M0,-160 L0,-52 M-30,-96 L30,-96", "none", { stroke: GOLD, "stroke-width": 6 }),
    persian_cap: (R) => { const c = hwC(R, "#d9aa45"); return S.path("M-48,-36 L-42,-140 Q0,-150 42,-140 L48,-36 Q0,-46 -48,-36 Z", c, ol(c)) +
      [-30, -15, 0, 15, 30].map((x) => S.line(x, -138, x * 1.1, -42, shade(c, -0.2), 2.5)).join("") + S.rect(-50, -50, 100, 12, "#2f4f9f"); },
    chinese_helmet: (R) => S.path("M-64,-12 L-64,44 L-40,44 L-40,-12 Z M64,-12 L64,44 L40,44 L40,-12 Z", "#7a2a2a", ol("#7a2a2a")) +
      S.path("M-56,-16 Q-58,-96 0,-98 Q58,-96 56,-16 Z", "#5a5f66", ol("#5a5f66")) + S.path("M-4,-98 Q2,-140 -20,-160 Q16,-148 8,-98 Z", "#b8202a") + S.rect(-56, -26, 112, 10, GOLD, { rx: 3 }),
    beret: (R, ox) => { const c = hwC(R, "#2b2b30"); return S.path(`M-60,-42 Q-70,-92 ${ox},-96 Q70,-92 62,-46 Q0,-30 -60,-42 Z`, c, ol(c)) + S.circ(ox, -96, 6, c) +
      (!R.L.headwear_color ? S.path(`M${ox + 30},-84 Q${ox + 56},-122 ${ox + 86},-120`, "none", { stroke: WHITE, "stroke-width": 5, "stroke-linecap": "round" }) : ""); },
    gandhi_cap: (R) => { const c = hwC(R, WHITE); return S.path("M-44,-44 L-34,-80 L36,-80 L44,-44 Q0,-52 -44,-44 Z", c, ol(c)) + S.line(-34, -78, 36, -78, shade(c, -0.2), 2); },
  };
  const HIDE_ALL = ["periwig", "ottoman_turban", "official_hat", "mongol_hat", "shako", "spiked_helmet", "persian_cap", "chinese_helmet", "mitre"];
  const PARTIAL = ["bicorne", "tricorn", "fedora", "beret", "zucchetto", "gandhi_cap"];
  for (const k of Object.keys(HS)) {
    FS.wardrobe.addHeadwear(k, HS[k], HIDE_ALL.includes(k));
    if (FS.front && FS.front.addHeadwear) FS.front.addHeadwear(k, HFv[k], HIDE_ALL.includes(k) || PARTIAL.includes(k), PARTIAL.includes(k));
  }

  // =================================================================== COSTUMES
  const btns = (x, y0, n, color, gap = 16, r = 3) => { let s = ""; for (let i = 0; i < n; i++) s += S.circ(x, y0 + i * gap, r, color, ol(color, 1)); return s; };
  const belt = (c, color, buckle, x) => S.rect(-c.hw + 2, c.hipY - 7, c.hw * 2 + 2, 12, color, Object.assign({ rx: 4 }, ol(color, 1.4))) + (buckle ? S.rect((x != null ? x : c.hw * 0.35 + c.lean * 0.5) - 8, c.hipY - 9, 16, 16, buckle, Object.assign({ rx: 3 }, ol(buckle, 1.2))) : "");
  const ruff = (x, y, w) => { let s = ""; for (let i = 0; i < 9; i++) { const a = (i / 8) * Math.PI; s += S.circ(x - Math.cos(a) * w, y + 4 - Math.sin(a) * 3, 9, WHITE, ol(WHITE, 1.2)); } return s; };
  const jabot = (x, y) => S.path(`M${x - 10},${y} Q${x},${y + 8} ${x + 10},${y} L${x + 8},${y + 34} Q${x},${y + 28} ${x - 8},${y + 34} Z`, WHITE, ol(WHITE, 1.2)) +
    S.path(`M${x - 8},${y + 12} q8,4 16,0 M${x - 8},${y + 22} q8,4 16,0`, "none", { stroke: "#d8d2c4", "stroke-width": 1.5 });
  const scales = (x0, x1, y0, y1, color, w = 14, h = 10) => { let s = ""; for (let y = y0; y < y1; y += h) for (let x = x0 + ((y - y0) / h % 2) * (w / 2); x < x1; x += w) s += S.path(`M${x},${y} q${w / 2},${h * 1.1} ${w},0`, "none", { stroke: color, "stroke-width": 1.8, opacity: 0.75 }); return s; };
  const fleur = (x, y, c) => S.path(`M${x},${y - 8} q4,6 0,12 q-4,-6 0,-12 Z M${x - 7},${y} q4,0 7,4 q-3,-6 -7,-4 Z M${x + 7},${y} q-4,0 -7,4 q3,-6 7,-4 Z`, c);
  const ermineCape = (x0, x1, y0, depth) => { let s = S.path(`M${x0},${y0} Q${(x0 + x1) / 2},${y0 + depth * 1.6} ${x1},${y0} L${x1 + 6},${y0 + depth} Q${(x0 + x1) / 2},${y0 + depth * 2.4} ${x0 - 6},${y0 + depth} Z`, WHITE, ol(WHITE, 1.6));
    for (let i = 0; i < 7; i++) { const x = x0 + (i + 0.5) * (x1 - x0) / 7; s += S.path(`M${x},${y0 + depth * 0.9 + Math.sin(i / 6 * Math.PI) * depth * 0.6} l-2,6 l2,4 l2,-4 Z`, INK); } return s; };

  // side-view overlays: c = {hw, shY, hipY, tb, lean, main, mainD, trim, T}; the chest faces +x, the front line is near x = 20 + lean
  const CS = {
    court_coat: { main: "#2f3f7a", trim: GOLD, pants: "#e8e2d4", hem: "knee", shoes: "shoes", shoeColor: "#1d1d22", sleeves: "long",
      front: (c) => S.path(`M${16 + c.lean},${c.shY - 4} L${10},${c.tb} M${34 + c.lean},${c.shY} L${36},${c.tb}`, "none", { stroke: c.trim, "stroke-width": 5 }) +
        S.rect(14 + c.lean, c.shY + 4, 22, c.hipY - c.shY, "#efe2c0") + btns(30 + c.lean, c.shY + 18, 6, GOLD, 18) + jabot(24 + c.lean, c.shY - 2) },
    ermine_robe: { main: "#2f3f8f", trim: GOLD, legs: "robe", hem: "ankle", sleeves: "long", cape: true, capeColor: "#2f3f8f",
      front: (c) => { let s = ""; for (let y = c.shY + 40; y < c.tb - 10; y += 34) for (let x = -c.hw + 10; x < c.hw; x += 30) s += fleur(x + ((y / 34) % 2) * 15, y, GOLD);
        return s + ermineCape(-c.hw - 8, c.hw + 10, c.shY - 4, 30) + S.line(22 + c.lean, c.shY + 60, 20, c.tb, c.trim, 5); } },
    doublet: { main: "#7a1f2e", trim: GOLD, pants: "#1d1d22", hem: "hip", sleeves: "wide", shoes: "shoes",
      front: (c) => [-0.6, -0.3, 0, 0.3, 0.6].map((q) => S.line(c.hw * q + 10, c.shY + 18, c.hw * q + 8, c.hipY - 6, shade(c.main, 0.25), 4, { opacity: 0.8 })).join("") +
        btns(28 + c.lean, c.shY + 16, 6, GOLD, 16) + ruff(22 + c.lean, c.shY - 6, 26) + belt(c, "#3a2a20", GOLD) },
    tudor_gown: { main: "#2b2b4a", trim: GOLD, legs: "gown", hem: "ankle", sleeves: "wide",
      front: (c) => S.path(`M${4 + c.lean},${c.shY + 6} L${36 + c.lean},${c.shY + 6} L${22},${c.hipY + 6} Z`, c.trim) + scales(8 + c.lean, 34 + c.lean, c.shY + 12, c.hipY - 10, "#b8202a", 8, 8) +
        ruff(20 + c.lean, c.shY - 8, 30) + S.path(`M${-c.hw},${c.tb - 30} L${c.hw * 2},${c.tb - 30}`, "none", { stroke: c.trim, "stroke-width": 8 }) },
    cardinal_robe: { main: "#b8202a", trim: "#b8202a", legs: "robe", hem: "ankle", sleeves: "long",
      front: (c) => btns(24 + c.lean, c.shY + 10, 12, shade(c.main, -0.25), 22, 3.2) + S.path(`M${-c.hw - 6},${c.shY + 2} Q0,${c.shY + 60} ${c.hw + 8},${c.shY + 2} L${c.hw + 6},${c.shY + 56} Q0,${c.shY + 96} ${-c.hw - 4},${c.shY + 56} Z`, shade(c.main, -0.06), ol(c.main, 1.6)) +
        S.path(`M${22 + c.lean},${c.shY + 40} l0,26 M${14 + c.lean},${c.shY + 50} l16,0`, "none", { stroke: GOLD, "stroke-width": 4 }) + belt(c, shade(c.main, -0.2)) },
    redcoat: { main: "#b8202a", trim: WHITE, pants: "#f0ece2", hem: "thigh", shoes: "boots", bootColor: "#1d1d22",
      front: (c) => S.path(`M${-c.hw + 6},${c.shY + 6} L${c.hw},${c.hipY - 6} M${c.hw * 0.4},${c.shY + 4} L${-c.hw + 4},${c.hipY}`, "none", { stroke: WHITE, "stroke-width": 8 }) +
        btns(30 + c.lean, c.shY + 12, 6, GOLD, 18) + S.rect(-c.hw + 4, c.shY - 8, c.hw * 2, 12, "#1f2f5a", { rx: 4 }) + S.rect(-c.hw + 2, c.shY - 6, 24, 10, GOLD, { rx: 3 }) },
    napoleon_coat: { main: "#1f2f5a", trim: GOLD, pants: "#f0ece2", hem: "knee", shoes: "boots", bootColor: "#1d1d22",
      front: (c) => S.rect(16 + c.lean, c.shY + 4, 18, c.hipY - c.shY, "#f0ece2") + btns(36 + c.lean, c.shY + 14, 6, GOLD, 18) +
        S.path(`M${-c.hw + 4},${c.shY - 8} q14,-8 30,0 l-4,12 q-12,-4 -26,0 Z`, GOLD) + [0, 1, 2, 3].map((i) => S.line(-c.hw + 6 + i * 7, c.shY + 4, -c.hw + 6 + i * 7, c.shY + 16, GOLD, 2)).join("") +
        S.line(-c.hw + 4, c.hipY - 20, c.hw, c.hipY - 30, "#b8202a", 6) },
    mughal_armor: { main: "#e0a040", trim: "#b8202a", pants: "#f0ece2", hem: "knee", legs: "pants", shoes: "boots", bootColor: "#7a3f2a",
      front: (c) => S.rect(-c.hw + 4, c.shY + 6, c.hw * 2 - 4, c.hipY - c.shY - 10, "#9aa1a7", { rx: 10, opacity: 0.95 }) + scales(-c.hw + 8, c.hw - 4, c.shY + 10, c.hipY - 10, "#7c838a", 12, 8) +
        S.circ(14 + c.lean, c.shY + 50, 18, GOLD, ol(GOLD, 1.5)) + S.circ(14 + c.lean, c.shY + 50, 8, "#b8202a") + S.rect(-c.hw, c.hipY - 10, c.hw * 2 + 6, 18, c.trim, { rx: 6 }) },
    lamellar_armor: { main: "#7a2a2a", trim: GOLD, pants: "#3a2a20", hem: "thigh", shoes: "boots", bootColor: "#3a2a20",
      front: (c) => { let s = ""; for (let y = c.shY + 10; y < c.tb - 6; y += 12) for (let x = -c.hw + 6; x < c.hw; x += 12) s += S.rect(x, y, 10, 10, shade(c.main, ((x + y) % 24) ? 0.05 : -0.05), { rx: 2, stroke: shade(c.main, -0.35), "stroke-width": 1 });
        return s + S.circ(14 + c.lean, c.shY + 44, 14, GOLD, ol(GOLD, 1.4)) + belt(c, "#3a2a20", GOLD); } },
    deel: { main: "#2f5f8f", trim: "#8a6a45", pants: "#3a2a20", hem: "knee", shoes: "boots", bootColor: "#5a3a22",
      front: (c) => S.path(`M${4 + c.lean},${c.shY - 4} Q${30 + c.lean},${c.shY + 30} ${c.hw},${c.shY + 60}`, "none", { stroke: c.trim, "stroke-width": 12, "stroke-linecap": "round" }) +
        S.rect(-c.hw, c.hipY - 14, c.hw * 2 + 6, 18, "#d9aa45", { rx: 5 }) + S.line(c.hw * 0.4, c.hipY, c.hw * 0.5, c.tb, c.trim, 6) },
    kaftan: { main: "#1f5f4a", trim: GOLD, legs: "robe", hem: "ankle", sleeves: "long",
      front: (c) => { let s = S.path(`M${10 + c.lean},${c.shY - 4} L${4},${c.tb} M${34 + c.lean},${c.shY - 4} L${40},${c.tb}`, "none", { stroke: "#8a6a45", "stroke-width": 10 });
        for (let y = c.shY + 30; y < c.tb - 10; y += 40) s += S.circ(-c.hw * 0.4, y, 8, "none", { stroke: GOLD, "stroke-width": 2 }) + S.circ(c.hw * 0.6, y + 20, 8, "none", { stroke: GOLD, "stroke-width": 2 });
        return s + S.rect(-c.hw, c.hipY - 12, c.hw * 2 + 6, 16, GOLD, { rx: 5 }); } },
    pinstripe_suit: { main: "#34343c", trim: "#f2efe8", pants: "#34343c", hem: "hip", collar: "suit", tie: true,
      front: (c) => [-0.7, -0.4, -0.1, 0.2, 0.5, 0.8].map((q) => S.line(c.hw * q, c.shY + 6, c.hw * q, c.hipY + 4, "#7a7a84", 1.4, { opacity: 0.8 })).join("") + S.rect(c.hw * 0.3, c.shY + 26, 16, 6, WHITE) },
    persian_robe: { main: "#5a2a6a", trim: GOLD, legs: "robe", hem: "ankle", sleeves: "wide",
      front: (c) => scales(-c.hw + 6, c.hw, c.shY + 10, c.hipY - 6, GOLD, 16, 12) + S.rect(-c.hw, c.hipY - 12, c.hw * 2 + 6, 16, GOLD, { rx: 5 }) + S.line(22 + c.lean, c.hipY, 20, c.tb, c.trim, 6) },
    dhoti: { main: "#f4f1ea", trim: "#f4f1ea", legs: "wide", hem: "hip", sleeves: "none", skinTorso: true, pants: "#f4f1ea", shoes: "sandals",
      front: (c) => S.path(`M${c.hw},${c.shY - 4} Q${0},${c.shY + 40} ${-c.hw},${c.hipY}`, "none", { stroke: "#efe8da", "stroke-width": 26, "stroke-linecap": "round" }) },
  };
  // front-view details (c.cx = turn shift; torso spans -hw..hw)
  const FDv = {
    court_coat: (c) => { const x = c.cx || 0; return S.rect(x - 16, c.shY + 2, 32, c.hipY - c.shY + 6, "#efe2c0", ol("#efe2c0", 1.4)) + btns(x, c.shY + 26, 5, GOLD, 18) +
      S.path(`M${x - 16},${c.shY - 4} L${x - 26},${c.tb} M${x + 16},${c.shY - 4} L${x + 26},${c.tb}`, "none", { stroke: c.trim, "stroke-width": 5 }) +
      S.path(`M${-c.hw + 2},${c.hipY + 10} l30,0 M${c.hw - 2},${c.hipY + 10} l-30,0`, "none", { stroke: c.trim, "stroke-width": 4 }) + jabot(x, c.shY - 6); },
    ermine_robe: (c) => { let s = ""; for (let y = c.shY + 44; y < c.tb - 10; y += 34) for (let x = -c.hw + 12; x < c.hw; x += 30) s += fleur(x + ((y / 34) % 2) * 15, y, GOLD);
      return s + S.line((c.cx || 0), c.shY + 50, (c.cx || 0), c.tb, c.trim, 6) + ermineCape(-c.hw - 10, c.hw + 10, c.shY - 6, 32); },
    doublet: (c) => { const x = c.cx || 0; return [-0.66, -0.33, 0.33, 0.66].map((q) => S.line(c.hw * q, c.shY + 20, c.hw * q * 0.9, c.hipY - 8, shade(c.main, 0.25), 4, { opacity: 0.85 })).join("") +
      S.rect(x - 7, c.shY + 6, 14, c.hipY - c.shY - 10, shade(c.main, -0.12)) + btns(x, c.shY + 16, 7, GOLD, 16) + ruff(x, c.shY - 10, 30) + belt(c, "#3a2a20", GOLD, x); },
    tudor_gown: (c) => { const x = c.cx || 0; return S.path(`M${x - 26},${c.shY + 6} L${x + 26},${c.shY + 6} L${x},${c.hipY + 10} Z`, c.trim, ol(c.trim, 1.4)) +
      scales(x - 18, x + 18, c.shY + 12, c.hipY - 12, "#b8202a", 8, 8) + ruff(x, c.shY - 12, 34) + S.path(`M${-c.hw * 1.6},${c.tb - 30} L${c.hw * 1.6},${c.tb - 30}`, "none", { stroke: c.trim, "stroke-width": 8 }); },
    cardinal_robe: (c) => { const x = c.cx || 0; return btns(x, c.shY + 14, 13, shade(c.main, -0.25), 22, 3.2) +
      S.path(`M${-c.hw - 8},${c.shY - 2} Q${x},${c.shY + 30} ${c.hw + 8},${c.shY - 2} L${c.hw + 8},${c.shY + 52} Q${x},${c.shY + 82} ${-c.hw - 8},${c.shY + 52} Z`, shade(c.main, -0.06), ol(c.main, 1.6)) +
      S.path(`M${x},${c.shY + 60} l0,30 M${x - 10},${c.shY + 70} l20,0`, "none", { stroke: GOLD, "stroke-width": 4 }) + S.rect(-c.hw + 2, c.hipY - 8, c.hw * 2 - 4, 14, shade(c.main, -0.2), { rx: 5 }); },
    redcoat: (c) => { const x = c.cx || 0; return S.path(`M${-c.hw + 8},${c.shY + 4} L${c.hw - 10},${c.hipY - 4} M${c.hw - 8},${c.shY + 4} L${-c.hw + 10},${c.hipY - 4}`, "none", { stroke: WHITE, "stroke-width": 9 }) +
      S.circ(x, (c.shY + c.hipY) / 2, 7, GOLD, ol(GOLD, 1)) + btns(x - 14, c.shY + 14, 6, GOLD, 18) + btns(x + 14, c.shY + 14, 6, GOLD, 18) +
      S.rect(x - 20, c.shY - 14, 40, 14, "#1f2f5a", { rx: 4 }) + S.path(`M${-c.hw - 6},${c.shY + 2} q16,-12 34,-2 M${c.hw + 6},${c.shY + 2} q-16,-12 -34,-2`, "none", { stroke: GOLD, "stroke-width": 7, "stroke-linecap": "round" }); },
    napoleon_coat: (c) => { const x = c.cx || 0; return S.path(`M${x - 18},${c.shY - 4} L${x + 18},${c.shY - 4} L${x + 16},${c.hipY + 6} L${x - 16},${c.hipY + 6} Z`, "#f0ece2", ol("#f0ece2", 1.4)) +
      btns(x - 24, c.shY + 14, 6, GOLD, 18) + btns(x + 24, c.shY + 14, 6, GOLD, 18) +
      S.path(`M${-c.hw - 10},${c.shY + 4} q18,-14 38,-2 l-4,12 q-16,-6 -32,2 Z M${c.hw + 10},${c.shY + 4} q-18,-14 -38,-2 l4,12 q16,-6 32,2 Z`, GOLD, ol(GOLD, 1.2)) +
      [0, 1, 2, 3, 4].map((i) => S.line(-c.hw - 6 + i * 7, c.shY + 10, -c.hw - 6 + i * 7, c.shY + 24, GOLD, 2) + S.line(c.hw + 6 - i * 7, c.shY + 10, c.hw + 6 - i * 7, c.shY + 24, GOLD, 2)).join("") +
      S.path(`M${-c.hw + 4},${c.hipY - 14} L${c.hw - 4},${c.hipY - 14}`, "none", { stroke: "#b8202a", "stroke-width": 8 }); },
    mughal_armor: (c) => { const x = c.cx || 0; return S.path(`M${-c.hw + 6},${c.shY + 6} Q${x},${c.shY - 2} ${c.hw - 6},${c.shY + 6} L${c.hw - 8},${c.hipY - 8} L${-c.hw + 8},${c.hipY - 8} Z`, "#9aa1a7", ol("#9aa1a7", 1.4)) +
      scales(-c.hw + 10, c.hw - 10, c.shY + 12, c.hipY - 12, "#7c838a", 12, 8) + S.circ(x, c.shY + 52, 20, GOLD, ol(GOLD, 1.5)) + S.circ(x, c.shY + 52, 9, "#b8202a") +
      S.rect(-c.hw - 2, c.hipY - 12, c.hw * 2 + 4, 18, c.trim, { rx: 6 }) + S.path(`M${x + 10},${c.hipY + 4} l-6,40 l14,-6 Z`, "#8a8f96"); },
    lamellar_armor: (c) => { let s = ""; for (let y = c.shY + 10; y < c.tb - 6; y += 12) for (let x = -c.hw + 6; x < c.hw - 4; x += 12) s += S.rect(x, y, 10, 10, shade(c.main, ((x + y) % 24) ? 0.05 : -0.05), { rx: 2, stroke: shade(c.main, -0.35), "stroke-width": 1 });
      return s + S.circ(c.cx || 0, c.shY + 46, 16, GOLD, ol(GOLD, 1.4)) + S.rect(-c.hw + 2, c.hipY - 8, c.hw * 2 - 4, 14, "#3a2a20", { rx: 4 }); },
    deel: (c) => { const x = c.cx || 0; return S.path(`M${x - 14},${c.shY - 8} Q${x + 20},${c.shY + 40} ${c.hw - 4},${c.shY + 70}`, "none", { stroke: c.trim, "stroke-width": 13, "stroke-linecap": "round" }) +
      S.rect(-c.hw + 2, c.hipY - 14, c.hw * 2 - 4, 18, "#d9aa45", { rx: 5 }) + S.line(c.hw * 0.5, c.hipY, c.hw * 0.6, c.tb, c.trim, 7); },
    kaftan: (c) => { const x = c.cx || 0; let s = S.path(`M${x - 18},${c.shY - 6} L${x - 26},${c.tb} M${x + 18},${c.shY - 6} L${x + 26},${c.tb}`, "none", { stroke: "#8a6a45", "stroke-width": 11 });
      for (let y = c.shY + 30; y < c.tb - 10; y += 40) s += S.circ(-c.hw * 0.55, y, 8, "none", { stroke: GOLD, "stroke-width": 2 }) + S.circ(c.hw * 0.55, y + 20, 8, "none", { stroke: GOLD, "stroke-width": 2 });
      return s + S.rect(-c.hw + 2, c.hipY - 12, c.hw * 2 - 4, 16, GOLD, { rx: 5 }); },
    pinstripe_suit: (c) => [-0.75, -0.45, -0.15, 0.15, 0.45, 0.75].map((q) => S.line(c.hw * q, c.shY + 8, c.hw * q * 0.95, c.hipY + 4, "#7a7a84", 1.4, { opacity: 0.8 })).join("") +
      FS.front.detail("suit")(c),
    persian_robe: (c) => scales(-c.hw + 8, c.hw - 6, c.shY + 12, c.hipY - 8, GOLD, 16, 12) + S.rect(-c.hw + 2, c.hipY - 12, c.hw * 2 - 4, 16, GOLD, { rx: 5 }) + S.line(c.cx || 0, c.hipY, c.cx || 0, c.tb, c.trim, 6),
    dhoti: (c) => S.path(`M${c.hw - 6},${c.shY - 6} Q${c.cx || 0},${c.shY + 50} ${-c.hw + 4},${c.hipY + 4}`, "none", { stroke: "#efe8da", "stroke-width": 28, "stroke-linecap": "round" }) +
      S.path(`M${c.hw - 6},${c.shY - 6} Q${c.cx || 0},${c.shY + 50} ${-c.hw + 4},${c.hipY + 4}`, "none", { stroke: "#d8d0bf", "stroke-width": 2, opacity: 0.7 }),
  };
  for (const k of Object.keys(CS)) {
    FS.wardrobe.addCostume(k, CS[k]);
    if (FS.front && FS.front.addDetail && FDv[k]) FS.front.addDetail(k, FDv[k]);
  }

  // =================================================================== PROPS
  const P2 = {
    chandelier: (P, T) => { let s = S.line(0, -900, 0, -620, "#8a6a35", 4) + S.path("M-110,-560 Q0,-500 110,-560 L90,-540 Q0,-490 -90,-540 Z", GOLD, ol(GOLD, 1.5));
      for (let i = -2; i <= 2; i++) s += S.line(i * 44, -556 + Math.abs(i) * 6, i * 44, -590, GOLD, 4) + S.ell(i * 44, -604 - Math.sin(T * 9 + i) * 2, 6, 12, "#ffd98a") + S.glow(i * 44, -604, 40, "#ffe6a8", 0.4);
      return s + S.circ(0, -620, 14, GOLD) + [-60, -20, 20, 60].map((x) => S.path(`M${x},-540 l-4,16 l4,8 l4,-8 Z`, "#cfe8f0", { opacity: 0.9 })).join(""); },
    candelabra: (P, T) => S.rect(-30, -10, 60, 10, GOLD, { rx: 3 }) + S.line(0, -10, 0, -150, GOLD, 7) + S.path("M-60,-120 Q0,-80 60,-120", "none", { stroke: GOLD, "stroke-width": 6 }) +
      [-60, 0, 60].map((x) => S.rect(x - 6, -170 + (x ? 30 : 0), 12, 34, WHITE, { rx: 3 }) + S.ell(x, -180 + (x ? 30 : 0) - Math.sin(T * 9 + x) * 2, 6, 12, "#ffb84a") + S.glow(x, -180 + (x ? 30 : 0), 46, "#ffe6a8", 0.4)).join(""),
    chessboard: (P) => { let s = S.rect(-120, -140, 240, 20, P.wood, { rx: 4 }) + S.rect(-100, -120, 14, 120, P.wood2) + S.rect(86, -120, 14, 120, P.wood2);
      for (let i = 0; i < 8; i++) for (let j = 0; j < 3; j++) s += S.rect(-96 + i * 24, -168 + j * 10, 24, 10, (i + j) % 2 ? "#f2e6c8" : "#5a3a29");
      return s + S.path("M-40,-176 l-8,-30 l16,0 Z M40,-176 l-10,-34 q10,-12 20,0 l-10,34 Z", INK) + S.circ(-40, -212, 8, INK) + S.path("M10,-176 l-6,-24 l12,0 Z", WHITE, ol(WHITE, 1)); },
    goblet: () => S.path("M-26,-120 Q-28,-70 0,-62 Q28,-70 26,-120 Z", GOLD, ol(GOLD)) + S.rect(-4, -62, 8, 46, GOLD) + S.ell(0, -12, 24, 8, GOLD, ol(GOLD)) + S.ell(0, -118, 24, 6, "#7a1f2e"),
    mask: () => S.path("M-60,-80 Q0,-110 60,-80 Q66,-40 30,-34 Q0,-56 -30,-34 Q-66,-40 -60,-80 Z", "#f4f1ea", ol("#f4f1ea")) + S.ell(-28, -68, 12, 8, INK) + S.ell(28, -68, 12, 8, INK) +
      S.path("M60,-80 Q90,-110 100,-150", "none", { stroke: "#b8202a", "stroke-width": 5 }) + S.line(0, -34, 0, 40, P2_WOOD, 5),
    war_drum: (P, T) => S.rect(-70, -150, 140, 140, "#8a3a2a", { rx: 10, stroke: "#4a2a1a", "stroke-width": 3 }) + S.ell(0, -150, 70, 20, "#efe2c0", ol("#efe2c0")) +
      [-50, -20, 10, 40].map((x) => S.line(x, -150, x + 20, -10, "#e2c25a", 3)).join("") + S.line(-60, -160 - Math.abs(Math.sin(T * 5)) * 30, -10, -200, "#6d4631", 6),
    yurt: (P) => S.path("M-260,0 L-260,-180 Q0,-330 260,-180 L260,0 Z", "#efe6d2", ol("#efe6d2")) + S.path("M-260,-180 Q0,-330 260,-180", "none", { stroke: "#b8302a", "stroke-width": 12 }) +
      S.rect(-50, -140, 100, 140, "#b8302a", { rx: 6 }) + [-200, -120, 120, 200].map((x) => S.line(x, -160, x, -20, "#c9b28a", 4)).join(""),
    crown_cushion: () => S.path("M-70,-40 Q0,-70 70,-40 L60,0 L-60,0 Z", "#8f1f2e", ol("#8f1f2e")) + S.path("M-36,-56 L-36,-96 L-18,-74 L0,-104 L18,-74 L36,-96 L36,-56 Z", GOLD, ol(GOLD)) + S.circ(0, -62, 6, "#b8302a"),
    painting: (P) => S.rect(-130, -560, 260, 200, GOLD, { rx: 6, stroke: "#8a6a35", "stroke-width": 4 }) + S.rect(-114, -544, 228, 168, "#5f7a8a") + S.path("M-114,-420 Q-40,-470 20,-430 Q70,-400 114,-440 L114,-376 L-114,-376 Z", "#5f7a4a") +
      S.circ(50, -500, 18, "#f2d36b"),
  };
  const P2_WOOD = "#6d4631";
  FS.props.add(P2);

  // =================================================================== PLACES
  const { G } = FS.sets.helpers;
  const R = FS.sets.register;
  const SL = { left: 790, right: 1210, center: 1000, far_left: 560, far_right: 1440, center_left: 880, center_right: 1120 };
  const info = (label, extra = {}) => Object.assign({ slots: SL, label }, extra);
  const sky = (top, bottom) => S.rect(-1200, -1600, 4400, 2900 + 1600, top) + S.rect(-1200, 600, 4400, 700, bottom, { opacity: 0.6 });
  const floorTiles = (c1, c2, lines = true) => { let s = S.rect(-1200, G, 4400, 1800, c1); if (lines) { for (let i = 1; i < 14; i++) s += S.line(-1200, G + Math.pow(i, 1.6) * 18, 3200, G + Math.pow(i, 1.6) * 18, c2, 3); for (let i = -16; i <= 16; i++) s += S.line(1000 + i * 90, G, 1000 + i * 260, G + 1600, c2, 3); } return s; };
  const checker = (c1, c2) => { let s = S.rect(-1200, G, 4400, 1800, c1); for (let r = 0; r < 12; r++) { const y0 = G + Math.pow(r, 1.6) * 18, y1 = G + Math.pow(r + 1, 1.6) * 18; for (let i = -24; i < 24; i++) if ((i + r) % 2) { const xa = 1000 + i * (90 + r * 14), xb = 1000 + (i + 1) * (90 + r * 14), xc = 1000 + (i + 1) * (90 + (r + 1) * 14), xd = 1000 + i * (90 + (r + 1) * 14); s += S.path(`M${xa},${y0} L${xb},${y0} L${xc},${y1} L${xd},${y1} Z`, c2); } } return s; };
  const archWindow = (x, y, w, h, frame, glass) => S.path(`M${x - w / 2},${y + h} L${x - w / 2},${y + w / 2} Q${x},${y - w * 0.2} ${x + w / 2},${y + w / 2} L${x + w / 2},${y + h} Z`, frame) +
    S.path(`M${x - w / 2 + 12},${y + h - 10} L${x - w / 2 + 12},${y + w / 2 + 4} Q${x},${y} ${x + w / 2 - 12},${y + w / 2 + 4} L${x + w / 2 - 12},${y + h - 10} Z`, glass);

  R("versailles_hall", info("baroque royal palace (Versailles style): hall of mirrors, gold mouldings, chandeliers, marble floor, painted ceiling", { seat: "throne", seatY: 172 }), (P, ctx) => {
    let s = S.rect(-1200, -1600, 4400, 4000, "#efe2c4");
    s += S.rect(-1200, 180, 4400, 70, "#d9b866") + S.rect(-1200, 250, 4400, 30, "#c9a24a");
    for (let x = -900; x < 3000; x += 360) {
      s += archWindow(x, 380, 220, 620, "#d9b866", "#cfe0e6") + S.path(`M${x},430 L${x},1000 M${x - 90},700 L${x + 90},700`, "none", { stroke: "#b8a070", "stroke-width": 4, opacity: 0.6 });
      s += S.rect(x + 150, 340, 60, 700, "#e6d2a0", { stroke: "#c9a24a", "stroke-width": 4 }) + S.rect(x + 140, 320, 80, 30, "#d9b866");
    }
    s += FS.props.draw({ kind: "chandelier", x: 560 }, ctx) + FS.props.draw({ kind: "chandelier", x: 1440 }, ctx);
    s += S.rect(-1200, 1040, 4400, 260, "#d9c48f") + S.rect(-1200, 1030, 4400, 14, "#c9a24a");
    return s + checker("#efe8dc", "#3a3438") + S.path(`M860,${G} L1140,${G} L1400,${G + 1600} L600,${G + 1600} Z`, "#8f1f2e", { opacity: 0.85 });
  });
  R("renaissance_city", info("Renaissance Italian city (Florence/Rome): terracotta dome, stone towers, arcades, piazza with a fountain"), (P, ctx) => {
    let s = sky("#9fc8e0", "#f2dcb4");
    s += S.path("M300,760 Q300,520 520,500 Q740,520 740,760 Z", "#c9653a", ol("#c9653a")) + S.rect(470, 440, 100, 70, "#efe2c8") + S.path("M490,440 Q520,380 550,440 Z", "#c9653a") +
      [340, 420, 620, 700].map((x) => S.line(x, 760, x - 20 + (x - 520) * 0.2, 560, "#f2e6c8", 4)).join("");
    s += S.rect(1300, 300, 110, 780, "#c9a882", ol("#c9a882")) + S.rect(1290, 280, 130, 40, "#b8956a") + [1320, 1360, 1390].map((x) => S.rect(x - 8, 320, 16, 30, "#4a3a30")).join("");
    for (let x = -600; x < 2800; x += 300) s += S.rect(x, 760 + ((x / 300) % 2) * 40, 280, 400, ["#e8cfa0", "#dcb98a", "#efd9b0"][Math.abs(x / 300) % 3 | 0], ol("#e8cfa0", 1.5)) +
      [40, 120, 200].map((dx) => S.rect(x + dx, 860 + ((x / 300) % 2) * 40, 40, 70, "#6a4a3a", { rx: 18 })).join("") + S.rect(x - 6, 750 + ((x / 300) % 2) * 40, 292, 16, "#c9653a");
    s += S.rect(-1200, 1060, 4400, 240, "#d9c4a0") + [0, 1, 2, 3, 4, 5, 6, 7].map((i) => S.path(`M${-400 + i * 300},1300 L${-400 + i * 300},1140 Q${-250 + i * 300},1040 ${-100 + i * 300},1140 L${-100 + i * 300},1300 Z`, "#8a6a52", { opacity: 0.5 })).join("");
    return s + floorTiles("#d9c49c", "#c4ae86");
  });
  R("cathedral", info("cathedral / church interior: tall gothic arches, stained-glass windows, candles, stone pillars, pews"), (P, ctx) => {
    let s = S.rect(-1200, -1600, 4400, 4000, "#b4aa9a");
    for (let x = -800; x < 2900; x += 420) {
      s += S.path(`M${x - 120},${G} L${x - 120},400 Q${x},120 ${x + 120},400 L${x + 120},${G} Z`, "#9a9082");
      s += archWindow(x, 300, 150, 460, "#7a7064", "#3f5f9f");
      const r = rng(Math.abs(x) + 3);
      for (let i = 0; i < 10; i++) s += S.rect(x - 60 + (i % 3) * 40, 420 + Math.floor(i / 3) * 90, 38, 86, ["#b8302a", "#e2b23c", "#3f8f5a", "#2f6f9f"][Math.floor(r() * 4)], { opacity: 0.8 });
      s += S.rect(x + 160, 300, 70, 1000, "#a89e8e", ol("#a89e8e", 1.5));
    }
    s += FS.props.draw({ kind: "candelabra", x: 520 }, ctx) + FS.props.draw({ kind: "candelabra", x: 1480 }, ctx);
    return s + floorTiles("#9a9286", "#8a8276") + S.path(`M880,${G} L1120,${G} L1300,${G + 1600} L700,${G + 1600} Z`, "#7a1f2e", { opacity: 0.8 });
  });
  R("ottoman_palace", info("Ottoman palace (Topkapi style): Iznik blue tile walls, pointed arches, domes, carpets, cushions", { seat: "throne", seatY: 172 }), (P, ctx) => {
    let s = S.rect(-1200, -1600, 4400, 4000, "#e9e2d2");
    for (let y = 360; y < 1040; y += 60) for (let x = -1200 + ((y / 60) % 2) * 30; x < 3200; x += 60) s += S.rect(x + 4, y + 4, 52, 52, "#f4f1ea") + S.circ(x + 30, y + 30, 14, "#2f6f9f", { opacity: 0.85 }) + S.circ(x + 30, y + 30, 6, "#b8302a");
    for (let x = -700; x < 2900; x += 460) s += S.path(`M${x - 140},1040 L${x - 140},560 Q${x - 140},380 ${x},300 Q${x + 140},380 ${x + 140},560 L${x + 140},1040 Z`, "#2a3a5a", ol("#2a3a5a")) +
      S.path(`M${x - 110},1040 L${x - 110},580 Q${x - 110},420 ${x},350 Q${x + 110},420 ${x + 110},580 L${x + 110},1040 Z`, "#9fc8e0");
    s += S.rect(-1200, 1040, 4400, 260, "#c9a24a") + [-600, -200, 200, 600, 1000, 1400, 1800, 2200].map((x) => S.ell(x, 1240, 80, 36, "#8f1f2e")).join("");
    return s + S.rect(-1200, G, 4400, 1800, "#8f1f2e") + S.rect(-1200, G + 40, 4400, 30, "#c9a24a", { opacity: 0.6 });
  });
  R("steppe", info("open steppe (Mongol grasslands): endless grass, rolling hills, round felt tents (yurts), horses, huge sky"), (P, ctx) => {
    let s = sky("#8fc0e8", "#e8f0e0");
    s += S.path(`M-1200,980 Q-600,880 0,960 Q600,1040 1200,940 Q1800,860 2400,960 Q2800,1000 3200,960 L3200,${G} L-1200,${G} Z`, "#9ab46a");
    s += S.path(`M-1200,1060 Q-400,1000 400,1060 Q1200,1110 2000,1040 Q2600,1000 3200,1060 L3200,${G} L-1200,${G} Z`, "#8aa85a");
    s += S.g(FS.props.draw({ kind: "yurt", x: 300, y: 1060 }, ctx), { transform: "translate(0,0)" }) + S.g(FS.props.draw({ kind: "yurt", x: 1700, y: 1080 }, ctx), {});
    return s + S.rect(-1200, G, 4400, 1800, "#8aa85a") + S.rect(-1200, G - 4, 4400, 10, "#7a9850");
  });
  R("mughal_fort", info("Mughal fort (Red Fort / Lalbagh style): red sandstone walls, white marble domes and chhatris, gardens, water channel"), (P, ctx) => {
    let s = sky("#f2c48a", "#f6e2c4");
    let w = "";
    w += S.rect(-1200, 560, 4400, 520, "#b8553a", ol("#b8553a", 2)) + S.rect(-1200, 540, 4400, 30, "#9a4530");
    for (let x = -1100; x < 3200; x += 70) w += S.rect(x, 500, 40, 44, "#b8553a");
    for (let x = -900; x < 3000; x += 260) w += S.path(`M${x - 40},900 L${x - 40},760 Q${x},700 ${x + 40},760 L${x + 40},900 Z`, "#8a3a26");
    w += S.path("M760,560 L760,360 Q1000,220 1240,360 L1240,560 Z", "#a84a30") + S.path("M880,560 L880,420 Q1000,330 1120,420 L1120,560 Z", "#5a2a1a");
    w += [700, 1300].map((x) => S.path(`M${x - 70},360 Q${x},240 ${x + 70},360 Z`, "#f4f1ea", ol("#f4f1ea")) + S.line(x, 250, x, 220, GOLD, 4) + S.rect(x - 70, 360, 140, 20, "#e6dccb") +
      [-50, 0, 50].map((d) => S.rect(x + d - 6, 380, 12, 180, "#e6dccb")).join("")).join("");
    w += S.path("M920,300 Q1000,140 1080,300 Z", "#f4f1ea", ol("#f4f1ea")) + S.line(1000, 160, 1000, 120, GOLD, 5);
    s += S.g(w, { transform: "translate(0,200) scale(1,0.86)" });
    s += S.rect(-1200, 1080, 4400, 220, "#7a9a5a") + S.rect(900, 1080, 200, 220, "#7fb6d8") + [200, 500, 1500, 1800].map((x) => S.circ(x, 1100, 50, "#4a7a4a")).join("");
    return s + floorTiles("#e6d4b8", "#d4c0a0");
  });
  R("city_1920s", info("1920s city street (Chicago / New York): brick buildings, shop signs, gas street lamps, old cars, newspaper boy corner"), (P, ctx) => {
    let s = sky("#b8b4a8", "#dcd6c8");
    for (let x = -800; x < 3000; x += 340) {
      const h = 500 + ((x / 340) % 3) * 140, c = ["#8a4a3a", "#7a5a4a", "#9a6a4a"][Math.abs(x / 340) % 3 | 0];
      s += S.rect(x, G - h, 320, h, c, ol(c, 1.5));
      for (let y = G - h + 40; y < G - 240; y += 110) for (let i = 0; i < 3; i++) s += S.rect(x + 30 + i * 96, y, 60, 76, "#3a3a44") + S.rect(x + 30 + i * 96, y, 60, 76, "none", { stroke: "#efe2c8", "stroke-width": 4 });
      s += S.rect(x + 20, G - 220, 280, 44, ["#1f3f2f", "#3a1f2f", "#1f2f4a"][Math.abs(x / 340) % 3 | 0]) + S.rect(x + 40, G - 170, 240, 170, "#6a8a9a", { opacity: 0.8 });
    }
    s += [200, 1000, 1800].map((x) => S.line(x, G, x, G - 330, "#2b2b30", 8) + S.rect(x - 22, G - 380, 44, 56, "#2b2b30") + S.rect(x - 16, G - 372, 32, 40, "#ffe6a8", { opacity: 0.9 })).join("");
    s += S.g(S.rect(-160, -110, 300, 70, "#1d1d22", { rx: 14 }) + S.path("M-100,-110 L-60,-170 L80,-170 L110,-110 Z", "#1d1d22") + S.circ(-100, -36, 34, INK) + S.circ(90, -36, 34, INK) + S.circ(-100, -36, 14, METAL) + S.circ(90, -36, 14, METAL), { transform: `translate(1500,${G})` });
    return s + S.rect(-1200, G, 4400, 1800, "#5a5a60") + S.rect(-1200, G, 4400, 40, "#8a8a8e");
  });
  R("chinese_court", info("imperial Chinese court (Forbidden City): red lacquered pillars, golden roof beams, dragon throne, lanterns, stone courtyard", { seat: "throne", seatY: 172 }), (P, ctx) => {
    let s = S.rect(-1200, -1600, 4400, 4000, "#e8d2a8");
    s += S.path("M-1200,360 L3200,360 L3200,300 Q1000,200 -1200,300 Z", "#d9aa45") + S.rect(-1200, 360, 4400, 40, "#2f6f5a");
    for (let x = -900; x < 3000; x += 380) s += S.rect(x - 34, 400, 68, 900, "#b8202a", ol("#b8202a")) + S.rect(x - 44, 400, 88, 30, "#d9aa45") + S.rect(x - 44, 1270, 88, 30, "#4a4a4a");
    s += [500, 1500].map((x) => S.line(x, 400, x, 640, "#3a2a20", 3) + S.ell(x, 700, 40, 52, "#d0302a", ol("#d0302a")) + S.rect(x - 20, 648, 40, 10, "#d9aa45") + S.rect(x - 20, 742, 40, 10, "#d9aa45")).join("");
    s += S.path("M780,1300 L780,900 Q1000,820 1220,900 L1220,1300 Z", "#d9aa45", ol("#d9aa45")) + S.path("M840,1300 L840,950 Q1000,890 1160,950 L1160,1300 Z", "#b8202a");
    return s + floorTiles("#c9c2b4", "#b4ad9f");
  });
  R("war_council", info("war tent / council: canvas tent walls, a big map table, banners, candles, weapons rack"), (P, ctx) => {
    let s = S.rect(-1200, -1600, 4400, 4000, "#d9c49c");
    for (let x = -1200; x < 3200; x += 200) s += S.path(`M${x},200 Q${x + 100},260 ${x + 200},200 L${x + 200},1300 L${x},1300 Z`, (x / 200) % 2 ? "#cdb88e" : "#d9c49c");
    s += S.path("M-1200,200 L1000,-40 L3200,200", "none", { stroke: "#8a6a45", "stroke-width": 14 });
    s += [450, 1550].map((x, i) => S.line(x, 620, x, 1300, "#6d4631", 8) + S.path(`M${x},630 L${x + 120},650 L${x + 120},840 L${x},820 Z`, ["#8f1f2e", "#2f4f8f"][i], ol(["#8f1f2e", "#2f4f8f"][i]))).join("");
    s += FS.props.draw({ kind: "map_table", x: 1000 }, ctx);
    s += FS.props.draw({ kind: "sword_rack", x: 1700 }, ctx) + FS.props.draw({ kind: "candelabra", x: 300 }, ctx);
    return s + S.rect(-1200, G, 4400, 1800, "#a8946c") + S.rect(-1200, G - 4, 4400, 10, "#988460");
  });
})();
