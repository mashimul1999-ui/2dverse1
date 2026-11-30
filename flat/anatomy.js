/*
 * Anatomy kit shared by every view of the people rig:
 *   FS.anat.limb(...)   tapered limbs with rounded joints (upper arm, forearm, thigh, shin)
 *   FS.anat.hand(...)   an articulated hand: palm + 4 fingers with 3 joints each + a 2-joint thumb.
 *                       Hand poses are just numbers (spread, curl per joint, thumb angle), so the engine can blend
 *                       smoothly from a relaxed hand to an open palm, a fist, a pointing finger or a grip.
 *   FS.anat.mouth(...)  lip-synced mouths for the 9 mouth shapes (A-H, X) with lips, teeth and tongue
 *   FS.anat.eye(...)    almond eyes with iris, pupil, highlights, upper lid / lashes and blinking
 * Hand space: the wrist is at (0,0) and the hand points to +x; the thumb side is -y (mirror with side = -1).
 */
(function () {
  const { clamp, lerp, shade, S, f } = FS.util;
  const A = (FS.anat = {});
  const D2R = Math.PI / 180;

  // ------------------------------------------------------------------ limbs
  /** a tapered capsule from p0 (radius r0) to p1 (radius r1) */
  A.capsule = function (p0, p1, r0, r1) {
    let dx = p1[0] - p0[0], dy = p1[1] - p0[1];
    const L = Math.hypot(dx, dy) || 1e-3;
    dx /= L; dy /= L;
    const nx = -dy, ny = dx;
    const a = [p0[0] + nx * r0, p0[1] + ny * r0], b = [p1[0] + nx * r1, p1[1] + ny * r1];
    const c = [p1[0] - nx * r1, p1[1] - ny * r1], d = [p0[0] - nx * r0, p0[1] - ny * r0];
    return `M${f(a[0])},${f(a[1])} L${f(b[0])},${f(b[1])} A${f(r1)},${f(r1)} 0 0 0 ${f(c[0])},${f(c[1])} L${f(d[0])},${f(d[1])} A${f(r0)},${f(r0)} 0 0 0 ${f(a[0])},${f(a[1])} Z`;
  };
  /** a two-segment limb (shoulder->elbow->wrist): one solid silhouette with one outline, soft shading inside it and
   *  small fabric folds at the joint (opt.folds). Never see-through: the shading is clipped to the limb. */
  let LID = 0;
  A.limb = function (p0, p1, p2, r0, r1, r2, fill, opt = {}) {
    const lineless = opt.lineless != null ? opt.lineless : (FS.STYLE_MODE === "lineless");
    const line = opt.outline || shade(fill, lineless ? -0.24 : -0.34);
    const ow = opt.ow != null ? opt.ow : (lineless ? 0 : 2.3);
    const d1 = A.capsule(p0, p1, r0, r1), d2 = A.capsule(p1, p2, r1 * 0.98, r2);
    const jd = `M${f(p1[0] - r1 * 0.97)},${f(p1[1])} a${f(r1 * 0.97)},${f(r1 * 0.97)} 0 1 0 ${f(r1 * 1.94)},0 a${f(r1 * 0.97)},${f(r1 * 0.97)} 0 1 0 ${f(-r1 * 1.94)},0 Z`;
    let s = "";
    if (ow > 0) s += S.path(d1 + d2 + jd, line, { stroke: line, "stroke-width": ow * 2, "stroke-linejoin": "round" });
    s += S.path(d1 + d2 + jd, fill);
    const k = opt.shadeSide || 1;
    const side = (p, q, r) => { const L = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; return [(-(q[1] - p[1]) / L) * r * k, ((q[0] - p[0]) / L) * r * k]; };
    if (opt.shadow !== false) {
      const id = `lb${++LID % 100000}`, sd = shade(fill, -0.13);
      const o1 = side(p0, p1, r0 * 1.15), o2 = side(p1, p2, r1 * 1.15);
      s += `<defs><clipPath id="${id}"><path d="${d1 + d2 + jd}"/></clipPath></defs><g clip-path="url(#${id})">` +
        S.path(`M${f(p0[0] + o1[0])},${f(p0[1] + o1[1])} L${f(p1[0] + o1[0])},${f(p1[1] + o1[1])} L${f(p2[0] + o2[0])},${f(p2[1] + o2[1])}`, "none",
          { stroke: sd, "stroke-width": f(r1 * 1.25), "stroke-linecap": "round", "stroke-linejoin": "round", opacity: 0.75 }) +
        (opt.highlight ? S.path(`M${f(p0[0] - o1[0] * 0.45)},${f(p0[1] - o1[1] * 0.45)} L${f(p1[0] - o1[0] * 0.45)},${f(p1[1] - o1[1] * 0.45)}`, "none",
          { stroke: shade(fill, 0.12), "stroke-width": f(r1 * 0.35), "stroke-linecap": "round", opacity: 0.5 }) : "") + "</g>";
    }
    if (opt.folds) {  // cloth: a couple of soft creases inside the bend of the joint
      const v1 = [p0[0] - p1[0], p0[1] - p1[1]], v2 = [p2[0] - p1[0], p2[1] - p1[1]];
      const bis = [v1[0] / (Math.hypot(...v1) || 1) + v2[0] / (Math.hypot(...v2) || 1), v1[1] / (Math.hypot(...v1) || 1) + v2[1] / (Math.hypot(...v2) || 1)];
      const bl = Math.hypot(...bis) || 1, bx = bis[0] / bl, by = bis[1] / bl;
      const c0 = [p1[0] + bx * r1 * 0.55, p1[1] + by * r1 * 0.55];
      s += S.path(`M${f(c0[0] - by * r1 * 0.5)},${f(c0[1] + bx * r1 * 0.5)} Q${f(c0[0] - bx * 3)},${f(c0[1] - by * 3)} ${f(c0[0] + by * r1 * 0.5)},${f(c0[1] - bx * r1 * 0.5)}`,
        "none", { stroke: line, "stroke-width": 1.7, opacity: 0.55, "stroke-linecap": "round" });
      const u = [lerp(p0[0], p1[0], 0.35), lerp(p0[1], p1[1], 0.35)];
      const n = side(p0, p1, r0 * 0.6);
      s += S.path(`M${f(u[0] + n[0])},${f(u[1] + n[1])} q${f((p1[0] - p0[0]) * 0.08)},${f((p1[1] - p0[1]) * 0.08)} ${f(-n[0] * 0.7)},${f(-n[1] * 0.7)}`, "none",
        { stroke: line, "stroke-width": 1.5, opacity: 0.4, "stroke-linecap": "round" });
    }
    return s;
  };

  // ------------------------------------------------------------------ hands
  // finger: [length of 3 bones], width (index, middle, ring, pinky) - short, thick cartoon fingers (v5)
  const FINGERS = [[9.6, 6.4, 5.4], [10.6, 7, 5.8], [10, 6.6, 5.5], [7.8, 5.4, 4.7]];
  const FW = [8.3, 8.7, 8.2, 7.2];
  /** hand poses: spread (deg between fingers), gap (root spacing), curl[3] (deg per joint), per-finger curl factors,
   *  thumb angle away from the hand, thumb curl[2] */
  A.POSES = {
    relaxed: { spread: 0, gap: 0.3, curl: [9, 15, 9], k: [0.85, 1, 1.12, 1.3], tAng: 14, tCurl: [10, 12] },
    open: { spread: 9, gap: 1.0, curl: [3, 5, 3], k: [1, 1, 1, 1], tAng: 52, tCurl: [0, 6] },
    offer: { spread: 5, gap: 0.86, curl: [10, 14, 9], k: [0.9, 1, 1.1, 1.25], tAng: 44, tCurl: [4, 8] },
    wave: { spread: 13, gap: 1.08, curl: [0, 3, 0], k: [1, 1, 1, 1], tAng: 58, tCurl: [0, 2] },
    fist: { spread: 0, gap: 0.4, curl: [92, 100, 70], k: [1, 1, 1, 1], tAng: 16, tCurl: [38, 42] },
    grip: { spread: 0, gap: 0.38, curl: [62, 74, 50], k: [0.92, 1, 1.05, 1.1], tAng: 26, tCurl: [18, 16] },
    point: { spread: 0, gap: 0.4, curl: [92, 100, 70], k: [0, 1, 1, 1], tAng: 20, tCurl: [30, 36] },
    thumbs_up: { spread: 0, gap: 0.4, curl: [92, 100, 70], k: [1, 1, 1, 1], tAng: 92, tCurl: [0, 0] },
    chin: { spread: 0, gap: 0.4, curl: [80, 90, 66], k: [0.45, 1, 1, 1], tAng: 24, tCurl: [26, 30] },
    pinch: { spread: 2, gap: 0.7, curl: [34, 42, 28], k: [1.1, 1.3, 1.4, 1.5], tAng: 30, tCurl: [24, 20] },
    rest_on: { spread: 2, gap: 0.5, curl: [6, 8, 4], k: [1, 1, 1, 1.1], tAng: 30, tCurl: [6, 6] },
    plead: { spread: 1, gap: 0.45, curl: [5, 7, 4], k: [1, 1, 1, 1], tAng: 12, tCurl: [4, 4] },
    teacup: { spread: 4, gap: 0.65, curl: [48, 56, 36], k: [0.65, 0.95, 1.15, 0.4], tAng: 28, tCurl: [14, 12] },
    lecture: { spread: 0, gap: 0.4, curl: [88, 96, 68], k: [0, 1, 1, 1], tAng: 24, tCurl: [28, 32] },
    chest_press: { spread: 2, gap: 0.6, curl: [12, 16, 10], k: [0.9, 1, 1.08, 1.15], tAng: 22, tCurl: [8, 8] }
  };
  /** blend two poses (k = 0..1) - poses are just numbers, so hands move smoothly */
  A.mixPose = function (p, q, k) {
    const P = typeof p === "string" ? A.POSES[p] || A.POSES.relaxed : p, Q = typeof q === "string" ? A.POSES[q] || A.POSES.relaxed : q;
    if (k <= 0) return P;
    if (k >= 1) return Q;
    return { spread: lerp(P.spread, Q.spread, k), gap: lerp(P.gap, Q.gap, k), curl: P.curl.map((c, i) => lerp(c, Q.curl[i], k)),
             k: P.k.map((c, i) => lerp(c, Q.k[i], k)), tAng: lerp(P.tAng, Q.tAng, k), tCurl: P.tCurl.map((c, i) => lerp(c, Q.tCurl[i], k)) };
  };
  /** a finger (or thumb) as ONE smooth closed outline: wide at the knuckle, rounded tip, no lines at the joints */
  function digit(pts, w) {
    const n = pts.length, L = [], R = [];
    for (let j = 0; j < n; j++) {
      const a0 = pts[Math.max(0, j - 1)], a1 = pts[Math.min(n - 1, j + 1)];
      let dx = a1[0] - a0[0], dy = a1[1] - a0[1];
      const len = Math.hypot(dx, dy) || 1;
      dx /= len; dy /= len;
      const r = (w / 2) * (1 - (j / (n - 1)) * 0.2);
      L.push([pts[j][0] - dy * r, pts[j][1] + dx * r]);
      R.push([pts[j][0] + dy * r, pts[j][1] - dx * r]);
    }
    const e = pts[n - 1], q = pts[n - 2];
    let tx = e[0] - q[0], ty = e[1] - q[1];
    const tl = Math.hypot(tx, ty) || 1;
    tx /= tl; ty /= tl;
    const rt = (w / 2) * 0.8 * 1.3;
    let d = `M${f(L[0][0])},${f(L[0][1])}`;
    for (let j = 1; j < n; j++) d += ` L${f(L[j][0])},${f(L[j][1])}`;
    d += ` C${f(L[n - 1][0] + tx * rt)},${f(L[n - 1][1] + ty * rt)} ${f(R[n - 1][0] + tx * rt)},${f(R[n - 1][1] + ty * rt)} ${f(R[n - 1][0])},${f(R[n - 1][1])}`;
    for (let j = n - 2; j >= 0; j--) d += ` L${f(R[j][0])},${f(R[j][1])}`;
    return d + " Z";
  }

  /**
   * Draw a hand. pose: name or pose object. o = { size (1 = adult), skin, glove, side (+1 thumb up / -1 thumb down),
   * palmView (true = we see the palm), nails (bool) }
   * v5: simple, readable cartoon hands - one clean outline, short thick fingers, a closed fist is drawn as a
   * rounded knuckle block with creases instead of a pile of bent finger segments.
   */
  A.hand = function (pose, o) {
    const P = typeof pose === "string" ? A.POSES[pose] || A.POSES.relaxed : pose;
    const k = (o.size || 1) * 0.98, sd = o.side || 1;
    const col = o.glove || o.skin, line = shade(col, -0.38), dark = shade(col, -0.16), sep = shade(col, -0.26);
    const pl = 21 * k, pw = 22 * k;
    const y = (v) => v * sd;
    const lineless = FS.STYLE_MODE === "lineless";
    const ow = (lineless ? 0.8 : 2.2) * Math.max(0.75, k);
    const palm = `M${f(-3 * k)},${f(y(-pw * 0.36))} C${f(pl * 0.3)},${f(y(-pw * 0.56))} ${f(pl * 0.75)},${f(y(-pw * 0.6))} ${f(pl)},${f(y(-pw * 0.5))} ` +
      `C${f(pl + 3 * k)},${f(y(-pw * 0.2))} ${f(pl + 3 * k)},${f(y(pw * 0.25))} ${f(pl)},${f(y(pw * 0.48))} ` +
      `C${f(pl * 0.6)},${f(y(pw * 0.62))} ${f(pl * 0.15)},${f(y(pw * 0.58))} ${f(-3 * k)},${f(y(pw * 0.36))} Z`;
    const fingers = [];
    let curled = 0;
    for (let i = 3; i >= 0; i--) {  // pinky first, the index finger on top
      const c0 = P.curl[0] * P.k[i];
      if (c0 > 48) { curled++; continue; }      // folded into the fist block below
      const bones = FINGERS[i].map((b) => b * k);
      const root = [pl - 3 * k, y((i - 1.5) * 5.6 * k * Math.max(0.55, P.gap))];
      let ang = y((i - 1.5) * P.spread) * D2R;
      let px = root[0], py = root[1];
      const pts = [[px, py]];
      for (let j = 0; j < 3; j++) {
        ang += y(Math.min(P.curl[j] * P.k[i], 40)) * D2R;
        px += Math.cos(ang) * bones[j];
        py += Math.sin(ang) * bones[j];
        pts.push([px, py]);
      }
      fingers.push({ i, pts, w: FW[i] * k, d: digit(pts, FW[i] * k) });
    }
    // knuckle block for curled fingers (a fist seen from the side / back)
    const fist = curled ? `M${f(pl - 5 * k)},${f(y(-pw * 0.52))} C${f(pl + 6 * k)},${f(y(-pw * 0.62))} ${f(pl + 12 * k)},${f(y(-pw * 0.42))} ${f(pl + 11 * k)},${f(y(-pw * 0.05))} ` +
      `C${f(pl + 11 * k)},${f(y(pw * 0.36))} ${f(pl + 7 * k)},${f(y(pw * 0.58))} ${f(pl - 5 * k)},${f(y(pw * 0.5))} Z` : "";
    // thumb (two bones from the base of the palm)
    const tb = [9.6 * k, 8 * k];
    let ta = y(-P.tAng) * D2R;
    let tx = pl * 0.2, ty = y(-pw * 0.36);
    const tp = [[tx, ty]];
    for (let j = 0; j < 2; j++) {
      ta += y(j ? P.tCurl[j] : P.tCurl[0] * 0.5) * D2R;
      tx += Math.cos(ta) * tb[j]; ty += Math.sin(ta) * tb[j];
      tp.push([tx, ty]);
    }
    const thumb = digit(tp, 9.4 * k);
    let s = "";
    // one outline around the whole hand, then the fills
    s += S.path(palm + fist + thumb + fingers.map((g) => g.d).join(" "), line, { stroke: line, "stroke-width": ow * 2, "stroke-linejoin": "round" });
    if (!o.palmView) s += S.path(thumb, col);
    for (const g of fingers) s += S.path(g.d, col, { stroke: sep, "stroke-width": 1.3 * Math.max(0.8, k), "stroke-linejoin": "round" });
    s += S.path(palm, col);   // covers the finger roots, so the knuckles read as one hand
    if (fist) {
      s += S.path(fist, col);
      const n = curled;
      for (let j = 1; j < n; j++) {   // creases between the folded fingers
        const yy = y(-pw * 0.5 + (pw * 1.0 * j) / n);
        s += S.path(`M${f(pl + 1 * k)},${f(yy)} L${f(pl + 9.5 * k)},${f(yy * 0.92)}`, "none", { stroke: sep, "stroke-width": 1.4 * k, "stroke-linecap": "round", opacity: 0.85 });
      }
      s += S.path(`M${f(pl - 3 * k)},${f(y(-pw * 0.4))} Q${f(pl - 5 * k)},${f(0)} ${f(pl - 3 * k)},${f(y(pw * 0.4))}`, "none", { stroke: dark, "stroke-width": 1.5 * k, opacity: 0.5, "stroke-linecap": "round" });
    }
    if (o.nails && !o.glove && P.gap > 0.6) for (const g of fingers) { const t = g.pts[3], u = g.pts[2]; s += S.circ(lerp(u[0], t[0], 0.62), lerp(u[1], t[1], 0.62), g.w * 0.2, shade(col, 0.14), { opacity: 0.7 }); }
    if (!o.palmView && !fist) s += S.path(`M${f(pl * 0.5)},${f(y(-pw * 0.3))} Q${f(pl * 0.66)},${f(0)} ${f(pl * 0.5)},${f(y(pw * 0.28))}`, "none", { stroke: dark, "stroke-width": 1.6 * k, opacity: 0.4, "stroke-linecap": "round" });
    else if (o.palmView) s += S.path(`M${f(pl * 0.18)},${f(y(-pw * 0.02))} Q${f(pl * 0.5)},${f(y(pw * 0.22))} ${f(pl * 0.86)},${f(y(pw * 0.1))}`, "none", { stroke: dark, "stroke-width": 1.4 * k, opacity: 0.5 });
    if (o.palmView || fist) s += S.path(thumb, col, { stroke: sep, "stroke-width": 1.3 * Math.max(0.8, k) });
    return s;
  };

  // ------------------------------------------------------------------ mouths (lip-sync)
  // w = width, h = opening, r = roundness, tu/tl = upper/lower teeth, tg = tongue, press = lips pressed
  A.VISEMES = {
    X: { w: 1, h: 0, r: 0, tu: 0, tl: 0, tg: 0, press: 0 }, A: { w: 0.92, h: 0, r: 0, tu: 0, tl: 0, tg: 0, press: 1 },
    B: { w: 1.02, h: 0.24, r: 0, tu: 1, tl: 1, tg: 0, press: 0 }, C: { w: 1.06, h: 0.52, r: 0.1, tu: 1, tl: 0, tg: 0.3, press: 0 },
    D: { w: 1.12, h: 0.95, r: 0.15, tu: 1, tl: 0, tg: 0.6, press: 0 }, E: { w: 0.82, h: 0.58, r: 0.55, tu: 0.4, tl: 0, tg: 0.3, press: 0 },
    F: { w: 0.56, h: 0.36, r: 1, tu: 0, tl: 0, tg: 0, press: 0 }, G: { w: 0.98, h: 0.2, r: 0, tu: 1, tl: 0, tg: 0, press: 0.4 },
    H: { w: 1.02, h: 0.6, r: 0.1, tu: 1, tl: 0, tg: 1, press: 0 }
  };
  A.mixMouth = function (a, b, k) {
    const P = A.VISEMES[a] || A.VISEMES.X, Q = A.VISEMES[b] || A.VISEMES.X, o = {};
    for (const key of Object.keys(P)) o[key] = lerp(P[key], Q[key], k);
    return o;
  };
  /** mouth params from the lip-sync track (with a little blending for natural movement) or the loudness */
  A.mouthAt = function (ctx, talking, env) {
    if (!talking) return null;
    const vs = ctx.spec.visemes;
    if (vs && vs.length) {
      const i = Math.min(vs.length - 1, ctx.frame), cur = vs[i], prev = vs[Math.max(0, i - 1)], nxt = vs[Math.min(vs.length - 1, i + 1)];
      const m = A.mixMouth(prev, cur, 0.7);
      return A.mixMouth2(m, A.VISEMES[nxt] || A.VISEMES.X, 0.15);
    }
    // no lip-sync track: open/close from the voice loudness, with a rounded shape on long sounds
    const e = clamp(env);
    if (e < 0.08) return A.VISEMES.X;
    return A.mixMouth2(A.mixMouth("B", "D", clamp((e - 0.1) * 1.4)), A.VISEMES.E, 0.25 * Math.max(0, Math.sin(ctx.T * 3.1)));
  };
  A.mixMouth2 = function (P, Q, k) { const o = {}; for (const key of Object.keys(P)) o[key] = lerp(P[key], Q[key], k); return o; };

  /** draw a mouth centred at (mx,my). m = viseme params (or null = closed), smile -1..1, opts {skin, lip, scale, oMouth, open} */
  A.mouth = function (mx, my, m, smile, o) {
    const k = o.scale || 1, skin = o.skin;
    const lipC = o.lip || shade(skin, -0.24);
    const inside = "#3a1c1c";
    let s = "";
    let p = m || A.VISEMES.X;
    if (!m && o.open > 0.06) p = A.mixMouth("B", "D", clamp(o.open));
    if (o.oMouth && !m) p = A.VISEMES.E;
    const mw = 12.5 * k * (p.w || 1) * (1 + smile * 0.08), oh = 15 * k * p.h;
    const cy = -smile * 4.5 * k;  // corners go up when smiling
    if (oh < 1.2) {  // closed: one curved line + a hint of the lower lip
      const press = p.press || 0;
      s += S.path(`M${f(mx - mw)},${f(my + cy)} Q${f(mx)},${f(my + smile * 7 * k)} ${f(mx + mw)},${f(my + cy)}`, "none",
        { stroke: o.lineColor || "#4a2620", "stroke-width": (3.2 + press * 1.4) * k, "stroke-linecap": "round" });
      s += S.path(`M${f(mx - mw * 0.55)},${f(my + 4.5 * k + smile * 3 * k)} Q${f(mx)},${f(my + 8 * k + smile * 4 * k)} ${f(mx + mw * 0.55)},${f(my + 4.5 * k + smile * 3 * k)}`, "none",
        { stroke: lipC, "stroke-width": 2.2 * k, "stroke-linecap": "round", opacity: 0.55 });
      return s;
    }
    const rr = p.r || 0;
    const top = my - oh * 0.35, bot = my + oh * 0.65;
    // opening: a rounded shape between the lips (more oval when rounded)
    const xl = mx - mw * (1 - rr * 0.35), xr = mx + mw * (1 - rr * 0.35);
    const shape = `M${f(xl)},${f(my + cy * (1 - rr))} Q${f(mx)},${f(top - 2 * k - rr * 3 * k)} ${f(xr)},${f(my + cy * (1 - rr))} Q${f(mx)},${f(bot + 3 * k + rr * 2 * k)} ${f(xl)},${f(my + cy * (1 - rr))} Z`;
    s += S.path(shape, lipC, { stroke: lipC, "stroke-width": 4.2 * k, "stroke-linejoin": "round" });
    s += S.path(shape, inside);
    const cid = `mc${o.id || 0}`;
    let inner = "";
    if (p.tg > 0.05) inner += S.ell(mx, bot - oh * 0.05, mw * 0.55, oh * 0.32 * p.tg + 2 * k, "#c75a5a");
    if (p.tu > 0.05) inner += S.rect(mx - mw, top - 4 * k, mw * 2, Math.max(2.5 * k, oh * 0.26) * p.tu + 3 * k, "#f8f4ee");
    if (p.tl > 0.05) inner += S.rect(mx - mw, bot - Math.max(2 * k, oh * 0.22) * p.tl - 1 * k, mw * 2, 6 * k, "#efe9e0");
    if (inner) s += `<defs><clipPath id="${cid}"><path d="${shape}"/></clipPath></defs><g clip-path="url(#${cid})">${inner}</g>`;
    // upper lip shadow and a lower-lip highlight
    s += S.path(`M${f(xl)},${f(my + cy * (1 - rr))} Q${f(mx)},${f(top - 3.5 * k - rr * 3 * k)} ${f(xr)},${f(my + cy * (1 - rr))}`, "none", { stroke: shade(lipC, -0.15), "stroke-width": 2.6 * k, "stroke-linecap": "round" });
    s += S.path(`M${f(mx - mw * 0.4)},${f(bot + 4.5 * k)} Q${f(mx)},${f(bot + 6.5 * k)} ${f(mx + mw * 0.4)},${f(bot + 4.5 * k)}`, "none", { stroke: shade(lipC, 0.25), "stroke-width": 1.8 * k, opacity: 0.6, "stroke-linecap": "round" });
    return s;
  };

  // ------------------------------------------------------------------ eyes
  /** an almond eye at (ex,ey). o = {w (width scale), open (0..1), lx, ly (pupil look), pupil, iris colour, lash (bool), lid colour, flip} */
  A.eye = function (ex, ey, o) {
    const w = 12 * (o.w || 1), h = 13 * clamp(o.open, 0, 1.35);
    const fl = o.flip || 1, lid = o.lid || "#24160f";
    let s = "";
    if (h < 1.6) {  // closed: the lid line, curved down, with the lashes
      s += S.path(`M${f(ex - w)},${f(ey + 1)} Q${f(ex)},${f(ey + 6)} ${f(ex + w)},${f(ey + 1)}`, "none", { stroke: lid, "stroke-width": 3.6, "stroke-linecap": "round" });
      s += S.path(`M${f(ex + fl * w)},${f(ey + 1)} l${f(fl * 4.5)},-2.5`, "none", { stroke: lid, "stroke-width": 2.6, "stroke-linecap": "round" });
      return s;
    }
    const top = ey - h, bot = ey + h * 0.82;
    // outer corner (fl side) a little higher - a more natural almond
    const xo = ex + fl * w, xi = ex - fl * w;
    const almond = `M${f(xi)},${f(ey + 0.5)} C${f(ex - fl * w * 0.55)},${f(top - 1)} ${f(ex + fl * w * 0.45)},${f(top - 1.5)} ${f(xo)},${f(ey - 1.5)} ` +
      `C${f(ex + fl * w * 0.55)},${f(bot + 1)} ${f(ex - fl * w * 0.45)},${f(bot + 1)} ${f(xi)},${f(ey + 0.5)} Z`;
    s += S.path(almond, o.white || "#fbf8f2");
    const ir = 7.6 * (o.pupil || 1) * Math.min(1, (o.w || 1) * 1.05);
    const ix = ex + (o.lx || 0), iy = ey + (o.ly || 0) + 0.3;
    const cid = `ec${o.id || 0}`;
    const irisC = o.iris || "#4a2c1c";
    s += `<defs><clipPath id="${cid}"><path d="${almond}"/></clipPath></defs><g clip-path="url(#${cid})">` +
      S.circ(ix, iy, ir, irisC) + S.circ(ix, iy - ir * 0.25, ir * 0.82, shade(irisC, -0.25), { opacity: 0.55 }) +
      S.circ(ix, iy + ir * 0.35, ir * 0.55, shade(irisC, 0.25), { opacity: 0.35 }) + S.circ(ix, iy, ir * 0.5, "#0f0908") +
      S.circ(ix + ir * 0.38, iy - ir * 0.42, ir * 0.3, "#ffffff", { opacity: 0.95 }) + S.circ(ix - ir * 0.36, iy + ir * 0.38, ir * 0.13, "#ffffff", { opacity: 0.75 }) +
      S.path(`M${f(ex - w - 1)},${f(top - 4)} L${f(ex + w + 1)},${f(top - 4)} L${f(ex + w + 1)},${f(top + 4)} Q${f(ex)},${f(top)} ${f(ex - w - 1)},${f(top + 4)} Z`, "#000", { opacity: 0.13 }) + "</g>";
    // lid crease above the eye, the thick upper lash line with an outer flick, a faint lower line
    s += S.path(`M${f(ex - fl * w * 0.55)},${f(top - 3.2)} Q${f(ex + fl * w * 0.15)},${f(top - 6.2)} ${f(ex + fl * w * 0.85)},${f(top - 1.8)}`, "none", { stroke: lid, "stroke-width": 1.3, opacity: 0.35, "stroke-linecap": "round" });
    s += S.path(`M${f(xi - fl * 0.5)},${f(ey + 0.8)} C${f(ex - fl * w * 0.55)},${f(top - 1.4)} ${f(ex + fl * w * 0.45)},${f(top - 2)} ${f(xo + fl * 1)},${f(ey - 1.8)}` +
      (o.lash ? ` l${f(fl * 3.2)},-2.6` : ""), "none", { stroke: lid, "stroke-width": o.lash ? 3.8 : 3.3, "stroke-linecap": "round", "stroke-linejoin": "round" });
    s += S.path(`M${f(ex - w * 0.6)},${f(bot)} Q${f(ex)},${f(bot + 1.6)} ${f(ex + w * 0.6)},${f(bot - 0.6)}`, "none", { stroke: lid, "stroke-width": 1.1, opacity: 0.2, "stroke-linecap": "round" });
    if (o.lash) s += S.path(`M${f(xo + fl * 2)},${f(ey - 3)} l${f(fl * 4.5)},-3.2 M${f(ex + fl * w * 0.55)},${f(top + 0.5)} l${f(fl * 3)},-4`, "none", { stroke: lid, "stroke-width": 2.2, "stroke-linecap": "round" });
    return s;
  };

  /** a tapered eyebrow: inner end thick, outer end thin. tilt > 0 = inner end up (sad/worried), < 0 = inner down (angry).
   *  inner = x of the inner end, outer = x of the outer end */
  A.brow = function (inner, outer, cy, tilt, raise, color, thick = 5.6) {
    const y = cy - raise, ti = tilt * 0.32, cx = (inner + outer) / 2, arch = 3.4;
    return S.path(`M${f(inner)},${f(y - ti - thick * 0.5)} Q${f(cx)},${f(y - arch - thick * 0.7)} ${f(outer)},${f(y + ti * 0.6)} ` +
      `Q${f(cx)},${f(y - arch + thick * 0.45)} ${f(inner)},${f(y - ti + thick * 0.5)} Z`, color, { stroke: color, "stroke-width": 1.1, "stroke-linejoin": "round" });
  };

  // ------------------------------------------------------------------ v7 analytical 2-bone IK & spring helpers
  /** Analytical 2-bone IK solver: returns { e: [ex, ey], h: [hx, hy] } from root p0 toward target pt. */
  A.solveIK2 = function (p0, pt, L1, L2, bendDir = 1) {
    const sx = p0[0], sy = p0[1];
    let dx = pt[0] - sx, dy = pt[1] - sy;
    let d = Math.hypot(dx, dy);
    const maxR = Math.max(1, L1 + L2 - 0.5), minR = Math.max(6, Math.abs(L1 - L2) + 2);
    if (d > maxR) { dx *= maxR / d; dy *= maxR / d; d = maxR; }
    if (d < minR) { const s = minR / Math.max(d, 1e-3); dx *= s; dy *= s; d = minR; }
    const an = Math.atan2(dy, dx);
    const cosB = clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1);
    const bb = Math.acos(cosB);
    const e1 = [sx + L1 * Math.cos(an + bb), sy + L1 * Math.sin(an + bb)];
    const e2 = [sx + L1 * Math.cos(an - bb), sy + L1 * Math.sin(an - bb)];
    const pick = (e) => bendDir * (e[0] - sx) + 0.35 * (e[1] - sy);
    return { s: [sx, sy], e: pick(e1) >= pick(e2) ? e1 : e2, h: [sx + dx, sy + dy] };
  };

  /** Damped spring curve (0..1 with slight natural studio overshoot and smooth settle). */
  A.spring = function (k, overshoot = 0.075) {
    const t = clamp(k, 0, 1);
    if (t <= 0) return 0;
    if (t >= 1) return 1;
    const base = 1 - Math.pow(1 - t, 3);
    const osc = Math.sin(t * Math.PI * 1.5) * Math.exp(-4.2 * t) * overshoot;
    return clamp(base + osc, 0, 1.09);
  };

  /** Secondary cloth pendulum sway (gentle lagged angle in degrees). */
  A.clothLag = function (T, seed, speed = 1.6, amp = 4.5) {
    const ph = ((seed || 1) % 97) * 0.13;
    return Math.sin(T * speed + ph - 0.35) * amp + Math.sin(T * speed * 0.5 + ph) * (amp * 0.35);
  };

})();
