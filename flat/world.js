/*
 * World sets: environments for every era and genre (ancient Rome, Egypt, Greece, China, medieval castles,
 * Mughal palaces, pirate ships, the Wild West, World Wars, jungles, oceans, space, alien planets, cyber cities ...).
 * Each set draws around world x = 1000 with the floor at y = 1300.
 */
(function () {
  const { shade, S, f, esc, rng } = FS.util;
  const { bigRect, floor, buildings, tree, windowFrame, G } = FS.sets.helpers;
  const R = FS.sets.register;
  const SL = { left: 790, right: 1210, center: 1000, far_left: 560, far_right: 1440, center_left: 880, center_right: 1120 };
  const info = (label, extra = {}) => Object.assign({ slots: SL, label }, extra);

  // ------------------------------------------------------------------ helpers
  let gid = 0;
  const grad = (top, bottom, y0 = -1600, y1 = G) => {
    const id = "g" + (++gid);
    return `<defs><linearGradient id="${id}" x1="0" y1="${y0}" x2="0" y2="${y1}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="${top}"/><stop offset="1" stop-color="${bottom}"/></linearGradient></defs>` +
      S.rect(-1200, -1600, 4400, 5000, `url(#${id})`);
  };
  const hills = (color, y, amp, seed, x0 = -1200, x1 = 3200) => {
    const r = rng(seed);
    let d = `M${x0},${G + 10} L${x0},${y}`;
    for (let x = x0; x < x1; x += 300) d += ` Q${x + 150},${y - amp * (0.4 + r())} ${x + 300},${y + amp * 0.2 * r()}`;
    return S.path(d + ` L${x1},${G + 10} Z`, color);
  };
  const mountains = (color, base, seed, snow) => {
    const r = rng(seed);
    let s = "";
    for (let x = -900; x < 3000; x += 380 + r() * 200) {
      const h = 380 + r() * 360, w = 360 + r() * 240;
      s += S.path(`M${x - w},${base} L${x},${base - h} L${x + w},${base} Z`, color);
      if (snow) s += S.path(`M${x - w * 0.28},${base - h * 0.72} L${x},${base - h} L${x + w * 0.28},${base - h * 0.72} L${x + w * 0.1},${base - h * 0.66} L${x - w * 0.05},${base - h * 0.74} Z`, "#f6f8fb");
    }
    return s;
  };
  const clouds = (T, color = "#ffffff", ys = [380, 520, 300]) => ys.map((y, i) => {
    const x = ((i * 700 + T * (8 + i * 4)) % 3400) - 700;
    return S.g(S.ell(0, 0, 150, 42, color) + S.ell(-70, 12, 90, 32, color) + S.ell(80, 10, 100, 34, color), { transform: `translate(${f(x)},${y})`, opacity: 0.9 });
  }).join("");
  const stars = (seed, T, n = 60, y0 = -400, y1 = 1000) => {
    const r = rng(seed);
    let s = "";
    for (let i = 0; i < n; i++) s += S.circ(-400 + r() * 2800, y0 + r() * (y1 - y0), 1.5 + r() * 3, "#ffffff", { opacity: 0.4 + 0.6 * Math.abs(Math.sin(T * (0.6 + r()) + i)) });
    return s;
  };
  const colRow = (x0, x1, n, top, bottom, color, cap) => {
    let s = "";
    const step = (x1 - x0) / (n - 1);
    for (let i = 0; i < n; i++) {
      const x = x0 + i * step;
      s += S.rect(x - 22, top + 20, 44, bottom - top - 20, color) + S.rect(x - 32, top, 64, 24, cap || shade(color, -0.1), { rx: 4 }) + S.rect(x - 30, bottom - 14, 60, 14, shade(color, -0.1));
      s += S.line(x - 8, top + 30, x - 8, bottom - 18, shade(color, -0.12), 3) + S.line(x + 8, top + 30, x + 8, bottom - 18, shade(color, -0.12), 3);
    }
    return s;
  };
  const temple = (x, w, base, h, color, roof) => colRow(x - w / 2 + 30, x + w / 2 - 30, Math.max(3, Math.round(w / 110)), base - h, base, color) +
    S.rect(x - w / 2 - 10, base - h - 40, w + 20, 40, shade(color, -0.05)) + S.path(`M${x - w / 2 - 20},${base - h - 40} L${x},${base - h - 40 - w * 0.18} L${x + w / 2 + 20},${base - h - 40} Z`, roof || shade(color, -0.08)) +
    S.rect(x - w / 2 - 30, base, w + 60, 22, shade(color, -0.15));
  const arches = (x0, y, n, w, h, wall, hole) => {
    let s = S.rect(x0, y, n * w, h, wall);
    for (let i = 0; i < n; i++) s += S.path(`M${x0 + i * w + w * 0.18},${y + h} L${x0 + i * w + w * 0.18},${y + h * 0.42} Q${x0 + i * w + w / 2},${y + h * 0.08} ${x0 + i * w + w * 0.82},${y + h * 0.42} L${x0 + i * w + w * 0.82},${y + h} Z`, hole);
    return s;
  };
  const stoneFloor = (c1, c2) => {
    let s = S.rect(-1200, G, 4400, 1800, c1);
    for (let i = 1; i < 14; i++) { const y = G + Math.pow(i, 1.6) * 18; s += S.line(-1200, y, 3200, y, c2, 3); }
    for (let i = -16; i <= 16; i++) s += S.line(1000 + i * 90, G, 1000 + i * 260, G + 1600, c2, 3);
    return s;
  };
  const plainGround = (c, edge) => S.rect(-1200, G, 4400, 1800, c) + S.rect(-1200, G - 4, 4400, 10, edge || shade(c, -0.08));
  const palm = (x, k, P, T) => S.path(`M${x},${G} Q${x + 30 * k},${G - 260 * k} ${x + 14 * k},${G - 520 * k}`, "none", { stroke: P.trunk, "stroke-width": 22 * k }) +
    [-70, -30, 10, 50, 90, 130].map((r) => S.ell(x + 14 * k, G - 520 * k, 140 * k, 26 * k, P.tree, { transform: `rotate(${f(r + Math.sin(T + x) * 3)} ${x + 14 * k} ${G - 520 * k})` })).join("");
  const pine = (x, y, k, c, snow) => S.rect(x - 10 * k, y - 60 * k, 20 * k, 60 * k, "#5a3a29") + S.path(`M${x - 100 * k},${y - 50 * k} L${x},${y - 260 * k} L${x + 100 * k},${y - 50 * k} Z`, c) +
    S.path(`M${x - 80 * k},${y - 150 * k} L${x},${y - 330 * k} L${x + 80 * k},${y - 150 * k} Z`, shade(c, 0.08)) + (snow ? S.path(`M${x - 30 * k},${y - 260 * k} L${x},${y - 330 * k} L${x + 30 * k},${y - 260 * k} Z`, "#f6f8fb") : "");
  const crowdDots = (x0, x1, y0, y1, seed, colors) => {
    const r = rng(seed);
    let s = "";
    for (let y = y0; y < y1; y += 34) for (let x = x0 + (y % 68 ? 17 : 0); x < x1; x += 34) s += S.circ(x, y, 12, colors[Math.floor(r() * colors.length)]);
    return s;
  };
  const sun = (x, y, r, c) => S.glow(x, y, r * 2.4, c, 0.45) + S.circ(x, y, r, c);
  const sea = (T, y, c1, c2) => S.rect(-1200, y, 4400, G - y + 10, c1) + [0, 1, 2, 3].map((i) => S.path(`M-1200,${y + 30 + i * 60} q100,${f(10 * Math.sin(T * 1.5 + i))} 200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0 t200,0`, "none", { stroke: c2, "stroke-width": 4, opacity: 0.6 })).join("");

  // ------------------------------------------------------------------ ANCIENT WORLD
  R("roman_forum", info("ancient Rome: forum with temple columns, arches, statues, cypress trees, stone paving"), (P, ctx) => {
    let s = grad("#e9d9bc", "#f2e6cf") + hills("#c9b78f", 980, 120, 3);
    s += [200, 1760, 1880].map((x) => S.ell(x, 900, 26, 140, "#4f6f4a")).join("");
    s += temple(420, 620, 1150, 330, "#efe6d2", "#c9653a");
    s += arches(1250, 760, 4, 180, 390, "#e3d4b4", "#b8a47c") + S.rect(1250, 730, 720, 34, "#d8c8a4") + S.rect(1250, 700, 720, 30, "#c9653a");
    s += S.g(FS.props.draw({ kind: "statue", x: 1050, y: 1180 }, ctx), {}) + S.rect(0, 1150, 2000, 150, "#d8c8a4");
    return s + stoneFloor("#e6dcc6", "#d4c8ae");
  });
  R("colosseum", info("the Colosseum arena: sand floor, curved stone tiers of arches, cheering crowd", { crowdTone: "#c9a06a" }), (P, ctx) => {
    let s = grad("#e8d6b4", "#f0e2c6");
    s += S.rect(-1200, 260, 4400, 900, "#d8c09a");
    for (let tier = 0; tier < 3; tier++) s += arches(-600, 300 + tier * 230, 26, 130, 220, tier % 2 ? "#cdb38a" : "#d6bc94", "#8a7258");
    s += crowdDots(-600, 2800, 230, 290, 7, ["#b8402e", "#f2efe8", "#2f5f8f", "#c9a24a"]);
    s += [0, 1, 2, 3, 4, 5].map((i) => S.path(`M${-600 + i * 600},150 L${-300 + i * 600},150 L${-400 + i * 600},260 Z`, i % 2 ? "#e9dcc0" : "#c9653a", { opacity: 0.8 })).join("");
    s += S.rect(-1200, 1000, 4400, 160, "#bfa47a") + S.rect(-1200, 990, 4400, 14, "#8a7258");
    return s + plainGround("#e8cf9a", "#d8bc84");
  });
  R("ancient_greece", info("ancient Greece: Parthenon-style temple on a hill, olive trees, Aegean sea"), (P, ctx) => {
    let s = grad("#cfe2ee", "#eef3f4") + sea(ctx.T, 960, "#6f9fc4", "#9fc4dc") + hills("#d8cba6", 1010, 160, 11);
    s += temple(1000, 900, 980, 300, "#f4efe4", "#e6dccb");
    s += [180, 1820].map((x) => S.rect(x - 10, 900, 20, 400, "#7a6248") + S.circ(x - 40, 880, 80, "#8a9a6a") + S.circ(x + 40, 860, 70, "#9aaa78")).join("");
    return s + stoneFloor("#ece4d2", "#d8ceb8");
  });
  R("olympus", info("Mount Olympus / heaven: golden light, marble columns on clouds, divine glow", { float: false }), (P, ctx) => {
    let s = grad("#f6e6b8", "#fbf6ea");
    for (let i = 0; i < 14; i++) s += S.path(`M1000,200 L${-600 + i * 260},${-400} L${-500 + i * 260},${-400} Z`, "#fff6d6", { opacity: 0.25 });
    s += colRow(300, 1700, 6, 600, 1260, "#f6f2ea", "#e2c25a") + S.rect(250, 560, 1500, 50, "#efe8da") + S.path("M230,560 L1000,380 L1770,560 Z", "#f4eee2");
    s += clouds(ctx.T, "#ffffff", [1220, 1180, 1250]);
    let cl = "";
    for (let x = -1200; x < 3200; x += 140) cl += S.circ(x + Math.sin(ctx.T + x) * 6, G + 20, 110, "#ffffff");
    return s + S.rect(-1200, G, 4400, 1800, "#fbf8f2") + cl;
  });
  R("egypt_desert", info("ancient Egypt: pyramids, sphinx, golden dunes, palm trees, hot sun"), (P, ctx) => {
    let s = grad("#f2c98a", "#f8e6c0") + sun(1500, 420, 90, "#fff1c4");
    s += S.path("M200,1060 L640,560 L1080,1060 Z", "#e2b46e") + S.path("M640,560 L1080,1060 L760,1060 Z", "#c99a58");
    s += S.path("M1000,1080 L1300,740 L1600,1080 Z", "#e6bc78") + S.path("M1300,740 L1600,1080 L1400,1080 Z", "#cfa060");
    s += S.path("M1650,1100 L1660,980 Q1700,940 1760,960 L1780,1000 L1900,1000 Q1940,1010 1940,1100 Z", "#c99a58");
    s += S.path("M-1200,1120 Q-200,1000 600,1100 T2400,1080 L3200,1100 L3200,1300 L-1200,1300 Z", "#ebc888");
    s += palm(80, 0.8, P, ctx.T) + palm(1900, 0.7, P, ctx.T);
    return s + plainGround("#f0d29a", "#e2c088");
  });
  R("egypt_temple", info("ancient Egyptian temple hall: giant painted lotus columns, hieroglyphs, statues, torches"), (P, ctx) => {
    let s = bigRect("#d9b98a") + S.rect(-1200, 300, 4400, 1000, "#cfae7c");
    const r = rng(9);
    for (let y = 420; y < 1100; y += 70) for (let x = -400; x < 2600; x += 46) s += S.rect(x, y, 20 + r() * 14, 34, "#9a6a3a", { opacity: 0.35 });
    for (let i = 0; i < 6; i++) {
      const x = -100 + i * 440;
      s += S.rect(x - 70, 260, 140, 1040, "#e2c48a") + S.path(`M${x - 110},260 Q${x},180 ${x + 110},260 Z`, "#3f8f8a") + [400, 600, 800].map((y) => S.rect(x - 70, y, 140, 18, "#2f6f9f")).join("") +
        S.rect(x - 70, 620, 140, 18, "#c94a20");
    }
    s += S.g(FS.props.draw({ kind: "torch_wall", x: 520, y: 900 }, ctx), {}) + S.g(FS.props.draw({ kind: "torch_wall", x: 1480, y: 900 }, ctx), {});
    return s + stoneFloor("#d8b884", "#c4a06c");
  });
  R("ancient_china", info("ancient China / East Asia: pagoda roofs, red pillars, lanterns, bamboo, misty mountains"), (P, ctx) => {
    let s = grad("#e6e0d0", "#f2ecdc") + mountains("#b8c0b0", 1000, 5) + mountains("#a0aa98", 1060, 8);
    const pag = (x, y, w) => S.rect(x - w * 0.35, y, w * 0.7, 200, "#b8302a") + S.path(`M${x - w * 0.62},${y + 10} Q${x - w * 0.5},${y - 30} ${x},${y - 40} Q${x + w * 0.5},${y - 30} ${x + w * 0.62},${y + 10} Z`, "#2f4a3e") +
      S.rect(x - w * 0.3, y + 40, w * 0.6, 20, "#e2c25a");
    s += pag(1000, 780, 520) + pag(1000, 620, 380) + pag(1000, 500, 260);
    s += S.rect(500, 980, 1000, 40, "#8f2a2a") + [560, 760, 1240, 1440].map((x) => S.rect(x - 18, 1000, 36, 300, "#b8302a")).join("");
    s += [420, 1580].map((x, i) => S.line(x, 820, x, 900, "#3a2a20", 3) + S.ell(x, 930, 34, 42, "#d9402a", { opacity: 0.9 + 0.1 * Math.sin(ctx.T * 3 + i) })).join("");
    for (let i = 0; i < 6; i++) s += S.rect(80 + i * 40, 600 + (i % 2) * 40, 14, 700, "#7aa05a");
    return s + stoneFloor("#d8d0bc", "#c4bca6");
  });
  R("army_camp", info("military camp: rows of tents, wooden palisade, banners, campfire, hills"), (P, ctx) => {
    let s = grad("#dde4e2", "#ece8dc") + hills("#a8b48a", 1060, 140, 4);
    for (let i = 0; i < 6; i++) s += S.g(FS.props.draw({ kind: "tent", x: 150 + i * 340, y: 1150 + (i % 2) * 30 }, ctx), { transform: `translate(0,0)` });
    for (let x = -1200; x < 3200; x += 40) s += S.path(`M${x},1120 l14,-90 l14,90 Z`, "#8a6a45");
    s += S.g(FS.props.draw({ kind: "banner_standard", x: 1580, y: 1230 }, ctx), {});
    return s + plainGround("#b8b48a", "#a8a47a");
  });
  R("battlefield", info("battlefield: open field, smoke columns, distant armies, broken spears, grey sky"), (P, ctx) => {
    let s = grad("#b8bcc0", "#ddd8cc") + hills("#9aa080", 1080, 160, 6);
    for (let i = 0; i < 4; i++) { const x = 200 + i * 520, k = Math.sin(ctx.T * 0.6 + i) * 20; s += S.path(`M${x},1060 Q${x - 60 + k},800 ${x + 20},600 Q${x + 100 + k},800 ${x + 60},1060 Z`, "#8a8a8e", { opacity: 0.45 }); }
    s += crowdDots(-400, 2400, 1040, 1090, 13, ["#5a4a3e", "#6a5a4e", "#7a2e2e"]);
    s += [300, 700, 1500, 1750].map((x, i) => S.line(x, G + 40, x + 40 - i * 20, G - 140, "#6d4631", 6)).join("");
    return s + plainGround("#a8a07a", "#988f6a");
  });
  // ------------------------------------------------------------------ MEDIEVAL & ROYAL
  R("throne_room", info("royal throne room: stone walls, tall windows, red carpet, banners, throne, torches", { seat: "throne", seatY: 172 }), (P, ctx) => {
    let s = bigRect("#a8a094");
    for (let y = 300; y < G; y += 70) for (let x = -1200 + ((y / 70) % 2) * 60; x < 3200; x += 120) s += S.rect(x, y, 116, 66, "#b4ac9f", { rx: 3 });
    s += [420, 1580].map((x) => S.path(`M${x - 80},1000 L${x - 80},600 Q${x},480 ${x + 80},600 L${x + 80},1000 Z`, "#cfe0e6") + S.line(x, 520, x, 1000, "#7a7064", 6)).join("");
    s += [700, 1300].map((x) => S.rect(x - 70, 380, 140, 360, "#8f1f2e") + S.path(`M${x - 70},740 L${x},790 L${x + 70},740 Z`, "#8f1f2e") + S.circ(x, 520, 40, "#d9aa45")).join("");
    s += S.g(FS.props.draw({ kind: "torch_wall", x: 220, y: 900 }, ctx), {}) + S.g(FS.props.draw({ kind: "torch_wall", x: 1780, y: 900 }, ctx), {});
    s += stoneFloor("#9a9286", "#8a8276") + S.path(`M820,${G} L1180,${G} L1500,${G + 1600} L500,${G + 1600} Z`, "#9f1f2e");
    return s;
  });
  R("castle", info("medieval castle exterior: stone walls, towers with flags, gate, moat, green hills"), (P, ctx) => {
    let s = grad("#cfe0ea", "#eef2ec") + clouds(ctx.T) + hills("#8fb07a", 1120, 120, 2);
    const tower = (x, top) => S.rect(x - 90, top, 180, 1120 - top, "#b4ac9f") + [0, 1, 2, 3].map((i) => S.rect(x - 90 + i * 50, top - 40, 34, 44, "#b4ac9f")).join("") + S.path(`M${x - 100},${top} L${x},${top - 160} L${x + 100},${top} Z`, "#3f5f8f") + S.line(x, top - 160, x, top - 240, "#5a3a29", 5) + S.path(`M${x},${top - 240} l60,14 l-60,14 Z`, "#b8302a");
    s += S.rect(300, 640, 1400, 500, "#bcb4a6") + [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13].map((i) => S.rect(300 + i * 104, 600, 64, 44, "#bcb4a6")).join("");
    s += tower(300, 440) + tower(1700, 440) + tower(1000, 340);
    s += S.path("M880,1140 L880,900 Q1000,800 1120,900 L1120,1140 Z", "#4a3a2e") + S.rect(-1200, 1140, 4400, 60, "#6f9fc4");
    return s + plainGround("#9ab884", "#8aa874");
  });
  R("medieval_village", info("medieval village: timber-framed houses, thatched roofs, well, dirt road"), (P, ctx) => {
    let s = grad("#d8e4e6", "#efece0") + hills("#a8bc8a", 1080, 120, 21);
    const house = (x, w, h) => S.rect(x - w / 2, G - h, w, h, "#efe4cc") + S.path(`M${x - w / 2 - 30},${G - h} L${x},${G - h - w * 0.55} L${x + w / 2 + 30},${G - h} Z`, "#b8944a") +
      S.line(x - w / 2, G - h * 0.5, x + w / 2, G - h * 0.5, "#6d4631", 10) + S.line(x - w / 2 + 10, G - h, x + w / 2 - 10, G, "#6d4631", 8) + S.rect(x - 40, G - 160, 80, 160, "#6d4631");
    s += house(260, 340, 400) + house(1760, 360, 420) + house(1000, 260, 300);
    s += S.g(FS.props.draw({ kind: "well", x: 640, y: G }, ctx), {});
    return s + plainGround("#c8b48a", "#b8a47a");
  });
  R("palace_hall", info("Mughal / Islamic-style palace hall: scalloped arches, marble, carpets, lanterns, jali screens", { seat: "throne", seatY: 172 }), (P, ctx) => {
    let s = bigRect("#f2e8d6");
    for (let i = 0; i < 6; i++) {
      const x = -60 + i * 420;
      s += S.path(`M${x - 160},1100 L${x - 160},620 Q${x - 160},440 ${x},380 Q${x + 160},440 ${x + 160},620 L${x + 160},1100 Z`, "#e2d0b0") +
        S.path(`M${x - 120},1100 L${x - 120},640 Q${x - 120},500 ${x},450 Q${x + 120},500 ${x + 120},640 L${x + 120},1100 Z`, "#c9dfe0");
      for (let k = 0; k < 4; k++) s += S.circ(x - 60 + k * 40, 760, 12, "none", { stroke: "#d8c4a0", "stroke-width": 3 });
      s += S.line(x, 300, x, 520, "#7a5a2e", 3) + S.ell(x, 540, 20, 30, "#e2a43a", { opacity: 0.9 });
    }
    s += S.rect(-1200, 1100, 4400, 200, "#e6d4b2");
    s += stoneFloor("#efe2c8", "#e0d0b0") + S.path(`M760,${G} L1240,${G} L1600,${G + 1600} L400,${G + 1600} Z`, "#8f2a2e") + S.path(`M800,${G + 40} L1200,${G + 40}`, "none", { stroke: "#d9aa45", "stroke-width": 8 });
    return s;
  });
  // ------------------------------------------------------------------ SEA, NATURE & WILDERNESS
  R("pirate_ship", info("pirate ship deck: wooden planks, mast and sails, ropes, cannon, open sea"), (P, ctx) => {
    let s = grad("#9fc8e2", "#e6f0f2") + clouds(ctx.T) + sea(ctx.T, 1000, "#3f7fa8", "#9fd0e8");
    s += S.line(1000, 1300, 1000, -200, "#5a3a29", 30) + S.path(`M700,0 L1300,0 Q${1320 + Math.sin(ctx.T) * 20},350 1300,700 L700,700 Q${680 + Math.sin(ctx.T) * 20},350 700,0 Z`, "#f2e8d0") +
      S.line(560, 1150, 1000, -150, "#7a5a3a", 4) + S.line(1440, 1150, 1000, -150, "#7a5a3a", 4);
    s += S.rect(-1200, 1080, 4400, 60, "#6d4631") + [-1100, -900, -700, -500, -300, -100, 100, 300, 500, 700, 900, 1100, 1300, 1500, 1700, 1900, 2100, 2300].map((x) => S.rect(x, 1040, 20, 60, "#5a3a29")).join("");
    s += S.g(FS.props.draw({ kind: "cannon", x: 1600, y: G }, ctx), {});
    let d = S.rect(-1200, G, 4400, 1800, "#a8784a");
    for (let i = 1; i < 14; i++) d += S.line(-1200, G + Math.pow(i, 1.6) * 18, 3200, G + Math.pow(i, 1.6) * 18, "#8a5e38", 3);
    return s + d;
  });
  R("beach", info("tropical beach: turquoise sea, sand, palm trees, sun, gentle waves"), (P, ctx) => {
    let s = grad("#8fd0ea", "#e8f6f4") + sun(1600, 380, 80, "#fff1b8") + clouds(ctx.T) + sea(ctx.T, 940, "#3fb0c8", "#bfeef4");
    s += S.path(`M-1200,1160 Q0,${1130 + Math.sin(ctx.T * 1.5) * 10} 1200,1160 T3200,1160 L3200,1300 L-1200,1300 Z`, "#f4f8f6", { opacity: 0.8 });
    s += palm(200, 1, P, ctx.T) + palm(1820, 0.85, P, ctx.T);
    return s + plainGround("#f2dca8", "#e6cc94");
  });
  R("underwater", info("under the sea: blue water, light rays, seaweed, corals, bubbles (characters float)", { float: true }), (P, ctx) => {
    const T = ctx.T;
    let s = grad("#2f7fb0", "#1f4f80", -600, 1600);
    for (let i = 0; i < 8; i++) s += S.path(`M${200 + i * 260},-400 L${120 + i * 260},1300 L${180 + i * 260},1300 Z`, "#9fe0ff", { opacity: 0.08 });
    for (let i = 0; i < 9; i++) { const x = -200 + i * 300; s += S.path(`M${x},1300 Q${x + 40 + Math.sin(T + i) * 30},1100 ${x},900 Q${x - 30 + Math.sin(T * 1.3 + i) * 30},760 ${x + 10},640`, "none", { stroke: "#3f9f6a", "stroke-width": 18, "stroke-linecap": "round" }); }
    s += [300, 900, 1600].map((x, i) => S.circ(x, 1250, 70, ["#e8708a", "#f2a43a", "#c88aff"][i]) + S.circ(x + 50, 1220, 50, ["#f08aa0", "#f6b85a", "#d8a8ff"][i])).join("");
    for (let i = 0; i < 16; i++) { const y = 1300 - ((T * 90 + i * 140) % 1700); s += S.circ(200 + ((i * 337) % 1700), y, 6 + (i % 4) * 3, "#cfefff", { opacity: 0.6 }); }
    return s + plainGround("#d8c89a", "#c8b88a");
  });
  R("jungle", info("rainforest jungle: giant leaves, vines, deep greens, filtered light"), (P, ctx) => {
    let s = grad("#3f6f4a", "#7aa05a");
    for (let i = 0; i < 9; i++) s += S.rect(-300 + i * 340, 0, 40 + (i % 3) * 20, 1300, "#4a3a2a", { opacity: 0.6 });
    const leaf = (x, y, r, rot, c) => S.ell(x, y, r, r * 0.38, c, { transform: `rotate(${rot} ${x} ${y})` });
    for (let i = 0; i < 26; i++) s += leaf(-300 + ((i * 197) % 2600), 200 + ((i * 131) % 900), 160, (i * 37) % 180, i % 2 ? "#2f6f3a" : "#4f9a4a");
    s += [400, 900, 1500].map((x) => S.path(`M${x},-200 Q${x + 60 + Math.sin(ctx.T + x) * 20},400 ${x - 20},900`, "none", { stroke: "#3f7a3a", "stroke-width": 10 })).join("");
    for (let i = 0; i < 12; i++) s += leaf(-200 + i * 240, 1260, 180, -20 + (i % 3) * 20, "#2f6a34");
    return s + plainGround("#5a7a3a", "#4a6a2a");
  });
  R("forest", info("forest: pine and oak trees in layers, soft light, dirt path, ferns"), (P, ctx) => {
    let s = grad("#cfe4dc", "#eef2e8") + hills("#9fbf9a", 1000, 140, 9);
    for (let i = 0; i < 14; i++) s += pine(-300 + i * 220, 1100, 0.9, "#6f9a7a");
    for (let i = 0; i < 8; i++) s += pine(-200 + i * 380 + (i % 2) * 60, G, 1.5, "#3f6c59");
    s += tree(P, 1700, G - 20, 1, ctx.T);
    return s + plainGround("#8aa86a", "#7a985a") + S.path(`M820,${G} L1180,${G} L1600,${G + 1600} L400,${G + 1600} Z`, "#c8ac80");
  });
  R("desert", info("desert: rolling dunes, cactus, hot sun, heat haze (also Wild West, Arabia)"), (P, ctx) => {
    let s = grad("#f2c890", "#fae8c8") + sun(500, 400, 90, "#fff4c8");
    s += S.path("M-1200,1060 Q0,920 800,1060 T2600,1040 L3200,1060 L3200,1300 L-1200,1300 Z", "#ebc285") + S.path("M-1200,1160 Q400,1060 1400,1160 T3200,1150 L3200,1300 L-1200,1300 Z", "#e2b474");
    s += S.g(FS.props.draw({ kind: "cactus", x: 260, y: G - 20 }, ctx), {}) + S.g(FS.props.draw({ kind: "cactus", x: 1760, y: G - 10 }, ctx), { transform: "" });
    return s + plainGround("#f0d29a", "#e2c088");
  });
  R("snow_mountains", info("snowy mountains: white peaks, snow-covered pines, cold blue sky, snow ground"), (P, ctx) => {
    let s = grad("#bcd6ea", "#eef4f8") + mountains("#9fb4c8", 1060, 4, true) + mountains("#b8c8d8", 1120, 12, true);
    for (let i = 0; i < 9; i++) s += pine(-300 + i * 340, G, 1.2, "#3f6c59", true);
    return s + plainGround("#f4f7fa", "#e2e8ee");
  });
  R("cave", info("cave: dark rock walls, stalactites, glowing crystals, torch light"), (P, ctx) => {
    let s = bigRect("#3a3530") + S.ell(1000, 700, 1300, 700, "#4f4840");
    for (let i = 0; i < 16; i++) { const x = -300 + i * 180, h = 120 + (i * 53) % 200; s += S.path(`M${x - 40},0 L${x},${h + 100} L${x + 40},0 Z`, "#2b2622"); }
    s += S.g(FS.props.draw({ kind: "crystal", x: 300, y: G }, ctx), {}) + S.g(FS.props.draw({ kind: "crystal", x: 1720, y: G }, ctx), {});
    s += S.circ(1000, 800, 600, "#ffb86a", { opacity: 0.08 });
    return s + plainGround("#5a524a", "#4a443e");
  });
  R("farm", info("farm: red barn, wooden fence, crop rows, haystack, sunny fields"), (P, ctx) => {
    let s = grad("#a8d4ea", "#eef4ea") + clouds(ctx.T) + hills("#a8c47a", 1040, 120, 5);
    s += S.rect(1300, 700, 500, 440, "#b8402e") + S.path("M1260,700 L1550,480 L1840,700 Z", "#8a2e22") + S.rect(1450, 900, 200, 240, "#7a2a20") + S.path("M1450,900 L1650,1140 M1650,900 L1450,1140", "none", { stroke: "#f2efe8", "stroke-width": 8 });
    s += S.g(FS.props.draw({ kind: "haystack", x: 380, y: 1150 }, ctx), {}) + S.g(FS.props.draw({ kind: "fence", x: 700, y: 1180 }, ctx), {});
    return s + plainGround("#9ab86a", "#8aa85a");
  });
  R("riverside", info("riverside village (Bengal style): calm river, wooden boat, palm and banana trees, green fields"), (P, ctx) => {
    let s = grad("#cfe6ee", "#f4f2e6") + clouds(ctx.T) + S.rect(-1200, 900, 4400, 160, "#8fbf6a");
    s += sea(ctx.T, 1000, "#7fb4c8", "#bfe0ea") + S.g(FS.props.draw({ kind: "boat", x: 1300, y: 1050 + Math.sin(ctx.T) * 6 }, ctx), {});
    s += palm(160, 0.9, P, ctx.T) + palm(1880, 0.8, P, ctx.T);
    s += S.rect(400, 980, 260, 120, "#c9a06a") + S.path("M370,990 L530,880 L690,990 Z", "#8a6a3a");
    return s + plainGround("#a8c47a", "#98b46a");
  });
  R("prehistoric", info("prehistoric world: smoking volcano, giant ferns, rocks, primeval sky (dinosaurs, cavemen)"), (P, ctx) => {
    let s = grad("#e8b48a", "#f2dcb8") + S.path("M500,1100 L900,500 L1000,520 L1400,1100 Z", "#6a5a4a") + S.path("M880,520 L920,470 L980,480 L1020,520 Z", "#d0402a");
    for (let i = 0; i < 4; i++) { const k = Math.sin(ctx.T * 0.7 + i) * 20; s += S.circ(940 + k + i * 30, 400 - i * 90, 60 + i * 20, "#8a8a8e", { opacity: 0.45 }); }
    for (let i = 0; i < 8; i++) { const x = -100 + i * 300; s += [-60, -20, 20, 60].map((r) => S.ell(x, 1200, 160, 30, "#4f8a4a", { transform: `rotate(${r - 90} ${x} 1260)` })).join(""); }
    return s + plainGround("#a89a6a", "#988a5a");
  });
  // ------------------------------------------------------------------ SPACE & FUTURE
  R("space", info("outer space: stars, a big planet, a distant galaxy (characters float)", { float: true }), (P, ctx) => {
    let s = bigRect("#0d1024") + stars(4, ctx.T, 140, -800, 2200);
    s += S.circ(1600, 500, 260, "#3f6fbf") + S.path("M1380,420 Q1600,380 1820,480 M1400,560 Q1600,520 1840,600", "none", { stroke: "#7fb0ff", "stroke-width": 26, opacity: 0.5 }) + S.ell(1600, 500, 420, 60, "none", { stroke: "#d8c49a", "stroke-width": 10, opacity: 0.7 });
    s += S.ell(300, 300, 160, 50, "#c8a2ff", { opacity: 0.18, transform: "rotate(-20 300 300)" });
    return s;
  });
  R("spaceship", info("spaceship bridge: metal panels, glowing consoles, big round window with stars"), (P, ctx) => {
    const T = ctx.T;
    let s = bigRect("#2b3040") + S.circ(1000, 620, 340, "#0d1024") + stars(8, T, 50, 300, 940).replace(/<circle/g, "<circle") + S.circ(1000, 620, 340, "none", { stroke: "#5a6478", "stroke-width": 40 });
    for (let i = 0; i < 6; i++) s += S.rect(-200 + i * 420, 200, 380, 900, "none", { stroke: "#3a4256", "stroke-width": 6 });
    s += S.rect(200, 1060, 1600, 120, "#3a4256", { rx: 16 }) + [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map((i) => S.rect(260 + i * 128, 1090, 80, 20, ["#4fe3ff", "#ff6b4a", "#ffd23f", "#7fffa0"][i % 4], { opacity: 0.5 + 0.5 * Math.abs(Math.sin(T * 2 + i)) })).join("");
    let fl = S.rect(-1200, G, 4400, 1800, "#3a4256");
    for (let i = -10; i <= 10; i++) fl += S.line(1000 + i * 100, G, 1000 + i * 300, G + 1600, "#4a5468", 3);
    return s + fl;
  });
  R("alien_planet", info("alien planet: purple sky, two moons, glowing mushroom plants, crater ground"), (P, ctx) => {
    let s = grad("#4a2f6a", "#c87aa8") + stars(2, ctx.T, 40, -400, 700) + S.circ(400, 380, 120, "#f2d8ff") + S.circ(1650, 260, 70, "#9fffe0", { opacity: 0.9 });
    s += hills("#6a3f7f", 1080, 200, 17);
    for (let i = 0; i < 7; i++) { const x = -100 + i * 340; s += S.rect(x - 12, 960, 24, 340, "#cfa8e8") + S.ell(x, 960, 90, 50, ["#7fffd0", "#ff9ad8", "#ffd27f"][i % 3], { opacity: 0.85 + 0.15 * Math.sin(ctx.T * 2 + i) }); }
    return s + plainGround("#8a5aa0", "#7a4a90") + [400, 1500].map((x) => S.ell(x, G + 120, 160, 30, "#6a3f80")).join("");
  });
  R("future_city", info("futuristic city: sleek glass towers, flying cars, hologram signs, clean plaza"), (P, ctx) => {
    const T = ctx.T;
    let s = grad("#9fd0f0", "#e8f4fa");
    const r = rng(29);
    for (let x = -600; x < 2800; x += 200 + r() * 120) { const h = 500 + r() * 700, w = 120 + r() * 90; s += S.rect(x, G - h, w, h, ["#cfe0ea", "#b8d0e0", "#dce8f0"][Math.floor(r() * 3)], { rx: 30 }) + S.rect(x + w * 0.4, G - h, w * 0.12, h, "#ffffff", { opacity: 0.5 }); }
    s += [0, 1, 2].map((i) => S.g(FS.props.draw({ kind: "flying_car", x: ((T * 120 + i * 900) % 3200) - 600, y: 400 + i * 160 }, ctx), {})).join("");
    s += S.rect(700, 540, 300, 140, "#4fe3ff", { opacity: 0.2, rx: 10 }) + S.rect(-1200, G - 60, 4400, 60, "#cfdce4");
    return s + plainGround("#e2eaee", "#cfd8de");
  });
  R("cyber_street", info("cyberpunk street at night: neon signs, rain, wet reflective street, dark towers"), (P, ctx) => {
    const T = ctx.T;
    let s = grad("#120f24", "#2b2346");
    const r = rng(41);
    for (let x = -600; x < 2800; x += 230) { const h = 600 + r() * 600; s += S.rect(x, G - h, 210, h, "#1d1a30"); for (let y = G - h + 40; y < G - 80; y += 60) s += S.rect(x + 20 + r() * 120, y, 40, 16, ["#ff3d9a", "#4fe3ff", "#ffd23f"][Math.floor(r() * 3)], { opacity: 0.3 + 0.4 * r() }); }
    s += [[300, 700, "#ff3d9a"], [1400, 600, "#4fe3ff"], [1800, 820, "#ffd23f"]].map(([x, y, c], i) => S.rect(x, y, 220, 70, "none", { stroke: c, "stroke-width": 8, rx: 10, opacity: 0.7 + 0.3 * Math.sin(T * 5 + i) })).join("");
    for (let i = 0; i < 70; i++) { const x = (i * 97) % 2600 - 300, y = ((T * 900 + i * 173) % 1700) - 300; s += S.line(x, y, x - 10, y + 40, "#9fb8ff", 2, { opacity: 0.4 }); }
    return s + plainGround("#1d1a30", "#2b2346") + S.rect(-1200, G + 40, 4400, 300, "#ff3d9a", { opacity: 0.06 });
  });
  R("lab", info("science lab: benches with beakers, machines with lights, whiteboard with formulas"), (P, ctx) => {
    let s = bigRect("#e4ecee") + S.rect(250, 480, 700, 380, "#fbfcfc", { stroke: "#b8c4c8", "stroke-width": 8 });
    s += `<text x="600" y="660" text-anchor="middle" font-size="64" fill="#2f4f8f" font-family="Lora,serif" opacity="0.7">E = mc²</text>`;
    s += S.rect(1200, 500, 360, 560, "#9aa8b0", { rx: 16 }) + [0, 1, 2, 3].map((i) => S.circ(1280 + i * 70, 600, 18, ["#4fe3ff", "#ff6b4a", "#ffd23f", "#7fffa0"][i], { opacity: 0.5 + 0.5 * Math.abs(Math.sin(ctx.T * 2 + i)) })).join("");
    s += floor(P, "#dce4e6", "#cbd4d6");
    return s;
  }, (P, ctx) => S.rect(250, G - 220, 1500, 22, "#cfd8dc", { rx: 4 }) + S.rect(270, G - 200, 1460, 200, "#b8c4c8") +
    [400, 520, 1300, 1450].map((x, i) => S.g(FS.props.draw({ kind: "potion", x, y: G - 222 }, ctx), {})).join(""));
  R("courtroom", info("courtroom: high judge's bench, wood panels, witness stand, gallery"), (P, ctx) => {
    let s = bigRect("#c8a87a");
    for (let x = -1200; x < 3200; x += 160) s += S.rect(x + 10, 400, 140, 600, "#b8945e", { rx: 6 });
    s += S.rect(700, 760, 600, 340, "#7a5232") + S.rect(680, 740, 640, 30, "#8a5e38") + S.circ(1000, 560, 80, "#d9aa45", { opacity: 0.85 }) + FS.props.worldIcon("scale", 1000, 560, 110, "#6d4631");
    return s + floor(P, "#b89a70", "#a88a60");
  });
  R("library", info("library: tall bookshelves full of colourful books, ladder, reading table, lamps"), (P, ctx) => {
    let s = bigRect("#d8c8aa");
    const r = rng(5);
    for (let x = -400; x < 2600; x += 360) { s += S.rect(x, 300, 320, 1000, "#7a5232"); for (let y = 340; y < 1260; y += 120) { s += S.rect(x + 10, y + 96, 300, 14, "#5a3a29"); for (let bx = x + 16; bx < x + 300; bx += 22) s += S.rect(bx, y + 96 - 60 - r() * 30, 18, 60 + r() * 30, ["#8f2a2e", "#2f4f8f", "#3f7f4a", "#c9a24a", "#6a4f7f"][Math.floor(r() * 5)]); } }
    return s + floor(P, "#b89a70", "#a88a60");
  });
  R("bazaar", info("busy market / bazaar: stalls with colourful awnings, fruit crates, hanging lanterns, crowd"), (P, ctx) => {
    let s = grad("#e8dcc4", "#f2ead8") + buildings(P, 33, 300);
    const stall = (x, c) => S.rect(x - 160, 920, 320, 260, "#b8945e") + FS.sets.helpers.awning(P, x - 180, 840, 360, 6, c, "#f4ecdd", 80) +
      [0, 1, 2].map((i) => S.circ(x - 90 + i * 90, 1180, 36, ["#d0402a", "#f2a43a", "#7fb04a"][i])).join("");
    s += stall(300, "#c94a20") + stall(1000, "#2f6f9f") + stall(1700, "#3f8f5a");
    return s + plainGround("#d8c49a", "#c8b48a");
  });
  R("wild_west", info("Wild West town: saloon facades, desert dust, hitching post, cactus, big sky"), (P, ctx) => {
    let s = grad("#f2c890", "#fbe8c8") + sun(1700, 380, 70, "#fff4c8") + hills("#d8a874", 1060, 160, 8);
    const facade = (x, w, h, c, label) => S.rect(x, G - h, w, h, c) + S.rect(x - 10, G - h - 60, w + 20, 70, shade(c, -0.08)) + S.rect(x + w * 0.2, G - 260, w * 0.6, 260, "#5a3a29") + S.rect(x, G - 320, w, 30, "#8a5a32") +
      (label ? `<text x="${x + w / 2}" y="${G - h - 14}" text-anchor="middle" font-size="44" font-weight="700" fill="#f4e6c8" font-family="Lora,serif">${label}</text>` : "");
    s += facade(80, 420, 620, "#b8742f", "SALOON") + facade(1500, 420, 560, "#a8643a", "BANK") + facade(1000 - 160, 320, 480, "#c88a4a", "");
    return s + plainGround("#e2c088", "#d2b078");
  });
  R("stage", info("theatre / comedy stage: red velvet curtains, spotlights, wooden stage floor (talk shows, concerts)"), (P, ctx) => {
    let s = bigRect("#2b1d22");
    for (let i = 0; i < 12; i++) s += S.rect(-200 + i * 70, -400, 70, 1700, i % 2 ? "#8f1f2e" : "#a3283a");
    for (let i = 0; i < 12; i++) s += S.rect(1360 + i * 70, -400, 70, 1700, i % 2 ? "#8f1f2e" : "#a3283a");
    s += S.path("M-400,-100 Q1000,400 2400,-100 L2400,-400 L-400,-400 Z", "#a3283a") + S.path("M1000,-300 L500,1300 L1500,1300 Z", "#fff2c8", { opacity: 0.16 });
    let fl = S.rect(-1200, G, 4400, 1800, "#a8784a");
    for (let i = -20; i <= 20; i++) fl += S.line(1000 + i * 60, G, 1000 + i * 220, G + 1600, "#8a5e38", 3);
    return s + fl;
  });
  R("news_studio", info("TV news / explainer studio: anchor desk, big screen with a globe, blue lights"), (P, ctx) => {
    let s = grad("#1f3f6a", "#2f5f8f") + S.rect(500, 300, 1000, 600, "#0f2a4a", { rx: 20 }) + S.circ(1000, 600, 220, "#3f7fbf") + S.path("M820,560 q80,-40 140,0 q60,40 120,0 M840,660 q100,30 200,0", "none", { stroke: "#7fbf7f", "stroke-width": 30, opacity: 0.8 });
    s += [0, 1, 2, 3, 4].map((i) => S.rect(-300 + i * 120, 200, 60, 900, "#4fa3ff", { opacity: 0.08 })).join("");
    return s + floor(P, "#24344a", "#2f4058");
  }, (P, ctx) => S.path(`M600,${G - 240} L1400,${G - 240} L1460,${G} L540,${G} Z`, "#e8eef4") + S.rect(560, G - 260, 880, 26, "#c94a20", { rx: 6 }));
  R("sports_field", info("stadium / sports field: green pitch with lines, stands full of fans, floodlights"), (P, ctx) => {
    let s = grad("#9fc8e8", "#e8f2f6") + S.rect(-1200, 600, 4400, 460, "#5a6478") + crowdDots(-1200, 3200, 640, 1040, 19, ["#d0402a", "#f2efe8", "#2f5f8f", "#e2c25a", "#3f8f5a"]);
    s += [200, 1800].map((x) => S.rect(x - 10, 100, 20, 500, "#8a9096") + S.rect(x - 70, 60, 140, 60, "#e8eef0")).join("");
    let fl = S.rect(-1200, 1060, 4400, 2000, "#5faa4a");
    for (let i = 0; i < 10; i++) fl += S.rect(-1200, 1060 + i * 120, 4400, 60, "#6ab855", { opacity: 0.6 });
    return s + fl + S.line(-1200, G + 200, 3200, G + 200, "#f2f6f2", 8);
  });
  R("trenches", info("World War trench: dug earth walls, sandbags, barbed wire, smoky grey sky"), (P, ctx) => {
    let s = grad("#9aa0a0", "#c8c4b8");
    for (let i = 0; i < 3; i++) { const k = Math.sin(ctx.T * 0.5 + i) * 20; s += S.circ(400 + i * 600 + k, 500, 160, "#8a8a8e", { opacity: 0.3 }); }
    s += S.rect(-1200, 760, 4400, 540, "#7a6a50");
    for (let x = -1200; x < 3200; x += 110) s += S.ell(x, 760, 60, 32, "#b8a47a") + S.ell(x + 55, 724, 60, 32, "#c8b48a");
    s += S.path("M-1200,700 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30 l60,-30 l60,30", "none", { stroke: "#4a4a4e", "stroke-width": 4 });
    for (let x = -1200; x < 3200; x += 70) s += S.rect(x, 800, 12, 500, "#6a5a40");
    return s + plainGround("#6a5a40", "#5a4a30");
  });
})();
