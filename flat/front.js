/*
 * Front, three-quarter and back views of the people rig.
 *
 *   actor.view = "front"          looks straight at the camera (narrators, reactions, close-ups)
 *              = "three_quarter"  turned half-way towards the person they talk to (dialogue scenes)
 *              = "back"           seen from behind (walking away, looking at something)
 *              = "side"           the classic profile (walking, riding, fighting) - drawn by rig.js
 *
 * Same "look" recipe as the side view, so a character keeps exactly the same face, hair, clothes and colours
 * whichever way they turn. Local space: feet at y = 0, hips at hipY (negative), drawn facing +x and mirrored
 * for characters that face left.
 */
(function () {
  const { clamp, lerp, prog, shade, S, f } = FS.util;
  const FR = (FS.front = {});
  const I = () => FS.rig._int;
  const METAL = "#b6bcc2", GOLD = "#d9aa45";

  // ------------------------------------------------------------------ hair seen from the front (head space)
  // W(x) turns a front-view x into the three-quarter view: the middle of the face moves towards the facing side (by ox),
  // the edges of the skull stay where they are - like a ball turning.
  const warp = (ox) => (x) => (Math.abs(x) >= 54 ? x : x + ox * (1 - (x / 54) * (x / 54)));
  const pathW = (pts, W) => pts.map((c) => (typeof c === "string" ? c : `${f(W(c[0]))},${f(c[1])}`)).join(" ");
  const hairLine = (c) => (FS.STYLE_MODE === "lineless" ? { stroke: "none" } : { stroke: shade(c, -0.38), "stroke-width": 2.2, "stroke-linejoin": "round" });
  const strands = (d, c, w = 1.8, o = 0.5) => S.path(d, "none", { stroke: shade(c, -0.24), "stroke-width": w, "stroke-linecap": "round", opacity: o });
  const shine = (d, c, w = 4.5) => S.path(d, "none", { stroke: shade(c, 0.24), "stroke-width": w, "stroke-linecap": "round", opacity: 0.5 });
  function hairBack(R, ox) {
    const h = R.L.hair, c = R.hairC, tt = clamp(Math.abs(ox) / 15), bx = -7 * tt;   // the hair mass moves to the back of the head
    const dd = shade(c, -0.12);
    if (h === "long" || h === "wavy") return S.path(`M${-54 + bx},-26 C${-66 + bx},16 ${-64 + bx},58 ${-56 + bx},84 Q${-40 + bx},92 -30,80 L30,80 Q${40},92 ${56},84 C${64},58 ${66},16 52,-26 Z`, dd, hairLine(c));
    if (h === "long_male") return S.path(`M${-54 + bx},-26 C${-64 + bx},30 ${-62 + bx},62 ${-50 + bx},78 L50,78 C60,60 62,30 54,-26 Z`, dd, hairLine(c));
    if (h === "bob") return S.path(`M${-56 + bx},-30 C${-70 + bx},20 ${-64 + bx},52 ${-50 + bx},62 Q0,70 50,62 C64,52 68,20 56,-30 Z`, dd, hairLine(c));
    if (h === "afro") return S.circ(bx, -28, 76, dd, hairLine(c));
    if (h === "ponytail") return S.path(`M${-34 + bx},-44 C${-86 + bx},-24 ${-82 + bx},50 ${-64 + bx},86 Q${-56 + bx},40 ${-28 + bx},2 Z`, dd, hairLine(c));
    if (h === "bun") return S.circ(-4 + bx, -70, 25, c, hairLine(c)) + strands(`M${-18 + bx},-74 Q${-4 + bx},-84 ${10 + bx},-72`, c);
    if (h === "topknot") return S.ell(bx, -80, 15, 20, c, hairLine(c));
    if (h === "hijab") { const hc = hijabColor(R); return S.path(`M${-64 + bx},-22 C${-74 + bx},40 ${-86 + bx},72 ${-84 + bx},78 Q-40,104 0,104 Q44,102 84,76 C78,46 70,20 64,-22 Z`, shade(hc, -0.1), { stroke: shade(hc, -0.35), "stroke-width": 2 }); }
    if (h === "short" || h === "side_part" || h === "curly" || h === "spiky" || h === "buzz" || h === "mohawk" || !h)   // back of the head, down to the nape
      return S.path(`M${-49 + bx},${-12 + 4 * tt} C${-56 + bx},-34 ${-52 + bx},-62 ${-14 + bx},-72 C24,-78 54,-58 50,-16 Z`, dd, hairLine(c));
    return "";
  }
  /** v6: the long part of long hair, drawn BEHIND the shoulders and back (so it never covers the body like a veil) */
  function hairLow(R, ox) {
    const h = R.L.hair, c = R.hairC;
    if (!["long", "wavy", "braids"].includes(h)) return "";
    const tt = clamp(Math.abs(ox) / 15), bx = -10 * tt, dd = shade(c, -0.18);
    if (h === "braids") return S.path(`M${-40 + bx},40 Q${-50 + bx},120 ${-36 + bx},170 L${-24 + bx},170 Q${-34 + bx},110 ${-26 + bx},40 Z`, dd, hairLine(c)) +
      S.path(`M${40 + bx},40 Q${50 + bx},120 ${36 + bx},170 L${24 + bx},170 Q${34 + bx},110 ${26 + bx},40 Z`, dd, hairLine(c));
    return S.path(`M${-58 + bx},30 C${-74 + bx},96 ${-72 + bx},150 ${-62 + bx},${h === "wavy" ? 186 : 176} Q0,${h === "wavy" ? 198 : 188} ${62 + bx},176 C${72 + bx},150 ${74 + bx},96 ${58 + bx},30 Z`, dd, hairLine(c));
  }
  const hijabColor = (R) => I().col(R.L.hijab_color || R.L.headwear_color, shade(R.top, 0.12));
  function hairFront(R, ox) {
    const h = R.L.hair, c = R.hairC, W = warp(ox), tt = clamp(Math.abs(ox) / 15);
    const ln = hairLine(c);
    const P = (pts) => pathW(pts, W);
    switch (h) {
      case "bald": {  // a soft fringe of hair low on the sides of the head (never a dark flap)
        if (R.L.age_group !== "elder" && R.L.hair_fringe !== true) return "";
        const fc = (R.L.age_group === "elder" && (R.L.hair_color || "black") === "black" ? "#8f8a86" : c);
        return S.path(P(["M", [-53, -26], "Q", [-58, -4], [-50, 18], "Q", [-46, 22], [-43, 16], "Q", [-49, -2], [-46, -24], "Q", [-49, -30], [-53, -26], "Z"]), fc, { opacity: 0.9 }) +
          (tt < 0.6 ? S.path(P(["M", [53, -26], "Q", [58, -4], [50, 18], "Q", [46, 22], [43, 16], "Q", [49, -2], [46, -24], "Q", [49, -30], [53, -26], "Z"]), fc, { opacity: 0.9 }) : "");
      }
      case "buzz": return S.path(P(["M", [-50, -8], "C", [-56, -48], [-40, -70], [0, -70], "C", [40, -70], [56, -48], [50, -8], "L", [45, -14], "Q", [42, -32], [36, -38],
        "Q", [0, -48], [-36, -38], "Q", [-42, -32], [-45, -14], "Z"]), c, Object.assign({ opacity: 0.92 }, ln)) +
        strands(P(["M", [-30, -60], "l", "2,6", "M", [-12, -64], "l", "1,6", "M", [8, -64], "l", "-1,6", "M", [26, -60], "l", "-2,6"]), c, 1.4, 0.4);
      case "curly": case "afro": {
        const big = h === "afro" ? 1.12 : 1;
        let s2 = "";
        const ring = [[-50, -10], [-56, -32], [-50, -54], [-34, -70], [-12, -78], [12, -78], [34, -70], [50, -54], [56, -32], [50, -10]];
        for (const [x, y] of ring) s2 += S.circ(W(x * big), y * big - (big - 1) * 20, 17 * big, c, ln);
        for (const [x, y] of [[-28, -46], [-6, -52], [16, -50], [34, -40], [-40, -32]]) s2 += S.circ(W(x * big), y * big - (big - 1) * 20, 15 * big, c, ln);
        s2 += S.path(P(["M", [-34, -38], "Q", [-24, -30], [-14, -38], "Q", [-2, -28], [10, -38], "Q", [22, -28], [32, -38], "L", [32, -50], "L", [-34, -50], "Z"]), c);
        for (const [x, y] of [[-30, -60], [0, -66], [26, -58], [-44, -36], [44, -40]]) s2 += S.path(`M${f(W(x) - 6)},${y} q6,-6 12,0`, "none", { stroke: shade(c, 0.22), "stroke-width": 2.4, opacity: 0.55, "stroke-linecap": "round" });
        return s2;
      }
      case "long": case "wavy": case "bob": case "braids": {
        // a soft parting a little to the side, hair framing the face down to the shoulders
        let s2 = S.path(P(["M", [-54, 40], "C", [-62, -20], [-56, -72], [-4, -76], "C", [46, -76], [62, -30], [54, 40], "L", [47, 34], "C", [48, 0], [44, -24], [30, -36],
          "Q", [12, -48], [-6, -50], "Q", [-26, -40], [-38, -26], "C", [-46, -10], [-46, 14], [-47, 34], "Z"]), c, ln);
        s2 += strands(P(["M", [-6, -72], "Q", [-24, -60], [-40, -26], "M", [-6, -72], "Q", [16, -62], [34, -34], "M", [-20, -66], "Q", [-40, -40], [-48, 10]]), c);
        s2 += shine(P(["M", [-30, -60], "Q", [-14, -70], [2, -70]]), c) + shine(P(["M", [16, -66], "Q", [30, -60], [38, -48]]), c, 3.5);
        if (h === "wavy") s2 += strands(P(["M", [-50, 10], "q", "-6,12 0,24", "M", [50, 10], "q", "6,12 0,24"]), c, 2.2, 0.6);
        if (h === "braids") s2 += [0, 1, 2, 3, 4, 5, 6].map((i) => S.ell(-50 + i * 1.5, 40 + i * 22, 11, 13, i % 2 ? shade(c, 0.12) : c, ln)).join("") + S.circ(-41, 196, 6, "#c94a20");
        return s2;
      }
      case "ponytail": case "bun": case "topknot":
        return S.path(P(["M", [-52, 6], "C", [-58, -40], [-40, -72], [0, -72], "C", [40, -72], [58, -40], [52, 6], "L", [46, -10], "C", [44, -30], [34, -42], [16, -46],
          "Q", [0, -50], [-16, -46], "C", [-34, -42], [-44, -30], [-46, -10], "Z"]), c, ln) +
          strands(P(["M", [0, -70], "Q", [-14, -60], [-30, -44], "M", [0, -70], "Q", [16, -60], [30, -44]]), c) + shine(P(["M", [-24, -62], "Q", [-6, -70], [14, -66]]), c);
      case "hijab": {
        const hc = hijabColor(R), hl = { stroke: shade(hc, -0.36), "stroke-width": 2.2, "stroke-linejoin": "round" };
        // the scarf frames the face: the opening sits on the forehead (above the brows) and goes down past the cheeks
        return S.path(P(["M", [-64, 50], "C", [-74, -40], [-50, -86], [0, -86], "C", [50, -86], [74, -40], [64, 50], "C", [62, 76], [44, 86], [26, 90],
          "C", [44, 64], [50, 30], [46, 0], "C", [44, -34], [26, -50], [0, -52], "C", [-26, -50], [-44, -34], [-46, 0], "C", [-50, 30], [-44, 64], [-26, 90],
          "C", [-44, 86], [-62, 76], [-64, 50], "Z"]), hc, hl) +
          S.path(P(["M", [-40, -24], "C", [-30, -46], [30, -46], [40, -24]]), "none", { stroke: shade(hc, -0.2), "stroke-width": 2, opacity: 0.6 }) +
          S.path(P(["M", [-58, -40], "Q", [-66, 10], [-56, 60], "M", [58, -40], "Q", [66, 10], [56, 60]]), "none", { stroke: shade(hc, -0.18), "stroke-width": 2, opacity: 0.45 }) +
          S.path(P(["M", [-30, -76], "Q", [0, -84], [30, -76]]), "none", { stroke: shade(hc, 0.2), "stroke-width": 5, opacity: 0.4, "stroke-linecap": "round" });
      }
      case "cap": {
        const cc = I().col(R.L.cap_color, R.top);
        return S.path("M-52,-14 Q-54,-72 0,-72 Q54,-72 52,-14 Z", cc, hairLine(cc)) + S.path(`M${ox - 56},-18 Q${ox},-34 ${ox + 56},-18 Q${ox + 50},-4 ${ox},-8 Q${ox - 50},-4 ${ox - 56},-18 Z`, shade(cc, -0.25));
      }
      case "spiky": return S.path(P(["M", [-50, -6], "L", [-60, -48], "L", [-38, -48], "L", [-34, -82], "L", [-12, -60], "L", [2, -92], "L", [18, -60], "L", [40, -84], "L", [42, -48],
        "L", [60, -50], "L", [50, -6], "L", [44, -22], "Q", [30, -38], [0, -40], "Q", [-30, -38], [-44, -22], "Z"]), c, ln) + shine(P(["M", [-20, -56], "L", [-8, -66]]), c, 3.5);
      case "mohawk": return S.path(P(["M", [-14, -50], "Q", [0, -124], [14, -50], "Z"]), c, ln) + S.path(P(["M", [-48, -6], "Q", [-50, -40], [-36, -52], "M", [48, -6], "Q", [50, -40], [36, -52]]), "none", { stroke: c, "stroke-width": 4, opacity: 0.45 });
      case "long_male":
        return S.path(P(["M", [-54, 40], "C", [-60, -24], [-50, -74], [0, -74], "C", [50, -74], [60, -24], [54, 40], "L", [46, 24], "C", [46, -6], [40, -30], [22, -40],
          "Q", [4, -48], [-10, -44], "Q", [-30, -38], [-40, -22], "C", [-46, -6], [-46, 10], [-46, 24], "Z"]), c, ln) +
          strands(P(["M", [-6, -70], "Q", [-26, -54], [-44, -10], "M", [-6, -70], "Q", [20, -56], [40, -14]]), c) + shine(P(["M", [-26, -60], "Q", [-8, -68], [10, -66]]), c);
      case "side_part":
        // a neat side parting, the hair combed over to one side with a soft wave
        return S.path(P(["M", [-50, -8], "C", [-58, -46], [-44, -74], [-14, -78], "C", [10, -82], [40, -76], [52, -56], "C", [58, -40], [54, -22], [50, -8],
          "L", [45, -14], "C", [44, -28], [38, -38], [26, -42], "C", [12, -46], [-6, -46], [-18, -50], "L", [-22, -56], "Q", [-30, -44], [-40, -36],
          "Q", [-45, -24], [-46, -14], "Z"]), c, ln) +
          strands(P(["M", [-20, -70], "C", [0, -66], [24, -60], [40, -46], "M", [-10, -74], "C", [10, -72], [30, -66], [46, -54], "M", [-22, -56], "Q", [-26, -66], [-14, -76]]), c) +
          shine(P(["M", [0, -72], "C", [14, -70], [28, -64], [38, -56]]), c);
      default: // short: close at the sides (ears free), volume on top, a fringe swept to the side with a few soft locks
        return S.path(P(["M", [-48, -14], "C", [-53, -40], [-50, -64], [-24, -76], "Q", [-8, -85], [8, -81], "Q", [27, -85], [41, -72], "C", [53, -61], [54, -40], [48, -14],
          "L", [44, -14], "Q", [43, -30], [38, -38], "Q", [32, -34], [26, -31], "Q", [27, -40], [18, -45], "Q", [10, -36], [1, -35], "Q", [4, -44], [-6, -49],
          "Q", [-16, -44], [-27, -45], "Q", [-36, -44], [-40, -36], "Q", [-44, -27], [-44, -14], "Z"]), c, ln) +
          strands(P(["M", [-10, -76], "Q", [4, -62], [12, -47], "M", [16, -78], "Q", [28, -62], [30, -42], "M", [-28, -70], "Q", [-22, -58], [-16, -48], "M", [-44, -46], "Q", [-42, -36], [-40, -30]]), c) +
          shine(P(["M", [-30, -66], "Q", [-16, -75], [-2, -75]]), c) + shine(P(["M", [12, -76], "Q", [22, -79], [32, -72]]), c, 3.5);
    }
  }
  // a soft shadow the fringe casts on the forehead (clipped to the face)
  function hairShadow(R, ox) {
    const h = R.L.hair;
    if (["bald", "hijab"].includes(h)) return "";
    const W = warp(ox);
    const y0 = { long: -50, wavy: -50, bob: -50, braids: -50, ponytail: -46, bun: -46, topknot: -46, long_male: -44, side_part: -46, buzz: -40, spiky: -38, mohawk: -70 }[h] ?? -38;
    return S.path(`M${f(W(-46))},${y0 + 8} Q${f(W(0))},${y0 - 2} ${f(W(46))},${y0 + 8} L${f(W(46))},${y0 - 14} L${f(W(-46))},${y0 - 14} Z`, "#000", { opacity: 0.09 });
  }

  // ------------------------------------------------------------------ headwear seen from the front (head space)
  const HF = {
    cap: (R, ox) => { const c = I().col(R.L.headwear_color, "#b8402e"); return S.path("M-52,-14 Q-54,-72 0,-72 Q54,-72 52,-14 Z", c) + S.path(`M${ox - 56},-18 Q${ox},-34 ${ox + 56},-18 Q${ox + 50},-4 ${ox},-8 Q${ox - 50},-4 ${ox - 56},-18 Z`, shade(c, -0.25)); },
    tupi: (R) => { const c = I().col(R.L.headwear_color, "#f4f1ea"); return S.path("M-50,-30 Q-50,-74 0,-74 Q50,-74 50,-30 Q0,-40 -50,-30 Z", c, I().lum(c) > 0.78 ? { stroke: shade(c, -0.18), "stroke-width": 3 } : {}) +
      [-30, -12, 6, 24].map((x) => S.path(`M${x},-46 l6,-8 l6,8 l-6,8 Z`, "none", { stroke: shade(c, -0.25), "stroke-width": 2 })).join(""); },
    headscarf: (R, ox) => { const c = I().col(R.L.headwear_color, "#2f7a5f"), b = I().col(R.L.trim_color, "#b8302a");
      return S.path(`M-62,74 Q-72,-82 0,-82 Q72,-82 62,74 L50,80 Q52,0 ${ox + 32},-38 Q${ox},-56 ${ox - 32},-38 Q-52,0 -50,80 Z`, c) +
        S.path(`M-50,80 Q-52,0 ${ox - 32},-38 Q${ox},-56 ${ox + 32},-38 Q52,0 50,80`, "none", { stroke: b, "stroke-width": 7 }); },
    crown: () => S.path("M-40,-50 L-40,-90 L-22,-68 L0,-100 L22,-68 L40,-90 L40,-50 Z", GOLD) + S.rect(-42, -56, 84, 12, shade(GOLD, -0.15), { rx: 3 }) + S.circ(0, -50, 6, "#b8302a") + S.circ(-24, -50, 4, "#2f6f9f") + S.circ(24, -50, 4, "#3f8f5a"),
    tiara: () => S.path("M-32,-52 L-14,-62 L0,-78 L14,-62 L32,-52 Z", GOLD) + S.circ(0, -62, 5, "#7fd0e6"),
    turban: (R) => { const c = I().col(R.L.headwear_color, "#efe6d2"); return S.path("M-58,-10 Q-66,-92 0,-92 Q66,-92 58,-10 Q0,-30 -58,-10 Z", c) + S.path("M-54,-30 Q0,-80 54,-30 M-50,-50 Q0,-96 50,-50", "none", { stroke: shade(c, -0.15), "stroke-width": 4 }) + S.circ(0, -40, 8, "#b8302a"); },
    fez: () => S.path("M-30,-44 L-24,-96 L24,-96 L30,-44 Z", "#b8302a") + S.line(0, -96, 20, -70, "#1d1d1f", 3),
    roman_helmet: (R, ox) => { const crest = R.L.crest_color || "#b8302a";
      return S.path(`M-56,40 Q-60,-74 0,-74 Q60,-74 56,40 L42,40 L40,-8 Q${ox},-30 -40,-8 L-42,40 Z`, METAL) + S.rect(-50, -20, 100, 9, shade(METAL, -0.2), { rx: 3 }) +
        S.path("M-14,-70 Q0,-140 14,-70 Z", crest) + S.rect(-16, -76, 32, 12, shade(crest, -0.2), { rx: 4 }); },
    greek_helmet: (R, ox) => S.path(`M-56,46 Q-62,-76 0,-76 Q62,-76 56,46 L30,46 L28,6 L${ox + 6},6 L${ox + 6},40 L${ox - 6},40 L${ox - 6},6 L-28,6 L-30,46 Z`, "#c4913f") + S.path("M-12,-70 Q0,-150 12,-70 Z", R.L.crest_color || "#2b2b30"),
    knight_helmet: () => S.path("M-56,50 L-56,-56 Q0,-82 56,-56 L56,50 Z", METAL) + S.rect(-46, -14, 92, 9, "#1d1d1f") + S.rect(-46, 4, 92, 6, "#1d1d1f", { opacity: 0.6 }) + S.line(0, -76, 0, 50, shade(METAL, -0.25), 4),
    kabuto: () => S.path("M-60,30 Q-64,-66 0,-66 Q64,-66 60,30 L48,10 Q0,-10 -48,10 Z", "#2b2b30") + S.path("M0,-60 Q-30,-120 -56,-118 M0,-60 Q30,-120 56,-118", "none", { stroke: GOLD, "stroke-width": 7, "stroke-linecap": "round" }) + S.rect(-50, -14, 100, 8, GOLD),
    conical_helmet: () => S.path("M-54,-4 Q-50,-72 0,-100 Q50,-72 54,-4 Q0,-22 -54,-4 Z", METAL) + S.rect(-5, -20, 10, 40, METAL, { rx: 3 }),
    nemes: (R, ox) => S.path(`M-74,110 L-60,-30 Q-60,-72 0,-72 Q60,-72 60,-30 L74,110 L48,110 L44,-6 Q0,-24 -44,-6 L-48,110 Z`, "#e2c25a") +
      [-64, -54, 54, 64].map((x) => S.line(x, -10, x * 1.1, 104, "#2f5f9f", 4)).join("") + S.rect(-46, -34, 92, 10, "#2f5f9f") + S.path(`M${ox - 6},-36 q6,-18 12,0 Z`, GOLD),
    pirate_hat: () => S.path("M-80,-36 Q0,-60 80,-36 Q50,-96 0,-100 Q-50,-96 -80,-36 Z", "#1f1c1b") + S.path("M-80,-36 Q0,-60 80,-36", "none", { stroke: GOLD, "stroke-width": 4 }) + S.circ(0, -72, 10, "#f2efe8"),
    cowboy_hat: () => S.ell(0, -42, 92, 14, "#8a5a32") + S.path("M-44,-44 Q-46,-98 0,-96 Q46,-98 44,-44 Z", "#9a6a3c") + S.rect(-44, -56, 88, 10, "#3a2a20"),
    top_hat: () => S.ell(0, -46, 66, 10, "#1d1d1f") + S.rect(-40, -134, 80, 90, "#26262b", { rx: 4 }) + S.rect(-40, -64, 80, 12, "#7a2e3a"),
    bowler: () => S.ell(0, -44, 64, 10, "#26262b") + S.path("M-44,-44 Q-44,-104 0,-104 Q44,-104 44,-44 Z", "#26262b"),
    wizard_hat: (R) => { const c = I().col(R.L.headwear_color, "#2f3f7f"); return S.ell(0, -44, 84, 14, shade(c, -0.15)) + S.path("M-48,-46 L8,-206 L48,-46 Z", c) + S.circ(-6, -100, 6, "#e2c25a") + S.circ(14, -140, 4, "#e2c25a"); },
    witch_hat: () => S.ell(0, -44, 88, 14, "#1d1d1f") + S.path("M-46,-46 Q-10,-150 40,-196 Q20,-140 48,-46 Z", "#26262b") + S.rect(-46, -62, 94, 12, "#6a3f8f"),
    chef_hat: () => S.path("M-42,-44 L-38,-78 Q-66,-104 -36,-122 Q0,-146 36,-122 Q66,-104 38,-78 L42,-44 Z", "#fbfaf6", { stroke: "#ddd8cc", "stroke-width": 3 }) + S.rect(-43, -56, 86, 14, "#ece8e0", { rx: 4 }),
    beanie: (R) => { const c = I().col(R.L.headwear_color, "#d9622b"); return S.path("M-54,-16 Q-58,-82 0,-82 Q58,-82 54,-16 Z", c) + S.rect(-56, -26, 112, 16, shade(c, -0.15), { rx: 6 }) + S.circ(0, -88, 10, shade(c, 0.2)); },
    hard_hat: () => S.path("M-56,-22 Q-56,-86 0,-86 Q56,-86 56,-22 Z", "#f2c230") + S.rect(-66, -28, 132, 10, "#e0ae20", { rx: 4 }),
    police_cap: () => S.path("M-52,-36 L-60,-74 Q0,-94 60,-74 L52,-36 Z", "#26304a") + S.path("M-40,-36 Q0,-20 40,-36 L40,-30 Q0,-14 -40,-30 Z", "#1d1d1f") + S.circ(0, -58, 9, GOLD),
    military_cap: () => S.path("M-52,-36 L-60,-70 Q0,-90 60,-70 L52,-36 Z", "#4a5a3e") + S.path("M-40,-36 Q0,-20 40,-36 L40,-30 Q0,-14 -40,-30 Z", "#2b2b20") + S.circ(0, -56, 8, GOLD),
    army_helmet: () => S.path("M-60,-8 Q-60,-86 0,-86 Q60,-86 60,-8 Z", "#5a6648") + S.line(-64, -8, 64, -8, "#4a5638", 7),
    astronaut_helmet: () => S.circ(0, -6, 86, "rgba(190,225,240,0.25)", { stroke: "#eceae6", "stroke-width": 8 }) + S.path("M30,-70 Q56,-50 60,-16", "none", { stroke: "#ffffff", "stroke-width": 8, opacity: 0.6 }),
    space_visor: (R, ox, T) => S.rect(ox - 44, -26, 88, 26, "#4fe3ff", { rx: 13, opacity: 0.75 + 0.2 * Math.sin(T * 3) }),
    halo: (R, ox, T) => S.ell(0, -90 + Math.sin(T * 2) * 3, 42, 10, "none", { stroke: "#f2d36b", "stroke-width": 7 }),
    horns: () => S.path("M-30,-50 Q-56,-90 -36,-106 Q-40,-80 -16,-56 Z M30,-50 Q56,-90 36,-106 Q40,-80 16,-56 Z", "#b8302a"),
    headband: (R) => S.rect(-54, -34, 108, 12, I().col(R.L.headwear_color, "#b8302a"), { rx: 4 }),
    ninja_mask: (R, ox) => S.path(`M-58,50 Q-64,-74 0,-74 Q64,-74 58,50 Q0,76 -58,50 Z M${ox - 40},-24 L${ox + 40},-24 L${ox + 40},4 L${ox - 40},4 Z`, "#1f1f24", { "fill-rule": "evenodd" }),
    hood: (R, ox) => { const c = I().col(R.L.headwear_color, "#3a2f45"); return S.path(`M-70,96 Q-80,-86 0,-86 Q80,-86 70,96 L50,96 Q52,-10 ${ox + 30},-40 Q${ox},-58 ${ox - 30},-40 Q-52,-10 -50,96 Z`, c); },
    graduation_cap: () => S.path("M-74,-64 L0,-86 L74,-64 L0,-44 Z", "#1d1d1f") + S.rect(-38, -62, 76, 20, "#1d1d1f") + S.line(60, -66, 64, -24, GOLD, 3) + S.circ(64, -22, 5, GOLD),
    bandana: (R) => S.path("M-56,-12 Q-58,-74 0,-74 Q58,-74 56,-12 Z", I().col(R.L.headwear_color, "#b8302a")) + [[-20, -50], [10, -40], [30, -56]].map(([x, y]) => S.circ(x, y, 4, "#f2efe8")).join(""),
    santa_hat: () => S.path("M-52,-34 Q-20,-116 40,-104 Q60,-70 70,-44 L52,-34 Z", "#c0302a") + S.rect(-58, -44, 116, 18, "#f6f4ef", { rx: 9 }) + S.circ(72, -42, 12, "#f6f4ef"),
    flower_crown: () => [-44, -22, 0, 22, 44].map((x, i) => S.circ(x, -54 + Math.abs(x) * 0.15, 9, ["#e58a8a", "#f2d36b", "#9fd1e6", "#e58a8a", "#c8a2ff"][i])).join(""),
    laurel: () => { let s = ""; for (let i = 0; i < 12; i++) { const an = Math.PI * (1.0 + i * 0.09), x = Math.cos(an) * 52, y = Math.sin(an) * 40 - 26; s += S.ell(x, y, 11, 5, i % 2 ? "#c9a240" : "#e2c25a", { transform: `rotate(${f(an * 57 + 90)} ${f(x)} ${f(y)})` }); } return s; }
  };
  HF.hijab = (R, ox) => hairFront(Object.assign({}, R, { L: Object.assign({}, R.L, { hair: "hijab", hijab_color: R.L.headwear_color || R.L.hijab_color }) }), ox);
  HF.taqiyah = HF.tupi; HF.prayer_cap = HF.tupi; HF.dupatta = HF.headscarf; HF.orna = HF.headscarf; HF.scarf = HF.headscarf;
  FR.HEADWEAR = Object.keys(HF);
  const HIDES = new Set(["roman_helmet", "greek_helmet", "nemes", "turban", "conical_helmet", "knight_helmet", "kabuto", "ninja_mask", "hood", "hard_hat",
                         "army_helmet", "police_cap", "military_cap", "bandana", "beanie", "pirate_hat", "hijab", "headscarf", "dupatta", "orna", "tupi",
                         "taqiyah", "prayer_cap", "cap", "astronaut_helmet"]);
  const PARTIAL = new Set(["tupi", "taqiyah", "prayer_cap", "headscarf", "dupatta", "orna", "cap", "astronaut_helmet"]);  // hair still shows at the sides

  // ------------------------------------------------------------------ head (front / three-quarter)
  function head(a, R, ctx, talking, env, turn, gaze, lookDown, brow, mouthP) {
    const L = R.L, T = ctx.T, X = I(), An = FS.anat, E = Object.assign({}, X.EXPR[a.expression] || X.EXPR.neutral);
    const skin = R.skin, skinD = shade(skin, -0.14), skinDD = shade(skin, -0.3), line = shade(skin, -0.38);
    const tt = clamp(Math.abs(turn) / 0.45), ox = turn * 34;
    const female = L.gender === "female";
    let hw = (L.headwear && L.headwear !== "none") ? L.headwear : "none";
    if (L.hair === "hijab" && hw === "none") hw = "hijab";
    const hides = HIDES.has(hw), partial = PARTIAL.has(hw);
    const per = 3.1 + (a._seed % 17) / 10, bt = (T + (a._seed % 23) / 7) % per;
    const blink = bt < 0.14 ? 1 - Math.sin((bt / 0.14) * Math.PI) : 1;
    let s = "";
    if (L.species === "robot") {
      s += S.line(0, -56, 0, -90, "#6f777e", 4) + S.circ(0, -94, 7, "#ff6b4a", { opacity: 0.6 + 0.4 * Math.sin(T * 4) });
      s += S.rect(-50, -56, 100, 104, skin, { rx: 24, stroke: shade(skin, -0.3), "stroke-width": 3 }) + S.rect(ox - 38, -28, 76, 28, "#20242c", { rx: 14 });
      const eh = Math.max(2, 9 * blink * (E.eye || 1));
      s += S.ell(ox - 16, -14, 7, eh, "#4fe3ff") + S.ell(ox + 16, -14, 7, eh, "#4fe3ff");
      const mo = mouthP ? 4 + mouthP.h * 14 : 4;
      s += S.rect(ox - 18, 18, 36, mo, "#20242c", { rx: 4 }) + [-10, 0, 10].map((d) => S.line(ox + d, 20, ox + d, 18 + mo - 2, "#4fe3ff", 2, { opacity: 0.6 })).join("");
      if (hw !== "none" && HF[hw]) s += HF[hw](R, ox, T);
      return s;
    }
    const scarf = ["hijab", "headscarf", "dupatta", "orna", "scarf"].includes(hw);
    if (!hides || (partial && !scarf)) s += hairBack(R, ox);
    if (scarf) s += hairBack(Object.assign({}, R, { L: Object.assign({}, L, { hair: "hijab", hijab_color: L.headwear_color }) }), ox);
    const W = warp(ox), P = (pts) => pathW(pts, W);
    // ears (the far ear moves towards the middle as the head turns; the near ear hides behind the cheek)
    const ear = (x, flip) => S.path(`M${f(x)},${-14} C${f(x + flip * 14)},${-22} ${f(x + flip * 17)},${4} ${f(x + flip * 11)},${16} Q${f(x + flip * 6)},${24} ${f(x)},${18} Z`, skin, { stroke: line, "stroke-width": 2.1 }) +
      S.path(`M${f(x + flip * 3)},${-8} C${f(x + flip * 10)},${-12} ${f(x + flip * 12)},${4} ${f(x + flip * 7)},${10} Q${f(x + flip * 4)},${8} ${f(x + flip * 5)},${2}`, "none", { stroke: skinDD, "stroke-width": 1.9, opacity: 0.55, "stroke-linecap": "round" });
    if (tt < 0.6 && !scarf) s += ear(45, 1);
    if (!scarf && tt < 0.35) s += ear(-45, -1);
    // face: temples, cheekbones, a soft jaw and a rounded chin; in three-quarter the chin and jaw move with the turn
    const faceD = P(["M", [-45, -30], "C", [-47, -6], [-46, 16], [-41, 30], "C", [-36, 44], [-20, 58], [0, 61], "C", [20, 58], [36, 44], [41, 30],
                     "C", [46, 16], [47, -6], [45, -30], "C", [40, -66], [-40, -66], [-45, -30], "Z"]);
    const linelessFace = FS.STYLE_MODE === "lineless";
    s += S.path(faceD, skin, linelessFace ? { stroke: shade(skin, -0.16), "stroke-width": 0.9, "stroke-linejoin": "round" } : { stroke: line, "stroke-width": 2.2, "stroke-linejoin": "round" });
    const fid = `fc${a._seed}`;
    let shadeIn = "";
    // soft shading: down the far side, under the cheekbone, under the lower lip; a warm glow on the near cheek
    shadeIn += S.path(P(["M", [-60, -40], "L", [-36, -40], "C", [-38, -10], [-34, 22], [-22, 46], "C", [-14, 56], [-6, 62], [0, 66], "L", [-60, 66], "Z"]), skinD, { opacity: 0.28 + tt * 0.32 });
    shadeIn += S.path(P(["M", [-8, 50], "Q", [0, 55], [8, 50], "Q", [0, 60], [-8, 50], "Z"]), skinD, { opacity: 0.5 });
    shadeIn += hairShadow(R, ox);
    if (tt > 0.3) shadeIn += S.ell(W(-44) + 6, 2, 12, 22, skinD, { opacity: 0.25 });
    s += `<defs><clipPath id="${fid}"><path d="${faceD}"/></clipPath></defs><g clip-path="url(#${fid})">${shadeIn}</g>`;
    if (L.species === "zombie") s += S.path("M-20,-34 l10,8 l-6,6", "none", { stroke: "#6a7a5a", "stroke-width": 3 });
    // beard (under the mouth line)
    const bc = R.hairC, cx = W(0);
    const bl = { stroke: shade(bc, -0.35), "stroke-width": 1.8, "stroke-linejoin": "round" };
    if (L.beard === "full") s += S.path(P(["M", [-44, -2], "C", [-46, 30], [-30, 62], [0, 72], "C", [30, 62], [46, 30], [44, -2], "L", [38, -2], "C", [38, 24], [24, 38], [14, 36],
      "Q", [0, 30], [-14, 36], "C", [-24, 38], [-38, 24], [-38, -2], "Z"]), bc, bl) +
      S.path(P(["M", [-36, 22], "q", "4,12 2,22", "M", [36, 22], "q", "-4,12 -2,22", "M", [-10, 56], "q", "2,8 0,12", "M", [10, 56], "q", "-2,8 0,12"]), "none", { stroke: shade(bc, 0.2), "stroke-width": 2, opacity: 0.6 });
    else if (L.beard === "long") s += S.path(P(["M", [-44, -2], "C", [-48, 50], [-24, 120], [0, 138], "C", [24, 120], [48, 50], [44, -2], "L", [38, -2], "C", [38, 24], [24, 38], [14, 36],
      "Q", [0, 30], [-14, 36], "C", [-24, 38], [-38, 24], [-38, -2], "Z"]), bc, bl) +
      S.path(P(["M", [-12, 58], "Q", [-8, 96], [0, 126], "M", [12, 56], "Q", [14, 90], [6, 118], "M", [-28, 40], "Q", [-26, 70], [-14, 96]]), "none", { stroke: shade(bc, 0.2), "stroke-width": 2.4, opacity: 0.6 });
    else if (L.beard === "stubble") s += S.path(P(["M", [-42, 6], "C", [-40, 40], [-20, 60], [0, 62], "C", [20, 60], [40, 40], [42, 6], "C", [30, 40], [14, 42], [0, 42], "C", [-14, 42], [-30, 40], [-42, 6], "Z"]), bc, { opacity: 0.18 });
    else if (L.beard === "goatee") s += S.path(P(["M", [-14, 46], "Q", [0, 76], [14, 46], "Q", [0, 52], [-14, 46], "Z"]), bc, bl);
    // cheeks
    const blushC = E.blush ? "#e07a76" : (female ? "#e8907c" : "#d98a72");
    s += S.ell(W(-28), 22, 12 * (1 - 0.25 * tt), 7, blushC, { opacity: E.blush ? 0.55 : (female ? 0.33 : 0.2) }) +
      S.ell(W(28), 22, 12, 7, blushC, { opacity: E.blush ? 0.55 : (female ? 0.33 : 0.2) });
    // nose: a gentle curve down the near side of the bridge and a small rounded tip
    const nx = W(4) + tt * 4;
    if (tt > 0.2) s += S.path(`M${f(nx - 4)},-10 C${f(nx + 2)},2 ${f(nx + 9)},10 ${f(nx + 7)},16 C${f(nx + 5)},21 ${f(nx - 1)},21 ${f(nx - 5)},18`, "none", { stroke: skinDD, "stroke-width": 2.5, "stroke-linecap": "round", opacity: 0.85 });
    else s += S.path(`M${f(nx - 9)},15 Q${f(nx - 10)},21 ${f(nx - 3)},21 M${f(nx + 3)},21 Q${f(nx + 10)},21 ${f(nx + 9)},15 M${f(nx + 3)},-2 Q${f(nx + 6)},8 ${f(nx + 4)},14`, "none",
      { stroke: skinDD, "stroke-width": 2.3, "stroke-linecap": "round", opacity: 0.75 });
    s += S.ell(nx, 20, 6, 2.4, skinDD, { opacity: 0.2 });
    // mouth (lip-synced)
    const sm = E.smile, mx = W(2) + tt * 2, my = 37;
    const lip = female ? (L.lip_color || shade("#b5524e", (skin === X.SKIN.light || skin === X.SKIN.fair) ? 0.15 : -0.05)) : shade(skin, -0.2);
    s += An.mouth(mx, my, mouthP, talking ? sm * 0.6 : sm, { skin, lip, scale: 1, oMouth: E.oMouth, open: talking ? 0 : E.open, id: `${a._seed}`,
      lineColor: ["full", "long"].includes(L.beard) ? shade(bc, 0.25) : "#4a2620" });
    if (["mustache", "full", "goatee", "long"].includes(L.beard)) s += S.path(`M${f(mx - 23)},${f(my - 7)} Q${f(mx - 11)},${f(my - 20)} ${f(mx)},${f(my - 13)} Q${f(mx + 11)},${f(my - 20)} ${f(mx + 23)},${f(my - 7)} Q${f(mx + 11)},${f(my - 9)} ${f(mx)},${f(my - 10)} Q${f(mx - 11)},${f(my - 9)} ${f(mx - 23)},${f(my - 7)} Z`, bc, bl);
    // eyes
    let eo = E.eye * blink;
    if (E.closed || a.action === "sleep") eo = 0;
    const lk = E.look || [0, 0];
    const lx = clamp(gaze * 4 + lk[0] * 3 + turn * 6, -5, 5), ly = lk[1] * 4 + lookDown * 4;
    const eyes = [[W(-19), 1 - 0.18 * tt], [W(19), 1 - 0.06 * tt]];
    const iris = L.eye_color ? X.col(L.eye_color, "#4a2c1c") : "#4a2c1c";
    eyes.forEach(([ex, ew], i) => {
      s += An.eye(ex, -5, { w: ew, open: eo, lx: lx * ew, ly: ly * eo, pupil: E.pupil, iris, lash: female, flip: i ? 1 : -1, id: `${a._seed}_${i}`,
        white: L.species === "zombie" ? "#e8e4c8" : "#fbf8f2" });
      if (L.glasses) s += S.circ(ex, -5, 16 * Math.max(0.75, ew), "rgba(255,255,255,0.12)", { stroke: "#3a2a20", "stroke-width": 3.2 });
    });
    if (L.glasses) s += S.path(`M${f(eyes[0][0] + 15)},-7 Q${f(W(0))},-12 ${f(eyes[1][0] - 15)},-7`, "none", { stroke: "#3a2a20", "stroke-width": 3 }) +
      S.line(eyes[0][0] - 16, -7, W(-46), -3, "#3a2a20", 3) + (tt < 0.7 ? S.line(eyes[1][0] + 16, -7, W(46), -3, "#3a2a20", 3) : "");
    if (L.accessory === "sunglasses") s += S.rect(eyes[0][0] - 15, -15, 30, 18, "#1d1d1f", { rx: 7 }) + S.rect(eyes[1][0] - 14, -15, 28 * eyes[1][1], 18, "#1d1d1f", { rx: 7 }) + S.line(eyes[0][0] + 14, -9, eyes[1][0] - 13, -9, "#1d1d1f", 3);
    if (L.accessory === "earrings") s += S.circ(W(-46), 24, 5, GOLD) + (tt < 0.7 ? S.circ(W(46), 24, 5, GOLD) : "");
    // eyebrows (tapered, they move with the feeling and lift on stressed words)
    const [bt2, braise] = E.brow;
    const bcol = L.hair === "bald" ? shade(skin, -0.45) : (L.hair_color === "white" || L.hair_color === "grey" ? shade(R.hairC, -0.25) : shade(R.hairC, -0.05));
    const by = -26 - braise - brow;
    s += An.brow(eyes[0][0] + 10 * eyes[0][1], eyes[0][0] - 13 * eyes[0][1], by, bt2, 0, bcol, female ? 4.6 : 6.4);
    s += An.brow(eyes[1][0] - 10 * eyes[1][1], eyes[1][0] + 13 * eyes[1][1], by, bt2, 0, bcol, female ? 4.6 : 6.4);
    if (L.age_group === "elder") {
      // Subtle editorial age craft: gentle under-eye bags, temple grey tint & smile creases
      s += S.path(`M${f(eyes[0][0] - 9)},6 Q${f(eyes[0][0])},12 ${f(eyes[0][0] + 9)},6 M${f(eyes[1][0] - 9)},6 Q${f(eyes[1][0])},12 ${f(eyes[1][0] + 9)},6`, "none", { stroke: skinDD, "stroke-width": 1.4, opacity: 0.42, "stroke-linecap": "round" });
      s += S.path(`M${f(W(-16))},-38 Q${f(W(0))},-42 ${f(W(16))},-38`, "none", { stroke: skinDD, "stroke-width": 1.2, opacity: 0.35, "stroke-linecap": "round" });
    }
    if (E.tears || a.tears) {
      const k1 = (T * 0.65) % 1, k2 = (T * 0.65 + 0.45) % 1;
      s += S.path(`M${f(eyes[0][0] - 2)},${f(6 + k1 * 34)} q4,8 0,13 q-4,-5 0,-13 Z`, "#9ed4f5", { opacity: (1 - k1) * 0.9 });
      s += S.path(`M${f(eyes[1][0] + 2)},${f(6 + k2 * 34)} q4,8 0,13 q-4,-5 0,-13 Z`, "#9ed4f5", { opacity: (1 - k2) * 0.85 });
    }
    if (!hides) s += hairFront(R, ox);
    if (!scarf && tt >= 0.35 && (!hides || partial) && !['long', 'wavy', 'bob', 'braids', 'long_male', 'afro'].includes(L.hair)) s += ear(-43, -1);
    else if (partial && !scarf && hw !== "astronaut_helmet") s += hairFront(Object.assign({}, R, { L: Object.assign({}, L, { hair: L.hair === "bald" ? "bald" : "buzz" }) }), ox);
    if (L.accessory === "flower") s += S.circ(-40, -40, 9, "#f2b33d") + S.circ(-40, -40, 4, "#d9622b");
    if (hw !== "none") s += HF[hw] ? HF[hw](R, ox, T) : (FS.custom && FS.custom.get(hw) ? FS.custom.headwear(hw, FS.P) : S.g(FS.wardrobe.headwear(hw, R, T), { transform: "translate(-8,0)" }));
    return s;
  }

  function backHead(R, ctx) {
    const L = R.L, c = R.hairC;
    let hw = L.headwear && L.headwear !== "none" ? L.headwear : (L.hair === "hijab" ? "hijab" : "none");
    let s = S.ell(-48, 6, 9, 13, R.skin) + S.ell(48, 6, 9, 13, R.skin);
    s += S.path("M-48,-6 Q-50,-60 0,-60 Q50,-60 48,-6 Q48,40 0,58 Q-48,40 -48,-6 Z", R.skin);
    const long = ["long", "wavy", "long_male", "bob", "braids", "ponytail"].includes(L.hair);
    if (L.hair !== "bald" && !HIDES.has(hw)) s += S.path(`M-52,${long ? 90 : 4} Q-58,-68 0,-68 Q58,-68 52,${long ? 90 : 4} Q0,${long ? 110 : 26} -52,${long ? 90 : 4} Z`, c);
    if (L.hair === "bun") s += S.circ(0, -40, 24, c);
    if (["hijab", "headscarf", "dupatta", "orna"].includes(hw)) s += S.path("M-62,80 Q-74,-80 0,-80 Q74,-80 62,80 Z", hw === "hijab" ? hijabColor(R) : I().col(L.headwear_color, "#2f7a5f"));
    else if (hw !== "none" && HF[hw]) {
      if (HIDES.has(hw) && !PARTIAL.has(hw)) {  // a helmet seen from behind is a closed dome
        const hc = /helmet|kabuto|knight|conical/.test(hw) ? (hw === "greek_helmet" ? "#c4913f" : hw === "kabuto" ? "#2b2b30" : hw === "army_helmet" ? "#5a6648" : METAL) : I().col(L.headwear_color, R.top);
        s += S.path("M-58,30 Q-62,-76 0,-76 Q62,-76 58,30 Q0,46 -58,30 Z", hc);
      }
      s += HF[hw](R, 0, ctx.T);
      if (HIDES.has(hw) && !PARTIAL.has(hw)) s += S.path("M-46,-8 L46,-8 L46,30 Q0,44 -46,30 Z", /helmet|knight|conical/.test(hw) ? shade(METAL, -0.08) : I().col(L.headwear_color, R.top));
    }
    return s;
  }

  // ------------------------------------------------------------------ torso decoration seen from the front
  // c = { hw, shY, hipY, tb, main, mainD, trim, skin, T }
  const btn = (x, y0, n, color, gap = 18) => { let s = ""; for (let i = 0; i < n; i++) s += S.circ(x, y0 + i * gap, 3.3, shade(color, 0.05), { stroke: shade(color, -0.3), "stroke-width": 1 }); return s; };
  const fold = (d, c, o = 0.5, w = 1.7) => S.path(d, "none", { stroke: shade(c, -0.32), "stroke-width": w, opacity: o, "stroke-linecap": "round" });
  // pointed shirt collar: a band behind the neck and two flaps meeting under the chin
  const shirtCollar = (c, col, open = false) => {
    const x = c.cx || 0, y = c.shY, ol = { stroke: shade(col, -0.36), "stroke-width": 2, "stroke-linejoin": "round" };
    return S.path(`M${x - 19},${y - 12} Q${x},${y - 4} ${x + 19},${y - 12} L${x + 17},${y - 2} Q${x},${y + 4} ${x - 17},${y - 2} Z`, shade(col, -0.16), ol) +
      S.path(`M${x - 1},${y + (open ? 16 : 6)} L${x - 18},${y - 12} Q${x - 26},${y - 6} ${x - 33},${y + 6} L${x - 13},${y + 27} Z`, col, ol) +
      S.path(`M${x + 1},${y + (open ? 16 : 6)} L${x + 18},${y - 12} Q${x + 26},${y - 6} ${x + 33},${y + 6} L${x + 13},${y + 27} Z`, col, ol);
  };
  const lapels = (c, inner) => {
    const x = c.cx || 0, y = c.shY, m = c.main, ol = { stroke: shade(m, -0.4), "stroke-width": 2, "stroke-linejoin": "round" };
    return S.path(`M${x - c.hw * 0.4},${y - 6} L${x},${y + 82} L${x + c.hw * 0.4},${y - 6} Z`, inner) + shirtCollar(c, inner) +
      S.path(`M${x - c.hw * 0.4},${y - 6} L${x - 4},${y + 84} L${x - c.hw * 0.5},${y + 34} L${x - c.hw * 0.66},${y + 26} L${x - c.hw * 0.58},${y + 6} Z`, shade(m, 0.06), ol) +
      S.path(`M${x + c.hw * 0.4},${y - 6} L${x + 4},${y + 84} L${x + c.hw * 0.5},${y + 34} L${x + c.hw * 0.66},${y + 26} L${x + c.hw * 0.58},${y + 6} Z`, shade(m, 0.06), ol);
  };
  const tie = (c, color) => { const x = (c.cx || 0); return S.path(`M${x - 7},${c.shY + 10} L${x + 7},${c.shY + 10} L${x + 4},${c.shY + 18} L${x + 11},${c.shY + 74} L${x},${c.shY + 88} L${x - 11},${c.shY + 74} L${x - 4},${c.shY + 18} Z`, color, { stroke: shade(color, -0.35), "stroke-width": 1.8, "stroke-linejoin": "round" }) +
    S.path(`M${x - 7},${c.shY + 10} L${x + 7},${c.shY + 10} L${x + 4},${c.shY + 19} L${x - 4},${c.shY + 19} Z`, shade(color, -0.12)); };
  const placket = (c, n = 4, gap = 18, top = 14) => { const x = (c.cx || 0) + 3; return S.line(x - 4, c.shY + 6, x - 4, c.shY + top + gap * n, shade(c.main, -0.3), 1.6, { opacity: 0.8 }) +
    S.line(x + 6, c.shY + 6, x + 6, c.shY + top + gap * n, shade(c.main, -0.3), 1.6, { opacity: 0.5 }) + btn(x + 1, c.shY + top, n, c.main, gap); };
  const pocket = (c, x, y, col) => S.path(`M${x - 13},${y} L${x + 13},${y} L${x + 13},${y + 24} Q${x},${y + 29} ${x - 13},${y + 24} Z`, col, { stroke: shade(col, -0.32), "stroke-width": 1.7, "stroke-linejoin": "round" }) +
    S.path(`M${x - 14},${y - 2} L${x + 14},${y - 2} L${x + 14},${y + 7} Q${x},${y + 11} ${x - 14},${y + 7} Z`, shade(col, -0.05), { stroke: shade(col, -0.32), "stroke-width": 1.7, "stroke-linejoin": "round" }) +
    S.circ(x, y + 6, 2.2, shade(col, -0.3));
  const bodyFolds = (c) => fold(`M${-c.hw + 6},${c.shY + 44} q12,4 22,0 M${c.hw - 6},${c.shY + 44} q-12,4 -22,0 M${-c.hw + 10},${c.hipY - 34} q14,8 28,4 M${c.hw - 12},${c.hipY - 30} q-12,6 -24,2`, c.main, 0.45);
  const beltF = (c, color, buckle) => S.rect(-c.hw + 2, c.hipY - 7, c.hw * 2 - 4, 11, color, { rx: 4, stroke: shade(color, -0.3), "stroke-width": 1.5 }) +
    (buckle ? S.rect((c.cx || 0) - 8, c.hipY - 9, 16, 15, buckle, { rx: 3, stroke: shade(buckle, -0.35), "stroke-width": 1.5 }) : "");
  const FD = {
    shirt: (c) => shirtCollar(c, shade(c.main, 0.03)) + placket(c, 5, 22, 30) + pocket(c, (c.cx || 0) - c.hw * 0.46, c.shY + 38, c.main) + bodyFolds(c),
    polo: (c) => shirtCollar(c, shade(c.main, 0.05), true) + placket(c, 2, 16, 22) + bodyFolds(c),
    uniform: (c) => FD.shirt(c) + pocket(c, (c.cx || 0) + c.hw * 0.46, c.shY + 38, c.main),
    school_uniform: (c) => FD.shirt(c) + tie(c, c.trim || "#26304a"),
    suit: (c) => lapels(c, "#f4f1ea") + tie(c, "#8f2f2f") + btn((c.cx || 0) - 1, c.shY + 98, 2, shade(c.main, -0.25), 24) +
      S.path(`M${(c.cx || 0) - c.hw * 0.62},${c.shY + 44} l16,0 l-2,4 l-12,0 Z`, "#f4f1ea") + fold(`M${(c.cx || 0) - c.hw * 0.66},${c.hipY - 26} l20,0 M${(c.cx || 0) + c.hw * 0.66},${c.hipY - 26} l-20,0`, c.main, 0.6, 2) + bodyFolds(c),
    business: (c) => FD.suit(c),
    blazer: (c) => lapels(c, I().col(c.L.shirt_color, "#f2efe8")) + btn((c.cx || 0) - 1, c.shY + 98, 2, shade(c.main, -0.25), 24) + bodyFolds(c),
    panjabi: (c) => { const x = c.cx || 0;   // band collar, a long button placket, side seams
      return S.path(`M${x - 17},${c.shY - 13} Q${x},${c.shY - 5} ${x + 17},${c.shY - 13} L${x + 17},${c.shY - 3} Q${x},${c.shY + 5} ${x - 17},${c.shY - 3} Z`, shade(c.main, -0.06), { stroke: shade(c.main, -0.3), "stroke-width": 1.8 }) +
        S.path(`M${x - 6},${c.shY - 2} L${x + 8},${c.shY - 2} L${x + 8},${c.shY + 78} L${x - 6},${c.shY + 78} Z`, shade(c.main, -0.04), { stroke: shade(c.main, -0.28), "stroke-width": 1.6 }) +
        btn(x + 1, c.shY + 14, 4, c.trim && c.trim !== c.main ? c.trim : shade(c.main, -0.15), 17) +
        fold(`M${-c.hw * 0.6},${c.shY + 70} L${-c.hw * 0.62},${c.tb - 6} M${c.hw * 0.6},${c.shY + 70} L${c.hw * 0.62},${c.tb - 6}`, c.main, 0.35) + bodyFolds(c); },
    kurta: (c) => FD.panjabi(c),
    sherwani: (c) => S.line(0, c.shY - 4, 0, c.tb, shade(c.main, -0.15), 3) + btn(6, c.shY + 10, 8, c.trim, 22) + S.rect(-22, c.shY - 10, 44, 12, c.trim, { rx: 4 }),
    saree: (c) => {   // v6: a real saree - pallu draped across the chest over the left shoulder, pleats in front, a wide border
      const m = c.main, b = c.trim, md = shade(m, -0.16);
      const pallu = `M${c.hw * 0.62},${c.shY - 10} Q${c.hw * 1.05},${c.shY - 4} ${c.hw + 8},${c.shY + 30} L${-c.hw * 0.9},${c.hipY + 22} ` +
        `Q${-c.hw * 1.02},${c.hipY + 4} ${-c.hw * 0.78},${c.hipY - 18} Z`;
      let s2 = S.path(pallu, shade(m, 0.07), { stroke: shade(m, -0.35), "stroke-width": 2 });
      s2 += S.path(`M${c.hw * 0.62},${c.shY - 10} L${-c.hw * 0.78},${c.hipY - 18}`, "none", { stroke: b, "stroke-width": 7 });
      s2 += S.path(`M${c.hw + 8},${c.shY + 30} L${-c.hw * 0.9},${c.hipY + 22}`, "none", { stroke: b, "stroke-width": 9 });
      s2 += S.path(`M${c.hw * 0.55},${c.shY + 8} L${-c.hw * 0.6},${c.hipY - 2}`, "none", { stroke: shade(m, -0.12), "stroke-width": 2, opacity: 0.6 });
      for (let i = 0; i < 5; i++) {   // pleats tucked at the waist, opening towards the hem
        const x0 = -10 + i * 6, x1 = -30 + i * 15;
        s2 += S.path(`M${x0},${c.hipY + 26} L${x1},${c.tb - 30}`, "none", { stroke: md, "stroke-width": 2.4, opacity: 0.75 });
      }
      s2 += S.rect(-c.hw * 1.25, c.tb - 32, c.hw * 2.5, 16, b, { rx: 3 }) + S.line(-c.hw * 1.25, c.tb - 38, c.hw * 1.25, c.tb - 38, b, 3);
      return s2;
    },
    salwar: (c) => S.path(`M${-c.hw * 0.55},${c.shY - 8} Q0,${c.shY + 46} ${c.hw * 0.55},${c.shY - 8}`, "none", { stroke: c.trim, "stroke-width": 20, "stroke-linecap": "round" }) +
      S.path(`M${-c.hw * 0.62},${c.shY - 6} L${-c.hw * 0.86},${c.hipY + 40} M${c.hw * 0.62},${c.shY - 6} L${c.hw * 0.86},${c.hipY + 40}`, "none", { stroke: c.trim, "stroke-width": 22, "stroke-linecap": "round" }),
    abaya: (c) => S.line(0, c.shY + 6, 0, c.tb, shade(c.main, 0.15), 3),
    hoodie: (c) => S.path(`M-30,${c.shY - 4} Q0,${c.shY + 30} 30,${c.shY - 4}`, "none", { stroke: c.mainD, "stroke-width": 10 }) + S.line(-10, c.shY + 10, -12, c.shY + 60, "#f2efe8", 3) + S.line(10, c.shY + 10, 12, c.shY + 60, "#f2efe8", 3) +
      S.path(`M${-c.hw * 0.5},${c.hipY - 50} L${c.hw * 0.5},${c.hipY - 50} L${c.hw * 0.4},${c.hipY - 6} L${-c.hw * 0.4},${c.hipY - 6} Z`, c.mainD, { opacity: 0.5 }),
    sweater: (c) => S.path(`M${(c.cx || 0) - 20},${c.shY - 8} Q${c.cx || 0},${c.shY + 14} ${(c.cx || 0) + 20},${c.shY - 8}`, "none", { stroke: shade(c.main, -0.2), "stroke-width": 7 }) +
      S.rect(-c.hw + 4, c.hipY - 14, c.hw * 2 - 8, 14, shade(c.main, -0.15), { opacity: 0.6 }) + bodyFolds(c),
    tshirt: (c) => S.path(`M${(c.cx || 0) - 19},${c.shY - 8} Q${c.cx || 0},${c.shY + 12} ${(c.cx || 0) + 19},${c.shY - 8}`, "none", { stroke: shade(c.main, -0.22), "stroke-width": 5 }) + bodyFolds(c),
    coat: (c) => S.line(0, c.shY + 4, 0, c.tb, c.mainD, 3) + btn(-12, c.shY + 24, 4, c.mainD, 24) + btn(12, c.shY + 24, 4, c.mainD, 24) + lapels(c, shade(c.main, 0.1)),
    lab_coat: (c) => S.path(`M-24,${c.shY - 6} L0,${c.shY + 60} L24,${c.shY - 6} Z`, c.trim) + S.line(0, c.shY + 60, 0, c.tb, shade(c.main, -0.2), 3) +
      S.rect(c.hw * 0.3, c.shY + 40, 24, 26, "none", { stroke: "#d8d2c4", "stroke-width": 2 }) + S.line(c.hw * 0.42, c.shY + 34, c.hw * 0.42, c.shY + 50, "#2f4f8f", 3),
    doctor: (c) => FD.lab_coat(c) + S.path(`M-26,${c.shY} Q-30,${c.shY + 70} -6,${c.shY + 80} M26,${c.shY} Q30,${c.shY + 70} 6,${c.shY + 80}`, "none", { stroke: "#2b2b30", "stroke-width": 4 }) + S.circ(0, c.shY + 84, 7, METAL),
    scrubs: (c) => S.path(`M-20,${c.shY - 6} L0,${c.shY + 24} L20,${c.shY - 6}`, "none", { stroke: shade(c.main, -0.25), "stroke-width": 4 }),
    police: (c) => FD.shirt(c) + beltF(c, "#1d1d1f", METAL) + S.path(`M${-c.hw * 0.5},${c.shY + 30} l8,-8 l8,8 l-2,12 l-12,0 Z`, GOLD),
    military: (c) => FD.shirt(c) + beltF(c, "#3a3a2a", GOLD),
    general: (c) => FD.shirt(c) + beltF(c, "#3a2a20", GOLD) + [0, 1, 2].map((i) => S.rect(-c.hw * 0.6 + i * 10, c.shY + 26, 8, 14, ["#b8402e", "#2f6f9f", GOLD][i])).join(""),
    chef: (c) => btn(-12, c.shY + 16, 4, "#c9c3b5", 22) + btn(12, c.shY + 16, 4, "#c9c3b5", 22),
    apron: (c) => S.path(`M${-c.hw * 0.6},${c.shY + 30} L${c.hw * 0.6},${c.shY + 30} L${c.hw * 0.7},${c.hipY + 60} L${-c.hw * 0.7},${c.hipY + 60} Z`, c.trim),
    toga: (c) => S.path(`M${c.hw - 4},${c.shY - 2} Q${-c.hw * 0.2},${c.shY + 80} ${-c.hw + 4},${c.hipY + 30}`, "none", { stroke: shade(c.main, -0.08), "stroke-width": 34, "stroke-linecap": "round" }) +
      S.path(`M${c.hw - 4},${c.shY - 2} Q${-c.hw * 0.2},${c.shY + 80} ${-c.hw + 4},${c.hipY + 30}`, "none", { stroke: c.trim, "stroke-width": 6 }),
    roman_armor: (c) => {
      let s = S.path(`M${-c.hw + 4},${c.hipY - 4} L${-c.hw + 2},${c.shY + 20} Q0,${c.shY - 6} ${c.hw - 2},${c.shY + 20} L${c.hw - 4},${c.hipY - 4} Z`, METAL);
      for (let i = 1; i < 6; i++) s += S.line(-c.hw + 4, c.shY + 20 + i * (c.hipY - c.shY - 24) / 6, c.hw - 4, c.shY + 20 + i * (c.hipY - c.shY - 24) / 6, shade(METAL, -0.3), 3, { opacity: 0.7 });
      for (let i = 0; i < 7; i++) s += S.rect(-c.hw + 6 + i * ((c.hw * 2 - 12) / 7), c.hipY - 2, (c.hw * 2 - 12) / 7 - 3, 42, "#7a5232", { rx: 3 });
      return s + S.ell(-c.hw + 6, c.shY + 16, 22, 16, shade(METAL, -0.08)) + S.ell(c.hw - 6, c.shY + 16, 22, 16, shade(METAL, -0.08)) + beltF(c, "#5a3a22", GOLD);
    },
    greek_armor: (c) => S.path(`M${-c.hw + 4},${c.hipY} L${-c.hw + 2},${c.shY + 20} Q0,${c.shY - 4} ${c.hw - 2},${c.shY + 20} L${c.hw - 4},${c.hipY} Z`, "#c4913f") +
      S.path(`M-30,${c.shY + 46} q30,16 60,0 M-30,${c.shY + 76} q30,10 60,0`, "none", { stroke: shade("#c4913f", -0.3), "stroke-width": 3 }) + beltF(c, shade("#c4913f", -0.25)),
    knight_armor: (c) => S.path(`M${-c.hw * 0.7},${c.shY + 16} L${c.hw * 0.7},${c.shY + 16} L${c.hw * 0.62},${c.hipY + 60} L${-c.hw * 0.62},${c.hipY + 60} Z`, c.trim) + S.circ(0, c.shY + 70, 16, GOLD) + beltF(c, "#7a5232", GOLD),
    lungi: (c) => "",
    royal_robe: (c) => S.line(0, c.shY + 4, 0, c.tb, c.trim, 7) + S.path(`M${-c.hw - 8},${c.shY + 2} Q0,${c.shY + 46} ${c.hw + 8},${c.shY + 2} Q0,${c.shY + 16} ${-c.hw - 8},${c.shY + 2} Z`, "#f5f2ea") + beltF(c, c.trim)
  };

  // v7 Bangladeshi & South Asian articulated wardrobe upgrades (with secondary cloth sway)
  const _basePanjabi = FD.panjabi;
  FD.panjabi = (c) => {
    const sway = (FS.anat && FS.anat.clothLag ? FS.anat.clothLag(c.T || 0, 17, 1.4, 2.5) : 0);
    const colD = shade(c.main, -0.26), colL = shade(c.main, 0.14);
    let s = _basePanjabi ? _basePanjabi(c) : "";
    // Mandarin band collar + stitched 3-button placket + chest pocket + lower side vents
    s += S.path(`M-18,${c.shY - 12} Q0,${c.shY + 4} 18,${c.shY - 12} L18,${c.shY + 4} Q0,${c.shY + 18} -18,${c.shY + 4} Z`, shade(c.main, 0.06), { stroke: colD, "stroke-width": 2 });
    s += S.rect(-7, c.shY + 6, 14, 68, shade(c.main, -0.05), { rx: 4, stroke: colD, "stroke-width": 1.6 });
    s += S.circ(0, c.shY + 22, 3.2, colD) + S.circ(0, c.shY + 40, 3.2, colD) + S.circ(0, c.shY + 58, 3.2, colD);
    // Chest pocket
    s += S.path(`M${c.hw * 0.28},${c.shY + 46} L${c.hw * 0.64},${c.shY + 46} L${c.hw * 0.64},${c.shY + 76} Q${c.hw * 0.46},${c.shY + 84} ${c.hw * 0.28},${c.shY + 76} Z`, shade(c.main, -0.04), { stroke: colD, "stroke-width": 1.5 });
    // Subtle embroidered placket highlight + hem vent shadow
    s += S.line(-11, c.shY + 12, -11, c.shY + 70, colL, 1.4, { opacity: 0.55 });
    s += S.line(-c.hw + 6, c.hipY + 18, -c.hw + 6 + sway * 0.4, c.tb - 6, colD, 2, { opacity: 0.45 });
    s += S.line(c.hw - 6, c.hipY + 18, c.hw - 6 + sway * 0.4, c.tb - 6, colD, 2, { opacity: 0.45 });
    return s;
  };
  const _baseSaree = FD.saree;
  FD.saree = (c) => {
    const lag = (FS.anat && FS.anat.clothLag ? FS.anat.clothLag(c.T || 0, 29, 1.5, 4.5) : 0);
    const gold = c.trim || "#d8a54a", dark = shade(c.main, -0.25);
    let s = _baseSaree ? _baseSaree(c) : "";
    // Diagonal pleated pallu drape across shoulder with gold zari border + dynamic sway tail
    s += S.path(`M${-c.hw * 0.85},${c.shY - 2} Q${-4},${(c.shY + c.hipY) * 0.52} ${c.hw * 0.88},${c.hipY + 8} L${c.hw * 0.72},${c.hipY + 34} Q${-12},${(c.shY + c.hipY) * 0.62} ${-c.hw * 0.96},${c.shY + 26} Z`, shade(c.main, 0.08), { stroke: dark, "stroke-width": 1.8 });
    s += S.path(`M${-c.hw * 0.86},${c.shY + 2} Q${-6},${(c.shY + c.hipY) * 0.54} ${c.hw * 0.84},${c.hipY + 12}`, "none", { stroke: gold, "stroke-width": 5, opacity: 0.92 });
    // Hanging pallu tail behind shoulder with cloth lag
    s += S.path(`M${-c.hw * 0.82},${c.shY + 14} Q${-c.hw - 14 + lag},${c.hipY - 10} ${-c.hw - 10 + lag * 1.4},${c.hipY + 58} L${-c.hw + 12 + lag},${c.hipY + 52} Q${-c.hw + 6},${c.hipY - 6} ${-c.hw * 0.58},${c.shY + 20} Z`, shade(c.main, -0.06), { stroke: gold, "stroke-width": 2.4 });
    // Lower skirt vertical pleats
    for (let k = -1; k <= 1; k++) {
      s += S.line(k * 14, c.hipY + 14, k * 18 + lag * 0.3, c.tb - 12, dark, 1.8, { opacity: 0.45 });
    }
    return s;
  };
  const _baseSalwar = FD.salwar;
  FD.salwar = (c) => {
    const lag = (FS.anat && FS.anat.clothLag ? FS.anat.clothLag(c.T || 0, 41, 1.5, 4.0) : 0);
    const dup = c.trim || "#f2e3c4", dupD = shade(dup, -0.28);
    let s = _baseSalwar ? _baseSalwar(c) : "";
    // Flowing dupatta over both shoulders + U-drape across chest with soft sway ends
    s += S.path(`M${-c.hw * 0.72},${c.shY - 2} Q0,${c.shY + 58} ${c.hw * 0.72},${c.shY - 2} L${c.hw * 0.84},${c.shY + 22} Q0,${c.shY + 86} ${-c.hw * 0.84},${c.shY + 22} Z`, dup, { stroke: dupD, "stroke-width": 1.8, opacity: 0.94 });
    s += S.path(`M${-c.hw * 0.8},${c.shY + 18} Q${-c.hw - 8 + lag},${c.hipY} ${-c.hw - 2 + lag * 1.3},${c.hipY + 46}`, "none", { stroke: dup, "stroke-width": 14, "stroke-linecap": "round" });
    return s;
  };
  const _baseOffice = FD.shirt;
  FD.shirt = (c) => {
    let s = _baseOffice ? _baseOffice(c) : "";
    // Optional office ID lanyard when role/accessory mentions id or office
    if (c.L && (c.L.accessory === "id_card" || /office|corporate|bank/.test(String(c.L.role || "").toLowerCase()))) {
      s += S.path(`M-14,${c.shY + 2} L0,${c.shY + 72} L14,${c.shY + 2}`, "none", { stroke: "#1f4b78", "stroke-width": 3.2 });
      s += S.rect(-13, c.shY + 70, 26, 34, "#fbf8f2", { rx: 4, stroke: "#2a2421", "stroke-width": 1.8 }) + S.rect(-9, c.shY + 75, 18, 9, "#1f4b78", { rx: 2 });
    }
    return s;
  };

    FR.FRONT_DETAIL = Object.keys(FD);
  FR.addDetail = (name, fn) => { FD[name] = fn; };
  FR.detail = (name) => FD[name] || (() => "");
  FR.addHeadwear = (name, fn, hides, partial) => { if (fn) HF[name] = fn; if (hides) HIDES.add(name); if (partial) PARTIAL.add(name); };

  // ------------------------------------------------------------------ main draw
  FR.draw = function (a, ctx, R) {
    if (FS.custom && FS.custom.hasPuppet && FS.custom.hasPuppet(a)) {
      return FS.custom.drawPuppet(a, ctx, R);
    }
    const X = I(), An = FS.anat, P = FS.P, T = ctx.T, t = ctx.t, D = ctx.spec.duration;
    const L = R.L, C = R.C, k = R.scale, view = FS.rig.viewOf(a);
    if (L.species === "alien" && !(a.look || {}).skin) R.skin = X.SKIN.green;
    if (L.species === "zombie" && !(a.look || {}).skin) R.skin = X.SKIN.zombie;
    const talking = !!a.talk;
    const mouth = ctx.spec.mouth || [];
    let env = talking ? (mouth[Math.min(mouth.length - 1, ctx.frame)] || 0) : 0;
    if (talking && !mouth.length) env = Math.max(0, Math.sin(T * 13) * 0.5 + Math.sin(T * 7.3) * 0.3);
    let x = a._x, pose = a.pose || "stand";
    let walking = ["walk", "run", "march"].includes(a.action);
    if (a._x2 != null) {
      const k2 = prog(t, a.walk_start || 0, a.walk_dur || Math.max(0.6, D * 0.8), "io");
      x = lerp(a._x, a._x2, k2);
      walking = (k2 > 0 && k2 < 1) || walking;
    }
    a._xNow = x;
    if (pose === "walk") pose = "stand";
    if (pose === "fly") pose = "float";
    const fc = a._facing || 1, G = FS.GROUND;
    const back = view === "back";
    const baseTurn = view === "three_quarter" ? 0.45 : 0;
    // v9 Smooth mid-beat head turn interpolation (turn_from -> turn_to)
    let turn = baseTurn;
    if (a.turn_from != null && a.turn_to != null) {
      const tk = prog(t, a.turn_at || 0.35, a.turn_dur || 0.55, "io");
      turn = lerp(a.turn_from, a.turn_to, tk);
    }
    const tt = clamp(Math.abs(turn) / 0.45);
    const sit = pose === "sit";
    const mo = FS.motion.front(a, ctx, talking, env);
    let hipY = -(sit ? (a._seatY || 172) : 200);
    let hop = (a.action === "celebrate" || a.action === "jump") ? -Math.abs(Math.sin(T * 5)) * 22 : 0;
    if (a.action === "dance") hop = -Math.abs(Math.sin(T * 3.8)) * 12;
    if (pose === "float") hop = -70 + Math.sin(T * 1.6 + a._seed) * 12;
    const step = walking ? Math.sin(T * (a.action === "run" ? 2.2 : 1.3) * 2 * Math.PI) : 0;
    if (walking) hop += -Math.abs(step) * 6;
    const breathe = 1 + 0.01 * Math.sin(T * 1.7 + a._seed);
    const bw = R.build;
    const sw = 52 * bw * (1 - 0.07 * tt);      // shoulder half-width
    const hw = sw + 6, shY = hipY - 140 - mo.shrug * 0.35;
    const hemMap = { hip: 8, thigh: 60, knee: 112, ankle: -hipY - 16 };
    let hem = hemMap[C.hem] != null ? hemMap[C.hem] : 8;
    if (sit) hem = Math.min(hem, 30);
    const tb = hipY + hem;
    const flare = { robe: 1.18, gown: 1.9, skirt: 1.35 }[C.legs] || (hem > 40 ? 1.1 : 1);
    const gaze = a._gaze || 0;
    const sway = sit ? 0 : mo.sway;
    const outl = (c) => shade(c, -0.36);
    let b = "";

    // ---- aura, cape, wings, seat (behind)
    const topY = hipY - 140 - 112 * R.headK;
    if (L.aura && L.aura !== "none") b += FS.wardrobe.aura(L.aura, topY, T);
    if (R.cape) { const cs = Math.sin(T * 1.3) * 6; b += S.path(`M${-hw},${shY + 6} Q${-hw - 26 + cs},${hipY} ${-hw - 30 + cs},-24 L${hw + 30 + cs},-24 Q${hw + 26 + cs},${hipY} ${hw},${shY + 6} Z`, back ? R.cape : shade(R.cape, -0.15), { stroke: outl(R.cape), "stroke-width": 2 }); }
    if (L.accessory === "wings" || L.wings) {
      const wc = L.wings_color ? X.col(L.wings_color, "#e9f2ff") : "#eef4ff", fl = Math.sin(T * 6) * 8;
      for (const sgn of [-1, 1]) b += S.path(`M${sgn * 10},${shY + 30} Q${sgn * (hw + 120)},${shY - 120 - fl} ${sgn * (hw + 150)},${shY + 10} Q${sgn * (hw + 90)},${shY + 20} ${sgn * (hw + 120)},${shY + 70} Q${sgn * (hw + 50)},${shY + 60} ${sgn * 10},${shY + 70} Z`, wc, { opacity: 0.85 });
    }
    if (sit) b += seatFront(a, hipY, P);

    // ---- legs: tapered thighs and shins with knees, real shoes
    const covered = ["robe", "gown", "skirt"].includes(C.legs) && hem > 40;
    let lc = R.pants, bare = false, lr = 1;
    if (C.legs === "bare" || covered) { lc = R.skin; bare = true; lr = 0.78; }
    if (C.legs === "armor") lc = "#b6bcc2";
    if (C.legs === "wide") lr = 1.35;
    const legX = 17 * bw;
    for (const sgn of [-1, 1]) {
      const lift = walking ? Math.max(0, sgn * step) * 22 : 0;
      let hip = [sgn * legX, hipY + 8], knee, ank;
      if (sit) { knee = [sgn * (legX + 7), hipY + 22]; ank = [sgn * (legX + 9), -22]; }
      else if (pose === "float") { knee = [sgn * (legX + 4), hipY / 2 + 20]; ank = [sgn * (legX + 3), -36]; }
      else { knee = [sgn * (legX + 1.5), hipY / 2 - lift / 2]; ank = [sgn * (legX + 3), -20 - lift]; }
      const col = sgn < 0 ? shade(lc, -0.08) : lc;
      if (bare) b += An.limb(hip, knee, ank, 13 * bw * lr, 10.5 * bw * lr, 8 * lr, col, { shadeSide: sgn });
      else b += An.limb(hip, knee, ank, 17 * bw * lr, 15 * bw * lr, 14 * lr, col, { shadeSide: -sgn, shadow: true }) +
        (C.legs === "pants" ? S.line(knee[0] + sgn * 2, knee[1] - 30, ank[0] + sgn * 2, ank[1] - 8, shade(col, -0.14), 1.6, { opacity: 0.7 }) : "");
      if (C.greaves) b += S.path(An.capsule([knee[0], knee[1] + 12], [ank[0], ank[1] - 6], 11, 9.5), C.greaves);
      if (C.legs === "armor") b += S.circ(knee[0], knee[1], 12, "#cfd4d8", { stroke: "#8f969c", "stroke-width": 2 });
      b += footF(R, ank[0] + sgn * 3, sit ? -12 : (pose === "float" ? -30 : -12 - lift), sgn);
    }
    if (sit) b += S.path(An.capsule([-legX - 2, hipY + 8], [legX + 2, hipY + 8], 22, 22), covered || C.legs === "lungi" ? R.top : lc, { stroke: outl(covered ? R.top : lc), "stroke-width": 2 });

    // ---- the upper body is drawn in its own group (sways gently, breathes)
    let u = "";
    if (C.legs === "lungi") {
      const lb = sit ? hipY + 46 : -16;
      u += S.path(`M${-hw - 2},${hipY - 4} L${hw + 2},${hipY - 4} L${hw + 8},${lb} L${-hw - 8},${lb} Z`, R.trim, { stroke: outl(R.trim), "stroke-width": 2 });
      for (let yy = hipY + 12; yy < lb; yy += 22) u += S.line(-hw - 4, yy, hw + 4, yy, shade(R.trim, -0.25), 2, { opacity: 0.55 });
      for (let xx = -hw + 10; xx < hw; xx += 22) u += S.line(xx, hipY, xx, lb, shade(R.trim, 0.25), 2, { opacity: 0.5 });
      u += S.path(`M-6,${hipY} L4,${hipY + 34} L-10,${hipY + 30} Z`, shade(R.trim, -0.15));
    }
    const c = { hw, shY, hipY, tb, main: R.top, mainD: R.mainD, trim: R.trim, skin: R.skin, T, L, lean: -20, belly: 4, cx: back ? 0 : 9 * tt, tt };
    const tw = C.skinTorso ? R.skin : R.top;
    const wb = C.legs === "lungi" || C.skinTorso ? hipY + 8 : tb, fl = C.legs === "lungi" || C.skinTorso ? 1 : flare;
    const belly = L.build === "heavy" ? 10 : 0, waist = sw - 7 + belly;
    // torso: neck line, sloped shoulders, rounded deltoids, waist, hips, hem
    const torso = `M-15,${shY - 9} Q${-sw * 0.62},${shY - 6} ${-sw - 4},${shY + 6} Q${-sw - 12},${shY + 14} ${-sw - 10},${shY + 40} ` +
      `Q${-waist - 2},${(shY + hipY) / 2 + 10} ${-waist},${hipY - 12} L${-hw * fl},${wb} Q0,${wb + 6} ${hw * fl},${wb} L${waist},${hipY - 12} ` +
      `Q${waist + 2},${(shY + hipY) / 2 + 10} ${sw + 10},${shY + 40} Q${sw + 12},${shY + 14} ${sw + 4},${shY + 6} Q${sw * 0.62},${shY - 6} 15,${shY - 9} Z`;
    const linelessBody = FS.STYLE_MODE === "lineless";
    u += S.path(torso, tw, linelessBody ? { stroke: shade(tw, -0.18), "stroke-width": 0.8, "stroke-linejoin": "round" } : { stroke: outl(tw), "stroke-width": 2.4, "stroke-linejoin": "round" });
    if (L.top_pattern && !C.skinTorso) u += FS.wardrobe.patternFill(torso, L.top_pattern, tw, L.pattern_color, a._seed);
    if (C.skinTorso && hem > 10) u += S.path(`M${-waist},${hipY - 6} L${waist},${hipY - 6} L${waist * 1.18},${tb} L${-waist * 1.18},${tb} Z`, R.top, { stroke: outl(R.top), "stroke-width": 2 });
    if (!back) {
      // volume: a soft shadow down one side, under the chest and at the waist
      const cid = `tc${a._seed}`;
      const shadeC = shade(tw, -0.13);
      u += `<defs><clipPath id="${cid}"><path d="${torso}"/></clipPath></defs><g clip-path="url(#${cid})">` +
        S.path(`M${-sw - 14},${shY} Q${-sw + 10},${(shY + hipY) / 2} ${-waist + 8},${wb + 10} L${-hw * 2},${wb + 10} L${-hw * 2},${shY} Z`, shadeC, { opacity: 0.75 }) +
        S.path(`M${-sw * 0.6},${shY + 64} Q0,${shY + 74} ${sw * 0.6},${shY + 64}`, "none", { stroke: shadeC, "stroke-width": 5, opacity: 0.45 }) +
        S.path(`M${-waist + 4},${hipY - 18} Q0,${hipY - 10} ${waist - 4},${hipY - 18}`, "none", { stroke: shadeC, "stroke-width": 4, opacity: 0.4 }) + "</g>";
    }
    if (!back) {
      const name = R.costumeName;
      if (FD[name]) u += FD[name](c);
      if (["shirt", "uniform", "school_uniform", "polo"].includes(name) && C.legs === "pants" && hem <= 10) u += beltF(c, "#3a2a22", "#c9a24a");
      else if (C.front) u += C.front(c);
      if (C.collar === true && !FD[name]) u += FD.shirt(c);
      if (C.tie && !FD[name]) u += tie(c, X.col(L.tie_color, C.tieColor || "#8f2f2f"));
      if (L.accessory === "tie" && !C.tie) u += tie(c, X.col(L.tie_color, "#8f2f2f"));
      if (L.accessory === "gamchha" || L.gamchha) {   // the checked red-white cloth on one shoulder (Bangladeshi everyday wear)
        const gc = X.col(L.scarf_color, "#c0392b"), gx = -hw + 2;
        const gpath = `M${gx - 8},${shY - 6} Q${gx + 14},${shY - 14} ${gx + 30},${shY - 4} L${gx + 22},${hipY - 30} Q${gx + 6},${hipY - 22} ${gx - 12},${hipY - 30} Z`;
        u += S.path(gpath, "#f4efe6", { stroke: shade(gc, -0.3), "stroke-width": 2 });
        const gid = `gm${a._seed}`;
        u += `<defs><pattern id="${gid}" width="16" height="16" patternUnits="userSpaceOnUse"><rect width="8" height="16" fill="${gc}" opacity=".75"/><rect width="16" height="8" fill="${gc}" opacity=".55"/></pattern></defs>` +
          S.path(gpath, `url(#${gid})`);
      }
      if (L.accessory === "apron") u += S.path(`M${-hw * 0.7},${shY + 34} L${hw * 0.7},${shY + 34} L${hw * 0.85},${c.tb - 8} L${-hw * 0.85},${c.tb - 8} Z`, X.col(L.apron_color, "#f4efe6"), { stroke: "#cfc7ba", "stroke-width": 2 }) +
        S.path(`M${-hw * 0.6},${shY + 34} Q0,${shY - 30} ${hw * 0.6},${shY + 34}`, "none", { stroke: "#cfc7ba", "stroke-width": 4 });
      if (L.accessory === "scarf") u += S.path(`M-30,${shY - 6} Q0,${shY + 18} 30,${shY - 6} L24,${shY + 70} L12,${shY + 66} L14,${shY + 12} Z`, X.col(L.scarf_color, "#c9a24a"));
      if (L.accessory === "shawl") {
        const sc = X.col(L.scarf_color || L.trim_color, "#6e5a4f"), sd = shade(sc, -0.22), lag = FS.anat && FS.anat.clothLag ? FS.anat.clothLag(T, a._seed, 1.3, 3.2) : 0;
        u += S.path(`M${-hw - 6},${shY + 2} Q0,${shY - 12} ${hw + 6},${shY + 2} L${hw + 10},${hipY - 24} Q0,${hipY + 8} ${-hw - 10},${hipY - 18} Z`, sc, { stroke: sd, "stroke-width": 1.2 });
        u += S.path(`M${-hw + 2},${shY + 16} Q0,${shY + 46} ${hw - 2},${shY + 16}`, "none", { stroke: sd, "stroke-width": 2, opacity: 0.55 });
        u += S.path(`M${hw - 16},${shY + 18} Q${hw + 6 + lag},${hipY} ${hw + 2 + lag * 1.4},${hipY + 62}`, "none", { stroke: sc, "stroke-width": 24, "stroke-linecap": "round" });
      }
      if (L.accessory === "dupatta" || L.accessory === "orna") u += FD.salwar(Object.assign({}, c, { trim: X.col(L.scarf_color || L.trim_color, R.trim) }));
      if (L.accessory === "necklace") u += S.path(`M-22,${shY - 4} Q0,${shY + 30} 22,${shY - 4}`, "none", { stroke: GOLD, "stroke-width": 4 }) + S.circ(0, shY + 24, 6, "#b8302a");
      if (L.accessory === "medals") u += [0, 1, 2].map((i) => S.circ(-hw * 0.5 + i * 13, shY + 50, 6, GOLD) + S.rect(-hw * 0.5 + i * 13 - 4, shY + 34, 8, 12, ["#b8402e", "#2f6f9f", "#3f8f5a"][i])).join("");
      if (L.accessory === "bow_tie") u += S.path(`M-14,${shY + 2} L0,${shY + 8} L-14,${shY + 14} Z M14,${shY + 2} L0,${shY + 8} L14,${shY + 14} Z`, "#1d1d1f");
      if (L.accessory === "bag") u += S.line(-hw + 10, shY, hw - 6, hipY - 10, "#5a3a29", 6);
      if (L.accessory === "stethoscope") u += S.path(`M-26,${shY} Q-30,${shY + 70} -6,${shY + 80} M26,${shY} Q30,${shY + 70} 6,${shY + 80}`, "none", { stroke: "#2b2b30", "stroke-width": 4 }) + S.circ(0, shY + 84, 7, METAL);
      if (L.accessory === "backpack") u += S.line(-hw * 0.6, shY, -hw * 0.6, hipY - 20, "#6d4631", 8) + S.line(hw * 0.6, shY, hw * 0.6, hipY - 20, "#6d4631", 8);
    } else {
      if (L.accessory === "backpack") u += S.rect(-hw * 0.7, shY + 20, hw * 1.4, 110, "#6d4631", { rx: 16 });
      if (R.cape) u += S.path(`M${-hw},${shY + 2} L${hw},${shY + 2} L${hw + 24},${-24} L${-hw - 24},${-24} Z`, R.cape);
    }
    // neck with a shadow under the jaw
    const nw = 16 * Math.max(0.85, Math.min(1.15, bw));
    const neck = S.path(`M${-nw},${shY - 46} L${nw},${shY - 46} L${nw + 1.5},${shY - 6} Q0,${shY + 8} ${-nw - 1.5},${shY - 6} Z`, shade(R.skin, -0.04), { stroke: outl(R.skin), "stroke-width": 2 }) +
      S.path(`M${-nw},${shY - 40} Q0,${shY - 16} ${nw},${shY - 40} L${nw},${shY - 46} L${-nw},${shY - 46} Z`, shade(R.skin, -0.22), { opacity: 0.75 }) +
      S.path(`M${nw * 0.35},${shY - 26} Q${nw * 0.55},${shY - 14} ${nw * 0.4},${shY - 4}`, "none", { stroke: shade(R.skin, -0.2), "stroke-width": 1.6, opacity: 0.5 });

    // ---- arms: two-bone IK, elbows bend outwards, tapered sleeves, real hands
    const armK = Math.max(0.92, bw * 0.94);
    const sl = C.sleeves, handC = C.gloves || null;
    const shoulders = { near: [sw - 1, shY + 20], far: [-(sw - 1) * (1 - 0.1 * tt), shY + 20] };
    const solve = (which) => {
      const sgn = which === "near" ? 1 : -1, [sx, sy] = shoulders[which];
      const tg = mo[which].t;
      const tx = sx + sgn * tg[0], ty = sy + tg[1];
      const L1 = 82, L2 = 76 * (1 - (mo[which].fs || 0));  // a forearm pointing at the camera looks shorter
      let dx = tx - sx, dy = ty - sy, d = Math.hypot(dx, dy);
      const maxR = L1 + L2 - 0.5, minR = 14;
      if (d > maxR) { dx *= maxR / d; dy *= maxR / d; d = maxR; }
      if (d < minR) { dx *= minR / Math.max(d, 1e-3); dy *= minR / Math.max(d, 1e-3); d = minR; }
      const an = Math.atan2(dy, dx), bb = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1));
      const e1 = [sx + L1 * Math.cos(an + bb), sy + L1 * Math.sin(an + bb)], e2 = [sx + L1 * Math.cos(an - bb), sy + L1 * Math.sin(an - bb)];
      const out = (p) => sgn * (p[0] - sx) + 0.35 * (p[1] - sy);
      return { s: [sx, sy], e: out(e1) >= out(e2) ? e1 : e2, h: [sx + dx, sy + dy], sgn, m: mo[which] };
    };
    const Arm = { near: solve("near"), far: solve("far") };
    const drawArm = (q, far) => {
      const sleeve = far ? shade(R.top, -0.07) : R.top, skin = far ? shade(R.skin, -0.04) : R.skin;
      const [sx, sy] = q.s, e = q.e, h = q.h;
      let s2 = "";
      const fw = Math.atan2(h[1] - e[1], h[0] - e[0]);
      const wrist = [h[0] - Math.cos(fw) * 2, h[1] - Math.sin(fw) * 2];
      if (sl === "none" || C.skinTorso) s2 += An.limb([sx, sy], e, wrist, 12.5 * armK, 10.5 * armK, 8.2 * armK, skin, { shadeSide: -q.sgn, outline: outl(skin) });
      else if (sl === "short") {
        s2 += An.limb([sx, sy], e, wrist, 12.5 * armK, 10.5 * armK, 8.2 * armK, skin, { shadeSide: -q.sgn, outline: outl(skin) });
        const mid = [lerp(sx, e[0], 0.66), lerp(sy, e[1], 0.66)];
        s2 += S.path(An.capsule([sx, sy], mid, 16.5 * armK, 15 * armK), sleeve, { stroke: outl(sleeve), "stroke-width": 2.2 }) +
          S.path(`M${f(lerp(sx, mid[0], 0.75) - 6)},${f(lerp(sy, mid[1], 0.75))} q6,3 12,0`, "none", { stroke: outl(sleeve), "stroke-width": 1.5, opacity: 0.5 });
      } else if (sl === "armor") {
        s2 += An.limb([sx, sy], e, wrist, 14.5 * armK, 12 * armK, 10 * armK, far ? "#9aa1a7" : "#b6bcc2", { outline: "#7c838a" });
        s2 += S.circ(e[0], e[1], 12.5 * armK, "#cfd4d8", { stroke: "#7c838a", "stroke-width": 2 }) + S.circ(sx, sy + 2, 17 * armK, "#c3c9cf", { stroke: "#7c838a", "stroke-width": 2 });
      } else {
        const cuffW = sl === "wide" ? 15 * armK : 11.2 * armK;
        s2 += An.limb([sx, sy], e, wrist, 15.5 * armK, 13 * armK, cuffW, sleeve, { shadeSide: -q.sgn, folds: true, outline: outl(sleeve), highlight: !far });
        // a cuff at the wrist
        const cu = [lerp(e[0], wrist[0], 0.88), lerp(e[1], wrist[1], 0.88)];
        s2 += S.path(An.capsule(cu, wrist, cuffW + 0.8, cuffW + 0.8), shade(sleeve, -0.08), { stroke: outl(sleeve), "stroke-width": 1.8 });
      }
      // the hand: oriented along the forearm, thumb towards the body / up as the gesture needs
      const m = q.m;
      const poseObj = m.mix ? An.mixPose(m.mix.from, m.mix.to, m.mix.k) : (m.pose || "relaxed");
      let ang = fw + (m.wrist || 0) * q.sgn * Math.PI / 180;
      if (m.dir != null) {  // the fingers point where the gesture wants (outwards, up ...), blended with the forearm
        const want = (q.sgn > 0 ? m.dir : 180 - m.dir) * Math.PI / 180;
        let dd = want - ang;
        while (dd > Math.PI) dd -= 2 * Math.PI;
        while (dd < -Math.PI) dd += 2 * Math.PI;
        ang += dd * clamp(m.dirK == null ? 1 : m.dirK);
      }
      const negY = [Math.sin(ang), -Math.cos(ang)];
      const want = m.thumb === "up" ? [0, -1] : m.thumb === "out" ? [q.sgn, 0] : [-q.sgn, -0.2];
      const side = negY[0] * want[0] + negY[1] * want[1] >= 0 ? 1 : -1;
      const toName = m.mix ? m.mix.to : m.pose;
      const palm = ["open", "offer", "wave"].includes(toName);
      s2 += S.g(An.hand(poseObj, { size: 0.98 * armK, skin, glove: handC ? (far ? shade(handC, -0.06) : handC) : null, side, palmView: palm, nails: !handC }),
        { transform: `translate(${f(h[0])},${f(h[1])}) rotate(${f(ang * 180 / Math.PI)})` });
      return s2;
    };

    // ---- head
    const hk = R.headK;
    const hx = 0, hy = shY - 60 * hk - 18;
    let tilt = mo.tilt + Math.sin(T * 0.9 + a._seed) * 0.8;
    if (a.action === "shake") tilt += Math.sin(T * 9) * 3;
    const nodY = mo.nod;
    const mouthP = FS.anat.mouthAt(ctx, talking, env);
    const headSvg = back ? backHead(R, ctx) : head(a, R, ctx, talking, env, turn, gaze * fc, mo.lookDown, mo.brow, mouthP);
    const thumbTilt = a.thumbnail_mode ? (a._facing > 0 ? -7.5 : 7.5) : 0;
    const thumbScale = a.thumbnail_mode ? hk * 1.12 : hk;
    const headG = S.g(headSvg, { transform: `translate(${f(hx)},${f(hy + nodY)}) scale(${f(thumbScale)}) rotate(${f(tilt + thumbTilt)} 0 50)` });

    // ---- layering: hands in front of the body are drawn over it, hanging arms at the sides under the head
    const front = (q) => q.h[1] < shY + 128 && Math.abs(q.h[0]) < hw + 14;
    const behind = [], infront = [];
    for (const w of ["far", "near"]) (front(Arm[w]) && !back ? infront : behind).push(w);
    let armsBehind = "", armsFront = "", tallBehind = "";
    for (const w of behind) {
      const item = w === "near" ? a.hold : a.hold2;
      armsBehind += drawArm(Arm[w], w === "far");
      if (item && !back && FS.motion.TALL && FS.motion.TALL.has(String(item).replace(/-/g, "_"))) tallBehind += FS.props.held(item, Arm[w].h[0], Arm[w].h[1], ctx, a, null, w !== "near");
      else if (item && !back) armsBehind += FS.props.held(item, Arm[w].h[0], Arm[w].h[1], ctx, a, null, w !== "near");
    }
    for (const w of infront) {
      const q = Arm[w], item = w === "near" ? a.hold : a.hold2;
      if (item && w === "near" && FS.motion.TALL && FS.motion.TALL.has(String(item).replace(/-/g, "_"))) tallBehind += FS.props.held(item, q.h[0], q.h[1], ctx, a, null, false);
      else if (item) armsFront += FS.props.held(item, q.h[0], q.h[1], ctx, a, w === "near" ? Arm.far.h : null, w !== "near");
      armsFront += drawArm(q, w === "far");
      if (w === "near" && a.hold && FS.props.heldFront) armsFront += FS.props.heldFront(a.hold, q.h[0], q.h[1], ctx, a);
    }
    const scarfOn = L.hair === "hijab" || ["headscarf", "dupatta", "orna", "hood"].includes(L.headwear);
    const lowHair = !back && !scarfOn ? hairLow(R, turn) : "";
    const hairBehind = lowHair ? S.g(lowHair, { transform: `translate(${f(hx)},${f(hy + nodY)}) scale(${f(hk)})` }) : "";
    const upper = S.g(tallBehind + hairBehind + neck + u + armsBehind + headG + armsFront, { transform: `translate(${f(sway)},${f(hipY)}) scale(1,${f(breathe)}) translate(0,${f(-hipY)})` });
    b += upper;
    if (a.action === "bow") b = S.g(b, { transform: `translate(0,${f(hipY * 0.08)})` });

    // ---- emotes above the head
    const E = X.EXPR[a.expression] || {};
    const em = a.emote || (E.sweat ? "sweat" : "");
    const emo = em ? FS.props.emote(em, 20, hy - 50 * hk, ctx, a) : "";
    let s = "";
    if (!a._noShadow) s += S.ell(x, G + 2, 74 * k, 12 * k, "rgba(60,40,20,0.16)");
    let gAttr = { transform: `translate(${f(x)},${f(G + hop)}) scale(${f(fc * k)},${f(k)})` };
    let effBlur = a.blur_px || 0;
    if (a.rack_blur_from != null && a.rack_blur_to != null) {
      effBlur = lerp(a.rack_blur_from, a.rack_blur_to, prog(t, a.rack_at || (D * 0.45), 0.5, "io"));
    }
    if (effBlur > 0.15) {
      a._effBlur = effBlur;
      const bid = `ab_${a._seed}_${Math.round(effBlur * 10)}`;
      s += `<defs><filter id="${bid}" x="-15%" y="-15%" width="130%" height="130%"><feGaussianBlur stdDeviation="${f(effBlur)}"/></filter></defs>`;
      gAttr.filter = `url(#${bid})`;
    } else if (FS.STYLE_MODE === "lineless" && !a._isNPC) {
      gAttr.filter = "url(#v8_papercut)";
    }
    let g = S.g(b, gAttr);
    if (L.aura === "hologram") g = S.g(g, { opacity: f(0.72 + 0.12 * Math.sin(T * 13)) });
    s += g;
    if (emo) s += S.g(emo, { transform: `translate(${f(x)},${f(G + hop)}) scale(${f(fc * k)},${f(k)})` });
    return s;
  };

  function footF(R, x, y, sgn) {
    const C = R.C, sh = C.shoes;
    const ln = (c) => ({ stroke: shade(c, -0.38), "stroke-width": 2, "stroke-linejoin": "round" });
    let d = "";
    if (sh === "boots") { const bc = C.bootColor || "#3a2a20"; d = S.path("M-15,-42 L14,-42 L15,0 Q24,2 23,10 L-16,10 Z", bc, ln(bc)) + S.rect(-16, 6, 39, 5, shade(bc, -0.3), { rx: 2 }) +
      S.path("M-12,-36 L12,-36", "none", { stroke: shade(bc, 0.2), "stroke-width": 2, opacity: 0.5 }); }
    else if (sh === "sandals" || sh === "bare") {
      const sk = shade(R.skin, -0.03);
      d = S.path("M-11,-6 Q20,-8 21,5 Q0,11 -12,6 Z", sk, ln(sk)) + (sh === "sandals" ? S.line(-10, 0, 14, -2, "#6d4631", 4) + S.rect(-14, 6, 36, 4, "#6d4631", { rx: 2 }) : "");
    } else {
      const sc = C.shoeColor || "#231d1c";
      d = S.path("M-13,-9 Q4,-14 18,-5 Q27,1 23,9 L-14,9 Q-17,0 -13,-9 Z", sc, ln(sc)) + S.rect(-15, 6, 39, 5, shade(sc, -0.35), { rx: 2 }) +
        S.path("M2,-9 Q10,-10 16,-5", "none", { stroke: shade(sc, 0.38), "stroke-width": 2, opacity: 0.7, "stroke-linecap": "round" });
    }
    return S.g(d, { transform: `translate(${f(x)},${f(y)}) scale(${sgn},1)` });
  }

  function seatFront(a, hipY, P) {
    const y = hipY + 6;
    if (a.seat === "chair") return S.rect(-62, y - 170, 124, 160, P.wood2, { rx: 10 }) + S.rect(-70, y + 18, 140, 14, P.wood, { rx: 5 }) + S.line(-58, y + 30, -60, 0, P.wood2, 8) + S.line(58, y + 30, 60, 0, P.wood2, 8);
    if (a.seat === "throne") return S.rect(-96, y - 250, 192, 260, "#c9a240", { rx: 18 }) + S.rect(-80, y - 232, 160, 220, "#8f1f2e", { rx: 12 }) + S.circ(0, y - 252, 16, "#e2c25a") + S.rect(-100, y + 18, 200, 40, "#8f1f2e", { rx: 8 }) + S.rect(-96, y + 54, 192, -y - 54, "#c9a240", { rx: 6 });
    if (a.seat === "sofa") return S.rect(-150, y - 120, 300, 130, "#7f5a4a", { rx: 30 }) + S.rect(-160, y + 10, 320, 60, "#8f6a5a", { rx: 20 }) + S.rect(-160, y + 66, 320, -y - 66, "#6f4a3a", { rx: 8 });
    if (a.seat === "rock") return S.path(`M-80,0 Q-90,${y + 20} -20,${y + 14} Q70,${y + 10} 80,0 Z`, "#9a9086");
    return S.ell(0, y + 30, 66, 12, "#2f2a2a") + S.line(-40, y + 34, -48, 0, "#2b2727", 7) + S.line(40, y + 34, 48, 0, "#2b2727", 7);
  }
})();
