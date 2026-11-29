/*
 * Custom assets: things the engine had no drawing for, designed on the fly (by the AI designer or the offline
 * shape-maker in src/resolver.py) as a small list of flat shapes. Saved in memory/assets.json, so each new object is
 * designed once and then reused forever.
 *
 * recipe = { kind: "prop" | "hold" | "headwear" | "costume", size: height in world units, shapes: [...],
 *            label: optional text drawn on the object, base/main/trim/pants/pattern (costumes only) }
 * shapes live in a 100 x 100 box (x right, y down; the bottom centre (50,100) touches the floor / the hand).
 *   {t:"rect", x,y,w,h, r, fill, stroke, sw}   {t:"circle", cx,cy,r, fill}   {t:"ellipse", cx,cy,rx,ry, fill}
 *   {t:"poly", points:[[x,y],...], fill}       {t:"line", x1,y1,x2,y2, width, color}   {t:"text", x,y,text,size,fill}
 *   {t:"path", d:"M.. Q.. Z", fill}
 */
(function () {
  const { shade, S, f, esc } = FS.util;
  const CU = (FS.custom = {});
  const num = (v, d = 0) => (typeof v === "number" && isFinite(v) ? v : d);
  const color = (c, d) => (typeof c === "string" && /^#[0-9a-f]{3,8}$/i.test(c) ? c : (FS.rig && FS.rig.COLORS[c]) || d);

  /** shapes -> SVG in the 100x100 box */
  CU.shapes = function (shapes, P) {
    let s = "";
    for (const sh of (shapes || []).slice(0, 40)) {
      if (!sh || typeof sh !== "object") continue;
      const fill = sh.fill === "none" ? "none" : color(sh.fill, P.ink);
      const o = sh.stroke ? { stroke: color(sh.stroke, P.ink), "stroke-width": num(sh.sw, 2), "stroke-linejoin": "round" } : {};
      if (sh.opacity != null) o.opacity = num(sh.opacity, 1);
      switch (sh.t || sh.type) {
        case "rect": s += S.rect(num(sh.x), num(sh.y), num(sh.w, 10), num(sh.h, 10), fill, Object.assign({ rx: num(sh.r) }, o)); break;
        case "circle": s += S.circ(num(sh.cx, 50), num(sh.cy, 50), num(sh.r, 10), fill, o); break;
        case "ellipse": s += S.ell(num(sh.cx, 50), num(sh.cy, 50), num(sh.rx, 10), num(sh.ry, 6), fill, o); break;
        case "poly": case "polygon": if (Array.isArray(sh.points) && sh.points.length > 2) s += S.poly(sh.points.map((p) => [num(p[0]), num(p[1])]), fill, o); break;
        case "line": s += S.line(num(sh.x1), num(sh.y1), num(sh.x2), num(sh.y2), color(sh.color || sh.stroke || sh.fill, P.ink), num(sh.width || sh.sw, 3)); break;
        case "path": if (typeof sh.d === "string" && /^[MmLlHhVvCcSsQqTtAaZz0-9.,\s-]+$/.test(sh.d)) s += S.path(sh.d, fill, o); break;
        case "text": s += `<text x="${f(num(sh.x, 50))}" y="${f(num(sh.y, 50))}" font-size="${f(num(sh.size, 12))}" font-weight="700" text-anchor="middle" fill="${color(sh.fill, P.ink)}" font-family="'Hind Siliguri','Noto Serif Bengali',Lora,sans-serif">${esc(String(sh.text || "").slice(0, 24))}</text>`; break;
        default: break;
      }
    }
    return s;
  };

  /** a recipe drawn with its bottom centre at (0,0), `size` world units tall */
  CU.object = function (r, P, sizeOverride) {
    const size = sizeOverride || num(r.size, 100);
    const k = size / 100;
    let inner = CU.shapes(r.shapes, P);
    if (r.label) inner += `<text x="50" y="${f(num(r.label_y, 56))}" font-size="${f(num(r.label_size, 13))}" font-weight="700" text-anchor="middle" fill="${color(r.label_color, P.ink)}" font-family="'Hind Siliguri','Noto Serif Bengali',Lora,sans-serif">${esc(String(r.label).slice(0, 22))}</text>`;
    return S.g(inner, { transform: `scale(${f(k)}) translate(-50,-100)` });
  };

  CU.get = function (name) { const A = FS.ASSETS || {}; return A[name] || A[(name || "").replace(/-/g, "_")] || null; };

  /** a prop placed in the set */
  CU.prop = function (p, P) { const r = CU.get(p.kind); return r ? CU.object(r, P) : ""; };

  /** an item in a hand (held at its middle) */
  CU.held = function (kind, hx, hy, P, isFar) {
    const r = CU.get(kind);
    if (!r) return "";
    const size = Math.min(num(r.held_size, Math.min(num(r.size, 80), 110)), 130);
    return S.g(CU.object(r, P, size), { transform: `translate(${f(hx)},${f(hy + size * 0.5)})${isFar ? " scale(0.95)" : ""}` });
  };

  /** headwear in head space (head centre 0,0, radius ~50): the 100x100 box covers x -60..60, y -110..10 */
  CU.headwear = function (name, P) {
    const r = CU.get(name);
    if (!r) return "";
    return S.g(CU.shapes(r.shapes, P), { transform: "translate(-60,-110) scale(1.2)" });
  };

  /** a costume recipe for the wardrobe (built on a base costume, with new colours, pattern and details) */
  CU.costume = function (name, baseFn) {
    const r = CU.get(name);
    if (!r) return null;
    const base = baseFn(r.base || "shirt");
    const out = Object.assign({}, base, { main: color(r.main, base.main), trim: color(r.trim, base.trim), pants: color(r.pants, base.pants) });
    for (const k of ["sleeves", "legs", "hem", "shoes"]) if (r[k]) out[k] = r[k];
    const pattern = r.pattern, details = r.details;
    const baseFront = base.front;
    out.front = (c) => {
      let s = baseFront ? baseFront(c) : "";
      const x0 = -c.hw + 4, x1 = c.hw - 4, y0 = c.shY + 4, y1 = Math.max(c.hipY, c.tb) - 4;
      if (pattern === "stripes") for (let x = x0 + 10; x < x1; x += 18) s += S.line(x, y0, x, y1, shade(c.main, -0.18), 4, { opacity: 0.55 });
      if (pattern === "checks") { for (let x = x0 + 10; x < x1; x += 22) s += S.line(x, y0, x, y1, shade(c.main, -0.2), 3, { opacity: 0.5 }); for (let y = y0 + 10; y < y1; y += 22) s += S.line(x0, y, x1, y, shade(c.main, -0.2), 3, { opacity: 0.5 }); }
      if (pattern === "dots") for (let y = y0 + 12; y < y1; y += 22) for (let x = x0 + 12; x < x1; x += 22) s += S.circ(x + ((y / 22) % 2) * 6, y, 3.5, shade(c.main, 0.3));
      if (Array.isArray(details) && details.length) s += S.g(CU.shapes(details, FS.P), { transform: `translate(${f(x0)},${f(y0)}) scale(${f((x1 - x0) / 100)},${f((y1 - y0) / 100)})` });
      return s;
    };
    return out;
  };

  // ------------------------------------------------------------------ v7 Hybrid Cut-Out Puppet Rig Loader
  // Supports artist-drawn layered SVG or PNG cut-out puppet sheets registered under FS.ASSETS.puppets[id]
  // with bone pivots: head, torso, upper_arm_l/r, forearm_l/r, hand_l/r, legs, mouth_visemes.
  CU.hasPuppet = function (a) {
    const pid = a && a.look && a.look.puppet_id;
    return !!(pid && FS.ASSETS && FS.ASSETS.puppets && FS.ASSETS.puppets[pid]);
  };

  CU.drawPuppet = function (a, ctx, R) {
    const pid = a.look.puppet_id;
    const rig = FS.ASSETS.puppets[pid];
    if (!rig || !rig.parts) return "";
    const { lerp, prog } = FS.util;
    const T = ctx.T, t = ctx.t, D = ctx.spec.duration || 3, G = FS.GROUND;
    const k = (R && R.scale ? R.scale : 1) * (rig.scale || 1);
    const fc = a._facing || 1;
    let x = a._x;
    if (a._x2 != null) {
      const kw = prog(t, a.walk_start || 0, a.walk_dur || Math.max(0.6, D * 0.8), "io");
      x = lerp(a._x, a._x2, kw);
    }
    a._xNow = x;
    const breathe = 1 + 0.012 * Math.sin(T * 1.7 + (a._seed || 1));
    const sway = 1.8 * Math.sin(T * 0.95 + (a._seed || 1));
    const talking = !!a.talk;
    const mouth = ctx.spec.mouth || [];
    const env = talking ? (mouth[Math.min(mouth.length - 1, ctx.frame)] || 0) : 0;
    const headTilt = (talking ? env * 3.5 * Math.sin(T * 3.1) : 0) + (a.thumbnail_mode ? -7 : 0);
    const armSwing = talking ? Math.sin(T * 4.2) * 16 * Math.min(1, env + 0.25) : Math.sin(T * 1.2) * 3;
    const imgPart = (p, extraT = "") => {
      if (!p || !p.uri) return "";
      const px = num(p.x, -100), py = num(p.y, -200), pw = num(p.w, 200), ph = num(p.h, 200);
      const pv = p.pivot || [0, 0];
      const tr = extraT ? `translate(${f(pv[0])},${f(pv[1])}) ${extraT} translate(${f(-pv[0])},${f(-pv[1])})` : "";
      return `<g transform="${tr}"><image href="${esc(p.uri)}" x="${f(px)}" y="${f(py)}" width="${f(pw)}" height="${f(ph)}" preserveAspectRatio="xMidYMid meet"/></g>`;
    };
    const parts = rig.parts;
    let body = "";
    if (parts.legs) body += imgPart(parts.legs);
    if (parts.far_upper_arm) body += imgPart(parts.far_upper_arm, `rotate(${f(-armSwing * 0.5)})`);
    if (parts.far_forearm) body += imgPart(parts.far_forearm, `rotate(${f(-armSwing * 0.8)})`);
    if (parts.torso) body += imgPart(parts.torso);
    if (parts.head) body += imgPart(parts.head, `rotate(${f(headTilt)})`);
    if (parts.near_upper_arm) body += imgPart(parts.near_upper_arm, `rotate(${f(armSwing)})`);
    if (parts.near_forearm) body += imgPart(parts.near_forearm, `rotate(${f(armSwing * 1.25)})`);
    const upper = S.g(body, { transform: `translate(${f(sway)},-200) scale(1,${f(breathe)}) translate(0,200)` });
    const sh = a._noShadow ? "" : S.ell(x, G + 2, 74 * k, 12 * k, "rgba(60,40,20,0.16)");
    return sh + S.g(upper, { transform: `translate(${f(x)},${f(G)}) scale(${f(fc * k)},${f(k)})` });
  };

})();
