/*
 * Animation Studio - motion graphics engine.
 * Every animation is a pure function of time, so Python can step through frames exactly:
 *   MG.build(spec)  -> creates the scene
 *   MG.seek(t)      -> poses everything at time t (seconds)
 * No timers, no CSS animations: identical output on every machine.
 */
(function () {
  const MG = {};
  window.MG = MG;

  // ------------------------------------------------------------------ easing
  const E = {
    linear: t => t,
    in: t => t * t * t,
    out: t => 1 - Math.pow(1 - t, 3),
    inOut: t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
    outExpo: t => (t === 1 ? 1 : 1 - Math.pow(2, -10 * t)),
    outBack: t => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
    outElastic: t => (t === 0 || t === 1 ? t : Math.pow(2, -10 * t) * Math.sin((t * 10 - 0.75) * (2 * Math.PI / 3)) + 1),
  };
  MG.ease = E;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;

  // ------------------------------------------------------------------ state
  let tracks = [];      // {el, prop, start, dur, from, to, ease}
  let updaters = [];    // fn(t)
  let els = [];
  MG.T = 5; MG.W = 1920; MG.H = 1080;

  const BASE = { x: 0, y: 0, scale: 1, sx: 1, sy: 1, rot: 0, opacity: 1, blur: 0, clipX: 1, clipY: 1, draw: 1, bright: 1 };

  function el(tag, opts = {}, parent) {
    const e = document.createElement(tag);
    if (opts.cls) e.className = opts.cls;
    if (opts.text !== undefined) e.textContent = opts.text;
    if (opts.html !== undefined) e.innerHTML = opts.html;
    Object.assign(e.style, opts.style || {});
    (parent || MG.root).appendChild(e);
    e._s = Object.assign({}, BASE, opts.s || {});
    e._base = Object.assign({}, e._s);
    e._origin = opts.origin || "50% 50%";
    els.push(e);
    return e;
  }
  function svg(tag, attrs = {}, parent) {
    const e = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    parent.appendChild(e);
    e._s = Object.assign({}, BASE); e._base = Object.assign({}, e._s); e._svg = true;
    els.push(e);
    return e;
  }
  MG.el = el; MG.svg = svg;

  // tween: tw(el, start, dur, {prop: [from, to]}, ease)
  function tw(e, start, dur, props, ease = "out") {
    for (const p in props) tracks.push({ el: e, prop: p, start, dur: Math.max(0.001, dur), from: props[p][0], to: props[p][1], ease: E[ease] || E.out });
    return e;
  }
  MG.tw = tw;
  MG.each = fn => updaters.push(fn);

  function apply(e) {
    const s = e._s;
    if (e._svg) {
      if (e._len !== undefined) e.style.strokeDashoffset = e._len * (1 - s.draw);
      e.style.opacity = s.opacity;
      if (s.x || s.y || s.scale !== 1 || s.rot) {
        e.setAttribute("transform", `translate(${s.x},${s.y}) rotate(${s.rot}) scale(${s.scale})`);
      }
      return;
    }
    e.style.transformOrigin = e._origin;
    e.style.transform = `translate(${s.x}px,${s.y}px) rotate(${s.rot}deg) scale(${s.scale * s.sx},${s.scale * s.sy})`;
    e.style.opacity = s.opacity;
    const f = [];
    if (s.blur > 0.05) f.push(`blur(${s.blur}px)`);
    if (s.bright !== 1) f.push(`brightness(${s.bright})`);
    e.style.filter = f.join(" ");
    if (s.clipX < 1 || s.clipY < 1) e.style.clipPath = `inset(${(1 - s.clipY) * 100}% ${(1 - s.clipX) * 100}% 0 0)`;
    else e.style.clipPath = "";
  }

  MG.seek = function (t) {
    for (const e of els) Object.assign(e._s, e._base);
    const groups = new Map();
    for (const tr of tracks) {
      const k = tr.el; if (!groups.has(k)) groups.set(k, {});
      const g = groups.get(k); (g[tr.prop] = g[tr.prop] || []).push(tr);
    }
    for (const [e, props] of groups) {
      for (const p in props) {
        const list = props[p].sort((a, b) => a.start - b.start);
        let v = list[0].from;
        for (const tr of list) {
          if (t < tr.start) break;
          const k = clamp((t - tr.start) / tr.dur, 0, 1);
          v = lerp(tr.from, tr.to, tr.ease(k));
        }
        e._s[p] = v;
      }
    }
    for (const fn of updaters) fn(t);
    for (const e of els) apply(e);
  };

  // ------------------------------------------------------------------ helpers
  const FONT_STACK = f => `"${f}", "Noto Sans Bengali", "Noto Sans", "Noto Sans CJK SC", "Noto Sans Devanagari", "Noto Sans Arabic", "Noto Color Emoji", sans-serif`;
  MG.fontStack = FONT_STACK;

  function fit(e, maxW, maxH, maxSize, minSize = 18) {
    const ow = e.style.width;
    if (!ow || parseFloat(ow) > maxW) e.style.width = Math.floor(maxW) + "px";
    let lo = minSize, hi = maxSize, best = minSize;
    for (let i = 0; i < 14; i++) {
      const mid = (lo + hi) / 2;
      e.style.fontSize = mid + "px";
      if (e.scrollWidth <= e.clientWidth + 2 && e.scrollHeight <= (e.style.height ? e.clientHeight : maxH) + 2) { best = mid; lo = mid; } else hi = mid;
    }
    e.style.fontSize = best + "px";
    e.style.width = ow;
    return best;
  }
  MG.fit = fit;

  // Words as separate animatable spans
  function words(parent, text, opts = {}) {
    const spans = [];
    const parts = String(text).split(/(\s+)/);
    for (const p of parts) {
      if (!p) continue;
      if (/^\s+$/.test(p)) { parent.appendChild(document.createTextNode(" ")); continue; }
      const sp = el("span", { cls: "w", text: p }, parent);
      spans.push(sp);
    }
    return spans;
  }
  MG.words = words;

  function fmtNum(v, decimals, unit) {
    const abs = Math.abs(v);
    let s;
    if (abs >= 1e9) s = (v / 1e9).toFixed(1) + "B";
    else if (abs >= 1e6) s = (v / 1e6).toFixed(abs >= 1e7 ? 0 : 1) + "M";
    else s = v.toLocaleString("en-US", { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
    return s + (unit || "");
  }
  MG.fmtNum = fmtNum;

  function counter(e, start, dur, to, decimals = 0, unit = "") {
    MG.each(t => {
      const k = E.outExpo(clamp((t - start) / dur, 0, 1));
      e.textContent = fmtNum(to * k, decimals, unit);
    });
  }
  function decimalsOf(n) { return Number.isInteger(n) ? 0 : Math.min(2, (String(n).split(".")[1] || "").length); }

  // deterministic pseudo random
  function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

  // ------------------------------------------------------------------ backgrounds
  function background(th, opts = {}) {
    const bg = el("div", { style: { left: 0, top: 0, width: MG.W + "px", height: MG.H + "px", background: th.bg }, cls: "abs" });
    if (opts.image) {
      const im = el("div", { cls: "abs", style: { left: "-5%", top: "-5%", width: "110%", height: "110%",
        backgroundImage: `url(${opts.image})`, backgroundSize: "cover", backgroundPosition: "center" }, s: { blur: opts.blur ?? 14, bright: opts.bright ?? 0.45 } }, bg);
      tw(im, 0, MG.T, { scale: [1.04, 1.14] }, "linear");
    }
    const glow1 = el("div", { cls: "abs", style: { width: "1400px", height: "1400px", borderRadius: "50%",
      background: `radial-gradient(circle, ${th.bg2} 0%, transparent 65%)`, left: (MG.W * 0.55) + "px", top: (-MG.H * 0.5) + "px", mixBlendMode: opts.image ? "screen" : "normal" }, s: { opacity: opts.image ? 0.35 : 1 } }, bg);
    const glow2 = el("div", { cls: "abs", style: { width: "1100px", height: "1100px", borderRadius: "50%",
      background: `radial-gradient(circle, ${th.accent}33 0%, transparent 60%)`, left: (-MG.W * 0.2) + "px", top: (MG.H * 0.35) + "px" } }, bg);
    tw(glow1, 0, MG.T, { x: [0, -260], y: [0, 120] }, "inOut");
    tw(glow2, 0, MG.T, { x: [0, 220], y: [0, -90] }, "inOut");
    if (!opts.plain) {
      const r = rng(opts.seed || 7);
      const n = th.name === "parchment" ? 10 : 18;
      for (let i = 0; i < n; i++) {
        const size = 6 + r() * (th.name === "neon" ? 10 : 22);
        const ring = r() < 0.35;
        const d = el("div", { cls: "abs", style: { width: size + "px", height: size + "px", borderRadius: r() < 0.2 ? "3px" : "50%",
          left: r() * MG.W + "px", top: r() * MG.H + "px",
          background: ring ? "transparent" : (r() < 0.5 ? th.accent : th.fg), border: ring ? `2px solid ${th.accent}` : "none" },
          s: { opacity: 0.08 + r() * 0.22 } }, bg);
        tw(d, 0, MG.T, { y: [0, -40 - r() * 120], x: [0, (r() - 0.5) * 80], rot: [0, (r() - 0.5) * 120] }, "linear");
      }
    }
    if (th.name === "parchment") {
      el("div", { cls: "abs", style: { left: 0, top: 0, width: "100%", height: "100%", opacity: 0.35, mixBlendMode: "multiply",
        backgroundImage: "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='600' height='600'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='3'/><feColorMatrix values='0 0 0 0 0.35 0 0 0 0 0.25 0 0 0 0 0.12 0 0 0 0.9 0'/></filter><rect width='600' height='600' filter='url(%23n)'/></svg>\")" } }, bg);
    }
    if (th.name === "modern" || th.name === "neon") {
      el("div", { cls: "abs", style: { left: 0, top: 0, width: "100%", height: "100%", opacity: 0.05,
        backgroundImage: `linear-gradient(${th.fg} 1px, transparent 1px), linear-gradient(90deg, ${th.fg} 1px, transparent 1px)`,
        backgroundSize: "80px 80px" } }, bg);
    }
    el("div", { cls: "abs", style: { left: 0, top: 0, width: "100%", height: "100%",
      background: "radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.55) 100%)" } }, bg);
    return bg;
  }

  function header(th, title, y = 0.1) {
    if (!title) return null;
    const box = el("div", { cls: "abs txt", style: { left: "0px", width: MG.W + "px", top: MG.H * y + "px", textAlign: "center",
      fontFamily: FONT_STACK(th.font), fontWeight: 900, color: th.fg, textTransform: th.font === "Bebas Neue" ? "uppercase" : "none",
      textShadow: "0 6px 24px rgba(0,0,0,.45)" } });
    box.textContent = title;
    fit(box, MG.W * 0.86, MG.H * 0.12, MG.H * 0.085);
    tw(box, 0.05, 0.6, { y: [-40, 0], opacity: [0, 1], blur: [10, 0] }, "outExpo");
    const bar = el("div", { cls: "abs", style: { width: MG.W * 0.12 + "px", height: Math.max(6, MG.H * 0.008) + "px", background: th.accent,
      left: MG.W * 0.44 + "px", top: (MG.H * y + box.offsetHeight + MG.H * 0.012) + "px", borderRadius: "8px" }, origin: "50% 50%" });
    tw(bar, 0.25, 0.6, { sx: [0, 1] }, "outExpo");
    return box;
  }

  function outro(rootEl) {
    const t0 = Math.max(0.6, MG.T - 0.35);
    tw(rootEl, t0, 0.35, { opacity: [1, 0], scale: [1, 1.04], blur: [0, 6] }, "in");
  }

  // ------------------------------------------------------------------ templates
  const TPL = {};
  MG.TPL = TPL;

  TPL.title = (d, th) => {
    background(th, { image: d.image, seed: 3 });
    const wrap = el("div", { cls: "abs", style: { left: 0, top: 0, width: MG.W + "px", height: MG.H + "px" } });
    const t = el("div", { cls: "abs txt", style: { width: MG.W * 0.88 + "px", left: MG.W * 0.06 + "px", top: MG.H * 0.3 + "px",
      textAlign: "center", whiteSpace: "normal", fontFamily: FONT_STACK(th.font), fontWeight: 900, color: th.fg,
      textTransform: th.font === "Bebas Neue" ? "uppercase" : "none", letterSpacing: "0.01em", textShadow: "0 10px 40px rgba(0,0,0,.5)" } }, wrap);
    const spans = words(t, d.title || "");
    fit(t, MG.W * 0.88, MG.H * 0.36, MG.H * 0.17, 30);
    t.style.top = (MG.H * 0.47 - t.offsetHeight / 2) + "px";
    spans.forEach((s, i) => tw(s, 0.15 + i * 0.09, 0.7, { y: [MG.H * 0.08, 0], opacity: [0, 1], blur: [14, 0], rot: [6, 0] }, "outBack"));
    const line = el("div", { cls: "abs", style: { left: MG.W * 0.3 + "px", width: MG.W * 0.4 + "px", height: "6px", borderRadius: "6px",
      top: (parseFloat(t.style.top) + t.offsetHeight + MG.H * 0.03) + "px", background: `linear-gradient(90deg, transparent, ${th.accent}, transparent)` } }, wrap);
    tw(line, 0.5, 0.8, { sx: [0, 1] }, "outExpo");
    if (d.subtitle) {
      const st = el("div", { cls: "abs txt", style: { width: MG.W + "px", left: 0, textAlign: "center", fontFamily: FONT_STACK("Montserrat"),
        fontWeight: 700, color: th.accent, letterSpacing: "0.18em", textTransform: "uppercase",
        top: (parseFloat(line.style.top) + MG.H * 0.03) + "px" } }, wrap);
      st.textContent = d.subtitle;
      fit(st, MG.W * 0.8, MG.H * 0.07, MG.H * 0.045);
      tw(st, 0.75, 0.7, { opacity: [0, 1], y: [20, 0] });
    }
    const shine = el("div", { cls: "abs", style: { left: 0, top: 0, width: MG.W * 0.25 + "px", height: MG.H + "px",
      background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.18), transparent)" } }, wrap);
    tw(shine, 0.9, 1.1, { x: [-MG.W * 0.3, MG.W * 1.2] }, "inOut");
    tw(wrap, 0, MG.T, { scale: [1, 1.05] }, "linear");
    outro(wrap);
  };

  TPL.kinetic = (d, th) => {
    background(th, { seed: 11 });
    const box = el("div", { cls: "abs", style: { left: MG.W * 0.08 + "px", top: MG.H * 0.2 + "px", width: MG.W * 0.84 + "px",
      height: MG.H * 0.6 + "px", display: "flex", flexWrap: "wrap", alignContent: "center", justifyContent: "center",
      gap: "0 0.32em", fontFamily: FONT_STACK(th.font), fontWeight: 900, color: th.fg, lineHeight: 1.12,
      textTransform: th.font === "Bebas Neue" ? "uppercase" : "none", textAlign: "center" } });
    const text = d.title || (d.items || []).join(" ");
    const hl = (d.items || []).map(x => String(x).toLowerCase());
    const ws = text.split(/\s+/).filter(Boolean);
    const spans = ws.map(w => {
      const s = el("span", { cls: "w", text: w }, box);
      const key = w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
      if (hl.some(h => h && (key === h.replace(/[^\p{L}\p{N}]/gu, "") || h.includes(key) && key.length > 3))) {
        s.style.color = th.accent; s._hl = true;
      }
      return s;
    });
    box.style.fontSize = "10px";
    let lo = 20, hi = MG.H * 0.16;
    for (let i = 0; i < 14; i++) { const m = (lo + hi) / 2; box.style.fontSize = m + "px";
      if (box.scrollHeight <= box.clientHeight + 2 && box.scrollWidth <= box.clientWidth + 2) lo = m; else hi = m; }
    box.style.fontSize = lo + "px";
    const span = Math.max(0.5, MG.T * 0.75);
    spans.forEach((s, i) => {
      const st = 0.1 + i * span / Math.max(1, spans.length);
      tw(s, st, 0.45, { scale: [s._hl ? 1.8 : 0.4, 1], opacity: [0, 1], y: [30, 0], blur: [8, 0] }, s._hl ? "outElastic" : "outBack");
      if (s._hl) {
        s.style.position = "relative";
        const u = el("div", { cls: "abs", style: { left: 0, bottom: "-0.06em", height: "0.12em", width: "100%", background: th.accent2, borderRadius: "4px" }, origin: "0% 50%" }, s);
        tw(u, st + 0.25, 0.4, { sx: [0, 1] }, "outExpo");
      }
    });
    tw(box, 0, MG.T, { scale: [0.98, 1.06] }, "linear");
    outro(box);
  };

  TPL.bullets = (d, th) => {
    background(th, { seed: 5 });
    header(th, d.title, 0.08);
    const items = (d.items || []).slice(0, 6);
    const n = Math.max(1, items.length);
    const top = MG.H * 0.27, h = MG.H * 0.62 / n;
    items.forEach((it, i) => {
      const row = el("div", { cls: "abs", style: { left: MG.W * 0.12 + "px", top: (top + i * h) + "px", width: MG.W * 0.76 + "px", height: h * 0.82 + "px",
        background: "rgba(255,255,255,0.08)", borderRadius: "22px", border: `2px solid ${th.accent}55`, backdropFilter: "blur(4px)" } });
      const dot = el("div", { cls: "abs", style: { left: h * 0.12 + "px", top: h * 0.12 + "px", width: h * 0.58 + "px", height: h * 0.58 + "px",
        borderRadius: "50%", background: th.accent, color: th.bg, display: "flex", alignItems: "center", justifyContent: "center",
        fontFamily: FONT_STACK("Montserrat"), fontWeight: 900, fontSize: h * 0.32 + "px" }, text: d.icon || String(i + 1) }, row);
      const tx = el("div", { cls: "abs txt", style: { left: h * 0.9 + "px", top: 0, height: h * 0.82 + "px", display: "flex", alignItems: "center",
        fontFamily: FONT_STACK(th.font === "Bebas Neue" ? "Montserrat" : th.font), fontWeight: 800, color: th.fg } }, row);
      tx.textContent = it;
      fit(tx, MG.W * 0.76 - h * 1.1, h * 0.7, h * 0.42);
      const st = 0.5 + i * Math.min(0.9, (MG.T * 0.6) / n);
      tw(row, st, 0.6, { x: [-MG.W * 0.15, 0], opacity: [0, 1] }, "outExpo");
      tw(dot, st + 0.15, 0.6, { scale: [0, 1], rot: [-90, 0] }, "outBack");
    });
    outro(MG.root);
  };

  TPL.big_number = (d, th) => {
    background(th, { seed: 9 });
    const v = (d.numbers || [0])[0] || 0;
    const ring = el("div", { cls: "abs", style: { width: MG.H * 0.62 + "px", height: MG.H * 0.62 + "px", left: (MG.W - MG.H * 0.62) / 2 + "px",
      top: MG.H * 0.12 + "px", borderRadius: "50%", border: `${MG.H * 0.012}px solid ${th.accent}`, boxShadow: `0 0 60px ${th.accent}66` } });
    tw(ring, 0.05, 0.9, { scale: [0.3, 1], opacity: [0, 1], rot: [-120, 0] }, "outBack");
    tw(ring, 0.9, MG.T, { rot: [0, 25] }, "linear");
    const num = el("div", { cls: "abs txt", style: { width: MG.W + "px", left: 0, top: MG.H * 0.3 + "px", textAlign: "center",
      fontFamily: FONT_STACK("Bebas Neue"), color: th.fg, fontSize: MG.H * 0.26 + "px", textShadow: `0 0 40px ${th.accent}88` } });
    counter(num, 0.2, Math.min(2.2, MG.T * 0.55), v, decimalsOf(v), d.unit || "");
    tw(num, 0.15, 0.6, { scale: [0.5, 1], opacity: [0, 1] }, "outBack");
    const lab = el("div", { cls: "abs txt", style: { width: MG.W + "px", left: 0, top: MG.H * 0.78 + "px", textAlign: "center",
      fontFamily: FONT_STACK(th.font === "Bebas Neue" ? "Montserrat" : th.font), fontWeight: 900, color: th.accent, textTransform: "uppercase", letterSpacing: "0.06em" } });
    lab.textContent = d.title || "";
    fit(lab, MG.W * 0.8, MG.H * 0.09, MG.H * 0.07);
    tw(lab, 0.6, 0.6, { y: [30, 0], opacity: [0, 1] });
    if (d.subtitle) {
      const sub = el("div", { cls: "abs txt", style: { width: MG.W + "px", left: 0, top: MG.H * 0.88 + "px", textAlign: "center",
        fontFamily: FONT_STACK("Montserrat"), fontWeight: 700, color: th.fg } });
      sub.textContent = d.subtitle;
      fit(sub, MG.W * 0.8, MG.H * 0.06, MG.H * 0.04);
      tw(sub, 0.9, 0.6, { opacity: [0, 0.85] });
    }
    outro(MG.root);
  };

  TPL.bar_chart = (d, th) => {
    background(th, { seed: 4 });
    header(th, d.title, 0.07);
    const labels = (d.labels || []).slice(0, 8), nums = (d.numbers || []).slice(0, labels.length || 8);
    const n = Math.max(1, nums.length), max = Math.max(...nums, 1);
    const L = MG.W * 0.12, R = MG.W * 0.88, B = MG.H * 0.8, T = MG.H * 0.3;
    for (let g = 0; g <= 4; g++) {
      const y = B - (B - T) * g / 4;
      const gl = el("div", { cls: "abs", style: { left: L + "px", top: y + "px", width: (R - L) + "px", height: "2px", background: th.fg + "22" }, origin: "0% 50%" });
      tw(gl, 0.1 + g * 0.05, 0.6, { sx: [0, 1] }, "outExpo");
    }
    const slot = (R - L) / n, bw = Math.min(slot * 0.62, MG.W * 0.14);
    nums.forEach((v, i) => {
      const h = (B - T) * (v / max);
      const x = L + slot * i + (slot - bw) / 2;
      const bar = el("div", { cls: "abs", style: { left: x + "px", top: (B - h) + "px", width: bw + "px", height: h + "px",
        borderRadius: "14px 14px 4px 4px", background: `linear-gradient(180deg, ${i % 2 ? th.accent2 : th.accent}, ${i % 2 ? th.accent2 : th.accent}99)`,
        boxShadow: `0 0 30px ${(i % 2 ? th.accent2 : th.accent)}55` }, origin: "50% 100%" });
      const st = 0.4 + i * 0.18;
      tw(bar, st, 1.1, { sy: [0, 1] }, "outExpo");
      const val = el("div", { cls: "abs txt", style: { left: (x - bw * 0.5) + "px", width: bw * 2 + "px", top: (B - h - MG.H * 0.075) + "px", textAlign: "center",
        fontFamily: FONT_STACK("Bebas Neue"), color: th.fg, fontSize: MG.H * 0.06 + "px" } });
      counter(val, st, 1.1, v, decimalsOf(v), d.unit || "");
      tw(val, st, 0.4, { opacity: [0, 1] });
      const lab = el("div", { cls: "abs txt", style: { left: (L + slot * i) + "px", width: slot + "px", top: (B + MG.H * 0.02) + "px",
        textAlign: "center", whiteSpace: "normal", fontFamily: FONT_STACK("Montserrat"), fontWeight: 800, color: th.fg } });
      lab.textContent = labels[i] || "";
      fit(lab, slot * 0.95, MG.H * 0.12, MG.H * 0.04);
      tw(lab, st, 0.5, { opacity: [0, 1], y: [20, 0] });
    });
    outro(MG.root);
  };

  TPL.line_chart = (d, th) => {
    background(th, { seed: 6 });
    header(th, d.title, 0.07);
    const nums = (d.numbers || []).slice(0, 12), labels = (d.labels || []).slice(0, nums.length);
    const L = MG.W * 0.12, R = MG.W * 0.88, B = MG.H * 0.8, T = MG.H * 0.3;
    const max = Math.max(...nums, 1), min = Math.min(...nums, 0);
    const sv = svg("svg", { width: MG.W, height: MG.H }, MG.root);
    sv.style.position = "absolute"; sv.style.left = 0; sv.style.top = 0;
    const pts = nums.map((v, i) => [L + (R - L) * (nums.length > 1 ? i / (nums.length - 1) : 0.5), B - (B - T) * (v - min) / ((max - min) || 1)]);
    const defs = svg("defs", {}, sv);
    const grad = svg("linearGradient", { id: "ag", x1: 0, x2: 0, y1: 0, y2: 1 }, defs);
    svg("stop", { offset: "0%", "stop-color": th.accent, "stop-opacity": 0.45 }, grad);
    svg("stop", { offset: "100%", "stop-color": th.accent, "stop-opacity": 0 }, grad);
    const line = d3.line().curve(d3.curveMonotoneX);
    const area = svg("path", { d: line(pts) + `L${R},${B}L${L},${B}Z`, fill: "url(#ag)" }, sv);
    tw(area, 1.0, 1.2, { opacity: [0, 1] });
    const path = svg("path", { d: line(pts), fill: "none", stroke: th.accent, "stroke-width": MG.H * 0.009, "stroke-linecap": "round" }, sv);
    path._len = path.getTotalLength(); path.style.strokeDasharray = path._len;
    tw(path, 0.4, Math.min(2.5, MG.T * 0.6), { draw: [0, 1] }, "inOut");
    pts.forEach((p, i) => {
      const st = 0.4 + Math.min(2.5, MG.T * 0.6) * (nums.length > 1 ? i / (nums.length - 1) : 0);
      const c = svg("circle", { cx: p[0], cy: p[1], r: MG.H * 0.014, fill: th.bg, stroke: th.accent, "stroke-width": 5 }, sv);
      tw(c, st, 0.3, { opacity: [0, 1] });
      const lab = el("div", { cls: "abs txt", style: { left: (p[0] - 100) + "px", width: "200px", top: (B + 18) + "px", textAlign: "center",
        fontFamily: FONT_STACK("Montserrat"), fontWeight: 800, color: th.fg, fontSize: MG.H * 0.032 + "px" }, text: labels[i] || "" });
      tw(lab, st, 0.3, { opacity: [0, 1] });
      const val = el("div", { cls: "abs txt", style: { left: (p[0] - 120) + "px", width: "240px", top: (p[1] - MG.H * 0.08) + "px", textAlign: "center",
        fontFamily: FONT_STACK("Bebas Neue"), color: th.fg, fontSize: MG.H * 0.05 + "px" }, text: fmtNum(nums[i], decimalsOf(nums[i]), d.unit || "") });
      tw(val, st + 0.1, 0.4, { opacity: [0, 1], y: [15, 0] }, "outBack");
    });
    outro(MG.root);
  };

  TPL.pie_chart = (d, th) => {
    background(th, { seed: 8 });
    header(th, d.title, 0.07);
    const nums = (d.numbers || []).slice(0, 6), labels = d.labels || [];
    const total = nums.reduce((a, b) => a + b, 0) || 1;
    const cx = MG.W * 0.36, cy = MG.H * 0.57, r = MG.H * 0.25;
    const sv = svg("svg", { width: MG.W, height: MG.H }, MG.root);
    sv.style.position = "absolute"; sv.style.left = 0; sv.style.top = 0;
    const colors = [th.accent, th.accent2, th.fg, "#7bd389", "#a78bfa", "#ff8c42"];
    let acc = 0;
    const C = 2 * Math.PI * r;
    nums.forEach((v, i) => {
      const frac = v / total;
      const c = svg("circle", { cx, cy, r, fill: "none", stroke: colors[i % colors.length], "stroke-width": r * 0.42,
        transform: `rotate(${-90 + acc * 360} ${cx} ${cy})` }, sv);
      c.style.strokeDasharray = `${C * frac} ${C}`;
      c._len = C * frac; c.style.strokeDasharray = `${C * frac} ${C}`;
      const st = 0.4 + i * 0.35;
      tw(c, st, 0.8, { draw: [0, 1] }, "outExpo");
      const lg = el("div", { cls: "abs txt", style: { left: MG.W * 0.62 + "px", top: (MG.H * 0.33 + i * MG.H * 0.1) + "px",
        fontFamily: FONT_STACK("Montserrat"), fontWeight: 800, color: th.fg, fontSize: MG.H * 0.042 + "px" } });
      const sw = el("span", { style: { display: "inline-block", width: "0.8em", height: "0.8em", borderRadius: "4px", background: colors[i % colors.length], marginRight: "0.4em", verticalAlign: "-0.05em" } }, lg);
      lg.appendChild(document.createTextNode(`${labels[i] || ""}  ${Math.round(frac * 100)}%`));
      tw(lg, st, 0.5, { x: [60, 0], opacity: [0, 1] });
      acc += frac;
    });
    outro(MG.root);
  };

  TPL.timeline = (d, th) => {
    background(th, { seed: 12 });
    header(th, d.title, 0.07);
    const labels = (d.labels || []).slice(0, 8), items = d.items || [];
    const n = Math.max(1, labels.length);
    const span = n <= 4 ? MG.W * 0.7 : n * MG.W * 0.22;
    const track = el("div", { cls: "abs", style: { left: MG.W * 0.15 + "px", top: 0, width: span + "px", height: MG.H + "px" } });
    const y = MG.H * 0.56;
    const line = el("div", { cls: "abs", style: { left: 0, top: y + "px", width: span + "px", height: "8px", borderRadius: "8px",
      background: `linear-gradient(90deg, ${th.accent}, ${th.accent2})` }, origin: "0% 50%" }, track);
    const total = Math.max(1.2, MG.T * 0.75);
    tw(line, 0.2, total, { sx: [0, 1] }, "linear");
    labels.forEach((lab, i) => {
      const x = n > 1 ? span * i / (n - 1) : span / 2;
      const st = 0.2 + total * (n > 1 ? i / (n - 1) : 0);
      const dot = el("div", { cls: "abs", style: { left: (x - 22) + "px", top: (y - 18) + "px", width: "44px", height: "44px", borderRadius: "50%",
        background: th.bg, border: `8px solid ${th.accent}`, boxShadow: `0 0 30px ${th.accent}` } }, track);
      tw(dot, st, 0.5, { scale: [0, 1] }, "outBack");
      const up = i % 2 === 0;
      const date = el("div", { cls: "abs txt", style: { left: (x - 220) + "px", width: "440px", textAlign: "center", top: (up ? y - MG.H * 0.2 : y + MG.H * 0.07) + "px",
        fontFamily: FONT_STACK("Bebas Neue"), fontSize: MG.H * 0.085 + "px", color: th.accent } }, track);
      date.textContent = lab;
      const ev = el("div", { cls: "abs txt", style: { left: (x - 230) + "px", width: "460px", textAlign: "center", whiteSpace: "normal", top: (up ? y - MG.H * 0.1 : y + MG.H * 0.17) + "px",
        fontFamily: FONT_STACK("Montserrat"), fontWeight: 800, color: th.fg } }, track);
      ev.textContent = items[i] || "";
      fit(ev, 440, MG.H * 0.1, MG.H * 0.04);
      tw(date, st + 0.1, 0.5, { y: [up ? -30 : 30, 0], opacity: [0, 1] }, "outBack");
      tw(ev, st + 0.2, 0.5, { opacity: [0, 1] });
    });
    if (n > 4) tw(track, 0.6, total, { x: [0, -(span - MG.W * 0.7)] }, "inOut");
    outro(MG.root);
  };

  TPL.comparison = (d, th) => {
    background(th, { plain: true });
    const labels = d.labels && d.labels.length >= 2 ? d.labels : ["A", "B"];
    const left = el("div", { cls: "abs", style: { left: 0, top: 0, width: MG.W * 0.5 + "px", height: MG.H + "px", background: `linear-gradient(160deg, ${th.accent}, ${th.bg2})` } });
    const right = el("div", { cls: "abs", style: { left: MG.W * 0.5 + "px", top: 0, width: MG.W * 0.5 + "px", height: MG.H + "px", background: `linear-gradient(200deg, ${th.accent2}, ${th.bg})` } });
    tw(left, 0, 0.6, { x: [-MG.W * 0.5, 0] }, "outExpo");
    tw(right, 0, 0.6, { x: [MG.W * 0.5, 0] }, "outExpo");
    [left, right].forEach((side, s) => {
      const hd = el("div", { cls: "abs txt", style: { left: 0, width: MG.W * 0.5 + "px", top: MG.H * 0.12 + "px", textAlign: "center",
        fontFamily: FONT_STACK(th.font), fontWeight: 900, color: "#fff", textTransform: "uppercase", textShadow: "0 6px 20px rgba(0,0,0,.4)" } }, side);
      hd.textContent = labels[s];
      fit(hd, MG.W * 0.42, MG.H * 0.14, MG.H * 0.11);
      tw(hd, 0.5, 0.5, { y: [-40, 0], opacity: [0, 1] }, "outBack");
      const its = (d.items || []).filter((_, i) => i % 2 === s).slice(0, 4);
      its.forEach((it, i) => {
        const r = el("div", { cls: "abs txt", style: { left: MG.W * 0.05 + "px", width: MG.W * 0.4 + "px", top: (MG.H * 0.36 + i * MG.H * 0.14) + "px",
          textAlign: "center", whiteSpace: "normal", fontFamily: FONT_STACK("Montserrat"), fontWeight: 800, color: "#fff",
          background: "rgba(0,0,0,0.22)", borderRadius: "18px", padding: "14px 18px" } }, side);
        r.textContent = it;
        fit(r, MG.W * 0.4, MG.H * 0.12, MG.H * 0.045);
        tw(r, 0.9 + i * 0.4 + s * 0.2, 0.5, { scale: [0.6, 1], opacity: [0, 1] }, "outBack");
      });
    });
    const vs = el("div", { cls: "abs", style: { left: (MG.W / 2 - MG.H * 0.1) + "px", top: (MG.H / 2 - MG.H * 0.1) + "px", width: MG.H * 0.2 + "px", height: MG.H * 0.2 + "px",
      borderRadius: "50%", background: th.fg, color: th.bg, display: "flex", alignItems: "center", justifyContent: "center",
      fontFamily: FONT_STACK("Bebas Neue"), fontSize: MG.H * 0.11 + "px", boxShadow: "0 0 50px rgba(0,0,0,.5)" }, text: "VS" });
    tw(vs, 0.55, 0.7, { scale: [0, 1], rot: [-180, 0] }, "outElastic");
    outro(MG.root);
  };

  TPL.quote = (d, th) => {
    background(th, { seed: 2, image: d.image });
    const q = el("div", { cls: "abs", style: { left: MG.W * 0.08 + "px", top: MG.H * 0.06 + "px", fontFamily: "Georgia, serif", fontSize: MG.H * 0.4 + "px",
      color: th.accent, lineHeight: 1 }, text: "“" });
    tw(q, 0.05, 0.6, { scale: [0.2, 1], opacity: [0, 0.9] }, "outBack");
    const box = el("div", { cls: "abs", style: { left: MG.W * 0.14 + "px", top: MG.H * 0.25 + "px", width: MG.W * 0.72 + "px", height: MG.H * 0.42 + "px",
      fontFamily: FONT_STACK(th.font === "Bebas Neue" ? "Playfair Display" : th.font), fontWeight: 700, color: th.fg, lineHeight: 1.22, whiteSpace: "normal",
      display: "flex", alignItems: "center" } });
    const inner = el("div", {}, box);
    const spans = words(inner, d.title || "");
    let lo = 20, hi = MG.H * 0.09;
    for (let i = 0; i < 12; i++) { const m = (lo + hi) / 2; box.style.fontSize = m + "px"; if (inner.scrollHeight <= MG.H * 0.42) lo = m; else hi = m; }
    box.style.fontSize = lo + "px";
    spans.forEach((s, i) => tw(s, 0.3 + i * Math.min(0.12, MG.T * 0.5 / Math.max(1, spans.length)), 0.4, { opacity: [0, 1], y: [10, 0] }));
    if (d.subtitle) {
      const a = el("div", { cls: "abs txt", style: { left: MG.W * 0.14 + "px", top: MG.H * 0.74 + "px", fontFamily: FONT_STACK("Montserrat"),
        fontWeight: 800, color: th.accent, fontSize: MG.H * 0.045 + "px", letterSpacing: "0.08em" }, text: "— " + d.subtitle });
      tw(a, Math.min(MG.T * 0.6, 1.6), 0.6, { x: [-40, 0], opacity: [0, 1] });
    }
    outro(MG.root);
  };

  TPL.fact = (d, th) => {
    background(th, { seed: 13 });
    const badge = el("div", { cls: "abs txt", style: { left: (MG.W / 2 - MG.W * 0.17) + "px", width: MG.W * 0.34 + "px", top: MG.H * 0.1 + "px", textAlign: "center",
      background: th.accent, color: th.bg, borderRadius: "999px", padding: "14px 0", fontFamily: FONT_STACK("Montserrat"), fontWeight: 900,
      fontSize: MG.H * 0.045 + "px", letterSpacing: "0.12em" }, text: d.badge || "DID YOU KNOW?" });
    tw(badge, 0.05, 0.6, { scale: [0, 1], rot: [-8, 0] }, "outBack");
    const icon = el("div", { cls: "abs txt", style: { left: 0, width: MG.W + "px", top: MG.H * 0.22 + "px", textAlign: "center", fontSize: MG.H * 0.2 + "px",
      fontFamily: FONT_STACK("Montserrat") }, text: d.icon || "💡" });
    tw(icon, 0.3, 0.8, { scale: [0, 1], y: [80, 0] }, "outElastic");
    MG.each(t => { if (t > 1.2) icon._s.rot = Math.sin((t - 1.2) * 3) * 6; });
    const tx = el("div", { cls: "abs", style: { left: MG.W * 0.1 + "px", top: MG.H * 0.52 + "px", width: MG.W * 0.8 + "px", height: MG.H * 0.24 + "px",
      textAlign: "center", fontFamily: FONT_STACK(th.font === "Bebas Neue" ? "Montserrat" : th.font), fontWeight: 900, color: th.fg, whiteSpace: "normal", lineHeight: 1.15 } });
    tx.textContent = d.title || "";
    fit(tx, MG.W * 0.8, MG.H * 0.24, MG.H * 0.08);
    tw(tx, 0.6, 0.6, { y: [40, 0], opacity: [0, 1], blur: [8, 0] });
    if (d.subtitle) {
      const sub = el("div", { cls: "abs", style: { left: MG.W * 0.12 + "px", top: MG.H * 0.79 + "px", width: MG.W * 0.76 + "px", textAlign: "center",
        fontFamily: FONT_STACK("Montserrat"), fontWeight: 700, color: th.fg, opacity: 0.85, whiteSpace: "normal" } });
      sub.textContent = d.subtitle;
      fit(sub, MG.W * 0.76, MG.H * 0.12, MG.H * 0.042);
      tw(sub, 1.0, 0.6, { opacity: [0, 0.9] });
    }
    outro(MG.root);
  };

  TPL.steps = (d, th) => {
    background(th, { seed: 14 });
    header(th, d.title, 0.07);
    const items = (d.items || []).slice(0, 5), n = Math.max(1, items.length);
    const gap = MG.W * 0.035, w = (MG.W * 0.86 - gap * (n - 1)) / n, y = MG.H * 0.38, h = MG.H * 0.36;
    const per = Math.min(1.1, MG.T * 0.7 / n);
    items.forEach((it, i) => {
      const x = MG.W * 0.07 + i * (w + gap);
      const card = el("div", { cls: "abs", style: { left: x + "px", top: y + "px", width: w + "px", height: h + "px", borderRadius: "26px",
        background: `linear-gradient(160deg, ${i % 2 ? th.accent2 : th.accent}, ${th.bg2})`, boxShadow: "0 20px 50px rgba(0,0,0,.35)" } });
      const num = el("div", { cls: "abs txt", style: { left: 0, width: w + "px", top: h * 0.08 + "px", textAlign: "center", fontFamily: FONT_STACK("Bebas Neue"),
        fontSize: h * 0.32 + "px", color: "#fff", opacity: 0.9 }, text: String(i + 1) }, card);
      const tx = el("div", { cls: "abs", style: { left: w * 0.08 + "px", width: w * 0.84 + "px", top: h * 0.48 + "px", height: h * 0.44 + "px", textAlign: "center",
        fontFamily: FONT_STACK("Montserrat"), fontWeight: 800, color: "#fff", whiteSpace: "normal", lineHeight: 1.15 } }, card);
      tx.textContent = it;
      fit(tx, w * 0.84, h * 0.44, h * 0.13, 14);
      const st = 0.4 + i * per;
      tw(card, st, 0.6, { y: [80, 0], opacity: [0, 1], rot: [4, 0] }, "outBack");
      if (i < n - 1) {
        const ar = el("div", { cls: "abs txt", style: { left: (x + w + gap * 0.05) + "px", width: gap * 0.9 + "px", top: (y + h / 2 - MG.H * 0.04) + "px",
          textAlign: "center", color: th.accent, fontFamily: FONT_STACK("Montserrat"), fontWeight: 900, fontSize: MG.H * 0.06 + "px" }, text: "➜" });
        tw(ar, st + per * 0.6, 0.4, { x: [-20, 0], opacity: [0, 1] });
      }
    });
    outro(MG.root);
  };

  // ------------------------------------------------------------------ map
  const REGIONS = {
    world: [[-170, -58], [180, 78]], europe: [[-12, 35], [42, 62]], asia: [[25, -10], [150, 60]], africa: [[-20, -36], [52, 38]],
    "middle east": [[25, 12], [63, 42]], india: [[66, 6], [98, 36]], "south asia": [[60, 5], [100, 38]], bengal: [[85, 20], [93, 27.5]],
    bangladesh: [[87.5, 20.5], [92.8, 26.8]], mediterranean: [[-8, 28], [40, 47]], china: [[72, 17], [136, 54]], japan: [[128, 30], [146, 46]],
    "north america": [[-170, 12], [-50, 72]], "south america": [[-85, -56], [-33, 13]], americas: [[-170, -56], [-33, 72]],
    "united states": [[-125, 24], [-66, 50]], britain: [[-11, 49.5], [2.5, 59]], england: [[-6.5, 49.8], [2, 55.9]], france: [[-5, 41], [10, 51.5]],
    russia: [[25, 40], [180, 78]], egypt: [[24, 21], [37, 32]], greece: [[19, 34], [30, 42]], italy: [[6, 36], [19, 47.5]], rome: [[-10, 25], [45, 55]],
    persia: [[40, 24], [70, 42]], ottoman: [[10, 20], [55, 48]], "southeast asia": [[90, -11], [142, 28]], australia: [[112, -44], [155, -10]],
    pacific: [[110, -50], [-120 + 360, 50]], arabia: [[34, 12], [60, 32]], korea: [[124, 33], [131, 43.5]], germany: [[5.5, 47], [15.5, 55.2]],
    spain: [[-10, 35.5], [4.5, 44]], mughal: [[60, 8], [95, 37]], mongol: [[30, 25], [135, 60]],
  };

  TPL.map = (d, th) => {
    const geo = window.__GEO || { type: "FeatureCollection", features: [] };
    const sea = th.name === "parchment" ? "#c9b48a" : th.bg2;
    const land = th.name === "parchment" ? "#ead9b0" : "#2c3e57";
    const border = th.name === "parchment" ? "#8a6b3e" : "#5a7699";
    el("div", { cls: "abs", style: { left: 0, top: 0, width: MG.W + "px", height: MG.H + "px", background: `radial-gradient(ellipse at center, ${sea}, ${th.bg})` } });
    const nameOf = f => (f.properties && (f.properties.NAME || f.properties.ADMIN || f.properties.name || f.properties.NAME_LONG)) || "";
    const norm = s => String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9 ]/g, "").trim();
    const wanted = (d.highlights || []).map(norm).filter(Boolean);
    const close = (a, b) => a === b || (Math.min(a.length, b.length) >= 5 && (a.includes(b) || b.includes(a)) && Math.min(a.length, b.length) / Math.max(a.length, b.length) > 0.55);
    const isHit = f => { const nm = norm(nameOf(f)); return nm && wanted.some(w => close(nm, w)); };
    const hits = geo.features.filter(isHit);
    // focus box: preset region > highlighted shapes > points > world
    let box = null;
    const fkey = norm(d.focus);
    for (const k in REGIONS) if (fkey && (fkey === k || fkey.includes(k))) { box = REGIONS[k]; break; }
    const pts = (d.points || []).filter(p => isFinite(p.lat) && isFinite(p.lon));
    if (!box && hits.length) { const b = d3.geoBounds({ type: "FeatureCollection", features: hits }); box = [[b[0][0] - 3, b[0][1] - 3], [b[1][0] + 3, b[1][1] + 3]]; }
    if (!box && pts.length) {
      const xs = pts.map(p => p.lon), ys = pts.map(p => p.lat);
      const pad = Math.max(4, (Math.max(...xs) - Math.min(...xs)) * 0.4);
      box = [[Math.min(...xs) - pad, Math.min(...ys) - pad], [Math.max(...xs) + pad, Math.max(...ys) + pad]];
    }
    box = box || REGIONS.world;
    const boxFeat = { type: "MultiPoint", coordinates: [[box[0][0], box[0][1]], [box[1][0], box[0][1]], [box[1][0], box[1][1]], [box[0][0], box[1][1]],
      [(box[0][0] + box[1][0]) / 2, box[0][1]], [(box[0][0] + box[1][0]) / 2, box[1][1]]] };
    const proj = (box === REGIONS.world ? d3.geoNaturalEarth1() : d3.geoMercator()).fitExtent([[MG.W * 0.06, MG.H * 0.14], [MG.W * 0.94, MG.H * 0.94]], boxFeat);
    const path = d3.geoPath(proj);
    const sv = svg("svg", { width: MG.W, height: MG.H }, MG.root);
    sv.style.position = "absolute"; sv.style.left = 0; sv.style.top = 0;
    const cam = svg("g", {}, sv);
    const defs = svg("defs", {}, sv);
    const glow = svg("filter", { id: "glow", x: "-50%", y: "-50%", width: "200%", height: "200%" }, defs);
    svg("feGaussianBlur", { stdDeviation: 8, result: "b" }, glow);
    const fm = svg("feMerge", {}, glow); svg("feMergeNode", { in: "b" }, fm); svg("feMergeNode", { in: "SourceGraphic" }, fm);
    svg("path", { d: path(d3.geoGraticule10()), fill: "none", stroke: th.fg, "stroke-opacity": 0.08, "stroke-width": 1 }, cam);
    for (const f of geo.features) {
      if (isHit(f)) continue;
      svg("path", { d: path(f) || "", fill: land, stroke: border, "stroke-width": 1.2, "stroke-opacity": 0.8 }, cam);
    }
    const n = Math.max(1, hits.length);
    hits.forEach((f, i) => {
      const color = i % 2 ? th.accent2 : th.accent;
      const p = svg("path", { d: path(f) || "", fill: color, stroke: "#fff", "stroke-width": 2.5, filter: "url(#glow)" }, cam);
      const st = 0.8 + i * Math.min(0.8, MG.T * 0.35 / n);
      tw(p, st, 0.8, { opacity: [0, 0.85] }, "out");
      MG.each(t => { if (t > st + 0.8) p._s.opacity = 0.72 + 0.13 * Math.sin((t - st) * 3); });
      const c = path.centroid(f);
      if (isFinite(c[0])) {
        const lab = el("div", { cls: "abs txt", style: { left: (c[0] - 300) + "px", width: "600px", top: (c[1] - MG.H * 0.03) + "px", textAlign: "center",
          fontFamily: FONT_STACK(th.font === "Bebas Neue" ? "Montserrat" : th.font), fontWeight: 900, color: "#fff",
          fontSize: MG.H * 0.04 + "px", textShadow: "0 3px 10px rgba(0,0,0,.8)", textTransform: "uppercase", letterSpacing: "0.05em" } });
        lab.textContent = nameOf(f);
        tw(lab, st + 0.3, 0.6, { opacity: [0, 1], scale: [0.6, 1] }, "outBack");
        lab._cam = c;
      }
    });
    const proj2 = pts.map(p => proj([p.lon, p.lat]));
    if (pts.length >= 2) {
      const route = { type: "LineString", coordinates: pts.map(p => [p.lon, p.lat]) };
      const rp = svg("path", { d: path(route), fill: "none", stroke: th.fg, "stroke-width": 5, "stroke-dasharray": "14 10", "stroke-linecap": "round" }, cam);
      const len = rp.getTotalLength();
      const mask = svg("path", { d: path(route), fill: "none", stroke: th.accent, "stroke-width": 7, "stroke-linecap": "round" }, cam);
      mask._len = len; mask.style.strokeDasharray = len;
      tw(mask, 1.4, Math.max(1, MG.T * 0.45), { draw: [0, 1] }, "inOut");
      tw(rp, 1.2, 0.4, { opacity: [0, 0.6] });
    }
    const placed = [];
    proj2.forEach((p, i) => {
      if (!p) return;
      let ly = p[1] - MG.H * 0.03, side = 1;
      for (const q of placed) if (Math.abs(q[0] - p[0]) < 420 && Math.abs(q[1] - ly) < MG.H * 0.055) { side = -side; if (side > 0) ly += MG.H * 0.06; }
      placed.push([p[0], ly]);
      const st = 1.0 + i * Math.min(0.6, MG.T * 0.3 / Math.max(1, proj2.length));
      for (let k = 0; k < 2; k++) {
        const ring = svg("circle", { cx: p[0], cy: p[1], r: 10, fill: "none", stroke: th.accent, "stroke-width": 4 }, cam);
        MG.each(t => {
          const ph = ((t - st) * 0.8 + k * 0.5) % 1;
          ring.setAttribute("r", 10 + ph * 46); ring._s.opacity = t > st ? (1 - ph) * 0.9 : 0;
        });
      }
      const dot = svg("circle", { cx: p[0], cy: p[1], r: 12, fill: th.accent, stroke: "#fff", "stroke-width": 4 }, cam);
      tw(dot, st, 0.4, { opacity: [0, 1] });
      const lab = el("div", { cls: "abs txt", style: { top: ly + "px", padding: "4px 14px", borderRadius: "10px",
        background: "rgba(0,0,0,0.6)", color: "#fff", fontFamily: FONT_STACK("Montserrat"), fontWeight: 800, fontSize: MG.H * 0.034 + "px" } });
      lab.textContent = pts[i].name;
      if (side > 0) lab.style.left = (p[0] + 22) + "px"; else lab.style.right = (MG.W - p[0] + 22) + "px";
      lab._cam = p;
      tw(lab, st + 0.15, 0.4, { opacity: [0, 1], x: [-20, 0] });
    });
    // camera fly-in: start wide, settle on the focus
    const cx = MG.W / 2, cy = MG.H * 0.54;
    const labels = els.filter(e => e._cam);
    MG.each(t => {
      const k = E.inOut(clamp(t / Math.max(1.2, MG.T * 0.45), 0, 1));
      const s = lerp(0.62, 1.0, k) * (1 + 0.04 * clamp(t / MG.T, 0, 1));
      cam.setAttribute("transform", `translate(${cx * (1 - s)},${cy * (1 - s)}) scale(${s})`);
      for (const l of labels) { l._s.x += (l._cam[0] * s + cx * (1 - s)) - l._cam[0]; l._s.y += (l._cam[1] * s + cy * (1 - s)) - l._cam[1]; }
    });
    // year badge + title
    if (d.year !== undefined && d.year !== null && d.year !== "") {
      const y = Number(d.year);
      const yb = el("div", { cls: "abs txt", style: { left: MG.W * 0.04 + "px", top: MG.H * 0.05 + "px", padding: "6px 30px", borderRadius: "14px",
        background: th.accent, color: th.bg, fontFamily: FONT_STACK("Bebas Neue"), fontSize: MG.H * 0.1 + "px", boxShadow: "0 10px 30px rgba(0,0,0,.4)" } });
      MG.each(t => { const k = E.outExpo(clamp((t - 0.2) / 1.2, 0, 1)); const v = Math.round(y - (1 - k) * 40); yb.textContent = v < 0 ? `${-v} BC` : `${v}`; });
      tw(yb, 0.1, 0.5, { x: [-80, 0], opacity: [0, 1] }, "outBack");
    }
    if (d.title) {
      const tt = el("div", { cls: "abs txt", style: { right: MG.W * 0.04 + "px", top: MG.H * 0.05 + "px", textAlign: "right", fontFamily: FONT_STACK(th.font),
        fontWeight: 900, color: th.fg, textShadow: "0 4px 16px rgba(0,0,0,.6)", background: "rgba(0,0,0,0.45)", padding: "6px 26px", borderRadius: "16px" } });
      tt.textContent = d.title;
      fit(tt, MG.W * 0.6, MG.H * 0.1, MG.H * 0.065);
      tw(tt, 0.3, 0.6, { y: [-30, 0], opacity: [0, 1] });
    }
    // compass
    const cp = el("div", { cls: "abs txt", style: { right: MG.W * 0.035 + "px", bottom: MG.H * 0.05 + "px", fontSize: MG.H * 0.08 + "px", color: th.fg, opacity: 0.8,
      fontFamily: FONT_STACK("Montserrat") }, text: "🧭" });
    tw(cp, 0.5, 1, { rot: [-90, 0], opacity: [0, 0.85] }, "outBack");
    if (d.credit) el("div", { cls: "abs txt", style: { left: MG.W * 0.02 + "px", bottom: MG.H * 0.015 + "px", fontFamily: FONT_STACK("Montserrat"),
      fontWeight: 400, fontSize: MG.H * 0.018 + "px", color: th.fg, opacity: 0.55 }, text: d.credit });
    outro(MG.root);
  };

  // ------------------------------------------------------------------ overlays (transparent)
  TPL.lower_third = (d, th) => {
    const H = MG.H, W = MG.W, portrait = H > W;
    const x0 = W * (portrait ? 0.06 : 0.05), y0 = H * (portrait ? 0.6 : 0.64);
    const bar = el("div", { cls: "abs", style: { left: x0 + "px", top: y0 + "px", width: (portrait ? W * 0.7 : W * 0.36) + "px", height: H * 0.075 + "px",
      background: `linear-gradient(90deg, ${th.accent}, ${th.accent2})`, borderRadius: "10px 30px 30px 10px", boxShadow: "0 10px 30px rgba(0,0,0,.35)" }, origin: "0% 50%" });
    const nm = el("div", { cls: "abs txt", style: { left: (x0 + W * 0.018) + "px", top: (y0 + H * 0.008) + "px", fontFamily: FONT_STACK("Montserrat"), fontWeight: 900,
      color: "#111", fontSize: H * 0.05 + "px" }, text: d.title || "" });
    fit(nm, (portrait ? W * 0.65 : W * 0.33), H * 0.065, H * 0.05);
    const role = el("div", { cls: "abs txt", style: { left: (x0 + W * 0.018) + "px", top: (y0 + H * 0.085) + "px", padding: "4px 16px", borderRadius: "8px",
      background: "rgba(0,0,0,0.65)", fontFamily: FONT_STACK("Montserrat"), fontWeight: 700, color: "#fff", fontSize: H * 0.03 + "px" }, text: d.subtitle || "" });
    if (!d.subtitle) role.style.display = "none";
    const T = MG.T;
    tw(bar, 0.0, 0.5, { sx: [0, 1] }, "outExpo"); tw(bar, T - 0.45, 0.4, { sx: [1, 0] }, "in");
    tw(nm, 0.2, 0.5, { x: [-30, 0], opacity: [0, 1] }); tw(nm, T - 0.5, 0.3, { opacity: [1, 0] });
    tw(role, 0.35, 0.5, { y: [-20, 0], opacity: [0, 1] }); tw(role, T - 0.5, 0.3, { opacity: [1, 0] });
  };

  TPL.caption = (d, th) => {
    const H = MG.H, W = MG.W;
    const pill = el("div", { cls: "abs txt", style: { left: W * 0.04 + "px", top: H * 0.06 + "px", padding: `${H * 0.012}px ${W * 0.015}px`, borderRadius: "14px",
      background: "rgba(0,0,0,0.62)", borderLeft: `${W * 0.006}px solid ${th.accent}`, color: "#fff", fontFamily: FONT_STACK(th.font === "Bebas Neue" ? "Montserrat" : th.font),
      fontWeight: 800, fontSize: H * 0.042 + "px", letterSpacing: "0.03em" } });
    const full = d.title || "";
    MG.each(t => { const k = clamp((t - 0.2) / Math.min(1.2, full.length * 0.05), 0, 1); pill.textContent = full.slice(0, Math.ceil(full.length * k)) + (k < 1 ? "▌" : ""); });
    tw(pill, 0.05, 0.4, { opacity: [0, 1], x: [-40, 0] }); tw(pill, MG.T - 0.4, 0.35, { opacity: [1, 0] });
  };

  TPL.wipe = (d, th) => {
    const colors = [th.accent, th.accent2, th.fg];
    colors.forEach((c, i) => {
      const s = el("div", { cls: "abs", style: { left: (-MG.W * 0.2) + "px", top: (-MG.H * 0.5) + "px", width: MG.W * 0.55 + "px", height: MG.H * 2 + "px", background: c },
        s: { rot: 18 } });
      tw(s, i * 0.06, MG.T - 0.12, { x: [-MG.W * 0.7, MG.W * 1.5] }, "inOut");
    });
  };

  TPL.endcard = (d, th) => {
    background(th, { image: d.image, blur: 22, bright: 0.35, seed: 21 });
    const W = MG.W, H = MG.H, portrait = H > W;
    const tx = el("div", { cls: "abs", style: { left: W * 0.08 + "px", width: W * 0.84 + "px", top: H * (portrait ? 0.2 : 0.12) + "px", height: H * 0.2 + "px",
      textAlign: "center", fontFamily: FONT_STACK(th.font), fontWeight: 900, color: th.fg, whiteSpace: "normal", lineHeight: 1.1, textShadow: "0 8px 30px rgba(0,0,0,.6)" } });
    tx.textContent = d.title || "Thanks for watching!";
    fit(tx, W * 0.84, H * 0.2, H * 0.085);
    tw(tx, 0.1, 0.7, { y: [-50, 0], opacity: [0, 1], blur: [10, 0] }, "outExpo");
    const bw = Math.min(W * 0.5, H * 0.62), bh = H * 0.11;
    const btn = el("div", { cls: "abs txt", style: { left: (W - bw) / 2 + "px", top: H * (portrait ? 0.48 : 0.4) + "px", width: bw + "px", height: bh + "px",
      borderRadius: bh / 2 + "px", background: "#e62117", color: "#fff", display: "flex", alignItems: "center", justifyContent: "center",
      fontFamily: FONT_STACK("Montserrat"), fontWeight: 900, fontSize: bh * 0.42 + "px", letterSpacing: "0.06em", boxShadow: "0 12px 40px rgba(230,33,23,.5)" }, text: "SUBSCRIBE" });
    tw(btn, 0.4, 0.6, { scale: [0, 1] }, "outElastic");
    const click = 1.5;
    tw(btn, click, 0.12, { scale: [1, 0.9] }, "out"); tw(btn, click + 0.12, 0.3, { scale: [0.9, 1] }, "outBack");
    MG.each(t => { if (t > click + 0.05) { btn.textContent = "SUBSCRIBED ✓"; btn.style.background = "#606060"; btn.style.boxShadow = "none"; } });
    const bell = el("div", { cls: "abs txt", style: { left: ((W + bw) / 2 + W * 0.015) + "px", top: (H * (portrait ? 0.48 : 0.4) + bh * 0.08) + "px", fontSize: bh * 0.8 + "px",
      fontFamily: FONT_STACK("Montserrat") }, text: "🔔" });
    tw(bell, click + 0.2, 0.4, { scale: [0, 1] }, "outBack");
    MG.each(t => { if (t > click + 0.6) bell._s.rot = Math.sin((t - click) * 18) * 18 * Math.exp(-(t - click - 0.6) * 1.5); });
    const cur = el("div", { cls: "abs txt", style: { fontSize: bh * 0.7 + "px", left: (W / 2 + bw * 0.2) + "px", top: (H * (portrait ? 0.48 : 0.4) + bh * 0.4) + "px",
      fontFamily: FONT_STACK("Montserrat") }, text: "👆" });
    tw(cur, 0.7, 0.7, { x: [W * 0.25, 0], y: [H * 0.3, 0], opacity: [0, 1] }, "outExpo");
    tw(cur, click + 0.6, 0.4, { opacity: [1, 0] });
    if (d.subtitle) {
      const ch = el("div", { cls: "abs txt", style: { left: 0, width: W + "px", top: H * (portrait ? 0.62 : 0.56) + "px", textAlign: "center", fontFamily: FONT_STACK("Montserrat"),
        fontWeight: 800, color: th.accent, fontSize: H * 0.045 + "px", letterSpacing: "0.1em" }, text: d.subtitle.toUpperCase() });
      tw(ch, 0.8, 0.6, { opacity: [0, 1] });
    }
    if (!portrait) {  // room for YouTube end-screen "watch next" elements
      [0, 1].forEach(i => {
        const fr = el("div", { cls: "abs", style: { left: (W * (0.18 + i * 0.36)) + "px", top: H * 0.66 + "px", width: W * 0.28 + "px", height: H * 0.26 + "px",
          borderRadius: "18px", border: `4px solid ${th.accent}88`, background: "rgba(255,255,255,0.06)" } });
        tw(fr, 1.0 + i * 0.15, 0.6, { y: [60, 0], opacity: [0, 1] });
      });
    }
  };

  // ------------------------------------------------------------------ build
  MG.build = function (spec) {
    tracks = []; updaters = []; els = [];
    MG.W = spec.W; MG.H = spec.H; MG.T = Math.max(0.5, spec.duration);
    const stage = document.getElementById("stage");
    stage.innerHTML = "";
    stage.style.width = MG.W + "px"; stage.style.height = MG.H + "px";
    MG.root = stage;
    stage._s = Object.assign({}, BASE); stage._base = Object.assign({}, BASE); stage._origin = "50% 50%"; els.push(stage);
    const th = Object.assign({ name: spec.themeName || "modern" }, spec.theme || {});
    const fn = TPL[spec.template] || TPL.title;
    fn(spec.data || {}, th);
    MG.seek(0);
    return true;
  };
})();
