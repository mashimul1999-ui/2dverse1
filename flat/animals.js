/*
 * Animals and creatures: four-legged animals, birds, fish, snakes, dinosaurs and dragons - all flat vector,
 * all able to blink, walk, sit, talk (the mouth opens with the voice) and react.
 *
 * actor.look.species = cat | dog | horse | dragon | eagle | ...   (+ optional look.color / look.pattern_color)
 * A person with look.head = "fox" gets this animal's head on a human body (talking-animal stories).
 */
(function () {
  const { clamp, lerp, prog, shade, S, f } = FS.util;
  const AN = (FS.animals = {});

  // H = shoulder height, L = body length, r = body thickness (world units; people are ~430 tall)
  const K = {
    cat: { type: "quad", H: 110, L: 150, r: 34, c: "#d08a4a", belly: "#f2dcc0", ear: "pointy", snout: "short", tail: "cat", stripes: "#a8642e", voice: "tiny" },
    kitten: { type: "quad", H: 70, L: 90, r: 24, c: "#9a9a9e", belly: "#ececec", ear: "pointy", snout: "short", tail: "cat", voice: "tiny" },
    dog: { type: "quad", H: 170, L: 200, r: 44, c: "#c89a5a", belly: "#f0dcc0", ear: "floppy", snout: "dog", tail: "dog", voice: "none" },
    puppy: { type: "quad", H: 100, L: 120, r: 30, c: "#e0b070", belly: "#f6e6cc", ear: "floppy", snout: "dog", tail: "dog", voice: "tiny" },
    wolf: { type: "quad", H: 200, L: 230, r: 46, c: "#8a8a90", belly: "#d8d8dc", ear: "pointy", snout: "long_dog", tail: "bushy" },
    fox: { type: "quad", H: 130, L: 180, r: 34, c: "#d9622b", belly: "#f6efe4", ear: "pointy", snout: "long_dog", tail: "fox" },
    lion: { type: "quad", H: 280, L: 330, r: 70, c: "#d9a24a", belly: "#f0d49a", ear: "round", snout: "cat_big", tail: "tuft", mane: "#9a5a28", voice: "giant" },
    tiger: { type: "quad", H: 270, L: 340, r: 66, c: "#e08a2b", belly: "#f6efe4", ear: "round", snout: "cat_big", tail: "cat", stripes: "#2b2320" },
    leopard: { type: "quad", H: 230, L: 300, r: 56, c: "#e2b05a", belly: "#f6efe4", ear: "round", snout: "cat_big", tail: "cat", spots: "#4a3420" },
    bear: { type: "quad", H: 300, L: 330, r: 90, c: "#6d4631", belly: "#8a5a3c", ear: "round", snout: "bear", tail: "short", voice: "giant" },
    panda: { type: "quad", H: 240, L: 280, r: 82, c: "#f4f2ee", belly: "#f4f2ee", ear: "round_black", snout: "bear", tail: "short", panda: true },
    horse: { type: "quad", H: 430, L: 420, r: 80, c: "#8a5a3c", belly: "#8a5a3c", ear: "horse", snout: "horse", tail: "horse", mane: "#3a2a20", neck: 1, legK: 0.62 },
    zebra: { type: "quad", H: 400, L: 400, r: 76, c: "#f4f2ee", belly: "#f4f2ee", ear: "horse", snout: "horse", tail: "horse", mane: "#1d1d1f", neck: 1, legK: 0.62, stripes: "#1d1d1f" },
    unicorn: { type: "quad", H: 420, L: 410, r: 78, c: "#f6f2fb", belly: "#f6f2fb", ear: "horse", snout: "horse", tail: "horse", mane: "#c8a2ff", neck: 1, legK: 0.62, horn: "unicorn" },
    donkey: { type: "quad", H: 300, L: 300, r: 64, c: "#8a8a8e", belly: "#d6d6d6", ear: "long", snout: "horse", tail: "tuft", mane: "#4a4a4e", neck: 0.6, legK: 0.58 },
    cow: { type: "quad", H: 320, L: 400, r: 92, c: "#f4f2ee", belly: "#f4f2ee", ear: "side", snout: "cow", tail: "tuft", spots: "#2b2b2b", horn: "cow" },
    goat: { type: "quad", H: 200, L: 220, r: 50, c: "#e9e4da", belly: "#e9e4da", ear: "side", snout: "goat", tail: "short", horn: "goat", beard: true },
    sheep: { type: "quad", H: 190, L: 220, r: 64, c: "#f2efe8", belly: "#f2efe8", ear: "side", snout: "sheep", tail: "short", wool: true, face: "#3a3434" },
    pig: { type: "quad", H: 160, L: 230, r: 62, c: "#f0b0b0", belly: "#f6c8c8", ear: "pointy_soft", snout: "pig", tail: "pig" },
    deer: { type: "quad", H: 300, L: 300, r: 58, c: "#b9824a", belly: "#f2e2c8", ear: "pointy_soft", snout: "goat", tail: "short", horn: "antlers", neck: 0.8, legK: 0.62, spots: "#f2e2c8" },
    camel: { type: "quad", H: 420, L: 400, r: 74, c: "#d4a86a", belly: "#d4a86a", ear: "small", snout: "horse", tail: "tuft", hump: true, neck: 1.2, legK: 0.66 },
    elephant: { type: "quad", H: 420, L: 480, r: 140, c: "#9aa0a8", belly: "#9aa0a8", ear: "big", snout: "trunk", tail: "tuft", tusks: true, legK: 0.42, legW: 2.2, voice: "giant" },
    giraffe: { type: "quad", H: 460, L: 300, r: 66, c: "#e8b45a", belly: "#f2dca8", ear: "pointy_soft", snout: "horse", tail: "tuft", spots: "#8a5a28", neck: 2.6, legK: 0.64, horn: "ossicones" },
    rabbit: { type: "quad", H: 70, L: 100, r: 34, c: "#e9e2d8", belly: "#ffffff", ear: "long", snout: "short", tail: "puff", hop: true, voice: "tiny" },
    mouse: { type: "quad", H: 34, L: 60, r: 16, c: "#a8a8ae", belly: "#e2e2e6", ear: "mouse", snout: "mouse", tail: "thin", voice: "tiny" },
    monkey: { type: "quad", H: 150, L: 150, r: 42, c: "#7a5232", belly: "#e2c4a0", ear: "round", snout: "monkey", tail: "thin_long", face: "#e8c8a4" },
    crocodile: { type: "quad", H: 60, L: 420, r: 34, c: "#5a7a4a", belly: "#c8c49a", ear: "none", snout: "croc", tail: "croc", legK: 0.5, spikes: "#4a6a3a" },
    turtle: { type: "quad", H: 70, L: 160, r: 44, c: "#8aa86a", belly: "#c8c49a", ear: "none", snout: "turtle", tail: "short", shell: "#6a8a4a", voice: "none" },
    dragon: { type: "quad", H: 360, L: 460, r: 90, c: "#3f8f5a", belly: "#e2c25a", ear: "none", snout: "dragon", tail: "dragon", wings: "#2f6f4a", horn: "dragon", spikes: "#e2c25a", neck: 1.2, voice: "monster" },
    dinosaur: { type: "quad", H: 380, L: 520, r: 110, c: "#6a9a5a", belly: "#c8d49a", ear: "none", snout: "dino", tail: "dragon", neck: 3.2, legK: 0.5, legW: 1.8, voice: "giant" },
    trex: { type: "biped", H: 520, c: "#5f8a4f", belly: "#c8c49a", voice: "monster" },
    parrot: { type: "bird", s: 1, c: "#3faf5a", wing: "#2f7fcf", beak: "hook", tail: "long", crest: null, belly: "#e8d43a" },
    owl: { type: "bird", s: 1.3, c: "#8a6a45", wing: "#6d4f30", beak: "small", tail: "short", owl: true, belly: "#d8c4a0" },
    crow: { type: "bird", s: 1, c: "#2b2b30", wing: "#1d1d22", beak: "straight", tail: "mid" },
    eagle: { type: "bird", s: 1.8, c: "#6d4631", wing: "#5a3a29", beak: "hook", tail: "mid", head: "#f4f2ee", beakC: "#e8b23a" },
    chicken: { type: "bird", s: 1.2, c: "#f4f2ee", wing: "#e6e1d8", beak: "small", tail: "short", comb: "#d0402a" },
    rooster: { type: "bird", s: 1.4, c: "#b8542a", wing: "#7a3a1e", beak: "small", tail: "rooster", comb: "#d0402a" },
    duck: { type: "bird", s: 1.1, c: "#f4f2ee", wing: "#e6e1d8", beak: "duck", tail: "short", beakC: "#f2a43a" },
    pigeon: { type: "bird", s: 0.9, c: "#9aa0aa", wing: "#7a808a", beak: "straight", tail: "mid", head: "#6f7a8a" },
    penguin: { type: "penguin", s: 1, c: "#232326", belly: "#f6f6f2" },
    fish: { type: "fish", s: 1, c: "#f2a43a", fin: "#e0822a" },
    shark: { type: "fish", s: 3.2, c: "#7f95a8", fin: "#6a8090", belly: "#e8eef2", shark: true },
    whale: { type: "fish", s: 6, c: "#4f6f9f", fin: "#3f5f8f", belly: "#c8d8e8", whale: true },
    snake: { type: "snake", c: "#6a9a3a", pattern: "#4a7a2a" },
    butterfly: { type: "flyer", c: "#f2a43a", c2: "#3f6fbf" },
    bee: { type: "flyer", c: "#f2c230", c2: "#1d1d1f", bee: true }
  };
  AN.KINDS = Object.keys(K);
  AN.info = (kind) => K[kind];
  AN.is = (a) => !!(a && a.look && K[a.look.species]);

  const spec = (a) => {
    const base = K[a.look.species] || K.cat;
    const p = Object.assign({}, base);
    if (a.look.color) p.c = FS.rig.COLORS[a.look.color] || a.look.color;
    if (a.look.pattern_color) p.stripes = p.stripes ? a.look.pattern_color : p.stripes, p.spots = p.spots ? a.look.pattern_color : p.spots;
    p.k = (a.scale || 1) * (a.look.size || 1) * ({ baby: 0.6, young: 0.8 }[a.look.age_group] || 1);
    return p;
  };

  // ------------------------------------------------------------------ heads (shared by animals and animal-headed people)
  // Head space: centre (0,0), radius ~50, looking to +x. o = {open 0..1, blink 0..1, E expression}
  function animalHead(kind, p, o, T) {
    const c = p.c, d = shade(c, -0.18), belly = p.belly || shade(c, 0.4);
    const E = o.E || {}, open = o.open || 0;
    let s = "", back = "";
    const eyeY = -10;
    // ears / horns / mane behind
    if (p.mane && p.snout !== "horse") back += S.circ(-6, 4, 82, p.mane) + [0, 1, 2, 3, 4, 5, 6, 7].map((i) => { const ang = i * 0.8; return S.circ(Math.cos(ang) * 74 - 6, Math.sin(ang) * 74 + 4, 24, shade(p.mane, -0.08)); }).join("");
    const ear = p.ear;
    if (ear === "pointy" || ear === "pointy_soft") back += S.path("M-34,-30 L-26,-82 L-4,-42 Z", d) + S.path("M0,-44 L16,-88 L26,-40 Z", c) + S.path("M6,-48 L15,-76 L20,-46 Z", "#e8a8a0");
    if (ear === "round" || ear === "round_black") back += S.circ(-30, -38, 18, ear === "round_black" ? "#1d1d1f" : d) + S.circ(16, -44, 18, ear === "round_black" ? "#1d1d1f" : c);
    if (ear === "floppy") back += S.path("M-30,-30 Q-56,-10 -46,40 Q-30,30 -18,-24 Z", d);
    if (ear === "long") back += S.path("M-20,-36 Q-36,-140 -8,-140 Q8,-100 0,-40 Z", c) + S.path("M-14,-48 Q-24,-124 -10,-128 Q-2,-96 -4,-48 Z", "#f0b8b8") + S.path("M4,-40 Q4,-130 30,-126 Q36,-80 16,-38 Z", d);
    if (ear === "mouse") back += S.circ(-24, -40, 28, d) + S.circ(-24, -40, 17, "#f0b8b8") + S.circ(14, -48, 28, c) + S.circ(14, -48, 17, "#f0b8b8");
    if (ear === "horse") back += S.path("M-24,-40 L-18,-82 L-4,-44 Z", d);
    if (ear === "side") back += S.ell(-40, -22, 22, 10, d, { transform: "rotate(-20 -40 -22)" });
    if (ear === "small") back += S.ell(-30, -40, 8, 12, d);
    if (ear === "big") back += S.path("M-20,-50 Q-110,-70 -100,20 Q-80,70 -20,40 Z", d) + S.path("M-30,-36 Q-90,-50 -84,14 Q-70,48 -30,30 Z", shade(c, -0.05));
    if (p.horn === "cow") back += S.path("M-20,-44 Q-40,-80 -10,-86 Q-20,-70 -6,-48 Z", "#efe6d0");
    if (p.horn === "goat") back += S.path("M-6,-44 Q-40,-100 -70,-60 Q-40,-80 -20,-40 Z", "#9a8a6a");
    if (p.horn === "antlers") back += S.path("M-10,-46 L-20,-110 M-16,-80 L-46,-100 M-20,-110 L-40,-130 M-20,-110 L4,-136", "none", { stroke: "#8a6a45", "stroke-width": 8, "stroke-linecap": "round" });
    if (p.horn === "ossicones") back += S.line(-10, -40, -14, -80, d, 8) + S.circ(-14, -82, 8, "#5a3a20");
    if (p.horn === "dragon") back += S.path("M-20,-40 Q-60,-90 -80,-90 Q-50,-70 -36,-34 Z", "#efe6d0") + S.path("M0,-46 Q-20,-100 -44,-108 Q-20,-80 -14,-42 Z", "#efe6d0");
    if (p.owl) back += S.path("M-40,-36 L-44,-70 L-20,-46 Z M30,-40 L40,-72 L14,-48 Z", d);
    // head shape + snout
    const sn = p.snout;
    if (sn === "horse") {
      s += S.path("M-40,-30 Q-40,-56 0,-52 Q40,-46 96,4 Q110,26 92,40 Q70,50 20,40 Q-36,34 -40,-30 Z", c) + S.ell(96, 18, 6, 4, "#1d1d1f");
      if (p.mane) s += S.path("M-42,-40 Q-30,-70 10,-50 Q-20,-46 -30,-20 Z", p.mane);
      if (p.horn === "unicorn") s += S.path("M10,-48 L44,-118 L26,-44 Z", "#f2d36b") + S.path("M18,-60 L36,-66 M22,-76 L38,-84", "none", { stroke: "#d8b040", "stroke-width": 3 });
    } else if (sn === "trunk") {
      s += S.circ(0, 0, 56, c) + S.path(`M40,10 Q90,30 80,${80 + Math.sin(T * 2) * 10} Q76,110 60,${120 + Math.sin(T * 2) * 14}`, "none", { stroke: c, "stroke-width": 26, "stroke-linecap": "round" });
      if (p.tusks) s += S.path("M34,30 Q60,60 86,50", "none", { stroke: "#f6f2e6", "stroke-width": 9, "stroke-linecap": "round" });
    } else if (sn === "croc" || sn === "dino" || sn === "dragon") {
      const jaw = open * 26;
      s += S.path("M-40,-28 Q0,-44 110,-10 Q118,0 110,6 L10,10 Q-40,20 -40,-28 Z", c);
      s += S.path(`M0,10 L108,${8 + jaw * 0.2} Q110,${16 + jaw} 96,${20 + jaw} L-20,30 Z`, shade(c, -0.08));
      if (open > 0.15) s += S.path(`M10,10 L104,8 L96,${18 + jaw} L0,24 Z`, "#7a2a2a");
      s += [20, 44, 68, 92].map((x) => S.path(`M${x},8 l5,10 l5,-10 Z`, "#f6f2e6")).join("");
      s += S.circ(100, -12, 4, "#1d1d1f");
    } else {
      s += S.circ(0, 0, 50, c);
      if (p.panda) s += S.ell(26, eyeY, 16, 13, "#1d1d1f", { transform: `rotate(-20 26 ${eyeY})` });
      if (p.face) s += S.ell(20, 8, 32, 30, p.face);
      const muzzle = { short: [36, 14, 18, 14], dog: [48, 16, 24, 18], long_dog: [56, 16, 30, 14], cat_big: [42, 16, 24, 18], bear: [44, 16, 26, 20],
                       pig: [50, 10, 16, 18], mouse: [46, 10, 18, 12], monkey: [36, 18, 22, 18], cow: [50, 18, 28, 24], goat: [50, 16, 26, 16],
                       sheep: [46, 14, 22, 16], turtle: [44, 10, 18, 14] }[sn] || [40, 14, 20, 14];
      s += S.ell(muzzle[0], muzzle[1], muzzle[2], muzzle[3], sn === "pig" ? "#f6c8c8" : sn === "cow" ? "#f0c0b8" : belly);
      const nx = muzzle[0] + muzzle[2] * 0.75, ny = muzzle[1] - muzzle[3] * 0.4;
      if (sn === "pig") s += S.ell(nx, ny + 4, 8, 12, "#e89a9a") + S.circ(nx, ny, 2.5, "#8a3a3a") + S.circ(nx, ny + 8, 2.5, "#8a3a3a");
      else s += S.ell(nx, ny, 7, 5, "#2b1d1d");
      const my = muzzle[1] + muzzle[3] * 0.5;
      if (open > 0.06) s += S.ell(muzzle[0] + 6, my, 10, 3 + open * 12, "#5a2020");
      else s += S.path(`M${muzzle[0] - 6},${my - 2} q8,${6 + (E.smile || 0) * 4} 16,0`, "none", { stroke: "#3a2020", "stroke-width": 3 });
      if (["short", "cat_big"].includes(sn)) s += S.path(`M${nx},${ny + 4} l34,-6 M${nx},${ny + 6} l36,4`, "none", { stroke: "#f6f2e6", "stroke-width": 1.6, opacity: 0.8 });
      if (p.beard) s += S.path(`M${muzzle[0]},${my + 6} l6,24 l8,-22`, d);
      if (p.wool) s += [[-30, -40], [-6, -50], [20, -46], [-40, -14]].map(([x, y]) => S.circ(x, y, 18, "#f6f2ec")).join("");
      if (p.mane && sn === "cat_big") s += "";
    }
    if (p.stripes && sn !== "horse") s += S.path("M-20,-46 l6,18 M-2,-50 l2,16 M-36,-24 l12,8", "none", { stroke: p.stripes, "stroke-width": 5, "stroke-linecap": "round" });
    // eye
    if (!["croc", "dino", "dragon"].includes(sn)) {
      const ex = sn === "horse" ? 30 : 22, ey = sn === "horse" ? -18 : eyeY;
      const bl = o.blink, big = p.owl ? 1.7 : 1;
      if ((E.arcEyes) || bl < 0.2 || E.closed) s += S.path(`M${ex - 8},${ey} q8,${E.arcEyes ? -7 : 6} 16,0`, "none", { stroke: "#1d1d1f", "stroke-width": 3.4, "stroke-linecap": "round" });
      else {
        if (p.owl) s += S.circ(ex, ey, 18, "#f2d36b");
        s += S.ell(ex, ey, 9 * big, 10 * big * bl * (E.eye || 1), "#fbf8f2") + S.circ(ex + 2.5, ey + (o.lookDown || 0) * 3, 5.2 * big * (E.pupil || 1), "#1d1615") + S.circ(ex + 4, ey - 2, 1.5, "#fff");
      }
      if (E.brow) s += S.g(S.line(ex - 10, ey - 16 - E.brow[1], ex + 10, ey - 16 - E.brow[1], shade(c, -0.45), 4), { transform: `rotate(${f(-E.brow[0])} ${f(ex + 10)} ${f(ey - 16)})` });
    }
    return back + s;
  }

  AN.head = function (kind, a, ctx, o) {
    const p = Object.assign({}, K[kind] || K.cat);
    if (a.look && a.look.head_color) p.c = FS.rig.COLORS[a.look.head_color] || a.look.head_color;
    return S.g(animalHead(kind, p, o, ctx.T), { transform: "scale(1.05)" });
  };

  const EXPRS = { happy: { smile: 0.8 }, smile: { smile: 0.6 }, laugh: { smile: 1, arcEyes: true }, sad: { smile: -0.6, brow: [16, 0] },
                  angry: { smile: -0.5, brow: [-20, -2] }, surprised: { eye: 1.25 }, shocked: { eye: 1.35 }, scared: { eye: 1.3, brow: [18, 6] },
                  sleeping: { closed: true }, worried: { brow: [14, 4] }, thinking: {}, neutral: {} };

  function mouthOpen(a, ctx) {
    if (!a.talk) return a.action === "roar" || a.action === "attack" ? 0.6 + 0.3 * Math.sin(ctx.T * 8) : 0;
    const m = ctx.spec.mouth || [];
    return m.length ? (m[Math.min(m.length - 1, ctx.frame)] || 0) : Math.max(0, Math.sin(ctx.T * 12) * 0.6);
  }
  function blinkAt(a, T) {
    const per = 3.3 + (a._seed % 13) / 10, bt = (T + (a._seed % 19) / 7) % per;
    return bt < 0.13 ? 1 - Math.sin((bt / 0.13) * Math.PI) : 1;
  }

  // ------------------------------------------------------------------ four-legged animals
  function quad(a, ctx, p) {
    const T = ctx.T, t = ctx.t;
    const walking = a.pose === "walk" || ["walk", "run"].includes(a.action) || (a._moving);
    const sit = a.pose === "sit", lie = a.pose === "lie" || a.action === "sleep";
    const legLen = p.H * (p.legK || 0.5), r = p.r, Lh = p.L / 2;
    let by = -(legLen + r * 0.75);
    if (lie) by = -r * 0.9;
    if (p.hop && walking) by -= Math.abs(Math.sin(T * 6)) * 20;
    const sp = a.action === "run" ? 2.4 : 1.4, ph = T * sp * 6.283;
    const legW = Math.max(10, r * 0.42 * (p.legW || 1));
    const c = p.c, d = shade(c, -0.18);
    let s = "";
    // tail
    const wag = Math.sin(T * (a.action === "happy" || a.expression === "happy" ? 9 : 2.2)) * 14;
    const tx = -Lh + 6, ty = by - r * 0.3;
    const tails = {
      cat: `M${tx},${ty} Q${tx - 60},${ty - 10 + wag} ${tx - 50},${ty - 90 + wag}`, dog: `M${tx},${ty} Q${tx - 40},${ty - 30 + wag} ${tx - 50},${ty - 70 + wag}`,
      bushy: `M${tx},${ty} Q${tx - 70},${ty + 20 + wag} ${tx - 90},${ty - 20 + wag}`, fox: `M${tx},${ty} Q${tx - 80},${ty + 30 + wag} ${tx - 110},${ty - 10 + wag}`,
      tuft: `M${tx},${ty} Q${tx - 40},${ty + 40 + wag} ${tx - 50},${ty + 90}`, horse: `M${tx},${ty} Q${tx - 50},${ty + 30 + wag * 0.5} ${tx - 40},${ty + 150}`,
      short: `M${tx},${ty} l-18,${-6 + wag * 0.3}`, pig: `M${tx},${ty} q-20,-10 -14,-24 q8,0 4,10`, thin: `M${tx},${ty} Q${tx - 50},${ty + 30} ${tx - 70},${ty - 10 + wag}`,
      thin_long: `M${tx},${ty} Q${tx - 90},${ty + 40} ${tx - 80},${ty - 80 + wag}`, croc: `M${tx},${ty + 10} Q${tx - 120},${ty + 20 + wag * 0.3} ${tx - 200},${-10}`,
      dragon: `M${tx},${ty} Q${tx - 140},${ty + 40 + wag * 0.4} ${tx - 220},${ty - 40 + wag}`, puff: ""
    };
    const tw = { bushy: r * 0.7, fox: r * 0.8, horse: r * 0.4, croc: r * 1.1, dragon: r * 0.55, pig: 4, thin: 4, thin_long: 6 }[p.tail] || r * 0.28;
    if (tails[p.tail]) s += S.path(tails[p.tail], "none", { stroke: p.tail === "horse" ? (p.mane || d) : c, "stroke-width": tw, "stroke-linecap": "round" });
    if (p.tail === "fox") s += S.circ(tx - 110, ty - 10 + wag, r * 0.38, "#f6efe4");
    if (p.tail === "tuft") s += S.circ(tx - 50, ty + 92, 10, p.mane || d);
    if (p.tail === "puff") s += S.circ(tx - 6, ty - 6, 16, "#ffffff");
    if (p.tail === "dragon") s += S.path(`M${tx - 220},${ty - 40 + wag} l-30,-20 l10,36 Z`, p.spikes || d);
    // wings (behind)
    if (p.wings) {
      const fl = Math.sin(T * (a.pose === "fly" ? 7 : 1.5)) * (a.pose === "fly" ? 60 : 10);
      s += S.path(`M${-Lh * 0.2},${by - r * 0.6} L${-Lh * 0.6},${by - r * 3.2 - fl} L${Lh * 0.1},${by - r * 2.6 - fl} L${Lh * 0.3},${by - r * 0.7} Z`, p.wings) +
        S.path(`M${-Lh * 0.6},${by - r * 3.2 - fl} L${-Lh * 0.4},${by - r * 0.8} M${-Lh * 0.2},${by - r * 3 - fl} L${-Lh * 0.05},${by - r * 0.8}`, "none", { stroke: shade(p.wings, -0.2), "stroke-width": 5 });
    }
    // legs (far first)
    const legs = [[Lh * 0.62, 0], [-Lh * 0.62, Math.PI], [Lh * 0.5, Math.PI], [-Lh * 0.5, 0]];
    legs.forEach(([lx, off], i) => {
      if (lie) return;
      const far = i < 2;
      let sw = walking ? Math.sin(ph + off) * legLen * 0.32 : 0;
      let top = [lx, by + r * 0.3], bot = [lx + sw, 0];
      if (sit && lx < 0) { top = [lx + 10, by + r * 0.6]; bot = [lx + 40, 0]; }
      s += S.line(top[0], top[1], bot[0], bot[1] - legW * 0.2, far ? d : c, legW);
      s += S.ell(bot[0] + legW * 0.25, -legW * 0.25, legW * 0.6, legW * 0.35, far ? shade(d, -0.15) : shade(c, -0.1));
    });
    // body
    const tilt = sit ? -24 : 0;
    let body = S.ell(0, by, Lh, r, c) + S.ell(Lh * 0.1, by + r * 0.45, Lh * 0.7, r * 0.45, p.belly || c, { opacity: 0.85 });
    if (p.hump) body += S.ell(-Lh * 0.1, by - r * 0.9, Lh * 0.35, r * 0.7, c);
    if (p.shell) body = S.path(`M${-Lh},${by + r * 0.5} Q${-Lh},${by - r * 1.6} 0,${by - r * 1.6} Q${Lh},${by - r * 1.6} ${Lh},${by + r * 0.5} Z`, p.shell) +
      [-0.5, 0, 0.5].map((q) => S.circ(q * Lh, by - r * 0.6, r * 0.4, "none", { stroke: shade(p.shell, -0.25), "stroke-width": 4 })).join("");
    if (p.stripes) for (let i = -3; i <= 3; i++) body += S.path(`M${i * Lh * 0.22},${by - r} q${10},${r * 0.6} ${-4},${r * 1.1}`, "none", { stroke: p.stripes, "stroke-width": r * 0.14, "stroke-linecap": "round", opacity: 0.85 });
    if (p.spots) [[-0.5, -0.3], [0.1, -0.5], [0.4, 0.1], [-0.2, 0.2], [0.7, -0.4], [-0.75, 0]].forEach(([q, w]) => { body += S.ell(q * Lh, by + w * r, r * 0.22, r * 0.17, p.spots); });
    if (p.wool) for (let i = -3; i <= 3; i++) body += S.circ(i * Lh * 0.26, by - r * 0.7, r * 0.42, "#f6f2ec") + S.circ(i * Lh * 0.26 + 10, by + r * 0.1, r * 0.4, "#efebe2");
    if (p.spikes) for (let i = -3; i <= 3; i++) body += S.path(`M${i * Lh * 0.25 - 14},${by - r * 0.92} l14,-${r * 0.5} l14,${r * 0.5} Z`, p.spikes);
    if (p.mane && p.snout === "horse") body += S.path(`M${Lh * 0.5},${by - r * 0.9} Q${Lh * 0.7},${by - r * 1.6} ${Lh * 0.95},${by - r * 2.2}`, "none", { stroke: p.mane, "stroke-width": r * 0.4, "stroke-linecap": "round" });
    if (a._saddle) body += S.path(`M${-Lh * 0.15},${by - r * 0.9} Q0,${by - r * 1.15} ${Lh * 0.25},${by - r * 0.9} L${Lh * 0.2},${by - r * 0.3} L${-Lh * 0.1},${by - r * 0.3} Z`, "#7a2e2e");
    s += S.g(body, { transform: `rotate(${tilt} ${-Lh} ${by + r})` });
    // neck + head
    const nk = p.neck || 0;
    const hr = Math.max(16, r * (p.snout === "trunk" ? 0.75 : 0.78));
    let hx = Lh * 0.86 + nk * r * 0.4, hy = by - r * 0.55 - nk * r * 0.9;
    if (sit) { hx -= Lh * 0.15; hy -= r * 0.8; }
    if (lie) hy = by - r * 0.4;
    if (a.action === "eat" || a.action === "graze") { hy = -hr * 0.8; hx += r * 0.3; }
    if (nk) s += S.path(`M${Lh * 0.45},${by - r * 0.2} L${hx - hr * 0.3},${hy}`, "none", { stroke: c, "stroke-width": r * 0.95, "stroke-linecap": "round" });
    if (p.spots && nk > 1) s += [0.3, 0.6].map((q) => S.ell(lerp(Lh * 0.45, hx, q), lerp(by, hy, q), 10, 8, p.spots)).join("");
    const E = Object.assign({}, EXPRS[a.expression] || {});
    const head = animalHead(a.look.species, p, { open: mouthOpen(a, ctx), blink: blinkAt(a, T), E }, T);
    const bob = walking ? Math.sin(ph * 2) * 4 : Math.sin(T * 1.3 + a._seed) * 2;
    s += S.g(head, { transform: `translate(${f(hx)},${f(hy + bob)}) scale(${f(hr / 50)})` });
    // fire breath for dragons
    if (a.look.species === "dragon" && (a.action === "attack" || a.action === "fire")) {
      const fk = 0.6 + 0.4 * Math.sin(T * 14);
      s += S.path(`M${hx + hr * 2},${hy} Q${hx + hr * 6},${hy - 40 * fk} ${hx + hr * 9},${hy + 10} Q${hx + hr * 6},${hy + 50 * fk} ${hx + hr * 2},${hy + 10} Z`, "#ff8a3a", { opacity: 0.85 }) +
        S.path(`M${hx + hr * 2},${hy + 4} Q${hx + hr * 5},${hy - 16} ${hx + hr * 6.5},${hy + 6} Q${hx + hr * 5},${hy + 26} ${hx + hr * 2},${hy + 8} Z`, "#ffe08a");
    }
    a._headLocal = [hx, hy - hr];
    a._saddleY = -by + r * 0.9;
    return s;
  }

  // ------------------------------------------------------------------ birds
  function bird(a, ctx, p) {
    const T = ctx.T, k = p.s;
    const fly = a.pose === "fly" || a.pose === "float";
    const flap = fly ? Math.sin(T * 10) : 0;
    const by = fly ? -260 + Math.sin(T * 2) * 20 : -80 * k;
    let s = "";
    if (!fly) s += S.line(-6 * k, by + 30 * k, -10 * k, -2, "#e0a040", 4) + S.line(10 * k, by + 30 * k, 12 * k, -2, "#e0a040", 4) + S.path(`M${-22 * k},-2 l30,0 M${0},-2 l30,0`, "none", { stroke: "#e0a040", "stroke-width": 4 });
    const tails = { long: `M${-30 * k},${by} L${-110 * k},${by + 40 * k} L${-90 * k},${by + 56 * k} Z`, short: `M${-30 * k},${by} L${-60 * k},${by - 10 * k} L${-56 * k},${by + 16 * k} Z`,
                    mid: `M${-30 * k},${by} L${-80 * k},${by + 10 * k} L${-72 * k},${by + 30 * k} Z`,
                    rooster: `M${-30 * k},${by - 10 * k} Q${-100 * k},${by - 90 * k} ${-80 * k},${by + 20 * k} Q${-60 * k},${by - 50 * k} ${-30 * k},${by + 10 * k} Z` };
    s += S.path(tails[p.tail] || tails.mid, p.wing);
    s += S.ell(0, by, 42 * k, 32 * k, p.c) + (p.belly ? S.ell(10 * k, by + 10 * k, 26 * k, 20 * k, p.belly) : "");
    const hc = p.head || p.c;
    const hx = 34 * k, hy = by - 30 * k;
    if (p.comb) s += S.path(`M${hx - 10 * k},${hy - 22 * k} q6,-18 12,-4 q6,-16 12,0 q6,-12 8,6 Z`, p.comb) + S.ell(hx + 22 * k, hy + 22 * k, 6 * k, 10 * k, p.comb);
    s += S.circ(hx, hy, (p.owl ? 34 : 24) * k, hc);
    const bc = p.beakC || "#e8a83a";
    const open = mouthOpen(a, ctx);
    const beaks = { hook: `M${hx + 20 * k},${hy - 6 * k} Q${hx + 46 * k},${hy - 4 * k} ${hx + 34 * k},${hy + 16 * k} L${hx + 20 * k},${hy + 6 * k} Z`,
                    small: `M${hx + 20 * k},${hy - 4 * k} L${hx + 38 * k},${hy + 2 * k} L${hx + 20 * k},${hy + 8 * k} Z`,
                    straight: `M${hx + 20 * k},${hy - 4 * k} L${hx + 50 * k},${hy + 2 * k} L${hx + 20 * k},${hy + 6 * k} Z`,
                    duck: `M${hx + 18 * k},${hy - 2 * k} Q${hx + 54 * k},${hy - 2 * k} ${hx + 54 * k},${hy + 8 * k} Q${hx + 40 * k},${hy + 14 * k} ${hx + 18 * k},${hy + 10 * k} Z` };
    s += S.g(S.path(beaks[p.beak] || beaks.small, bc), { transform: `rotate(${f(-open * 14)} ${f(hx + 20 * k)} ${f(hy)})` });
    if (open > 0.1) s += S.g(S.path(beaks[p.beak] || beaks.small, shade(bc, -0.15)), { transform: `rotate(${f(open * 16)} ${f(hx + 20 * k)} ${f(hy + 4)})` });
    const bl = blinkAt(a, T);
    const er = p.owl ? 13 : 6;
    if (p.owl) s += S.circ(hx + 4 * k, hy - 4 * k, 16 * k, "#f2d36b");
    s += S.ell(hx + 6 * k, hy - 4 * k, er * k * 0.9, er * k * bl, "#fbf8f2") + S.circ(hx + 8 * k, hy - 4 * k, er * 0.55 * k, "#1d1615");
    if (p.owl) s += S.path(`M${hx - 30 * k},${hy - 26 * k} L${hx - 34 * k},${hy - 52 * k} L${hx - 14 * k},${hy - 32 * k} Z`, p.wing);
    const wingRot = fly ? -50 * flap : -6;
    s += S.g(S.ell(-8 * k, by - 6 * k, 34 * k, 18 * k, p.wing), { transform: `rotate(${f(wingRot)} ${f(10 * k)} ${f(by - 10 * k)})` });
    a._headLocal = [hx, hy - 30 * k];
    return s;
  }

  function penguin(a, ctx, p) {
    const T = ctx.T, waddle = (a.pose === "walk" || a.action === "walk") ? Math.sin(T * 8) * 6 : 0;
    let s = S.ell(-14, -6, 18, 8, "#e8a83a") + S.ell(16, -6, 18, 8, "#e8a83a");
    s += S.ell(0, -110, 62, 108, p.c) + S.ell(12, -96, 44, 86, p.belly);
    s += S.circ(10, -200, 46, p.c) + S.ell(22, -190, 28, 30, p.belly);
    const open = mouthOpen(a, ctx);
    s += S.path(`M44,-196 L76,${-188 + open * 4} L44,-180 Z`, "#e8a83a");
    s += S.ell(30, -206, 7, 8 * blinkAt(a, T), "#1d1615");
    s += S.ell(-40, -110, 18, 56, p.c, { transform: `rotate(${f(14 + waddle)} -40 -150)` });
    a._headLocal = [10, -250];
    return S.g(s, { transform: `rotate(${f(waddle * 0.5)} 0 0)` });
  }

  function fish(a, ctx, p) {
    const T = ctx.T, k = p.s, sw = Math.sin(T * 6) * 12;
    const y = -160 + Math.sin(T * 1.2 + a._seed) * 14;
    let s = S.path(`M${-50 * k},${y} L${-90 * k},${y - 30 * k + sw} L${-86 * k},${y + 30 * k + sw} Z`, p.fin);
    if (p.whale) s = S.path(`M${-60 * k},${y} L${-100 * k},${y - 26 * k} L${-90 * k},${y} L${-100 * k},${y + 26 * k} Z`, p.fin);
    s += S.ell(0, y, 60 * k, (p.whale ? 28 : 30) * k, p.c);
    if (p.belly) s += S.ell(6 * k, y + 12 * k, 46 * k, 14 * k, p.belly);
    if (p.shark) s += S.path(`M${-6 * k},${y - 26 * k} L${10 * k},${y - 62 * k} L${24 * k},${y - 26 * k} Z`, p.fin) +
      [0, 1, 2].map((i) => S.line(18 * k + i * 6 * k, y - 4 * k, 16 * k + i * 6 * k, y + 8 * k, shade(p.c, -0.25), 2)).join("");
    s += S.circ(38 * k, y - 6 * k, 5 * k, "#fbf8f2") + S.circ(39 * k, y - 6 * k, 2.6 * k, "#1d1615");
    const open = mouthOpen(a, ctx);
    s += S.ell(56 * k, y + 6 * k, 5 * k, (1 + open * 4) * k, "#5a2020");
    a._headLocal = [40 * k, y - 40 * k];
    return s;
  }

  function snake(a, ctx, p) {
    const T = ctx.T;
    let d = "M-160,-12";
    for (let i = 1; i <= 8; i++) d += ` Q${-160 + i * 30 - 15},${-12 + (i % 2 ? -20 : 20) * Math.sin(T * 3 + i * 0.3)} ${-160 + i * 30},-12`;
    let s = S.path(d, "none", { stroke: p.c, "stroke-width": 22, "stroke-linecap": "round" });
    s += S.path(d, "none", { stroke: p.pattern, "stroke-width": 6, "stroke-dasharray": "10 14" });
    const hy = -40 + Math.sin(T * 2) * 6;
    s += S.path(`M70,-12 Q80,${hy} 96,${hy}`, "none", { stroke: p.c, "stroke-width": 22, "stroke-linecap": "round" }) + S.ell(110, hy, 22, 14, p.c);
    s += S.circ(116, hy - 6, 4, "#1d1615");
    if (Math.sin(T * 5) > 0.3 || a.talk) s += S.path(`M130,${hy + 4} l20,0 l6,-5 M150,${hy + 4} l6,5`, "none", { stroke: "#d0402a", "stroke-width": 3 });
    a._headLocal = [110, hy - 20];
    return s;
  }

  function flyer(a, ctx, p) {
    const T = ctx.T, fl = Math.abs(Math.sin(T * 14));
    const y = -220 + Math.sin(T * 2 + a._seed) * 30;
    let s = "";
    if (p.bee) s += S.ell(0, y, 22, 15, p.c) + S.line(-6, y - 14, -6, y + 14, p.c2, 5) + S.line(6, y - 14, 6, y + 14, p.c2, 5) + S.ell(-4, y - 18, 14, 10 * fl + 2, "#e8f4ff", { opacity: 0.8 });
    else s += S.ell(-12, y - 10, 26, 20 * fl + 4, p.c) + S.ell(-6, y + 12, 18, 14 * fl + 3, p.c2) + S.line(-20, y, 20, y, "#2b2b2b", 5);
    a._headLocal = [20, y - 20];
    return s;
  }

  function trex(a, ctx, p) {
    const T = ctx.T, walking = a.pose === "walk" || a.action === "walk";
    const ph = T * 1.4 * 6.283, sw = walking ? Math.sin(ph) * 40 : 0;
    let s = S.path(`M-60,-260 Q-220,-240 -330,-180 Q-200,-200 -60,-210 Z`, p.c);
    s += S.line(-20, -220, -30 - sw, -10, shade(p.c, -0.15), 50) + S.ell(-20 - sw, -10, 40, 14, shade(p.c, -0.3));
    s += S.ell(0, -270, 120, 80, p.c, { transform: "rotate(-20 0 -270)" }) + S.ell(20, -250, 80, 40, p.belly, { transform: "rotate(-20 20 -250)" });
    s += S.line(30, -220, 20 + sw, -10, p.c, 54) + S.ell(30 + sw, -10, 42, 14, shade(p.c, -0.2));
    s += S.path("M40,-320 Q100,-360 130,-410", "none", { stroke: p.c, "stroke-width": 90, "stroke-linecap": "round" });
    s += S.path("M70,-290 l40,30 l-10,10 M74,-270 l30,24", "none", { stroke: p.c, "stroke-width": 12, "stroke-linecap": "round" });
    const E = Object.assign({}, EXPRS[a.expression] || {});
    s += S.g(animalHead("dino", Object.assign({}, p, { snout: "dino" }), { open: mouthOpen(a, ctx), blink: blinkAt(a, T), E }, T), { transform: "translate(110,-400) scale(1.25)" });
    a._headLocal = [140, -450];
    return s;
  }

  AN.draw = function (a, ctx) {
    const p = spec(a);
    const t = ctx.t, D = ctx.spec.duration;
    let x = a._x;
    a._moving = false;
    if (a._x2 != null) { const k2 = prog(t, a.walk_start || 0, a.walk_dur || Math.max(0.6, D * 0.8), "io"); x = lerp(a._x, a._x2, k2); a._moving = k2 > 0 && k2 < 1; }
    a._xNow = x;
    const fn = { quad, bird, penguin, fish, snake, flyer, biped: trex }[p.type] || quad;
    const body = fn(a, ctx, p);
    const k = p.k * (p.type === "quad" || p.type === "biped" ? 1 : 1);
    const fc = a._facing;
    const shadowW = (p.L || 120) * 0.55 * k;
    const sh = ["fish", "flyer"].includes(p.type) || a.pose === "fly" ? "" : S.ell(x, FS.GROUND + 2, shadowW, 12 * k, "rgba(60,40,20,0.16)");
    let out = sh + S.g(body, { transform: `translate(${f(x)},${f(FS.GROUND)}) scale(${f(fc * k)},${f(k)})` });
    const hl = a._headLocal || [0, -100];
    if (a.emote) out += S.g(FS.props.emote(a.emote, hl[0], hl[1] - 20, ctx, a), { transform: `translate(${f(x)},${f(FS.GROUND)}) scale(${f(fc * k)},${f(k)})` });
    a._saddleWorld = FS.GROUND - (a._saddleY || 300) * k;
    return out;
  };

  AN.headY = function (a) {
    const p = spec(a);
    if (p.type === "quad") return FS.GROUND - (p.H * (p.legK || 0.5) + p.r * 1.4 + (p.neck || 0) * p.r * 0.9) * p.k;
    if (p.type === "biped") return FS.GROUND - 420 * p.k;
    if (p.type === "bird") return FS.GROUND - 120 * p.s * p.k;
    if (p.type === "penguin") return FS.GROUND - 220 * p.k;
    return FS.GROUND - 200 * p.k;
  };
  AN.saddle = function (a) {
    const p = spec(a);
    const legLen = p.H * (p.legK || 0.5);
    return (legLen + p.r * 0.75 + p.r * 0.9) * p.k;
  };
})();
