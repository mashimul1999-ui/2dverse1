/*
 * OUTFITS (v5): everyday and story clothes that were missing - a real burglar outfit (black turtleneck, gloves,
 * beanie or ski mask), a security guard, a hooded cult robe and the cult leader's robe, a market vendor with a
 * checked gamchha, a leather jacket, a track jacket, a sweater vest and a shopkeeper's vest over a panjabi.
 * Registered for both views: side (rig.js) via FS.wardrobe.addCostume, front/three-quarter via FS.front.addDetail.
 */
(function () {
  const { shade, S, f } = FS.util;
  const GOLD = "#d9aa45", WHITE = "#f2efe8";
  const ol = (c, w = 2) => ({ stroke: shade(c, -0.4), "stroke-width": w, "stroke-linejoin": "round" });
  const checks = (x0, x1, y0, y1, c, step = 10) => {
    let s = "";
    for (let x = x0; x < x1; x += step) s += S.line(x, y0, x, y1, shade(c, -0.25), 2.4, { opacity: 0.6 });
    for (let y = y0; y < y1; y += step) s += S.line(x0, y, x1, y, shade(c, -0.25), 2.4, { opacity: 0.6 });
    return s;
  };
  const CS = {
    burglar: { main: "#26262b", trim: "#3a3a42", pants: "#1f1f24", hem: "hip", sleeves: "long", shoes: "boots", bootColor: "#151518", gloves: "#1d1d22",
      front: (c) => S.rect(-c.hw + 8 + c.lean * 0.4, c.shY - 14, c.hw * 2 - 10, 16, "#33333a", { rx: 6 }) + S.line(-c.hw + 4, c.hipY - 8, c.hw + 4, c.hipY - 8, "#3a3a42", 6) },
    security_guard: { main: "#8fb3d6", trim: "#1f2f4f", pants: "#1f2f4f", hem: "hip", sleeves: "short", collar: true, shoes: "shoes", shoeColor: "#151518",
      front: (c) => S.rect(18 + c.lean, c.shY + 26, 22, 16, GOLD, Object.assign({ rx: 3 }, ol(GOLD, 1.2))) + S.rect(-c.hw, c.hipY - 10, c.hw * 2 + 6, 12, "#1d1d22", { rx: 3 }) + S.rect(-c.hw + 4, c.shY - 2, 26, 8, "#1f2f4f", { rx: 3 }) },
    cult_robe: { main: "#4a1f3a", trim: "#8a6a45", legs: "robe", hem: "ankle", sleeves: "wide", shoes: "sandals",
      front: (c) => S.path(`M${-c.hw},${c.hipY - 10} Q0,${c.hipY + 6} ${c.hw + 4},${c.hipY - 10}`, "none", { stroke: "#c9a06a", "stroke-width": 5 }) +
        S.line(c.hw * 0.3, c.hipY - 4, c.hw * 0.25, c.hipY + 70, "#c9a06a", 4) + S.circ(16 + c.lean, c.shY + 46, 8, GOLD, ol(GOLD, 1.2)) },
    leader_robe: { main: "#f2ead8", trim: GOLD, legs: "robe", hem: "ankle", sleeves: "wide", cape: true, capeColor: "#7a1f2e", shoes: "sandals",
      front: (c) => S.line(18 + c.lean, c.shY, 16, c.tb, GOLD, 8) + S.path(`M${4 + c.lean},${c.shY + 60} Q${20 + c.lean},${c.shY + 44} ${36 + c.lean},${c.shY + 60} Q${20 + c.lean},${c.shY + 76} ${4 + c.lean},${c.shY + 60} Z`, GOLD) },
    vendor: { main: "#e9e2d4", trim: "#2f6f5a", legs: "lungi", hem: "hip", sleeves: "short", shoes: "sandals",
      front: (c) => S.path(`M${-c.hw + 6},${c.shY - 8} L${-c.hw + 30},${c.shY - 8} L${-c.hw + 20},${c.hipY} L${-c.hw - 4},${c.hipY} Z`, "#c94a20", ol("#c94a20")) + checks(-c.hw - 2, -c.hw + 28, c.shY - 6, c.hipY - 2, "#c94a20", 9) },
    leather_jacket: { main: "#3a2a22", trim: "#1f1f24", pants: "#2c3e66", hem: "hip", sleeves: "long", collar: "suit", shoes: "boots", bootColor: "#2a2020",
      front: (c) => S.line(20 + c.lean, c.shY + 4, 18, c.hipY, "#c9cfd4", 2.4) + S.rect(-c.hw + 2, c.hipY - 14, c.hw * 2 + 2, 12, shade("#3a2a22", -0.15), { rx: 3 }) },
    track_jacket: { main: "#2f5f9f", trim: WHITE, pants: "#2b2b30", hem: "hip", sleeves: "long", shoes: "shoes", shoeColor: "#f2efe8",
      front: (c) => S.line(18 + c.lean, c.shY, 16, c.hipY, "#c9cfd4", 2.4) + S.line(-c.hw + 2, c.shY + 10, -c.hw + 2, c.hipY, WHITE, 4) },
    sweater_vest: { main: "#7a3a2a", trim: "#f2efe8", pants: "#5a5a60", hem: "hip", sleeves: "long", collar: true, shoes: "shoes",
      front: (c) => S.path(`M${4 + c.lean},${c.shY - 6} L${20 + c.lean},${c.shY + 30} L${36 + c.lean},${c.shY - 6}`, "none", { stroke: "#5a2a1e", "stroke-width": 5 }) },
    shopkeeper_vest: { main: "#f2efe8", trim: "#5a3a29", pants: "#f2efe8", legs: "robe", hem: "knee", sleeves: "long", shoes: "sandals",
      front: (c) => S.path(`M${-c.hw + 2},${c.shY} L${10 + c.lean},${c.shY} L${12},${c.hipY + 20} L${-c.hw - 2},${c.hipY + 20} Z`, "#5a3a29", ol("#5a3a29")) },
  };
  const FD = {
    burglar: (c) => S.rect(-34, c.shY - 18, 68, 22, "#33333a", { rx: 9 }) + S.line(-c.hw * 0.9, c.hipY - 8, c.hw * 0.9, c.hipY - 8, "#3a3a42", 6),
    security_guard: (c) => S.rect(c.hw * 0.25, c.shY + 26, 22, 16, GOLD, Object.assign({ rx: 3 }, ol(GOLD, 1.2))) + S.rect(-c.hw * 0.62, c.shY + 26, 20, 14, "#1f2f4f", { rx: 3 }) +
      S.rect(-c.hw - 4, c.shY - 4, 30, 8, "#1f2f4f", { rx: 3 }) + S.rect(c.hw - 26, c.shY - 4, 30, 8, "#1f2f4f", { rx: 3 }),
    cult_robe: (c) => S.path(`M${-c.hw * 0.9},${c.hipY - 10} Q0,${c.hipY + 6} ${c.hw * 0.9},${c.hipY - 10}`, "none", { stroke: "#c9a06a", "stroke-width": 5 }) +
      S.line(-c.hw * 0.2, c.hipY - 2, -c.hw * 0.24, c.hipY + 80, "#c9a06a", 4) + S.line(-c.hw * 0.05, c.hipY - 2, -c.hw * 0.02, c.hipY + 74, "#c9a06a", 4) + S.circ(0, c.shY + 44, 9, GOLD, ol(GOLD, 1.2)),
    leader_robe: (c) => S.rect(-12, c.shY, 24, c.tb - c.shY, GOLD, { opacity: 0.9 }) + S.path(`M-22,${c.shY + 70} Q0,${c.shY + 50} 22,${c.shY + 70} Q0,${c.shY + 90} -22,${c.shY + 70} Z`, "#7a1f2e") + S.circ(0, c.shY + 70, 6, GOLD),
    vendor: (c) => S.path(`M${-c.hw * 0.95},${c.shY - 6} L${-c.hw * 0.45},${c.shY - 6} L${-c.hw * 0.55},${c.hipY} L${-c.hw * 1.0},${c.hipY} Z`, "#c94a20", ol("#c94a20")) + checks(-c.hw * 0.98, -c.hw * 0.5, c.shY - 4, c.hipY - 2, "#c94a20", 9),
    leather_jacket: (c) => S.line(0, c.shY + 4, 0, c.hipY, "#c9cfd4", 2.4) + S.path(`M-26,${c.shY - 6} L-6,${c.shY + 40} M26,${c.shY - 6} L6,${c.shY + 40}`, "none", { stroke: shade("#3a2a22", -0.2), "stroke-width": 6 }),
    track_jacket: (c) => S.line(0, c.shY, 0, c.hipY, "#c9cfd4", 2.4) + S.line(-c.hw - 2, c.shY + 10, -c.hw + 2, c.hipY, WHITE, 4) + S.line(c.hw + 2, c.shY + 10, c.hw - 2, c.hipY, WHITE, 4),
    sweater_vest: (c) => S.path(`M-22,${c.shY - 6} L0,${c.shY + 34} L22,${c.shY - 6}`, "none", { stroke: "#5a2a1e", "stroke-width": 5 }) + S.path(`M-10,${c.shY - 4} L0,${c.shY + 12} L10,${c.shY - 4}`, WHITE),
    shopkeeper_vest: (c) => S.path(`M${-c.hw},${c.shY} L-8,${c.shY} L-6,${c.hipY + 20} L${-c.hw - 2},${c.hipY + 20} Z M${c.hw},${c.shY} L8,${c.shY} L6,${c.hipY + 20} L${c.hw + 2},${c.hipY + 20} Z`, "#5a3a29", ol("#5a3a29")),
  };
  for (const k of Object.keys(CS)) {
    FS.wardrobe.addCostume(k, CS[k]);
    if (FS.front && FS.front.addDetail && FD[k]) FS.front.addDetail(k, FD[k]);
  }
})();
