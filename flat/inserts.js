/*
 * Flat Studio v8 — Top-Down / Macro POV Story Insert Engine (flat/inserts.js).
 *
 * Renders tactile, high-retention editorial close-ups with real bundled Bangla/English
 * typography and animated POV hands:
 *   1. table_topdown       — wooden table, lace doily, biscuits, steaming tea, Bangla newspaper, sliding document
 *   2. admit_card_or_form  — official Bangla form/admit card + animated POV pen drawing a live signature stroke
 *   3. exam_sheet          — lined notebook/exam paper + animated red teacher checkmarks, crosses, comment & score
 *   4. merit_list          — printed merit/ranking sheet + animated row highlight + POV finger pointing at target row
 *   5. pov_hands_emotion   — dramatic top-down POV (plead_feet | blank_paper_pen | sweet_box | handover_envelope)
 */
(function () {
  const { clamp, lerp, prog, ease, shade, S, f, esc } = FS.util;
  const INS = (FS.inserts = {});

  function povHandPen(x, y, rot = -22, skin = "#b97a4f") {
    const skD = shade(skin, -0.16);
    return S.g(
      // Blue ballpoint pen barrel + tip at (0,0)
      S.path("M0,0 L16,-10 L118,-72 L110,-85 L8,-23 Z", "#215a9c") +
      S.path("M0,0 L16,-10 L8,-23 Z", "#d8dce0") +
      S.circ(0, 0, 2.5, "#112244") +
      // Stylized lineless editorial POV hand holding pen
      S.path("M18,-18 Q48,-46 92,-48 Q128,-46 155,-14 L210,52 L145,112 L75,46 Q34,26 18,-18 Z", skin) +
      S.path("M20,-16 Q46,-36 82,-32 Q92,-16 64,-4 Q36,4 20,-16 Z", shade(skin, 0.08)) +
      S.path("M52,-2 Q86,-16 112,8 L96,26 Q68,14 52,-2 Z", skD, { opacity: 0.45 }),
      { transform: `translate(${f(x)},${f(y)}) rotate(${f(rot)})`, filter: "url(#v8_papercut)" }
    );
  }

  function povFinger(x, y, rot = -18, skin = "#b97a4f") {
    return S.g(
      S.path("M0,0 Q18,-14 78,-12 L152,-18 Q185,-14 195,22 L195,78 Q145,86 88,68 Q45,58 34,24 L0,16 Q-8,8 0,0 Z", skin) +
      S.ell(10, 6, 9, 5, shade(skin, 0.22), { opacity: 0.7 }),
      { transform: `translate(${f(x)},${f(y)}) rotate(${f(rot)})`, filter: "url(#v8_papercut)" }
    );
  }

  // 1. TABLE TOP-DOWN (tea, biscuits, folded Bangla newspaper, sliding paper)
  INS.table_topdown = function (ins, ctx) {
    const t = ctx.t, T = ctx.T;
    const slideK = prog(t, 0.25, 0.85, "out");
    const docX = lerp(1650, 970, slideK);
    const steam = Math.sin(T * 2.8) * 14;
    let s = "";
    // Warm wooden table surface with subtle grain lines
    s += S.rect(0, 0, 2000, 2000, "#8c5c3e");
    for (let y = 120; y < 1900; y += 110) s += S.line(0, y, 2000, y + 18, "#744a30", 5, { opacity: 0.32 });
    // Center cream lace doily
    s += S.circ(1000, 1000, 360, "#f5efe2", { opacity: 0.94, stroke: "#e0d5c1", "stroke-width": 12, "stroke-dasharray": "18 14" });
    // Plate of tea biscuits (top-left)
    s += S.circ(690, 740, 125, "#fbf9f4", { filter: "url(#v8_papercut)" }) + S.circ(690, 740, 92, "none", { stroke: "#d9cfbe", "stroke-width": 4 });
    [[650, 720], [720, 710], [685, 768]].forEach(([bx, by]) => {
      s += S.rect(bx - 36, by - 22, 72, 44, "#d49a52", { rx: 8, transform: `rotate(${bx % 20 - 10} ${bx} ${by})` });
    });
    // Steaming teacup + saucer (left)
    s += S.circ(640, 1090, 98, "#f7f4ec", { filter: "url(#v8_papercut)" }) + S.circ(640, 1090, 66, "#fbfaf6") + S.circ(640, 1090, 52, "#7a3b1e");
    s += S.path(`M625,1075 Q${610 + steam},1015 635,965 M658,1085 Q${672 - steam},1025 650,975`, "none", { stroke: "#ffffff", "stroke-width": 7, opacity: 0.45, "stroke-linecap": "round" });
    // Folded Bangla newspaper (bottom-left)
    s += S.g(
      S.rect(-180, -140, 360, 280, "#efe9dc", { rx: 6, filter: "url(#v8_papercut)" }) +
      S.rect(-155, -116, 310, 44, "#232629", { rx: 3 }) +
      S.text(0, -85, ins.newspaper || "দৈনিক প্রতিদিন", { fill: "#fbf8f2", "font-size": 28, "font-weight": 700, "text-anchor": "middle", "font-family": "'Hind Siliguri', sans-serif" }) +
      S.rect(-155, -54, 140, 110, "#c7bfb2", { rx: 3 }) +
      [0, 1, 2, 3].map((k) => S.line(5, -42 + k * 28, 145, -42 + k * 28, "#7c756b", 7)).join(""),
      { transform: "translate(680,1410) rotate(-9)" }
    );
    // Sliding story document / card entering from right
    s += S.g(
      S.rect(-230, -290, 460, 580, "#fcfaf5", { rx: 10, filter: "url(#v8_papercut)" }) +
      S.rect(-230, -290, 460, 74, "#1f5a4f", { rx: 8 }) +
      S.text(0, -242, ins.title || "ভর্তি ফর্ম / নথি", { fill: "#ffffff", "font-size": 34, "font-weight": 700, "text-anchor": "middle", "font-family": "'Hind Siliguri', sans-serif" }) +
      S.text(0, -150, ins.subtitle || "", { fill: "#2a2421", "font-size": 30, "font-weight": 700, "text-anchor": "middle", "font-family": "'Hind Siliguri', sans-serif" }) +
      (ins.lines || ["মেধাক্রম: ১৮", "বিষয়: সিএসই", "শেষ সময়: কাল দুপুর ১২টা"]).slice(0, 5).map((ln, idx) =>
        S.text(-185, -75 + idx * 58, ln, { fill: "#3a3530", "font-size": 28, "font-weight": 600, "font-family": "'Hind Siliguri', sans-serif" })
      ).join(""),
      { transform: `translate(${f(docX)},1020) rotate(${f(lerp(8, -2, slideK))})` }
    );
    return s;
  };

  // 2. ADMIT CARD OR FORM with LIVE ANIMATED PEN SIGNATURE
  INS.admit_card_or_form = function (ins, ctx) {
    const t = ctx.t, D = ctx.spec.duration || 3.2;
    const cardK = prog(t, 0, 0.45, "out");
    const signK = prog(t, 0.55, Math.max(0.9, D * 0.52), "io");
    const sigLen = 290;
    const dashOff = sigLen * (1 - signK);
    // Track pen tip along signature curve
    const penX = lerp(975, 1215, signK);
    const penY = 1232 + Math.sin(signK * Math.PI * 5) * 18;
    const formTitle = ins.title || "ভর্তি অনুমোদন ফর্ম";
    const rows = ins.rows || [
      ["শিক্ষার্থীর নাম:", ins.name || "তারিক হাসান"],
      ["পিতার নাম:", ins.guardian || "শফিকুল ইসলাম"],
      ["বিষয় / বিভাগ:", ins.subject || "কম্পিউটার সায়েন্স (সিএসই)"],
      ["মেধাক্রম:", ins.rank || "১৮তম"],
    ];
    let s = S.rect(0, 0, 2000, 2000, "#7c5238");
    for (let y = 100; y < 1920; y += 95) s += S.line(0, y, 2000, y + 12, "#65402a", 4, { opacity: 0.3 });
    // Paper form
    s += S.g(
      S.rect(590, 440, 820, 1080, "#fbf9f3", { rx: 14, filter: "url(#v8_papercut)" }) +
      S.rect(590, 440, 820, 132, "#1c4f45", { rx: 12 }) +
      S.text(1000, 518, formTitle, { fill: "#ffffff", "font-size": 44, "font-weight": 700, "text-anchor": "middle", "font-family": "'Hind Siliguri', sans-serif" }) +
      S.text(1000, 554, ins.subtitle || "অফিসিয়াল কপি • অনুমোদন প্রয়োজন", { fill: "#cfe6df", "font-size": 24, "font-weight": 500, "text-anchor": "middle", "font-family": "'Hind Siliguri', sans-serif" }) +
      // Passport photo box top-right of form
      S.rect(1195, 620, 155, 185, "#dce6eb", { rx: 8, stroke: "#8fa3ad", "stroke-width": 3 }) +
      S.circ(1272, 690, 34, "#b97a4f") +
      S.path("M1220,795 Q1272,730 1324,795 Z", "#2f665d") +
      // Form fields
      rows.slice(0, 5).map(([k, v], i) =>
        S.text(645, 680 + i * 95, k, { fill: "#6b625a", "font-size": 28, "font-weight": 600, "font-family": "'Hind Siliguri', sans-serif" }) +
        S.text(645, 724 + i * 95, v, { fill: "#1d1a18", "font-size": 36, "font-weight": 700, "font-family": "'Hind Siliguri', sans-serif" }) +
        S.line(645, 742 + i * 95, 1160, 742 + i * 95, "#dfd7c8", 3)
      ).join("") +
      // Signature block
      S.line(945, 1272, 1335, 1272, "#2a2421", 3) +
      S.text(1140, 1316, ins.sign_label || "অভিভাবকের স্বাক্ষর", { fill: "#5a524c", "font-size": 26, "font-weight": 600, "text-anchor": "middle", "font-family": "'Hind Siliguri', sans-serif" }) +
      // Animated live signature stroke
      S.path("M975,1245 Q1005,1195 1030,1248 Q1058,1205 1085,1242 Q1120,1200 1152,1240 Q1185,1212 1225,1238", "none",
        { stroke: "#18478a", "stroke-width": 6, "stroke-linecap": "round", "stroke-dasharray": sigLen, "stroke-dashoffset": f(dashOff) }) +
      // Optional red approval stamp once signature completes
      (signK > 0.92 && ins.stamp_text ? S.g(
        S.rect(-135, -36, 270, 72, "rgba(201,74,32,0.12)", { rx: 10, stroke: "#c94a20", "stroke-width": 6 }) +
        S.text(0, 12, ins.stamp_text, { fill: "#c94a20", "font-size": 34, "font-weight": 800, "text-anchor": "middle", "font-family": "'Hind Siliguri', sans-serif" }),
        { transform: "translate(780,1245) rotate(-10)" }
      ) : ""),
      { transform: `translate(0,${f((1 - cardK) * 70)})` }
    );
    if (ins.sign !== false) s += povHandPen(penX, penY, -18, ins.hand_skin || "#b97a4f");
    return s;
  };

  // 3. EXAM SHEET / REPORT CARD with ANIMATED RED MARKS & CIRCLED SCORE
  INS.exam_sheet = function (ins, ctx) {
    const t = ctx.t;
    const marks = ins.marks || ["check", "cross", "cross", "check"];
    const score = ins.score || "৮/২০";
    const comment = ins.comment || "আরও মনোযোগ দাও!";
    const scoreK = prog(t, 1.3, 0.55, "back");
    let s = S.rect(0, 0, 2000, 2000, "#704b33");
    s += S.rect(560, 420, 880, 1140, "#fcfbf7", { rx: 10, filter: "url(#v8_papercut)" });
    // Notebook red margin & blue ruled lines
    s += S.line(685, 420, 685, 1560, "#e28b8b", 3);
    for (let y = 580; y < 1490; y += 64) s += S.line(560, y, 1440, y, "#c9d9eb", 2.5);
    s += S.text(1000, 515, ins.title || "প্রথম ক্লাস টেস্ট খাতা", { fill: "#232629", "font-size": 42, "font-weight": 700, "text-anchor": "middle", "font-family": "'Hind Siliguri', sans-serif" });
    // Faux handwritten answer lines + animated red teacher check/cross marks
    marks.slice(0, 5).forEach((mk, i) => {
      const yy = 635 + i * 130;
      s += S.line(715, yy, 1170 - (i % 2) * 90, yy, "#34445c", 6, { opacity: 0.72, "stroke-linecap": "round" });
      s += S.line(715, yy + 32, 1080 + (i % 2) * 70, yy + 32, "#34445c", 5, { opacity: 0.58, "stroke-linecap": "round" });
      const mkK = prog(t, 0.35 + i * 0.24, 0.28, "back");
      if (mkK > 0.01) {
        const icon = mk === "check"
          ? S.path("M-24,4 L-6,22 L28,-20", "none", { stroke: "#23805a", "stroke-width": 10, "stroke-linecap": "round", "stroke-linejoin": "round" })
          : S.path("M-20,-20 L20,20 M20,-20 L-20,20", "none", { stroke: "#d62f26", "stroke-width": 10, "stroke-linecap": "round" });
        s += S.g(icon, { transform: `translate(1310,${yy + 10}) scale(${f(mkK)})` });
      }
    });
    // Circled red score & teacher note
    if (scoreK > 0.01) {
      s += S.g(
        S.ell(0, 0, 118, 72, "rgba(214,47,38,0.08)", { stroke: "#d62f26", "stroke-width": 8 }) +
        S.text(0, 18, score, { fill: "#d62f26", "font-size": 62, "font-weight": 800, "text-anchor": "middle", "font-family": "'Hind Siliguri', sans-serif" }),
        { transform: `translate(1250,1360) rotate(-8) scale(${f(scoreK)})` }
      );
      s += S.text(725, 1375, comment, { fill: "#d62f26", "font-size": 34, "font-weight": 700, opacity: clamp(scoreK), "font-family": "'Hind Siliguri', sans-serif" });
    }
    return s;
  };

  // 4. MERIT LIST / RESULT BOARD with ANIMATED POV POINTING FINGER
  INS.merit_list = function (ins, ctx) {
    const t = ctx.t;
    const rows = ins.rows || [
      ["১", "তারিক হাসান", "১৯.৫ / ২০"],
      ["২", "নাবিলা ইসলাম", "১৮.০ / ২০"],
      ["৩", "মাহবুব আলম", "১৭.৫ / ২০"],
      ["৪", "সাদিয়া করিম", "১৭.০ / ২০"],
    ];
    const targetRow = clamp(ins.highlight_row || 0, 0, Math.max(0, rows.length - 1));
    const ptrK = prog(t, 0.55, 0.65, "out");
    const rowY = 740 + targetRow * 120;
    const fx = lerp(1620, 1265, ptrK);
    let s = S.rect(0, 0, 2000, 2000, "#d9d2c5");
    s += S.rect(540, 440, 920, 1080, "#ffffff", { rx: 14, filter: "url(#v8_papercut)" });
    s += S.rect(540, 440, 920, 145, "#194d42", { rx: 12 });
    s += S.text(1000, 528, ins.title || "চূড়ান্ত মেধা তালিকা", { fill: "#ffffff", "font-size": 46, "font-weight": 700, "text-anchor": "middle", "font-family": "'Hind Siliguri', sans-serif" });
    rows.slice(0, 6).forEach((r, i) => {
      const y = 690 + i * 120;
      const isHit = i === targetRow;
      s += S.rect(580, y - 42, 840, 94, isHit ? "#fff0b3" : (i % 2 ? "#f6f3ec" : "#ffffff"),
        { rx: 10, stroke: isHit ? "#d98a1c" : "#e6e0d4", "stroke-width": isHit ? 5 : 2 });
      s += S.text(635, y + 16, r[0], { fill: isHit ? "#b84020" : "#5a524c", "font-size": 36, "font-weight": 800, "font-family": "'Hind Siliguri', sans-serif" });
      s += S.text(725, y + 16, r[1], { fill: "#1d1a18", "font-size": 36, "font-weight": isHit ? 800 : 600, "font-family": "'Hind Siliguri', sans-serif" });
      s += S.text(1380, y + 16, r[2] || "", { fill: isHit ? "#1a6b48" : "#4a443e", "font-size": 34, "font-weight": 700, "text-anchor": "end", "font-family": "'Hind Siliguri', sans-serif" });
    });
    s += povFinger(fx, rowY, -12, ins.hand_skin || "#b97a4f");
    return s;
  };

  // 5. DRAMATIC TOP-DOWN POV EMOTION INSERTS (blank_paper_pen | sweet_box | plead_feet | handover_envelope)
  INS.pov_hands_emotion = function (ins, ctx) {
    const t = ctx.t;
    const mode = ins.mode || "blank_paper_pen";
    const k = prog(t, 0.2, 0.9, "out");
    let s = S.rect(0, 0, 2000, 2000, mode === "plead_feet" ? "#cfc8bc" : "#805437");
    if (mode === "sweet_box") {
      const bx = lerp(1550, 1000, k);
      s += S.g(
        S.rect(-260, -180, 520, 360, "#c93b2b", { rx: 18, filter: "url(#v8_papercut)" }) +
        S.rect(-240, -160, 480, 320, "none", { stroke: "#f2cb57", "stroke-width": 8, rx: 12 }) +
        S.line(0, -180, 0, 180, "#f2cb57", 24) + S.line(-260, 0, 260, 0, "#f2cb57", 24) +
        S.rect(-175, -55, 350, 110, "#fbf8f2", { rx: 10 }) +
        S.text(0, 16, ins.title || "মিষ্টিমুখ", { fill: "#b82d20", "font-size": 58, "font-weight": 800, "text-anchor": "middle", "font-family": "'Hind Siliguri', sans-serif" }),
        { transform: `translate(${f(bx)},1010) rotate(${f(lerp(6, -2, k))})` }
      );
      return s;
    }
    if (mode === "plead_feet") {
      // Tiled floor + elder sandals + reaching pleading hands from bottom
      for (let gx = 0; gx < 2000; gx += 250) s += S.line(gx, 0, gx, 2000, "#b5aea2", 4);
      for (let gy = 0; gy < 2000; gy += 250) s += S.line(0, gy, 2000, gy, "#b5aea2", 4);
      // Elder brown leather sandals
      s += S.ell(840, 760, 88, 175, "#593822", { filter: "url(#v8_papercut)" }) + S.ell(1160, 760, 88, 175, "#593822", { filter: "url(#v8_papercut)" });
      s += S.ell(840, 780, 68, 145, "#a8704a") + S.ell(1160, 780, 68, 145, "#a8704a");
      const hy = lerp(1620, 1080, k);
      s += S.g(
        S.path("M-180,360 L-120,20 Q-95,-45 -50,-20 L-20,60 L-75,360 Z", "#b97a4f") +
        S.path("M180,360 L120,20 Q95,-45 50,-20 L20,60 L75,360 Z", "#b97a4f"),
        { transform: `translate(1000,${f(hy)})`, filter: "url(#v8_papercut)" }
      );
      return s;
    }
    // Default: blank_paper_pen (sliding a crisp blank white sheet + pen across wooden table)
    const py = lerp(1550, 1000, k);
    s += S.g(
      S.rect(-280, -340, 560, 680, "#fcfbf7", { rx: 10, filter: "url(#v8_papercut)" }) +
      S.text(0, -40, ins.title || "", { fill: "#6b625a", "font-size": 36, "font-weight": 600, "text-anchor": "middle", "font-family": "'Hind Siliguri', sans-serif" }),
      { transform: `translate(1000,${f(py)}) rotate(${f(lerp(-8, 2, k))})` }
    );
    s += povHandPen(lerp(1380, 1180, k), lerp(1520, 1190, k), -30, ins.hand_skin || "#b97a4f");
    return s;
  };

  INS.draw = function (ins, ctx) {
    if (!ins || !ins.kind) return "";
    const fn = INS[ins.kind] || INS.table_topdown;
    return fn(ins, ctx);
  };
})();
