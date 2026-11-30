/*
 * Infographics and cards for the flat explainer style. All drawn in screen space (on top of the scene),
 * all animated as a pure function of time.
 *
 * spec.graphic = { template, ...data }
 * Templates: clock, checklist, scale, phone_chat, card, note, bricks, compare, rating, chips, big_text,
 *            counter, bars, steps, timeline, title_card, lesson_card, icon_big, icon_row, vs, quote, list
 */
(function () {
  const { clamp, lerp, prog, esc, f, shade } = FS.util;
  const gfx = (FS.gfx = {});
  let upd = null;

  const div = (parent, css, html, cls) => {
    const d = document.createElement("div");
    d.className = "a " + (cls || "sans");
    Object.assign(d.style, css || {});
    if (html != null) d.innerHTML = html;
    parent.appendChild(d);
    return d;
  };
  const hl = (t, h) => FS.highlight(t || "", h || []);
  const appear = (el, k, dy = 20, scale = false) => {
    el.style.opacity = clamp(k);
    el.style.transform = (el.dataset.base || "") + ` translateY(${f((1 - k) * dy)}px)` + (scale ? ` scale(${f(0.7 + 0.3 * k)})` : "");
  };
  const bengaliNum = (n, lang) => (lang === "bn" ? String(n).replace(/\d/g, (d) => "০১২৩৪৫৬৭৮৯"[d]) : String(n));

  const T = {};

  // ---------------------------------------------------------------- clock (time passing, lateness)
  T.clock = (g, box, E) => {
    const { P, px } = E;
    const size = Math.min(box.w, box.h) * 0.82;
    const lab = g.label ? div(box.el, { left: "0", width: "100%", top: "0", textAlign: "center", fontSize: px(32) + "px", fontWeight: 500, color: P.ink }, esc(g.label)) : null;
    const svgW = size;
    const holder = div(box.el, { left: (box.w - svgW) / 2 + "px", top: (lab ? px(70) : 0) + "px", width: svgW + "px", height: svgW + "px" }, "");
    holder.innerHTML = `<svg viewBox="-110 -110 220 220" width="${svgW}" height="${svgW}"><circle r="100" fill="${P.card}" stroke="${P.ink}" stroke-width="5"/>` +
      `<path id="pie" fill="${P.accent}" opacity="0.32"/>` +
      Array.from({ length: 12 }, (_, i) => { const a = (i * 30) * Math.PI / 180; return `<line x1="${f(Math.sin(a) * 86)}" y1="${f(-Math.cos(a) * 86)}" x2="${f(Math.sin(a) * 94)}" y2="${f(-Math.cos(a) * 94)}" stroke="${P.ink}" stroke-width="${i % 3 ? 2 : 4}"/>`; }).join("") +
      `<line id="hand" x1="0" y1="0" x2="0" y2="-80" stroke="${P.accent}" stroke-width="5" stroke-linecap="round"/><circle r="6" fill="${P.ink}"/></svg>`;
    const pie = holder.querySelector("#pie"), hand = holder.querySelector("#hand");
    const from = (g.from_min || 0) * 6, to = (g.to_min != null ? g.to_min : 40) * 6;
    return (t, D) => {
      if (lab) appear(lab, prog(t, 0, 0.4));
      appear(holder, prog(t, 0.05, 0.45), 20, true);
      const k = prog(t, 0.35, Math.max(0.6, D * 0.55), "io");
      const ang = lerp(from, to, k);
      hand.setAttribute("transform", `rotate(${f(ang)})`);
      const a0 = (from - 90) * Math.PI / 180, a1 = (ang - 90) * Math.PI / 180, large = ang - from > 180 ? 1 : 0;
      pie.setAttribute("d", ang - from < 0.5 ? "" : `M0,0 L${f(Math.cos(a0) * 100)},${f(Math.sin(a0) * 100)} A100,100 0 ${large} 1 ${f(Math.cos(a1) * 100)},${f(Math.sin(a1) * 100)} Z`);
    };
  };

  // ---------------------------------------------------------------- checklist (what's good / what's broken)
  T.checklist = (g, box, E) => {
    const { P, px } = E;
    const items = (g.items || []).slice(0, 6);
    const card = div(box.el, { left: (box.w * 0.08) + "px", width: (box.w * 0.84) + "px", top: px(10) + "px", background: P.card, borderRadius: px(18) + "px",
      boxShadow: `0 ${px(8)}px ${px(30)}px rgba(60,40,20,.14)`, padding: `${px(26)}px ${px(30)}px` }, "");
    if (g.title) div(card, { position: "relative", fontSize: px(30) + "px", color: P.inkSoft, marginBottom: px(10) + "px", fontWeight: 500 }, esc(g.title));
    const rows = items.map((it) => {
      const r = document.createElement("div");
      r.className = "sans";
      const st = it.state || "ok", n = Math.max(1, Math.min(3, it.count || (st === "ok" ? 1 : 3)));
      Object.assign(r.style, { display: "flex", alignItems: "center", justifyContent: "space-between", padding: `${px(14)}px ${px(16)}px`,
        borderBottom: `${px(2)}px solid rgba(42,36,33,.08)`, fontSize: px(48) + "px", color: P.ink, fontWeight: 600, borderRadius: px(10) + "px" });
      r.innerHTML = `<span>${esc(it.label)}</span><span class="ic">${Array.from({ length: n }, (_, i) =>
        `<span class="i" data-i="${i}" style="display:inline-block;margin-left:${px(6)}px;position:relative;width:${px(40)}px;height:${px(40)}px">` +
        `<span class="x" style="position:absolute;left:0;top:0">${FS.icon("cross", px(40), "#c94a20")}</span>` +
        `<span class="v" style="position:absolute;left:0;top:0">${FS.icon("check", px(40), P.teal2)}</span></span>`).join("")}</span>`;
      card.appendChild(r);
      r._st = st;
      return r;
    });
    const btn = g.button ? div(card, { position: "relative", margin: `${px(18)}px auto 0`, width: "max-content", padding: `${px(4)}px ${px(22)}px`,
      borderRadius: px(30) + "px", background: P.accent, color: "#fff", fontSize: px(24) + "px", opacity: 0.85 }, esc(g.button)) : null;
    return (t, D) => {
      appear(card, prog(t, 0, 0.45), 30);
      const step = Math.min(0.75, (D * 0.7) / Math.max(1, rows.length));
      rows.forEach((r, i) => {
        const st = revealAt(g, i, 0.3 + i * step);
        r.style.opacity = clamp(prog(t, st, 0.3) + 0.0);
        const bad = r._st === "bad" || r._st === "fix";
        const fixed = r._st === "fix" && t > D * 0.55;
        r.style.background = bad && !fixed ? "rgba(201,74,32,.10)" : fixed ? "rgba(43,95,88,.10)" : "transparent";
        r.querySelectorAll(".i").forEach((ic) => {
          const j = +ic.dataset.i, k = prog(t, st + 0.15 + j * 0.12, 0.3, "back");
          ic.style.transform = `scale(${f(k)})`;
          const showCross = bad && !(r._st === "fix" && t > D * 0.55 + j * 0.15);
          ic.querySelector(".x").style.opacity = showCross ? 1 : 0;
          ic.querySelector(".v").style.opacity = showCross ? 0 : 1;
        });
      });
      if (btn) btn.style.opacity = 0.85 * prog(t, 0.3 + rows.length * step, 0.3);
    };
  };

  // ---------------------------------------------------------------- balance scale
  T.scale = (g, box, E) => {
    const { P, px } = E;
    const w = box.w * 0.9, h = w * 0.62;
    const holder = div(box.el, { left: (box.w - w) / 2 + "px", top: (box.h - h) / 2 + "px", width: w + "px", height: h + "px" }, "");
    const L = g.left || {}, R = g.right || {};
    const icons = (it, x) => (it.icons || (it.icon ? [it.icon] : [])).slice(0, 3).map((n, i, arr) =>
      `<g transform="translate(${f(x + (i - (arr.length - 1) / 2) * 34 - 16)},-40) scale(1.35)" fill="none" stroke="${P.accent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${FS.icon(n, 24, P.accent).replace(/^<svg[^>]*>|<\/svg>$/g, "")}</g>`).join("");
    holder.innerHTML = `<svg viewBox="-300 -230 600 370" width="${w}" height="${h}">` +
      `<line x1="0" y1="-180" x2="0" y2="120" stroke="${P.ink}" stroke-width="10" stroke-linecap="round"/><rect x="-80" y="118" width="160" height="12" rx="6" fill="${P.ink}"/>` +
      `<g id="beam"><line x1="-230" y1="-170" x2="230" y2="-170" stroke="${P.ink}" stroke-width="9" stroke-linecap="round"/>` +
      `<g id="pl" transform="translate(-230,-170)"><line x1="0" y1="0" x2="-60" y2="90" stroke="${P.inkSoft}" stroke-width="3"/><line x1="0" y1="0" x2="60" y2="90" stroke="${P.inkSoft}" stroke-width="3"/>` +
      `<path d="M-80,90 L80,90 Q70,120 0,122 Q-70,120 -80,90 Z" fill="${P.accent2}"/>${icons(L, 0).replace(/translate\(([-\d.]+),-40\)/g, (m, x) => `translate(${x},48)`)}</g>` +
      `<g id="pr" transform="translate(230,-170)"><line x1="0" y1="0" x2="-60" y2="90" stroke="${P.inkSoft}" stroke-width="3"/><line x1="0" y1="0" x2="60" y2="90" stroke="${P.inkSoft}" stroke-width="3"/>` +
      `<path d="M-80,90 L80,90 Q70,120 0,122 Q-70,120 -80,90 Z" fill="${P.accent2}"/>${icons(R, 0).replace(/translate\(([-\d.]+),-40\)/g, (m, x) => `translate(${x},48)`)}</g></g></svg>`;
    const chip = (txt, side) => div(holder, { top: (h * 0.80) + "px", left: side < 0 ? "6%" : "auto", right: side > 0 ? "6%" : "auto", padding: `${px(4)}px ${px(18)}px`,
      background: side < 0 ? P.accent2 : P.accent, color: side < 0 ? P.ink : "#fff", borderRadius: px(10) + "px", fontSize: px(24) + "px", fontWeight: 600, whiteSpace: "nowrap" }, esc(txt));
    const cl = L.label ? chip(L.label, -1) : null, cr = R.label ? chip(R.label, 1) : null;
    const beam = holder.querySelector("#beam"), pl = holder.querySelector("#pl"), pr = holder.querySelector("#pr");
    const tilt = { left: -14, right: 14, even: 0 }[g.tilt || "right"] ?? (+g.tilt || 0);
    return (t, D) => {
      appear(holder, prog(t, 0, 0.45), 20);
      const k = prog(t, D * 0.35, 0.9, "back");
      const a = tilt * k;
      beam.setAttribute("transform", `translate(0,0) rotate(${f(a)} 0 -170)`);
      pl.setAttribute("transform", `translate(-230,-170) rotate(${f(-a)})`);
      pr.setAttribute("transform", `translate(230,-170) rotate(${f(-a)})`);
      const dy = Math.sin(a * Math.PI / 180) * 230 * (h / 370);
      if (cl) { cl.style.opacity = prog(t, 0.3, 0.4); cl.style.transform = `translateY(${f(-dy)}px)`; }
      if (cr) { cr.style.opacity = prog(t, 0.5, 0.4); cr.style.transform = `translateY(${f(dy)}px)`; }
    };
  };

  // ---------------------------------------------------------------- phone with a group chat
  T.phone_chat = (g, box, E) => {
    const { P, px } = E;
    const pw = Math.min(box.w * 0.74, box.h * 0.58), ph = Math.min(box.h * 0.98, pw * 1.7);
    const phone = div(box.el, { left: (box.w - pw) / 2 + "px", top: (box.h - ph) / 2 + "px", width: pw + "px", height: ph + "px", background: "#2b2a2e",
      borderRadius: px(46) + "px", padding: px(16) + "px", boxShadow: `0 ${px(10)}px ${px(36)}px rgba(40,30,20,.25)` }, "");
    const scr = div(phone, { position: "relative", width: "100%", height: "100%", background: "#f4f1ea", borderRadius: px(32) + "px", overflow: "hidden" }, "");
    div(scr, { position: "relative", background: P.teal, color: "#fff", padding: `${px(18)}px ${px(22)}px`, fontSize: px(26) + "px", fontWeight: 600 },
      esc(g.title || "Group") + (g.subtitle ? `<div style="font-size:.65em;opacity:.75;font-weight:500">${esc(g.subtitle)}</div>` : ""));
    const list = div(scr, { position: "relative", padding: px(16) + "px" }, "");
    const colors = [P.maroon2, P.teal2, P.accent, "#6a4f7f", "#4f6f8f"];
    const msgs = (g.messages || []).slice(0, 6).map((m, i) => {
      const d = document.createElement("div");
      d.className = "sans";
      Object.assign(d.style, { display: "flex", gap: px(10) + "px", marginBottom: px(14) + "px", alignItems: "flex-start" });
      d.innerHTML = `<span style="flex:none;width:${px(40)}px;height:${px(40)}px;border-radius:50%;background:${colors[i % colors.length]};color:#fff;font-size:${px(20)}px;display:flex;align-items:center;justify-content:center">${esc((m.name || "?").slice(0, 1))}</span>` +
        `<div style="background:${m.highlight ? "#fde9df" : "#fff"};border-radius:${px(14)}px;padding:${px(8)}px ${px(14)}px;box-shadow:0 ${px(2)}px ${px(6)}px rgba(0,0,0,.06);max-width:82%">` +
        `<div style="font-size:${px(17)}px;color:${P.inkSoft};font-weight:600">${esc(m.name || "")}</div><div style="font-size:${px(23)}px;color:${P.ink};font-weight:500;line-height:1.3">${hl(m.text, m.highlight ? [m.text] : [])}</div></div>`;
      list.appendChild(d);
      return d;
    });
    return (t, D) => {
      appear(phone, prog(t, 0, 0.5), 40);
      const step = Math.min(0.9, (D * 0.7) / Math.max(1, msgs.length));
      msgs.forEach((m, i) => appear(m, prog(t, 0.35 + i * step, 0.3, "back"), 14));
    };
  };

  // ---------------------------------------------------------------- invitation / info card
  T.card = (g, box, E) => {
    const { P, px } = E;
    const w = Math.min(box.w * 0.7, box.h * 0.62), h = w * 1.3;
    const c = div(box.el, { left: (box.w - w) / 2 + "px", top: (box.h - h) / 2 + "px", width: w + "px", height: h + "px", background: P.maroon,
      borderRadius: px(16) + "px", boxShadow: `0 ${px(14)}px ${px(36)}px rgba(40,20,20,.28)`, padding: px(22) + "px", textAlign: "center" }, "");
    const inner = div(c, { position: "relative", width: "100%", height: "100%", border: `${px(3)}px solid ${P.accent2}`, borderRadius: px(8) + "px",
      padding: `${px(40)}px ${px(24)}px`, color: P.cream }, "");
    div(inner, { position: "relative", fontSize: px(56) + "px", color: P.accent2, fontWeight: 600, marginBottom: px(24) + "px" }, esc(g.title || ""), "bnserif");
    (g.lines || []).slice(0, 4).forEach((l) => div(inner, { position: "relative", fontSize: px(28) + "px", marginBottom: px(12) + "px", opacity: 0.92 }, esc(l)));
    if (g.chip) div(inner, { position: "relative", margin: `${px(30)}px auto 0`, width: "max-content", padding: `${px(6)}px ${px(20)}px`, background: P.accent2,
      color: P.maroon, borderRadius: px(30) + "px", fontSize: px(22) + "px", fontWeight: 700 }, esc(g.chip));
    c.dataset.base = "";
    return (t) => {
      const k = prog(t, 0, 0.55, "back");
      c.style.opacity = clamp(k * 2);
      c.style.transform = `rotate(${f(lerp(-8, -2, k))}deg) scale(${f(0.8 + 0.2 * k)})`;
    };
  };

  // ---------------------------------------------------------------- note paper (new rules)
  T.note = (g, box, E) => {
    const { P, px } = E;
    const w = box.w * 0.76, h = Math.min(box.h * 0.95, w * 1.15);
    const n = div(box.el, { left: (box.w - w) / 2 + "px", top: (box.h - h) / 2 + "px", width: w + "px", height: h + "px", background: "#fbf6e6",
      boxShadow: `0 ${px(10)}px ${px(30)}px rgba(40,30,20,.22)`, padding: `${px(40)}px ${px(36)}px`,
      backgroundImage: `repeating-linear-gradient(transparent 0 ${px(58)}px, rgba(120,150,190,.35) ${px(58)}px ${px(60)}px)`, backgroundPosition: `0 ${px(30)}px` }, "");
    const title = div(n, { position: "relative", fontSize: px(46) + "px", color: P.accent, fontWeight: 700, display: "inline-block", borderBottom: `${px(4)}px solid ${P.accent}`, marginBottom: px(20) + "px" }, esc(g.title || ""));
    const lines = (g.lines || []).slice(0, 6).map((l, i) => {
      const d = div(n, { position: "relative", fontSize: px(36) + "px", color: "#2b3a5a", lineHeight: px(60) / px(36), whiteSpace: "nowrap", overflow: "hidden", width: "0%" },
        `${bengaliNum(i + 1, g.lang)}. ${esc(l)}`);
      return d;
    });
    return (t, D) => {
      const k = prog(t, 0, 0.5);
      n.style.opacity = k;
      n.style.transform = `rotate(-2deg) translateY(${f((1 - k) * 30)}px)`;
      title.style.opacity = prog(t, 0.3, 0.3);
      const step = Math.max(0.5, (D * 0.65) / Math.max(1, lines.length));
      lines.forEach((l, i) => { l.style.width = (100 * prog(t, 0.6 + i * step, step * 0.9, "lin")) + "%"; });
    };
  };

  // ---------------------------------------------------------------- bricks (small habits build big things)
  T.bricks = (g, box, E) => {
    const { P, px } = E;
    const labels = (g.labels || []).slice(0, 10);
    // pyramid: bottom row widest (e.g. 6 bricks = 3 + 2 + 1)
    let bottom = 1;
    while ((bottom * (bottom + 1)) / 2 < labels.length) bottom++;
    const rowsN = bottom;
    const bw = Math.min(box.w * 0.3, (box.w * 0.94) / bottom - px(6)), bh = px(96);
    const layout = [];
    let idx = 0;
    for (let r = 0; r < rowsN && idx < labels.length; r++) {
      const n = Math.min(bottom - r, labels.length - idx);
      for (let c = 0; c < n; c++) layout.push({ r, c, n, label: labels[idx++] });
    }
    const baseY = box.h * 0.5 + (rowsN * (bh + px(6))) / 2 + px(30);
    const els = layout.map((b, i) => {
      const x = box.w / 2 + (b.c - (b.n - 1) / 2) * (bw + px(6)) - bw / 2, y = baseY - (b.r + 1) * (bh + px(6));
      return { d: div(box.el, { left: x + "px", top: y + "px", width: bw + "px", height: bh + "px", background: i % 3 === 1 ? shade(P.accent, 0.1) : P.accent,
        color: "#fff", borderRadius: px(6) + "px", fontSize: px(28) + "px", display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center",
        fontWeight: 600, padding: `0 ${px(6)}px`, lineHeight: 1.1 }, esc(b.label)), y };
    });
    const top = g.top ? div(box.el, { left: "50%", top: (baseY - (rowsN + 1) * (bh + px(6)) - px(10)) + "px", padding: `${px(8)}px ${px(26)}px`, background: P.accent2,
      color: P.ink, borderRadius: px(8) + "px", fontSize: px(34) + "px", fontWeight: 700, whiteSpace: "nowrap" }, esc(g.top)) : null;
    return (t, D) => {
      const step = Math.min(0.5, (D * 0.65) / Math.max(1, els.length));
      els.forEach((e, i) => {
        const at = revealAt(g, i, 0.2 + i * step);
        const k = prog(t, at, 0.35, "in");
        e.d.style.opacity = t < at ? 0 : 1;
        e.d.style.transform = `translateY(${f((1 - k) * -px(300))}px)`;
      });
      if (top) { const k = prog(t, 0.2 + els.length * step + 0.1, 0.4, "back"); top.style.opacity = clamp(k); top.style.transform = `translateX(-50%) scale(${f(0.6 + 0.4 * k)})`; }
    };
  };

  // ---------------------------------------------------------------- compare: wrong vs right
  T.compare = (g, box, E) => {
    const { P, px } = E;
    const q = g.question ? div(box.el, { left: 0, width: "100%", top: 0, textAlign: "center", fontSize: px(40) + "px", fontWeight: 600, color: E.dark ? P.cream : P.ink }, esc(g.question), "bnserif") : null;
    const boxCss = (y, border) => ({ left: "8%", width: "84%", top: y + "px", padding: `${px(24)}px`, background: P.card, borderRadius: px(10) + "px",
      border: `${px(4)}px solid ${border}`, textAlign: "center", fontSize: px(58) + "px", fontWeight: 600, color: P.ink });
    const w = div(box.el, boxCss(box.h * 0.18, P.accent), hl("“" + (g.wrong || "") + "”", g.wrong_highlight || []), "bnserif");
    const conn = g.right ? div(box.el, { left: "50%", top: (box.h * 0.48) + "px", width: px(76) + "px", height: px(76) + "px", borderRadius: "50%", background: P.accent,
      color: "#fff", display: "flex", alignItems: "center", justifyContent: "center", fontSize: px(32) + "px", fontWeight: 700 }, esc(g.connector || "×")) : null;
    const r = g.right ? div(box.el, boxCss(box.h * 0.66, P.teal2), hl("“" + g.right + "”", g.right_highlight || []), "bnserif") : null;
    const foot = g.footer ? div(box.el, { left: 0, width: "100%", top: (box.h * 0.95) + "px", textAlign: "center", fontSize: px(24) + "px", color: E.dark ? P.cream : P.inkSoft }, esc(g.footer)) : null;
    return (t, D) => {
      if (q) appear(q, prog(t, 0, 0.4));
      appear(w, prog(t, 0.2, 0.4, "back"), 20, true);
      const dim = r ? prog(t, D * 0.38, 0.4) : 0;
      w.style.background = `rgba(${dim ? "140,138,134" : "251,248,242"},1)`;
      w.style.filter = `grayscale(${f(dim)})`;
      w.style.opacity = clamp(prog(t, 0.2, 0.4)) * (1 - 0.35 * dim);
      if (conn) { const k = prog(t, D * 0.42, 0.35, "back"); conn.style.opacity = clamp(k); conn.style.transform = `translateX(-50%) scale(${f(k)})`; }
      if (r) appear(r, prog(t, D * 0.5, 0.4, "back"), 20, true);
      if (foot) foot.style.opacity = prog(t, D * 0.6, 0.4);
    };
  };

  // ---------------------------------------------------------------- rating (item + stars + badge)
  T.rating = (g, box, E) => {
    const { P, px } = E;
    const ic = div(box.el, { left: "50%", top: (box.h * 0.12) + "px" }, FS.icon(g.icon || "pot", px(180), P.accent2));
    const lab = div(box.el, { left: 0, width: "100%", top: (box.h * 0.12 + px(196)) + "px", textAlign: "center", fontSize: px(38) + "px", fontWeight: 600, color: P.ink }, esc(g.label || ""));
    const n = Math.max(1, Math.min(5, g.stars || 5));
    const stars = div(box.el, { left: "50%", top: (box.h * 0.12 + px(260)) + "px", whiteSpace: "nowrap" },
      Array.from({ length: 5 }, (_, i) => `<span class="s" data-i="${i}" style="display:inline-block;margin:0 ${px(4)}px">${FS.icon("star", px(58), i < n ? "#e2a43e" : "#d6cfc2")}</span>`).join(""));
    const chip = g.chip ? div(box.el, { left: "50%", top: (box.h * 0.12 + px(350)) + "px", padding: `${px(6)}px ${px(20)}px`, background: P.teal, color: "#fff",
      borderRadius: px(30) + "px", fontSize: px(24) + "px", fontWeight: 600, whiteSpace: "nowrap" }, esc(g.chip)) : null;
    return (t) => {
      const k = prog(t, 0, 0.5, "back");
      ic.style.opacity = clamp(k * 2); ic.style.transform = `translateX(-50%) scale(${f(k)})`;
      lab.style.opacity = prog(t, 0.25, 0.3);
      stars.style.transform = "translateX(-50%)";
      stars.querySelectorAll(".s").forEach((s) => { const kk = prog(t, 0.4 + (+s.dataset.i) * 0.12, 0.3, "back"); s.style.transform = `scale(${f(kk)})`; s.style.opacity = clamp(kk * 2); });
      if (chip) { chip.style.opacity = prog(t, 1.1, 0.3); chip.style.transform = "translateX(-50%)"; }
    };
  };

  // ---------------------------------------------------------------- floating chips (people saying things)
  T.chips = (g, box, E) => {
    const { P, px } = E;
    const title = g.title ? div(box.el, { left: 0, width: "100%", top: 0, textAlign: "center", fontSize: px(44) + "px", fontWeight: 600, color: P.ink }, esc(g.title), "bnserif") : null;
    const icons = (g.icons || ["food", "food", "food"]).slice(0, 4);
    const pos = [[0.22, 0.42], [0.72, 0.34], [0.5, 0.7], [0.8, 0.72]];
    const items = icons.map((n, i) => div(box.el, { left: (box.w * pos[i][0]) + "px", top: (box.h * pos[i][1]) + "px" },
      n === "plate" || n === "food" ? `<svg width="${px(200)}" height="${px(80)}" viewBox="-60 -30 120 48"><ellipse cx="0" cy="0" rx="58" ry="20" fill="${P.teal2}"/><ellipse cx="0" cy="-2" rx="44" ry="14" fill="#f4efe6"/><ellipse cx="-12" cy="-6" rx="16" ry="6" fill="#e9dfc9"/><ellipse cx="14" cy="-6" rx="12" ry="5" fill="${P.accent}"/></svg>`
        : FS.icon(n, px(110), P.accent)));
    const chips = (g.items || []).slice(0, 4).map((txt, i) => div(box.el, { left: (box.w * pos[i][0] + px(i % 2 ? -10 : 40)) + "px", top: (box.h * pos[i][1] - px(70)) + "px",
      padding: `${px(6)}px ${px(16)}px`, background: P.card, border: `${px(2)}px solid ${P.ink}`, borderRadius: px(26) + "px", fontSize: px(24) + "px", fontWeight: 600, color: P.ink, whiteSpace: "nowrap" }, esc(txt)));
    if (title) title.dataset.base = "";
    return (t) => {
      if (title) appear(title, prog(t, 0, 0.4));
      items.forEach((it, i) => { const k = prog(t, 0.1 + i * 0.18, 0.4, "back"); it.style.opacity = clamp(k * 2); it.style.transform = `translate(-50%,-50%) scale(${f(k)})`; });
      chips.forEach((c, i) => { const k = prog(t, 0.6 + i * 0.35, 0.35, "back"); c.style.opacity = clamp(k * 2); c.style.transform = `translate(-50%,-50%) scale(${f(k)}) translateY(${f(Math.sin(t * 2 + i) * 3)}px)`; });
    };
  };

  // ---------------------------------------------------------------- big centred text
  T.big_text = (g, box, E) => {
    const { P, px } = E;
    const color = E.dark ? P.cream : P.ink;
    const el = div(box.el, { left: "6%", width: "88%", top: "0", height: "100%", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center",
      textAlign: "center", color, fontWeight: 600, lineHeight: 1.35 }, "", "bnserif");
    const kick = g.kicker ? div(el, { position: "relative", fontSize: px(26) + "px", opacity: 0.7, marginBottom: px(14) + "px" }, esc(g.kicker), "sans") : null;
    const size = g.size || (E.portrait ? 80 : 100);
    const main = div(el, { position: "relative", fontSize: px(size) + "px", width: (box.w * 0.86) + "px", whiteSpace: "normal" }, hl(g.text, g.highlight));
    const sub = g.sub ? div(el, { position: "relative", fontSize: px(30) + "px", opacity: 0.75, marginTop: px(22) + "px", fontWeight: 500 }, esc(g.sub), "sans") : null;
    FS.fit(main, box.w * 0.86, box.h * 0.6, px(size), px(30));
    let ring = null;
    if (g.ring) {
      ring = div(box.el, { left: "50%", top: "50%", width: (box.w * 0.7) + "px", height: (box.w * 0.7) + "px" },
        `<svg viewBox="-110 -110 220 220" width="100%" height="100%"><circle r="100" fill="none" stroke="${color}" stroke-opacity=".18" stroke-width="2"/><line x1="0" y1="20" x2="0" y2="80" stroke="${color}" stroke-opacity=".25" stroke-width="3"/></svg>`);
    }
    return (t, D) => {
      if (kick) kick.style.opacity = 0.7 * prog(t, 0, 0.4);
      const k = prog(t, 0.1, 0.6);
      main.style.opacity = k;
      main.style.transform = `translateY(${f((1 - k) * 16)}px) scale(${f(1 + 0.02 * prog(t, 0, D, "lin"))})`;
      if (sub) sub.style.opacity = 0.75 * prog(t, 0.5, 0.5);
      if (ring) { ring.style.opacity = prog(t, 0, 0.6); ring.style.transform = `translate(-50%,-50%) rotate(${f(t * 6)}deg)`; }
    };
  };

  // ---------------------------------------------------------------- counter
  T.counter = (g, box, E) => {
    const { P, px } = E;
    const color = E.dark ? P.cream : P.ink;
    const num = div(box.el, { left: 0, width: "100%", top: (box.h * 0.28) + "px", textAlign: "center", fontSize: px(150) + "px", fontWeight: 700, color: P.accent }, "0", "bnserif");
    const lab = div(box.el, { left: "8%", width: "84%", top: (box.h * 0.28 + px(190)) + "px", textAlign: "center", fontSize: px(40) + "px", fontWeight: 600, color }, hl(g.label, g.highlight));
    const to = +g.to || 0, from = +g.from || 0, dec = Number.isInteger(to) ? 0 : 1;
    return (t, D) => {
      const k = prog(t, 0.1, Math.min(1.6, D * 0.6), "out");
      const v = lerp(from, to, k);
      const s = (g.prefix || "") + (dec ? v.toFixed(1) : Math.round(v).toLocaleString("en-US")) + (g.suffix || "");
      num.textContent = bengaliNum(s, g.lang);
      appear(num, prog(t, 0, 0.3), 10);
      appear(lab, prog(t, 0.4, 0.4), 16);
    };
  };

  // ---------------------------------------------------------------- bars
  T.bars = (g, box, E) => {
    const { P, px } = E;
    const labels = (g.labels || []).slice(0, 5), vals = (g.values || []).slice(0, labels.length).map(Number);
    const mx = Math.max(1e-9, ...vals);
    const title = g.title ? div(box.el, { left: 0, width: "100%", top: 0, textAlign: "center", fontSize: px(40) + "px", fontWeight: 600, color: P.ink }, esc(g.title), "bnserif") : null;
    const rowH = Math.min(px(110), (box.h * 0.8) / Math.max(1, labels.length));
    const rows = labels.map((l, i) => {
      const y = box.h * 0.16 + i * rowH;
      const lab = div(box.el, { left: "6%", top: y + "px", fontSize: px(28) + "px", fontWeight: 600, color: P.ink }, esc(l));
      const bar = div(box.el, { left: "6%", top: (y + px(40)) + "px", height: px(42) + "px", width: "0px", background: i === vals.indexOf(mx) ? P.accent : P.teal2, borderRadius: px(8) + "px" });
      const val = div(box.el, { top: (y + px(42)) + "px", fontSize: px(28) + "px", fontWeight: 700, color: P.ink }, "");
      return { lab, bar, val, v: vals[i] || 0 };
    });
    return (t, D) => {
      if (title) appear(title, prog(t, 0, 0.4));
      rows.forEach((r, i) => {
        const k = prog(t, 0.25 + i * 0.2, 0.8, "out");
        r.lab.style.opacity = prog(t, 0.2 + i * 0.2, 0.3);
        const w = box.w * 0.7 * (r.v / mx) * k;
        r.bar.style.width = w + "px";
        r.val.style.left = (box.w * 0.06 + w + px(12)) + "px";
        r.val.textContent = bengaliNum(Math.round(r.v * k).toLocaleString("en-US") + (g.unit || ""), g.lang);
        r.val.style.opacity = k > 0.02 ? 1 : 0;
      });
    };
  };

  /** when item i appears: the moment the narrator says it (g.reveal, from the word timings), else a steady stagger */
  const revealAt = (g, i, fallback) => (Array.isArray(g.reveal) && typeof g.reveal[i] === "number" ? Math.max(0.05, g.reveal[i] - 0.12) : fallback);

  // ---------------------------------------------------------------- steps / list / timeline
  const listLike = (kind) => (g, box, E) => {
    const { P, px } = E;
    const items = (g.items || []).slice(0, 6);
    const n = Math.max(1, items.length);
    const big = E.portrait ? 1.25 : 1.1;
    // v5: every item sits on its own card (readable over any scene), big type, a coloured number badge
    const title = g.title ? div(box.el, { left: "50%", top: 0, transform: "translateX(-50%)", textAlign: "center", fontSize: px(50 * big) + "px", fontWeight: 700,
      color: "#fff", background: P.accent, padding: `${px(8)}px ${px(30)}px`, borderRadius: px(14) + "px", whiteSpace: "nowrap",
      boxShadow: `0 ${px(6)}px ${px(18)}px rgba(0,0,0,.22)` }, esc(g.title), "bnserif") : null;
    if (title) title.dataset.base = "translateX(-50%)";
    const top0 = title ? px(100 * big) : 0;
    const gap = px(16);
    const rowH = Math.min(px(118 * big), (box.h - top0 - gap * n) / n);
    if (kind === "timeline") div(box.el, { left: (box.w * 0.1 + px(36 * big)) + "px", top: (top0 + rowH * 0.5) + "px", width: px(5) + "px", height: ((rowH + gap) * (n - 1)) + "px", background: P.accent, opacity: 0.5 });
    const rows = items.map((it, i) => {
      const y = top0 + i * (rowH + gap);
      const txt = typeof it === "string" ? it : (it.text || "");
      const badge = kind === "timeline" ? esc(typeof it === "object" ? (it.year || it.label || "") : "") : kind === "steps" ? bengaliNum(i + 1, g.lang) : "✓";
      const fs = Math.min(px(44 * big), rowH * 0.42);
      const d = div(box.el, { left: "6%", width: "88%", top: y + "px", height: rowH + "px", display: "flex", alignItems: "center", gap: px(22) + "px",
        background: "rgba(251,248,242,0.97)", borderRadius: px(18) + "px", boxShadow: `0 ${px(6)}px ${px(20)}px rgba(30,20,10,.22)`, padding: `0 ${px(26)}px`,
        boxSizing: "border-box", borderLeft: `${px(10)}px solid ${i % 2 ? P.teal2 || P.accent : P.accent}` },
        `<span style="flex:none;min-width:${f(rowH * 0.62)}px;height:${f(rowH * 0.62)}px;padding:0 ${px(10)}px;border-radius:${f(rowH * 0.31)}px;background:${i % 2 ? P.teal2 || P.accent : P.accent};color:#fff;display:flex;align-items:center;justify-content:center;font-size:${f(fs * 0.86)}px;font-weight:800">${badge}</span>` +
        `<span style="font-size:${f(fs)}px;font-weight:700;color:#2a2421;line-height:1.18">${hl(txt, g.highlight)}</span>`);
      return d;
    });
    return (t, D) => {
      if (title) appear(title, prog(t, 0, 0.4), 14, true);
      const step = Math.min(0.9, (D * 0.75) / Math.max(1, rows.length));
      rows.forEach((r, i) => {
        const k = prog(t, revealAt(g, i, 0.25 + i * step), 0.45, "back");
        r.style.opacity = clamp(k * 1.4);
        r.style.transform = `translateX(${f((1 - k) * -40)}px) scale(${f(0.92 + 0.08 * clamp(k))})`;
      });
    };
  };
  T.steps = listLike("steps");
  T.list = listLike("list");
  T.timeline = listLike("timeline");

  // ---------------------------------------------------------------- big icon with a label (door, idea, ...)
  T.icon_big = (g, box, E) => {
    const { P, px } = E;
    const head = g.title ? div(box.el, { left: 0, width: "100%", top: 0, textAlign: "center", fontSize: px(52) + "px", fontWeight: 600, color: E.dark ? P.cream : P.ink }, esc(g.title), "bnserif") : null;
    let art;
    if (g.icon === "door") {
      art = div(box.el, { left: "50%", top: (box.h * 0.16) + "px", width: (box.w * 0.34) + "px", height: (box.w * 0.62) + "px", background: P.wood, border: `${px(6)}px solid ${P.wood2}`, borderRadius: px(4) + "px" },
        `<div style="position:absolute;right:12%;top:52%;width:${px(16)}px;height:${px(16)}px;border-radius:50%;background:#e2b23c"></div>`);
    } else {
      art = div(box.el, { left: "50%", top: (box.h * 0.2) + "px" }, FS.icon(g.icon || "idea", Math.min(box.w, box.h) * 0.42, g.color || P.accent));
    }
    const chip = g.label ? div(box.el, { left: "50%", top: (box.h * 0.82) + "px", padding: `${px(8)}px ${px(24)}px`, background: g.chip_color || P.accent2, color: P.ink, borderRadius: px(10) + "px",
      fontSize: px(34) + "px", fontWeight: 600, whiteSpace: "nowrap", boxShadow: `0 ${px(4)}px ${px(12)}px rgba(0,0,0,.1)` }, esc(g.label)) : null;
    return (t) => {
      if (head) appear(head, prog(t, 0, 0.4));
      const k = prog(t, 0.1, 0.5, "back");
      art.style.opacity = clamp(k * 2); art.style.transform = `translateX(-50%) scale(${f(0.7 + 0.3 * k)})`;
      if (chip) { const kk = prog(t, 0.5, 0.4, "back"); chip.style.opacity = clamp(kk * 2); chip.style.transform = `translateX(-50%) scale(${f(kk)})`; }
    };
  };

  T.icon_row = (g, box, E) => {
    const { P, px } = E;
    const icons = (g.icons || []).slice(0, 5), labels = g.labels || [];
    const cells = icons.map((n, i) => div(box.el, { left: (box.w * (i + 0.5) / icons.length) + "px", top: (box.h * 0.3) + "px", textAlign: "center", width: (box.w / icons.length * 0.9) + "px" },
      `<div style="width:${px(150)}px;height:${px(150)}px;margin:0 auto;border-radius:50%;background:${P.card};display:flex;align-items:center;justify-content:center;box-shadow:0 ${px(6)}px ${px(18)}px rgba(60,40,20,.12)">${FS.icon(n, px(84), i % 2 ? P.teal2 : P.accent)}</div>` +
      `<div style="margin-top:${px(16)}px;font-size:${px(28)}px;font-weight:600;color:${E.dark ? P.cream : P.ink}">${esc(labels[i] || "")}</div>`));
    return (t) => cells.forEach((c, i) => { const k = prog(t, revealAt(g, i, 0.15 + i * 0.35), 0.4, "back"); c.style.opacity = clamp(k * 2); c.style.transform = `translateX(-50%) scale(${f(0.6 + 0.4 * k)})`; });
  };

  T.vs = (g, box, E) => {
    const { P, px } = E;
    const L = g.left || {}, R = g.right || {};
    const pts = [];
    const col = (side, it, c) => {
      const card = div(box.el, { left: side < 0 ? "4%" : "52%", width: "44%", top: (box.h * 0.1) + "px", background: P.card, borderRadius: px(18) + "px",
        padding: px(24) + "px", textAlign: "center", borderTop: `${px(10)}px solid ${c}`, boxShadow: `0 ${px(6)}px ${px(18)}px rgba(60,40,20,.12)` },
        `${it.icon ? FS.icon(it.icon, px(E.portrait ? 110 : 90), c) : ""}<div style="font-size:${px(E.portrait ? 50 : 40)}px;font-weight:700;color:${P.ink};margin:${px(10)}px 0;line-height:1.15">${esc(it.title || "")}</div>`);
      (it.points || []).slice(0, 4).forEach((p) => {
        const d = document.createElement("div");
        d.className = "sans";
        Object.assign(d.style, { fontSize: px(E.portrait ? 40 : 30) + "px", color: P.ink, margin: `${px(E.portrait ? 16 : 10)}px 0`, fontWeight: 600, position: "relative", lineHeight: 1.2 });
        d.innerHTML = esc(p);
        card.appendChild(d);
        pts.push({ d, side });
      });
      return card;
    };
    const a = col(-1, L, P.teal2), b = col(1, R, P.accent);
    const v = div(box.el, { left: "50%", top: (box.h * 0.04) + "px", width: px(80) + "px", height: px(80) + "px", borderRadius: "50%", background: P.ink, color: P.cream,
      display: "flex", alignItems: "center", justifyContent: "center", fontSize: px(30) + "px", fontWeight: 700 }, esc(g.label || "VS"));
    // reveal order: left title, left points, right title, right points (the order the narrator reads them)
    const nl = pts.filter((q) => q.side < 0).length;
    return (t, D) => {
      const step = Math.min(0.9, (D * 0.8) / Math.max(1, pts.length + 2));
      const aT = revealAt(g, 0, 0.1), bT = revealAt(g, nl + 1, 0.3 + (nl + 1) * step);
      appear(a, prog(t, aT, 0.45), 30); appear(b, prog(t, bT, 0.45), 30);
      pts.forEach((q, i) => {
        const idx = q.side < 0 ? i + 1 : i + 2;
        const at = revealAt(g, idx, (q.side < 0 ? aT : bT) + 0.35 + (q.side < 0 ? i : i - nl) * step);
        const k = prog(t, at, 0.35, "back");
        q.d.style.opacity = clamp(k * 1.6);
        q.d.style.transform = `translateY(${f((1 - k) * px(12))}px)`;
      });
      const k = prog(t, Math.min(bT, 0.7), 0.35, "back"); v.style.opacity = clamp(k); v.style.transform = `translateX(-50%) scale(${f(k)})`;
    };
  };

  T.quote = (g, box, E) => {
    const { P, px } = E;
    const color = E.dark ? P.cream : P.ink;
    const m = div(box.el, { left: "8%", width: "84%", top: (box.h * 0.2) + "px", textAlign: "center", color, fontSize: px(56) + "px", lineHeight: 1.35, fontWeight: 600 },
      `<div style="font-size:2.2em;line-height:.6;color:${P.accent}">“</div>${hl(g.text, g.highlight)}`, "bnserif");
    FS.fit(m, box.w * 0.84, box.h * 0.6, px(56), px(28));
    const a = g.author ? div(box.el, { left: 0, width: "100%", top: (box.h * 0.2 + m.offsetHeight + px(30)) + "px", textAlign: "center", fontSize: px(28) + "px", color: P.accent, fontWeight: 600 }, "— " + esc(g.author)) : null;
    return (t) => { appear(m, prog(t, 0.05, 0.6), 18); if (a) a.style.opacity = prog(t, 0.6, 0.5); };
  };

  // ---------------------------------------------------------------- title card (book / series reveal)
  T.title_card = (g, box, E, full) => {
    const { P, px, W, H } = E;
    const fr = E.backdrop ? div(full, {}) : div(full, { left: px(36) + "px", top: px(36) + "px", width: (W - px(72)) + "px", height: (H - px(72)) + "px", border: `${px(2)}px solid rgba(216,165,74,.35)`, borderRadius: px(6) + "px" });
    const col = div(full, { left: 0, width: W + "px", top: (H * 0.36) + "px", textAlign: "center", color: P.cream }, "");
    const book = div(col, { position: "relative", margin: "0 auto", width: px(110) + "px", height: px(140) + "px", background: P.cream, borderRadius: px(8) + "px",
      display: "flex", alignItems: "center", justifyContent: "center", boxShadow: `0 ${px(8)}px ${px(20)}px rgba(0,0,0,.3)` }, FS.icon(g.icon || "target", px(54), P.maroon));
    const kick = div(col, { position: "relative", marginTop: px(34) + "px", fontSize: px(26) + "px", color: P.accent2, fontWeight: 600 }, esc(g.kicker || ""));
    const title = div(col, { position: "relative", margin: `${px(18)}px auto 0`, width: (W * 0.8) + "px", fontSize: px(64) + "px", fontWeight: 600, lineHeight: 1.15, letterSpacing: ".02em", textTransform: "uppercase" }, esc(g.title || ""), "serif");
    FS.fit(title, W * 0.8, px(240), px(64), px(30));
    const num = g.number ? div(col, { position: "relative", marginTop: px(30) + "px", fontSize: px(30) + "px", color: P.accent2, letterSpacing: ".3em" }, esc(g.number), "serif") : null;
    const ln = g.number ? div(col, { position: "relative", margin: `${px(6)}px auto 0`, width: px(150) + "px", height: px(2) + "px", background: P.accent2, opacity: 0.6 }) : null;
    const sub = g.subtitle ? div(col, { position: "relative", marginTop: px(26) + "px", fontSize: px(40) + "px", fontStyle: "italic", opacity: 0.92 }, esc(g.subtitle), "serif") : null;
    const lead = g.lead ? div(full, { left: 0, width: W + "px", top: (H * 0.76) + "px", textAlign: "center", color: P.cream, fontSize: px(30) + "px", opacity: 0.75 }, esc(g.lead)) : null;
    return (t, D) => {
      fr.style.opacity = prog(t, 0, 0.6);
      appear(book, prog(t, 0.05, 0.5, "back"), 20, true);
      kick.style.opacity = prog(t, 0.35, 0.4);
      appear(title, prog(t, 0.5, 0.5), 18);
      if (num) { num.style.opacity = prog(t, Math.min(D * 0.5, 1.2), 0.4); ln.style.opacity = 0.6 * prog(t, Math.min(D * 0.5, 1.2), 0.4); }
      if (sub) appear(sub, prog(t, Math.min(D * 0.6, 1.5), 0.5), 14);
      if (lead) lead.style.opacity = 0.75 * prog(t, 0.2, 0.5);
    };
  };

  // ---------------------------------------------------------------- final lesson card + follow button
  T.lesson_card = (g, box, E, full) => {
    const { P, px, W, H } = E;
    const fr = E.backdrop ? div(full, {}) : div(full, { left: px(36) + "px", top: px(36) + "px", width: (W - px(72)) + "px", height: (H - px(72)) + "px", border: `${px(2)}px solid rgba(216,165,74,.35)`, borderRadius: px(6) + "px" });
    const col = div(full, { left: 0, width: W + "px", top: (H * 0.38) + "px", textAlign: "center", color: P.cream }, "");
    const main = div(col, { position: "relative", margin: "0 auto", width: (W * 0.8) + "px", fontSize: px(66) + "px", fontWeight: 600, lineHeight: 1.35 }, hl(g.text, g.highlight), "bnserif");
    main.style.setProperty("--accent", P.accent2);
    FS.fit(main, W * 0.8, px(300), px(66), px(30));
    const ln = div(col, { position: "relative", margin: `${px(34)}px auto 0`, width: px(90) + "px", height: px(2) + "px", background: P.accent2, opacity: 0.7 });
    const sub = g.sub ? div(col, { position: "relative", marginTop: px(26) + "px", fontSize: px(26) + "px", opacity: 0.8 }, esc(g.sub)) : null;
    const cta = g.cta ? div(col, { position: "relative", margin: `${px(26)}px auto 0`, width: "max-content", padding: `${px(10)}px ${px(30)}px`, border: `${px(2)}px solid ${P.accent2}`,
      borderRadius: px(40) + "px", fontSize: px(28) + "px" }, hl(g.cta, g.cta_highlight || [])) : null;
    if (cta) cta.style.setProperty("--accent", P.accent2);
    return (t) => {
      fr.style.opacity = prog(t, 0, 0.6);
      appear(main, prog(t, 0.15, 0.6), 18);
      ln.style.opacity = 0.7 * prog(t, 0.6, 0.4);
      if (sub) sub.style.opacity = 0.8 * prog(t, 0.8, 0.4);
      if (cta) { const k = prog(t, 1.1, 0.45, "back"); cta.style.opacity = clamp(k * 2); cta.style.transform = `scale(${f(0.8 + 0.2 * k)})`; }
    };
  };


  // ---------------------------------------------------------------- outro_credit (v8 subtle book/psychology credit at end)
  T.outro_credit = (g, box, E) => {
    const { px } = E;
    const wrap = div(box.el, {
      left: "50%", bottom: px(E.portrait ? 260 : 120) + "px", transform: "translateX(-50%)",
      width: (E.W * (E.portrait ? 0.88 : 0.62)) + "px",
      background: "rgba(20, 26, 24, 0.90)", border: `${px(2)}px solid rgba(216,165,74,0.55)`,
      borderRadius: px(18) + "px", padding: `${px(20)}px ${px(30)}px`, textAlign: "center",
      boxShadow: `0 ${px(10)}px ${px(32)}px rgba(0,0,0,0.42)`, backdropFilter: "blur(6px)"
    }, "");
    const kicker = g.kicker ? `<div style="font-size:${px(22)}px;letter-spacing:0.06em;color:#ffd466;font-weight:700;margin-bottom:${px(4)}px">${esc(g.kicker)}</div>` : "";
    const title = `<div style="font-size:${px(34)}px;color:#ffffff;font-weight:700;line-height:1.25">${esc(g.title || g.text || "")}</div>`;
    const sub = g.subtitle ? `<div style="font-size:${px(24)}px;color:#d6cfc2;font-weight:500;margin-top:${px(6)}px">${esc(g.subtitle)}</div>` : "";
    wrap.innerHTML = kicker + title + sub;
    wrap.dataset.base = "translateX(-50%)";
    return (t) => { appear(wrap, prog(t, 0.15, 0.55, "out"), 24); };
  };

    gfx.TEMPLATES = Object.keys(T);

  gfx.build = function (spec, ui, E) {
    upd = null;
    const g = spec.graphic;
    if (!g || !T[g.template]) return;
    const { W, H, portrait, px } = E;
    E.dark = ["dark", "maroon", "night_plain", "study_night"].includes((spec.set || {}).name) || !!spec.dark_ui || !!E.dark;
    E.backdrop = !!spec.backdrop;
    // content box: between the header and the caption card
    const top = portrait ? H * 0.17 : H * 0.14, bottom = spec.caption && spec.caption.text ? (portrait ? H * 0.73 : H * 0.76) : (portrait ? H * 0.86 : H * 0.9);
    const bw = portrait ? W * 0.9 : Math.min(W * 0.62, (bottom - top) * 1.3);
    const el = div(ui, { left: (W - bw) / 2 + "px", top: top + "px", width: bw + "px", height: (bottom - top) + "px" }, "");
    el.id = "gfx";
    const full = ["title_card", "lesson_card"].includes(g.template) ? div(ui, { left: 0, top: 0, width: W + "px", height: H + "px" }, "") : null;
    if (full && E.backdrop) {  // over a living scene: the card is a framed panel, the story stays visible around it
      const pw = portrait ? W * 0.88 : W * 0.62, ph = (portrait ? H * 0.42 : H * 0.62) * (g.template === "lesson_card" ? 0.8 : 1);
      const panel = div(full, { left: (W - pw) / 2 + "px", top: (portrait ? H * 0.3 : H * 0.22) + "px", width: pw + "px", height: ph + "px",
        background: "rgba(58,22,30,0.9)", borderRadius: E.px(26) + "px", boxShadow: `0 ${E.px(18)}px ${E.px(50)}px rgba(0,0,0,.45)`,
        border: `${E.px(2)}px solid rgba(216,165,74,.45)` });
      panel.id = "gpanel";
    }
    upd = T[g.template](g, { el, w: bw, h: bottom - top }, E, full);
  };
  gfx.seek = function (t, spec) { if (upd) upd(t, spec.duration); };
})();
