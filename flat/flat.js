/*
 * Flat Studio - a deterministic 2D vector animation engine (no AI, no GPU, no glitches).
 *
 * Every frame is a pure function of time, so Python can step through it exactly:
 *   FS.build(spec)   -> prepares one beat (scene + characters + props + caption + graphic)
 *   FS.seek(t)       -> draws everything at time t (seconds, 0..spec.duration)
 *   FS.cameraAt(t)   -> the camera rectangle at time t (used to continue a camera move in the next beat)
 *
 * World coordinates: 2000 x 2000 units, the floor line is at y = 1300. Characters are ~430 units tall.
 * Files: flat.js (core, camera, captions), rig.js (characters), props.js (props + icons),
 *        sets.js (backgrounds), graphics.js (infographics and title/lesson cards).
 */
(function () {
  const FS = (window.FS = {});
  FS.GROUND = 1300;
  FS.FPS = 30;
  FS.STYLE_MODE = "lineless"; // v8 default: lineless editorial paper-cut style ("classic" for thick outlines)

  // ------------------------------------------------------------------ palettes
  const BASE = {
    bg: "#ece6da", paper: "#f1ece2", floor: "#e6dfd2", floorLine: "#d8d0c1", ink: "#2a2421", inkSoft: "#6b625a",
    accent: "#c94a20", accent2: "#d8a54a", maroon: "#4a1f2a", maroon2: "#5b2834", teal: "#1f4b46", teal2: "#2b5f58",
    orange: "#d9622b", cream: "#f4ecdd", wood: "#6d4631", wood2: "#5a3a29", metal: "#a9adb0", dark: "#2a2523",
    building: "#d7ccb8", building2: "#cdc1ab", window: "#c3b59c", tree: "#4a7a66", tree2: "#3f6c59", trunk: "#6b4a36",
    wall: "#e9e4da", wall2: "#dcd5c8", tile: "#efeae0", night: "#2b3047", night2: "#232739", card: "#fbf8f2",
    shadow: "rgba(60,40,20,0.13)", sky: "#e8e1d3", grass: "#9bb07a", grass2: "#89a06a"
  };
  FS.PALETTES = {
    warm_paper: {},
    pastel: { bg: "#f3ead9", floor: "#f0e3cc", accent: "#e0603a", teal: "#3d8c86", teal2: "#4fa39c", orange: "#f08a4b",
              building: "#e8d9c2", building2: "#ddc9ae", tree: "#6aa37d", tree2: "#5a9270", wall: "#f6efe2", maroon: "#6a3550" },
    night: { bg: "#2c2f3d", paper: "#343847", floor: "#3a3d4c", floorLine: "#45495a", ink: "#f2ece0", inkSoft: "#b9b2a6",
             wall: "#3b3f50", wall2: "#33374a", building: "#3d4256", building2: "#363b4e", window: "#e9c46a", sky: "#262938",
             tile: "#41455a", card: "#f6f1e7", tree: "#2f4f47", tree2: "#284339" },
    vivid: { bg: "#fbe9d0", floor: "#f5dcb8", accent: "#e23b2e", teal: "#16697a", teal2: "#1f8a9e", orange: "#ff8c42",
             building: "#f2d6b3", building2: "#e8c79f", tree: "#3f9b6b", tree2: "#348559" },
    cool: { bg: "#e4e8ea", floor: "#dde2e3", floorLine: "#cbd2d4", accent: "#d0472a", teal: "#24535e", teal2: "#2f6b78",
            building: "#cfd6d8", building2: "#c3cbcd", window: "#b2bcbf", wall: "#e6eaeb", sky: "#dfe5e7" }
  };
  FS.palette = (name) => Object.assign({}, BASE, FS.PALETTES[name] || (typeof name === "object" ? name : {}));

  // ------------------------------------------------------------------ helpers
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const ease = {
    lin: (k) => k,
    out: (k) => 1 - Math.pow(1 - k, 3),
    in: (k) => k * k * k,
    io: (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2),
    back: (k) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); },
    sine: (k) => -(Math.cos(Math.PI * k) - 1) / 2
  };
  /** progress of an animation that starts at `start` and lasts `dur` seconds, eased */
  const prog = (t, start, dur, e = "out") => ease[e](clamp((t - start) / Math.max(1e-6, dur)));
  const hash = (s) => { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
  const rng = (seed) => { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); };
  const esc = (s) => String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  const f = (n) => (Math.round(n * 10) / 10).toString();
  /** shade a hex colour: k<0 darker, k>0 lighter */
  const shade = (hex, k) => {
    const m = /^#?([0-9a-f]{6})$/i.exec(hex || "");
    if (!m) return hex;
    const n = parseInt(m[1], 16);
    let r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255;
    const t = k < 0 ? 0 : 255, p = Math.abs(k);
    r = Math.round(r + (t - r) * p); g = Math.round(g + (t - g) * p); b = Math.round(b + (t - b) * p);
    return "#" + ((1 << 24) | (r << 16) | (g << 8) | b).toString(16).slice(1);
  };
  // tiny SVG string builders
  const A = (o) => Object.entries(o).filter(([, v]) => v !== undefined && v !== null && v !== false)
    .map(([k, v]) => `${k}="${typeof v === "number" ? f(v) : esc(v)}"`).join(" ");
  const S = {
    rect: (x, y, w, h, fill, o = {}) => `<rect ${A(Object.assign({ x, y, width: Math.max(0, w), height: Math.max(0, h), fill }, o))}/>`,
    circ: (cx, cy, r, fill, o = {}) => `<circle ${A(Object.assign({ cx, cy, r: Math.max(0, r), fill }, o))}/>`,
    ell: (cx, cy, rx, ry, fill, o = {}) => `<ellipse ${A(Object.assign({ cx, cy, rx: Math.max(0, rx), ry: Math.max(0, ry), fill }, o))}/>`,
    path: (d, fill, o = {}) => `<path ${A(Object.assign({ d, fill }, o))}/>`,
    line: (x1, y1, x2, y2, stroke, w, o = {}) => `<line ${A(Object.assign({ x1, y1, x2, y2, stroke, "stroke-width": w, "stroke-linecap": "round" }, o))}/>`,
    poly: (pts, fill, o = {}) => `<polygon ${A(Object.assign({ points: pts.map((p) => f(p[0]) + "," + f(p[1])).join(" "), fill }, o))}/>`,
    g: (inner, o = {}) => `<g ${A(o)}>${inner}</g>`,
    text: (x, y, txt, o = {}) => `<text ${A(Object.assign({ x, y }, o))}>${esc(txt)}</text>`
  };
  /** soft round light (radial gradient that fades to nothing - no hard circle edge) */
  let glowId = 0;
  S.glow = (x, y, r, color, op = 0.35, sy = 1) => {
    const id = "gl" + (++glowId);
    return `<defs><radialGradient id="${id}"><stop offset="0" stop-color="${color}" stop-opacity="${op}"/><stop offset="0.45" stop-color="${color}" stop-opacity="${op * 0.45}"/>` +
      `<stop offset="1" stop-color="${color}" stop-opacity="0"/></radialGradient></defs>` +
      `<ellipse cx="${f(x)}" cy="${f(y)}" rx="${f(r)}" ry="${f(r * sy)}" fill="url(#${id})"/>`;
  };
  const lum = (hex) => {
    const m = String(hex || "").match(/^#?([0-9a-f]{6})$/i);
    if (!m) return 0.8;
    const n = parseInt(m[1], 16);
    return (0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255)) / 255;
  };
  FS.util = { clamp, lerp, ease, prog, hash, rng, esc, f, shade, A, S, lum };

  // ------------------------------------------------------------------ state
  let spec = null, P = BASE, W = 1080, H = 1920, portrait = true, noiseURL = "";
  const $ = (id) => document.getElementById(id);

  function makeNoise() {
    const c = document.createElement("canvas");
    c.width = c.height = 220;
    const x = c.getContext("2d"), img = x.createImageData(220, 220), r = rng(7);
    for (let i = 0; i < img.data.length; i += 4) {
      const v = 120 + r() * 120;
      img.data[i] = img.data[i + 1] = img.data[i + 2] = v;
      img.data[i + 3] = 22;
    }
    x.putImageData(img, 0, 0);
    return c.toDataURL();
  }

  // ------------------------------------------------------------------ camera
  /** Frame size in world units for a shot type, by aspect ratio */
  function shotWidth(shot) {
    const tbl = portrait
      ? { wide: 840, establishing: 1150, medium: 660, close: 500, ots: 520, extreme: 300, full: 840 }
      : { wide: 1500, establishing: 1950, medium: 1100, close: 800, ots: 820, extreme: 480, full: 1500 };
    return tbl[shot] || tbl.wide;
  }
  function actorById(id) { return (spec.actors || []).find((a) => a.id === id); }
  function camRect(shot, focusX, focusY, k = 1) {
    const w = shotWidth(shot) * k, h = (w * H) / W;
    const G = FS.GROUND;
    let cy;
    if (shot === "wide" || shot === "full" || shot === "establishing") {
      cy = G - (portrait ? 0.70 : 0.80) * h + h / 2;
    } else if (shot === "extreme") {
      cy = (focusY != null ? focusY : G - 400) + h * 0.06;
    } else {
      // keep the head at ~35% from the top, show down to the floor when possible
      const head = focusY != null ? focusY : G - 400;
      cy = head - 0.35 * h + h / 2;
      cy = Math.min(cy, G + 0.16 * h - h / 2 + h * 0.5);
    }
    return { cx: focusX, cy, w };
  }
  function cameraPlan() {
    const c = spec.camera || {};
    const shot = c.shot || "wide";
    let fx = 1000, fy = null;
    const who = c.focus && actorById(c.focus);
    if (who) {
      const side = !FS.rig.viewOf || FS.rig.viewOf(who) === "side";
      fx = who._x + (shot === "wide" || !side ? 0 : (who._facing > 0 ? 60 : -60) * (shot === "extreme" ? 0.4 : 1));
      fy = FS.rig.headY(who);
    } else if (typeof c.focus_x === "number") { fx = c.focus_x; if (typeof c.focus_y === "number") fy = c.focus_y; }
    else if ((spec.actors || []).length) {
      const xs = spec.actors.map((a) => a._x);
      fx = (Math.min(...xs) + Math.max(...xs)) / 2;
    }
    // small subjects (a cat, a rabbit, a child) get a tighter frame; giants (a dragon, an elephant) a wider one
    const heightOf = (a) => Math.max(40, FS.GROUND - FS.rig.headY(a) + 60);
    let k = 1;
    if (who && shot !== "wide" && shot !== "establishing") {
      k = clamp(heightOf(who) / 470, 0.5, 1.9);
      // people seen from the front read best as waist-up close-ups (like the reference videos)
      if (FS.rig.viewOf && FS.rig.viewOf(who) !== "side" && !(FS.animals && FS.animals.is(who))) k *= { close: 0.66, medium: 0.6, extreme: 0.85 }[shot] || 1;
    }
    else if ((spec.actors || []).length) k = clamp(Math.max(...spec.actors.map(heightOf)) / 470, 0.45, 1.6);
    if (c.zoom) k *= c.zoom;  // extra zoom (thumbnails)
    if (c.offset) fx += c.offset * shotWidth(shot) * k;  // move the subject left/right in the frame (thumbnails)
    let end = camRect(shot, fx, fy, k);
    let start = Object.assign({}, end);
    const mv = c.move || "push_in", amt = c.amount || 1;
    if (mv === "push_in") start.w = end.w * (1 + 0.07 * amt);
    else if (mv === "pull_out") { start = end; end = Object.assign({}, start, { w: start.w * (1 + 0.08 * amt) }); }
    else if (mv === "pan_left") { start.cx = end.cx + end.w * 0.1 * amt; }
    else if (mv === "pan_right") { start.cx = end.cx - end.w * 0.1 * amt; }
    else if (mv === "drift") { start.cx = end.cx - end.w * 0.025; start.w = end.w * 1.02; }
    else if (mv === "zoom_punch") { start.w = end.w * 1.25; }
    if (c.from) start = Object.assign({}, c.from);  // continue the previous beat's camera
    return { start, end, mv };
  }
  FS.cameraAt = function (t) {
    const plan = spec._cam;
    const e = plan.mv === "zoom_punch" ? prog(t, 0, 0.45, "out") : prog(t, 0, spec.duration, "sine");
    const r = { cx: lerp(plan.start.cx, plan.end.cx, e), cy: lerp(plan.start.cy, plan.end.cy, e), w: lerp(plan.start.w, plan.end.w, e) };
    r.h = (r.w * H) / W;
    return r;
  };
  FS.worldToScreen = function (x, y, cam) {
    const s = W / cam.w;
    return [(x - (cam.cx - cam.w / 2)) * s, (y - (cam.cy - cam.h / 2)) * s, s];
  };

  // ------------------------------------------------------------------ text helpers
  /** Wrap highlight words in <span class="hl">. Highlights are phrases that appear in the text. */
  function highlight(text, hls) {
    let out = esc(text);
    (hls || []).filter(Boolean).sort((a, b) => b.length - a.length).forEach((h) => {
      const e = esc(h);
      const i = out.indexOf(e);
      if (i >= 0 && !/<span[^>]*>[^<]*$/.test(out.slice(0, i))) out = out.slice(0, i) + `<span class="hl">${e}</span>` + out.slice(i + e.length);
    });
    return out;
  }
  FS.highlight = highlight;
  /** Shrink font-size until the element fits maxW x maxH */
  function fit(el, maxW, maxH, size, min = 18) {
    el.style.fontSize = size + "px";
    let guard = 0;
    while ((el.scrollWidth > maxW + 1 || el.scrollHeight > maxH + 1) && size > min && guard++ < 60) {
      size *= 0.94;
      el.style.fontSize = size + "px";
    }
    return size;
  }
  FS.fit = fit;
  FS.px = (v) => v * (portrait ? W / 1080 : H / 1080);  // design pixels -> real pixels (designed for 1080 short side)
  const px = FS.px;

  // ------------------------------------------------------------------ UI layer (screen space)
  function buildUI() {
    const ui = $("ui");
    ui.innerHTML = "";
    ui.style.width = W + "px";
    ui.style.height = H + "px";
    ui.style.setProperty("--accent", P.accent);
    const dark = !!FS.sets.info((spec.set || {}).name).dark || ["maroon", "dark", "night_room"].includes((spec.set || {}).name) ||
      spec.palette === "night" || spec.time === "night";
    const inkTop = dark ? "rgba(255,245,230,0.85)" : P.ink;
    const cardInk = FS.util.lum(P.card) > 0.5 ? (FS.util.lum(P.ink) < 0.45 ? P.ink : "#2a2421") : "#f4ecdd";
    // channel header "— name —"
    if (spec.channel) {
      const h = document.createElement("div");
      h.className = "a serif";
      h.id = "hdr";
      h.innerHTML = `<span style="display:inline-block;width:${px(46)}px;height:${px(2)}px;background:currentColor;opacity:.55;vertical-align:middle;margin-right:${px(18)}px"></span>` +
        `<i style="font-weight:600">${esc(spec.channel)}</i>` +
        `<span style="display:inline-block;width:${px(46)}px;height:${px(2)}px;background:currentColor;opacity:.55;vertical-align:middle;margin-left:${px(18)}px"></span>`;
      Object.assign(h.style, { left: "50%", top: px(portrait ? 82 : 38) + "px", transform: "translateX(-50%)", color: inkTop,
        fontSize: px(34) + "px", padding: `${px(8)}px ${px(36)}px`, borderRadius: px(40) + "px", whiteSpace: "nowrap",
        background: dark ? "rgba(255,255,255,0.06)" : "rgba(241,236,226,0.72)" });
      ui.appendChild(h);
    }
    // v8 Dark-Emerald Bookmark Ribbon for time jumps (e.g., "◀◀ ৪ দিন আগে", "▶▶ এক মাস পর")
    if (spec.tag && spec.tag.text) {
      const g = document.createElement("div");
      g.className = "a sans";
      g.id = "tag";
      const txt = String(spec.tag.text);
      const isJump = /আগে|পর|ago|later|বছর|দিন|মাস|ঘণ্টা/i.test(txt);
      const prefix = isJump && !/^[◀▶]/.test(txt) ? (/আগে|ago/i.test(txt) ? "◀◀ " : "▶▶ ") : "";
      g.innerHTML = `<span style="vertical-align:middle">${esc(prefix + txt)}</span>`;
      Object.assign(g.style, {
        left: portrait ? px(38) + "px" : px(46) + "px", top: px(portrait ? 118 : 54) + "px",
        color: "#f4f1ea", fontSize: px(27) + "px", fontWeight: 700,
        padding: `${px(8)}px ${px(24)}px`, borderRadius: px(10) + "px",
        borderLeft: `${px(6)}px solid #ffd466`, whiteSpace: "nowrap",
        background: "rgba(22, 68, 58, 0.94)", boxShadow: `0 ${px(6)}px ${px(18)}px rgba(0,0,0,.28)`
      });
      ui.appendChild(g);
    }
    // v8 Live Ticking Deadline / Stakes Pill (top-right, e.g., "⏳ আর ৩ ঘণ্টা" or "✅ ফর্ম জমা ✓")
    if (spec.deadline && (spec.deadline.text || typeof spec.deadline === "string")) {
      const dlText = typeof spec.deadline === "string" ? spec.deadline : spec.deadline.text;
      const done = /✓|জমা|done|complete|won/i.test(dlText);
      const dl = document.createElement("div");
      dl.className = "a sans";
      dl.id = "deadline";
      dl.textContent = dlText;
      Object.assign(dl.style, {
        right: portrait ? px(36) + "px" : px(46) + "px", top: px(portrait ? 118 : 54) + "px",
        background: done ? "rgba(24, 118, 76, 0.95)" : "rgba(184, 42, 34, 0.94)",
        color: "#ffffff", fontSize: px(25) + "px", fontWeight: 700,
        padding: `${px(8)}px ${px(22)}px`, borderRadius: px(32) + "px",
        border: `${px(2)}px solid rgba(255,255,255,0.28)`, whiteSpace: "nowrap",
        boxShadow: `0 ${px(6)}px ${px(18)}px rgba(0,0,0,.32)`
      });
      ui.appendChild(dl);
    }
    // v8 Beats 1-3 Cold-Open Hook Banner + Dual Stat Pills
    if (spec.hook_banner) {
      const hb = document.createElement("div");
      hb.className = "a sans";
      hb.id = "hook_banner";
      hb.innerHTML = highlight(String(spec.hook_banner), (spec.caption && spec.caption.highlight) || []);
      Object.assign(hb.style, {
        left: "50%", top: px(portrait ? 196 : 112) + "px", transform: "translateX(-50%)",
        maxWidth: (W * 0.88) + "px", textAlign: "center",
        background: "rgba(22, 26, 25, 0.86)", color: "#ffffff",
        fontSize: px(36) + "px", fontWeight: 700, lineHeight: 1.24,
        padding: `${px(12)}px ${px(30)}px`, borderRadius: px(16) + "px",
        borderBottom: `${px(4)}px solid #ffd466`, boxShadow: `0 ${px(8)}px ${px(24)}px rgba(0,0,0,.35)`
      });
      ui.appendChild(hb);
    }
    if (Array.isArray(spec.stat_pills) && spec.stat_pills.length) {
      const spw = document.createElement("div");
      spw.className = "a sans";
      spw.id = "stat_pills";
      Object.assign(spw.style, {
        left: "50%", top: (H * (portrait ? 0.69 : 0.72)) + "px", transform: "translateX(-50%)",
        display: "flex", gap: px(14) + "px", justifyContent: "center", flexWrap: "nowrap"
      });
      spec.stat_pills.slice(0, 2).forEach((st, idx) => {
        const pill = document.createElement("div");
        pill.textContent = st;
        Object.assign(pill.style, {
          background: idx === 0 ? "rgba(22, 68, 58, 0.92)" : "rgba(184, 42, 34, 0.92)",
          color: "#ffffff", fontSize: px(24) + "px", fontWeight: 700, whiteSpace: "nowrap",
          padding: `${px(8)}px ${px(20)}px`, borderRadius: px(28) + "px",
          boxShadow: `0 ${px(4)}px ${px(14)}px rgba(0,0,0,.28)`
        });
        spw.appendChild(pill);
      });
      ui.appendChild(spw);
    }
    // headline text at the top of the scene ("3 months." with icons popping in)
    if (spec.headline && spec.headline.text) {
      const d = document.createElement("div");
      d.className = "a bnserif";
      d.id = "headline";
      const icons = (spec.headline.icons || []).map((n, i) =>
        `<span class="hi" data-i="${i}" style="display:inline-block;margin:0 ${px(6)}px">${FS.icon(n, px(56), P.accent)}</span>`).join("");
      d.innerHTML = (icons ? `<div style="margin-bottom:${px(12)}px">${icons}</div>` : "") +
        `<div class="ht">${highlight(spec.headline.text, spec.headline.highlight)}</div>`;
      Object.assign(d.style, { left: "50%", top: px(portrait ? 220 : 150) + "px", transform: "translateX(-50%)", width: (W * 0.86) + "px",
        textAlign: "center", color: dark ? "#f4ecdd" : P.ink, fontWeight: 600, lineHeight: 1.3 });
      ui.appendChild(d);
      fit(d.querySelector(".ht"), W * 0.86, px(200), px(spec.headline.size || 74), px(30));
    }
    // caption card
    if (spec.caption && spec.caption.text) {
      const c = document.createElement("div");
      c.className = "a sans";
      c.id = "cap";
      const sp = spec.caption.speaker ? `<div style="font-size:${px(24)}px;font-weight:600;color:${P.accent};opacity:.9;margin-bottom:${px(2)}px;line-height:1.2">• ${esc(spec.caption.speaker)}</div>` : "";
      const q = spec.caption.speaker || spec.caption.quote;
      if (q) spec.caption.text = String(spec.caption.text).trim().replace(/^["“”'‘’]+|["“”'‘’]+$/g, "");
      const hasWordTiming = Array.isArray(spec.words) && spec.words.length > 0 && spec.kinetic_words !== false;
      const capHtml = hasWordTiming
        ? String(spec.caption.text).split(/(\s+)/).map((tok) => {
            if (!tok.trim()) return tok;
            const isHl = (spec.caption.highlight || []).some((h) => h && tok.includes(h.split(/\s+/)[0]));
            return `<span class="kw${isHl ? " hl" : ""}" style="display:inline-block;transition:none">${esc(tok)}</span>`;
          }).join("")
        : highlight(spec.caption.text, spec.caption.highlight);
      c.innerHTML = sp + `<div class="ct">${q ? "“" : ""}${capHtml}${q ? "”" : ""}</div>`;
      const style = spec.caption_style || "pill";
      if (style === "pill") {
        // v8 Cinema Drama compact floating charcoal pill (gold accent highlights, crisp legibility over any scene)
        ui.style.setProperty("--accent", "#ffd466");
        Object.assign(c.style, {
          left: "50%", transform: "translateX(-50%)", maxWidth: (W * (portrait ? 0.86 : 0.68)) + "px",
          textAlign: "center", color: "#f9f6ef", fontWeight: 700, lineHeight: 1.32,
          padding: `${px(15)}px ${px(30)}px`, borderRadius: px(28) + "px",
          background: "rgba(20, 24, 22, 0.88)", border: `${px(2)}px solid rgba(255,255,255,0.12)`,
          boxShadow: `0 ${px(8)}px ${px(26)}px rgba(0,0,0,.36)`,
          top: (H * (portrait ? 0.79 : 0.83)) + "px", width: "max-content"
        });
      } else {
        Object.assign(c.style, {
          left: "50%", transform: "translateX(-50%)", maxWidth: (W * (portrait ? 0.86 : 0.7)) + "px",
          textAlign: "center", color: cardInk, fontWeight: 600, lineHeight: 1.38, padding: `${px(20)}px ${px(36)}px`,
          borderRadius: px(22) + "px", background: P.card, boxShadow: `0 ${px(6)}px ${px(24)}px rgba(60,40,20,.13)`,
          top: (H * (portrait ? 0.775 : 0.82)) + "px", width: "max-content"
        });
        if (style === "plain") Object.assign(c.style, { background: "transparent", boxShadow: "none" });
      }
      ui.appendChild(c);
      const ct = c.querySelector(".ct");
      ct.style.maxWidth = (W * (portrait ? 0.74 : 0.6)) + "px";
      fit(ct, W * (portrait ? 0.74 : 0.6), px(150), px(spec.caption.size || 44), px(26));
      c.style.top = (H * (portrait ? 0.80 : 0.86) - c.offsetHeight / 2) + "px";
    }
    // in-world speech / thought bubble (positioned each frame)
    if (spec.bubble && (spec.bubble.text || (spec.bubble.icons || []).length)) {
      const b = document.createElement("div");
      b.className = "a sans";
      b.id = "bubble";
      const ic = (spec.bubble.icons || []).map((n) => `<span style="display:inline-block;margin:0 ${px(7)}px">${FS.icon(n, px(40), cardInk)}</span>`).join("");
      const lines = spec.bubble.lines ? Array.from({ length: spec.bubble.lines }, (_, i) =>
        `<div style="height:${px(10)}px;width:${[100, 82, 64][i % 3]}%;background:${P.accent};opacity:.75;border-radius:${px(6)}px;margin:${px(9)}px auto"></div>`).join("") : "";
      b.innerHTML = `<div class="bt">${ic}${spec.bubble.text ? `<span>${highlight(spec.bubble.text, spec.bubble.highlight)}</span>` : ""}${lines}</div>`;
      Object.assign(b.style, { background: P.card, color: cardInk, fontWeight: 600, lineHeight: 1.3, textAlign: "center",
        padding: `${px(16)}px ${px(26)}px`, borderRadius: px(18) + "px", fontSize: px(36) + "px",
        boxShadow: `0 ${px(4)}px ${px(16)}px rgba(60,40,20,.16)`, width: "max-content", maxWidth: (W * 0.5) + "px",
        minWidth: spec.bubble.lines ? px(220) + "px" : "auto" });
      const tail = document.createElement("div");
      tail.className = "a";
      Object.assign(tail.style, { width: px(26) + "px", height: px(26) + "px", background: P.card, transform: "rotate(45deg)",
        left: `calc(50% - ${px(13)}px)`, bottom: -px(10) + "px", borderRadius: px(4) + "px" });
      if (spec.bubble.kind === "thought") {
        tail.style.borderRadius = "50%"; tail.style.width = tail.style.height = px(18) + "px"; tail.style.bottom = -px(26) + "px";
      }
      b.appendChild(tail);
      ui.appendChild(b);
      fit(b.querySelector(".bt"), W * 0.5, px(170), px(36), px(22));
    }
    // stamp ("40 minutes late")
    if (spec.stamp && spec.stamp.text) {
      const s = document.createElement("div");
      s.className = "a sans";
      s.id = "stamp";
      s.textContent = spec.stamp.text;
      Object.assign(s.style, { color: P.accent, border: `${px(6)}px solid ${P.accent}`, borderRadius: px(14) + "px",
        padding: `${px(4)}px ${px(26)}px`, fontWeight: 700, fontSize: px(58) + "px", whiteSpace: "nowrap",
        left: (W * (spec.stamp.x || 0.5)) + "px", top: (H * (spec.stamp.y || 0.58)) + "px", background: "rgba(255,250,240,.35)" });
      ui.appendChild(s);
    }
    // thumbnail headline - "pop" style: huge outlined words, a yellow key word, an optional badge and arrow
    if (spec.thumb && spec.thumb.text && spec.thumb.style === "pop") {
      const th = spec.thumb, side = th.side || "left";
      const t = document.createElement("div");
      t.className = "a sans";
      t.id = "thumb";
      const bw = W * (th.width || 0.52);
      const hlc = th.hl_color || "#ffd23f";
      const latin = !/[\u0980-\u09ff]/.test(th.text);
      t.innerHTML = (th.badge ? `<div style="display:inline-block;background:${th.badge_color || "#e23b2e"};color:#fff;font-size:${px(54)}px;font-weight:700;padding:${px(4)}px ${px(26)}px;border-radius:${px(12)}px;transform:rotate(-3deg);margin-bottom:${px(14)}px;box-shadow:0 ${px(6)}px 0 rgba(0,0,0,.35)">${esc(th.badge)}</div><br>` : "") +
        `<div class="tt" style="${latin ? "text-transform:uppercase;letter-spacing:-0.01em;" : ""}">${highlight(th.text, th.highlight).replace(/class="hl"/g, `style="color:${hlc}"`)}</div>`;
      Object.assign(t.style, { width: bw + "px", left: (side === "left" ? W * 0.035 : W * (0.965 - (th.width || 0.52))) + "px", top: H * 0.07 + "px",
        color: "#ffffff", fontWeight: 700, lineHeight: 1.02, textAlign: side === "left" ? "left" : "right" });
      const tt = t.querySelector(".tt");
      Object.assign(tt.style, { WebkitTextStroke: `${px(14)}px #111`, paintOrder: "stroke fill", textShadow: `0 ${px(10)}px 0 rgba(0,0,0,.55)` });
      ui.appendChild(t);
      fit(tt, bw, H * 0.62, px(th.size || 190), px(60));
      if (th.vs) {   // a big VS badge between the two faces
        const v = document.createElement("div");
        v.className = "a sans";
        v.textContent = th.vs === true ? "VS" : th.vs;
        Object.assign(v.style, { left: (W * (th.vs_x || 0.5) - px(95)) + "px", top: (H * (th.vs_y || 0.5) - px(95)) + "px", width: px(190) + "px", height: px(190) + "px",
          borderRadius: "50%", background: "#e23b2e", color: "#fff", fontSize: px(96) + "px", fontWeight: 800, display: "flex", alignItems: "center", justifyContent: "center",
          border: `${px(10)}px solid #fff`, boxShadow: `0 0 0 ${px(8)}px #111, 0 ${px(14)}px ${px(30)}px rgba(0,0,0,.5)`, transform: "rotate(-8deg)" });
        ui.appendChild(v);
      }
      if (th.mark) {  // a huge "?" or "!" sticker
        const m = document.createElement("div");
        m.className = "a sans";
        m.textContent = th.mark;
        Object.assign(m.style, { left: (W * (th.mark_x || 0.5)) + "px", top: (H * (th.mark_y || 0.3)) + "px", color: hlc, fontSize: px(th.mark_size || 330) + "px", fontWeight: 800,
          lineHeight: 1, WebkitTextStroke: `${px(16)}px #111`, paintOrder: "stroke fill", textShadow: `0 ${px(12)}px 0 rgba(0,0,0,.5)`, transform: "rotate(12deg)" });
        ui.appendChild(m);
      }
      if (th.tags) th.tags.forEach((tg) => {  // small labels (clamped clear of YouTube's bottom-right duration badge)
        const d = document.createElement("div");
        d.className = "a sans";
        d.textContent = tg.text;
        const safeX = (tg.x > 0.72 && tg.y > 0.74) ? 0.68 : tg.x;
        const safeY = (tg.x > 0.72 && tg.y > 0.74) ? 0.70 : tg.y;
        Object.assign(d.style, { left: (W * safeX) + "px", top: (H * safeY) + "px", background: tg.color || "#111", color: "#fff", fontSize: px(tg.size || 64) + "px", fontWeight: 800,
          padding: `${px(5)}px ${px(24)}px`, borderRadius: px(12) + "px", transform: `translateX(-50%) rotate(${tg.rot || -4}deg)`, border: `${px(5)}px solid #fff`,
          boxShadow: `0 ${px(10)}px 0 rgba(0,0,0,.45)`, whiteSpace: "nowrap" });
        ui.appendChild(d);
      });
      if (th.arrow) {
        const a = document.createElement("div");
        a.className = "a";
        const aw = px(230), ah = px(150), r = t.getBoundingClientRect();
        const ax = side === "left" ? Math.min(W * 0.52, r.left + r.width * 0.55) : Math.max(W * 0.3, r.right - r.width * 0.55 - aw);
        Object.assign(a.style, { left: ax + "px", top: Math.min(H * 0.68, r.bottom + px(4)) + "px", width: aw + "px", height: ah + "px" });
        const flip = side === "left" ? "" : "transform:scaleX(-1)";
        a.innerHTML = `<svg viewBox="0 0 230 150" width="${aw}" height="${ah}" style="${flip}"><path d="M14,20 Q120,10 170,100" fill="none" stroke="#111" stroke-width="30" stroke-linecap="round"/>` +
          `<path d="M14,20 Q120,10 170,100" fill="none" stroke="${hlc}" stroke-width="18" stroke-linecap="round"/>` +
          `<path d="M130,96 L190,140 L200,64 Z" fill="${hlc}" stroke="#111" stroke-width="8" stroke-linejoin="round"/></svg>`;
        ui.appendChild(a);
      }
    } else
    // thumbnail headline (big bold text on a card)
    if (spec.thumb && spec.thumb.text) {
      const t = document.createElement("div");
      t.className = "a sans";
      t.id = "thumb";
      const side = spec.thumb.side || "left";
      const bw = portrait ? W * 0.88 : W * 0.5;
      t.innerHTML = `<div class="tt">${highlight(spec.thumb.text, spec.thumb.highlight)}</div>`;
      Object.assign(t.style, { width: bw + "px", left: (portrait ? (W - bw) / 2 : side === "left" ? W * 0.04 : W * 0.46) + "px",
        top: (portrait ? H * 0.08 : H * 0.12) + "px", padding: `${px(28)}px ${px(36)}px`, background: P.card, borderRadius: px(28) + "px",
        boxShadow: `0 ${px(10)}px ${px(30)}px rgba(40,25,10,.25)`, color: P.ink, fontWeight: 700, lineHeight: 1.12,
        border: `${px(6)}px solid ${P.ink}`, transform: `rotate(${side === "left" ? -2 : 2}deg)` });
      ui.appendChild(t);
      fit(t.querySelector(".tt"), bw - px(72), portrait ? H * 0.3 : H * 0.62, px(portrait ? 120 : 150), px(40));
    }
    // name tags above characters ("Rafi", "Grandpa", "Senator Marcus") - shown the first time we meet someone
    (spec.actors || []).forEach((a, i) => {
      if (!a.label) return;
      const l = document.createElement("div");
      l.className = "a sans lbl";
      l.dataset.i = i;
      l.textContent = a.label;
      Object.assign(l.style, { background: spec.label_bg || "#1f4b3e", color: "#f4e6c4", fontWeight: 700, fontSize: px(30) + "px",
        padding: `${px(6)}px ${px(18)}px`, borderRadius: px(10) + "px", whiteSpace: "nowrap", boxShadow: `0 ${px(4)}px ${px(12)}px rgba(0,0,0,.18)` });
      ui.appendChild(l);
    });
    FS.gfx.build(spec, ui, { W, H, P: Object.assign({}, P, { ink: cardInk, inkSoft: FS.util.lum(cardInk) < 0.5 ? "#6b625a" : "#cfc6b8" }), portrait, px, dark });
  }

  function uiAt(t, cam) {
    const D = spec.duration;
    const fadeOut = spec.fade_out_ui === false ? 1 : 1 - prog(t, D - 0.12, 0.12, "lin");
    const hdr = $("hdr");
    if (hdr) hdr.style.opacity = spec.channel_fade ? prog(t, 0, 0.5) : 1;
    const tag = $("tag");
    if (tag) tag.style.opacity = spec.tag_fade ? prog(t, 0.1, 0.4) : 1;
    const hd = $("headline");
    if (hd) {
      const st = spec.headline.at || 0.15;
      const k = prog(t, st, 0.5);
      hd.style.opacity = k * fadeOut;
      hd.style.transform = `translateX(-50%) translateY(${f((1 - k) * px(24))}px)`;
      hd.querySelectorAll(".hi").forEach((n) => {
        const i = +n.dataset.i, kk = prog(t, st + 0.25 + i * 0.35, 0.45, "back");
        n.style.transform = `scale(${f(kk)})`;
        n.style.opacity = clamp(kk * 2);
      });
    }
    const cap = $("cap");
    if (cap) {
      const st = spec.caption.at || 0.05;
      const k = prog(t, st, 0.3);
      cap.style.opacity = k * fadeOut;
      cap.style.transform = `translateX(-50%) translateY(${f((1 - k) * px(18))}px)`;
      if (Array.isArray(spec.words) && spec.words.length) {
        const kws = cap.querySelectorAll(".kw");
        if (kws.length) {
          let activeIdx = -1;
          for (let wi = 0; wi < spec.words.length; wi++) {
            if (t >= spec.words[wi][0] - 0.04 && t <= spec.words[wi][1] + 0.08) { activeIdx = wi; break; }
          }
          kws.forEach((el, idx) => {
            const on = idx === activeIdx;
            el.style.transform = on ? "scale(1.08)" : "scale(1)";
            if (!el.classList.contains("hl")) el.style.color = on ? "#ffe28a" : "";
          });
        }
      }
    }
    const b = $("bubble");
    if (b) {
      const a = actorById(spec.bubble.actor) || (spec.actors || [])[0];
      const st = spec.bubble.at != null ? spec.bubble.at : 0.25;
      const k = prog(t, st, 0.4, "back");
      if (a) {
        const hx = a._x + a._facing * 40, hy = FS.rig.headY(a) - 120 * (a.scale || 1);
        const [sx, sy] = FS.worldToScreen(hx, hy, cam);
        const bw = b.offsetWidth, bh = b.offsetHeight;
        const x = clamp(sx - bw / 2, px(24), W - bw - px(24)), y = Math.max(px(portrait ? 230 : 140), sy - bh);
        b.style.left = x + "px";
        b.style.top = y + "px";
      }
      b.style.opacity = clamp(k * 1.5) * fadeOut;
      b.style.transform = `scale(${f(0.6 + 0.4 * k)})`;
      b.style.transformOrigin = "50% 100%";
    }
    const s = $("stamp");
    if (s) {
      const st = spec.stamp.at != null ? spec.stamp.at : Math.min(1.0, D * 0.45);
      const k = prog(t, st, 0.28, "in");
      s.style.opacity = t < st ? 0 : clamp(k * 3);
      s.style.transform = `translate(-50%,-50%) rotate(-6deg) scale(${f(lerp(2.4, 1, k))})`;
    }
    document.querySelectorAll("#ui .lbl").forEach((l) => {
      const a = (spec.actors || [])[+l.dataset.i];
      if (!a) return;
      const k = FS.rig.resolve(a).scale;
      const [sx, sy] = FS.worldToScreen(a._xNow != null ? a._xNow : a._x, FS.rig.headY(a) - 120 * k, cam);
      const kk = prog(t, 0.15, 0.35, "back");
      const minTop = px(portrait ? (spec.tag ? 230 : 200) : (spec.tag ? 160 : 110));
      const lw = l.offsetWidth, lh = l.offsetHeight;
      if (sy - lh >= minTop) {
        // room above the head: centred over it
        l.style.left = clamp(sx - lw / 2, px(16), W - lw - px(16)) + "px";
        l.style.top = (sy - lh) + "px";
      } else {
        // close shot: no room above the head - put the tag beside the face so it never covers it
        const xNow = a._xNow != null ? a._xNow : a._x, hy = FS.rig.headY(a) - 40 * k;
        const [cx, cy] = FS.worldToScreen(xNow, hy, cam);
        const [ex] = FS.worldToScreen(xNow + 80 * k, hy, cam);
        const half = Math.abs(ex - cx) + px(18);
        let x = cx + half;
        if (x + lw > W - px(16)) x = cx - half - lw;
        l.style.left = clamp(x, px(16), W - lw - px(16)) + "px";
        l.style.top = clamp(cy - lh / 2, minTop, H - lh - px(16)) + "px";
      }
      l.style.opacity = clamp(kk * 1.5) * fadeOut;
      l.style.transform = `scale(${f(0.7 + 0.3 * kk)})`;
    });
    FS.gfx.seek(t, spec, { W, H, P, portrait, px });
  }

  // ------------------------------------------------------------------ battle layers
  function battleFar(B, ctx) {
    const T = ctx.T, G = FS.GROUND;
    let s = "";
    if (B.far) {
      for (let row = 0; row < 3; row++) {
        const y = G - 330 + row * 26, n = 46, sc = 0.55 + row * 0.12;
        for (let i = 0; i < n; i++) {
          const side = i < n / 2 ? 0 : 1, x = -500 + i * (3000 / n) + ((i * 29 + row * 13) % 30), bob = Math.sin(T * 7 + i * 1.7 + row) * 2;
          const c = shade(B.colors[side], 0.25 - row * 0.08), dir = side ? -1 : 1;
          s += S.g(S.circ(0, -40, 7, "#6b5a4e") + S.rect(-7, -33, 14, 26, c, { rx: 4 }) + S.rect(-6, -8, 5, 10, "#4a3f38") + S.rect(1, -8, 5, 10, "#4a3f38") +
            (B.weapon === "gun" ? S.line(4 * dir, -26, 22 * dir, -34, "#3a3430", 3) : S.line(6 * dir, -10, 14 * dir, -76, "#5a4a3e", 2.4) + S.path(`M${14 * dir},-76 l-3,8 l6,0 Z`, "#9aa1a7")),
            { transform: `translate(${f(x)},${f(y + bob)}) scale(${f(sc)})`, opacity: 0.62 + row * 0.12 });
        }
        if (B.banners) for (let i = 0; i < 6; i++) {
          const side = i < 3 ? 0 : 1, x = -200 + i * 480 + row * 60, w = Math.sin(T * 3 + i);
          if (row !== 1) continue;
          s += S.line(x, y - 20, x, y - 150, "#4a3a30", 4) +
            S.path(`M${x},${y - 150} Q${f(x + 30)},${f(y - 160 + w * 6)} ${f(x + 62)},${f(y - 148 + w * 8)} L${f(x + 62)},${f(y - 110 + w * 8)} Q${f(x + 30)},${f(y - 122 + w * 6)} ${x},${y - 112} Z`,
              B.colors[side], { stroke: shade(B.colors[side], -0.35), "stroke-width": 2 });
        }
      }
      // dust haze over the far army
      s += S.rect(-1200, G - 380, 4400, 120, "#d9c7a8", { opacity: 0.18 });
    }
    return s;
  }
  function battleNear(B, ctx) {
    const T = ctx.T, G = FS.GROUND;
    let s = "";
    if (B.arrows) for (let i = 0; i < 7; i++) {
      const per = 2.2 + (i % 3) * 0.4, k = ((T + i * 0.37) % per) / per, dir = i % 2 ? -1 : 1;
      const x0 = dir > 0 ? -200 + i * 90 : 2200 - i * 90, x = x0 + dir * k * 1600, y = G - 760 + i * 30 - Math.sin(k * Math.PI) * 220;
      const ang = Math.atan2(-Math.cos(k * Math.PI) * 220 * Math.PI, dir * 1600) * 180 / Math.PI;
      s += S.g(S.line(-34, 0, 30, 0, "#4a3a30", 3) + S.path("M30,-5 L42,0 L30,5 Z", "#7c838a") + S.path("M-34,0 l-8,-6 M-34,0 l-8,6", "none", { stroke: "#efe6d2", "stroke-width": 3 }),
        { transform: `translate(${f(x)},${f(y)}) rotate(${f(ang)}) scale(${dir},1)` });
    }
    if (B.dust) for (let i = 0; i < 9; i++) {
      const per = 1.8 + (i % 4) * 0.3, k = ((T + i * 0.53) % per) / per, x = 200 + i * 190 + ((i * 47) % 70);
      s += S.ell(x + k * 30, G - 70 - (i % 3) * 30 - k * 40, 30 + k * 70, 14 + k * 30, "#cdb994", { opacity: (1 - k) * 0.4 });
    }
    return s;
  }

  // ------------------------------------------------------------------ build / seek
  FS.build = function (s) {
    spec = s;
    W = s.W; H = s.H; portrait = H >= W;
    P = FS.palette(s.palette || "warm_paper");
    if (s.colors) Object.assign(P, s.colors);
    FS.P = P;
    FS.STYLE_MODE = s.style_mode || "lineless";
    FS.ASSETS = s.assets || {};
    FS.W = W; FS.H = H; FS.portrait = portrait;
    s.duration = Math.max(0.2, s.duration || 3);
    s.t0 = s.t0 || 0;
    const stage = $("stage");
    stage.style.width = W + "px";
    stage.style.height = H + "px";
    stage.style.background = P.bg;
    const world = $("world");
    world.setAttribute("width", W);
    world.setAttribute("height", H);
    // place actors (slots -> world x)
    const SLOTS = { far_left: 560, left: 770, center_left: 880, center: 1000, center_right: 1120, right: 1230, far_right: 1440,
                    off_left: 250, off_right: 1750 };
    const setInfo = FS.sets.info((s.set || {}).name || "paper");
    (s.actors || []).forEach((a, i) => {
      a._x = typeof a.x === "number" ? a.x : (setInfo.slots && setInfo.slots[a.slot]) || SLOTS[a.slot] || 760 + i * 480;
      if (a.walk_to != null) a._x2 = typeof a.walk_to === "number" ? a.walk_to : (SLOTS[a.walk_to] || a._x);
      const others = s.actors.filter((b) => b !== a);
      let face = a.facing;
      if (face !== "left" && face !== "right") {
        const ox = others.length ? others.reduce((m, b) => m + (typeof b.x === "number" ? b.x : SLOTS[b.slot] || 1000), 0) / others.length : 1000;
        face = ox >= a._x ? "right" : "left";
        if (a.walk_to != null) face = (a._x2 >= a._x) ? "right" : "left";
      }
      a._facing = face === "left" ? -1 : 1;
      a._seed = hash(a.id || "a" + i);
      // where this person looks: towards the speaker, else towards the others
      const talker = others.find((b) => b.talk);
      const tx = talker ? (typeof talker.x === "number" ? talker.x : SLOTS[talker.slot] || 1000) : null;
      a._gaze = a.talk || tx == null ? 0 : (tx > a._x ? 1 : -1);
      if (a.pose === "sit" && !a.seat) a.seat = setInfo.seat || "stool";
      if (a.pose === "sit" && setInfo.seatY) a._seatY = setInfo.seatY;
      // space and underwater: people float instead of standing
      if (setInfo.float && (!a.pose || a.pose === "stand") && !(FS.animals && FS.animals.is(a))) a.pose = "float";
    });
    // riders sit on their horse / camel / dragon
    (s.actors || []).forEach((a) => {
      if (!a.ride) return;
      const m = (s.actors || []).find((b) => b.id === a.ride && FS.animals && FS.animals.is(b));
      if (!m) { a.ride = null; return; }
      m._saddle = true;
      a.pose = "ride";
      a._facing = m._facing;
      const k = (FS.rig.resolve(a).scale) || 1;
      a._rideY = FS.animals.saddle(m) / k;
      a.depth = (m.depth || 0) + 0.5;
      a._x = m._x;
      if (m._x2 != null) a._x2 = m._x2;
    });
    // DEPTH PLANES for props (v6): every prop gets the right layer from what it is, unless the plan says otherwise.
    // Wall things are pushed back (smaller, higher) and spread out so they never overlap; floor furniture stands behind
    // the people; only bars / tape / lasers may be in front of them.
    const plane = (p) => (FS.lib && FS.lib.plane ? FS.lib.plane(p.kind) : "back");
    const tbl = setInfo.table;
    (s.props || []).forEach((p) => {
      const pl = plane(p);
      p._plane = pl;
      if (p.layer === "front" && pl !== "front" && !p.force_front) p.layer = pl === "table" && tbl ? "mid" : "back";
      if (!p.layer || p.layer === "mid") {
        if (pl === "front") p.layer = "front";
        else if (pl === "table") { if (tbl && p.on !== "floor") { p.on = "table"; p.layer = "mid"; } else p.layer = "back"; }
        else p.layer = "back";
      }
      if (pl === "wall" && p.layer === "back" && p.depth == null) p.depth = 0.8;
      else if (pl === "back" && p.layer === "back" && p.depth == null && !p.near) p.depth = 0.9;
    });
    // wall things: no two in the same spot
    const walls = (s.props || []).filter((p) => p._plane === "wall" && p.layer === "back").sort((p, q) => (p.x || 1000) - (q.x || 1000));
    for (let i = 1; i < walls.length; i++) {
      const px = typeof walls[i - 1].x === "number" ? walls[i - 1].x : 1000;
      if (typeof walls[i].x !== "number" || walls[i].x - px < 470) walls[i].x = px + 470;
    }
    // background crowds / armies / audiences (same recipe, small variations); several groups allowed
    spec._crowd = [];
    const groups = [].concat(s.crowd && s.crowd.count ? [s.crowd] : [], (s.crowds || []).filter((g) => g && g.count));
    groups.forEach((cr, gi) => {
      const n = Math.min(40, cr.count), rows = Math.max(1, Math.min(4, cr.rows || Math.ceil(n / 10)));
      const skins = ["brown", "tan", "medium", "fair", "deep", "light"];
      const tops = ["teal", "orange", "maroon", "mustard", "slate", "olive", "rust", "blue", "cream"];
      const x0 = cr.x0 != null ? cr.x0 : 250, x1 = cr.x1 != null ? cr.x1 : 1750;
      const looks = cr.looks && cr.looks.length ? cr.looks : null;
      for (let i = 0; i < n; i++) {
        const row = i % rows, perRow = Math.ceil(n / rows), j = Math.floor(i / rows);
        const look = Object.assign({}, looks ? looks[i % looks.length] : (cr.look || {}));
        if (!cr.uniform && !looks) look.top_color = look.top_color && cr.same_color ? look.top_color : tops[(i * 7 + gi * 3) % tops.length];
        if (!(FS.animals && FS.animals.info(look.species))) look.skin = (cr.look || {}).skin && cr.same_skin ? cr.look.skin : skins[(i * 5 + gi) % skins.length];
        if (!looks && !cr.uniform && look.gender !== "female" && (i % 3 === 1) && !look.hair) look.hair = ["short", "side_part", "curly", "buzz"][(i + gi) % 4];
        const xx = x0 + ((j + (row % 2) * 0.5) / Math.max(1, perRow - 1)) * (x1 - x0) + (((i * 37) % 23) - 11);
        const face = cr.facing === "mixed" ? (i % 2 ? -1 : 1) : cr.facing === "left" ? -1 : cr.facing === "center" ? (xx < 1000 ? 1 : -1) : 1;
        // v7 3-Tier BACKGROUND_NPC discipline: whitelisted calm ambient actions, far-plane enforcement, focal head clearance
        const rawAct = Array.isArray(cr.action) ? cr.action[i % cr.action.length] : (cr.action || "idle");
        const CALM_NPC = new Set(["idle", "walk", "nod", "drink", "read", "sit", "march"]);
        const act = CALM_NPC.has(rawAct) ? rawAct : "idle";
        const holds = Array.isArray(cr.holds) ? cr.holds[i % cr.holds.length] : null;
        // Horizontal clearance: nudge static NPCs out of focal actors' head zones so they never sprout behind speakers' heads
        let safeX = xx;
        const focalXs = (s.actors || []).map((fa) => fa._x);
        for (const fx of focalXs) {
          if (Math.abs(safeX - fx) < 145) safeX = safeX < fx ? fx - 165 : fx + 165;
        }
        // Forbid front-layer crowds from blocking main actors (unless explicitly forced by a battle scene)
        const safeLayer = (cr.layer === "front" && !s.battle) ? "back" : (cr.layer || "back");
        const npcScale = clamp((cr.scale || 0.56) * (1 - row * 0.08), 0.42, 0.72);
        const m = { a: { id: `crowd${gi}_${i}`, look, view: Array.isArray(cr.views) ? cr.views[i % cr.views.length] : (cr.view || "three_quarter"), _gaze: 0, _x: safeX, _facing: face,
                         _seed: 1000 + i * 37 + gi * 501, pose: Array.isArray(cr.poses) ? cr.poses[i % cr.poses.length] : (cr.pose || "stand"),
                         action: act, expression: "neutral", hold: holds || cr.hold, hold2: cr.hold2,
                         tier: "BACKGROUND_NPC", _isNPC: true,
                         scale: npcScale, _noShadow: safeLayer !== "mid" },
                    dy: Math.max(115, (cr.dy != null ? cr.dy : 155) + row * (cr.row_gap || 80)),
                    op: Math.min(cr.opacity || 0.9, 0.88), layer: safeLayer,
                    blur: Math.max(cr.blur || 0, safeLayer === "back" ? 1.5 : 0.8),
                    desat: true, gi };
        // Calm 0.5x ambient walking pace with wrap-around
        const walker = cr.motion === "walk" ? (cr.walk_every ? i % cr.walk_every === 0 : true) : act === "walk" && cr.motion !== "still";
        if (walker) {
          const dir = cr.facing === "left" ? -1 : cr.facing === "right" ? 1 : (i % 2 ? -1 : 1);
          m.a.action = "walk"; m.a.view = "side"; m.a._facing = dir;
          m.walk = { v: dir * (cr.speed || 55) * 0.55 * (0.75 + ((i * 13) % 10) / 20), lo: x0 - 260, hi: x1 + 260, x: safeX };
        }
        spec._crowd.push(m);
      }
    });
    // battles: fighting pairs behind the heroes, a charging line further back, a far army with banners, arrows, dust
    spec._battle = null;
    if (s.battle) {
      const B = s.battle, pairs = Math.max(1, Math.min(6, B.pairs || 3));
      const xs = [];
      for (let i = 0; i < pairs; i++) xs.push(260 + (i + 0.5) * (1480 / pairs) + ((i * 53) % 60) - 30);
      xs.forEach((x, i) => {
        const dy = 70 + (i % 2) * 34, sc = 0.66 - (i % 2) * 0.06;
        const ally = { id: `bA${i}`, look: Object.assign({}, B.ally.look || {}), view: "side", _x: x - 62, _facing: 1, _seed: 3000 + i * 71, pose: "stand",
                       action: i % 2 ? "block" : "attack", hold: B.ally.hold, hold2: B.ally.hold2, scale: sc, _noShadow: true, expression: "angry" };
        const enemy = { id: `bE${i}`, look: Object.assign({}, B.enemy.look || {}), view: "side", _x: x + 62, _facing: -1, _seed: 4000 + i * 97, pose: "stand",
                        action: i % 2 ? "attack" : "block", hold: B.enemy.hold, hold2: B.enemy.hold2, scale: sc, _noShadow: true, expression: "angry" };
        if (ally.look.skin == null) ally.look.skin = ["tan", "brown", "medium", "fair"][i % 4];
        if (enemy.look.skin == null) enemy.look.skin = ["fair", "light", "tan", "medium"][i % 4];
        spec._crowd.push({ a: ally, dy, op: 1 }, { a: enemy, dy, op: 1 });
      });
      const line = Math.max(0, Math.min(12, B.charge == null ? 8 : B.charge));
      for (let i = 0; i < line; i++) {
        const side = i % 2 ? B.enemy : B.ally, x = 120 + (i + 0.5) * (1760 / line);
        spec._crowd.push({ a: { id: `bC${i}`, look: Object.assign({ skin: ["tan", "fair", "brown", "medium"][i % 4] }, side.look || {}), view: "side", _x: x,
                                _facing: i % 2 ? -1 : 1, _seed: 5000 + i * 41, pose: "stand", action: i % 3 === 0 ? "attack" : "run", hold: side.hold, hold2: side.hold2,
                                scale: 0.44, _noShadow: true, expression: "angry" }, dy: 205 + (i % 3) * 14, op: 0.95 });
      }
      spec._battle = { colors: [B.ally.color || (B.ally.look || {}).top_color || "#8f2f2f", B.enemy.color || (B.enemy.look || {}).top_color || "#3f4f6f"],
                       banners: B.banners !== false, arrows: B.arrows !== false, dust: B.dust !== false, far: B.far !== false, weapon: B.far_weapon || "spear" };
    }
    spec._crowd.sort((p, q) => q.dy - p.dy);
    spec._cam = cameraPlan();
    if (!noiseURL) noiseURL = makeNoise();
    const grade = $("grade");
    Object.assign(grade.style, { width: W + "px", height: H + "px", left: 0, top: 0, pointerEvents: "none" });
    const fade = $("fade");
    Object.assign(fade.style, { width: W + "px", height: H + "px", left: 0, top: 0, background: s.fade_color || P.bg, opacity: 0 });
    // v9 Persistent SVG DOM scaffolding (avoids re-parsing static story backgrounds 30x/sec)
    const worldEl = $("world");
    worldEl.innerHTML = `<defs><filter id="v8_papercut" x="-12%" y="-12%" width="124%" height="124%"><feDropShadow dx="2" dy="4" stdDeviation="3.5" flood-color="#1e140e" flood-opacity="0.16"/></filter></defs><g id="fs-bg-far"></g><g id="fs-bg-mid"></g><g id="fs-dyn"></g>`;
    const sBgMap = (FS.ASSETS && FS.ASSETS.story_backgrounds) || {};
    const sBg = (!s.bg_color && s.bg_asset_id && sBgMap[s.bg_asset_id]) ? sBgMap[s.bg_asset_id] : null;
    spec._cachedStoryBg = false;
    if (sBg && !s.insert && !s.backdrop && !(typeof s.dof === "number" && s.dof > 0)) {
      const farNode = $("fs-bg-far"), midNode = $("fs-bg-mid");
      if (farNode && midNode) {
        farNode.innerHTML = sBg.image_uri
          ? `<image href="${esc(sBg.image_uri)}" x="-200" y="150" width="2400" height="1350" preserveAspectRatio="xMidYMid slice"/>`
          : (sBg.layers && sBg.layers.bg_far) || "";
        midNode.innerHTML = (sBg.layers && sBg.layers.bg_mid) || "";
        spec._cachedStoryBg = true;
      }
    }
    buildUI();
    FS.seek(0);
  };

  /** weather particles inside the current camera view (world space) */
  function weather(kind, cam, T) {
    const x0 = cam.cx - cam.w / 2, y0 = cam.cy - cam.h / 2, w = cam.w, h = cam.h;
    let out = "";
    const r = rng(77);
    const z = cam.w / (FS.portrait ? 840 : 1500);  // particle size follows the zoom
    const n = { rain: 90, snow: 70, embers: 40, leaves: 18, fireflies: 30, sandstorm: 80, petals: 24, bubbles: 30 }[kind] || 0;
    for (let i = 0; i < n; i++) {
      const px = r(), sp = 0.6 + r() * 0.8, ph = r();
      if (kind === "rain") { const yy = y0 + (((T * 1.6 * sp + ph) % 1) * h), xx = x0 + ((px * w + T * 60) % w); out += S.line(xx, yy, xx - 12 * z, yy + 50 * z, "#cfe0f0", 3 * z, { opacity: 0.55 }); }
      else if (kind === "snow") { const yy = y0 + (((T * 0.18 * sp + ph) % 1) * h), xx = x0 + px * w + Math.sin(T + i) * 30; out += S.circ(xx, yy, (4 + r() * 6) * z, "#ffffff", { opacity: 0.9 }); }
      else if (kind === "embers") { const yy = y0 + h - (((T * 0.2 * sp + ph) % 1) * h), xx = x0 + px * w + Math.sin(T * 2 + i) * 20; out += S.circ(xx, yy, (3 + r() * 4) * z, "#ffb04a", { opacity: 0.8 }); }
      else if (kind === "leaves" || kind === "petals") { const yy = y0 + (((T * 0.12 * sp + ph) % 1) * h), xx = x0 + ((px * w + T * 50 * sp) % w); out += S.ell(xx, yy, 12 * z, 6 * z, kind === "leaves" ? ["#c9773a", "#e2a43a", "#9a5a2a"][i % 3] : "#f2b8c8", { transform: `rotate(${f(T * 90 + i * 40)} ${f(xx)} ${f(yy)})` }); }
      else if (kind === "fireflies") { const xx = x0 + px * w + Math.sin(T * 0.7 + i) * 40, yy = y0 + h * (0.3 + 0.6 * ph) + Math.cos(T * 0.9 + i) * 30; out += S.circ(xx, yy, 5 * z, "#fff6a0", { opacity: 0.4 + 0.6 * Math.abs(Math.sin(T * 2 + i)) }); }
      else if (kind === "sandstorm") { const xx = x0 + ((px * w + T * 400 * sp) % w), yy = y0 + ph * h; out += S.line(xx, yy, xx + 60 * z, yy + 4 * z, "#e2c088", 3 * z, { opacity: 0.5 }); }
      else if (kind === "bubbles") { const yy = y0 + h - (((T * 0.15 * sp + ph) % 1) * h), xx = x0 + px * w; out += S.circ(xx, yy, (5 + r() * 8) * z, "none", { stroke: "#dff4ff", "stroke-width": 2 * z, opacity: 0.7 }); }
    }
    if (kind === "fog" || kind === "sandstorm") out += S.rect(x0, y0 + h * 0.35, w, h * 0.3, kind === "fog" ? "#ffffff" : "#e8c890", { opacity: 0.16 + 0.04 * Math.sin(T * 0.5) });
    if (kind === "storm" && Math.sin(T * 1.7) > 0.985) out += S.rect(x0, y0, w, h, "#ffffff", { opacity: 0.5 });
    if (kind === "storm") out += weather("rain", cam, T);
    return out;
  }

  /** bold single-colour backdrop with soft rays (thumbnails) */
  function thumbBackdrop(s, cam, T) {
    const x0 = cam.cx - cam.w, y0 = cam.cy - cam.h, c = s.bg_color;
    let o = S.rect(x0, y0, cam.w * 2, cam.h * 2, c);
    if (s.split_color) {   // two bold colours split by a jagged white lightning line (versus thumbnails)
      const cx = cam.cx + (s.split_dx || 0) * cam.w, top = cam.cy - cam.h / 2 - 40, bot = cam.cy + cam.h / 2 + 40, k = cam.w * 0.06;
      const zig = [[cx + k, top], [cx - k * 0.3, cam.cy - cam.h * 0.15], [cx + k * 0.5, cam.cy - cam.h * 0.1], [cx - k, bot]];
      o += S.poly([[cam.cx + cam.w, top], ...zig, [cam.cx + cam.w, bot]], s.split_color);
      o += S.path(`M${zig.map((p) => p.map(f).join(",")).join(" L")}`, "none", { stroke: "#ffffff", "stroke-width": f(cam.w * 0.014), "stroke-linejoin": "miter" });
      return o;
    }
    const cx = cam.cx + (s.ray_dx || 0) * cam.w, cy = cam.cy;
    for (let i = 0; i < 16; i++) {
      const a0 = (i / 16) * Math.PI * 2, a1 = a0 + Math.PI / 22, R = cam.w * 1.6;
      o += S.poly([[cx, cy], [cx + Math.cos(a0) * R, cy + Math.sin(a0) * R], [cx + Math.cos(a1) * R, cy + Math.sin(a1) * R]], shade(c, 0.12), { opacity: 0.5 });
    }
    return o;
  }

  const BOKEH = new Set(["market_street", "bazaar", "street", "event_hall", "shopping_mall", "rooftop", "city_1920s", "tea_stall", "restaurant", "stage",
                         "supermarket", "jewelry_shop", "night_alley", "renaissance_city", "village_home"]);
  FS.seek = function (t) {
    const s = spec;
    const T = t + s.t0;  // global time keeps blinking/breathing continuous across beats
    const cam = FS.cameraAt(t);
    const world = $("world");
    world.setAttribute("viewBox", `${f(cam.cx - cam.w / 2)} ${f(cam.cy - cam.h / 2)} ${f(cam.w)} ${f(cam.h)}`);
    const ctx = { t, T, P, cam, spec: s, frame: Math.round(t * FS.FPS) };
    const papercutDefs = `<defs><filter id="v8_papercut" x="-12%" y="-12%" width="124%" height="124%"><feDropShadow dx="2" dy="4" stdDeviation="3.5" flood-color="#1e140e" flood-opacity="0.16"/></filter></defs>`;
    // v8 Macro POV / Top-Down Story Insert Shot (takes full frame with subtle push-in)
    if (s.insert && s.insert.kind && FS.inserts && FS.inserts.draw) {
      const iCamW = portrait ? 1020 : 1780;
      const iCamH = (iCamW * H) / W;
      const zoomK = lerp(1.04, 0.96, prog(t, 0, s.duration, "sine"));
      const rw = iCamW * zoomK, rh = iCamH * zoomK;
      world.setAttribute("viewBox", `${f(1000 - rw / 2)} ${f(1000 - rh / 2)} ${f(rw)} ${f(rh)}`);
      let iOut = papercutDefs + FS.inserts.draw(s.insert, ctx);
      if (s.backdrop) {
        iOut = `<defs><filter id="bdb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="${f((3.2 * rw) / W)}"/></filter></defs><g filter="url(#bdb)">${iOut}</g>` +
          S.rect(0, 0, 2000, 2000, s.bg_dim_color || "#141012", { opacity: s.bg_dim || 0.42 });
      }
      world.innerHTML = iOut;
      const grade = $("grade");
      const vigA = typeof s.vignette_strength === "number" ? clamp(s.vignette_strength, 0.08, 0.38) : 0.16;
      grade.style.background = `radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 56%, rgba(30,20,14,${f(vigA)}) 100%), url(${noiseURL})`;
      world.style.filter = s.flashback ? "sepia(0.18) saturate(0.88) brightness(0.96)" : "none";
      uiAt(t, cam);
      const fade = $("fade");
      let fo = 0;
      if (s.fade_in) fo = Math.max(fo, 1 - prog(t, 0, 0.6, "io"));
      if (s.fade_out) fo = Math.max(fo, prog(t, s.duration - 0.6, 0.6, "io"));
      fade.style.opacity = fo;
      return;
    }
    const set = s.set || { name: "paper" };
    const storyBgMap = (FS.ASSETS && FS.ASSETS.story_backgrounds) || {};
    const storyBg = (!s.bg_color && s.bg_asset_id && storyBgMap[s.bg_asset_id]) ? storyBgMap[s.bg_asset_id] : null;
    // 2.5D subtle parallax offset based on camera drift from center
    const camDx = (cam.cx - 1000);
    // LAYER 0 & 1: Sky & Far Background (0.18x parallax)
    let out = "";
    if (s.bg_color) {
      out = thumbBackdrop(s, cam, T);
    } else if (storyBg && storyBg.image_uri) {
      out = `<image href="${esc(storyBg.image_uri)}" x="-200" y="150" width="2400" height="1350" preserveAspectRatio="xMidYMid slice"/>`;
    } else if (spec._cachedStoryBg) {
      out = "";
    } else if (storyBg && storyBg.layers && storyBg.layers.bg_far) {
      out = S.g(storyBg.layers.bg_far, { transform: `translate(${f(-camDx * 0.14)},0)` });
    } else {
      out = FS.sets.back(set, ctx);
    }
    const props = s.props || [];
    out += props.filter((p) => p.layer === "back").map((p) => FS.props.draw(p, ctx)).join("");
    // depth of field: close-ups keep people sharp and soften the room behind them (like a real camera lens)
    const shot = (s.camera || {}).shot || "wide";
    const dofPx = s.dof === false || s.backdrop ? 0 : (typeof s.dof === "number" ? s.dof : ((s.actors || []).length ? ({ close: 10, medium: 6.5, extreme: 12 }[shot] || 0) : 0));
    if (dofPx > 0) {
      const sd = (dofPx * cam.w) / W;
      out = `<defs><filter id="dof" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="${f(sd)}"/></filter></defs><g filter="url(#dof)">${out}</g>`;
      // bokeh: soft out-of-focus lights behind the people in busy, colourful places (like a real lens in a market)
      if (s.bokeh !== false && (s.bokeh || BOKEH.has(set.name))) {
        const r = rng(hash(set.name) + 7), cols = [P.accent, P.accent2, P.teal2, "#ffd98a", "#ffffff", P.orange];
        for (let i = 0; i < 16; i++) {
          const bx = cam.cx - cam.w * 0.55 + r() * cam.w * 1.1 + Math.sin(T * 0.3 + i) * cam.w * 0.01, by = cam.cy - cam.h * 0.5 + r() * cam.h * 0.75;
          out += S.circ(bx, by, cam.w * (0.025 + r() * 0.035), cols[i % cols.length], { opacity: 0.18 + r() * 0.17 });
        }
      }
    }
    // LAYER 2: Midground Set & Back Architecture (story-accurate layered bg_mid or procedural sets.mid)
    if (!s.bg_color) {
      if (spec._cachedStoryBg) {
        // already mounted in persistent #fs-bg-mid
      } else if (storyBg && storyBg.layers && storyBg.layers.bg_mid) {
        out += S.g(storyBg.layers.bg_mid, { transform: `translate(${f(-camDx * 0.04)},0)` });
      } else {
        out += FS.sets.mid(set, ctx);
      }
    }
    // LAYER 5 preparation: sort focal actors by depth then foot Y-plane (speakers slightly forward on ties)
    const actors = (s.actors || []).slice().sort((a, b) => ((a.depth || 0) - (b.depth || 0)) || ((a.talk ? 0.05 : 0) - (b.talk ? 0.05 : 0)));
    if (s.bg_dim && !s.backdrop) out += S.rect(cam.cx - cam.w, cam.cy - cam.h, cam.w * 2, cam.h * 2, s.bg_dim_color || "#0d0a0a", { opacity: s.bg_dim });
    if (s.glow) {
      const who = (s.actors || []).find((a) => a.id === (s.camera || {}).focus) || (s.actors || [])[0];
      if (who) {
        const gy = FS.rig.headY(who) + 60;
        out += `<defs><radialGradient id="glw"><stop offset="0" stop-color="${s.glow}" stop-opacity="0.98"/><stop offset="0.48" stop-color="${s.glow}" stop-opacity="0.42"/><stop offset="1" stop-color="${s.glow}" stop-opacity="0"/></radialGradient></defs>` +
          S.circ(who._x, gy, cam.w * 0.38, "url(#glw)");
        if (s.rim_color) {
          out += `<defs><radialGradient id="rim2"><stop offset="0" stop-color="${s.rim_color}" stop-opacity="0.65"/><stop offset="1" stop-color="${s.rim_color}" stop-opacity="0"/></radialGradient></defs>` +
            S.circ(who._x - cam.w * 0.14, gy - 40, cam.w * 0.24, "url(#rim2)");
        }
      }
    }
    let actorsSvg = "";
    if (spec._battle) out += battleFar(spec._battle, ctx);
    const crowdSvg = (layer) => {
      let o = "";
      const groups = {};
      for (const c of spec._crowd) {
        if ((c.layer || "back") !== layer) continue;
        if (c.walk) {  // continuous walking with wrap-around (global time, so it flows across cuts)
          const span = c.walk.hi - c.walk.lo;
          c.a._x = c.walk.lo + ((((c.walk.x - c.walk.lo + c.walk.v * T) % span) + span) % span);
        }
        const g = S.g(FS.rig.draw(c.a, ctx), { transform: `translate(0,${f(-c.dy)})`, opacity: c.op || 1 });
        const bl = c.blur || (layer === "back" && dofPx > 0 ? Math.round(dofPx * 0.8) : 0);
        if (bl) (groups[c.gi + ":" + bl] = groups[c.gi + ":" + bl] || []).push(g); else o += g;
      }
      for (const [key, parts] of Object.entries(groups)) {   // soft focus for people far behind or right in front of the lens
        const b = (+key.split(":")[1] * cam.w) / W, id = "cb" + key.replace(/[^0-9]/g, "_");
        o += `<defs><filter id="${id}" x="-10%" y="-10%" width="120%" height="120%"><feColorMatrix type="saturate" values="0.72"/><feGaussianBlur stdDeviation="${f(b)}"/></filter></defs><g filter="url(#${id})">${parts.join("")}</g>`;
      }
      return o;
    };
    out += crowdSvg("back");
    out += crowdSvg("mid");
    // counters, stalls and desks that sellers / tellers stand BEHIND (drawn over the mid extras, under the main people)
    out += props.filter((p) => p.layer === "behind").map((p) => FS.props.draw(p, ctx)).join("");
    if (spec._battle) out += battleNear(spec._battle, ctx);
    for (const a of actors) {
      if (a.ride) {  // follow the animal being ridden
        const m = actors.find((b) => b.id === a.ride);
        if (m && m._xNow != null) { a._rideX = m._xNow + (a.ride_offset || 0) * m._facing; a._facing = m._facing; }
      }
      actorsSvg += FS.rig.draw(a, ctx);
    }
    if (s.sticker) {  // thumbnail "sticker" look: a thick white outline around the characters
      const r = (s.sticker * cam.w) / W;
      out += `<defs><filter id="stk" x="-20%" y="-20%" width="140%" height="140%"><feMorphology in="SourceAlpha" operator="dilate" radius="${f(r)}" result="d"/>` +
        `<feFlood flood-color="#ffffff"/><feComposite in2="d" operator="in" result="o"/><feDropShadow in="o" dx="0" dy="${f(r * 0.6)}" stdDeviation="${f(r * 0.8)}" flood-color="#000" flood-opacity="0.45" result="sh"/>` +
        `<feMerge><feMergeNode in="sh"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs><g filter="url(#stk)">${actorsSvg}</g>`;
    } else out += actorsSvg;
    out += props.filter((p) => p.layer !== "back" && p.layer !== "behind").map((p) => FS.props.draw(p, ctx)).join("");
    // LAYER 6: Foreground Occluders (tables, tea/fish/tailor counters drawn cleanly in front of focal actors)
    if (!s.no_front && !s.bg_color) {
      if (storyBg && storyBg.layers && storyBg.layers.fg_occluder && (s.foreground_occluders || []).length) {
        out += S.g(storyBg.layers.fg_occluder, { transform: `translate(${f(camDx * 0.06)},0)` });
      } else {
        out += FS.sets.front(set, ctx);
      }
    }
    out += crowdSvg("front");   // backs of heads / passers-by right in front of the lens
    if (s.backdrop) {
      out = `<defs><filter id="bdb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="${f((3.5 * cam.w) / W)}"/></filter></defs><g filter="url(#bdb)">${out}</g>`;
      out += S.rect(cam.cx - cam.w, cam.cy - cam.h, cam.w * 2, cam.h * 2, s.bg_dim_color || "#141012", { opacity: s.bg_dim || 0.45 });
    }
    // v9 Over-the-Shoulder (ots) cinematic foreground blurred shoulder framing
    if (shot === "ots") {
      const otsSide = ((s.camera || {}).ots_side === "right") ? 1 : -1;
      const sx = cam.cx + otsSide * cam.w * 0.44, sy = cam.cy + cam.h * 0.42;
      out += `<defs><filter id="ots_bl" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="${f((14 * cam.w) / W)}"/></filter></defs>` +
        S.g(S.circ(sx, sy - cam.h * 0.24, cam.w * 0.14, "#1e1a18") + S.ell(sx + otsSide * cam.w * 0.04, sy + cam.h * 0.06, cam.w * 0.28, cam.h * 0.26, "#2b2522"), { filter: "url(#ots_bl)", opacity: 0.92 });
    }
    if (s.weather) out += weather(s.weather, cam, T);
    const dynNode = $("fs-dyn"), farNode = $("fs-bg-far"), midNode = $("fs-bg-mid");
    if (spec._cachedStoryBg && dynNode && farNode && midNode) {
      farNode.setAttribute("transform", `translate(${f(-camDx * 0.14)},0)`);
      midNode.setAttribute("transform", `translate(${f(-camDx * 0.04)},0)`);
      dynNode.innerHTML = out;
    } else {
      world.innerHTML = papercutDefs + out;
    }
    // colour grade (flashback = faded grey memory + vignette)
    const grade = $("grade");
    if (s.flashback) {
      world.style.filter = "grayscale(0.82) sepia(0.12) brightness(0.93) contrast(0.95)";
      grade.style.background = `radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 45%, rgba(25,25,30,0.42) 100%)`;
    } else {
      const tod = { night: ["brightness(0.86) saturate(0.88) hue-rotate(-6deg)", "rgba(30,45,120,0.16)"],
                    sunset: ["saturate(1.12) brightness(0.97)", "rgba(255,120,50,0.20)"],
                    dawn: ["saturate(1.05)", "rgba(255,180,150,0.14)"], storm: ["brightness(0.85) saturate(0.75)", "rgba(40,50,70,0.2)"] }[s.time] || null;
      world.style.filter = s.world_filter || (tod ? tod[0] : "none");
      const moodMap = {
        dramatic_contrast: ["contrast(1.06) saturate(1.05)", "rgba(20,16,32,0.10)"],
        warm_nostalgic: ["sepia(0.10) saturate(0.95) brightness(0.98)", "rgba(180,120,60,0.08)"],
        dim_spotlight: ["brightness(0.92) contrast(1.05)", "rgba(18,12,20,0.16)"],
        crisp_daylight: ["contrast(1.03) saturate(1.08)", "rgba(255,250,235,0.04)"],
        warm_golden: ["saturate(1.10) brightness(1.02)", "rgba(255,180,80,0.10)"],
      }[s.lighting_mood] || null;
      if (!s.world_filter && !tod && moodMap) world.style.filter = moodMap[0];
      const tintCol = (tod && tod[1]) || (moodMap && moodMap[1]) || "";
      const tint = tintCol ? `linear-gradient(${tintCol}, ${tintCol}), ` : "";
      const vigA = typeof s.vignette_strength === "number" ? clamp(s.vignette_strength, 0.06, 0.42) : 0.12;
      grade.style.background = s.vignette === false ? "none" : `${tint}radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 58%, rgba(40,26,16,${f(vigA)}) 100%), url(${noiseURL})`;
    }
    uiAt(t, cam);
    const fade = $("fade");
    let fo = 0;
    if (s.fade_in) fo = Math.max(fo, 1 - prog(t, 0, 0.6, "io"));
    if (s.fade_out) fo = Math.max(fo, prog(t, s.duration - 0.6, 0.6, "io"));
    fade.style.opacity = fo;
  };

  FS.ready = () => document.fonts.ready.then(() => true);
})();
