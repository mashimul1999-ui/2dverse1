/*
 * Sets (backgrounds). Each set draws a full flat-illustration environment around world x=1000,
 * with the floor at y=1300 and knows where its table, counter and seats are, so characters and props
 * land in the right place automatically.
 *
 *   back(set, ctx)  - everything behind the characters
 *   mid(set, ctx)   - furniture between background and characters (tables are drawn in front, see front)
 *   front(set, ctx) - things in front of the characters (table tops, foreground plants)
 */
(function () {
  const { shade, S, f, esc, rng, hash } = FS.util;
  const sets = (FS.sets = {});
  const G = 1300;

  const INFO = {
    tea_stall: { slots: { left: 795, right: 1205, center: 1000, far_left: 560, far_right: 1500 }, table: { x: 1000, w: 380, h: 214 }, seat: "stool", seatY: 168, label: "street tea stall / roadside cafe" },
    kitchen: { slots: { left: 800, right: 1100, center: 950 }, counter: { x: 1330, h: 300 }, label: "kitchen with tiles, shelves and a stove counter" },
    event_hall: { slots: { left: 860, right: 1300, center: 1080, far_left: 640, far_right: 1500 }, label: "event / wedding / party hall with garland arch and a banner" },
    living_room: { slots: { left: 820, right: 1200, center: 1000 }, seat: "sofa", seatY: 150, table: { x: 760, w: 150, h: 150 }, label: "living room with sofa, window and pictures" },
    study_night: { slots: { left: 900, right: 1240, center: 1060 }, table: { x: 1180, w: 420, h: 220 }, seat: "chair", seatY: 172, dark: true, label: "study room at night with desk lamp and window moon" },
    office: { slots: { left: 820, right: 1200, center: 1000 }, table: { x: 1000, w: 460, h: 220 }, seat: "chair", seatY: 172, label: "office with desks, computer and window blinds" },
    classroom: { slots: { left: 760, right: 1260, center: 1000 }, table: { x: 1300, w: 300, h: 210 }, seat: "chair", seatY: 168, label: "classroom with board and desks" },
    shop: { slots: { left: 820, right: 1240, center: 1000 }, counter: { x: 1300, h: 260 }, label: "small shop / grocery with shelves and counter" },
    street: { slots: { left: 800, right: 1200, center: 1000, far_left: 520, far_right: 1480 }, label: "city street with buildings, lamp post and pavement" },
    park: { slots: { left: 800, right: 1200, center: 1000 }, seat: "bench", seatY: 150, label: "park with trees, bench and grass" },
    bedroom: { slots: { left: 800, right: 1200, center: 1000 }, seat: "bed", seatY: 160, label: "bedroom with bed, window and lamp" },
    village: { slots: { left: 800, right: 1200, center: 1000, far_left: 560, far_right: 1480 }, label: "village with huts, palm trees and fields" },
    restaurant: { slots: { left: 800, right: 1200, center: 1000 }, table: { x: 1000, w: 380, h: 214 }, seat: "chair", seatY: 168, label: "restaurant / cafe with hanging lamps and tables" },
    clinic: { slots: { left: 800, right: 1200, center: 1000 }, table: { x: 1240, w: 320, h: 210 }, seat: "chair", seatY: 168, label: "doctor's clinic / hospital room" },
    rooftop: { slots: { left: 800, right: 1200, center: 1000 }, label: "rooftop at sunset with city skyline" },
    paper: { slots: {}, label: "plain warm paper (for graphics and big text)" },
    dark: { slots: {}, dark: true, label: "dark charcoal background (dramatic text)" },
    maroon: { slots: {}, dark: true, label: "deep maroon card (book title, final lesson)" },
    night_plain: { slots: {}, dark: true, label: "plain night blue" }
  };
  sets.NAMES = Object.keys(INFO);
  sets.info = (name) => INFO[name] || INFO.paper;
  sets.INFO = INFO;

  const bigRect = (fill) => S.rect(-1200, -1600, 4400, 5000, fill);

  function floor(P, color, line, opts = {}) {
    let s = S.rect(-1200, G, 4400, 1800, color || P.floor);
    const ln = line || P.floorLine;
    if (opts.tiles !== false) {
      for (let i = 1; i < 16; i++) { const y = G + Math.pow(i, 1.55) * 16; s += S.line(-1200, y, 3200, y, ln, 3); }
      for (let i = -14; i <= 14; i++) { const x0 = 1000 + i * 150; s += S.line(1000 + i * 60, G, x0 + i * 140, G + 1600, ln, 3); }
    }
    s += S.rect(-1200, G - 4, 4400, 8, shade(color || P.floor, -0.05));
    return s;
  }

  function buildings(P, seed, y0 = 160, opts = {}) {
    const r = rng(seed);
    let s = "", x = -400;
    while (x < 2400) {
      const w = 180 + r() * 220, top = y0 + r() * 380, c = r() > 0.5 ? P.building : P.building2;
      s += S.rect(x, top, w, G - top + 4, c);
      s += S.rect(x, top - 18, w, 18, shade(c, -0.05));
      const cols = Math.max(2, Math.floor(w / 72)), gap = w / cols;
      for (let yy = top + 46; yy < G - 80; yy += 92) {
        for (let c2 = 0; c2 < cols; c2++) {
          const lit = opts.night && r() > 0.55;
          s += S.rect(x + c2 * gap + gap * 0.28, yy, gap * 0.44, 50, lit ? "#f2c96b" : P.window, { rx: 3, opacity: lit ? 0.9 : 1 });
        }
      }
      x += w + 10 + r() * 30;
    }
    return s;
  }

  function tree(P, x, y, k = 1, T = 0) {
    const sw = Math.sin(T * 0.8 + x) * 3;
    return S.rect(x - 11 * k, y - 400 * k, 22 * k, 400 * k, P.trunk, { rx: 8 }) +
      S.line(x, y - 260 * k, x - 70 * k, y - 340 * k, P.trunk, 12 * k) +
      S.circ(x - 70 * k + sw, y - 470 * k, 150 * k, P.tree) + S.circ(x + 40 * k + sw, y - 560 * k, 120 * k, P.tree2) +
      S.circ(x - 110 * k + sw, y - 340 * k, 100 * k, P.tree2) + S.circ(x + 20 * k + sw, y - 400 * k, 110 * k, P.tree);
  }

  function shelfJars(P, x, y, w, seed) {
    const r = rng(seed);
    let s = S.rect(x, y, w, 12, P.wood);
    const n = Math.floor(w / 105);
    for (let i = 0; i < n; i++) {
      const jx = x + 20 + i * (w - 40) / n, fill = ["#e2a43e", "#c9773a", "#e8c35a", "#d98a4a"][Math.floor(r() * 4)];
      s += S.rect(jx, y - 92, 74, 92, "rgba(255,255,255,0.55)", { rx: 12, stroke: "#e5ddcf", "stroke-width": 3 });
      s += S.rect(jx + 6, y - 50 - r() * 18, 62, 46, fill, { rx: 8 });
      s += S.rect(jx + 8, y - 104, 58, 16, P.accent, { rx: 5 });
    }
    return s;
  }

  function wallTiles(P, x0, y0, x1, y1, size = 90, color) {
    let s = S.rect(x0, y0, x1 - x0, y1 - y0, color || P.tile);
    for (let x = x0; x <= x1; x += size) s += S.line(x, y0, x, y1, shade(color || P.tile, -0.07), 3);
    for (let y = y0; y <= y1; y += size) s += S.line(x0, y, x1, y, shade(color || P.tile, -0.07), 3);
    return s;
  }

  function awning(P, x, y, w, n, c1, c2, h = 110) {
    let s = "";
    const sw = w / n;
    for (let i = 0; i < n; i++) {
      const c = i % 2 ? c2 : c1, xx = x + i * sw;
      s += S.path(`M${f(xx)},${f(y)} L${f(xx + sw)},${f(y)} L${f(xx + sw)},${f(y + h)} Q${f(xx + sw / 2)},${f(y + h + sw * 0.55)} ${f(xx)},${f(y + h)} Z`, c);
    }
    return s;
  }

  function garland(P, x, y0, y1) {
    let s = "";
    for (let y = y0, i = 0; y < y1; y += 30, i++) s += S.circ(x + (i % 2 ? 3 : -3), y, 15, i % 3 === 0 ? "#e2a43e" : i % 3 === 1 ? "#d9622b" : "#c98a3a");
    return s;
  }

  function sofa(P, x) {
    return S.rect(x - 300, G - 300, 600, 170, "#8a5a3c", { rx: 40 }) + S.rect(x - 330, G - 190, 660, 120, "#7a4e33", { rx: 30 }) +
      S.rect(x - 360, G - 230, 80, 200, "#6d4631", { rx: 30 }) + S.rect(x + 280, G - 230, 80, 200, "#6d4631", { rx: 30 }) +
      S.rect(x - 250, G - 250, 120, 110, "#b8402e", { rx: 18, transform: `rotate(-8 ${x - 190} ${G - 195})` }) +
      S.rect(x - 280, G - 70, 20, 70, "#3a2a20") + S.rect(x + 260, G - 70, 20, 70, "#3a2a20");
  }

  function windowFrame(P, x, y, w, h, inner, opts = {}) {
    let s = S.rect(x - 14, y - 14, w + 28, h + 28, opts.frame || "#f7f3ec", { rx: 6 }) + S.rect(x, y, w, h, inner);
    s += S.line(x + w / 2, y, x + w / 2, y + h, opts.frame || "#f7f3ec", 10) + S.line(x, y + h / 2, x + w, y + h / 2, opts.frame || "#f7f3ec", 10);
    return s;
  }

  // ------------------------------------------------------------------ back layers
  const BACK = {
    tea_stall(P, ctx) {
      let s = bigRect(P.sky) + buildings(P, 11, 150);
      s += S.path("M-300,610 Q600,660 1700,600", "none", { stroke: "#9b9184", "stroke-width": 3 }) + S.path("M-300,660 Q700,700 1800,650", "none", { stroke: "#9b9184", "stroke-width": 3 });
      s += tree(P, 600, G - 60, 1.0, ctx.T);
      s += floor(P);
      // stall
      const sx = 1150, sw = 900, top = 740;
      s += S.rect(sx, top, sw, G - top + 30, P.teal) + S.rect(sx + 40, top + 70, sw - 40, 420, "#f2ecdf");
      s += awning(P, sx + 40, top + 70, sw - 40, 8, P.orange, P.cream, 80);
      s += shelfJars(P, sx + 50, top + 300, sw - 60, 5) + shelfJars(P, sx + 50, top + 440, sw - 60, 9);
      s += S.rect(sx, top + 490, sw, 40, shade(P.teal, 0.08)) + S.rect(sx, top, sw, 70, shade(P.teal, -0.06));
      s += S.g(FS.props.draw({ kind: "kettle", x: 1380, y: top + 490 }, ctx), {});
      s += S.rect(sx + 40, top + 540, sw - 40, 6, shade(P.teal, -0.15));
      return s;
    },
    kitchen(P, ctx) {
      let s = bigRect(P.wall) + wallTiles(P, -1200, 300, 3200, G, 110, "#ece6db");
      s += S.rect(-1200, -1600, 4400, 1900, P.wall);
      s += shelfJars(P, 300, 650, 1400, 3);
      s += windowFrame(P, 400, 770, 300, 260, "#cfe3e6");
      s += floor(P, "#e2dbcd");
      // counter
      s += S.rect(1170, G - 300, 1030, 300, P.teal) + S.rect(1150, G - 316, 1070, 24, shade(P.teal, 0.1), { rx: 4 });
      s += S.rect(1210, G - 260, 200, 210, shade(P.teal, -0.08), { rx: 8 }) + S.rect(1440, G - 260, 200, 210, shade(P.teal, -0.08), { rx: 8 });
      s += S.rect(1440, G - 330, 180, 20, "#3a3434", { rx: 6 });
      return s;
    },
    event_hall(P, ctx) {
      let s = bigRect(P.wall2);
      s += S.rect(-1200, 300, 4400, 1000, "#e3e1dc");
      s += S.rect(-1200, -1600, 4400, 1900, P.wall2);
      s += awning(P, -400, 300, 2800, 22, "#8a5a3c", P.cream, 150);
      // garland arch + sign
      const ax0 = 1140, ax1 = 1640;
      s += garland(P, ax0, 760, G) + garland(P, ax1, 760, G);
      s += S.rect(ax0 - 30, 690, ax1 - ax0 + 60, 90, "#f7f4ee", { stroke: "#8a8178", "stroke-width": 4 });
      const sign = (ctx.spec.set || {}).sign || "";
      if (sign) s += `<text x="${(ax0 + ax1) / 2}" y="752" text-anchor="middle" font-size="46" font-weight="600" fill="${P.ink}" font-family="Hind Siliguri, Noto Sans Bengali, sans-serif">${esc(sign)}</text>`;
      if ((ctx.spec.set || {}).balloons !== false) s += S.g(FS.props.draw({ kind: "balloons", x: 300, y: 820 }, ctx), {});
      s += floor(P, "#dcdad4", "#cfccc4");
      // guests in the background (small, simple)
      const r = rng(31);
      for (let i = 0; i < 4; i++) {
        const gx = 140 + i * 150;
        s += S.rect(gx - 40, G - 130, 80, 12, "#4a3a34") + S.line(gx - 34, G - 120, gx - 34, G, "#3a2a24", 6) + S.line(gx + 34, G - 120, gx + 34, G, "#3a2a24", 6) + S.rect(gx - 44, G - 260, 12, 140, "#4a3a34");
        s += FS.rig.draw({ id: "guest" + i, _x: gx, _facing: 1, _seed: 900 + i, pose: "sit", seat: "none", _seatY: 136, scale: 0.78,
          look: { skin: ["brown", "tan", "deep", "medium"][i], top_color: ["maroon", "slate", "olive", "mustard"][i], hair: i % 2 ? "bun" : "short", gender: i % 2 ? "female" : "male", top: i % 2 ? "saree" : "shirt" } },
          Object.assign({}, ctx, { spec: Object.assign({}, ctx.spec, { mouth: [] }) }));
        void r;
      }
      return s;
    },
    living_room(P, ctx) {
      let s = bigRect("#cfe0d6") + S.rect(-1200, G - 120, 4400, 120, "#bcd2c6");
      s += windowFrame(P, 300, 640, 260, 360, "#e8f1f2") + S.rect(250, 600, 70, 480, "#b8402e", { rx: 10 }) + S.rect(540, 600, 70, 480, "#b8402e", { rx: 10 }) + S.rect(230, 590, 400, 22, P.wood, { rx: 8 });
      s += S.g(FS.props.draw({ kind: "frame", x: 1250, y: 760 }, ctx), {});
      s += floor(P, "#e9e2d4");
      s += sofa(P, 1240);
      // side table with a book
      s += S.rect(690, G - 150, 140, 16, P.wood, { rx: 4 }) + S.rect(704, G - 140, 12, 140, P.wood2) + S.rect(804, G - 140, 12, 140, P.wood2);
      s += S.rect(712, G - 176, 80, 26, "#b8402e", { rx: 3 });
      return s;
    },
    study_night(P, ctx) {
      const T = ctx.T;
      let s = bigRect("#2c3150") + S.rect(-1200, G - 140, 4400, 140, "#252a44");
      s += windowFrame(P, 760, 560, 360, 380, "#1a1d33", { frame: "#20243b" });
      s += S.circ(1030, 650, 34, "#f4ecd4") + S.circ(1046, 640, 30, "#1a1d33");
      const r = rng(5);
      for (let i = 0; i < 14; i++) s += S.circ(780 + r() * 320, 580 + r() * 340, 2 + r() * 2.5, "#e9e4d4", { opacity: 0.4 + 0.6 * Math.abs(Math.sin(T * 1.3 + i)) });
      s += S.g(FS.props.draw({ kind: "calendar_wall", x: 380, y: 800 }, ctx), { opacity: 0.85 });
      s += floor(P, "#30355a", "#383e66");
      s += S.glow(1330, G - 300, 380, "#ffd98a", 0.22, 0.8);
      return s;
    },
    office(P, ctx) {
      let s = bigRect("#e6e3dc");
      for (let i = 0; i < 2; i++) {
        const x = 260 + i * 980;
        s += S.rect(x, 520, 520, 420, "#cfe0e6") + S.rect(x - 14, 506, 548, 448, "none", { stroke: "#f7f3ec", "stroke-width": 16 });
        for (let y = 540; y < 930; y += 34) s += S.rect(x, y, 520, 14, "#e9ecec", { opacity: 0.9 });
      }
      s += S.g(FS.props.draw({ kind: "clock_wall", x: 1000, y: 620 }, ctx), {});
      s += floor(P, "#d9d6cf", "#cbc7bf");
      s += S.g(FS.props.draw({ kind: "plant", x: 300, y: G }, ctx), { transform: "" });
      return s;
    },
    classroom(P, ctx) {
      let s = bigRect("#e9e1cf") + S.rect(450, 560, 1100, 460, "#2f4f45", { rx: 8 }) + S.rect(436, 546, 1128, 488, "none", { stroke: P.wood, "stroke-width": 18, rx: 10 });
      const txt = (ctx.spec.set || {}).sign || "";
      if (txt) s += `<text x="1000" y="800" text-anchor="middle" font-size="64" fill="#eef0e6" font-family="Hind Siliguri, Noto Sans Bengali, sans-serif" opacity="0.9">${esc(txt)}</text>`;
      s += floor(P, "#dcd3bf", "#cdc3ad");
      return s;
    },
    shop(P, ctx) {
      let s = bigRect("#efe6d6");
      for (let row = 0; row < 3; row++) s += shelfJars(P, 260, 640 + row * 180, 1480, 20 + row);
      s += awning(P, -200, 380, 2400, 18, P.accent, P.cream, 120);
      const sign = (ctx.spec.set || {}).sign;
      if (sign) s += S.rect(700, 520, 600, 90, P.teal, { rx: 10 }) + `<text x="1000" y="582" text-anchor="middle" font-size="50" font-weight="600" fill="#f4ecdd" font-family="Hind Siliguri, Noto Sans Bengali, sans-serif">${esc(sign)}</text>`;
      s += floor(P);
      s += S.rect(1100, G - 260, 900, 260, P.teal) + S.rect(1080, G - 276, 940, 24, shade(P.teal, 0.1), { rx: 4 });
      return s;
    },
    street(P, ctx) {
      let s = bigRect(P.sky) + buildings(P, 23, 120);
      s += tree(P, 300, G - 40, 0.9, ctx.T) + tree(P, 1750, G - 40, 0.85, ctx.T);
      s += S.rect(1520, G - 620, 14, 600, "#3a3434") + S.path(`M1527,${G - 620} q60,-10 80,30`, "none", { stroke: "#3a3434", "stroke-width": 10 }) + S.ell(1606, G - 585, 26, 12, "#f2c96b");
      s += floor(P, "#dcd4c4", "#cdc4b2");
      return s;
    },
    park(P, ctx) {
      const T = ctx.T;
      let s = bigRect("#dfe9e4");
      s += S.ell(300 + Math.sin(T * 0.2) * 20, 420, 140, 46, "#f6f6f2", { opacity: 0.9 }) + S.ell(1500 + Math.sin(T * 0.17) * 20, 360, 180, 52, "#f6f6f2", { opacity: 0.9 });
      s += S.path(`M-1200,${G - 220} Q400,${G - 330} 1200,${G - 240} T3200,${G - 230} L3200,${G} L-1200,${G} Z`, "#a8bf8a");
      s += tree(P, 260, G - 60, 1.0, T) + tree(P, 1780, G - 60, 0.9, T);
      s += S.rect(-1200, G, 4400, 1800, P.grass) + S.path(`M700,${G} L1300,${G} L1700,${G + 1600} L300,${G + 1600} Z`, "#e3d9c4");
      // bench
      s += S.rect(700, G - 156, 600, 22, P.wood, { rx: 6 }) + S.rect(700, G - 290, 600, 20, P.wood, { rx: 6 }) + S.rect(700, G - 250, 600, 20, P.wood, { rx: 6 }) +
        S.rect(730, G - 140, 16, 140, "#3a3434") + S.rect(1254, G - 140, 16, 140, "#3a3434");
      return s;
    },
    bedroom(P, ctx) {
      let s = bigRect("#e6dccb") + windowFrame(P, 260, 600, 300, 340, "#cfe3e6");
      s += S.g(FS.props.draw({ kind: "frame", x: 1300, y: 720 }, ctx), {});
      s += floor(P, "#d8ccb6", "#cbbfa8");
      s += S.rect(800, G - 260, 900, 120, "#f1ece2", { rx: 30 }) + S.rect(780, G - 160, 940, 140, "#7fa7c9", { rx: 20 }) + S.rect(1640, G - 420, 70, 420, P.wood, { rx: 16 }) + S.rect(1460, G - 300, 160, 70, "#fbf8f2", { rx: 30 });
      return s;
    },
    village(P, ctx) {
      const T = ctx.T;
      let s = bigRect("#f0e3c8");
      s += S.circ(1600, 520, 90, "#f2c96b", { opacity: 0.8 });
      s += S.path(`M-1200,${G - 200} Q300,${G - 300} 1000,${G - 220} T3200,${G - 240} L3200,${G} L-1200,${G} Z`, "#b5c48e");
      const palm = (x, k) => S.path(`M${x},${G - 40} Q${x + 20},${G - 300 * k} ${x + 10},${G - 520 * k}`, "none", { stroke: P.trunk, "stroke-width": 18 * k }) +
        [-60, -20, 20, 60, 100].map((r) => S.ell(x + 10, G - 520 * k, 120 * k, 26 * k, P.tree, { transform: `rotate(${f(r + Math.sin(T + x) * 3)} ${x + 10} ${G - 520 * k})` })).join("");
      s += palm(220, 1) + palm(1820, 0.9);
      const hut = (x) => S.rect(x - 160, G - 230, 320, 230, "#c9a06a") + S.path(`M${x - 210},${G - 220} L${x},${G - 420} L${x + 210},${G - 220} Z`, "#8a6a3a") + S.rect(x - 40, G - 150, 80, 150, "#5a3a29");
      s += hut(560) + hut(1500);
      s += floor(P, "#d8c49c", "#cbb68c", { tiles: false });
      return s;
    },
    restaurant(P, ctx) {
      let s = bigRect("#efe2cf") + S.rect(-1200, G - 420, 4400, 420, "#e3d2b8");
      for (let i = 0; i < 4; i++) {
        const x = 300 + i * 480;
        s += S.line(x, 300, x, 620, "#3a3434", 3) + S.path(`M${x - 50},680 L${x + 50},680 L${x + 30},620 L${x - 30},620 Z`, P.accent2) + S.glow(x, 700, 130, "#ffe6a8", 0.32);
      }
      s += S.g(FS.props.draw({ kind: "frame", x: 1000, y: 780 }, ctx), {});
      s += floor(P, "#d9c7aa", "#ccb898");
      return s;
    },
    clinic(P, ctx) {
      let s = bigRect("#e1ece9") + S.rect(-1200, G - 120, 4400, 120, "#cfe0dc");
      s += S.rect(300, 620, 300, 360, "#f7f7f2", { rx: 6 }) + S.rect(410, 690, 80, 220, "#d0402a") + S.rect(340, 760, 220, 80, "#d0402a");
      s += S.rect(1500, 520, 30, 760, "#cfd6d4") + S.path(`M1520,540 L1900,540 L1900,1200 Q1700,1240 1520,1200 Z`, "#9fc4c0", { opacity: 0.8 });
      s += floor(P, "#e6ebe8", "#d6dcd9");
      return s;
    },
    rooftop(P, ctx) {
      let s = bigRect("#f2c49b") + S.rect(-1200, 700, 4400, 600, "#f0d2ae");
      s += S.circ(1400, 760, 120, "#f7e2a8", { opacity: 0.9 });
      s += buildings(Object.assign({}, P, { building: "#c9927a", building2: "#b98370", window: "#a87262" }), 41, 520);
      s += S.rect(-1200, G - 120, 4400, 120, "#b9a58e") + S.rect(-1200, G - 130, 4400, 16, "#a8937c");
      s += floor(P, "#d8c9b4", "#cbbca6");
      return s;
    },
    paper: (P) => bigRect(P.paper),
    dark: (P) => bigRect("#2b2624"),
    maroon: (P) => bigRect(P.maroon),
    night_plain: (P) => bigRect(P.night)
  };

  // things in front of the characters (table tops etc.)
  const FRONT = {
    tea_stall(P, ctx) { return table(P, INFO.tea_stall.table, ctx); },
    restaurant(P, ctx) { return table(P, INFO.restaurant.table, ctx, "#7a4e33"); },
    office(P, ctx) {
      const t = INFO.office.table;
      return table(P, t, ctx, "#cfc6b8") + S.g(FS.props.draw({ kind: "laptop", x: t.x + 60, y: G - t.h }, ctx), {});
    },
    study_night(P, ctx) {
      const t = INFO.study_night.table;
      return table(P, t, ctx, "#5a3a29") + S.g(FS.props.draw({ kind: "desk_lamp", x: t.x + 150, y: G - t.h }, ctx), {}) +
        S.g(FS.props.draw({ kind: "books", x: t.x - 140, y: G - t.h }, ctx), {});
    },
    classroom(P, ctx) { return table(P, INFO.classroom.table, ctx); },
    living_room() { return ""; },
    clinic(P, ctx) { return table(P, INFO.clinic.table, ctx, "#f2f2ee"); }
  };

  function table(P, t, ctx, top) {
    if ((ctx.spec.set || {}).table === false) return "";
    const x = t.x, w = t.w, h = t.h, c = top || P.wood;
    return S.rect(x - w / 2, G - h, w, 18, c, { rx: 4 }) + S.rect(x - w / 2 + 6, G - h + 18, w - 12, 8, shade(c, -0.2)) +
      S.rect(x - w / 2 + 24, G - h + 18, 13, h - 18, shade(c, -0.15)) + S.rect(x + w / 2 - 37, G - h + 18, 13, h - 18, shade(c, -0.15)) +
      S.rect(x - w / 2 + 30, G - h * 0.38, w - 60, 8, shade(c, -0.2), { opacity: 0.9 });
  }

  // registry so other files (world.js) can add sets
  sets.register = function (name, info, back, front) {
    INFO[name] = info;
    BACK[name] = back;
    if (front) FRONT[name] = front;
    sets.NAMES = Object.keys(INFO);
  };
  sets.helpers = { bigRect, floor, buildings, tree, shelfJars, wallTiles, awning, garland, sofa, windowFrame, table, G };
  sets.back = (set, ctx) => (BACK[set.name] || BACK.paper)(FS.P, ctx);
  sets.mid = (set, ctx) => {
    // sofa / bench / bed seats are part of the set; stools and chairs are drawn with the actor
    return "";
  };
  sets.front = (set, ctx) => (FRONT[set.name] ? FRONT[set.name](FS.P, ctx) : "");
})();
