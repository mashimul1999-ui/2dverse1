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
})();
