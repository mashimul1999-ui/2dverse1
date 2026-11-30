/*
 * Character rig: flat vector characters drawn from a small description (the "look").
 * The same look always draws the same character - so nobody can ever change face between shots.
 *
 * look = { species, gender, age_group, skin, hair, hair_color, beard, glasses, costume (or top), top_color, trim_color,
 *          pants_color, build, height, headwear, headwear_color, cape, aura, accessory, head (animal head on a person) }
 * actor = { id, look, slot|x, pose: stand|sit|walk|kneel|sit_ground|lie|float|ride, facing, expression, action,
 *           emote, hold, hold2, talk, walk_to, scale, ride }
 * Animals (cat, horse, eagle, dragon ...) are drawn by animals.js; a "look.head" puts an animal head on a person.
 */
(function () {
  const { clamp, lerp, prog, rng, shade, S, f } = FS.util;
  const rig = (FS.rig = {});

  const SKIN = { light: "#f0c8a4", fair: "#e7b48c", medium: "#cf9566", tan: "#b97a4f", brown: "#a0643f", deep: "#7e4a2c", dark: "#66391f",
                 pale: "#f4e4da", green: "#7fb069", blue: "#6f9fd8", grey: "#9aa3a8", gold: "#e0b94f", purple: "#9a7fc4", red: "#c45a4a",
                 zombie: "#9fb48a", metal: "#aab3ba" };
  const HAIRC = { black: "#1f1a18", dark_brown: "#3a2a20", brown: "#5a3c28", auburn: "#7a3b22", blonde: "#c9a15a", grey: "#9c9893",
                  white: "#e4e0da", red: "#8f3a1f", blue: "#3f6fbf", pink: "#e07aa8", green: "#4c8a52", purple: "#6a4f9f" };
  const COLORS = { teal: "#2f5f5a", orange: "#d9622b", brown: "#8a5a3c", blue: "#4f6f8f", slate: "#6f8aa0", mustard: "#c9a24a",
                   maroon: "#7a2e3a", olive: "#6b7a4a", cream: "#e9e2d0", white: "#f2efe8", green: "#4c7a52", red: "#b8402e",
                   navy: "#26304a", charcoal: "#33333a", grey: "#8a8a8e", pink: "#d98a9a", purple: "#6a4f7f", yellow: "#e2b23c",
                   black: "#232326", beige: "#cdb999", sky: "#7fa7c9", rust: "#a4522f", khaki: "#a89a6e", lilac: "#a68fbf",
                   gold: "#d9aa45", silver: "#b6bcc2", crimson: "#9f1f2e", royal_blue: "#2f4f9f", emerald: "#2f8f5f", saffron: "#e08a2b" };
  const col = (c, d) => (c && c[0] === "#" ? c : COLORS[c] || d);
  rig.COLORS = COLORS;
  /** light colours (white robes, lab coats, astronaut suits) get a soft edge so they never vanish on a light background */
  const lum = (hex) => { const m = /^#?([0-9a-f]{6})$/i.exec(hex || ""); if (!m) return 0; const n = parseInt(m[1], 16); return (0.299 * ((n >> 16) & 255) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255)) / 255; };
  const edge = (c) => (lum(c) > 0.78 ? { stroke: shade(c, -0.22), "stroke-width": 3.5, "stroke-linejoin": "round" } : {});
  rig.edge = edge;
  rig.SPECIES_PEOPLE = ["human", "robot", "alien", "ghost", "zombie"];

  function resolve(a) {
    const L = Object.assign({ species: "human", gender: "male", age_group: "adult", skin: "brown", hair: "short", hair_color: "black",
                              beard: "none", glasses: false, top_color: "", pants_color: "navy", build: "average", height: 1,
                              accessory: "none", headwear: "none", cape: "", aura: "none" }, a.look || {});
    if (L.headwear === "hijab") { L.hair = "hijab"; if (L.headwear_color && !L.hijab_color) L.hijab_color = L.headwear_color; L.headwear = "none"; }
    const costumeName = L.costume || L.top || "sweater";
    if (L.species === "robot") { L.skin = "metal"; L.hair = "bald"; L.beard = "none"; }
    const age = L.age_group;
    const C = FS.wardrobe.costume(L.species === "robot" && !L.costume ? "robot_body" : costumeName);
    const scale = (a.scale || 1) * (L.height || 1) * ({ child: 0.6, teen: 0.88, adult: 1, elder: 0.97 }[age] || 1);
    const lineless = FS.STYLE_MODE === "lineless";
    const headBase = lineless
      ? ({ child: 1.12, teen: 0.94, adult: 0.87, elder: 0.86 }[age] || 0.87)
      : ({ child: 1.32, teen: 1.08, adult: 1, elder: 1 }[age] || 1);
    const headK = headBase * (L.species === "alien" ? 1.25 : 1);
    const build = ({ slim: 0.86, average: 1, heavy: 1.24, muscular: 1.16 }[L.build] || 1) * (C.bulky || 1);
    const main = col(L.top_color, C.main);
    return {
      L, C, costumeName, scale, headK, build, age,
      skin: SKIN[L.skin] || (L.skin && L.skin[0] === "#" ? L.skin : SKIN.brown),
      hairC: HAIRC[L.hair_color] || (L.hair_color && L.hair_color[0] === "#" ? L.hair_color : (age === "elder" ? HAIRC.grey : HAIRC.black)),
      top: main, mainD: shade(main, -0.18),
      trim: col(L.trim_color, C.trim || "#d9aa45"),
      pants: col((a.look || {}).pants_color || C.pants, COLORS.navy),
      cape: L.cape === false || L.cape === "none" ? "" : (L.cape ? col(L.cape === true ? "" : L.cape, C.capeColor || main) : (C.cape ? col("", C.capeColor || main) : ""))
    };
  }
  rig.resolve = resolve;

  const HIP = { stand: 200, walk: 200, float: 200, sit: 172, ride: 0, kneel: 136, sit_ground: 62, lie: 200 };
  /** world y of the head centre (used by camera and bubbles) */
  rig.headY = function (a) {
    if (FS.animals && FS.animals.is(a)) return FS.animals.headY(a);
    const R = resolve(a);
    if (a.pose === "lie") return FS.GROUND - 60 * R.scale;
    let hip = a.pose === "sit" ? (a._seatY || 172) : (HIP[a.pose] || 200);
    if (a.pose === "ride") hip = a._rideY || 300;
    return FS.GROUND - (hip + 140 + 58 * R.headK) * R.scale - (a.pose === "float" ? 70 : 0);
  };

  // ------------------------------------------------------------------ expressions
  // brow: [tilt (deg, + = inner end up/sad), raise], eye: openness, pupil scale, mouth: [smile -1..1, base open 0..1]
  const EXPR = {
    neutral: { brow: [0, 0], eye: 1, pupil: 1, smile: 0.15, open: 0 },
    happy: { brow: [-4, 3], eye: 1, pupil: 1, smile: 0.8, open: 0.15 },
    smile: { brow: [0, 2], eye: 1, pupil: 1, smile: 0.6, open: 0 },
    laugh: { brow: [-6, 5], eye: 0.25, pupil: 1, smile: 1, open: 0.7, arcEyes: true },
    excited: { brow: [-6, 8], eye: 1.15, pupil: 1.1, smile: 0.9, open: 0.5 },
    proud: { brow: [-4, 2], eye: 0.8, pupil: 1, smile: 0.55, open: 0 },
    sad: { brow: [16, 2], eye: 0.8, pupil: 1, smile: -0.6, open: 0 },
    crying: { brow: [18, 2], eye: 0.4, pupil: 1, smile: -0.8, open: 0.25, tears: true },
    worried: { brow: [14, 5], eye: 1, pupil: 0.95, smile: -0.35, open: 0.05 },
    nervous: { brow: [12, 4], eye: 1.05, pupil: 0.85, smile: -0.2, open: 0.08, sweat: true },
    scared: { brow: [18, 9], eye: 1.25, pupil: 0.7, smile: -0.5, open: 0.4 },
    surprised: { brow: [0, 12], eye: 1.25, pupil: 0.8, smile: 0, open: 0.55, oMouth: true },
    shocked: { brow: [4, 15], eye: 1.35, pupil: 0.65, smile: -0.2, open: 0.75, oMouth: true },
    angry: { brow: [-20, -3], eye: 0.9, pupil: 0.9, smile: -0.5, open: 0.1 },
    annoyed: { brow: [-12, -2], eye: 0.65, pupil: 1, smile: -0.3, open: 0 },
    thinking: { brow: [-6, 6], eye: 0.9, pupil: 1, smile: -0.05, open: 0, look: [0.3, -0.7] },
    confused: { brow: [10, 6], eye: 1, pupil: 1, smile: -0.15, open: 0.05, look: [0, -0.3] },
    smug: { brow: [-8, 0], eye: 0.6, pupil: 1, smile: 0.5, open: 0 },
    embarrassed: { brow: [10, 2], eye: 0.75, pupil: 1, smile: 0.2, open: 0, blush: true, look: [-0.4, 0.5] },
    tired: { brow: [8, -2], eye: 0.45, pupil: 1, smile: -0.2, open: 0 },
    determined: { brow: [-12, 0], eye: 0.95, pupil: 1, smile: 0.1, open: 0 },
    calm: { brow: [0, 1], eye: 0.75, pupil: 1, smile: 0.3, open: 0 },
    disgusted: { brow: [-10, -1], eye: 0.7, pupil: 1, smile: -0.6, open: 0.1 },
    sleeping: { brow: [0, 0], eye: 0.0, pupil: 1, smile: 0.05, open: 0, closed: true },
    love: { brow: [4, 4], eye: 1, pupil: 1.2, smile: 0.8, open: 0.1, blush: true }
  };
  rig.EXPRESSIONS = Object.keys(EXPR);

  // hand targets relative to the near shoulder for each action (facing right, unscaled)
  function armTargets(a, T, R, talking, env) {
    const act = a.action || (talking ? "talk" : "idle");
    const ease_io = (k) => FS.util.ease.io(clamp(k));
    const sit = a.pose === "sit";
    const ph = (a._seed % 100) / 15.9;
    const sn = (k, sp = 1) => Math.sin(T * sp * 2 * Math.PI + ph + k);
    let near = [14, 156], far = [-12, 150], shrug = 0, headTilt = 0, lookDown = 0;
    const atTable = a.at_table || (sit && a.seat !== "sofa");
    if (atTable) { near = [116, 64]; far = [104, 66]; }
    switch (act) {
      case "talk": case "explain": {
        // hands rest, then rise on stressed words and settle again (see motion.js)
        const g = FS.motion ? FS.motion.sideTalk(a, { t: T - (a._t0 || 0), spec: a._spec || {} }) : { k: 0.5, acc: 0 };
        const restN = atTable ? [116, 64] : [14, 156], restF = atTable ? [104, 66] : [-12, 150];
        near = [lerp(restN[0], 78, g.k), lerp(restN[1], 50, g.k) + g.acc];
        if (act === "explain") far = [lerp(restF[0], 66, g.k * 0.8), lerp(restF[1], 58, g.k * 0.8) + g.acc * 0.6];
        headTilt = (g.nod || 0) * 0.6;
        break;
      }
      case "phone": near = [-12, -66]; headTilt = -3; break;
      case "phone_look": case "text": near = [72, 12]; far = [62, 20]; lookDown = 1; headTilt = 8; break;
      case "hold": case "carry": near = [74, 56]; far = [66, 60]; break;
      case "give": case "offer": near = [128, 40]; far = [118, 44]; break;
      case "point": near = [168, -6]; break;
      case "wave": near = [128 + 14 * sn(0, 1.6), -112]; break;
      case "think": near = [50, -46]; far = atTable ? far : [40, 100]; headTilt = -5; break;
      case "shrug": near = [64, 22]; far = [54, 24]; shrug = 9; break;
      case "facepalm": near = [52, -66]; headTilt = 8; break;
      case "celebrate": near = [36, -176]; far = [18, -172]; break;
      case "cheer": near = [40, -170 + 12 * sn(0, 2)]; far = [22, -166 + 12 * sn(1, 2)]; break;
      case "drink": {
        const c = (T + ph) % 4.2;
        const k = c < 0.6 ? prog(c, 0, 0.6, "io") : c < 1.8 ? 1 : 1 - prog(c, 1.8, 0.6, "io");
        near = [lerp(116, 52, k), lerp(64, -58, k)];
        break;
      }
      case "cross_arms": near = [48, 62]; far = [56, 58]; break;
      case "plead_hands": near = [66, 22 + 3 * sn(0, 3.2)]; far = [60, 22 + 3 * sn(0, 3.2)]; headTilt = 7; break;
      case "sip_teacup": { const c = (T + ph) % 4.0, k2 = c < 0.7 ? prog(c, 0, 0.7, "io") : c < 1.8 ? 1 : 1 - prog(c, 1.8, 0.7, "io"); near = [lerp(88, 46, k2), lerp(68, -54, k2)]; far = [68, 76]; break; }
      case "finger_lecture": near = [132, -16 + 10 * sn(0, 2.2)]; far = [32, 86]; headTilt = -3; break;
      case "lap_clasp": near = [62, 104]; far = [54, 106]; headTilt = 2; break;
      case "hand_on_chest": near = [34, 24]; far = [18, 126]; headTilt = 4; break;
      case "phone_ear": near = [12, -62]; far = [24, 120]; headTilt = -4; break;
      case "over_shoulder_study": near = [108 + 5 * sn(0, 4.5), 72]; far = [96 + 4 * sn(2, 4.8), 76]; lookDown = 1; headTilt = 10; break;
      case "write": near = [104 + 6 * sn(0, 3), 68 + 3 * sn(1, 5)]; lookDown = 1; headTilt = 10; break;
      case "type": near = [112 + 4 * sn(0, 6), 66]; far = [100 + 4 * sn(2, 6.5), 70]; lookDown = 0.7; headTilt = 6; break;
      case "read": near = [84, 10]; far = [74, 16]; lookDown = 1; headTilt = 8; break;
      case "cry": near = [42, -56]; far = [34, -50]; headTilt = 10; break;
      case "cook": near = [118 + 14 * sn(0, 1.4), 40 + 6 * sn(1, 1.4)]; far = [96, 52]; lookDown = 0.8; headTilt = 8; break;
      case "serve": near = [120, 26]; far = [104, 34]; break;
      case "clap": { const k = Math.abs(sn(0, 2.4)); near = [70, 30]; far = [70 - 30 * k, 34]; break; }
      case "hands_up": near = [60, -150]; far = [44, -150]; break;
      case "sleep": near = [96, 64]; far = [90, 64]; headTilt = 16; break;
      case "nod": headTilt = 6 * Math.max(0, sn(0, 1.4)); break;
      case "walk": case "run": {
        const sp = act === "run" ? 2.2 : 1.3;
        near = [18 + 34 * sn(0, sp), 150]; far = [18 - 34 * sn(0, sp), 150];
        break;
      }
      case "march": { near = [18 + 28 * sn(0, 1.6), 150]; far = [18 - 28 * sn(0, 1.6), 150]; break; }
      case "attack": {
        const c = ((T + ph) % 1.3) / 1.3;
        const k = c < 0.55 ? ease_io(c / 0.55) : 1 - ease_io((c - 0.55) / 0.45);
        near = [lerp(-30, 160, k), lerp(-130, 30, k)];
        far = [60, 40];
        break;
      }
      case "block": near = [40, 70]; far = [84, 4]; break;
      case "salute": near = [44, -84]; break;
      case "bow": near = [40, 130]; far = [30, 130]; break;
      case "present": near = [118 + 4 * sn(0, 0.5), 6]; break;
      case "cast": near = [150, -30 + 6 * sn(0, 2)]; far = [128, -14]; break;
      case "throw": {
        const c = ((T + ph) % 1.6) / 1.6;
        const k = ease_io(Math.min(1, c * 1.4));
        near = [lerp(-50, 170, k), lerp(-110, -10, k)];
        break;
      }
      case "dig": { const k = Math.abs(sn(0, 1.1)); near = [84, 50 + 50 * k]; far = [64, 30 + 50 * k]; headTilt = 10; break; }
      case "eat": {
        const c = (T + ph) % 2.6;
        const k = c < 0.4 ? prog(c, 0, 0.4, "io") : c < 1.0 ? 1 : 1 - prog(c, 1.0, 0.4, "io");
        near = [lerp(90, 50, k), lerp(40, -56, k)];
        break;
      }
      case "dance": near = [50 + 20 * sn(0, 1.2), -40 + 90 * sn(0, 1.2)]; far = [40 - 20 * sn(0, 1.2), -40 - 90 * sn(0, 1.2)]; headTilt = 6 * sn(1, 1.2); break;
      case "lift": near = [44, -168]; far = [26, -166]; break;
      case "greet": near = [58, 16]; far = [52, 20]; headTilt = 6; break;
      case "fly": near = [160, -70]; far = [150, -56]; break;
      case "sword_raise": near = [36, -176]; break;
      case "pray": near = [56, 0]; far = [50, 4]; headTilt = 8; break;
      case "pull": { const k = Math.abs(sn(0, 0.8)); near = [140 - 40 * k, 30]; far = [120 - 40 * k, 34]; break; }
      case "push": { const k = Math.abs(sn(0, 0.8)); near = [110 + 40 * k, -10]; far = [100 + 40 * k, -4]; break; }
      case "fish": near = [110, -20]; far = [96, -4]; break;
      case "scared_hide": near = [60, -40]; far = [50, -30]; headTilt = 10; break;
      default: break; // idle / listen
    }
    return { near, far, shrug, headTilt, lookDown };
  }

  /** two-bone inverse kinematics: returns elbow and hand points */
  function ik(px, py, tx, ty, L1, L2, elbowDown = true) {
    let dx = tx - px, dy = ty - py;
    let d = Math.hypot(dx, dy);
    const maxR = L1 + L2 - 0.5, minR = Math.abs(L1 - L2) + 1;
    if (d > maxR) { dx *= maxR / d; dy *= maxR / d; d = maxR; }
    if (d < minR) { dx *= minR / Math.max(d, 1e-3); dy *= minR / Math.max(d, 1e-3); d = minR; }
    const a = Math.atan2(dy, dx);
    const b = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1));
    const e1 = [px + L1 * Math.cos(a + b), py + L1 * Math.sin(a + b)];
    const e2 = [px + L1 * Math.cos(a - b), py + L1 * Math.sin(a - b)];
    // choose the elbow that hangs lower (or further back for raised hands)
    let e = e1[1] > e2[1] ? e1 : e2;
    if (!elbowDown) e = e1[0] < e2[0] ? e1 : e2;
    return { e, h: [px + dx, py + dy] };
  }

  function armPath(sx, sy, e, h, sleeve, skin, thick, shortSleeve, outline) {
    let s = "";
    if (shortSleeve) {
      const mx = lerp(sx, e[0], 0.75), my = lerp(sy, e[1], 0.75);
      s += S.path(`M${f(sx)},${f(sy)} L${f(e[0])},${f(e[1])} L${f(h[0])},${f(h[1])}`, "none", { stroke: skin, "stroke-width": thick * 0.78, "stroke-linecap": "round", "stroke-linejoin": "round" });
      s += S.line(sx, sy, mx, my, sleeve, thick);
    } else {
      s += S.path(`M${f(sx)},${f(sy)} L${f(e[0])},${f(e[1])} L${f(h[0])},${f(h[1])}`, "none", { stroke: sleeve, "stroke-width": thick, "stroke-linecap": "round", "stroke-linejoin": "round" });
      if (outline) s += S.path(`M${f(sx + 3)},${f(sy + 12)} L${f(e[0])},${f(e[1])}`, "none", { stroke: outline, "stroke-width": thick * 0.22, "stroke-linecap": "round", opacity: 0.55 });
    }
    s += S.circ(h[0], h[1], thick * 0.47, skin);
    return s;
  }

  // ------------------------------------------------------------------ hair
  const hl = (c) => ({ stroke: shade(c, -0.38), "stroke-width": 2.2, "stroke-linejoin": "round" });
  const hs = (d, c, w = 1.8) => S.path(d, "none", { stroke: shade(c, -0.24), "stroke-width": w, "stroke-linecap": "round", opacity: 0.5 });
  const hsh = (d, c) => S.path(d, "none", { stroke: shade(c, 0.24), "stroke-width": 4.5, "stroke-linecap": "round", opacity: 0.5 });
  function hairBack(R, hx, hy) {
    const h = R.L.hair, c = R.hairC, dd = shade(c, -0.12);
    if (h === "long" || h === "wavy" || h === "long_male")
      return S.path(`M${hx - 44},${hy - 24} C${hx - 70},${hy + 40} ${hx - 64},${hy + 100} ${hx - 52},${hy + (h === "long_male" ? 70 : 118)} L${hx - 4},${hy + (h === "long_male" ? 64 : 108)} Q${hx - 12},${hy + 50} ${hx},${hy + 10} Z`, dd, hl(c));
    if (h === "bob") return S.path(`M${hx - 48},${hy - 20} C${hx - 64},${hy + 20} ${hx - 58},${hy + 50} ${hx - 44},${hy + 58} L${hx + 4},${hy + 52} Q${hx - 6},${hy + 20} ${hx},${hy} Z`, dd, hl(c));
    if (h === "ponytail") return S.path(`M${hx - 44},${hy - 22} C${hx - 92},${hy - 4} ${hx - 84},${hy + 60} ${hx - 70},${hy + 90} Q${hx - 60},${hy + 30} ${hx - 34},${hy + 2} Z`, dd, hl(c));
    if (h === "bun") return S.circ(hx - 44, hy - 38, 24, c, hl(c)) + hs(`M${hx - 58},${hy - 40} Q${hx - 44},${hy - 54} ${hx - 30},${hy - 42}`, c);
    if (h === "hijab") { const hc = col(R.L.hijab_color, shade(R.top, 0.15)); return S.path(`M${hx - 56},${hy - 12} C${hx - 66},${hy + 70} ${hx - 40},${hy + 104} ${hx - 30},${hy + 104} L${hx + 40},${hy + 104} Q${hx + 46},${hy + 70} ${hx + 30},${hy + 56} Z`, shade(hc, -0.08), hl(hc)); }
    return "";
  }
  function hairFront(R, hx, hy) {
    const h = R.L.hair, c = R.hairC, ln = hl(c);
    const P = (d) => d.replace(/(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)/g, (m, x, y) => `${f(+x + hx)},${f(+y + hy)}`);
    switch (h) {
      case "bald": return R.L.age_group === "elder" || R.L.hair_fringe ? S.path(P("M-48,-22 Q-54,0 -44,20 Q-38,24 -34,16 Q-42,0 -40,-20 Q-43,-26 -48,-22 Z"), (R.L.age_group === "elder" && (R.L.hair_color || "black") === "black" ? "#8f8a86" : c), { opacity: 0.9 }) : "";
      case "buzz": return S.path(P("M40,-36 C20,-64 -30,-66 -46,-30 Q-50,-12 -46,2 L-34,4 Q-32,-20 -14,-34 Q14,-44 40,-36 Z"), c, Object.assign({ opacity: 0.92 }, ln));
      case "curly": case "afro": {
        let s = "";
        const big = h === "afro" ? 1.2 : 1;
        for (const [x, y] of [[36, -44], [18, -60], [-4, -66], [-26, -60], [-42, -44], [-50, -22], [-46, 0], [-30, -40], [0, -48]]) s += S.circ(hx + x * big, hy + y * big, 17 * big, c, ln);
        return s;
      }
      case "long": case "wavy": case "bob": case "braids":
        return S.path(P(`M44,-30 C36,-66 -10,-70 -40,-54 C-56,-40 -56,-10 -54,6 L-52,${h === "bob" ? 52 : 40} Q-30,30 -30,-8 Q-6,-26 14,-34 Q30,-36 44,-30 Z`), c, ln) +
          hs(P("M30,-50 Q0,-52 -30,-30 M10,-58 Q-20,-52 -42,-20"), c) + hsh(P("M-20,-56 Q0,-62 20,-56"), c) +
          (h === "braids" ? [0, 1, 2, 3, 4].map((i) => S.circ(hx - 50 - i * 3, hy + 10 + i * 18, 9, c, ln)).join("") : "");
      case "bun": case "ponytail": case "topknot":
        return S.path(P("M42,-30 C30,-64 -10,-66 -40,-52 C-54,-40 -54,-14 -52,2 L-38,8 Q-36,-20 -10,-34 Q16,-38 42,-30 Z"), c, ln) + hs(P("M30,-46 Q0,-50 -30,-34"), c) +
          hsh(P("M-16,-54 Q4,-60 22,-52"), c) + (h === "topknot" ? S.ell(hx - 12, hy - 74, 14, 18, c, ln) : "");
      case "hijab": {
        const hc = col(R.L.hijab_color, shade(R.top, 0.15));
        return S.path(P("M52,-6 C48,-72 -6,-72 -40,-60 C-66,-46 -62,-10 -60,6 Q-58,50 -26,66 Q16,76 44,50 L36,40 Q8,56 -14,44 Q-32,20 -26,-22 Q-6,-44 28,-38 Q44,-30 52,-6 Z"), hc, hl(hc)) +
          S.path(P("M-50,-30 Q-56,10 -40,50"), "none", { stroke: shade(hc, -0.2), "stroke-width": 2, opacity: 0.5 });
      }
      case "cap":
        return S.path(P("M-50,-4 Q-52,-64 0,-64 Q44,-62 46,-26 Z"), col(R.L.cap_color, R.top), hl(col(R.L.cap_color, R.top))) +
          S.path(P("M30,-30 L84,-24 Q84,-16 76,-15 L30,-18 Z"), shade(col(R.L.cap_color, R.top), -0.25));
      case "side_part":
        return S.path(P("M44,-28 C44,-60 10,-72 -18,-66 C-44,-60 -54,-36 -50,-12 L-38,6 Q-38,-22 -14,-36 Q14,-46 44,-28 Z"), c, ln) +
          hs(P("M-6,-62 C14,-62 30,-52 40,-38 M-20,-56 C0,-56 20,-48 34,-34"), c) + hsh(P("M-10,-60 Q14,-62 32,-48"), c);
      case "spiky":
        return S.path(P("M38,-30 L44,-64 L20,-54 L8,-82 L-10,-58 L-34,-78 L-36,-48 L-60,-42 L-48,-4 L-36,6 Q-34,-22 -10,-34 Q14,-38 38,-30 Z"), c, ln);
      case "mohawk": return S.path(P("M-40,-30 Q-20,-110 24,-62 Q0,-56 -40,-30 Z"), c, ln);
      case "long_male": return S.path(P("M40,-30 C30,-68 -10,-70 -40,-56 C-58,-42 -56,-10 -56,4 L-52,56 Q-34,30 -32,-12 Q-6,-30 40,-30 Z"), c, ln) + hs(P("M24,-50 Q-6,-54 -36,-28"), c);
      default: // short: volume on top, a soft fringe over the forehead, short at the back and above the ear
        return S.path(P("M44,-34 Q46,-26 40,-28 Q42,-40 30,-44 Q32,-34 22,-36 Q16,-44 6,-42 C-12,-40 -24,-30 -26,-12 L-28,-4 Q-34,-6 -38,6 " +
          "Q-48,4 -50,-10 C-56,-40 -40,-66 -8,-70 Q10,-76 26,-68 Q46,-62 44,-34 Z"), c, ln) +
          hs(P("M-6,-64 Q16,-58 30,-44 M-24,-58 Q-4,-50 8,-42 M-40,-40 Q-34,-26 -30,-14"), c) + hsh(P("M-26,-60 Q-8,-68 12,-64"), c);
    }
  }

  // ------------------------------------------------------------------ head
  function faceAccessories(L, ex, ey) {
    let s = "";
    if (L.accessory === "sunglasses") s += S.rect(ex - 14, ey - 8, 30, 16, "#1d1d1f", { rx: 6 }) + S.line(ex - 14, ey - 4, -24, 0, "#1d1d1f", 3);
    if (L.accessory === "eyepatch") s += S.ell(ex, ey, 12, 11, "#1d1d1f") + S.line(-46, -24, 50, -18, "#1d1d1f", 3);
    if (L.accessory === "monocle") s += S.circ(ex + 1, ey, 13, "rgba(255,255,255,0.15)", { stroke: "#c9a24a", "stroke-width": 3 }) + S.path(`M${ex + 1},${ey + 13} q-4,40 -20,60`, "none", { stroke: "#c9a24a", "stroke-width": 2 });
    if (L.accessory === "earrings") s += S.circ(-28, 26, 5, "#d9aa45");
    return s;
  }

  function head(a, R, ctx, talking, env, tilt, lookDown) {
    const L = R.L, T = ctx.T;
    const E = Object.assign({}, EXPR[a.expression] || EXPR.neutral);
    const skin = R.skin, skinD = shade(skin, -0.16), skinDD = shade(skin, -0.32);
    const hw = L.headwear && L.headwear !== "none" ? L.headwear : (L.accessory === "chef_hat" ? "chef_hat" : "none");
    const hidesHair = FS.wardrobe.hidesHair.has(hw), hidesFace = FS.wardrobe.hidesFace.has(hw);
    let s = "";
    const per = 3.1 + (a._seed % 17) / 10, bph = (a._seed % 23) / 7;
    const bt = (T + bph) % per;
    const blink = bt < 0.13 ? 1 - Math.sin((bt / 0.13) * Math.PI) : 1;
    const open = clamp(Math.max(E.open, talking ? env : 0));

    if (L.head && FS.animals) {  // an animal head on a person (talking cat detective, bear chef ...)
      s += FS.animals.head(L.head, a, ctx, { open, blink, E, lookDown });
      if (hw !== "none") s += S.g(FS.wardrobe.headwear(hw, R, T), { transform: "translate(0,-6)" });
      return S.g(s, { transform: `rotate(${f(tilt)} -4 46)` });
    }
    if (L.species === "robot") {
      s += S.line(-6, -56, -10, -92, "#6f777e", 4) + S.circ(-10, -96, 7, "#ff6b4a", { opacity: 0.6 + 0.4 * Math.sin(T * 4) });
      s += S.rect(-48, -56, 98, 104, skin, { rx: 24 }) + S.line(-48, -6, 50, -6, shade(skin, -0.15), 2) + S.circ(-30, 6, 9, shade(skin, -0.2));
      s += S.rect(4, -26, 48, 26, "#20242c", { rx: 13 });
      const eh = Math.max(2, 9 * blink * (E.eye || 1));
      if (E.arcEyes) s += S.path("M14,-12 q6,-8 12,0 M32,-12 q6,-8 12,0", "none", { stroke: "#4fe3ff", "stroke-width": 4 });
      else s += S.ell(20, -13, 6, eh, "#4fe3ff") + S.ell(38, -13, 6, eh, "#4fe3ff");
      s += S.rect(14, 18, 32, 8 + open * 14, "#20242c", { rx: 4 }) + [20, 28, 36].map((x) => S.line(x, 20, x, 24 + open * 14, "#4fe3ff", 2, { opacity: 0.6 })).join("");
      if (hw !== "none") s += FS.wardrobe.headwear(hw, R, T);
      return S.g(s, { transform: `rotate(${f(tilt)} -4 46)` });
    }
    if (L.species === "alien") {
      s += S.line(-10, -50, -26, -96, shade(skin, -0.2), 4) + S.circ(-26, -100, 7, shade(skin, 0.2)) + S.line(10, -52, 18, -98, shade(skin, -0.2), 4) + S.circ(18, -102, 7, shade(skin, 0.2));
      s += S.path("M-44,-4 Q-50,-60 2,-60 Q52,-60 50,-4 Q48,34 24,50 Q4,60 -14,48 Q-40,30 -44,-4 Z", skin);
      const eo = Math.max(0.12, blink * (E.eye || 1));
      s += S.ell(24, -4, 15, 21 * eo, "#14121a", { transform: "rotate(-18 24 -4)" }) + S.circ(28, -12 * eo, 4, "#ffffff", { opacity: 0.85 });
      s += open > 0.06 ? S.ell(30, 32, 6, 3 + open * 9, "#2b1d24") : S.line(24, 32, 36, 30 + E.smile * -3, "#2b1d24", 3);
      if (hw !== "none") s += FS.wardrobe.headwear(hw, R, T);
      return S.g(s, { transform: `rotate(${f(tilt)} -4 46)` });
    }
    if (!hidesHair) s += hairBack(R, 0, 0);
    const line = shade(skin, -0.38), lw = { stroke: line, "stroke-width": 2.2, "stroke-linejoin": "round" };
    // profile: back of the skull, forehead, brow, nose, lips, chin and jaw
    const faceD = "M-46,-14 C-50,-50 -20,-66 10,-62 C34,-58 46,-40 46,-18 C46,-12 48,-8 50,-4 L59,11 Q62,18 54,19 L50,20 Q53,25 50,28 Q47,30 49,33 " +
      "Q51,39 46,45 C44,54 34,60 21,60 C6,60 -6,54 -14,46 C-30,36 -44,20 -46,-14 Z";
    s += S.path(faceD, skin, lw);
    const fid = `sf${a._seed}`;
    s += `<defs><clipPath id="${fid}"><path d="${faceD}"/></clipPath></defs><g clip-path="url(#${fid})">` +
      S.path("M-60,-70 L-20,-70 C-30,-30 -24,20 -2,48 L-60,70 Z", skinD, { opacity: 0.4 }) +   // the side of the head away from the light
      S.path("M8,58 C20,52 34,50 46,44 L60,70 L0,70 Z", skinD, { opacity: 0.45 }) + "</g>";
    // ear
    s += S.g(S.path("M-14,-12 C2,-18 6,6 0,18 Q-6,26 -14,20 Q-20,4 -14,-12 Z", skin, lw) +
      S.path("M-10,-6 C-2,-8 0,8 -4,13 Q-8,10 -7,4", "none", { stroke: skinDD, "stroke-width": 1.9, opacity: 0.6, "stroke-linecap": "round" }), { transform: "translate(-7,1) scale(0.9)" });
    if (L.species === "zombie") s += S.path("M-10,-30 l10,8 l-6,6", "none", { stroke: "#6a7a5a", "stroke-width": 3 });
    s += S.ell(24, 22, 10, 6.5, E.blush ? "#e07a76" : "#d98a72", { opacity: E.blush ? 0.55 : 0.18 });
    s += S.path("M54,19 Q50,22 47,18", "none", { stroke: skinDD, "stroke-width": 2, "stroke-linecap": "round", opacity: 0.7 });   // nostril
    const bc = R.hairC, bl = { stroke: shade(bc, -0.35), "stroke-width": 1.8, "stroke-linejoin": "round" };
    if (L.beard === "full") s += S.path("M-12,0 Q-14,44 10,62 Q34,68 48,44 L46,36 Q30,38 22,30 Q6,26 -4,0 Z", bc, bl);
    else if (L.beard === "long") s += S.path("M-12,0 Q-18,80 22,130 Q52,80 48,44 L46,36 Q30,38 22,30 Q6,26 -4,0 Z", bc, bl) +
      S.path("M10,60 Q16,90 22,118 M30,56 Q34,84 28,108", "none", { stroke: shade(bc, 0.18), "stroke-width": 2.4, opacity: 0.6 });
    else if (L.beard === "stubble") s += S.path("M-10,6 Q-8,48 14,58 Q36,60 46,44 Q30,40 20,32 Q4,28 -10,6 Z", bc, { opacity: 0.2 });
    else if (L.beard === "goatee") s += S.path("M38,38 Q40,58 50,44 Q44,42 38,38 Z", bc, bl);
    if (["mustache", "full", "goatee", "long"].includes(L.beard)) s += S.path("M34,21 Q44,17 52,22 Q44,27 34,24 Z", bc, bl);
    // mouth (lip-synced shapes from the voice), seen from the side: half a mouth at the front of the face
    const sm = E.smile, mx = 41, my = 30;
    const mP = FS.anat ? FS.anat.mouthAt(ctx, talking, env) : null;
    s += FS.anat.mouth(mx, my, mP, talking ? sm * 0.6 : sm, { skin, scale: 0.72, oMouth: E.oMouth, open: talking ? 0 : E.open, id: `s${a._seed}`,
      lip: L.gender === "female" ? "#b5524e" : shade(skin, -0.22), lineColor: ["full", "long"].includes(L.beard) ? "#d6a08a" : "#4a2620" });
    // profile eye: an open "<" shape looking forward, iris at the front
    const ex = 30, ey = -6;
    let eo = E.eye * blink;
    if (E.closed || a.action === "sleep" || a.pose === "lie" && a.action === "sleep") eo = 0;
    const look = E.look || [0, 0];
    const ly = look[1] * 3 + lookDown * 3;
    const lid = "#24160f";
    if (E.arcEyes || eo < 0.18) {
      const up = E.arcEyes ? -1 : 1;
      s += S.path(`M${ex - 8},${ey} Q${ex},${ey + up * 6} ${ex + 8},${ey}`, "none", { stroke: lid, "stroke-width": 3.4, "stroke-linecap": "round" });
    } else {
      const h = 10 * eo;
      const eyeD = `M${ex - 9},${ey} C${ex - 4},${ey - h} ${ex + 6},${ey - h} ${ex + 10},${ey - 1} C${ex + 6},${ey + h * 0.7} ${ex - 4},${ey + h * 0.7} ${ex - 9},${ey} Z`;
      const cid = `se${a._seed}`;
      s += S.path(eyeD, L.species === "zombie" ? "#e8e4c8" : "#fbf8f2");
      s += `<defs><clipPath id="${cid}"><path d="${eyeD}"/></clipPath></defs><g clip-path="url(#${cid})">` +
        S.ell(ex + 4.5, ey + ly, 5 * E.pupil, 6.4 * E.pupil, L.eye_color ? col(L.eye_color, "#4a2c1c") : "#4a2c1c") + S.ell(ex + 5.5, ey + ly, 2.6 * E.pupil, 3.6 * E.pupil, "#0f0908") +
        S.circ(ex + 6.5, ey + ly - 2.6, 1.6, "#ffffff", { opacity: 0.9 }) + "</g>";
      s += S.path(`M${ex - 9.5},${ey + 0.5} C${ex - 4},${ey - h - 1} ${ex + 6},${ey - h - 1} ${ex + 10.5},${ey - 1.5}` + (L.gender === "female" ? ` l3,-3` : ""), "none",
        { stroke: lid, "stroke-width": 3.2, "stroke-linecap": "round", "stroke-linejoin": "round" });
    }
    const [bt2, braise] = E.brow;
    const bxx = ex + 1, by = ey - 18 - braise;
    s += S.g(S.path(`M${bxx - 11},${by + 2} Q${bxx},${by - 4} ${bxx + 12},${by} Q${bxx},${by + 2} ${bxx - 11},${by + 5} Z`, L.hair === "bald" ? shade(skin, -0.45) : shade(R.hairC, -0.05),
      { stroke: L.hair === "bald" ? shade(skin, -0.45) : shade(R.hairC, -0.05), "stroke-width": 1.5, "stroke-linejoin": "round" }), { transform: `rotate(${f(-bt2)} ${f(bxx + 12)} ${f(by)})` });
    if (L.glasses) s += S.circ(ex + 3, ey, 14, "rgba(255,255,255,0.18)", { stroke: "#2a2a2a", "stroke-width": 3.2 }) + S.line(ex - 11, ey - 2, -12, 0, "#2a2a2a", 3);
    s += faceAccessories(L, ex, ey);
    if (E.tears) { const k = (T * 0.8) % 1; s += S.path(`M${ex - 2},${ey + 12 + k * 30} q4,8 0,12 q-4,-4 0,-12 Z`, "#8fc3e6", { opacity: 1 - k }); }
    if (!hidesHair) s += hairFront(R, 0, 0);
    if (L.accessory === "flower") s += S.circ(-40, -36, 9, "#f2b33d") + S.circ(-40, -36, 4, "#d9622b");
    if (hw !== "none") s += FS.wardrobe.headwear(hw, R, T);
    void hidesFace;
    return S.g(s, { transform: `rotate(${f(tilt)} -4 46)` });
  }

  // ------------------------------------------------------------------ seats drawn with the actor
  function seat(a, R, x, y, P) {
    const k = Math.max(0.85, R.scale);
    if (a.seat === "stool") return S.g(S.line(-30, y + 10, -44, 0, "#2b2727", 7) + S.line(30, y + 10, 44, 0, "#2b2727", 7) + S.line(4, y + 10, 6, -2, "#3a3434", 6) +
      S.ell(0, y + 4, 56, 12, "#2f2a2a") + S.ell(0, y, 56, 11, "#3b3535"), { transform: `translate(${f(x)},${f(FS.GROUND)}) scale(${f(k)})` });
    const back = -a._facing;
    if (a.seat === "chair") return S.g(S.rect(-46, y - 4, 96, 14, P.wood, { rx: 5 }) + S.line(-40, y + 8, -40, 0, P.wood2, 8) + S.line(42, y + 8, 42, 0, P.wood2, 8) +
      S.rect(back > 0 ? 40 : -50, y - 150, 12, 154, P.wood2, { rx: 5 }), { transform: `translate(${f(x)},${f(FS.GROUND)}) scale(${f(k)})` });
    if (a.seat === "throne") return S.g(S.rect(-70, y - 6, 150, 30, "#8f1f2e", { rx: 8 }) + S.rect(-66, y + 20, 140, -y - 20, "#c9a240", { rx: 6 }) +
      S.rect(back > 0 ? 50 : -90, y - 230, 40, 250, "#c9a240", { rx: 14 }) + S.rect(back > 0 ? 56 : -84, y - 220, 28, 200, "#8f1f2e", { rx: 10 }) +
      S.circ(back > 0 ? 70 : -70, y - 236, 14, "#e2c25a"), { transform: `translate(${f(x)},${f(FS.GROUND)}) scale(${f(k)})` });
    if (a.seat === "rock") return S.g(S.path(`M-70,0 Q-80,${y} -20,${y - 6} Q60,${y - 10} 70,0 Z`, "#9a9086"), { transform: `translate(${f(x)},${f(FS.GROUND)}) scale(${f(k)})` });
    return "";
  }

  // ------------------------------------------------------------------ legs
  function legPoints(pose, hipY, lA, lB, liftA, liftB) {
    switch (pose) {
      case "sit": return { near: [[6, hipY + 4], [108, hipY + 2], [112, -16]], far: [[-8, hipY], [96, hipY - 2], [102, -16]] };
      case "sit_ground": return { near: [[0, hipY], [74, hipY - 22], [34, -14]], far: [[-8, hipY + 4], [60, hipY - 6], [-4, -14]] };
      case "kneel": return { near: [[8, hipY], [70, hipY + 40], [66, -16]], far: [[-6, hipY], [-2, -24], [-84, -16]] };
      case "ride": return { near: [[2, hipY], [34, hipY + 66], [26, hipY + 136]], far: [[-6, hipY], [20, hipY + 62], [12, hipY + 130]] };
      case "float": return { near: [[10, hipY + 10], [4, hipY / 2 + 6], [-14, -24]], far: [[-10, hipY + 10], [-18, hipY / 2 + 10], [-38, -34]] };
      default: return { near: [[10, hipY + 10], [11 + lA / 2, hipY / 2 - liftA / 2], [12 + lA, -18 - liftA]], far: [[-10, hipY + 10], [-8 + lB / 2, hipY / 2 - liftB / 2], [-6 + lB, -18 - liftB]] };
    }
  }
  const poly = (p) => `M${f(p[0][0])},${f(p[0][1])} L${f(p[1][0])},${f(p[1][1])} L${f(p[2][0])},${f(p[2][1])}`;

  function foot(R, p, back) {
    const C = R.C, sh = C.shoes, x = p[0], y = p[1] + 2;
    const ln = (c) => ({ stroke: shade(c, -0.38), "stroke-width": 2, "stroke-linejoin": "round" });
    let d;
    if (sh === "boots") { const bc = C.bootColor || "#3a2a20"; d = S.path("M-16,-44 L14,-44 L14,-6 Q36,-6 38,8 L-18,8 Z", bc, ln(bc)) + S.rect(-18, 5, 57, 5, shade(bc, -0.3), { rx: 2 }); }
    else if (sh === "sandals" || sh === "bare") { const sk = shade(R.skin, -0.03); d = S.path("M-14,-8 Q2,-12 22,-2 Q36,2 32,8 L-16,8 Z", sk, ln(sk)) + (sh === "sandals" ? S.rect(-16, 6, 50, 4, "#6d4631", { rx: 2 }) + S.line(-6, -6, 10, -2, "#6d4631", 4) : ""); }
    else { const sc = C.shoeColor || "#231d1c"; d = S.path("M-15,-10 Q0,-16 18,-6 Q36,-2 36,8 L-16,8 Q-19,-2 -15,-10 Z", sc, ln(sc)) + S.rect(-17, 6, 54, 5, shade(sc, -0.35), { rx: 2 }) +
      S.path("M2,-11 Q14,-10 22,-4", "none", { stroke: shade(sc, 0.38), "stroke-width": 2, opacity: 0.7, "stroke-linecap": "round" }); }
    return S.g(d, { transform: `translate(${f(x)},${f(y)})${back ? " rotate(-8)" : ""}` });
  }

  function drawLegs(R, pose, pts, legW) {
    const C = R.C, kind = C.legs;
    const covered = ["robe", "gown", "skirt", "lungi"].includes(kind);
    const standing = ["stand", "walk", "float", "lie"].includes(pose);
    let col1, col2, w = legW;
    if (kind === "bare" || (covered && standing)) { col1 = shade(R.skin, -0.02); col2 = shade(R.skin, -0.12); w = legW * 0.8; }
    else if (kind === "armor") { col1 = "#b6bcc2"; col2 = "#9aa1a7"; }
    else if (covered) { col1 = kind === "lungi" ? R.trim : R.top; col2 = shade(col1, -0.1); w = legW * 1.5; }
    else { col1 = R.pants; col2 = shade(R.pants, -0.12); if (kind === "wide") w = legW * 1.55; }
    const back = pose === "kneel";
    const leg = (pp, c) => FS.anat.limb(pp[0], pp[1], pp[2], w * 0.56, w * 0.48, w * 0.42, c, { shadeSide: 1, folds: !(kind === "bare" || (covered && standing)), outline: shade(c, -0.38) });
    let s = leg(pts.far, col2) + foot(R, pts.far[2], back);
    s += leg(pts.near, col1) + foot(R, pts.near[2], false);
    if (C.greaves) for (const p of [pts.far, pts.near]) s += S.path(FS.anat.capsule([p[1][0], p[1][1] + 8], [p[2][0], p[2][1] - 8], legW * 0.46, legW * 0.4), C.greaves, { stroke: shade(C.greaves, -0.35), "stroke-width": 1.8 });
    if (kind === "armor") for (const p of [pts.far, pts.near]) s += S.circ(p[1][0], p[1][1], legW * 0.45, "#cfd4d8", { stroke: "#8f969c", "stroke-width": 2 });
    return s;
  }

  // ------------------------------------------------------------------ ghost (no legs)
  function ghost(a, ctx, R) {
    const T = ctx.T, bob = Math.sin(T * 2 + a._seed) * 10, E = EXPR[a.expression] || EXPR.neutral;
    const env = a.talk ? ((ctx.spec.mouth || [])[ctx.frame] || 0) : 0;
    let w = "";
    for (let i = 0; i <= 6; i++) w += ` Q${f(-60 + i * 20 + 10)},${f(-60 + (i % 2 ? 18 : -6) + Math.sin(T * 3 + i) * 5)} ${f(-60 + (i + 1) * 20)},-60`;
    let s = S.path(`M-60,-60 L-60,-260 Q-60,-370 10,-370 Q80,-370 80,-260 L80,-60 L60,-60${w.replace(/^ Q[^Q]*/, "")}`, "#f4f6fb", { opacity: 0.88 });
    s = S.path(`M-60,-60 L-60,-260 Q-60,-370 10,-370 Q80,-370 80,-260 L80,-60 Q70,-40 60,-60 Q50,-80 40,-60 Q30,-40 20,-60 Q10,-80 0,-60 Q-10,-40 -20,-60 Q-30,-80 -40,-60 Q-50,-40 -60,-60 Z`, "#f4f6fb", { opacity: 0.88 });
    s += S.ell(14, -290, 10, 16 * (E.closed ? 0.1 : 1), "#2b2b35") + S.ell(48, -290, 10, 16 * (E.closed ? 0.1 : 1), "#2b2b35");
    s += S.ell(32, -248, 8, 4 + env * 12 + (E.oMouth ? 8 : 0), "#2b2b35");
    s += S.ell(-60, -190, 16, 26, "#f4f6fb", { opacity: 0.88, transform: `rotate(${f(-20 + Math.sin(T * 2) * 10)} -60 -190)` });
    return S.g(S.ell(10, 0, 60, 10, "rgba(60,60,90,0.12)"), { transform: `translate(${f(a._xNow)},${f(FS.GROUND)})` }) +
      S.g(s, { transform: `translate(${f(a._xNow)},${f(FS.GROUND - 40 + bob)}) scale(${f(a._facing * R.scale)},${f(R.scale)})` });
  }

  // shared with front.js (front / three-quarter / back views)
  rig._int = { EXPR, ik, seat, foot, col, lum, SKIN, HAIRC, faceAccessories };
  /** which view to draw: "side" (profile), "front", "three_quarter" or "back" */
  rig.viewOf = function (a) {
    const v = a.view || "side";
    if (v === "side" || !FS.front) return "side";
    const L = (a.look || {});
    if (["lie", "ride", "kneel", "sit_ground"].includes(a.pose) || L.species === "ghost" || L.head) return "side";
    if (a._x2 != null && a.pose === "walk" && v !== "back") return "side";
    return v;
  };

  // ------------------------------------------------------------------ main draw
  rig.draw = function (a, ctx) {
    if (FS.animals && FS.animals.is(a)) return FS.animals.draw(a, ctx);
    if (rig.viewOf(a) !== "side") return FS.front.draw(a, ctx, resolve(a));
    const P = FS.P, T = ctx.T, t = ctx.t, D = ctx.spec.duration;
    const R = resolve(a);
    const L = R.L, C = R.C, k = R.scale;
    if (L.species === "alien" && !(a.look || {}).skin) R.skin = SKIN.green;
    if (L.species === "zombie" && !(a.look || {}).skin) R.skin = SKIN.zombie;
    const talking = !!a.talk;
    const mouth = ctx.spec.mouth || [];
    let env = talking ? (mouth[Math.min(mouth.length - 1, ctx.frame)] || 0) : 0;
    if (talking && !mouth.length) env = Math.max(0, Math.sin(T * 13) * 0.5 + Math.sin(T * 7.3) * 0.3);
    let x = a._x, pose = a.pose || "stand";
    let walking = pose === "walk" || ["walk", "run", "march"].includes(a.action);
    if (a._x2 != null) {
      const k2 = prog(t, a.walk_start || 0, a.walk_dur || Math.max(0.6, D * 0.8), "io");
      x = lerp(a._x, a._x2, k2);
      walking = (k2 > 0 && k2 < 1) || a.action === "march";
    }
    if (a._rideX != null) x = a._rideX;
    a._xNow = x;
    if (L.species === "ghost") return ghost(a, ctx, R);
    const fc = a._facing, G = FS.GROUND;
    if (pose === "walk") pose = "stand";
    if (pose === "fly") pose = "float";
    let hipY = -(pose === "sit" ? (a._seatY || 172) : (HIP[pose] || 200));
    if (pose === "ride") hipY = -(a._rideY || 300);
    let hop = (a.action === "celebrate" || a.action === "jump") ? -Math.abs(Math.sin(T * 5)) * 26 : 0;
    if (a.action === "dance") hop = -Math.abs(Math.sin(T * 3.8)) * 14;
    if (pose === "float") hop = -70 + Math.sin(T * 1.6 + a._seed) * 12;
    const breathe = 1 + 0.012 * Math.sin(T * 1.7 + a._seed);
    const W0 = 104 * R.build;
    a._spec = ctx.spec; a._t0 = ctx.T - ctx.t;
    const arms = armTargets(a, T, R, talking, env);
    let s = "";
    // ---- aura and seat (behind)
    const topY = hipY - 140 - 112 * R.headK;
    if (L.aura && L.aura !== "none") s += S.g(FS.wardrobe.aura(L.aura, topY, T), { transform: `translate(${f(x)},${f(G + hop)}) scale(${f(k)})` });
    if (pose === "sit") s += seat(a, R, x, hipY + 4, P);
    let b = "";
    // ---- legs
    let lA = 0, lB = 0, liftA = 0, liftB = 0;
    if (walking && pose === "stand") {
      const sp = a.action === "run" ? 2.2 : a.action === "march" ? 1.6 : 1.3;
      const ph = T * sp * 2 * Math.PI;
      lA = 34 * Math.sin(ph); lB = -lA;
      liftA = Math.max(0, Math.cos(ph)) * 14; liftB = Math.max(0, -Math.cos(ph)) * 14;
    }
    const pts = legPoints(pose, hipY, lA, lB, liftA, liftB);
    const legW = 30 * Math.max(0.9, R.build * 0.95);
    b += drawLegs(R, pose, pts, legW);
    // ---- upper body
    let u = "";
    const shY = hipY - 140 - arms.shrug * 0.3;
    const lean = L.age_group === "elder" ? 10 : 0;
    const hw = W0 / 2, belly = R.build > 1.1 && L.build === "heavy" ? 14 : 4;
    const standing = ["stand", "float", "lie"].includes(pose);
    const hemMap = { hip: 8, thigh: 60, knee: 112, ankle: -hipY - 16 };
    let hem = hemMap[C.hem] != null ? hemMap[C.hem] : 8;
    if (!standing) hem = Math.min(hem, pose === "sit" ? 26 : 34);
    const tb = hipY + hem;
    const flare = { robe: 1.28, gown: 2.0, skirt: 1.38 }[C.legs] || (hem > 40 ? 1.14 : 1);
    const c = { hw, shY, hipY, tb, lean, T, main: R.top, mainD: R.mainD, trim: R.trim, skin: R.skin, belly };
    // cape / wings / quiver behind
    if (R.cape) u += FS.wardrobe.cape(c, R.cape, T);
    if (L.accessory === "wings" || L.wings) {
      const wc = L.wings_color ? col(L.wings_color, "#e9f2ff") : "#eef4ff", fl = Math.sin(T * 6) * 8;
      u += S.path(`M${-hw * 0.3},${shY + 30} Q${-hw - 120},${shY - 120 - fl} ${-hw - 150},${shY + 10} Q${-hw - 90},${shY + 20} ${-hw - 120},${shY + 70} Q${-hw - 50},${shY + 60} ${-hw * 0.3},${shY + 70} Z`, wc, { opacity: 0.85 });
    }
    if (L.accessory === "quiver") u += S.g(S.rect(-12, -70, 26, 120, "#7a5232", { rx: 6 }) + [0, 8, 16].map((dx) => S.line(-4 + dx, -70, -4 + dx, -96, "#e2d6b8", 3)).join(""), { transform: `translate(${f(-hw)},${f(shY + 40)}) rotate(-20)` });
    if (L.accessory === "backpack") u += S.rect(-hw - 30, shY + 20, 44, 90, "#6d4631", { rx: 12 });
    // far arm
    const fs = [-12 + lean, shY + 26];
    const fa = ik(fs[0], fs[1], fs[0] + arms.far[0], fs[1] + arms.far[1] - arms.shrug, 86, 80);
    const armT = 30 * Math.max(0.92, R.build * 0.94);
    const handC = C.gloves || null;
    u += arm(fs, fa, armT, true);
    // torso
    const tw = C.skinTorso ? R.skin : (C.legs === "lungi" ? R.top : R.top);
    const torsoBottom = C.skinTorso || C.legs === "lungi" ? hipY + 8 : tb;
    const fl2 = C.skinTorso || C.legs === "lungi" ? 1 : flare;
    const tEdge = { stroke: shade(tw, -0.38), "stroke-width": 2.3, "stroke-linejoin": "round" };
    const sideTorso = `M${-hw * fl2 + 2},${torsoBottom} L${-hw + 2},${Math.max(hipY, shY + 40)} L${-hw - 2 + lean * 0.5},${shY + 30} Q${-hw + lean},${shY - 2} ${-hw + 26 + lean},${shY - 6} L${hw - 22 + lean},${shY - 6} Q${hw + 2 + lean},${shY - 2} ${hw + 4 + lean * 0.6},${shY + 34} Q${hw + 6 + belly},${(shY + hipY) / 2 + 20} ${hw + 2},${Math.max(hipY, shY + 40)} L${hw * fl2 + 2},${torsoBottom} Z`;
    u += S.path(sideTorso, tw, tEdge);
    if (L.top_pattern && !C.skinTorso) u += FS.wardrobe.patternFill(sideTorso, L.top_pattern, tw, L.pattern_color, a._seed);
    if (C.skinTorso) {
      u += S.path(`M${4 + lean},${shY + 40} Q${20},${shY + 54} ${hw},${shY + 44}`, "none", { stroke: shade(R.skin, -0.18), "stroke-width": 3, opacity: 0.6 });
      if (hem > 10) u += S.path(`M${-hw - 2},${hipY - 6} L${hw + 4},${hipY - 6} L${hw * 1.15 + 4},${tb} L${-hw * 1.12},${tb} Z`, R.top) +
        [0.25, 0.5, 0.75].map((q) => S.line(-hw + q * hw * 2, hipY, -hw * 1.12 + q * hw * 2.3, tb - 4, shade(R.top, -0.12), 2)).join("");
    }
    if (C.legs === "lungi") {
      const lb = standing ? -14 : hipY + 40;
      u += S.path(`M${-hw - 4},${hipY - 4} L${hw + 6},${hipY - 4} L${hw + 10},${lb} L${-hw - 6},${lb} Z`, R.trim, edge(R.trim));
      for (let yy = hipY + 10; yy < lb; yy += 22) u += S.line(-hw - 4, yy, hw + 8, yy, shade(R.trim, -0.25), 2, { opacity: 0.6 });
      for (let xx = -hw + 8; xx < hw; xx += 22) u += S.line(xx, hipY - 2, xx, lb, shade(R.trim, 0.25), 2, { opacity: 0.5 });
    }
    if (C.skirtBand && standing) u += S.path(`M${-hw * fl2 + 10},${tb - 10} L${hw * fl2 - 4},${tb - 10}`, "none", { stroke: R.trim, "stroke-width": 8 });
    if (!C.skinTorso) u += S.path(`M${-hw + 8},${shY + 30} L${-hw + 6},${Math.min(tb, hipY + 40) - 6}`, "none", { stroke: R.mainD, "stroke-width": 10, "stroke-linecap": "round", opacity: 0.45 });
    // collars and ties
    if (C.collar === true) u += S.path(`M${-2 + lean},${shY - 12} L${14 + lean},${shY + 20} L${30 + lean},${shY - 4} L${34 + lean},${shY - 12} Q${16 + lean},${shY - 4} ${-2 + lean},${shY - 12} Z`, shade(R.top, 0.06), { stroke: shade(R.top, -0.38), "stroke-width": 2, "stroke-linejoin": "round" }) +
      [0, 1, 2].map((i) => S.circ(26 + lean, shY + 30 + i * 22, 3, shade(R.top, -0.2))).join("");
    if (C.collar === "suit") u += S.path(`M${8 + lean},${shY - 6} L${22 + lean},${shY + 18} L${36 + lean},${shY - 6} Z`, "#f2efe8");
    if (C.tie || L.accessory === "tie") u += S.path(`M${22 + lean},${shY + 6} L${16 + lean},${shY + 60} L${22 + lean},${shY + 70} L${28 + lean},${shY + 60} Z`, col(L.tie_color, C.tieColor || "#8f2f2f"));
    if (C.front) u += C.front(c);
    // accessories on the body
    if (L.accessory === "scarf") u += S.path(`M${-14 + lean},${shY - 4} Q${14 + lean},${shY + 16} ${40 + lean},${shY - 4} L${30 + lean},${shY + 54} L${18 + lean},${shY + 50} L${20 + lean},${shY + 10} Z`, col(L.scarf_color, "#c9a24a"));
    if (L.accessory === "bag") u += S.path(`M${-hw + 20},${shY} L${hw - 4},${hipY - 10}`, "none", { stroke: "#5a3a29", "stroke-width": 6 }) + S.rect(hw - 26, hipY - 26, 40, 34, "#6d4631", { rx: 6 });
    if (L.accessory === "necklace") u += S.path(`M${4 + lean},${shY} Q${22 + lean},${shY + 34} ${40 + lean},${shY}`, "none", { stroke: "#d9aa45", "stroke-width": 4 }) + S.circ(22 + lean, shY + 26, 6, "#b8302a");
    if (L.accessory === "medals") u += [0, 1, 2].map((i) => S.circ(c.hw * 0.05 + i * 13, shY + 50, 6, "#d9aa45") + S.rect(c.hw * 0.05 + i * 13 - 4, shY + 34, 8, 12, ["#b8402e", "#2f6f9f", "#3f8f5a"][i])).join("");
    if (L.accessory === "bow_tie") u += S.path(`M${10 + lean},${shY + 2} L${22 + lean},${shY + 8} L${10 + lean},${shY + 14} Z M${34 + lean},${shY + 2} L${22 + lean},${shY + 8} L${34 + lean},${shY + 14} Z`, "#1d1d1f");
    if (L.accessory === "sword_belt") u += S.g(S.rect(-8, 0, 16, 110, "#3a2a20", { rx: 4 }) + S.rect(-16, -8, 32, 10, "#d9aa45", { rx: 3 }), { transform: `translate(${f(-hw + 10)},${f(hipY - 6)}) rotate(28)` });
    if (L.accessory === "stethoscope") u += S.path(`M${0 + lean},${shY} Q${-6},${shY + 60} ${20},${shY + 70} Q${44 + lean},${shY + 60} ${38 + lean},${shY}`, "none", { stroke: "#2b2b30", "stroke-width": 4 });
    // neck + head
    const neckTop = shY - 22;
    u = S.path(`M${lean - 2},${neckTop - 14} L${lean + 28},${neckTop - 14} L${lean + 30},${neckTop + 30} L${lean - 4},${neckTop + 30} Z`, shade(R.skin, -0.06), { stroke: shade(R.skin, -0.38), "stroke-width": 2 }) +
      S.path(`M${lean - 2},${neckTop - 6} Q${lean + 14},${neckTop + 10} ${lean + 28},${neckTop - 6} L${lean + 28},${neckTop - 14} L${lean - 2},${neckTop - 14} Z`, shade(R.skin, -0.22), { opacity: 0.7 }) + u;
    const hk = R.headK;
    const hx = 14 + lean, hy = shY - 58 * hk - 14;
    let tilt = arms.headTilt + Math.sin(T * 0.9 + a._seed) * 1.0 + (talking ? env * 3.2 * Math.sin(T * 3.1) : 0);
    if (a.action === "shake") tilt += Math.sin(T * 9) * 4;
    if (a.action === "nod") tilt += 6 * Math.max(0, Math.sin(T * 1.4 * 6.283));
    u += S.g(head(a, R, ctx, talking, env, tilt, arms.lookDown), { transform: `translate(${f(hx)},${f(hy)}) scale(${f(hk)})` });
    // item in the far hand (a shield sits in front of the body)
    if (a.hold2) u += FS.props.held(a.hold2, fa.h[0], fa.h[1], ctx, a, null, true);
    // near arm with its item
    const ns = [6 + lean, shY + 24];
    const na = ik(ns[0], ns[1], ns[0] + arms.near[0], ns[1] + arms.near[1] - arms.shrug, 86, 80);
    if (a.hold) u += FS.props.held(a.hold, na.h[0], na.h[1], ctx, a, fa.h);
    u += arm(ns, na, armT * 1.03, false);
    if (a.hold && FS.props.heldFront) u += FS.props.heldFront(a.hold, na.h[0], na.h[1], ctx, a);
    let ub = S.g(u, { transform: `translate(0,${f(hipY)}) scale(1,${f(breathe)}) translate(0,${f(-hipY)})` });
    if (a.action === "bow") ub = S.g(ub, { transform: `rotate(24 0 ${f(hipY)})` });
    if (pose === "float" && a.action === "fly") ub = S.g(ub, { transform: `rotate(18 0 ${f(hipY)})` });
    b += ub;

    function arm(sp, ik2, thick, far) {
      const sleeve = far ? shade(R.top, -0.18) : R.top;
      const skin = far ? shade(R.skin, -0.1) : R.skin;
      const hand = handC ? (far ? shade(handC, -0.1) : handC) : skin;
      const sl = C.sleeves;
      const [sx, sy] = sp, e = ik2.e, h = ik2.h;
      let s2 = "";
      const wrist = [h[0] - (h[0] - e[0]) * 0.04, h[1] - (h[1] - e[1]) * 0.04];
      const r = thick / 2;
      if (sl === "none" || C.skinTorso) s2 += FS.anat.limb([sx, sy], e, wrist, r * 0.82, r * 0.7, r * 0.56, skin, { shadeSide: -1, outline: shade(skin, -0.38) });
      else if (sl === "short") {
        s2 += FS.anat.limb([sx, sy], e, wrist, r * 0.8, r * 0.7, r * 0.56, skin, { shadeSide: -1, outline: shade(skin, -0.38) });
        const mid = [lerp(sx, e[0], 0.7), lerp(sy, e[1], 0.7)];
        s2 += S.path(FS.anat.capsule([sx, sy], mid, r * 1.02, r * 0.95), sleeve, { stroke: shade(sleeve, -0.38), "stroke-width": 2.2 });
      } else if (sl === "armor") { s2 += FS.anat.limb([sx, sy], e, wrist, r * 0.95, r * 0.8, r * 0.66, far ? "#9aa1a7" : "#b6bcc2", { outline: "#7c838a" }) + S.circ(e[0], e[1], thick * 0.42, "#cfd4d8", { stroke: "#7c838a", "stroke-width": 2 }); }
      else {
        s2 += FS.anat.limb([sx, sy], e, wrist, r, r * 0.86, r * (sl === "wide" ? 0.95 : 0.72), sleeve, { shadeSide: -1, folds: true, outline: shade(sleeve, -0.38), highlight: !far });
        if (sl === "wide") s2 += S.path(`M${f(lerp(e[0], h[0], 0.4))},${f(lerp(e[1], h[1], 0.4))} L${f(h[0] - 14)},${f(h[1] + 22)} L${f(h[0] + 16)},${f(h[1] + 12)} Z`, sleeve, { stroke: shade(sleeve, -0.38), "stroke-width": 2 });
      }
      if (C.costume_armbands || R.costumeName === "shendyt") s2 += S.circ(lerp(sx, e[0], 0.6), lerp(sy, e[1], 0.6), thick * 0.42, "#d9aa45", { opacity: 0.9 });
      const act = a.action || "idle";
      const hp = (!far && a.hold) || (far && a.hold2) ? "grip" : act === "point" && !far ? "point" : ["celebrate", "cheer", "attack", "block", "march"].includes(act) ? "fist" :
        ["wave", "hands_up", "cast", "shrug", "facepalm", "cry", "scared_hide", "pray", "clap"].includes(act) ? "open" : ["talk", "explain", "give", "present"].includes(act) && !far ? "offer" : "relaxed";
      const ang = Math.atan2(h[1] - e[1], h[0] - e[0]) * 180 / Math.PI;
      s2 += S.g(FS.anat.hand(hp, { size: thick / 31, skin: hand, glove: handC ? hand : null, side: -1, palmView: hp === "open" || hp === "offer", nails: !handC }),
        { transform: `translate(${f(h[0])},${f(h[1])}) rotate(${f(ang)})` });
      return s2;
    }

    // emotes above the head
    const E = EXPR[a.expression] || {};
    let emo = "";
    const em = a.emote || (E.sweat ? "sweat" : "");
    if (em) emo = pose === "lie" ? FS.props.emote(em, -hy - 190, hx - 140, ctx, a) : FS.props.emote(em, hx, hy - 50 * hk, ctx, a);
    // shadow on the floor, body, then emotes
    const sitLike = ["sit", "kneel", "sit_ground"].includes(pose);
    if (pose !== "ride" && !a._noShadow) s = S.ell(x + (sitLike ? 40 * k * fc : 6 * fc), G + 2, (sitLike ? 90 : 62) * k * (pose === "float" ? 0.7 : 1), 12 * k, "rgba(60,40,20,0.16)") + s;
    let body = S.g(b, { transform: `translate(${f(x)},${f(G + hop)}) scale(${f(fc * k)},${f(k)})` });
    if (pose === "lie") body = S.g(S.g(b, { transform: "translate(-190,-62) rotate(90 0 0)" }), { transform: `translate(${f(x)},${f(G)}) scale(${f(fc * k)},${f(k)})` });
    if (L.aura === "hologram") body = S.g(body, { opacity: f(0.72 + 0.12 * Math.sin(T * 13)) });
    s += body;
    if (emo) s += S.g(emo, { transform: `translate(${f(x)},${f(G + hop)}) scale(${f(fc * k)},${f(k)})` });
    return s;
  };
})();
