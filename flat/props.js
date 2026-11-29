/*
 * Props (things in the world), items held in hands, emotes above heads, and a flat icon set.
 */
(function () {
  const { clamp, lerp, prog, shade, S, f, esc } = FS.util;
  const props = (FS.props = {});

  // ------------------------------------------------------------------ icons (24x24, stroke style)
  const IC = {
    calendar: '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/><path d="M7 14h2M11 14h2M15 14h2M7 17h2M11 17h2" stroke-width="2.2"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    briefcase: '<rect x="3" y="7" width="18" height="13" rx="2.5"/><path d="M9 7V5h6v2M3 12h18"/>',
    tie: '<path d="M10 3h4l-1 3 2 10-3 5-3-5 2-10z" fill="currentColor"/>',
    star: '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z" fill="currentColor"/>',
    doc: '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    heart: '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z" fill="currentColor"/>',
    phone: '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18.5h2"/>',
    idea: '<path d="M9 17h6M10 20h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>',
    money: '<rect x="2.5" y="6" width="19" height="12" rx="2"/><circle cx="12" cy="12" r="3"/><path d="M6 9v.01M18 15v.01"/>',
    coin: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v10M9.5 9.5c0-1 1-1.6 2.5-1.6s2.5.7 2.5 1.6-1 1.5-2.5 1.5-2.5.6-2.5 1.6 1 1.6 2.5 1.6 2.5-.6 2.5-1.6"/>',
    check: '<circle cx="12" cy="12" r="9.5" fill="currentColor" stroke="none"/><path d="M7.5 12.5l3 3 6-6.5" stroke="#fff" stroke-width="2.4"/>',
    cross: '<circle cx="12" cy="12" r="9.5" fill="currentColor" stroke="none"/><path d="M8.5 8.5l7 7M15.5 8.5l-7 7" stroke="#fff" stroke-width="2.4"/>',
    home: '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/>',
    book: '<path d="M4 4.5A1.5 1.5 0 0 1 5.5 3H20v15H5.5A1.5 1.5 0 0 0 4 19.5z"/><path d="M4 19.5A1.5 1.5 0 0 0 5.5 21H20v-3"/>',
    gift: '<rect x="3" y="8" width="18" height="13" rx="1.5"/><path d="M12 8v13M3 12h18M12 8c-2-4-6-4-6-1.5S10 8 12 8zm0 0c2-4 6-4 6-1.5S14 8 12 8z"/>',
    cake: '<path d="M4 21V12h16v9zM4 15c2 1.5 4 1.5 6 0s4-1.5 6 0 3 1.5 4 0M12 12V8"/><path d="M12 4.5c1 1 1 2 0 3-1-1-1-2 0-3z" fill="currentColor"/>',
    coffee: '<path d="M4 9h13v5a6 6 0 0 1-6 6h-1a6 6 0 0 1-6-6zM17 11h1.5a2.5 2.5 0 0 1 0 5H17M8 3v3M12 3v3"/>',
    tea: '<path d="M6 8h12l-1.5 12h-9z"/><path d="M6.6 12h10.8" /><path d="M10 3c0 1.5 1.5 1.5 1.5 3M13.5 3c0 1.5 1.5 1.5 1.5 3"/>',
    chart: '<path d="M4 20V4M4 20h16"/><rect x="7" y="12" width="3" height="6"/><rect x="12" y="8" width="3" height="10"/><rect x="17" y="5" width="3" height="13"/>',
    trophy: '<path d="M8 4h8v5a4 4 0 0 1-8 0zM8 6H5a3 3 0 0 0 3 4M16 6h3a3 3 0 0 1-3 4M12 13v4M8 21h8M9 17h6"/>',
    warning: '<path d="M12 3l9.5 17h-19z"/><path d="M12 10v4M12 17v.01"/>',
    lock: '<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
    key: '<circle cx="8" cy="15" r="4"/><path d="M11 12l8-8M16 7l2 2M14 9l2 2"/>',
    person: '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/>',
    people: '<circle cx="9" cy="8" r="3.5"/><circle cx="17" cy="9" r="2.8"/><path d="M2.5 20c0-3.6 3-6 6.5-6s6.5 2.4 6.5 6M15 14.5c3.2 0 6.5 1.6 6.5 5"/>',
    chat: '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9h8M8 12h5"/>',
    mail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    camera: '<rect x="3" y="7" width="18" height="13" rx="2"/><circle cx="12" cy="13.5" r="3.5"/><path d="M8 7l1.5-3h5L16 7"/>',
    music: '<path d="M9 18V5l11-2v13"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/>',
    plane: '<path d="M21 15l-8-4V5a1.5 1.5 0 0 0-3 0v6l-8 4v2l8-2v4l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-4l8 2z" fill="currentColor"/>',
    car: '<path d="M3 16v-4l2.5-5h13L21 12v4z"/><circle cx="7.5" cy="16.5" r="2"/><circle cx="16.5" cy="16.5" r="2"/><path d="M3 12h18"/>',
    pin: '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    fire: '<path d="M12 21c-4 0-7-2.8-7-6.5 0-3 2-5 3.5-6.5.3 2 1.5 3 2.5 3.2C10.5 8 12 5 15 3c-.5 3 3 5.5 3.6 8.5.3 1 .4 2 .4 3 0 3.7-3 6.5-7 6.5z"/>',
    leaf: '<path d="M5 19c0-9 6-14 15-14 0 9-5 15-14 15"/><path d="M5 19l8-8"/>',
    globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
    flag: '<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>',
    shield: '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/>',
    crown: '<path d="M3 8l4.5 4L12 5l4.5 7L21 8l-2 11H5z"/>',
    rocket: '<path d="M12 3c4 2.5 5.5 7 4 12h-8C6.5 10 8 5.5 12 3z"/><circle cx="12" cy="9.5" r="1.8"/><path d="M8 15l-3 3 3 .5M16 15l3 3-3 .5M10.5 18.5L12 21l1.5-2.5"/>',
    target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5" fill="currentColor"/>',
    scale: '<path d="M12 4v16M7 20h10M4 7h16M4 7l-2.5 6a2.5 2.5 0 0 0 5 0zM20 7l-2.5 6a2.5 2.5 0 0 0 5 0z"/>',
    hourglass: '<path d="M6 3h12M6 21h12M7 3c0 5 5 6 5 9s-5 4-5 9M17 3c0 5-5 6-5 9s5 4 5 9"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    moon: '<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/>',
    door: '<path d="M6 21V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v17M4 21h16"/><circle cx="15" cy="12.5" r="1" fill="currentColor"/>',
    question: '<circle cx="12" cy="12" r="9.5"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .9-1 1.7v.5M12 17v.01"/>',
    exclaim: '<circle cx="12" cy="12" r="9.5"/><path d="M12 7v6M12 16.5v.01"/>',
    bulb: '<path d="M9 17h6M10 20h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>',
    thumbs_up: '<path d="M7 11v9H4v-9zM7 11l4-8c1.5 0 2.5 1 2.5 2.5V9h5a2 2 0 0 1 2 2.3l-1.2 7A2 2 0 0 1 17.3 20H7"/>',
    thumbs_down: '<path d="M7 13V4H4v9zM7 13l4 8c1.5 0 2.5-1 2.5-2.5V15h5a2 2 0 0 0 2-2.3l-1.2-7A2 2 0 0 0 17.3 4H7"/>',
    graduation: '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2.5 9 2.5 12 0v-5M22 9v6"/>',
    brain: '<path d="M9 4a3 3 0 0 0-3 3 3 3 0 0 0-2 5 3 3 0 0 0 2 5 3 3 0 0 0 6 1V5a2 2 0 0 0-3-1zM15 4a3 3 0 0 1 3 3 3 3 0 0 1 2 5 3 3 0 0 1-2 5 3 3 0 0 1-6 1"/>',
    handshake: '<path d="M2 12l4-4 4 2 3-2 3 1 6 3M6 8l-4 6 6 5 2-1M22 12l-4 6-3 1-5-4"/>',
    cart: '<path d="M3 4h2l2.5 11h10L20 8H6.5"/><circle cx="9" cy="19" r="1.6"/><circle cx="17" cy="19" r="1.6"/>',
    food: '<path d="M3 13h18a9 9 0 0 1-18 0zM2 13h20M8 9c0-2 2-2 2-4M12 9c0-2 2-2 2-4M16 9c0-2 2-2 2-4"/>',
    pot: '<path d="M5 10h14v4a7 7 0 0 1-14 0zM3 10h18M9 6.5c0-1.5 6-1.5 6 0V10H9z"/>',
    laptop: '<rect x="4" y="5" width="16" height="11" rx="1.5"/><path d="M2 19h20"/>',
    medal: '<circle cx="12" cy="15" r="5"/><path d="M8.5 11L6 3h4l2 5 2-5h4l-2.5 8"/>',
    eye: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    sword: '<path d="M14.5 3H21v6.5L10 20.5 3.5 14z"/><path d="M6 17l-3 4M8 11l5 5"/>',
    castle: '<path d="M3 21V9h3V6h3v3h6V6h3v3h3v12zM10 21v-5h4v5"/>',
    ship: '<path d="M3 15h18l-3 6H6zM6 15V9h12v6M12 9V3l5 3"/>',
    map: '<path d="M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z"/><path d="M9 3v15M15 6v15"/>',
    stairs: '<path d="M3 21h4v-4h4v-4h4V9h4V5h2"/>',
    wifi: '<path d="M2 9a15 15 0 0 1 20 0M5.5 12.5a10 10 0 0 1 13 0M9 16a5 5 0 0 1 6 0M12 19.5v.01"/>',
    battery: '<rect x="2" y="7" width="17" height="10" rx="2"/><path d="M22 10v4M5 10h6v4H5z"/>',
    zzz: '<path d="M4 6h6l-6 7h6M13 10h4l-4 5h4M18 4h3l-3 4h3"/>'
  };
  FS.ICONS = Object.keys(IC);
  FS.icon = function (name, size, color) {
    const body = IC[name] || IC[(name || "").replace(/-/g, "_")] || IC.star;
    return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" style="color:${color};vertical-align:middle">${body}</svg>`;
  };
  /** an icon placed in world coordinates (inside the main SVG) */
  props.worldIcon = function (name, x, y, size, color, extra = "") {
    const k = size / 24;
    return `<g transform="translate(${f(x - size / 2)},${f(y - size / 2)}) scale(${f(k)})" fill="none" stroke="${color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" style="color:${color}" ${extra}>${IC[name] || IC.star}</g>`;
  };

  // ------------------------------------------------------------------ steam
  function steam(x, y, T, n = 2, h = 46, op = 0.55) {
    let s = "";
    for (let i = 0; i < n; i++) {
      const ph = T * 1.3 + i * 1.7;
      const k = (ph % 2) / 2;
      const yy = y - k * 18;
      const d = `M${f(x + i * 12 - 6)},${f(yy)} q-7,-${f(h * 0.25)} 0,-${f(h * 0.5)} q7,-${f(h * 0.25)} 0,-${f(h * 0.5)}`;
      s += S.path(d, "none", { stroke: "#ffffff", "stroke-width": 3.2, "stroke-linecap": "round", opacity: op * Math.sin(k * Math.PI) });
    }
    return s;
  }
  props.steam = steam;

  // ------------------------------------------------------------------ world props (drawn with base at 0,0)
  const DRAW = {
    tea_glass: (P, T, o) => S.path("M-13,-40 L13,-40 L10,0 L-10,0 Z", "rgba(255,255,255,0.55)", { stroke: "#cfc7ba", "stroke-width": 2 }) +
      S.path("M-12,-28 L12,-28 L10,-1 L-10,-1 Z", "#b9682e") + S.rect(-12, -30, 24, 4, "#d79a5a", { opacity: 0.8 }) + (o.steam !== false ? steam(0, -46, T, 2, 44) : ""),
    cup: (P, T, o) => S.path("M-18,-30 L18,-30 L14,0 L-14,0 Z", "#f4efe6") + S.path("M16,-24 q14,2 10,14 q-4,6 -12,4", "none", { stroke: "#f4efe6", "stroke-width": 5 }) +
      S.ell(0, 1, 26, 5, "#e7e0d4") + (o.steam !== false ? steam(0, -36, T, 2, 40) : ""),
    mug: (P, T, o) => S.rect(-17, -36, 34, 36, o.color || P.accent, { rx: 5 }) + S.path("M17,-28 q14,0 14,12 q0,10 -14,10", "none", { stroke: o.color || P.accent, "stroke-width": 6 }) + (o.steam !== false ? steam(0, -42, T) : ""),
    kettle: (P) => S.path("M-40,0 Q-46,-46 0,-50 Q46,-46 40,0 Z", "#a8acae") + S.path("M-26,-48 Q0,-80 26,-48", "none", { stroke: "#7d8184", "stroke-width": 7 }) +
      S.path("M38,-22 L66,-44 L64,-36 L42,-10 Z", "#999da0") + S.ell(0, -50, 10, 5, "#7d8184") + S.path("M-30,-30 Q-10,-40 10,-38", "none", { stroke: "#cdd0d1", "stroke-width": 5, opacity: 0.8 }),
    sweet_box: (P) => S.rect(-60, -34, 120, 34, "#fbf6ec", { rx: 4 }) + S.rect(-60, -40, 120, 10, "#f0e6d2", { rx: 3 }) +
      S.rect(-6, -40, 12, 40, P.accent) + S.rect(-60, -24, 120, 8, P.accent) +
      S.path("M0,-40 q-24,-22 -30,-6 q4,10 30,6 q24,-22 30,-6 q-4,10 -30,6", P.accent) + S.circ(-34, -48, 9, "#e7b04a") + S.circ(28, -50, 9, "#e2a43e"),
    gift: (P) => S.rect(-34, -56, 68, 56, P.accent, { rx: 4 }) + S.rect(-38, -66, 76, 14, shade(P.accent, -0.12), { rx: 3 }) + S.rect(-6, -66, 12, 66, P.accent2) +
      S.path("M0,-66 q-22,-24 -28,-6 q6,8 28,6 q22,-24 28,-6 q-6,8 -28,6", P.accent2),
    pot: (P, T, o) => S.path("M-48,-36 Q-60,-6 -36,0 L36,0 Q60,-6 48,-36 Z", o.color || "#c08a2e") + S.ell(0, -36, 50, 12, shade(o.color || "#c08a2e", -0.15)) +
      S.ell(0, -40, 34, 8, shade(o.color || "#c08a2e", 0.15)) + S.path("M-30,-22 Q-10,-30 14,-26", "none", { stroke: "#ffe0a0", "stroke-width": 6, opacity: 0.45 }) +
      (o.steam !== false ? steam(0, -50, T, 3, 60) : ""),
    handi: (P, T, o) => DRAW.pot(P, T, Object.assign({ color: "#d8a548" }, o)),
    plate_food: (P) => S.ell(0, -6, 52, 13, "#4f7f74") + S.ell(0, -8, 40, 9, "#f4efe6") + S.ell(-10, -12, 16, 6, "#e9dfc9") + S.ell(14, -12, 12, 5, "#c9652f"),
    bowl: (P) => S.path("M-34,-26 Q-30,0 0,0 Q30,0 34,-26 Z", "#e9e2d4") + S.ell(0, -26, 34, 7, "#c9652f"),
    book: (P, T, o) => S.rect(-34, -12, 68, 12, o.color || P.maroon, { rx: 2 }) + S.rect(-30, -10, 60, 6, "#f4efe6"),
    books: (P) => S.rect(-36, -14, 72, 14, P.maroon, { rx: 2 }) + S.rect(-32, -26, 64, 12, P.teal, { rx: 2 }) + S.rect(-38, -40, 70, 14, P.accent2, { rx: 2 }),
    laptop: (P) => S.path("M-46,0 L46,0 L52,6 L-52,6 Z", "#8d9196") + S.path("M-40,0 L-44,-56 L44,-56 L40,0 Z", "#3a3f46") + S.path("M-36,-6 L-39,-50 L39,-50 L36,-6 Z", "#9fc4d6"),
    phone: (P) => S.rect(-9, -34, 18, 34, "#2b2b30", { rx: 4 }) + S.rect(-7, -31, 14, 26, "#9fc4d6", { rx: 2 }),
    wallet: () => S.rect(-34, -44, 68, 44, "#6d4631", { rx: 7 }) + S.rect(-34, -44, 68, 12, "#5a3a22", { rx: 6 }) + S.rect(6, -30, 28, 16, "#5a3a22", { rx: 4 }) +
      S.circ(14, -22, 3, "#d9aa45") + S.rect(-26, -50, 40, 10, "#7fa86a", { rx: 2 }),
    passport: (P, T, o) => S.rect(-24, -64, 48, 64, o.color || "#2f6f5a", { rx: 4 }) + S.circ(0, -38, 11, "none", { stroke: "#d9aa45", "stroke-width": 2.5 }) +
      S.rect(-14, -14, 28, 4, "#d9aa45", { rx: 2 }),
    document: (P, T, o) => S.rect(-34, -92, 68, 92, "#fbf7ee", { rx: 3, stroke: "#d6cdbb", "stroke-width": 2 }) +
      (o.label ? `<text x="0" y="-70" font-size="11" font-weight="700" text-anchor="middle" fill="#b8302a" font-family="'Hind Siliguri',Lora,sans-serif">${FS.util.esc(o.label)}</text>` : S.rect(-22, -78, 44, 6, "#b8302a", { rx: 2 })) +
      [-56, -44, -32].map((y) => S.rect(-24, y, 48, 4, "#d6cdbb", { rx: 2 })).join("") + S.circ(16, -16, 9, "none", { stroke: "#b8302a", "stroke-width": 2.5 }),
    letter: (P) => S.rect(-36, -44, 72, 44, "#fbf8f2", { rx: 3, stroke: "#d9d0c0", "stroke-width": 2 }) + S.path("M-36,-44 L0,-18 L36,-44", "none", { stroke: "#d9d0c0", "stroke-width": 2 }),
    plant: (P) => S.path("M-24,0 L-28,-40 L28,-40 L24,0 Z", P.accent) + S.ell(-16, -64, 16, 30, P.tree, { transform: "rotate(-20 -16 -64)" }) + S.ell(16, -66, 16, 32, P.tree2, { transform: "rotate(22 16 -66)" }) + S.ell(0, -84, 14, 34, P.tree),
    lamp: (P, T) => S.rect(-4, -150, 8, 150, "#3a3434") + S.ell(0, 0, 30, 6, "#3a3434") + S.path("M-36,-150 L36,-150 L24,-200 L-24,-200 Z", P.accent2) + S.glow(0, -150, 120, "#ffe6a8", 0.3, 0.8),
    desk_lamp: (P) => S.ell(0, 0, 26, 6, "#3a3434") + S.line(0, -2, 14, -60, "#3a3434", 6) + S.line(14, -60, -16, -84, "#3a3434", 6) +
      S.path("M-40,-74 L-4,-96 L6,-80 L-26,-58 Z", P.accent2) + S.glow(-24, -40, 110, "#ffe6a8", 0.32, 0.7),
    balloons: (P, T) => {
      let s = "";
      [[-30, -210, P.maroon], [10, -240, P.teal2], [44, -200, P.accent2]].forEach(([x, y, c], i) => {
        const sw = Math.sin(T * 1.2 + i) * 6;
        s += S.path(`M${x + sw},${y + 44} Q${x + 10},${y + 120} 0,0`, "none", { stroke: "#7a6e62", "stroke-width": 2 });
        s += S.ell(x + sw, y, 30, 38, c) + S.ell(x + sw - 10, y - 12, 7, 11, "#ffffff", { opacity: 0.25 });
      });
      return s;
    },
    cake: (P) => S.rect(-50, -50, 100, 50, "#f4e2c8", { rx: 6 }) + S.path("M-50,-40 q12,14 25,0 q12,14 25,0 q12,14 25,0 q12,14 25,0 L50,-50 L-50,-50 Z", "#e58a8a") +
      S.rect(-3, -76, 6, 26, "#7fa7c9") + S.path("M0,-90 q6,8 0,13 q-6,-5 0,-13", "#f2b33d"),
    flowers: (P) => S.path("M-16,0 L-20,-44 L20,-44 L16,0 Z", P.teal2) + [[-14, -70], [8, -80], [20, -60], [-2, -58]].map(([x, y], i) =>
      S.line(0, -44, x, y, "#4c7a52", 3) + S.circ(x, y, 10, ["#e58a8a", "#f2b33d", P.accent, "#f4efe6"][i])).join(""),
    money: (P) => [0, 1, 2].map((i) => S.rect(-40, -14 - i * 10, 80, 12, i % 2 ? "#7fae6a" : "#8fbf78", { rx: 2, stroke: "#5c8a4c", "stroke-width": 1.5 })).join(""),
    coins: (P) => [[-20, 0], [0, 0], [20, 0], [-10, -10], [10, -10], [0, -20]].map(([x, y]) => S.ell(x, y - 6, 14, 6, "#e2b23c", { stroke: "#b8902a", "stroke-width": 2 })).join(""),
    trophy: (P) => S.rect(-24, -12, 48, 12, P.wood) + S.rect(-6, -40, 12, 30, "#d8a54a") + S.path("M-30,-90 L30,-90 Q30,-44 0,-40 Q-30,-44 -30,-90 Z", "#e2b23c"),
    bag: (P) => S.rect(-34, -50, 68, 50, P.wood, { rx: 8 }) + S.path("M-16,-50 Q-16,-72 0,-72 Q16,-72 16,-50", "none", { stroke: P.wood2, "stroke-width": 6 }),
    suitcase: (P) => S.rect(-40, -80, 80, 80, P.teal, { rx: 8 }) + S.rect(-14, -94, 28, 16, "none", { stroke: "#2b2b2b", "stroke-width": 5, rx: 4 }) + S.line(-20, -70, -20, -10, shade(P.teal, -0.2), 5),
    box: (P) => S.rect(-50, -70, 100, 70, "#c9a06a", { rx: 3 }) + S.rect(-50, -70, 100, 14, "#b88f5a") + S.rect(-8, -70, 16, 26, "#e8d6b0"),
    boxes: (P) => DRAW.box(P) + S.g(DRAW.box(P), { transform: "translate(30,-70) scale(0.8)" }),
    bottle: (P) => S.rect(-12, -60, 24, 60, "#7fa79a", { rx: 6 }) + S.rect(-6, -76, 12, 18, "#6f968a") + S.rect(-12, -40, 24, 18, "#f4efe6"),
    pizza: (P) => S.ell(0, -6, 60, 14, "#d8a548") + S.ell(0, -8, 52, 11, "#d9622b") + [[-20, -10], [10, -6], [26, -11], [-4, -13]].map(([x, y]) => S.ell(x, y, 7, 3, "#8a2f22")).join(""),
    newspaper: (P) => S.rect(-40, -54, 80, 54, "#f1ece2", { stroke: "#cfc7ba", "stroke-width": 2 }) + S.rect(-32, -46, 64, 8, "#555") + [0, 1, 2, 3].map((i) => S.rect(-32, -32 + i * 7, 64, 3, "#aaa")).join(""),
    tv: (P) => S.rect(-90, -110, 180, 106, "#26262b", { rx: 6 }) + S.rect(-82, -102, 164, 90, "#7fa7c9") + S.rect(-30, -4, 60, 6, "#26262b"),
    clock_wall: (P, T) => S.circ(0, 0, 40, "#fbf8f2", { stroke: P.ink, "stroke-width": 5 }) + S.line(0, 0, 0, -26, P.ink, 4, { transform: `rotate(${f(T * 6)})` }) + S.line(0, 0, 18, 0, P.ink, 4),
    calendar_wall: (P) => S.rect(-44, -56, 88, 112, "#fbf8f2", { rx: 4, stroke: "#d9d0c0", "stroke-width": 2 }) + S.rect(-44, -56, 88, 22, P.accent, { rx: 4 }) +
      [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map((i) => S.rect(-36 + (i % 4) * 19, -24 + Math.floor(i / 4) * 22, 12, 12, "#d9d0c0", { rx: 2 })).join(""),
    frame: (P, T, o) => S.rect(-60, -46, 120, 92, P.maroon, { rx: 4 }) + S.rect(-50, -36, 100, 72, o.color || "#e9dfcc") + S.circ(-16, -2, 12, P.maroon, { opacity: 0.55 }) + S.circ(16, -2, 12, P.maroon, { opacity: 0.55 }),
    door: (P) => S.rect(-70, -300, 140, 300, P.wood, { rx: 4 }) + S.rect(-58, -286, 116, 120, shade(P.wood, 0.06), { rx: 3 }) + S.rect(-58, -150, 116, 136, shade(P.wood, 0.06), { rx: 3 }) + S.circ(48, -150, 8, "#e2b23c"),
    candle: (P, T) => S.rect(-8, -50, 16, 50, "#f4efe6") + S.path(`M0,${-66 + Math.sin(T * 9) * 1.5} q6,9 0,15 q-6,-6 0,-15`, "#f2b33d") + S.glow(0, -56, 50, "#ffe6a8", 0.42),
    sign: (P, T, o) => S.rect(-110, -60, 220, 60, P.card, { rx: 6, stroke: P.ink, "stroke-width": 3 }) +
      `<text x="0" y="-21" text-anchor="middle" font-size="28" font-weight="600" fill="${P.ink}" font-family="Hind Siliguri, Noto Sans Bengali, sans-serif">${esc(o.text || "")}</text>`,
    chair: (P) => S.rect(-46, -96, 96, 14, P.wood, { rx: 5 }) + S.line(-40, -82, -40, 0, P.wood2, 8) + S.line(42, -82, 42, 0, P.wood2, 8) + S.rect(-50, -246, 12, 160, P.wood2, { rx: 5 }),
    stool: (P) => S.line(-30, -150, -44, 0, "#2b2727", 7) + S.line(30, -150, 44, 0, "#2b2727", 7) + S.ell(0, -152, 56, 12, "#3b3535"),
    table: (P, T, o) => { const w = o.w || 300; return S.rect(-w / 2, -226, w, 18, P.wood, { rx: 4 }) + S.rect(-w / 2 + 20, -210, 12, 210, P.wood2) + S.rect(w / 2 - 32, -210, 12, 210, P.wood2) + S.rect(-w / 2 + 26, -86, w - 52, 7, P.wood2, { opacity: 0.8 }); },
    umbrella: (P) => S.path("M-70,-130 Q0,-200 70,-130 Z", P.accent) + S.line(0, -165, 0, 0, "#3a3434", 5),
    cane: (P) => S.path("M0,0 L0,-160 Q0,-180 18,-180", "none", { stroke: P.wood, "stroke-width": 8, "stroke-linecap": "round" }),
    fan: (P, T) => S.g([0, 120, 240].map((r) => S.ell(0, -40, 12, 40, "#d6d0c4", { transform: `rotate(${f(r + T * 400)})` })).join("") + S.circ(0, 0, 10, "#8d9196"), {}),
    scooter: (P) => S.circ(-60, -26, 26, "#2b2b30") + S.circ(60, -26, 26, "#2b2b30") + S.path("M-80,-40 L40,-40 L60,-110 L72,-110", "none", { stroke: P.accent, "stroke-width": 14, "stroke-linecap": "round" }) + S.rect(-70, -70, 70, 30, P.accent, { rx: 10 }),
    rickshaw: (P) => S.circ(-70, -40, 40, "none", { stroke: "#2b2b30", "stroke-width": 7 }) + S.circ(80, -40, 40, "none", { stroke: "#2b2b30", "stroke-width": 7 }) +
      S.path("M-110,-200 Q-70,-260 10,-230 L10,-110 L-110,-110 Z", P.accent) + S.rect(-110, -120, 120, 20, P.teal) + S.line(10, -110, 120, -110, "#2b2b30", 7)
  };

  // ---- history, fantasy, sci-fi and nature props (v5) -------------------------------------------
  const GOLD = "#d9aa45", METAL = "#b6bcc2", STONE = "#e4dccb", STONE2 = "#cfc5b0";
  Object.assign(DRAW, {
    column: (P) => S.rect(-34, -40, 68, 40, STONE2) + S.rect(-26, -420, 52, 380, STONE) + [-14, 0, 14].map((x) => S.line(x, -410, x, -50, STONE2, 3)).join("") + S.rect(-40, -450, 80, 30, STONE2, { rx: 6 }),
    broken_column: (P) => S.rect(-34, -40, 68, 40, STONE2) + S.path("M-26,-40 L-26,-200 L-6,-220 L10,-190 L26,-230 L26,-40 Z", STONE) + S.ell(60, -12, 40, 14, STONE2),
    statue: (P) => S.rect(-60, -120, 120, 120, STONE2) + S.g(FS.rig.draw({ id: "statue", _x: 0, _facing: 1, _seed: 5, pose: "stand", action: "salute", _noShadow: true,
      look: { skin: "#e8e2d4", costume: "toga", top_color: "#e8e2d4", trim_color: "#d8d0c0", hair: "curly", hair_color: "#d8d0c0" } }, { t: 0, T: 0, frame: 0, spec: { duration: 1, mouth: [] } }), { transform: "translate(0,-120) translate(0,-1300) scale(0.9) translate(0,1300)" }),
    amphora: (P) => S.path("M-20,-110 Q-46,-80 -36,-30 Q-26,0 0,0 Q26,0 36,-30 Q46,-80 20,-110 Z", "#b8642e") + S.rect(-14, -130, 28, 22, "#b8642e") +
      S.path("M-14,-120 q-24,10 -18,40 M14,-120 q24,10 18,40", "none", { stroke: "#9a4e22", "stroke-width": 6 }) + S.path("M-34,-60 L34,-60", "none", { stroke: "#2b2b2b", "stroke-width": 5 }),
    throne: (P) => S.rect(-80, -150, 160, 40, "#8f1f2e", { rx: 10 }) + S.rect(-76, -110, 152, 110, GOLD, { rx: 6 }) + S.rect(-80, -360, 40, 240, GOLD, { rx: 16 }) + S.rect(-74, -350, 28, 210, "#8f1f2e", { rx: 10 }) + S.circ(-60, -370, 16, "#e2c25a"),
    chariot: (P) => S.circ(-10, -60, 60, "none", { stroke: "#7a5232", "stroke-width": 10 }) + [0, 45, 90, 135].map((r) => S.line(-10, -60, -10 + 58 * Math.cos(r * 0.0175), -60 + 58 * Math.sin(r * 0.0175), "#7a5232", 5)).join("") +
      S.path("M-80,-180 L60,-180 L80,-80 L-60,-80 Z", "#a7342b") + S.path("M-80,-180 L60,-180", "none", { stroke: GOLD, "stroke-width": 8 }) + S.line(70, -100, 220, -110, "#7a5232", 8),
    treasure_chest: (P) => S.rect(-70, -80, 140, 80, "#8a5a32", { rx: 6 }) + S.path("M-70,-80 Q0,-140 70,-80 Z", "#9a6a3c") + S.rect(-70, -84, 140, 10, GOLD) + S.rect(-10, -96, 20, 30, GOLD) + [-40, -10, 20].map((x) => S.circ(x, -98, 10, "#f2d36b")).join(""),
    cannon: (P) => S.circ(-30, -40, 40, "none", { stroke: "#5a3a29", "stroke-width": 10 }) + S.path("M-70,-90 L110,-130 L114,-106 L-60,-56 Z", "#3a3a3e") + S.circ(112, -118, 14, "#2b2b2e"),
    barrel: (P) => S.path("M-44,0 Q-56,-60 -44,-120 L44,-120 Q56,-60 44,0 Z", "#8a5a32") + [-100, -60, -20].map((y) => S.line(-50, y, 50, y, "#5a5a5e", 5)).join(""),
    anchor: (P) => S.line(0, -200, 0, -30, "#4a4a50", 12) + S.circ(0, -210, 18, "none", { stroke: "#4a4a50", "stroke-width": 8 }) + S.path("M-70,-70 Q-60,0 0,-20 Q60,0 70,-70", "none", { stroke: "#4a4a50", "stroke-width": 12 }) + S.line(-40, -160, 40, -160, "#4a4a50", 10),
    ship_wheel: (P) => S.circ(0, -150, 70, "none", { stroke: "#7a5232", "stroke-width": 12 }) + [0, 45, 90, 135].map((r) => S.line(-90 * Math.cos(r * 0.0175), -150 - 90 * Math.sin(r * 0.0175), 90 * Math.cos(r * 0.0175), -150 + 90 * Math.sin(r * 0.0175), "#7a5232", 8)).join("") + S.rect(-10, -80, 20, 80, "#5a3a29"),
    boat: (P) => S.path("M-260,-60 Q0,10 260,-60 L230,-10 Q0,30 -230,-10 Z", "#7a5232") + S.path("M-230,-60 Q0,-20 230,-60", "none", { stroke: "#5a3a29", "stroke-width": 8 }) + S.path("M-80,-62 Q0,-160 80,-62 Z", "#c9a24a"),
    longship: (P) => S.path("M-360,-80 Q0,20 360,-80 L330,-20 Q0,40 -330,-20 Z", "#6d4631") + S.path("M330,-20 Q400,-120 360,-200 Q340,-150 330,-80", "#6d4631") +
      [-240, -160, -80, 0, 80, 160, 240].map((x) => S.circ(x, -60, 26, ["#b8402e", "#e2c25a", "#2f5f8f"][Math.abs(x / 80) % 3])).join("") + S.line(0, -60, 0, -460, "#5a3a29", 12) + S.rect(-150, -440, 300, 220, "#e8d8b8") + [-110, -40, 30, 100].map((x) => S.rect(x, -440, 34, 220, "#b8402e", { opacity: 0.9 })).join(""),
    sailboat: (P) => S.path("M-160,-40 L160,-40 L120,0 L-120,0 Z", "#7a5232") + S.line(0, -40, 0, -340, "#5a3a29", 8) + S.path("M6,-330 L150,-60 L6,-60 Z", "#f4efe6") + S.path("M-6,-300 L-110,-70 L-6,-70 Z", "#e8dcc0"),
    campfire: (P, T) => [-30, 0, 30].map((x) => S.line(x - 30, -6, x + 30, -14, "#6d4631", 12)).join("") +
      S.path(`M-40,-10 Q-30,${-80 - Math.sin(T * 9) * 10} 0,${-120 - Math.sin(T * 7) * 14} Q30,${-80 - Math.cos(T * 8) * 10} 40,-10 Z`, "#ff8a3a") + S.path(`M-20,-12 Q-10,${-50 - Math.sin(T * 11) * 6} 0,${-70 - Math.cos(T * 9) * 8} Q12,-50 20,-12 Z`, "#ffe08a") + S.glow(0, -60, 170, "#ffd98a", 0.3),
    tent: (P) => S.path("M-160,0 L0,-220 L160,0 Z", P.accent2 || "#d8a54a") + S.path("M-20,0 L0,-160 L20,0 Z", shade(P.accent2 || "#d8a54a", -0.3)) + S.line(0, -220, 0, -260, "#5a3a29", 6) + S.path("M0,-260 l40,10 l-40,10 Z", "#b8302a"),
    cart: (P) => S.rect(-120, -120, 240, 70, "#9a6a3c", { rx: 4 }) + S.circ(-70, -40, 40, "none", { stroke: "#5a3a29", "stroke-width": 9 }) + S.circ(70, -40, 40, "none", { stroke: "#5a3a29", "stroke-width": 9 }) + S.line(120, -90, 220, -60, "#5a3a29", 8),
    well: (P) => S.rect(-80, -100, 160, 100, "#b8b0a2", { rx: 6 }) + S.line(-70, -100, -70, -260, "#6d4631", 10) + S.line(70, -100, 70, -260, "#6d4631", 10) + S.path("M-100,-250 L0,-320 L100,-250 Z", "#8a3a2a") + S.rect(-14, -200, 28, 30, "#6d4631"),
    haystack: (P) => S.path("M-120,0 Q-130,-160 0,-170 Q130,-160 120,0 Z", "#e2c25a") + [-60, -20, 30, 70].map((x) => S.line(x, -140, x + 10, -10, "#c9a240", 3)).join(""),
    fence: (P) => [-180, -120, -60, 0, 60, 120, 180].map((x) => S.rect(x - 8, -110, 16, 110, "#a8835a")).join("") + S.rect(-200, -90, 400, 12, "#9a7650") + S.rect(-200, -40, 400, 12, "#9a7650"),
    signpost: (P, T, o) => S.rect(-8, -220, 16, 220, "#7a5232") + S.path("M-10,-210 L120,-210 L150,-185 L120,-160 L-10,-160 Z", "#9a6a3c") + `<text x="62" y="-176" text-anchor="middle" font-size="26" font-weight="600" fill="#2a2421" font-family="Hind Siliguri, Noto Sans Bengali, sans-serif">${esc(o.text || "")}</text>`,
    cactus: (P) => S.rect(-20, -220, 40, 220, "#5f9a4a", { rx: 20 }) + S.path("M-20,-120 L-60,-120 L-60,-170", "none", { stroke: "#5f9a4a", "stroke-width": 26, "stroke-linecap": "round" }) + S.path("M20,-90 L56,-90 L56,-150", "none", { stroke: "#5f9a4a", "stroke-width": 26, "stroke-linecap": "round" }),
    palm: (P, T) => S.path("M0,0 Q20,-200 10,-380", "none", { stroke: P.trunk || "#6b4a36", "stroke-width": 22 }) + [-60, -20, 20, 60, 100, 140].map((r) => S.ell(10, -380, 130, 24, P.tree || "#4a7a66", { transform: `rotate(${f(r + Math.sin(T + r) * 3)} 10 -380)` })).join(""),
    pine: (P) => S.rect(-12, -80, 24, 80, P.trunk || "#6b4a36") + S.path("M-110,-70 L0,-260 L110,-70 Z", P.tree2 || "#3f6c59") + S.path("M-90,-160 L0,-340 L90,-160 Z", P.tree || "#4a7a66"),
    tree: (P) => S.rect(-14, -260, 28, 260, P.trunk || "#6b4a36", { rx: 8 }) + S.circ(-40, -300, 90, P.tree || "#4a7a66") + S.circ(40, -330, 80, P.tree2 || "#3f6c59") + S.circ(0, -380, 70, P.tree || "#4a7a66"),
    bush: (P) => S.circ(-40, -40, 50, P.tree2 || "#3f6c59") + S.circ(20, -50, 60, P.tree || "#4a7a66") + S.circ(70, -34, 40, P.tree2 || "#3f6c59"),
    rock: (P) => S.path("M-90,0 Q-100,-70 -30,-90 Q50,-110 90,-40 L100,0 Z", "#9a9086") + S.path("M-40,-70 Q0,-90 40,-70", "none", { stroke: "#b8afa4", "stroke-width": 8 }),
    crystal: (P, T) => S.path("M-30,0 L-40,-90 L0,-160 L40,-90 L30,0 Z", "#8fd8ff", { opacity: 0.85 }) + S.path("M0,-160 L0,0", "none", { stroke: "#cfefff", "stroke-width": 4 }) + S.glow(0, -80, 120, "#8fd8ff", 0.28 + 0.08 * Math.sin(T * 3)),
    cauldron: (P, T) => S.path("M-80,-100 Q-90,0 0,0 Q90,0 80,-100 Z", "#2b2b30") + S.ell(0, -100, 82, 18, "#3a3a40") + S.ell(0, -102, 70, 12, "#7fdc6a") +
      [0, 1, 2].map((i) => S.circ(-30 + i * 30, -120 - ((T * 40 + i * 30) % 60), 8, "#9fe88a", { opacity: 0.8 })).join(""),
    potion: (P) => S.path("M-10,-90 L10,-90 L10,-60 Q40,-40 30,-10 Q20,0 0,0 Q-20,0 -30,-10 Q-40,-40 -10,-60 Z", "rgba(200,230,255,0.6)", { stroke: "#9ab", "stroke-width": 3 }) + S.path("M-26,-30 Q0,-20 26,-30 Q20,-4 0,-4 Q-20,-4 -26,-30 Z", "#c84aff"),
    magic_book: (P, T) => S.rect(-60, -30, 120, 30, "#5b3f7a", { rx: 4 }) + S.rect(-54, -26, 108, 10, "#f4efe6") + S.glow(0, -60, 70 + 6 * Math.sin(T * 3), "#c8a2ff", 0.4),
    globe: (P) => S.rect(-40, -10, 80, 10, "#6d4631") + S.line(0, -10, 0, -40, "#6d4631", 6) + S.circ(0, -110, 70, "#7fb6d8") + S.path("M-40,-140 q20,10 30,-6 q14,20 40,8 M-50,-90 q30,10 40,30 q20,-10 50,0", "none", { stroke: "#6aa85a", "stroke-width": 14, "stroke-linecap": "round" }),
    telescope: (P) => S.line(-40, 0, 0, -120, "#5a3a29", 6) + S.line(40, 0, 0, -120, "#5a3a29", 6) + S.path("M-60,-150 L90,-210 L96,-190 L-54,-130 Z", "#b8942e"),
    hourglass: (P, T) => S.rect(-40, -140, 80, 10, "#6d4631") + S.rect(-40, -10, 80, 10, "#6d4631") + S.path("M-30,-130 L30,-130 L4,-70 L30,-10 L-30,-10 L-4,-70 Z", "rgba(220,235,245,0.6)", { stroke: "#9ab", "stroke-width": 2 }) +
      S.path(`M-20,-12 L20,-12 L${f(10 * ((T % 6) / 6))},-${f(10 + 40 * ((T % 6) / 6))} Z`, "#e2c25a"),
    lantern: (P, T) => S.rect(-24, -90, 48, 70, "#3a3434", { rx: 6 }) + S.rect(-18, -84, 36, 58, "#ffd98a", { opacity: 0.8 + 0.2 * Math.sin(T * 7) }) + S.path("M-14,-90 Q0,-120 14,-90", "none", { stroke: "#3a3434", "stroke-width": 5 }) + S.glow(0, -55, 120, "#ffd98a", 0.32),
    torch_wall: (P, T) => S.rect(-6, -80, 12, 80, "#6d4631") + S.path(`M-16,-80 Q0,${-130 - Math.sin(T * 9) * 8} 16,-80 Z`, "#ff8a3a") + S.glow(0, -100, 130, "#ffd98a", 0.3),
    banner_standard: (P) => S.line(0, 0, 0, -380, "#6d4631", 8) + S.rect(-50, -330, 100, 120, "#a7342b") + S.path("M-50,-210 L-50,-190 L-30,-210 L-10,-190 L10,-210 L30,-190 L50,-210 L50,-210 Z", GOLD) +
      `<text x="0" y="-258" text-anchor="middle" font-size="30" font-weight="700" fill="${GOLD}" font-family="Lora,serif">SPQR</text>` + S.path("M-30,-380 Q0,-420 30,-380 Q0,-396 -30,-380 Z", GOLD),
    flag: (P, T, o) => S.line(0, 0, 0, -380, "#6d4631", 7) + S.path(`M0,-380 Q60,${-396 + Math.sin(T * 3) * 10} 130,-380 L130,-300 Q60,${-316 + Math.sin(T * 3 + 1) * 10} 0,-300 Z`, o.color || P.accent),
    hologram: (P, T) => S.path("M-80,-200 L80,-200 L100,-60 L-100,-60 Z", "#4fe3ff", { opacity: 0.18 + 0.06 * Math.sin(T * 9) }) + [0, 1, 2, 3].map((i) => S.line(-80, -180 + i * 30, 80, -180 + i * 30, "#4fe3ff", 3, { opacity: 0.6 })).join("") + S.ell(0, -40, 60, 10, "#4fe3ff", { opacity: 0.5 }),
    drone: (P, T) => S.rect(-40, -260, 80, 24, "#3a3f46", { rx: 8 }) + [-50, 50].map((x) => S.ell(x, -270, 30 * Math.abs(Math.sin(T * 30)) + 6, 4, "#8a9096")).join("") + S.circ(0, -238, 6, "#ff4a4a"),
    flying_car: (P, T) => S.g(S.path("M-140,-40 Q-120,-110 -40,-120 L60,-120 Q130,-100 150,-40 Z", P.accent) + S.path("M-60,-110 L40,-110 L70,-70 L-80,-70 Z", "#bfe8ff") + S.ell(0, -30, 120, 12, "#4fe3ff", { opacity: 0.6 }), { transform: `translate(0,${f(-200 + Math.sin(T * 1.5) * 16)})` }),
    rocket: (P) => S.path("M-50,0 L-50,-300 Q0,-420 50,-300 L50,0 Z", "#eceae6") + S.circ(0, -260, 26, "#7fb6d8", { stroke: "#9aa0a6", "stroke-width": 6 }) + S.path("M-50,-80 L-100,0 L-50,0 Z M50,-80 L100,0 L50,0 Z", "#c94a20"),
    ufo: (P, T) => S.g(S.ell(0, -40, 160, 34, "#9aa0a8") + S.ell(0, -70, 70, 50, "#bfe8ff", { opacity: 0.85 }) + [-100, -50, 0, 50, 100].map((x, i) => S.circ(x, -36, 8, Math.floor(T * 4 + i) % 2 ? "#ffd23f" : "#4fe3ff")).join("") +
      S.path("M-60,-10 L60,-10 L140,300 L-140,300 Z", "#d8ff9a", { opacity: 0.12 }), { transform: `translate(0,${f(-420 + Math.sin(T * 1.3) * 20)})` }),
    car: (P, T, o) => S.path("M-200,-50 L-190,-110 L-110,-120 L-60,-180 L80,-180 L140,-120 L200,-110 L210,-50 Z", o.color || P.accent) + S.path("M-50,-170 L70,-170 L120,-122 L-96,-122 Z", "#bfe0ef") +
      S.circ(-120, -40, 40, "#2b2b30") + S.circ(130, -40, 40, "#2b2b30") + S.circ(-120, -40, 16, "#9aa0a6") + S.circ(130, -40, 16, "#9aa0a6"),
    bicycle: (P) => S.circ(-80, -60, 56, "none", { stroke: "#2b2b30", "stroke-width": 7 }) + S.circ(80, -60, 56, "none", { stroke: "#2b2b30", "stroke-width": 7 }) + S.path("M-80,-60 L-10,-60 L50,-150 L-40,-150 L-10,-60 M50,-150 L80,-60 M-40,-150 L-50,-170", "none", { stroke: P.accent, "stroke-width": 8 }),
    computer: (P) => S.rect(-90, -170, 180, 120, "#2b2b30", { rx: 8 }) + S.rect(-80, -160, 160, 100, "#9fc4d6") + S.rect(-20, -50, 40, 40, "#3a3a40") + S.rect(-60, -12, 120, 12, "#3a3a40"),
    podium: (P) => S.path("M-80,0 L-60,-200 L60,-200 L80,0 Z", "#6d4631") + S.rect(-90, -220, 180, 24, "#8a5a32", { rx: 4 }) + S.line(30, -220, 60, -280, "#2b2b30", 5) + S.circ(62, -286, 9, "#3a3a40"),
    microphone_stand: (P) => S.line(0, 0, 0, -320, "#2b2b30", 6) + S.ell(0, 0, 50, 8, "#2b2b30") + S.ell(0, -330, 14, 22, "#3a3a40"),
    easel: (P) => S.line(-60, 0, 0, -300, "#8a5a32", 8) + S.line(60, 0, 0, -300, "#8a5a32", 8) + S.rect(-90, -260, 180, 140, "#fbf8f2", { stroke: "#cfc7ba", "stroke-width": 3 }),
    obelisk: (P) => S.path("M-40,0 L-28,-500 L0,-540 L28,-500 L40,0 Z", "#d8c49c") + [-420, -340, -260, -180].map((y) => S.rect(-8, y, 16, 26, "#b8a47c")).join(""),
    pyramid_small: (P) => S.path("M-260,0 L0,-260 L260,0 Z", "#e2c48a") + S.path("M0,-260 L260,0 L60,0 Z", "#cdae72"),
    scroll: (P) => S.rect(-50, -80, 100, 70, "#f2e6c8") + S.rect(-60, -86, 12, 82, "#c9a06a", { rx: 6 }) + S.rect(48, -86, 12, 82, "#c9a06a", { rx: 6 }) + [0, 1, 2].map((i) => S.line(-34, -64 + i * 16, 34, -64 + i * 16, "#b8a47c", 3)).join(""),
    map_table: (P) => S.rect(-160, -150, 320, 20, P.wood) + S.rect(-150, -130, 14, 130, P.wood2) + S.rect(136, -130, 14, 130, P.wood2) + S.rect(-120, -158, 240, 12, "#f2e6c8") + S.path("M-90,-152 q40,-4 60,0 q40,4 90,-2", "none", { stroke: "#c94a20", "stroke-width": 3 }),
    sword_rack: (P) => S.rect(-80, -200, 160, 14, P.wood) + [-50, -10, 30].map((x) => S.line(x, -260, x, -20, METAL, 7)).join("")
  });

  props.KINDS = Object.keys(DRAW);
  /** add props from another file (history.js ...) */
  props.add = (more) => { Object.assign(DRAW, more); props.KINDS = Object.keys(DRAW); };

  props.draw = function (p, ctx) {
    const P = FS.P, T = ctx.T, t = ctx.t;
    let fn = DRAW[p.kind] || DRAW[(p.kind || "").replace(/-/g, "_")];
    if (!fn && FS.custom && FS.custom.get(p.kind)) fn = (P2) => FS.custom.prop(p, P2);
    if (!fn) return "";
    const info = FS.sets.info((ctx.spec.set || {}).name);
    let x = p.x, y = FS.GROUND;
    const tbl = info.table;
    if (p.on === "table" && tbl) {
      const off = { left: -0.3, center: 0, right: 0.3, far_left: -0.42, far_right: 0.42 }[p.slot] ?? (p.dx || 0);
      x = tbl.x + off * tbl.w;
      y = FS.GROUND - tbl.h;
    } else if (p.on === "counter" && info.counter) {
      x = info.counter.x + (p.dx || 0);
      y = FS.GROUND - info.counter.h;
    } else if (p.on === "wall" && !(FS.lib && FS.lib.PLANE && FS.lib.PLANE[p.kind] === "wall")) {   // library wall things place themselves
      y = FS.GROUND - (p.h || 420);
    }
    if (typeof x !== "number") x = (info.slots || {})[p.slot] || { left: 760, right: 1240, center: 1000, far_left: 560, far_right: 1440 }[p.slot] || 1000;
    if (typeof p.y === "number") y = p.y;
    const ap = p.appear != null ? p.appear : -1;
    let sc = p.scale || 1;
    if (ap >= 0) {
      const k = prog(t, ap, 0.45, "back");
      if (k <= 0) return "";
      sc *= k;
    }
    // depth: things further back are a little smaller and sit a little higher (the floor recedes towards the wall)
    if (p.depth != null && p.depth < 1 && p.on !== "table") { sc *= p.depth; y -= (1 - p.depth) * 260; }
    return S.g(fn(P, T, p), { transform: `translate(${f(x)},${f(y)}) scale(${f(sc * (p.flip ? -1 : 1))},${f(sc)})` });
  };

  // ------------------------------------------------------------------ items held in a hand (local actor space)
  const BRONZE_C = "#c4913f";
  /** weapon angle that follows an attack swing */
  function swingRot(a, ctx, base) {
    if (a.action !== "attack") return base;
    const c = ((ctx.T + (a._seed % 100) / 15.9) % 1.3) / 1.3;
    return base + (c < 0.55 ? -40 + 130 * (c / 0.55) : 90 - 130 * ((c - 0.55) / 0.45));
  }
  props.held = function (kind, hx, hy, ctx, a, farHand, isFar) {
    const P = FS.P, T = ctx.T;
    const map = {
      phone: () => (a.action === "phone" ? ""

        : S.g(DRAW.phone(P), { transform: `translate(${f(hx + 6)},${f(hy + 6)}) rotate(14)` })),
      cup: () => S.g(DRAW.tea_glass(P, T, {}), { transform: `translate(${f(hx + 4)},${f(hy + 14)}) scale(0.9)` }),
      tea_glass: () => S.g(DRAW.tea_glass(P, T, {}), { transform: `translate(${f(hx + 4)},${f(hy + 14)}) scale(0.9)` }),
      mug: () => S.g(DRAW.mug(P, T, {}), { transform: `translate(${f(hx + 4)},${f(hy + 16)}) scale(0.8)` }),
      pot: () => S.g(DRAW.pot(P, T, { steam: false }), { transform: `translate(${f(hx - 8)},${f(hy + 34)}) scale(1.05)` }),
      handi: () => S.g(DRAW.pot(P, T, { steam: false, color: "#d8a548" }), { transform: `translate(${f(hx - 8)},${f(hy + 34)}) scale(1.05)` }),
      book: () => S.g(S.rect(-30, -40, 60, 44, P.maroon, { rx: 3 }) + S.rect(-26, -36, 52, 36, "#f4efe6"), { transform: `translate(${f(hx + 4)},${f(hy + 6)}) rotate(-8)` }),
      box: () => S.g(DRAW.sweet_box(P, T, {}), { transform: `translate(${f(hx - 6)},${f(hy + 20)}) scale(0.8)` }),
      sweet_box: () => S.g(DRAW.sweet_box(P, T, {}), { transform: `translate(${f(hx - 6)},${f(hy + 20)}) scale(0.8)` }),
      gift: () => S.g(DRAW.gift(P, T, {}), { transform: `translate(${f(hx - 4)},${f(hy + 30)}) scale(0.8)` }),
      wallet: () => S.g(DRAW.wallet(P, T, {}), { transform: `translate(${f(hx + 4)},${f(hy + 22)}) scale(0.85) rotate(-6)` }),
      passport: () => S.g(DRAW.passport(P, T, {}), { transform: `translate(${f(hx + 4)},${f(hy + 30)}) rotate(-8)` }),
      document: () => S.g(DRAW.document(P, T, { label: a.hold_label }), { transform: `translate(${f(hx + 4)},${f(hy + 40)}) scale(0.85) rotate(-5)` }),
      letter: () => S.g(DRAW.letter(P, T, {}), { transform: `translate(${f(hx + 6)},${f(hy + 20)}) scale(0.8) rotate(-6)` }),
      newspaper: () => S.g(DRAW.newspaper(P, T, {}), { transform: `translate(${f(hx + 6)},${f(hy + 26)}) scale(0.9)` }),
      bag: () => S.g(DRAW.bag(P, T, {}), { transform: `translate(${f(hx)},${f(hy + 58)}) scale(0.9)` }),
      flowers: () => S.g(DRAW.flowers(P, T, {}), { transform: `translate(${f(hx + 4)},${f(hy + 40)}) scale(0.9)` }),
      tray: () => S.ell(hx + 8, hy - 2, 56, 9, "#a9adb0") + S.g(DRAW.tea_glass(P, T, {}), { transform: `translate(${f(hx - 10)},${f(hy - 6)}) scale(0.7)` }) + S.g(DRAW.tea_glass(P, T, {}), { transform: `translate(${f(hx + 24)},${f(hy - 6)}) scale(0.7)` }),
      plate: () => S.g(DRAW.plate_food(P, T, {}), { transform: `translate(${f(hx + 6)},${f(hy + 4)}) scale(0.9)` }),
      pizza: () => S.g(DRAW.pizza(P, T, {}), { transform: `translate(${f(hx + 6)},${f(hy + 4)}) scale(0.8)` }),
      umbrella: () => S.g(DRAW.umbrella(P, T, {}), { transform: `translate(${f(hx)},${f(hy + 40)}) scale(0.9)` }),
      cane: () => S.g(DRAW.cane(P, T, {}), { transform: `translate(${f(hx + 2)},${f(hy + 170)})` }),
      pen: () => S.line(hx - 4, hy + 8, hx + 18, hy - 16, "#2b2b30", 5),
      money: () => S.g(DRAW.money(P, T, {}), { transform: `translate(${f(hx + 4)},${f(hy + 10)}) scale(0.7) rotate(-10)` }),
      laptop: () => S.g(DRAW.laptop(P, T, {}), { transform: `translate(${f(hx - 10)},${f(hy + 14)}) scale(0.9)` }),
      microphone: () => S.line(hx, hy, hx + 10, hy - 30, "#2b2b30", 7) + S.circ(hx + 12, hy - 36, 10, "#555"),
      sign: () => S.line(hx, hy, hx, hy - 120, P.wood, 6) + S.rect(hx - 60, hy - 190, 120, 76, P.card, { rx: 6, stroke: P.ink, "stroke-width": 3 }),
      // ---- weapons, tools and magic (v5)
      sword: () => S.g(S.rect(-4, -150, 8, 140, "#d8dde2") + S.rect(-20, -12, 40, 8, GOLD) + S.rect(-5, -4, 10, 26, "#6d4631"), { transform: `translate(${f(hx)},${f(hy)}) rotate(${f(swingRot(a, ctx, 20))})` }),
      gladius: () => S.g(S.path("M-6,-96 L0,-110 L6,-96 L6,-10 L-6,-10 Z", "#d8dde2") + S.rect(-16, -12, 32, 8, GOLD) + S.rect(-4, -4, 8, 22, "#6d4631") + S.circ(0, 20, 6, GOLD), { transform: `translate(${f(hx)},${f(hy)}) rotate(${f(swingRot(a, ctx, 30))})` }),
      spear: () => S.g(S.line(0, 160, 0, -260, "#7a5232", 7) + S.path("M-10,-250 L0,-296 L10,-250 Z", METAL), { transform: `translate(${f(hx)},${f(hy)}) rotate(6)` }),
      pilum: () => S.g(S.line(0, 160, 0, -200, "#7a5232", 7) + S.line(0, -200, 0, -270, METAL, 4) + S.path("M-6,-266 L0,-286 L6,-266 Z", METAL), { transform: `translate(${f(hx)},${f(hy)}) rotate(6)` }),
      trident: () => S.g(S.line(0, 170, 0, -230, GOLD, 7) + S.path("M-30,-230 L30,-230 M-30,-230 L-30,-280 M0,-230 L0,-300 M30,-230 L30,-280", "none", { stroke: GOLD, "stroke-width": 7 }) + S.path("M-36,-280 L-30,-296 L-24,-280 Z M-6,-300 L0,-316 L6,-300 Z M24,-280 L30,-296 L36,-280 Z", GOLD), { transform: `translate(${f(hx)},${f(hy)})` }),
      lightning: () => S.g(S.path("M0,-170 L-30,-70 L-4,-70 L-30,40 L40,-100 L10,-100 L34,-170 Z", "#ffe27a", { stroke: "#fff6c8", "stroke-width": 3 }) + S.glow(0, -60, 90, "#fff2a8", 0.4 + 0.15 * Math.sin(ctx.T * 12)), { transform: `translate(${f(hx)},${f(hy)}) rotate(14)` }),
      staff: () => S.g(S.line(0, 190, 0, -210, "#7a5232", 9) + S.circ(0, -222, 18, "#8fd8ff") + S.circ(0, -222, 40, "#8fd8ff", { opacity: 0.2 + 0.1 * Math.sin(ctx.T * 4) }), { transform: `translate(${f(hx)},${f(hy)})` }),
      wand: () => S.g(S.line(0, 10, 0, -70, "#3a2a20", 6) + S.circ(0, -74, 6, "#fff2a8") + S.circ(0, -74, 20, "#fff2a8", { opacity: 0.3 }), { transform: `translate(${f(hx)},${f(hy)}) rotate(40)` }),
      bow: () => S.g(S.path("M0,-120 Q60,0 0,120", "none", { stroke: "#7a5232", "stroke-width": 8 }) + S.line(0, -120, 0, 120, "#e8e0cc", 2), { transform: `translate(${f(hx)},${f(hy)})` }),
      torch: () => S.g(S.rect(-6, -20, 12, 110, "#6d4631") + S.path(`M-18,-20 Q0,${-80 - Math.sin(ctx.T * 9) * 10} 18,-20 Z`, "#ff8a3a") + S.path(`M-8,-20 Q0,${-50 - Math.cos(ctx.T * 11) * 6} 8,-20 Z`, "#ffe08a") + S.glow(0, -40, 150, "#ffd98a", 0.3), { transform: `translate(${f(hx)},${f(hy)})` }),
      scroll: () => S.g(S.rect(-30, -40, 60, 50, "#f2e6c8") + S.rect(-36, -46, 10, 62, "#c9a06a", { rx: 5 }) + S.rect(26, -46, 10, 62, "#c9a06a", { rx: 5 }), { transform: `translate(${f(hx + 6)},${f(hy + 6)})` }),
      quill: () => S.g(S.path("M0,0 Q20,-60 50,-90 Q30,-40 4,4 Z", "#f4f2ee") + S.line(0, 0, -6, 14, "#2b2b30", 3), { transform: `translate(${f(hx)},${f(hy)})` }),
      scepter: () => S.g(S.line(0, 80, 0, -110, GOLD, 8) + S.circ(0, -120, 16, "#b8302a") + S.circ(0, -120, 22, "none", { stroke: GOLD, "stroke-width": 4 }), { transform: `translate(${f(hx)},${f(hy)})` }),
      lantern: () => S.g(DRAW.lantern(P, T, {}), { transform: `translate(${f(hx)},${f(hy + 92)}) scale(0.8)` }),
      rifle: () => S.g(S.path("M-40,10 L150,-6 L150,4 L-10,22 L-40,40 Z", "#3a3a3e") + S.path("M-40,10 L-90,24 L-86,50 L-30,34 Z", "#6d4631"), { transform: `translate(${f(hx)},${f(hy)}) rotate(-8)` }),
      ray_gun: () => S.g(S.rect(-10, -14, 70, 24, "#c94a20", { rx: 10 }) + S.circ(64, -2, 10, "#4fe3ff") + S.rect(-6, 6, 16, 30, "#3a3a40", { rx: 4 }), { transform: `translate(${f(hx)},${f(hy)})` }),
      energy_sword: () => S.g(S.rect(-5, -4, 10, 30, "#3a3a40") + S.rect(-4, -170, 8, 166, "#7fe8ff") + S.rect(-9, -170, 18, 166, "#7fe8ff", { opacity: 0.25 }), { transform: `translate(${f(hx)},${f(hy)}) rotate(${f(swingRot(a, ctx, 20))})` }),
      magnifier: () => S.g(S.line(0, 10, 30, -40, "#6d4631", 8) + S.circ(44, -62, 26, "rgba(200,230,255,0.4)", { stroke: "#3a3a40", "stroke-width": 6 }), { transform: `translate(${f(hx)},${f(hy)})` }),
      map: () => S.g(S.rect(-40, -40, 80, 56, "#f2e6c8") + S.path("M-30,-20 q20,10 30,0 q20,-12 30,4", "none", { stroke: "#c94a20", "stroke-width": 3 }), { transform: `translate(${f(hx + 6)},${f(hy + 4)})` }),
      tablet: () => S.g(S.rect(-26, -40, 52, 70, "#2b2b30", { rx: 6 }) + S.rect(-22, -36, 44, 60, "#7fe8ff", { opacity: 0.8 }), { transform: `translate(${f(hx + 6)},${f(hy + 6)})` }),
      guitar: () => S.g(S.ell(-30, 40, 40, 34, "#b8642e") + S.ell(10, 10, 28, 24, "#b8642e") + S.circ(-10, 26, 10, "#3a2a20") + S.line(10, 10, 110, -60, "#5a3a29", 10), { transform: `translate(${f(hx - 20)},${f(hy)})` }),
      broom: () => S.g(S.line(0, -120, 0, 100, "#8a5a32", 7) + S.path("M-26,100 L26,100 L36,170 L-36,170 Z", "#d8b45a"), { transform: `translate(${f(hx)},${f(hy)}) rotate(14)` }),
      basket: () => S.g(S.path("M-40,0 L40,0 L30,40 L-30,40 Z", "#c9a06a") + S.path("M-36,0 Q0,-50 36,0", "none", { stroke: "#a8835a", "stroke-width": 5 }) + S.circ(-12, -4, 12, "#d0402a") + S.circ(12, -6, 12, "#e2a43a"), { transform: `translate(${f(hx)},${f(hy + 10)})` }),
      fishing_rod: () => S.g(S.line(0, 20, 180, -200, "#6d4631", 5) + S.path(`M180,-200 Q200,-80 ${f(200 + Math.sin(ctx.T) * 6)},40`, "none", { stroke: "#cfcfcf", "stroke-width": 1.5 }), { transform: `translate(${f(hx)},${f(hy)})` }),
      hammer: () => S.g(S.line(0, 30, 0, -80, "#8a5a32", 8) + S.rect(-24, -100, 48, 24, "#5a5a60", { rx: 3 }), { transform: `translate(${f(hx)},${f(hy)}) rotate(${f(swingRot(a, ctx, 0))})` }),
      pickaxe: () => S.g(S.line(0, 40, 0, -100, "#8a5a32", 8) + S.path("M-60,-96 Q0,-120 60,-96 L60,-90 Q0,-106 -60,-90 Z", "#6a6a70"), { transform: `translate(${f(hx)},${f(hy)}) rotate(${f(swingRot(a, ctx, 0))})` }),
      axe: () => S.g(S.line(0, 40, 0, -100, "#8a5a32", 8) + S.path("M0,-100 Q40,-110 40,-70 Q40,-60 0,-70 Z", "#9aa0a6"), { transform: `translate(${f(hx)},${f(hy)}) rotate(${f(swingRot(a, ctx, 0))})` }),
      club: () => S.g(S.path("M-6,30 L-14,-90 Q0,-110 14,-90 L6,30 Z", "#8a6a45"), { transform: `translate(${f(hx)},${f(hy)}) rotate(${f(swingRot(a, ctx, 0))})` }),
      banner: () => S.g(DRAW.banner_standard(P, T, {}), { transform: `translate(${f(hx)},${f(hy + 120)}) scale(0.9)` }),
      flag: () => S.g(DRAW.flag(P, T, {}), { transform: `translate(${f(hx)},${f(hy + 120)}) scale(0.8)` }),
      crystal: () => S.g(DRAW.crystal(P, T, {}), { transform: `translate(${f(hx)},${f(hy + 20)}) scale(0.5)` }),
      potion: () => S.g(DRAW.potion(P, T, {}), { transform: `translate(${f(hx)},${f(hy + 30)}) scale(0.8)` }),
      briefcase: () => S.g(S.rect(-40, 10, 80, 56, "#5a3a29", { rx: 6 }) + S.path("M-14,10 L-14,0 L14,0 L14,10", "none", { stroke: "#3a2a20", "stroke-width": 5 }), { transform: `translate(${f(hx)},${f(hy)})` }),
      camera: () => S.g(S.rect(-30, -24, 60, 40, "#2b2b30", { rx: 6 }) + S.circ(6, -4, 12, "#7f95a8"), { transform: `translate(${f(hx + 6)},${f(hy)})` }),
      shield_round: () => S.g(S.circ(0, 0, 64, "#8a5a32") + S.circ(0, 0, 64, "none", { stroke: METAL, "stroke-width": 8 }) + S.circ(0, 0, 16, METAL), { transform: `translate(${f(hx + 10)},${f(hy)})` }),
      shield_roman: () => S.g(S.path("M-48,-90 Q-60,0 -48,90 L48,90 Q60,0 48,-90 Z", "#a7342b") + S.path("M-48,-90 Q-60,0 -48,90 L48,90 Q60,0 48,-90 Z", "none", { stroke: GOLD, "stroke-width": 6 }) +
        S.circ(0, 0, 18, GOLD) + S.path("M-30,-40 L30,-40 M-30,40 L30,40 M0,-80 L0,-24 M0,24 L0,80", "none", { stroke: GOLD, "stroke-width": 5 }), { transform: `translate(${f(hx + 14)},${f(hy)})` }),
      shield_greek: () => S.g(S.circ(0, 0, 70, BRONZE_C) + S.circ(0, 0, 54, "#a7342b") + S.path("M-20,-20 L20,-20 L0,30 Z", BRONZE_C), { transform: `translate(${f(hx + 14)},${f(hy)})` }),
      shield_knight: () => S.g(S.path("M-50,-70 L50,-70 L50,0 Q50,60 0,90 Q-50,60 -50,0 Z", "#2f4f8f") + S.path("M0,-70 L0,90 M-50,-10 L50,-10", "none", { stroke: GOLD, "stroke-width": 10 }), { transform: `translate(${f(hx + 14)},${f(hy)})` }),
      shield: () => S.g(S.circ(0, 0, 64, "#8a5a32") + S.circ(0, 0, 64, "none", { stroke: METAL, "stroke-width": 8 }) + S.circ(0, 0, 16, METAL), { transform: `translate(${f(hx + 10)},${f(hy)})` }),
    };
    const better = props.HELD[kind] || props.HELD[(kind || "").replace(/-/g, "_")];
    if (better) return better(hx, hy, ctx, a, isFar, farHand);
    const fn = map[kind] || map[(kind || "").replace(/-/g, "_")];
    if (fn) return fn();
    if (DRAW[kind] && !["table", "chair", "door", "tv", "fan", "scooter", "rickshaw", "car", "boat", "tent", "well"].includes(kind))
      return S.g(DRAW[kind](P, T, {}), { transform: `translate(${f(hx)},${f(hy + 30)}) scale(0.6)` });
    return FS.custom ? FS.custom.held(kind, hx, hy, P, isFar) : "";
  };

  /** better drawings of items in hands, added by items.js (outlined, shaded, with grips) */
  props.HELD = {};
  props.swingRot = swingRot;
  /** items drawn in front of the hand (a phone held against the ear) */
  props.heldFront = function (kind, hx, hy, ctx, a) {
    if (kind === "phone" && a.action === "phone") return S.g(DRAW.phone(FS.P), { transform: `translate(${f(hx + 10)},${f(hy + 20)}) rotate(-14)` });
    return "";
  };

  // ------------------------------------------------------------------ emotes (above a head, local actor space)
  props.emote = function (kind, hx, hy, ctx, a) {
    const P = FS.P, T = ctx.T, t = ctx.t;
    const st = a.emote_at != null ? a.emote_at : 0.3;
    const k = prog(t, st, 0.4, "back");
    if (k <= 0) return "";
    const flip = a._facing < 0 ? -1 : 1;   // counter-flip so icons and text stay readable
    const bob = Math.sin(T * 3) * 4;
    const pop = (inner, x, y) => S.g(inner, { transform: `translate(${f(x)},${f(y + bob)}) scale(${f(k * flip)},${f(k)})` });
    switch (kind) {
      case "sweat": {
        const d = ((T * 0.7) % 1);
        return S.path(`M${f(hx - 40)},${f(hy + 40 + d * 26)} q8,12 0,18 q-8,-6 0,-18 Z`, "#9fd0ef", { opacity: 1 - d * 0.6 }) +
          S.path(`M${f(hx - 48)},${f(hy + 24)} q6,9 0,14 q-6,-5 0,-14 Z`, "#9fd0ef", { opacity: 0.8 * k });
      }
      case "heart": return pop(S.circ(0, 0, 30, P.card) + props.worldIcon("heart", 0, 0, 34, P.accent) + S.circ(-22, 40, 7, P.card) + S.circ(-30, 56, 4, P.card), hx + 30, hy - 30);
      case "question": return pop(`<text x="0" y="18" text-anchor="middle" font-size="64" font-weight="700" fill="${P.accent}" font-family="Lora,serif">?</text>`, hx + 40, hy - 20);
      case "exclaim": return pop(`<text x="0" y="18" text-anchor="middle" font-size="68" font-weight="700" fill="${P.accent}" font-family="Lora,serif">!</text>`, hx + 40, hy - 20);
      case "idea": return pop(S.circ(0, 0, 26, "#ffe6a8", { opacity: 0.6 }) + props.worldIcon("bulb", 0, 0, 40, "#d8a54a"), hx + 36, hy - 30);
      case "anger": return pop(S.path("M-14,-4 L-4,-4 L-4,-14 M4,-14 L4,-4 L14,-4 M14,4 L4,4 L4,14 M-4,14 L-4,4 L-14,4", "none", { stroke: "#d0402a", "stroke-width": 5, "stroke-linecap": "round" }), hx + 34, hy - 6);
      case "zzz": return pop(`<text x="0" y="0" font-size="40" font-weight="700" fill="${P.inkSoft}" font-family="Lora,serif" opacity="${f(0.5 + 0.5 * Math.sin(T * 2))}">z z Z</text>`, hx + 20, hy - 20);
      case "sparkle": return pop([[0, 0, 16], [26, 18, 10], [-20, 22, 8]].map(([x, y, r]) => S.path(`M${x},${y - r} L${x + r * 0.3},${y - r * 0.3} L${x + r},${y} L${x + r * 0.3},${y + r * 0.3} L${x},${y + r} L${x - r * 0.3},${y + r * 0.3} L${x - r},${y} L${x - r * 0.3},${y - r * 0.3} Z`, "#e2b23c")).join(""), hx + 36, hy - 20);
      case "music": return pop(props.worldIcon("music", 0, 0, 40, P.ink), hx + 40, hy - 24);
      case "think": return pop([[0, 0, 7], [16, -16, 10], [38, -36, 14]].map(([x, y, r]) => S.circ(x, y, r, P.card)).join(""), hx + 34, hy - 4);
      case "tear": { const d = (T * 0.8) % 1; return S.path(`M${f(hx + 20)},${f(hy + 70 + d * 30)} q6,9 0,13 q-6,-4 0,-13 Z`, "#8fc3e6", { opacity: 1 - d }); }
      case "money": return pop(props.worldIcon("coin", 0, 0, 40, "#d8a54a"), hx + 36, hy - 24);
      case "clock": return pop(S.circ(0, 0, 26, P.card) + props.worldIcon("clock", 0, 0, 34, P.accent), hx + 36, hy - 24);
      case "check": return pop(props.worldIcon("check", 0, 0, 44, "#4c8a5a"), hx + 36, hy - 24);
      case "cross": return pop(props.worldIcon("cross", 0, 0, 44, "#c94a20"), hx + 36, hy - 24);
      default: return FS.ICONS.includes(kind) ? pop(S.circ(0, 0, 28, P.card) + props.worldIcon(kind, 0, 0, 34, P.ink), hx + 36, hy - 24) : "";
    }
  };
})();
