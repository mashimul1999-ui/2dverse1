/*
 * Items held in hands, drawn properly: outlines, shading, metal highlights, wooden grain, grips that sit in the fist.
 * Local actor space: (hx, hy) is the centre of the hand; the item is drawn around it. Overrides props.js' simple shapes.
 */
(function () {
  const { shade, S, f } = FS.util;
  const H = FS.props.HELD;
  const METAL = "#c9cfd4", STEEL = "#aeb5bb", GOLD = "#d9aa45", WOOD = "#7a5232", LEATHER = "#5a3a22", INK = "#1d1a19";
  const ol = (c, w = 2.2) => ({ stroke: shade(c, -0.42), "stroke-width": w, "stroke-linejoin": "round", "stroke-linecap": "round" });
  const at = (hx, hy, rot, inner, sc = 1) => S.g(inner, { transform: `translate(${f(hx)},${f(hy)}) rotate(${f(rot)}) scale(${f(sc)})` });
  const blade = (len, w, tip = 18) => S.path(`M${-w},-12 L${-w},${-len + tip} L0,${-len} L${w},${-len + tip} L${w},-12 Z`, METAL, ol(METAL)) +
    S.path(`M0,-14 L0,${-len + tip}`, "none", { stroke: shade(METAL, -0.18), "stroke-width": 1.6 }) +
    S.path(`M${w * 0.45},-16 L${w * 0.45},${-len + tip + 4}`, "none", { stroke: "#ffffff", "stroke-width": 1.6, opacity: 0.7 });
  const grip = (len, c = LEATHER) => S.rect(-5, -4, 10, len, c, Object.assign({ rx: 3 }, ol(c, 1.8))) + [6, 12, 18].filter((y) => y < len - 2).map((y) => S.line(-4, y, 4, y - 3, shade(c, -0.3), 1.4)).join("");
  const shaft = (y0, y1, c = WOOD, w = 7) => S.rect(-w / 2, y1, w, y0 - y1, c, Object.assign({ rx: w / 2 }, ol(c, 1.6))) + S.line(-w / 2 + 2, y1 + 6, -w / 2 + 2, y0 - 6, shade(c, 0.2), 1.4, { opacity: 0.6 });

  H.sword = (hx, hy, ctx, a) => at(hx, hy, FS.props.swingRot(a, ctx, 20), blade(150, 5.5) + S.rect(-22, -16, 44, 9, GOLD, Object.assign({ rx: 4 }, ol(GOLD, 1.6))) + grip(26) + S.circ(0, 26, 6, GOLD, ol(GOLD, 1.4)));
  H.gladius = (hx, hy, ctx, a) => at(hx, hy, FS.props.swingRot(a, ctx, 30), S.path("M-7,-12 L-8,-80 L0,-108 L8,-80 L7,-12 Z", METAL, ol(METAL)) + S.line(0, -16, 0, -96, shade(METAL, -0.18), 1.5) +
    S.rect(-17, -16, 34, 8, GOLD, Object.assign({ rx: 3 }, ol(GOLD, 1.5))) + grip(22, "#8a6a45") + S.circ(0, 22, 7, GOLD, ol(GOLD, 1.4)));
  H.katana = (hx, hy, ctx, a) => at(hx, hy, FS.props.swingRot(a, ctx, 24), S.path("M-4,-12 Q-6,-90 6,-170 Q4,-90 4,-12 Z", METAL, ol(METAL)) + S.ell(0, -12, 12, 5, GOLD, ol(GOLD, 1.4)) +
    S.rect(-5, -8, 10, 40, INK, { rx: 3 }) + [0, 10, 20, 30].map((y) => S.path(`M-5,${y - 4} l10,6 M5,${y - 4} l-10,6`, "none", { stroke: "#e8e0cc", "stroke-width": 1.4 })).join(""));
  H.dagger = (hx, hy, ctx, a) => at(hx, hy, FS.props.swingRot(a, ctx, 10), blade(62, 5, 14) + S.rect(-12, -14, 24, 6, GOLD, Object.assign({ rx: 3 }, ol(GOLD, 1.4))) + grip(18));
  H.spear = (hx, hy) => at(hx, hy, 6, shaft(170, -250) + S.path("M-11,-244 Q-8,-270 0,-300 Q8,-270 11,-244 Q0,-236 -11,-244 Z", METAL, ol(METAL)) + S.rect(-5, -248, 10, 14, LEATHER, { rx: 3 }));
  H.pilum = (hx, hy) => at(hx, hy, 6, shaft(170, -190) + S.rect(-3, -270, 6, 82, STEEL, ol(STEEL, 1.4)) + S.path("M-7,-266 L0,-292 L7,-266 Z", METAL, ol(METAL, 1.6)) + S.rect(-7, -196, 14, 16, "#5a5f66", { rx: 3 }));
  H.axe = (hx, hy, ctx, a) => at(hx, hy, FS.props.swingRot(a, ctx, 0), shaft(40, -110) + S.path("M2,-112 Q46,-126 48,-80 Q48,-62 2,-74 Z", METAL, ol(METAL)) +
    S.path("M40,-112 Q48,-90 40,-66", "none", { stroke: "#ffffff", "stroke-width": 2, opacity: 0.6 }));
  H.rifle = (hx, hy) => at(hx, hy, -10, S.path("M-30,6 L150,-8 L152,2 L-6,20 Z", "#3a3a40", ol("#3a3a40")) + S.path("M-30,6 L-96,22 Q-100,40 -90,52 L-28,32 Z", WOOD, ol(WOOD)) +
    S.path("M-6,20 L30,14 L36,28 L0,34 Z", WOOD, ol(WOOD, 1.6)) + S.rect(150, -14, 4, 10, "#3a3a40") + S.line(-20, 10, 140, -2, "#7a7a84", 1.4, { opacity: 0.7 }));
  H.musket = H.rifle;
  H.bow = (hx, hy) => at(hx, hy, 0, S.path("M-2,-130 Q70,0 -2,130", "none", { stroke: shade(WOOD, -0.4), "stroke-width": 11, "stroke-linecap": "round" }) +
    S.path("M-2,-130 Q70,0 -2,130", "none", { stroke: WOOD, "stroke-width": 7, "stroke-linecap": "round" }) + S.line(-2, -128, -2, 128, "#efe6d2", 1.8) + S.rect(18, -14, 12, 28, LEATHER, { rx: 4 }));
  H.torch = (hx, hy, ctx) => at(hx, hy, 0, S.rect(-6, -26, 12, 116, WOOD, Object.assign({ rx: 4 }, ol(WOOD, 1.6))) + S.rect(-9, -30, 18, 14, "#5a5f66", { rx: 3 }) +
    S.path(`M-18,-30 Q${f(Math.sin(ctx.T * 9) * 6)},${f(-96 - Math.sin(ctx.T * 9) * 10)} 18,-30 Z`, "#ff8a3a") + S.path(`M-9,-30 Q0,${f(-62 - Math.cos(ctx.T * 11) * 6)} 9,-30 Z`, "#ffe08a") +
    S.glow(0, -46, 150, "#ffd98a", 0.3));
  H.staff = (hx, hy, ctx) => at(hx, hy, 0, shaft(190, -210, WOOD, 10) + S.path("M-14,-210 Q0,-240 14,-210", "none", { stroke: shade(WOOD, -0.2), "stroke-width": 6 }) +
    S.circ(0, -230, 17, "#8fd8ff", ol("#8fd8ff", 1.6)) + S.circ(-5, -236, 5, "#ffffff", { opacity: 0.8 }) + S.glow(0, -230, 60, "#8fd8ff", 0.35 + 0.12 * Math.sin(ctx.T * 4)));
  H.scepter = (hx, hy) => at(hx, hy, 0, S.rect(-5, -110, 10, 190, GOLD, Object.assign({ rx: 4 }, ol(GOLD, 1.6))) + S.circ(0, -122, 16, "#b8302a", ol("#b8302a", 1.6)) +
    S.circ(0, -122, 22, "none", { stroke: GOLD, "stroke-width": 4 }) + S.circ(-5, -128, 4, "#ffffff", { opacity: 0.7 }));
  H.quill = (hx, hy) => at(hx, hy, 0, S.path("M0,0 Q22,-62 54,-96 Q36,-44 6,4 Z", "#f6f4ef", ol("#f6f4ef", 1.4)) + S.path("M2,-2 Q24,-50 50,-90", "none", { stroke: "#d8d2c4", "stroke-width": 1.5 }) + S.line(0, 0, -6, 16, INK, 3));
  H.scroll = (hx, hy) => at(hx + 6, hy + 4, -6, S.rect(-32, -40, 64, 52, "#f2e6c8", ol("#f2e6c8", 1.6)) + [-26, -18, -10, -2].map((y) => S.line(-22, y, 22, y, "#b8a888", 1.6)).join("") +
    S.rect(-38, -46, 10, 64, "#c9a06a", Object.assign({ rx: 5 }, ol("#c9a06a", 1.4))) + S.rect(28, -46, 10, 64, "#c9a06a", Object.assign({ rx: 5 }, ol("#c9a06a", 1.4))) +
    S.path("M-6,6 l6,10 l6,-10 Z", "#b8202a"));
  H.book = (hx, hy) => { const c = FS.P.maroon || "#7a2e3a"; return at(hx + 4, hy + 4, -8, S.rect(-32, -42, 64, 48, c, Object.assign({ rx: 4 }, ol(c))) + S.rect(-27, -38, 54, 38, "#f4efe6") +
    S.line(0, -38, 0, 0, "#d8d0c0", 1.6) + [-30, -24, -18].map((y) => S.line(-22, y, -4, y, "#c4bcac", 1.3) + S.line(4, y, 22, y, "#c4bcac", 1.3)).join("")); };
  H.letter = (hx, hy) => at(hx + 6, hy + 14, -6, S.rect(-34, -26, 68, 44, "#fbf8f2", ol("#fbf8f2", 1.6)) + S.path("M-34,-26 L0,-2 L34,-26", "none", { stroke: "#c4bcac", "stroke-width": 2 }) +
    S.circ(0, 4, 8, "#b8202a", ol("#b8202a", 1.2)));
  H.money = (hx, hy) => at(hx + 4, hy + 10, -10, [0, 1, 2].map((i) => S.rect(-36 + i * 3, -22 - i * 5, 72, 34, "#7fae6a", Object.assign({ rx: 3 }, ol("#7fae6a", 1.4))) +
    S.circ(i * 3, -5 - i * 5, 8, "none", { stroke: "#5a8a4a", "stroke-width": 1.6 })).join(""), 0.8);
  H.goblet = (hx, hy) => at(hx + 4, hy + 6, 0, S.path("M-18,-56 Q-20,-20 0,-14 Q20,-20 18,-56 Z", GOLD, ol(GOLD)) + S.rect(-3, -14, 6, 24, GOLD) + S.ell(0, 12, 14, 5, GOLD, ol(GOLD, 1.4)) +
    S.ell(0, -54, 17, 4, "#7a1f2e"));
  H.cup = (hx, hy) => at(hx + 4, hy + 6, 0, S.path("M-16,-34 L16,-34 L12,8 L-12,8 Z", "#f4f1ea", ol("#f4f1ea")) + S.path("M16,-24 q14,0 12,14 q-2,10 -14,8", "none", { stroke: shade("#f4f1ea", -0.3), "stroke-width": 3 }) +
    S.ell(0, -34, 16, 4, "#8a5a32"));
  // shields: a rim, a boss, a little highlight; the far-hand shield sits in front of the body
  H.shield_round = (hx, hy) => at(hx + 10, hy, 0, S.circ(0, 0, 64, "#8a5a32", ol("#8a5a32", 2.4)) + [-40, -20, 0, 20, 40].map((x) => S.line(x, -60 + Math.abs(x) * 0.4, x, 60 - Math.abs(x) * 0.4, shade("#8a5a32", -0.18), 2)).join("") +
    S.circ(0, 0, 64, "none", { stroke: STEEL, "stroke-width": 8 }) + S.circ(0, 0, 17, METAL, ol(METAL, 1.6)) + S.circ(-5, -5, 5, "#ffffff", { opacity: 0.6 }));
  H.shield = H.shield_round;
  H.shield_roman = (hx, hy) => at(hx + 14, hy, 0, S.path("M-48,-90 Q-60,0 -48,90 L48,90 Q60,0 48,-90 Z", "#a7342b", ol("#a7342b", 2.4)) +
    S.path("M-48,-90 Q-60,0 -48,90 L48,90 Q60,0 48,-90 Z", "none", { stroke: GOLD, "stroke-width": 5 }) + S.circ(0, 0, 18, GOLD, ol(GOLD, 1.6)) +
    S.path("M-32,-40 L32,-40 M-32,40 L32,40 M0,-80 L0,-26 M0,26 L0,80 M-24,-60 l-10,-10 M24,-60 l10,-10 M-24,60 l-10,10 M24,60 l10,10", "none", { stroke: GOLD, "stroke-width": 4 }) +
    S.path("M-40,-84 Q-50,0 -40,84", "none", { stroke: "#ffffff", "stroke-width": 3, opacity: 0.25 }));
  H.shield_greek = (hx, hy) => at(hx + 14, hy, 0, S.circ(0, 0, 70, "#c4913f", ol("#c4913f", 2.4)) + S.circ(0, 0, 56, "#a7342b") + S.path("M-24,-24 L24,-24 L0,30 Z", "#c4913f", ol("#c4913f", 1.4)) +
    S.circ(-20, -30, 14, "#ffffff", { opacity: 0.15 }));
  H.shield_knight = (hx, hy) => at(hx + 14, hy, 0, S.path("M-50,-70 L50,-70 L50,0 Q50,60 0,92 Q-50,60 -50,0 Z", "#2f4f8f", ol("#2f4f8f", 2.4)) +
    S.path("M0,-70 L0,92 M-50,-10 L50,-10", "none", { stroke: GOLD, "stroke-width": 9 }) + S.path("M-50,-70 L50,-70 L50,0 Q50,60 0,92 Q-50,60 -50,0 Z", "none", { stroke: STEEL, "stroke-width": 5 }));
  H.banner = (hx, hy, ctx) => at(hx, hy, 0, shaft(140, -260, WOOD, 8) + S.circ(0, -264, 8, GOLD) +
    S.path(`M4,-250 Q${f(50 + Math.sin(ctx.T * 3) * 6)},${f(-258 + Math.sin(ctx.T * 3) * 4)} 96,-246 L96,-166 Q50,-176 4,-170 Z`, "#8f1f2e", ol("#8f1f2e")) + S.circ(50, -208, 14, GOLD));
})();
