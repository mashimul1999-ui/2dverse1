/*
 * THE ITEM LIBRARY (v5): small things that build believable places - shop goods, furniture, street furniture,
 * heist gear, ritual objects, hospital and school things, vehicles, food, nature ...
 *
 * Every item is drawn the same way (flat fill + darker outline + one highlight + soft floor shadow), with its
 * base at (0,0) and the floor at y = 0, so the director can drop any of them anywhere:
 *     { kind: "safe", x: 1380 }                 on the floor
 *     { kind: "cash_stack", on: "table" }       on the table of the set
 *     { kind: "wanted_poster", on: "wall" }     on the wall
 * Items people carry are in FS.props.HELD (flashlight, crowbar, lockpick, keys, shopping bags ...).
 * The Python side (src/items.py) knows the words for every item (English + Bangla) and where it belongs.
 */
(function () {
  const { shade, S, f, rng, esc } = FS.util;
  const ol = (c, w = 2.4) => ({ stroke: shade(c, -0.4), "stroke-width": w, "stroke-linejoin": "round", "stroke-linecap": "round" });
  const R = (x, y, w, h, c, o = {}) => S.rect(x, y, w, h, c, Object.assign(ol(c), o));
  const E = (cx, cy, rx, ry, c, o = {}) => S.ell(cx, cy, rx, ry, c, Object.assign(ol(c), o));
  const C = (cx, cy, r, c, o = {}) => S.circ(cx, cy, r, c, Object.assign(ol(c), o));
  const Pa = (d, c, o = {}) => S.path(d, c, Object.assign(ol(c), o));
  const L = (x1, y1, x2, y2, c, w = 4) => S.line(x1, y1, x2, y2, c, w);
  const shadow = (w, op = 0.16) => S.ell(0, 2, w, Math.max(5, w * 0.11), `rgba(40,30,20,${op})`);
  const hi = (x, y, w, h, op = 0.25) => S.rect(x, y, w, h, "#ffffff", { opacity: op, rx: Math.min(w, h) / 2 });
  const T = (x, y, txt, size, c, o = {}) => `<text x="${f(x)}" y="${f(y)}" font-size="${size}" font-weight="${o.w || 700}" text-anchor="middle" fill="${c}" ` +
    `font-family="'Hind Siliguri','Noto Sans Bengali',Lora,sans-serif"${o.op ? ` opacity="${o.op}"` : ""}>${esc(String(txt))}</text>`;
  const STEEL = "#8d969e", STEEL2 = "#6f7880", GOLD = "#d9aa45", WOOD = "#8a5a36", WOOD2 = "#6d4631", GLASS = "#bfe0ea", RED = "#c0392b",
    GREEN = "#3f7f5a", CREAM = "#f4ecdd", INK = "#2a2421", PAPER = "#fbf7ee", DARK = "#33302e", NAVY = "#2c3e66", BRICK = "#a5523a";
  const glow = (x, y, r, c, op) => S.glow(x, y, r, c, op);
  const pick = (arr, i) => arr[((i % arr.length) + arr.length) % arr.length];
  const FRUIT = ["#d0402a", "#e2a43a", "#7fae3e", "#e8c64a", "#c9652f", "#8e3b6f"];
  const CLOTH = ["#c94a20", "#2f6f8f", "#d8a54a", "#4c8a5a", "#8e3b6f", "#e07a5f", "#3d5a80", "#f2cc8f"];

  // ------------------------------------------------------------------ helpers used by several items
  const bottle = (x, y, h, c, label) => R(x - h * 0.16, y - h * 0.72, h * 0.32, h * 0.72, c, { rx: h * 0.08, opacity: 0.92 }) + R(x - h * 0.07, y - h, h * 0.14, h * 0.3, c, { rx: 3 }) +
    R(x - h * 0.09, y - h - 4, h * 0.18, 7, DARK, { rx: 2 }) + (label ? R(x - h * 0.14, y - h * 0.5, h * 0.28, h * 0.2, label, { rx: 2 }) : "") + hi(x - h * 0.1, y - h * 0.66, 3, h * 0.5);
  const jar = (x, y, w, h, c) => R(x - w / 2, y - h, w, h, GLASS, { rx: 6, opacity: 0.85 }) + S.rect(x - w / 2 + 3, y - h * 0.7, w - 6, h * 0.66, c, { rx: 4 }) + R(x - w / 2 - 2, y - h - 8, w + 4, 9, WOOD2, { rx: 3 });
  const box = (x, y, w, h, c) => R(x - w / 2, y - h, w, h, c, { rx: 3 }) + S.line(x - w / 2 + 4, y - h * 0.55, x + w / 2 - 4, y - h * 0.55, shade(c, -0.18), 2);
  const fruitPile = (x, y, w, n, seed, colors) => {
    const r = rng(seed);
    let s = "";
    for (let i = 0; i < n; i++) {
      const row = Math.floor(i / 6), j = i % 6, rad = 13 + r() * 3;
      s += C(x - w / 2 + 18 + j * ((w - 30) / 5) + (row % 2) * 9, y - 12 - row * 19, rad, pick(colors, Math.floor(r() * 9)), { "stroke-width": 1.6 });
    }
    return s;
  };
  const shelf = (x, y, w, c = WOOD) => R(x - w / 2, y - 8, w, 10, c, { rx: 2 });
  const person = (x, y, h, c) => C(x, y - h + h * 0.16, h * 0.16, shade(c, 0.1)) + Pa(`M${x - h * 0.24},${y} Q${x - h * 0.24},${y - h * 0.62} ${x},${y - h * 0.64} Q${x + h * 0.24},${y - h * 0.62} ${x + h * 0.24},${y} Z`, c);
  const wheel = (x, y, r) => C(x, y, r, "#2b2b30") + C(x, y, r * 0.45, "#9aa0a6", { "stroke-width": 1.6 });
  const car = (body, w, h, opts = {}) => shadow(w * 0.55) + wheel(-w * 0.32, -h * 0.18, h * 0.2) + wheel(w * 0.32, -h * 0.18, h * 0.2) +
    Pa(`M${-w / 2},${-h * 0.2} L${-w / 2},${-h * 0.55} Q${-w / 2 + 10},${-h * 0.62} ${-w * 0.32},${-h * 0.64} L${-w * 0.22},${-h} L${w * 0.22},${-h} L${w * 0.34},${-h * 0.64} Q${w / 2 - 6},${-h * 0.6} ${w / 2},${-h * 0.5} L${w / 2},${-h * 0.2} Z`, body) +
    Pa(`M${-w * 0.27},${-h * 0.66} L${-w * 0.19},${-h * 0.93} L${-w * 0.02},${-h * 0.93} L${-w * 0.02},${-h * 0.66} Z M${w * 0.02},${-h * 0.66} L${w * 0.02},${-h * 0.93} L${w * 0.19},${-h * 0.93} L${w * 0.29},${-h * 0.66} Z`, GLASS) +
    (opts.stripe ? S.rect(-w / 2 + 4, -h * 0.46, w - 8, h * 0.08, opts.stripe) : "") + (opts.top || "") + R(w / 2 - 14, -h * 0.5, 12, 10, "#ffe6a8", { rx: 3 }) + R(-w / 2 + 2, -h * 0.5, 10, 10, "#d0402a", { rx: 3 });

  const LIB = {
    // ================================================================ heist / crime / police
    safe: (P, Tm, o) => shadow(130) + R(-110, -270, 220, 270, o.color || "#5d6872", { rx: 12 }) + R(-96, -256, 192, 242, shade(o.color || "#5d6872", 0.08), { rx: 8 }) +
      (o.open ? R(-90, -250, 180, 230, "#2b2e33", { rx: 6 }) + shelf(0, -140, 176, "#4a4f55") + [-50, 0, 50].map((x) => R(x - 20, -180, 40, 38, "#6f9f5a", { rx: 3 })).join("") +
        [-40, 10].map((x) => R(x - 28, -70, 56, 28, GOLD, { rx: 3 })).join("") + Pa("M90,-250 L170,-226 L170,-30 L90,-20 Z", shade(o.color || "#5d6872", -0.1))
        : C(-18, -150, 46, "#c9cfd4") + C(-18, -150, 34, "#aeb5bb") + [0, 1, 2, 3, 4, 5, 6, 7].map((i) => { const a = i * Math.PI / 4; return L(-18 + Math.cos(a) * 36, -150 + Math.sin(a) * 36, -18 + Math.cos(a) * 44, -150 + Math.sin(a) * 44, "#5d6872", 3); }).join("") +
          S.g(L(-18, -150, -18, -182, "#3a3f46", 6), { transform: `rotate(${f(Math.sin(Tm * 1.7) * 40)} -18 -150)` }) + C(-18, -150, 7, "#3a3f46") +
          R(50, -190, 16, 90, "#c9cfd4", { rx: 6 }) + R(-80, -238, 70, 18, GOLD, { rx: 3 })) +
      R(-104, -6, 30, 12, "#3a3f46", { rx: 3 }) + R(74, -6, 30, 12, "#3a3f46", { rx: 3 }) + hi(-90, -250, 8, 220, 0.18),
    safe_small: (P, Tm, o) => S.g(LIB.safe(P, Tm, o), { transform: "scale(0.5)" }),
    vault_door: (P, Tm, o) => S.g(C(0, 0, 250, "#7d868e") + C(0, 0, 222, "#9aa3ab") + C(0, 0, 160, "#8a939b") + C(0, 0, 40, "#c9cfd4") +
      [0, 1, 2, 3, 4, 5].map((i) => { const a = i * Math.PI / 3 + Math.sin(Tm * 0.5) * 0.1; return S.line(Math.cos(a) * 40, Math.sin(a) * 40, Math.cos(a) * 130, Math.sin(a) * 130, "#5d6872", 14, { "stroke-linecap": "round" }) + C(Math.cos(a) * 136, Math.sin(a) * 136, 14, "#c9cfd4"); }).join("") +
      [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map((i) => { const a = i * Math.PI / 6; return C(Math.cos(a) * 236, Math.sin(a) * 236, 9, "#5d6872", { "stroke-width": 1.5 }); }).join("") +
      R(230, -60, 46, 120, "#5d6872", { rx: 8 }), { transform: "translate(0,-300)" }),
    gold_bars: () => shadow(80) + [[-60, 0], [0, 0], [60, 0], [-30, -30], [30, -30], [0, -60]].map(([x, y]) => Pa(`M${x - 34},${y} L${x - 26},${y - 30} L${x + 26},${y - 30} L${x + 34},${y} Z`, GOLD) + hi(x - 18, y - 26, 30, 4, 0.5)).join(""),
    cash_stack: () => shadow(70) + [0, 1, 2, 3, 4].map((i) => R(-56 + (i % 2) * 4, -18 - i * 18, 112, 18, "#7fae6a", { rx: 3 }) + S.rect(-10 + (i % 2) * 4, -18 - i * 18, 20, 18, "#e8e0c4")).join(""),
    money_bag: () => shadow(60) + Pa("M-56,0 Q-74,-80 -24,-112 L-30,-132 Q0,-142 30,-132 L24,-112 Q74,-80 56,0 Z", "#c9a06a") + L(-30, -118, 30, -118, "#7a5232", 6) + T(0, -40, "$", 52, "#6d4631"),
    duffel_bag: () => shadow(100) + Pa("M-100,0 Q-112,-70 -80,-90 L80,-90 Q112,-70 100,0 Z", "#2b2b30") + Pa("M-40,-90 Q0,-150 40,-90", "none", { "stroke-width": 8, stroke: "#1d1d20" }) + L(-90, -60, 90, -60, "#55555c", 3),
    jewelry_case: () => R(-120, -170, 240, 170, WOOD2, { rx: 4 }) + R(-120, -260, 240, 92, GLASS, { opacity: 0.55, rx: 4 }) + R(-110, -190, 220, 22, "#7a1f2e", { rx: 3 }) +
      [-80, -30, 20, 70].map((x, i) => Pa(`M${x - 18},-200 Q${x},-170 ${x + 18},-200`, "none", { stroke: i % 2 ? GOLD : "#cfe8ff", "stroke-width": 4 }) + C(x, -176, 6, i % 2 ? "#d0402a" : "#7fd3ff", { "stroke-width": 1 })).join("") + hi(-110, -255, 220, 6, 0.4),
    diamond_pedestal: (P, Tm) => R(-50, -230, 100, 230, CREAM, { rx: 4 }) + R(-62, -246, 124, 18, shade(CREAM, -0.08), { rx: 3 }) + R(-60, -420, 120, 174, GLASS, { opacity: 0.4, rx: 4 }) +
      Pa("M-26,-300 L-14,-318 L14,-318 L26,-300 L0,-268 Z", "#9fe3ff") + glow(0, -300, 70, "#cff4ff", 0.5 + 0.2 * Math.sin(Tm * 4)),
    cctv: (P, Tm) => S.g(R(-8, -10, 16, 30, "#5a5f66") + S.g(R(-60, -24, 90, 34, "#e7e5e0", { rx: 8 }) + C(-58, -7, 12, "#2b2b30") + C(14, -16, 4, RED, { opacity: 0.5 + 0.5 * Math.sin(Tm * 6) }), { transform: `rotate(${f(12 + Math.sin(Tm * 0.8) * 14)})` }), { transform: "translate(0,-560)" }),
    alarm_bell: (P, Tm) => S.g(C(0, 0, 34, RED) + C(0, 0, 10, "#3a3f46"), { transform: "translate(0,-600)" }),
    keypad: () => S.g(R(-34, -50, 68, 100, "#3a3f46", { rx: 6 }) + R(-24, -40, 48, 16, "#7fe3a0") + [0, 1, 2, 3].map((r) => [0, 1, 2].map((c) => R(-24 + c * 18, -16 + r * 16, 12, 11, "#c9cfd4", { rx: 2, "stroke-width": 1 })).join("")).join(""), { transform: "translate(0,-420)" }),
    laser_grid: (P, Tm) => [0, 1, 2, 3].map((i) => S.line(-260, -80 - i * 90 + Math.sin(Tm + i) * 8, 260, -40 - i * 90, "#ff3b3b", 3, { opacity: 0.75 })).join(""),
    wanted_poster: () => S.g(R(-70, -100, 140, 190, "#efe2c0", { rx: 2 }) + T(0, -66, "WANTED", 26, "#7a2a20") + person(0, 40, 110, "#5a4a40") + R(-50, 52, 100, 10, "#b8a47c"), { transform: "translate(0,-520) rotate(-2)" }),
    police_tape: () => S.g(R(-400, -14, 800, 28, "#f2c94c", { "stroke-width": 1.5 }) + [-300, -100, 100, 300].map((x) => T(x, 7, "POLICE LINE", 18, INK)).join(""), { transform: "translate(0,-160) rotate(-3)" }),
    jail_bars: () => R(-260, -620, 520, 22, "#4a4f55") + R(-260, -30, 520, 22, "#4a4f55") + [-240, -180, -120, -60, 0, 60, 120, 180, 240].map((x) => R(x - 7, -600, 14, 580, "#6f7880", { rx: 6 })).join(""),
    police_car: () => car("#f4f2ee", 420, 230, { stripe: "#2c3e66", top: R(-40, -258, 80, 26, "#d0402a", { rx: 6 }) + R(0, -258, 40, 26, "#2f6fd8", { rx: 6 }) }),
    handcuffs: () => C(-22, -16, 16, "none", { stroke: "#9aa0a6", "stroke-width": 6 }) + C(22, -16, 16, "none", { stroke: "#9aa0a6", "stroke-width": 6 }) + L(-6, -16, 6, -16, "#9aa0a6", 4),
    evidence_board: () => S.g(R(-200, -130, 400, 260, "#b88a5a", { rx: 4 }) + [[-140, -60], [-20, -80], [110, -50], [-90, 50], [60, 60]].map(([x, y], i) => R(x - 34, y - 40, 68, 80, i % 2 ? PAPER : "#e7e2d6", { rx: 2, "stroke-width": 1.5 }) + C(x, y - 34, 5, RED)).join("") +
      Pa("M-140,-94 L-20,-114 L110,-84 L60,26 L-90,16 Z", "none", { stroke: RED, "stroke-width": 2.5 }), { transform: "translate(0,-470)" }),
    police_desk: () => shadow(180) + R(-180, -210, 360, 210, "#56606a", { rx: 4 }) + R(-190, -226, 380, 20, "#3e464e", { rx: 3 }) + R(-60, -150, 120, 40, "#c9cfd4", { rx: 3 }) + T(0, -122, "POLICE", 22, NAVY),
    crowbar_floor: () => Pa("M-80,-6 L70,-30 Q90,-34 92,-18", "none", { stroke: "#b8302a", "stroke-width": 9 }),
    lockpick_set: () => R(-50, -16, 100, 16, "#5a3a22", { rx: 4 }) + [-30, -10, 10, 30].map((x) => L(x, -16, x + 6, -44, "#c9cfd4", 3)).join(""),
    ladder: () => R(-60, -560, 14, 560, WOOD) + R(46, -560, 14, 560, WOOD) + [1, 2, 3, 4, 5, 6, 7].map((i) => R(-50, -i * 70, 100, 10, WOOD, { "stroke-width": 1.5 })).join(""),
    rope_coil: () => shadow(50) + [0, 1, 2].map((i) => E(0, -10 - i * 12, 46 - i * 4, 14, "#c9a06a", { "stroke-width": 2 })).join(""),

    // ================================================================ cult / ritual / spiritual
    altar: (P, Tm) => shadow(200) + R(-190, -190, 380, 190, "#4a2b36", { rx: 4 }) + R(-200, -206, 400, 20, "#3a2029", { rx: 3 }) + Pa("M-150,-206 L150,-206 L130,-60 L-130,-60 Z", "#8f1f2e") +
      Pa("M-40,-150 L0,-110 L40,-150 L0,-190 Z", GOLD) + C(0, -150, 10, "#8f1f2e") + LIB.candles_group(P, Tm, { y: -206 }),
    candles_group: (P, Tm, o = {}) => { const y = o.y || 0; return [-150, -110, 110, 150].map((x, i) => S.rect(x - 8, y - 60 + (i % 2) * 14, 16, 60 - (i % 2) * 14, CREAM) +
      S.path(`M${x},${y - 76 + (i % 2) * 14 + Math.sin(Tm * 9 + i) * 1.5} q6,9 0,15 q-6,-6 0,-15`, "#f2b33d") + glow(x, y - 66 + (i % 2) * 14, 40, "#ffd98a", 0.45)).join(""); },
    candle_stand: (P, Tm) => R(-6, -260, 12, 260, GOLD) + E(0, 0, 40, 8, GOLD) + R(-10, -310, 20, 52, CREAM) + S.path(`M0,${-326 + Math.sin(Tm * 9) * 1.5} q7,10 0,17 q-7,-7 0,-17`, "#f2b33d") + glow(0, -316, 60, "#ffd98a", 0.45),
    ritual_circle: (P, Tm) => S.g(E(0, 0, 300, 60, "none", { stroke: "#c9302a", "stroke-width": 5, opacity: 0.8 }) + E(0, 0, 250, 48, "none", { stroke: "#c9302a", "stroke-width": 3, opacity: 0.6 }) +
      Pa("M-240,10 L180,-36 L-60,48 L60,-50 L240,10 Z", "none", { stroke: "#c9302a", "stroke-width": 3, opacity: 0.6 }), { transform: "translate(0,40)" }),
    eye_banner: (P, Tm) => S.g(R(-10, -20, 20, 40, GOLD) + Pa(`M-110,0 L110,0 L110,320 L0,${f(360 + Math.sin(Tm * 2) * 4)} L-110,320 Z`, "#4a1f3a") + Pa("M-70,160 Q0,100 70,160 Q0,220 -70,160 Z", GOLD) + C(0, 160, 24, "#2a1020") +
      Pa("M0,60 L-80,240 L80,240 Z", "none", { stroke: GOLD, "stroke-width": 4 }), { transform: "translate(0,-760)" }),
    incense: (P, Tm) => R(-20, -30, 40, 30, "#8a6a45", { rx: 4 }) + L(0, -30, 4, -100, "#6d4631", 3) + [0, 1].map((i) => { const k = ((Tm * 0.4 + i * 0.5) % 1); return S.path(`M4,-100 q${-14 + i * 20},-30 0,-60 q14,-30 0,-60`, "none", { stroke: "#d8d0c8", "stroke-width": 4, opacity: 0.5 * (1 - k), transform: `translate(0,${f(-k * 30)})` }); }).join(""),
    crystal_ball: (P, Tm) => R(-30, -26, 60, 26, WOOD2, { rx: 6 }) + C(0, -64, 42, "#b9a8ff", { opacity: 0.85 }) + glow(0, -64, 80, "#c8a2ff", 0.4 + 0.15 * Math.sin(Tm * 3)) + hi(-22, -90, 14, 20, 0.5),
    drink_crate: (P, Tm, o) => shadow(90) + R(-90, -90, 180, 90, "#c9a06a", { rx: 3 }) + L(-90, -45, 90, -45, "#a8835a", 3) + [-60, -20, 20, 60].map((x) => bottle(x, -60, 90, o.color || "#4fb8a0", "#f2cc8f")).join("") +
      (o.label !== false ? T(0, -16, o.label || "MAGIC", 20, "#6d4631") : ""),
    magic_drink: (P, Tm) => bottle(0, 0, 110, "#4fb8a0", "#f2cc8f") + glow(0, -50, 60, "#7fffd4", 0.3 + 0.1 * Math.sin(Tm * 4)),
    donation_box: () => shadow(50) + R(-46, -120, 92, 120, WOOD, { rx: 4 }) + R(-24, -110, 48, 8, INK, { rx: 3 }) + R(-30, -70, 60, 30, GOLD, { rx: 3 }),
    gong: (P, Tm) => R(-130, -420, 16, 420, WOOD2) + R(114, -420, 16, 420, WOOD2) + R(-140, -430, 280, 20, WOOD2, { rx: 4 }) + L(0, -410, 0, -380, "#3a2a20", 3) + C(0, -260, 110, "#c4913f") + C(0, -260, 40, shade("#c4913f", 0.15)),
    prayer_mat: () => Pa("M-140,0 L-120,-40 L120,-40 L140,0 Z", "#8f1f2e") + Pa("M-110,-6 L-96,-34 L96,-34 L110,-6 Z", "none", { stroke: GOLD, "stroke-width": 3 }),
    leader_chair: () => shadow(110) + R(-90, -460, 180, 330, "#5a1f2a", { rx: 30 }) + R(-110, -180, 220, 60, "#4a1a24", { rx: 10 }) + R(-100, -120, 20, 120, GOLD) + R(80, -120, 20, 120, GOLD) + C(0, -400, 26, GOLD),
    skull_candle: (P, Tm) => C(0, -34, 30, "#efe8da") + C(-11, -36, 8, "#3a3030") + C(11, -36, 8, "#3a3030") + R(-16, -10, 32, 12, "#efe8da", { rx: 3 }) + R(-6, -100, 12, 40, CREAM) +
      S.path(`M0,${-114 + Math.sin(Tm * 9) * 1.5} q6,9 0,15 q-6,-6 0,-15`, "#f2b33d") + glow(0, -106, 46, "#ffd98a", 0.45),
    rehal: () => Pa("M-60,0 L0,-70 L60,0 M-60,-70 L0,0 L60,-70", "none", { stroke: WOOD, "stroke-width": 10 }) + Pa("M-62,-74 L0,-56 L62,-74 L62,-82 L0,-64 L-62,-82 Z", "#2f6f5a"),

    // ================================================================ bazaar / market
    fruit_stall: (P, Tm, o) => shadow(170) + R(-170, -150, 340, 150, WOOD, { rx: 3 }) + L(-170, -75, 170, -75, WOOD2, 3) + Pa("M-180,-150 L180,-150 L160,-176 L-160,-176 Z", shade(WOOD, 0.1)) +
      fruitPile(0, -150, 320, 18, 7, FRUIT) + R(-186, -470, 12, 320, WOOD2) + R(174, -470, 12, 320, WOOD2) + LIB._awning(o.color || RED, 400, -470),
    _awning: (c, w, y) => { let s = Pa(`M${-w / 2 - 20},${y} L${w / 2 + 20},${y} L${w / 2 + 10},${y - 70} L${-w / 2 - 10},${y - 70} Z`, c); for (let x = -w / 2 - 20; x < w / 2 + 20; x += 40) s += Pa(`M${x},${y} L${x + 20},${y} L${x + 18},${y - 70} L${x + 2},${y - 70} Z`, CREAM, { "stroke-width": 1 }) + Pa(`M${x},${y} q10,22 20,0`, CREAM, { "stroke-width": 1 }); return s; },
    vegetable_crates: () => shadow(130) + [-80, 0, 80].map((x, i) => R(x - 36, -60, 72, 60, "#c9a06a", { rx: 3 }) + fruitPile(x, -60, 76, 6, 3 + i, [["#7fae3e", "#5f8a2e"], ["#d0402a", "#b8302a"], ["#e8c64a", "#c9a032"]][i])).join(""),
    spice_sacks: () => shadow(150) + [-100, 0, 100].map((x, i) => Pa(`M${x - 46},0 Q${x - 54},-60 ${x - 40},-84 L${x + 40},-84 Q${x + 54},-60 ${x + 46},0 Z`, "#d8c49c") + Pa(`M${x - 38},-84 Q${x},${-130 - i * 6} ${x + 38},-84 Z`, ["#d0402a", "#e2a43a", "#7a4a2a"][i])).join(""),
    rice_sacks: () => shadow(120) + [[-60, 0], [60, 0], [0, -96]].map(([x, y]) => Pa(`M${x - 56},${y} Q${x - 62},${y - 90} ${x - 40},${y - 96} L${x + 40},${y - 96} Q${x + 62},${y - 90} ${x + 56},${y} Z`, "#e9dfc9") + L(x - 30, y - 50, x + 30, y - 50, "#c9b89a", 3)).join(""),
    fish_stall: () => shadow(150) + R(-150, -140, 300, 140, "#7d8f9a", { rx: 3 }) + Pa("M-160,-140 L160,-140 L150,-160 L-150,-160 Z", "#c9dbe3") +
      [-110, -55, 0, 55, 110].map((x, i) => Pa(`M${x - 26},-166 Q${x},-186 ${x + 22},-166 L${x + 34},-176 L${x + 34},-156 L${x + 22},-166 Q${x},-146 ${x - 26},-166 Z`, i % 2 ? "#9fb3bf" : "#b8c7cf") + C(x - 16, -168, 2.5, INK, { "stroke-width": 0 })).join(""),
    clothes_rack: () => shadow(130) + R(-130, -380, 10, 380, STEEL2) + R(120, -380, 10, 380, STEEL2) + R(-140, -390, 280, 12, STEEL2, { rx: 6 }) +
      [-100, -55, -10, 35, 80].map((x, i) => Pa(`M${x - 22},-370 L${x + 22},-370 L${x + 30},-240 L${x - 30},-240 Z`, pick(CLOTH, i * 3)) + L(x, -384, x, -370, STEEL2, 2)).join(""),
    fabric_rolls: () => shadow(130) + [-90, -30, 30, 90].map((x, i) => R(x - 26, -280, 52, 280, pick(CLOTH, i + 2), { rx: 22 }) + [1, 2, 3].map((j) => L(x - 22, -280 + j * 70, x + 22, -280 + j * 70, shade(pick(CLOTH, i + 2), -0.15), 2)).join("")).join(""),
    hanging_lanterns: (P, Tm) => [-300, -100, 100, 300].map((x, i) => L(x, -900, x, -760, "#3a3030", 2) + E(x, -730 + Math.sin(Tm * 1.5 + i) * 3, 26, 34, pick(["#d0402a", "#e2a43a", "#c94a20"], i)) + glow(x, -730, 60, "#ffd98a", 0.35)).join(""),
    weighing_scale: () => R(-6, -120, 12, 100, STEEL2) + R(-60, -122, 120, 8, STEEL2, { rx: 3 }) + Pa("M-80,-60 L-40,-60 L-60,-110 Z M40,-60 L80,-60 L60,-110 Z", "none", { stroke: STEEL2, "stroke-width": 2 }) + E(-60, -60, 26, 6, "#c9cfd4") + E(60, -60, 26, 6, "#c9cfd4") + R(-40, -20, 80, 20, STEEL2, { rx: 4 }),
    shop_counter: () => shadow(220) + R(-220, -230, 440, 230, "#a87a4a", { rx: 3 }) + R(-232, -250, 464, 22, "#7a5232", { rx: 4 }) + [-140, 0, 140].map((x) => R(x - 54, -200, 108, 160, shade("#a87a4a", 0.08), { rx: 3, "stroke-width": 1.5 })).join(""),
    goods_shelf: (P, Tm, o) => { let s = R(-180, -560, 360, 560, WOOD2, { rx: 4 }) + R(-166, -546, 332, 532, shade(WOOD2, 0.25)); const r = rng(o.seed || 11);
      for (let row = 0; row < 4; row++) { const y = -30 - row * 130; s += shelf(0, y, 340, WOOD); for (let x = -150; x < 150; x += 30 + r() * 14) { const kind = r(); s += kind < 0.35 ? jar(x + 10, y - 8, 24, 44 + r() * 20, pick(FRUIT, Math.floor(r() * 9))) : kind < 0.7 ? box(x + 12, y - 8, 26, 50 + r() * 30, pick(CLOTH, Math.floor(r() * 9))) : bottle(x + 10, y - 8, 70, pick(["#3f7f5a", "#b8302a", "#2f6f8f", "#d8a54a"], Math.floor(r() * 4)), CREAM); } }
      return s; },
    sweets_display: () => shadow(160) + R(-160, -200, 320, 200, CREAM, { rx: 4 }) + R(-160, -300, 320, 104, GLASS, { opacity: 0.5, rx: 4 }) +
      [-120, -60, 0, 60, 120].map((x, i) => [0, 1].map((r2) => C(x - 10 + r2 * 20, -216 - r2 * 10, 13, pick(["#e2a43a", "#f4efe6", "#c9652f", "#e8c64a", "#d0402a"], i + r2))).join("")).join(""),
    pottery_stack: () => shadow(110) + [[-60, 0, 46], [40, 0, 54], [-10, -88, 40]].map(([x, y, r]) => Pa(`M${x - r},${y} Q${x - r * 1.3},${y - r * 1.3} ${x - r * 0.4},${y - r * 1.7} L${x + r * 0.4},${y - r * 1.7} Q${x + r * 1.3},${y - r * 1.3} ${x + r},${y} Z`, "#b8642e")).join(""),
    flower_basket: () => shadow(60) + Pa("M-50,0 L50,0 L60,-60 L-60,-60 Z", "#c9a06a") + [-40, -20, 0, 20, 40, -30, 10, 30].map((x, i) => C(x, -70 - (i > 4 ? 16 : 0), 12, pick(["#e05a7a", "#f2cc8f", "#ffffff", "#e07a5f"], i))).join(""),
    banana_bunch: () => S.g(L(0, -40, 0, 0, "#6d4631", 4) + [-24, -8, 8, 24].map((x, i) => Pa(`M${x},0 q${x * 0.4},40 ${x * 0.2 + 6},70 q-10,-30 -10,-70 Z`, "#e8c64a")).join(""), { transform: "translate(0,-420)" }),
    coconut_pile: () => shadow(80) + [[-40, -24], [0, -24], [40, -24], [-20, -62], [20, -62]].map(([x, y]) => C(x, y, 24, "#6d4631")).join(""),
    handcart: () => shadow(160) + wheel(-90, -40, 40) + wheel(90, -40, 40) + R(-160, -120, 320, 50, WOOD, { rx: 3 }) + L(160, -100, 260, -70, WOOD2, 8) + fruitPile(0, -120, 300, 12, 21, FRUIT),
    tea_kettle_stove: (P, Tm) => R(-50, -60, 100, 60, "#3a3434", { rx: 4 }) + glow(0, -60, 50, "#ff8a3a", 0.4) + Pa("M-40,-60 Q-46,-120 0,-124 Q46,-120 40,-60 Z", "#a8acae") + Pa("M38,-90 L70,-110 L68,-100 L44,-76 Z", "#999da0"),
    price_board: () => R(-6, -200, 12, 200, WOOD2) + R(-70, -300, 140, 110, "#2b3a30", { rx: 4 }) + T(0, -260, "৳ 50", 30, "#f4ecdd") + T(0, -220, "৳ 120", 24, "#f2cc8f"),
    shop_sign: (P, Tm, o) => S.g(R(-200, -50, 400, 100, o.color || "#2f6f5a", { rx: 8 }) + T(0, 14, o.label || "STORE", 44, "#f4ecdd"), { transform: "translate(0,-640)" }),
    cash_box: () => R(-50, -40, 100, 40, "#3a3f46", { rx: 4 }) + R(-40, -50, 80, 12, "#5d6872", { rx: 3 }) + R(-20, -34, 40, 8, GOLD, { rx: 2 }),

    // ================================================================ shopping mall / supermarket / bank
    store_front: (P, Tm, o) => { const c = o.color || "#2f6f8f"; return R(-260, -620, 520, 620, "#e9e4da") + R(-260, -620, 520, 90, c) + T(0, -560, o.label || "FASHION", 40, "#f4ecdd") +
      R(-230, -510, 460, 470, GLASS, { opacity: 0.6 }) + [-140, 0, 140].map((x, i) => LIB.mannequin(P, Tm, { color: pick(CLOTH, i * 2 + 1), x })).join("") + hi(-220, -500, 12, 440, 0.35); },
    mannequin: (P, Tm, o = {}) => { const x = o.x || 0, c = o.color || "#e07a5f"; return C(x, -360, 24, "#efe8da") + Pa(`M${x - 36},-330 L${x + 36},-330 L${x + 44},-160 L${x - 44},-160 Z`, c) + R(x - 4, -160, 8, 120, STEEL2) + E(x, -40, 40, 8, STEEL2); },
    shopping_bags: () => [[-40, "#e07a5f"], [10, "#3d5a80"], [52, "#f2cc8f"]].map(([x, c]) => R(x - 26, -70, 52, 70, c, { rx: 3 }) + Pa(`M${x - 12},-70 Q${x},-96 ${x + 12},-70`, "none", { stroke: shade(c, -0.3), "stroke-width": 3 })).join(""),
    escalator: () => Pa("M-300,0 L-160,0 L160,-420 L300,-420 L300,-380 L180,-380 L-140,40 L-300,40 Z", "#9aa3ab") + Pa("M-300,-80 L-180,-80 L140,-500 L300,-500", "none", { stroke: "#4a4f55", "stroke-width": 12 }) +
      Array.from({ length: 12 }, (_, i) => L(-160 + i * 27, -i * 35, -130 + i * 27, -i * 35, "#6f7880", 3)).join(""),
    potted_palm: () => shadow(60) + Pa("M-46,0 L-56,-90 L56,-90 L46,0 Z", "#e9e4da") + [-60, -30, 0, 30, 60].map((a, i) => S.path(`M0,-90 Q${a},-200 ${a * 2.2},${-230 + Math.abs(a)}`, "none", { stroke: i % 2 ? "#4a7a66" : "#3f6c59", "stroke-width": 12, "stroke-linecap": "round" })).join(""),
    fountain: (P, Tm) => shadow(220) + E(0, -40, 220, 50, "#c9cfd4") + E(0, -50, 190, 38, "#7fc4e6") + R(-30, -220, 60, 170, "#c9cfd4") + E(0, -220, 90, 20, "#c9cfd4") +
      [0, 1, 2].map((i) => S.path(`M0,-230 Q${-60 - i * 30},${-330 + Math.sin(Tm * 4 + i) * 6} ${-110 - i * 30},-60 M0,-230 Q${60 + i * 30},${-330 + Math.cos(Tm * 4 + i) * 6} ${110 + i * 30},-60`, "none", { stroke: "#bfe6f7", "stroke-width": 4, opacity: 0.8 })).join(""),
    atm: () => shadow(70) + R(-70, -380, 140, 380, "#3d5a80", { rx: 8 }) + R(-50, -340, 100, 80, "#9fd3ea") + R(-50, -240, 100, 50, "#c9cfd4", { rx: 3 }) + R(-30, -170, 60, 10, INK, { rx: 3 }) + T(0, -350, "ATM", 22, "#f4ecdd"),
    bank_counter: () => shadow(260) + R(-260, -260, 520, 260, "#d8c49c", { rx: 3 }) + R(-270, -280, 540, 24, "#8a5a36", { rx: 4 }) + R(-250, -520, 500, 240, GLASS, { opacity: 0.35 }) +
      [-130, 0, 130].map((x) => L(x, -520, x, -280, "#9aa3ab", 4) + R(x - 30, -320, 60, 22, "#3d5a80", { rx: 3 })).join(""),
    queue_posts: () => [-160, 0, 160].map((x) => R(x - 6, -150, 12, 150, "#c9cfd4") + E(x, 0, 26, 6, "#9aa3ab")).join("") + S.path("M-154,-140 Q-80,-100 -6,-140 M6,-140 Q80,-100 154,-140", "none", { stroke: "#b8302a", "stroke-width": 8 }),
    supermarket_shelf: (P, Tm, o) => LIB.goods_shelf(P, Tm, Object.assign({ seed: 31 }, o)),
    shopping_cart: () => wheel(-50, -12, 12) + wheel(50, -12, 12) + Pa("M-80,-150 L80,-150 L66,-40 L-60,-40 Z", "none", { stroke: "#9aa3ab", "stroke-width": 5 }) +
      [-40, 0, 40].map((x) => L(x, -150, x * 0.85, -40, "#9aa3ab", 2)).join("") + L(80, -150, 110, -190, "#9aa3ab", 6) + R(-60, -120, 50, 70, "#e07a5f") + R(0, -110, 40, 60, "#f2cc8f"),
    checkout: () => shadow(200) + R(-200, -200, 400, 200, "#e9e4da", { rx: 4 }) + R(-200, -214, 400, 18, "#2b2b30", { rx: 3 }) + R(80, -300, 80, 80, "#3a3f46", { rx: 6 }) + R(90, -290, 60, 50, "#9fd3ea"),
    piggy_bank: () => shadow(60) + E(0, -50, 64, 46, "#f2a7b8") + C(52, -60, 22, "#f2a7b8") + C(60, -62, 4, INK, { "stroke-width": 0 }) + R(-6, -98, 26, 6, INK, { rx: 3 }) + R(-40, -12, 14, 14, "#f2a7b8") + R(26, -12, 14, 14, "#f2a7b8"),
    coin_stack: () => [0, 1, 2, 3, 4, 5].map((i) => E(0, -8 - i * 12, 34, 9, GOLD, { "stroke-width": 1.8 })).join(""),

    // ================================================================ office / school
    filing_cabinet: () => shadow(70) + R(-70, -330, 140, 330, "#9aa3ab", { rx: 4 }) + [0, 1, 2].map((i) => R(-60, -320 + i * 106, 120, 96, "#aeb6bd", { rx: 3, "stroke-width": 1.6 }) + R(-20, -290 + i * 106, 40, 10, STEEL2, { rx: 4 })).join(""),
    water_cooler: () => shadow(50) + R(-46, -260, 92, 260, "#e9e4da", { rx: 6 }) + R(-34, -380, 68, 120, "#9fd3ea", { rx: 20, opacity: 0.85 }) + R(-14, -200, 10, 14, "#3d5a80") + R(6, -200, 10, 14, RED),
    whiteboard: () => S.g(R(-220, -140, 440, 280, "#fbfbf8", { rx: 4 }) + R(-230, -150, 460, 300, "none", { stroke: "#9aa3ab", "stroke-width": 8, rx: 6 }) +
      S.path("M-170,-60 L-60,-60 M-170,-20 L20,-20 M-170,20 L-80,20 M60,80 L100,10 L140,40 L190,-60", "none", { stroke: "#2f6f8f", "stroke-width": 5, "stroke-linecap": "round" }), { transform: "translate(0,-480)" }),
    blackboard: () => S.g(R(-280, -150, 560, 300, "#2f4a3a", { rx: 4 }) + R(-292, -162, 584, 324, "none", { stroke: WOOD, "stroke-width": 14, rx: 6 }) +
      S.path("M-220,-80 L-60,-80 M-220,-30 L40,-30 M-220,20 L-100,20 M80,-60 a40,40 0 1 0 1,0", "none", { stroke: "#e8e4d8", "stroke-width": 5, "stroke-linecap": "round", opacity: 0.85 }), { transform: "translate(0,-480)" }),
    student_desk: () => shadow(80) + R(-90, -170, 180, 18, WOOD, { rx: 3 }) + R(-80, -152, 12, 152, WOOD2) + R(68, -152, 12, 152, WOOD2) + R(-40, -182, 50, 12, PAPER, { "stroke-width": 1.2 }),
    bench: () => shadow(130) + R(-130, -110, 260, 20, WOOD, { rx: 4 }) + R(-130, -200, 260, 16, WOOD, { rx: 4 }) + R(-120, -90, 14, 90, DARK) + R(106, -90, 14, 90, DARK) + R(-120, -200, 10, 100, DARK) + R(110, -200, 10, 100, DARK),
    bookshelf: (P, Tm, o) => { let s = R(-150, -560, 300, 560, WOOD2, { rx: 3 }) + R(-138, -548, 276, 536, shade(WOOD2, 0.2)); const r = rng(o.seed || 5);
      for (let row = 0; row < 4; row++) { const y = -24 - row * 132; s += shelf(0, y, 282, WOOD); let x = -130; while (x < 120) { const w = 12 + r() * 12, h = 80 + r() * 36; s += R(x, y - 6 - h, w, h, pick(["#8f1f2e", "#2f6f5a", "#3d5a80", "#d8a54a", "#6d4631", "#c94a20"], Math.floor(r() * 9)), { "stroke-width": 1.2 }); x += w + 2; } }
      return s; },
    printer: () => R(-70, -90, 140, 90, "#e9e4da", { rx: 6 }) + R(-50, -110, 100, 22, PAPER, { "stroke-width": 1.2 }) + R(-50, -40, 100, 10, INK, { rx: 3 }),
    office_chair: () => shadow(50) + R(-6, -120, 12, 100, DARK) + [-40, 0, 40].map((x) => L(0, -20, x, 0, DARK, 6)).join("") + R(-50, -150, 100, 30, "#3a3f46", { rx: 10 }) + R(-44, -300, 88, 150, "#3a3f46", { rx: 18 }),
    monitor_desk: () => R(-80, -180, 160, 110, "#2b2b30", { rx: 6 }) + R(-70, -170, 140, 90, "#9fd3ea") + R(-10, -70, 20, 50, "#3a3a40") + R(-50, -24, 100, 10, "#3a3a40", { rx: 4 }),
    projector_screen: () => S.g(R(-260, -170, 520, 330, "#f6f4ee") + R(-270, -184, 540, 20, "#9aa3ab", { rx: 8 }) + R(-180, -100, 360, 180, "#cfe3ea") + S.path("M-150,40 L-60,-20 L20,10 L140,-70", "none", { stroke: RED, "stroke-width": 6 }), { transform: "translate(0,-520)" }),
    conference_table: () => shadow(300) + E(0, -200, 320, 40, "#6d4631") + R(-280, -200, 20, 200, WOOD2) + R(260, -200, 20, 200, WOOD2) + [-200, -60, 80, 200].map((x) => R(x - 26, -230, 52, 34, PAPER, { "stroke-width": 1 })).join(""),
    coat_rack: () => R(-6, -420, 12, 420, WOOD2) + E(0, 0, 40, 8, WOOD2) + Pa("M-40,-380 L-10,-360 L-10,-260 L-40,-250 Z", "#3d5a80") + Pa("M40,-390 L12,-370 L12,-300 L40,-290 Z", "#8a5a36"),
    school_bag: () => R(-40, -90, 80, 90, "#c94a20", { rx: 14 }) + R(-30, -50, 60, 36, shade("#c94a20", -0.1), { rx: 8 }) + Pa("M-20,-90 Q0,-120 20,-90", "none", { stroke: "#7a2a10", "stroke-width": 5 }),
    alphabet_chart: () => S.g(R(-110, -80, 220, 160, "#fbf3dc", { rx: 4 }) + ["অ", "আ", "A", "B", "ক", "C"].map((ch, i) => T(-70 + (i % 3) * 70, -20 + Math.floor(i / 3) * 70, ch, 40, pick(["#c94a20", "#2f6f8f", "#4c8a5a"], i))).join(""), { transform: "translate(0,-500)" }),

    // ================================================================ home
    bed: () => shadow(220) + R(-220, -150, 440, 110, "#7a5232", { rx: 6 }) + R(-210, -200, 420, 70, "#f4efe6", { rx: 16 }) + R(-230, -330, 40, 330, WOOD2, { rx: 6 }) + R(-180, -250, 110, 50, "#fbfbf8", { rx: 20 }) + Pa("M-60,-200 L210,-200 L210,-150 L-60,-140 Z", "#5f8ab0"),
    sofa: (P, Tm, o) => { const c = o.color || "#8e3b4f"; return shadow(230) + R(-230, -330, 460, 180, c, { rx: 30 }) + R(-240, -200, 480, 110, shade(c, 0.08), { rx: 18 }) + R(-260, -260, 60, 200, c, { rx: 22 }) + R(200, -260, 60, 200, c, { rx: 22 }) + R(-220, -90, 16, 90, DARK) + R(204, -90, 16, 90, DARK); },
    wardrobe: () => shadow(130) + R(-130, -560, 260, 560, "#8a5a36", { rx: 4 }) + L(0, -550, 0, -10, "#6d4631", 3) + R(-20, -300, 10, 50, GOLD, { rx: 4 }) + R(10, -300, 10, 50, GOLD, { rx: 4 }),
    fridge: () => shadow(90) + R(-90, -500, 180, 500, "#e9eef0", { rx: 14 }) + L(-86, -320, 86, -320, "#c9cfd4", 3) + R(60, -470, 10, 100, "#9aa3ab", { rx: 4 }) + R(60, -290, 10, 120, "#9aa3ab", { rx: 4 }) + R(-60, -440, 40, 30, "#f2cc8f", { rx: 3 }),
    stove: (P, Tm) => shadow(120) + R(-120, -200, 240, 200, "#e9e4da", { rx: 6 }) + R(-120, -214, 240, 18, "#3a3a40", { rx: 3 }) + E(-60, -214, 36, 6, "#2b2b30") + E(60, -214, 36, 6, "#2b2b30") + glow(-60, -218, 40, "#4fa3ff", 0.4),
    sink: () => R(-110, -200, 220, 200, "#c9cfd4", { rx: 4 }) + R(-90, -214, 180, 20, "#e9eef0", { rx: 8 }) + Pa("M0,-214 L0,-270 Q0,-290 30,-290 L40,-290", "none", { stroke: "#9aa3ab", "stroke-width": 8 }),
    dining_table: () => shadow(240) + R(-240, -200, 480, 22, WOOD, { rx: 4 }) + R(-220, -178, 16, 178, WOOD2) + R(204, -178, 16, 178, WOOD2) +
      [-150, 0, 150].map((x, i) => E(x, -206, 50, 12, "#f4efe6") + E(x, -210, 34, 8, pick(["#e2a43a", "#c9652f", "#7fae3e"], i))).join("") + Pa("M-30,-200 L-24,-250 L24,-250 L30,-200 Z", "#5f8ab0", { opacity: 0.85 }),
    rug: () => E(0, 30, 300, 50, "#8f1f2e") + E(0, 30, 250, 38, "none", { stroke: GOLD, "stroke-width": 4 }),
    cradle: () => shadow(80) + Pa("M-90,-120 Q0,-40 90,-120 L90,-140 L-90,-140 Z", "#c9a06a") + Pa("M-90,-140 Q-90,-220 0,-220 Q90,-220 90,-140", "none", { stroke: WOOD2, "stroke-width": 6 }) + L(-60, -100, -80, 0, WOOD2, 6) + L(60, -100, 80, 0, WOOD2, 6),
    mirror: () => S.g(E(0, 0, 80, 120, "#cfe6ef") + E(0, 0, 80, 120, "none", { stroke: GOLD, "stroke-width": 10 }) + hi(-40, -70, 12, 80, 0.5), { transform: "translate(0,-460)" }),
    curtain_window: () => S.g(R(-160, -170, 320, 340, "#cfe6ef") + L(0, -170, 0, 170, "#e9e4da", 8) + L(-160, 0, 160, 0, "#e9e4da", 8) + R(-200, -200, 400, 14, WOOD2, { rx: 6 }) +
      Pa("M-200,-190 Q-150,0 -190,190 L-120,190 Q-150,0 -110,-190 Z", "#b8642e") + Pa("M200,-190 Q150,0 190,190 L120,190 Q150,0 110,-190 Z", "#b8642e"), { transform: "translate(0,-520)" }),
    ceiling_fan: (P, Tm) => S.g(L(0, -60, 0, 0, DARK, 4) + E(0, 0, 26, 10, DARK) + [0, 1, 2].map((i) => S.g(E(70, 0, 70, 10, "#8a5a36"), { transform: `rotate(${f(i * 120 + Tm * 400)}) scale(1,0.25)` })).join(""), { transform: "translate(0,-880)" }),
    pressure_cooker: () => Pa("M-50,0 L-54,-70 L54,-70 L50,0 Z", "#c9cfd4") + E(0, -72, 56, 10, "#aeb5bb") + R(-8, -96, 16, 22, DARK, { rx: 4 }) + L(50, -76, 110, -80, DARK, 8),
    water_filter: () => R(-40, -200, 80, 200, "#e9eef0", { rx: 10 }) + R(-34, -190, 68, 80, "#9fd3ea", { rx: 6, opacity: 0.8 }) + R(-6, -80, 20, 10, "#3d5a80"),
    floor_cushion: () => E(0, -16, 70, 22, "#c94a20") + E(0, -24, 54, 12, shade("#c94a20", 0.1)),
    tv_stand: () => shadow(120) + R(-130, -100, 260, 100, WOOD2, { rx: 4 }) + R(-150, -330, 300, 190, "#2b2b30", { rx: 8 }) + R(-138, -318, 276, 166, "#5f8ab0") + R(-10, -140, 20, 40, "#2b2b30"),
    family_photo: () => S.g(R(-60, -46, 120, 92, "#f4efe6", { rx: 3, stroke: WOOD2, "stroke-width": 8 }) + person(-24, 40, 64, "#8a5a36") + person(16, 40, 56, "#c94a20"), { transform: "translate(0,-560)" }),

    // ================================================================ hospital / clinic
    hospital_bed: () => shadow(230) + R(-230, -170, 460, 40, "#c9cfd4", { rx: 6 }) + R(-210, -220, 420, 54, "#f4f7f8", { rx: 16 }) + R(-240, -330, 20, 330, STEEL2, { rx: 6 }) + R(220, -270, 20, 270, STEEL2, { rx: 6 }) +
      R(-200, -258, 100, 40, "#ffffff", { rx: 16 }) + Pa("M-90,-220 L210,-220 L210,-168 L-90,-160 Z", "#8fc3d6") + wheel(-190, -14, 14) + wheel(190, -14, 14),
    iv_drip: () => R(-4, -560, 8, 560, STEEL2) + Pa("M-40,0 L40,0 L0,-20 Z", STEEL2) + L(-40, -560, 40, -560, STEEL2, 5) + R(-26, -550, 52, 80, "#dff1f7", { rx: 10, opacity: 0.9 }) + S.path("M0,-470 Q30,-300 60,-200", "none", { stroke: "#cfe3ea", "stroke-width": 3 }),
    heart_monitor: (P, Tm) => R(-6, -330, 12, 330, STEEL2) + R(-90, -470, 180, 140, "#2b2b30", { rx: 10 }) + R(-78, -458, 156, 116, "#10261c") +
      S.path(`M-74,-400 L-30,-400 L-20,-430 L-8,-370 L4,-400 L74,-400`, "none", { stroke: "#4fe38a", "stroke-width": 3, "stroke-dasharray": "160 400", "stroke-dashoffset": f(-(Tm * 160) % 560) }),
    wheelchair: () => wheel(-30, -60, 60) + C(-30, -60, 50, "none", { stroke: "#9aa3ab", "stroke-width": 3 }) + wheel(70, -14, 14) + Pa("M-70,-130 L50,-130 L60,-110 L-60,-110 Z", "#3d5a80") + R(-80, -280, 20, 160, "#3d5a80", { rx: 6 }) + L(-80, -280, -110, -290, DARK, 6),
    medicine_cabinet: () => S.g(R(-110, -150, 220, 300, "#f4f7f8", { rx: 6 }) + R(-20, -130, 40, 40, RED) + R(-6, -144, 12, 68, "#f4f7f8", { "stroke-width": 0 }) + R(-34, -116, 68, 12, "#f4f7f8", { "stroke-width": 0 }) +
      [-60, 0, 60].map((x, i) => bottle(x, 40, 60, pick(["#c94a20", "#2f6f8f", "#4c8a5a"], i), PAPER) + bottle(x, 130, 54, pick(["#d8a54a", "#8e3b6f", "#3d5a80"], i), PAPER)).join(""), { transform: "translate(0,-440)" }),
    pill_bottles: () => [-30, 0, 30].map((x, i) => R(x - 12, -46, 24, 46, pick(["#e2a43a", "#ffffff", "#c94a20"], i), { rx: 4 }) + R(x - 13, -54, 26, 10, PAPER, { rx: 3 })).join(""),
    xray_board: () => S.g(R(-120, -90, 240, 180, "#1d2a33", { rx: 6 }) + Pa("M-30,-60 Q0,-80 30,-60 L40,60 Q0,74 -40,60 Z", "none", { stroke: "#cfe3ea", "stroke-width": 4 }) + [-40, -10, 20, 50].map((y) => S.path(`M-36,${y} Q0,${y + 12} 36,${y}`, "none", { stroke: "#cfe3ea", "stroke-width": 3 })).join(""), { transform: "translate(0,-520)" }),
    stretcher: () => wheel(-120, -14, 14) + wheel(120, -14, 14) + R(-150, -120, 300, 24, "#f4f7f8", { rx: 10 }) + L(-130, -96, -120, -28, STEEL2, 6) + L(130, -96, 120, -28, STEEL2, 6),
    first_aid: () => R(-50, -70, 100, 70, "#f4f7f8", { rx: 8 }) + R(-10, -58, 20, 46, RED, { "stroke-width": 0 }) + R(-23, -45, 46, 20, RED, { "stroke-width": 0 }) + Pa("M-20,-70 Q0,-92 20,-70", "none", { stroke: STEEL2, "stroke-width": 5 }),

    // ================================================================ street / town / vehicles
    street_lamp: (P, Tm, o) => R(-8, -700, 16, 700, "#3a3f46") + Pa("M0,-700 Q0,-760 70,-760", "none", { stroke: "#3a3f46", "stroke-width": 12 }) + Pa("M40,-760 L100,-760 L90,-730 L50,-730 Z", "#3a3f46") +
      (o.lit !== false ? glow(70, -720, 150, "#ffe6a8", 0.5) : "") + E(0, 0, 30, 6, "#3a3f46"),
    electric_pole: () => R(-10, -900, 20, 900, "#8a8f94") + R(-120, -860, 240, 12, "#6f7880") + R(-90, -800, 180, 10, "#6f7880") + [-100, -40, 40, 100].map((x) => C(x, -868, 7, "#e7e5e0")).join("") +
      S.path("M-110,-860 Q-400,-780 -900,-850 M110,-860 Q400,-790 900,-840 M-80,-800 Q-400,-720 -900,-790", "none", { stroke: "#2b2b30", "stroke-width": 3 }),
    traffic_light: (P, Tm) => R(-8, -560, 16, 560, "#3a3f46") + R(-34, -720, 68, 170, "#2b2b30", { rx: 12 }) + C(0, -690, 18, RED, { opacity: (Tm % 6) < 3 ? 1 : 0.25 }) + C(0, -636, 18, "#f2c94c", { opacity: 0.25 }) + C(0, -582, 18, "#4fbf6a", { opacity: (Tm % 6) >= 3 ? 1 : 0.25 }),
    bus: () => car("#2f8f6a", 620, 330, { stripe: "#f2cc8f" }) + [-220, -120, -20, 80, 180].map((x) => R(x - 40, -300, 80, 80, GLASS, { "stroke-width": 1.5 })).join(""),
    truck: () => car("#c94a20", 560, 300, { top: R(-280, -380, 360, 230, "#e9e4da", { rx: 6 }) }),
    ambulance: () => car("#f4f7f8", 460, 260, { stripe: RED, top: R(-30, -282, 60, 24, RED, { rx: 6 }) }),
    cng_rickshaw: () => shadow(130) + wheel(-80, -30, 30) + wheel(90, -30, 30) + Pa("M-140,-60 Q-150,-280 -40,-300 L90,-300 Q140,-260 130,-60 Z", "#3f9b5a") + R(-110, -240, 120, 120, GLASS, { opacity: 0.6, rx: 10 }) + L(-140, -150, 130, -150, "#2f7a45", 4),
    motorbike: () => shadow(100) + wheel(-90, -44, 44) + wheel(90, -44, 44) + Pa("M-90,-44 L-30,-120 L60,-120 L90,-44 M-30,-120 L-60,-150 M60,-120 L80,-180 L60,-190", "none", { stroke: "#b8302a", "stroke-width": 10 }) + E(10, -130, 50, 18, "#2b2b30"),
    van: () => car("#e9e4da", 480, 300, { stripe: "#3d5a80", top: R(-240, -300, 380, 120, "#e9e4da", { rx: 10 }) }),
    bus_stop: () => R(-200, -440, 400, 20, "#3d5a80", { rx: 4 }) + R(-190, -420, 10, 420, "#3a3f46") + R(180, -420, 10, 420, "#3a3f46") + R(-170, -420, 340, 260, GLASS, { opacity: 0.4 }) + LIB.bench(P0(), 0, {}),
    road_sign: (P, Tm, o) => R(-6, -400, 12, 400, "#9aa3ab") + R(-90, -470, 180, 80, "#2f6f5a", { rx: 8 }) + T(0, -420, o.label || "BAZAR →", 26, "#f4ecdd"),
    dustbin: () => shadow(46) + Pa("M-40,0 L-46,-110 L46,-110 L40,0 Z", "#4c8a5a") + R(-50, -122, 100, 16, shade("#4c8a5a", -0.1), { rx: 6 }),
    fire_hydrant: () => R(-24, -90, 48, 90, RED, { rx: 10 }) + R(-34, -60, 68, 16, RED, { rx: 6 }) + E(0, -94, 26, 10, shade(RED, -0.1)),
    billboard: (P, Tm, o) => R(-14, -500, 28, 500, "#6f7880") + R(-300, -820, 600, 320, o.color || "#f2cc8f", { rx: 4 }) + T(0, -660, o.label || "BIG SALE!", 70, RED),
    phone_booth: () => R(-70, -480, 140, 480, RED, { rx: 8 }) + R(-54, -420, 108, 380, GLASS, { opacity: 0.55 }) + T(0, -440, "PHONE", 18, "#f4ecdd"),
    mailbox: () => R(-8, -200, 16, 200, "#3a3f46") + R(-50, -300, 100, 110, RED, { rx: 40 }) + R(-30, -260, 60, 8, INK, { rx: 3 }),
    brick_wall: () => { let s = R(-400, -300, 800, 300, BRICK, { "stroke-width": 0 }); for (let r2 = 0; r2 < 10; r2++) for (let c2 = -8; c2 < 8; c2++) s += S.rect(c2 * 52 + (r2 % 2) * 26, -300 + r2 * 30, 50, 28, shade(BRICK, ((r2 * 7 + c2 * 3) % 5) * 0.03 - 0.06)); return s; },
    graffiti: () => S.g(T(0, 0, "GO!", 90, "#4fe3ff", { op: 0.75 }) + S.path("M-120,30 Q0,60 120,20", "none", { stroke: "#ff5fa2", "stroke-width": 10, opacity: 0.6 }), { transform: "translate(0,-300) rotate(-6)" }),
    garbage_bags: () => shadow(90) + [[-40, 0, 46], [30, 0, 40], [0, -50, 36]].map(([x, y, r]) => Pa(`M${x - r},${y} Q${x - r * 1.2},${y - r * 1.6} ${x},${y - r * 1.8} Q${x + r * 1.2},${y - r * 1.6} ${x + r},${y} Z`, "#2b2b30")).join(""),
    manhole: () => E(0, 10, 70, 14, "#4a4f55") + E(0, 10, 54, 10, "none", { stroke: "#6f7880", "stroke-width": 3 }),
    crates_stack: () => shadow(150) + [[-70, 0], [70, 0], [0, -130]].map(([x, y]) => R(x - 66, y - 130, 132, 130, "#b8864e", { rx: 3 }) + Pa(`M${x - 60},${y - 124} L${x + 60},${y - 6} M${x + 60},${y - 124} L${x - 60},${y - 6}`, "none", { stroke: "#8a6034", "stroke-width": 5 })).join(""),
    pallet_boxes: () => shadow(160) + R(-150, -20, 300, 20, WOOD) + [[-75, -20], [75, -20], [-75, -120], [75, -120]].map(([x, y]) => box(x, y, 140, 100, "#c9a06a")).join(""),
    forklift: () => shadow(140) + wheel(-70, -36, 36) + wheel(80, -30, 30) + R(-120, -170, 200, 110, "#e2a43a", { rx: 10 }) + R(-80, -320, 10, 160, DARK) + R(40, -320, 10, 160, DARK) + R(-80, -330, 130, 12, DARK) + R(90, -360, 14, 360, "#4a4f55") + R(100, -40, 90, 10, "#4a4f55"),
    hanging_bulb: (P, Tm) => L(0, -900, 0, -700, "#2b2b30", 2) + C(0, -686, 16, "#ffe6a8") + glow(0, -680, 140, "#ffe6a8", 0.45),
    oil_drum: () => shadow(50) + R(-46, -140, 92, 140, "#3d5a80", { rx: 6 }) + L(-46, -100, 46, -100, shade("#3d5a80", -0.2), 3) + L(-46, -40, 46, -40, shade("#3d5a80", -0.2), 3),

    // ================================================================ station / travel
    train: () => { let s = R(-900, -420, 1800, 360, "#2f6f5a", { rx: 20 }) + R(-900, -150, 1800, 30, "#f2cc8f"); for (let x = -840; x < 860; x += 170) s += R(x, -370, 120, 110, GLASS, { rx: 10 }); return s + [-700, -500, 500, 700].map((x) => wheel(x, -50, 48)).join(""); },
    platform_edge: () => R(-1400, -40, 2800, 40, "#c9cfd4") + R(-1400, -46, 2800, 12, "#f2c94c"),
    departure_board: () => S.g(R(-220, -100, 440, 200, "#1d1d20", { rx: 6 }) + [0, 1, 2, 3].map((i) => T(-80, -50 + i * 44, ["DHAKA 10:30", "CTG 11:15", "SYLHET 12:00", "KHULNA 13:45"][i], 24, "#f2c94c", { w: 600 })).join(""), { transform: "translate(0,-640)" }),
    suitcase_trolley: () => wheel(-40, -12, 12) + wheel(40, -12, 12) + R(-60, -40, 120, 12, STEEL2) + R(50, -260, 10, 230, STEEL2) + R(-50, -170, 100, 130, "#8e3b4f", { rx: 8 }) + R(-40, -250, 80, 80, "#3d5a80", { rx: 8 }),
    clock_tower: (P, Tm) => R(-60, -900, 120, 900, "#d8c49c") + C(0, -760, 46, PAPER) + L(0, -760, 0, -790, INK, 4) + L(0, -760, 22, -760, INK, 4) + Pa("M-70,-900 L0,-980 L70,-900 Z", "#8f4a3a"),
    ticket_counter: () => shadow(200) + R(-200, -230, 400, 230, "#b8864e", { rx: 3 }) + R(-200, -460, 400, 230, GLASS, { opacity: 0.4 }) + R(-60, -500, 120, 40, "#2f6f5a", { rx: 4 }) + T(0, -472, "TICKET", 22, "#f4ecdd"),

    // ================================================================ nature / village
    flower_bed: () => R(-160, -40, 320, 40, "#7a5232", { rx: 10 }) + Array.from({ length: 10 }, (_, i) => L(-140 + i * 31, -40, -140 + i * 31, -90, "#4a7a66", 4) + C(-140 + i * 31, -96, 12, pick(["#e05a7a", "#f2cc8f", "#ffffff", "#e07a5f", "#c8a2ff"], i))).join(""),
    grass_tuft: () => [-20, -6, 8, 22].map((x, i) => S.path(`M${x},0 Q${x + (i % 2 ? 8 : -8)},-30 ${x + (i % 2 ? 4 : -4)},-56`, "none", { stroke: i % 2 ? "#5f8a4a" : "#4a7a40", "stroke-width": 6, "stroke-linecap": "round" })).join(""),
    bamboo: () => [-30, 10, 44].map((x, i) => R(x - 9, -760 + i * 60, 18, 760 - i * 60, "#7fae5a", { rx: 8 }) + [1, 2, 3, 4, 5].map((j) => L(x - 9, -j * 140, x + 9, -j * 140, "#5f8a4a", 3)).join("")).join("") + E(0, -720, 120, 60, "#5f8a4a", { opacity: 0.85 }),
    banana_tree: (P, Tm) => R(-14, -420, 28, 420, "#7a8a4a", { rx: 10 }) + [-1, 1, -0.5, 0.6].map((d, i) => S.path(`M0,-420 Q${d * 160},${-560 + i * 20} ${d * 300},${-400 + i * 30}`, "none", { stroke: "#5f9a4a", "stroke-width": 44, "stroke-linecap": "round", opacity: 0.95 })).join(""),
    paddy_field: () => { let s = R(-600, -60, 1200, 60, "#8fb36a", { "stroke-width": 0 }); for (let x = -580; x < 600; x += 40) s += S.path(`M${x},-20 l-6,-50 M${x},-20 l6,-46 M${x},-20 l0,-56`, "none", { stroke: "#5f8a3a", "stroke-width": 3 }); return s; },
    pond: () => E(0, 30, 260, 50, "#7fb4c9") + E(-60, 22, 80, 10, "#a9d3e3", { "stroke-width": 0, opacity: 0.7 }) + C(120, 30, 18, "#5f9a4a") + C(150, 40, 14, "#5f9a4a"),
    log: () => shadow(120) + R(-130, -60, 260, 60, "#8a5a36", { rx: 30 }) + E(130, -30, 18, 30, "#c9a06a"),
    mushrooms: () => [[-20, 0, 1], [24, 0, 0.7]].map(([x, y, k]) => R(x - 8 * k, y - 40 * k, 16 * k, 40 * k, CREAM) + Pa(`M${x - 34 * k},${y - 36 * k} Q${x},${y - 90 * k} ${x + 34 * k},${y - 36 * k} Z`, RED) + C(x - 10 * k, y - 56 * k, 5 * k, "#ffffff", { "stroke-width": 0 })).join(""),
    scarecrow: () => R(-6, -420, 12, 420, WOOD2) + R(-120, -330, 240, 10, WOOD2) + Pa("M-60,-330 L60,-330 L50,-180 L-50,-180 Z", "#c94a20") + C(0, -370, 34, "#d8b45a") + Pa("M-50,-392 L50,-392 L30,-430 L-30,-430 Z", "#6d4631"),
    hay_cart: () => shadow(160) + wheel(-80, -50, 50) + wheel(80, -50, 50) + R(-160, -130, 320, 40, WOOD, { rx: 3 }) + Pa("M-160,-130 Q-150,-260 0,-270 Q150,-260 160,-130 Z", "#d8b45a"),
    village_hut: () => R(-200, -300, 400, 300, "#c9a06a", { rx: 3 }) + Pa("M-250,-290 L0,-470 L250,-290 Z", "#b8864e") + R(-50, -200, 100, 200, "#6d4631", { rx: 4 }) + R(110, -220, 60, 60, "#4a3a2a", { rx: 3 }),
    tube_well: () => R(-10, -160, 20, 160, "#4c8a5a") + L(10, -150, 90, -170, "#4c8a5a", 8) + R(-30, -40, 60, 14, "#9aa3ab", { rx: 4 }) + L(-14, -120, -40, -100, "#4c8a5a", 8),
    clay_pot_water: () => Pa("M-40,0 Q-60,-50 -30,-80 L30,-80 Q60,-50 40,0 Z", "#b8642e") + E(0, -82, 30, 8, shade("#b8642e", -0.15)),
    bird_flock: (P, Tm) => [0, 1, 2, 3, 4].map((i) => { const x = ((Tm * 60 + i * 140) % 1600) - 800, y = -900 - (i % 3) * 50 + Math.sin(Tm * 2 + i) * 10; return S.path(`M${f(x - 14)},${f(y)} q7,-8 14,0 q7,-8 14,0`, "none", { stroke: "#3a3a40", "stroke-width": 3 }); }).join(""),

    // ================================================================ mosque / religious (respectful, architectural only)
    arch_window: () => S.g(Pa("M-90,140 L-90,-60 Q-90,-160 0,-180 Q90,-160 90,-60 L90,140 Z", "#cfe6ef") + Pa("M-90,140 L-90,-60 Q-90,-160 0,-180 Q90,-160 90,-60 L90,140 Z", "none", { stroke: "#e9e4da", "stroke-width": 14 }), { transform: "translate(0,-560)" }),
    lantern_hanging: (P, Tm) => L(0, -940, 0, -760, GOLD, 2) + Pa("M-30,-760 L30,-760 L40,-700 L0,-660 L-40,-700 Z", GOLD) + glow(0, -710, 90, "#ffd98a", 0.5),
    minbar_steps: () => [0, 1, 2, 3].map((i) => R(-120 + i * 30, -60 - i * 60, 240 - i * 60, 60, "#e9e4da", { rx: 3 })).join("") + Pa("M-30,-300 Q0,-360 30,-300 Z", GOLD),

    // ================================================================ food
    burger: () => E(0, -10, 50, 12, "#d8a54a") + R(-50, -26, 100, 14, "#6d3a20", { rx: 6 }) + R(-54, -34, 108, 8, "#7fae3e", { rx: 4 }) + Pa("M-50,-34 Q0,-90 50,-34 Z", "#e2a43a"),
    fruit_bowl: () => Pa("M-70,-40 Q-60,0 0,0 Q60,0 70,-40 Z", "#e9e2d4") + fruitPile(0, -30, 120, 6, 4, FRUIT),
    water_bottle: () => bottle(0, 0, 100, "#9fd3ea", "#3d5a80"),
    soda_bottles: () => [-30, 0, 30].map((x, i) => bottle(x, 0, 90, pick(["#b8302a", "#3f7f5a", "#2b2b30"], i), "#f2cc8f")).join(""),
    biryani_pot: (P, Tm) => DRAW_POT(P, Tm),
    samosa_plate: () => E(0, -8, 60, 14, "#f4efe6") + [-24, 0, 24].map((x, i) => Pa(`M${x - 20},-14 L${x},-50 L${x + 20},-14 Z`, "#d8a54a")).join(""),
    jalebi_plate: () => E(0, -8, 60, 14, "#f4efe6") + [-24, 0, 24].map((x) => C(x, -24, 16, "none", { stroke: "#e98a2a", "stroke-width": 6 })).join(""),
    tea_cups_tray: () => E(0, -6, 80, 12, "#c9cfd4") + [-40, 0, 40].map((x) => Pa(`M${x - 13},-46 L${x + 13},-46 L${x + 10},-10 L${x - 10},-10 Z`, "#b9682e")).join(""),
    fish_platter: () => E(0, -8, 80, 16, "#f4efe6") + Pa("M-50,-20 Q0,-50 40,-20 L60,-34 L60,-6 L40,-20 Q0,10 -50,-20 Z", "#e2a43a"),
    birthday_cake: (P, Tm) => R(-70, -90, 140, 90, "#f2cfe0", { rx: 8 }) + R(-70, -100, 140, 20, "#ffffff", { rx: 8 }) + [-30, 0, 30].map((x) => R(x - 4, -140, 8, 40, CREAM) + S.path(`M${x},${-154 + Math.sin(Tm * 9 + x) * 1.5} q5,8 0,13 q-5,-5 0,-13`, "#f2b33d")).join(""),

    // ================================================================ misc
    toolbox: () => R(-70, -70, 140, 70, RED, { rx: 6 }) + Pa("M-30,-70 L-30,-96 L30,-96 L30,-70", "none", { stroke: DARK, "stroke-width": 7 }),
    sack: () => shadow(50) + Pa("M-50,0 Q-60,-80 -30,-110 L30,-110 Q60,-80 50,0 Z", "#c9b89a") + L(-34, -100, 34, -100, "#8a7a5a", 4),
    chains: () => Array.from({ length: 8 }, (_, i) => E(-140 + i * 40, -20, 22, 12, "none", { stroke: "#7d868e", "stroke-width": 6 })).join(""),
    padlock: () => R(-30, -50, 60, 50, GOLD, { rx: 8 }) + Pa("M-18,-50 L-18,-74 Q0,-96 18,-74 L18,-50", "none", { stroke: "#9aa3ab", "stroke-width": 8 }) + C(0, -28, 6, INK),
    notice_board: () => S.g(R(-160, -110, 320, 220, "#b88a5a", { rx: 4 }) + [[-100, -50], [0, -60], [100, -40], [-60, 40], [60, 50]].map(([x, y], i) => R(x - 36, y - 34, 72, 68, pick([PAPER, "#f2cc8f", "#cfe3ea"], i), { rx: 2, "stroke-width": 1.5 }) + C(x, y - 30, 5, RED)).join(""), { transform: "translate(0,-500)" }),
    poster: (P, Tm, o) => S.g(R(-90, -130, 180, 260, o.color || "#e07a5f", { rx: 3 }) + T(0, -40, o.label || "!", 70, "#fbf7ee"), { transform: "translate(0,-520)" }),
    loudspeaker: () => R(-6, -400, 12, 400, "#6f7880") + Pa("M0,-460 L80,-500 L80,-400 L0,-440 Z", "#9aa3ab"),
    stage_spotlight: (P, Tm) => S.g(R(-30, -30, 60, 60, "#2b2b30", { rx: 8 }), { transform: "translate(0,-860)" }) + glow(0, -60, 260, "#fff2c8", 0.32),
    trophy_shelf: () => shelf(0, -500, 300, WOOD) + [-90, 0, 90].map((x, i) => S.g(Pa("M-20,0 L20,0 L14,-20 L-14,-20 Z M-24,-20 Q-26,-70 0,-70 Q26,-70 24,-20 Z", i === 1 ? GOLD : "#c9cfd4"), { transform: `translate(${x},-508)` })).join(""),
    globe_stand: () => R(-6, -120, 12, 100, WOOD2) + E(0, -10, 40, 8, WOOD2) + C(0, -170, 54, "#5f9ac9") + Pa("M-30,-200 Q-10,-180 -20,-150 Q10,-160 20,-130", "none", { stroke: "#7fae3e", "stroke-width": 10 }),
    wall_clock_big: (P, Tm) => S.g(C(0, 0, 70, PAPER) + C(0, 0, 70, "none", { stroke: WOOD2, "stroke-width": 10 }) + L(0, 0, 0, -46, INK, 5) + S.g(L(0, 0, 36, 0, INK, 4), { transform: `rotate(${f(Tm * 30)})` }), { transform: "translate(0,-640)" }),
    calendar_big: () => S.g(R(-70, -90, 140, 180, PAPER, { rx: 4 }) + R(-70, -90, 140, 40, RED, { rx: 4 }) + T(0, 40, "13", 64, INK), { transform: "translate(0,-560)" }),
    stack_papers: () => [0, 1, 2, 3, 4].map((i) => R(-46 + (i % 2) * 3, -8 - i * 8, 92, 8, PAPER, { "stroke-width": 1.2 })).join(""),
    fire_barrel: (P, Tm) => LIB.oil_drum(P, Tm) + S.path(`M-36,-140 Q-20,${-220 - Math.sin(Tm * 9) * 16} 0,${-250 - Math.sin(Tm * 7) * 16} Q20,${-220 - Math.cos(Tm * 8) * 14} 36,-140 Z`, "#ff8a3a") + glow(0, -190, 160, "#ffb060", 0.4),
    // thumbnail helpers: a bold coloured medallion behind a face, and a hand-drawn red circle around the key object
    thumb_medallion: (P, Tm, o) => { const r = o.r || 300, c = o.color || "#2f6f8f"; let s = S.circ(0, -r, r + 26, "#111") + S.circ(0, -r, r + 14, "#ffffff") + S.circ(0, -r, r, c);
      for (let i = 0; i < 12; i++) { const a0 = i / 12 * Math.PI * 2, a1 = a0 + Math.PI / 24; s += S.path(`M0,${-r} L${f(Math.cos(a0) * r)},${f(-r + Math.sin(a0) * r)} L${f(Math.cos(a1) * r)},${f(-r + Math.sin(a1) * r)} Z`, shade(c, 0.14), { opacity: 0.6 }); }
      return s; },
    thumb_circle: (P, Tm, o) => { const w = o.w || 260, h = o.h || 200; return S.path(`M${-w},${-h} C${-w},${-h * 2.1} ${w},${-h * 2.1} ${w},${-h} C${w * 1.02},${-h * 0.05} ${-w * 0.9},${h * 0.06} ${-w * 1.04},${-h * 0.9}`, "none", { stroke: "#111", "stroke-width": 30, "stroke-linecap": "round", transform: "rotate(-4)" }) +
      S.path(`M${-w},${-h} C${-w},${-h * 2.1} ${w},${-h * 2.1} ${w},${-h} C${w * 1.02},${-h * 0.05} ${-w * 0.9},${h * 0.06} ${-w * 1.04},${-h * 0.9}`, "none", { stroke: "#ff2a2a", "stroke-width": 18, "stroke-linecap": "round", transform: "rotate(-4)" }); },
    tent_stall: (P, Tm, o) => R(-200, -400, 12, 400, WOOD2) + R(188, -400, 12, 400, WOOD2) + LIB._awning(o.color || "#2f6f8f", 400, -400) + R(-200, -160, 400, 160, "#b8864e", { rx: 3 }),
  };
  function P0() { return FS.P || {}; }
  function DRAW_POT(P, Tm) { return Pa("M-60,-40 Q-74,-6 -44,0 L44,0 Q74,-6 60,-40 Z", "#d8a548") + E(0, -40, 62, 14, shade("#d8a548", -0.15)) + E(0, -46, 44, 9, "#e9c46a") + FS.props.steam(0, -56, Tm, 3, 60); }

  FS.props.add(Object.fromEntries(Object.entries(LIB).filter(([k]) => !k.startsWith("_"))));
  FS.lib = { KINDS: Object.keys(LIB).filter((k) => !k.startsWith("_")), draw: LIB };
  // DEPTH PLANES (v6): where each thing lives, so it is always drawn in the right order
  //   wall  - hangs on the back wall (boards, screens, posters, clocks ...): behind everyone, a little smaller (further away)
  //   back  - stands on the floor against the wall (cabinets, shelves, coolers, plants, stalls ...): behind the people
  //   front - only things that really are between the camera and the people (bars, tape, lasers)
  //   table - small things that sit on the set's table
  const WALL = ["whiteboard", "blackboard", "projector_screen", "wanted_poster", "evidence_board", "notice_board", "poster", "calendar_big", "wall_clock_big",
    "family_photo", "mirror", "curtain_window", "arch_window", "alphabet_chart", "xray_board", "medicine_cabinet", "departure_board", "eye_banner", "keypad",
    "alarm_bell", "cctv", "graffiti", "trophy_shelf", "shop_sign", "hanging_lanterns", "lantern_hanging", "hanging_bulb", "ceiling_fan", "banana_bunch",
    "stage_spotlight", "bird_flock", "vault_door", "clock_wall", "calendar_wall", "frame", "painting", "chandelier", "tv"];
  const FRONT = ["jail_bars", "police_tape", "laser_grid", "thumb_circle"];
  const TABLE = ["tea_glass", "cup", "mug", "kettle", "sweet_box", "plate_food", "bowl", "book", "books", "laptop", "phone", "wallet", "passport", "document", "letter",
    "candle", "money", "coins", "bottle", "pizza", "newspaper", "cash_stack", "candles_group", "incense", "crystal_ball", "magic_drink", "weighing_scale", "cash_box",
    "flower_basket", "tea_kettle_stove", "piggy_bank", "coin_stack", "printer", "pressure_cooker", "pill_bottles", "first_aid", "burger", "fruit_bowl", "soda_bottles",
    "biryani_pot", "samosa_plate", "jalebi_plate", "tea_cups_tray", "fish_platter", "birthday_cake", "padlock", "stack_papers", "globe_stand", "goblet", "chessboard",
    "candelabra", "handcuffs", "lockpick_set", "monitor_desk", "potion", "magic_book", "hourglass", "lantern", "scroll", "globe"];
  FS.lib.PLANE = {};
  WALL.forEach((k) => (FS.lib.PLANE[k] = "wall"));
  FRONT.forEach((k) => (FS.lib.PLANE[k] = "front"));
  TABLE.forEach((k) => (FS.lib.PLANE[k] = "table"));
  FS.lib.plane = (kind) => FS.lib.PLANE[kind] || "back";

  // ------------------------------------------------------------------ things people carry (local actor space, hand at hx,hy)
  const H = FS.props.HELD;
  const at = (hx, hy, rot, inner, sc = 1) => S.g(inner, { transform: `translate(${f(hx)},${f(hy)}) rotate(${f(rot)}) scale(${f(sc)})` });
  H.flashlight = (hx, hy, ctx, a) => at(hx, hy, -12, R(-9, -8, 70, 18, "#3a3f46", { rx: 6 }) + Pa("M60,-14 L80,-20 L80,26 L60,20 Z", "#5d6872") + E(81, 3, 4, 22, "#fff6c8", { "stroke-width": 1 }) +
    `<defs><linearGradient id="fbeam${a._seed || 0}" x1="0" x2="1"><stop offset="0" stop-color="#fff6c8" stop-opacity="0.55"/><stop offset="1" stop-color="#fff6c8" stop-opacity="0"/></linearGradient></defs>` +
    S.path("M82,-18 L300,-80 L300,90 L82,24 Z", `url(#fbeam${a._seed || 0})`));
  H.crowbar = (hx, hy, ctx, a) => at(hx, hy, FS.props.swingRot(a, ctx, 18), Pa("M0,40 L0,-120 Q0,-140 16,-142 L22,-136", "none", { stroke: "#b8302a", "stroke-width": 9 }) + Pa("M0,40 Q-2,52 -14,56", "none", { stroke: "#b8302a", "stroke-width": 9 }));
  H.lockpick = (hx, hy) => at(hx + 6, hy - 4, -30, L(0, 0, 0, -44, "#c9cfd4", 3) + L(6, 0, 8, -40, "#c9cfd4", 3) + L(8, -40, 14, -44, "#c9cfd4", 3));
  H.keys = (hx, hy, ctx) => at(hx + 4, hy + 10, Math.sin(ctx.T * 4) * 10, C(0, 0, 10, "none", { stroke: GOLD, "stroke-width": 4 }) + Pa("M4,8 L10,40 L18,40 M10,30 L16,30", "none", { stroke: GOLD, "stroke-width": 4 }) + Pa("M-6,8 L-14,36 L-22,36", "none", { stroke: "#c9cfd4", "stroke-width": 4 }));
  H.key = H.keys;
  H.cash_bundle = (hx, hy) => at(hx + 4, hy + 6, -10, R(-34, -16, 68, 32, "#7fae6a", { rx: 3 }) + R(-6, -16, 12, 32, "#e8e0c4", { "stroke-width": 1 }));
  H.money_bag = (hx, hy) => at(hx, hy + 56, 0, S.g(LIB.money_bag(), { transform: "scale(0.6)" }));
  H.duffel_bag = (hx, hy) => at(hx, hy + 56, 0, S.g(LIB.duffel_bag(), { transform: "scale(0.6)" }));
  H.shopping_bag = (hx, hy) => at(hx, hy + 4, 0, R(-26, 6, 52, 64, "#e07a5f", { rx: 3 }) + Pa("M-12,8 Q0,-10 12,8", "none", { stroke: "#9a4a30", "stroke-width": 3 }));
  H.shopping_bags = (hx, hy) => H.shopping_bag(hx - 10, hy) + at(hx + 14, hy + 8, 0, R(-22, 6, 44, 56, "#3d5a80", { rx: 3 }));
  H.grocery_bag = (hx, hy) => at(hx, hy + 4, 0, Pa("M-26,6 L26,6 L30,70 L-30,70 Z", "#d8c49c") + C(-10, 4, 10, "#7fae3e") + C(10, 0, 10, RED) + R(-4, -14, 8, 20, "#e8c64a", { rx: 3 }));
  H.clipboard = (hx, hy) => at(hx + 6, hy + 4, -6, R(-28, -40, 56, 74, WOOD, { rx: 4 }) + R(-22, -32, 44, 60, PAPER, { "stroke-width": 1 }) + R(-10, -44, 20, 10, "#9aa3ab", { rx: 3 }));
  H.baton = (hx, hy, ctx, a) => at(hx, hy, FS.props.swingRot(a, ctx, 30), R(-5, -90, 10, 120, "#2b2b30", { rx: 5 }) + L(-10, 6, 10, 6, "#2b2b30", 4));
  H.walkie_talkie = (hx, hy) => at(hx + 4, hy, 8, R(-12, -40, 24, 50, "#2b2b30", { rx: 5 }) + L(6, -40, 6, -62, "#2b2b30", 4) + R(-8, -34, 16, 12, "#7fae6a", { rx: 2 }));
  H.handcuffs = (hx, hy) => at(hx + 4, hy + 18, 0, LIB.handcuffs());
  H.envelope = (hx, hy) => at(hx + 6, hy + 8, -8, R(-30, -20, 60, 40, "#f4efe6", { rx: 2 }) + Pa("M-30,-20 L0,4 L30,-20", "none", { stroke: "#cfc7ba", "stroke-width": 2 }));
  H.ticket = (hx, hy) => at(hx + 6, hy + 4, -12, R(-26, -12, 52, 24, "#f2cc8f", { rx: 3 }) + L(10, -12, 10, 12, "#c9a06a", 2));
  H.notebook = (hx, hy) => at(hx + 4, hy + 4, -6, R(-26, -34, 52, 66, "#3d5a80", { rx: 3 }) + R(-20, -30, 6, 58, "#2b3a5a"));
  H.magic_drink = (hx, hy, ctx) => at(hx + 2, hy + 30, 0, bottle(0, 0, 66, "#4fb8a0", "#f2cc8f") + glow(0, -30, 40, "#7fffd4", 0.3 + 0.1 * Math.sin(ctx.T * 4)));
  H.drink_bottle = H.magic_drink;
  H.bottle = (hx, hy) => at(hx + 2, hy + 30, 0, bottle(0, 0, 66, "#3f7f5a", CREAM));
  H.water_bottle = (hx, hy) => at(hx + 2, hy + 30, 0, bottle(0, 0, 66, "#9fd3ea", "#3d5a80"));
  H.candle = (hx, hy, ctx) => at(hx, hy + 6, 0, R(-7, -50, 14, 56, CREAM, { rx: 3 }) + S.path(`M0,${-64 + Math.sin(ctx.T * 9) * 1.5} q6,9 0,15 q-6,-6 0,-15`, "#f2b33d") + glow(0, -56, 50, "#ffd98a", 0.45));
  H.prayer_beads = (hx, hy) => at(hx + 2, hy + 20, 0, Array.from({ length: 11 }, (_, i) => C(Math.sin(i / 10 * Math.PI) * 14, i * 5, 3.6, "#8a5a36", { "stroke-width": 1 })).join(""));
  H.syringe = (hx, hy) => at(hx + 4, hy, -40, R(-5, -50, 10, 50, "#e9eef0", { rx: 2 }) + L(0, -50, 0, -74, "#9aa3ab", 2) + R(-8, 0, 16, 6, "#9aa3ab"));
  H.stethoscope = (hx, hy) => at(hx, hy + 10, 0, Pa("M-10,0 Q-10,30 0,40 Q10,30 10,0", "none", { stroke: "#3a3f46", "stroke-width": 3 }) + C(0, 44, 7, "#c9cfd4"));
  H.ladle = (hx, hy) => at(hx, hy, 20, L(0, 30, 0, -70, "#9aa3ab", 5) + Pa("M-16,30 Q0,54 16,30 Z", "#9aa3ab"));
  H.spatula = (hx, hy) => at(hx, hy, 20, L(0, 30, 0, -50, WOOD, 6) + R(-12, -86, 24, 36, "#9aa3ab", { rx: 3 }));
  H.kitchen_knife = (hx, hy) => at(hx, hy, 30, R(-5, 0, 10, 26, DARK, { rx: 3 }) + Pa("M-6,0 L-6,-60 Q4,-64 8,-50 L6,0 Z", "#d8dde2"));
  H.wrench = (hx, hy, ctx, a) => at(hx, hy, FS.props.swingRot(a, ctx, 10), R(-5, -70, 10, 90, "#9aa3ab", { rx: 4 }) + Pa("M-16,-70 L-16,-92 L-6,-92 L-6,-80 L6,-80 L6,-92 L16,-92 L16,-70 Z", "#9aa3ab"));
  H.screwdriver = (hx, hy) => at(hx, hy, 20, R(-7, -6, 14, 30, RED, { rx: 5 }) + L(0, -6, 0, -56, "#9aa3ab", 4));
  H.shovel = (hx, hy) => at(hx, hy, 8, L(0, -120, 0, 120, WOOD, 7) + Pa("M-22,120 L22,120 L18,170 Q0,184 -18,170 Z", "#9aa3ab"));
  H.rake = (hx, hy) => at(hx, hy, 8, L(0, -120, 0, 130, WOOD, 6) + R(-30, 130, 60, 8, "#9aa3ab") + [-26, -13, 0, 13, 26].map((x) => L(x, 138, x, 156, "#9aa3ab", 3)).join(""));
  H.sickle = (hx, hy) => at(hx, hy, 10, R(-5, -4, 10, 34, WOOD, { rx: 4 }) + Pa("M0,-4 Q-50,-30 -10,-80 Q-30,-30 6,-8 Z", "#9aa3ab"));
  H.bucket = (hx, hy) => at(hx, hy + 30, 0, Pa("M-30,0 L30,0 L24,60 L-24,60 Z", "#3d7fb0") + Pa("M-28,0 Q0,-36 28,0", "none", { stroke: "#9aa3ab", "stroke-width": 3 }));
  H.water_jug = (hx, hy) => at(hx, hy + 40, 0, S.g(LIB.clay_pot_water(), { transform: "scale(0.8)" }));
  H.football = (hx, hy) => at(hx + 6, hy + 6, 0, C(0, 0, 22, "#ffffff") + Pa("M0,-8 L8,-2 L5,8 L-5,8 L-8,-2 Z", INK));
  H.cricket_bat = (hx, hy, ctx, a) => at(hx, hy, FS.props.swingRot(a, ctx, 20), R(-5, -4, 10, 40, DARK, { rx: 4 }) + R(-12, -140, 24, 136, "#e8d0a0", { rx: 6 }));
  H.megaphone = (hx, hy) => at(hx + 4, hy, -6, Pa("M0,-12 L60,-34 L60,34 L0,12 Z", "#f4f2ee") + R(-14, -12, 16, 24, RED, { rx: 3 }));
  H.placard = (hx, hy, ctx, a) => at(hx, hy, Math.sin(ctx.T * 2) * 3, L(0, 40, 0, -150, WOOD, 6) + R(-70, -260, 140, 110, PAPER, { rx: 4 }) + T(0, -196, a.hold_label || "NO!", 34, RED));
  H.baby = (hx, hy) => at(hx + 10, hy + 6, -10, E(0, 0, 40, 24, "#f2cfe0") + C(-30, -8, 16, "#e8b48a"));
  H.ice_cream = (hx, hy) => at(hx + 4, hy, 0, Pa("M-12,0 L12,0 L0,40 Z", "#d8a54a") + C(0, -10, 16, "#f2cfe0"));
  H.kite = (hx, hy, ctx) => at(hx, hy, 0, S.path(`M0,0 Q60,-200 ${f(140 + Math.sin(ctx.T) * 20)},-400`, "none", { stroke: "#cfcfcf", "stroke-width": 1.5 }) + S.g(Pa("M0,-40 L30,0 L0,40 L-30,0 Z", RED), { transform: `translate(${f(140 + Math.sin(ctx.T) * 20)},-420) rotate(${f(Math.sin(ctx.T * 2) * 10)})` }));
  H.necklace = (hx, hy) => at(hx + 4, hy + 10, 0, Pa("M-20,0 Q0,40 20,0", "none", { stroke: GOLD, "stroke-width": 4 }) + C(0, 22, 6, RED));
  H.diamond = (hx, hy, ctx) => at(hx + 6, hy - 6, 0, Pa("M-14,0 L-8,-10 L8,-10 L14,0 L0,16 Z", "#9fe3ff") + glow(0, 0, 36, "#cff4ff", 0.5 + 0.2 * Math.sin(ctx.T * 5)));
  H.coin = (hx, hy, ctx) => at(hx + 4, hy - 14, 0, C(0, 0, 17, GOLD, { "stroke-width": 2.4 }) + C(0, 0, 12, "none", { stroke: shade(GOLD, -0.25), "stroke-width": 1.6 }) +
    T(0, 6, "১", 17, shade(GOLD, -0.45)) + hi(-9, -11, 7, 4, 0.6) + glow(0, 0, 30, "#ffe6a8", 0.25 + 0.1 * Math.sin(ctx.T * 5)));
  H.coins = H.coin;
  H.note_100 = (hx, hy) => at(hx + 6, hy + 2, -12, R(-36, -18, 72, 36, "#7fae6a", { rx: 3 }) + C(0, 0, 10, "#e8e0c4", { "stroke-width": 1 }) + T(-22, 5, "100", 12, "#2f5a2a") + T(24, 5, "৳", 13, "#2f5a2a"));
  H.gold_bar = (hx, hy) => at(hx + 6, hy + 4, -6, Pa("M-30,10 L-22,-10 L22,-10 L30,10 Z", GOLD) + hi(-14, -6, 24, 3, 0.5));
  H.phone_call = H.phone;
  H.remote = (hx, hy) => at(hx + 4, hy, 10, R(-8, -30, 16, 50, "#2b2b30", { rx: 5 }) + C(0, -20, 3, RED));
  H.umbrella_open = (hx, hy) => at(hx, hy, 0, L(0, 40, 0, -150, DARK, 4) + Pa("M-110,-140 Q0,-250 110,-140 Q80,-150 55,-140 Q28,-152 0,-140 Q-28,-152 -55,-140 Q-80,-150 -110,-140 Z", "#3d5a80"));
})();
