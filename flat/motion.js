/*
 * Natural body motion: what each person's arms, hands and head do, frame by frame.
 *
 * The old engine waved talking characters' hands around non-stop. Now:
 *   * people REST (hands relaxed at their sides or loosely clasped) and breathe;
 *   * a speaker makes a GESTURE on stressed words (from the voice's word timings): the hand rises in ~0.3 s, holds while
 *     the phrase lasts, gives small beats on the words, then returns to rest - like a real person talking;
 *   * listeners stay calm, look at the speaker and nod now and then;
 *   * fixed actions (phone, reading, holding, pointing, thinking ...) settle into their pose and stay there with
 *     only tiny living movement; cyclic actions (walking, clapping, cheering) keep their rhythm.
 * Front-view targets: [x, y] relative to the shoulder, x = outwards from the body, y = down.
 */
(function () {
  const { clamp, lerp, prog, hash, rng } = FS.util;
  const M = (FS.motion = {});
  const ease = FS.util.ease;

  const REST = { sides: { t: [17, 148], pose: "relaxed", thumb: "in" }, clasp: { t: [-50, 118], pose: "relaxed", thumb: "up" },
                 table: { t: [-32, 108], pose: "relaxed", thumb: "up" }, lap: { t: [-8, 116], pose: "relaxed", thumb: "in" } };
  // talking gestures (near hand unless "both")
  // talking gestures (near hand unless "both"). dir = where the fingers point (degrees, 0 = outwards, -90 = up);
  // fs = forearm foreshortening (the forearm comes towards the camera, so it looks shorter)
  const GEST = {
    beat: { near: [-16, 70], pose: "offer", thumb: "up", dir: -62, fs: 0.38, accent: 7 },
    open_out: { near: [28, 72], pose: "open", thumb: "up", dir: -30, fs: 0.34, accent: 5 },
    both_open: { near: [8, 76], far: [8, 76], pose: "offer", thumb: "up", dir: -40, fs: 0.36, accent: 5 },
    chest: { near: [-56, 46], pose: "open", thumb: "up", dir: -150, fs: 0.2, accent: 3 },
    point_at: { near: [112, 6], pose: "point", thumb: "up", dir: 0, fs: 0, accent: 4 },
    count: { near: [-6, 30], pose: "point", thumb: "up", dir: -88, fs: 0.4, accent: 3 },
    shrug: { near: [42, 64], far: [42, 64], pose: "open", thumb: "out", dir: -20, fs: 0.3, accent: 0, shrug: 8 },
    fist: { near: [-14, 50], pose: "fist", thumb: "up", dir: -70, fs: 0.36, accent: 9 },
    low: { near: [-8, 100], pose: "offer", thumb: "up", dir: -35, fs: 0.3, accent: 3 }
  };
  // actions people do once and then relax (seconds held), instead of freezing in the pose for the whole shot
  const ONCE = { point: 1.9, wave: 2.0, shrug: 1.3, facepalm: 2.1, greet: 1.6, salute: 2.2, hands_up: 2.4, give: 2.2, offer: 2.2 };
  // fixed / cyclic actions in the front view
  function actionPose(act, T, sn) {
    switch (act) {
      case "phone": return { near: [8, -36], np: "grip", tilt: -4, nd: -100, fs: 0.15 };
      case "phone_look": case "text": return { near: [-52, 46], far: [-40, 58], np: "grip", fp: "grip", lookDown: 1, tilt: 3 };
      case "hold": case "carry": case "present": case "serve": return { near: [-44, 62], far: [-44, 62], np: "grip", fp: "grip" };
      case "give": case "offer": return { near: [-6, 52], np: "offer", nd: -25, fs: 0.4 };
      case "show": case "hold_up": return { near: [30, -18 + 3 * sn(0, 0.5)], np: "grip", nd: -95, tilt: -3, fs: 0.1 };   // proudly holding the thing up next to the face
      case "point": return { near: [118, 6], np: "point" };
      case "wave": return { near: [40, -104], np: "wave", nd: -95 + 18 * sn(0, 1.4), nt: "out", fs: 0.1 };
      case "think": return { near: [-40, 12], far: [-58, 78], np: "chin", fp: "relaxed", tilt: -5, nd: -95, fs: 0.3 };
      case "shrug": return { near: [44, 66], far: [44, 66], np: "open", fp: "open", shrug: 10, tilt: 4, nw: -35, nt: "out" };
      case "facepalm": return { near: [-40, -10], np: "open", tilt: 7, nd: -110, fs: 0.25 };
      case "celebrate": return { near: [34, -150], far: [34, -150], np: "fist", fp: "fist" };
      case "cheer": return { near: [40, -146 + 12 * sn(0, 2)], far: [40, -146 + 12 * sn(1, 2)], np: "fist", fp: "fist" };
      case "drink": case "eat": { const c = (T % 4.2), k = c < 0.6 ? prog(c, 0, 0.6, "io") : c < 1.6 ? 1 : 1 - prog(c, 1.6, 0.6, "io"); return { near: [lerp(-30, -60, k), lerp(90, -34, k)], np: "grip" }; }
      case "cross_arms": return { near: [-84, 64], far: [-82, 72], np: "relaxed", fp: "relaxed", nt: "up" };
      case "write": case "type": return { near: [-44 + 5 * sn(0, 4), 112], far: [-40, 116], np: "grip", fp: "relaxed", lookDown: 1, tilt: 2 };
      case "read": return { near: [-46, 56], far: [-46, 56], np: "grip", fp: "grip", lookDown: 1 };
      case "cry": return { near: [-40, -4], far: [-40, -4], np: "open", fp: "open", tilt: 8, nd: -100, fd: -100, fs: 0.25 };
      case "cook": return { near: [-30 + 10 * sn(0, 1.2), 96], far: [-34, 100], np: "grip", fp: "relaxed", lookDown: 0.8 };
      case "clap": { const k = Math.abs(sn(0, 2.4)); return { near: [-46 + 22 * k, 54], far: [-46 + 22 * k, 54], np: "open", fp: "open", nd: -100, fd: -100, fs: 0.35 }; }
      case "hands_up": return { near: [30, -150], far: [30, -150], np: "open", fp: "open", nt: "out", nd: -80, fd: -80 };
      case "greet": return { near: [-56, 40], np: "open", tilt: 5, nod: 0.4, nd: -150, fs: 0.2 };
      case "salute": return { near: [-30, -78], np: "open", nd: -165, fs: 0.1 };
      case "pray": case "bow": return { near: [-52, 40], far: [-52, 40], np: "open", fp: "open", tilt: 4, lookDown: 0.6, nd: -100, fd: -100, fs: 0.3, nod: act === "bow" ? 0.8 : 0 };
      case "lift": return { near: [20, -160], far: [20, -160], np: "grip", fp: "grip" };
      case "fly": return { near: [70, -120], far: [70, -120], np: "open", fp: "open" };
      case "sword_raise": return { near: [30, -160], np: "grip" };
      case "cast": return { near: [70, -40 + 6 * sn(0, 2)], far: [60, -20], np: "open", fp: "open", nt: "out" };
      case "block": return { near: [-40, 30], far: [-30, 60], np: "grip", fp: "fist" };
      case "scared_hide": return { near: [-30, -8], far: [-30, -8], np: "open", fp: "open", tilt: 6, nd: -95, fd: -95, fs: 0.3 };
      case "attack": { const c = (T % 1.3) / 1.3, k = c < 0.55 ? c / 0.55 : 1 - (c - 0.55) / 0.45; return { near: [lerp(40, -40, k), lerp(-130, 60, k)], far: [-30, 70], np: "grip", fp: "fist" }; }
      case "throw": { const c = (T % 1.6) / 1.6, k = Math.min(1, c * 1.4); return { near: [lerp(50, -10, k), lerp(-120, 40, k)], np: k < 0.8 ? "grip" : "open" }; }
      case "dig": { const k = Math.abs(sn(0, 1.1)); return { near: [-30, 80 + 40 * k], far: [-26, 70 + 40 * k], np: "grip", fp: "grip" }; }
      case "dance": return { near: [50 + 20 * sn(0, 1.2), -40 + 90 * sn(0, 1.2)], far: [50 - 20 * sn(0, 1.2), -40 - 90 * sn(0, 1.2)], np: "open", fp: "open", tilt: 6 * sn(1, 1.2) };
      case "walk": case "run": case "march": { const sp = act === "run" ? 2.2 : act === "march" ? 1.6 : 1.3; return { near: [16, 150 - 12 * sn(0, sp)], far: [16, 150 + 12 * sn(0, sp)], np: "relaxed", fp: "relaxed" }; }
      case "pull": case "push": { const k = Math.abs(sn(0, 0.8)); return { near: [-30, 50 + 20 * k], far: [-30, 50 + 20 * k], np: "grip", fp: "grip" }; }
      case "fish": return { near: [40, -10], far: [10, 20], np: "grip", fp: "grip" };
      case "sleep": return { tilt: 14 };
      case "nod": return { nod: 1 };
      // v8 Cinema Drama expressive poses (Bangladeshi TV-drama acting kit)
      case "plead_hands": return { near: [-54, 42 + 2.5 * sn(0, 3.6)], far: [-54, 42 + 2.5 * sn(0, 3.6)], np: "plead", fp: "plead", nd: -92, fd: -88, tilt: 7, fs: 0.25 };
      case "sip_teacup": { const c = (T % 4.4), k = c < 0.7 ? prog(c, 0, 0.7, "io") : c < 1.8 ? 1 : 1 - prog(c, 1.8, 0.7, "io"); return { near: [lerp(-28, -56, k), lerp(82, -26, k)], far: [-42, 92], np: "teacup", fp: "offer", nd: -65, fs: 0.2 }; }
      case "finger_lecture": return { near: [26, -12 + 12 * sn(0, 2.2)], far: [-52, 88], np: "lecture", fp: "relaxed", nd: -86, tilt: -4, fs: 0.12 };
      case "lap_clasp": return { near: [-46, 112], far: [-46, 114], np: "relaxed", fp: "relaxed", tilt: 2 };
      case "hand_on_chest": return { near: [-58, 34], far: [14, 140], np: "chest_press", fp: "relaxed", nd: -155, tilt: 5, fs: 0.25 };
      case "phone_ear": return { near: [4, -44], far: [16, 138], np: "grip", fp: "relaxed", nd: -102, tilt: -5, nod: 0.35, fs: 0.14 };
      case "over_shoulder_study": return { near: [-42 + 4 * sn(0, 4.5), 108], far: [-42 + 4 * sn(1.5, 4.8), 112], np: "grip", fp: "grip", lookDown: 1, tilt: 6 };
      default: return null;
    }
  }

  /** the talking-gesture timeline of one actor for this beat (computed once per beat) */
  M.schedule = function (a, spec) {
    if (a._gestFor === spec) return a._gest;
    a._gestFor = spec;
    const r = rng((a._seed || 1) * 7 + Math.round((spec.t0 || 0) * 10));
    const D = spec.duration;
    let words = (spec.words || []).filter((w) => w[0] > 0.05 && w[0] < D - 0.3);
    if (!words.length && a.talk) {  // no timings: a gesture every ~2.4 s while the line lasts
      words = [];
      for (let t = 0.35; t < D - 0.6; t += 2.4) words.push([t, t + 0.4, 5]);
    }
    const lastWord = words.length ? words[words.length - 1][1] : D;
    const emo = a.expression || "neutral";
    const pick = () => {
      const pool = /angry|annoyed|determined/.test(emo) ? ["fist", "beat", "point_at", "beat"] :
        /sad|crying|tired|worried|nervous|scared/.test(emo) ? ["low", "chest", "low"] :
          /excited|happy|laugh|proud|smug|surprised|shocked/.test(emo) ? ["both_open", "open_out", "beat", "chest"] :
            /confused|thinking/.test(emo) ? ["shrug", "open_out", "beat"] : ["beat", "open_out", "beat", "both_open", "count", "chest"];
      return pool[Math.floor(r() * pool.length)];
    };
    const ev = [];
    if (a.talk && !["phone", "read", "write", "type", "cook", "drink", "eat", "pray", "salute", "cross_arms", "think", "celebrate", "cheer",
                    "clap", "dance", "attack", "walk", "run", "march", "hold", "carry", "present", "serve", "point", "wave", "shrug", "facepalm", "plead_hands", "sip_teacup", "finger_lecture", "lap_clasp", "hand_on_chest", "phone_ear", "over_shoulder_study"].includes(a.action)) {
      // calm, natural gesturing: hands move only on a few IMPORTANT words (long or highlighted ones), never on every word;
      // short lines often get no hand gesture at all (just the head and brows)
      const span = Math.max(0.5, lastWord - (words[0] ? words[0][0] : 0));
      const hl = new Set(((spec.caption || {}).highlight || []).join(" ").toLowerCase().split(/\s+/).filter(Boolean));
      const maxEv = span < 1.6 ? 0 : span < 3.2 ? 1 : span < 6.5 ? 2 : 3;
      const skip = r() < (span < 2.6 ? 0.45 : 0.18);
      const scored = words.map((w, i) => ({ w, i, sc: (w[2] >= 6 ? 2 : w[2] >= 4 ? 1 : 0) + (hl.has(String(w[3] || "").toLowerCase()) ? 3 : 0) + (i === 0 ? -1 : 0) + r() * 0.8 }))
        .filter((x) => x.w[2] >= 4).sort((x, y) => y.sc - x.sc);
      const chosen = [];
      for (const x of scored) {
        if (skip || chosen.length >= maxEv) break;
        if (chosen.every((c) => Math.abs(c[0] - x.w[0]) > 2.8)) chosen.push(x.w);
      }
      chosen.sort((p, q) => p[0] - q[0]);
      let last = "";
      for (const w of chosen) {
        let type = pick();
        if (type === last && r() < 0.6) type = pick();
        last = type;
        ev.push({ t0: w[0] - 0.15, type, accents: [] });
      }
      ev.forEach((e, i) => {
        const hold = 1.1 + r() * 0.7;
        e.t1 = Math.min(i + 1 < ev.length ? ev[i + 1].t0 - 0.6 : lastWord + 0.1, e.t0 + 0.35 + hold);
        e.accents = words.filter((w) => w[0] > e.t0 + 0.45 && w[0] < e.t1 - 0.15 && w[2] >= 6).map((w) => w[0]).slice(0, 1);
        e.joined = false;
      });
    }
    // listeners nod now and then
    const nods = [];
    if (!a.talk && r() < 0.7) for (let t = 1.2 + r() * 2; t < D - 0.6; t += 4 + r() * 3) nods.push(t);
    a._gest = { ev, nods, rest: restStyle(a) };
    return a._gest;
  };

  function restStyle(a) {
    if (a.pose === "sit") return a.at_table ? "table" : "lap";
    const L = a.look || {};
    const formal = /suit|business|royal|robe|panjabi|sherwani|kurta|toga|lab_coat|doctor|general/.test(L.costume || "") || L.age_group === "elder";
    return (hash(a.id || "x") % 3 === 0 || formal) && !a.talk ? "clasp" : "sides";
  }

  /** v7 gesture envelope: subtle anticipation dip + damped spring overshoot + soft settle */
  function envOf(e, t) {
    if (t < e.t0 - 0.08 || t > e.t1 + (e.joined ? 0 : 0.55)) return 0;
    if (t < e.t0) {
      // 3-frame anticipation counter-dip before raising the hand
      const ak = (t - (e.t0 - 0.08)) / 0.08;
      return -0.06 * Math.sin(clamp(ak) * Math.PI);
    }
    const rawUp = clamp((t - e.t0) / 0.34);
    const up = FS.anat && FS.anat.spring ? FS.anat.spring(rawUp, 0.08) : ease.io(rawUp);
    const down = e.joined ? 1 : 1 - ease.io(clamp((t - e.t1) / 0.52));
    return up * down;
  }

  /**
   * Front / three-quarter view: arm targets + hand poses for this frame.
   * returns { near: {t, pose, thumb, wrist, k}, far: {...}, shrug, tilt, lookDown, nod, brow, sway, settle }
   */
  M.front = function (a, ctx, talking, env) {
    const T = ctx.T, t = ctx.t, spec = ctx.spec;
    const ph = (a._seed % 100) / 15.9;
    const sn = (k, sp = 1) => Math.sin(T * sp * 2 * Math.PI + ph + k);
    const g = M.schedule(a, spec);
    const rest = REST[g.rest] || REST.sides;
    const out = { near: { t: rest.t.slice(), pose: rest.pose, thumb: rest.thumb, wrist: 0 }, far: { t: rest.t.slice(), pose: rest.pose, thumb: rest.thumb, wrist: 0 },
                  shrug: 0, tilt: 0, lookDown: 0, nod: 0, brow: 0, sway: 1.6 * Math.sin(T * 0.95 + ph) };
    // v7 3-Tier Actor State Machine: BACKGROUND_NPC stays calm at 0.5x speed; FOCAL_LISTENER uses subtle attentive motion
    const isNPC = a._isNPC || a.tier === "BACKGROUND_NPC";
    const isListener = a.tier === "FOCAL_LISTENER" && !talking;
    const breathAmp = isNPC ? 0.6 : 1.7;
    const breathFreq = isNPC ? 0.9 : 1.75;
    out.near.t[1] += breathAmp * Math.sin(T * breathFreq + ph);
    out.far.t[1] += breathAmp * Math.sin(T * breathFreq + ph + 0.45);
    if (isNPC) {
      out.sway *= 0.35;
      // Whitelisted calm NPC actions only - never erratic waving/pointing
      if (a.action && !["idle", "walk", "nod", "drink", "read", "sit"].includes(a.action)) {
        a.action = "idle";
      }
    }
    if (isListener) {
      out.sway *= 0.65;
    }
    const act = a.action && a.action !== "idle" && a.action !== "talk" && a.action !== "explain" && a.action !== "listen" ? a.action : null;
    const ap = act ? actionPose(act, T + ph, sn) : null;
    if (ap) {
      // settle into the pose at the start of the beat (unless the same action continues from the last beat)
      let k = a.prev_action === act ? 1 : ease.io(clamp(t / 0.5));
      const once = ONCE[act];
      if (once) k = a.prev_action === act ? 0 : k * (1 - ease.io(clamp((t - 0.5 - once) / 0.55)));
      if (ap.near) { out.near.t = lerpPt(out.near.t, ap.near, k); out.near.mix = { from: rest.pose, to: ap.np || "relaxed", k }; out.near.wrist = (ap.nw || 0) * k; out.near.thumb = ap.nt || "up";
                     if (ap.nd != null) { out.near.dir = ap.nd; out.near.dirK = k; } out.near.fs = (ap.fs || 0) * k; }
      if (ap.far) { out.far.t = lerpPt(out.far.t, ap.far, k); out.far.mix = { from: rest.pose, to: ap.fp || "relaxed", k }; out.far.wrist = (ap.fw || 0) * k; out.far.thumb = ap.ft || "up";
                    if (ap.fd != null) { out.far.dir = ap.fd; out.far.dirK = k; } out.far.fs = (ap.fs || 0) * k; }
      out.shrug = (ap.shrug || 0) * k; out.tilt = ap.tilt || 0; out.lookDown = ap.lookDown || 0; out.nod = ap.nod || 0;
    }
    // tall things (a standard, spear, flag, staff, broom, placard ...) are held at the SIDE of the body, never across the chest
    const tall = a.hold && M.TALL.has(String(a.hold).replace(/-/g, "_"));
    if (tall && !["attack", "march", "hands_up", "wave", "point"].includes(a.action)) {
      out.near.t = [70, 118]; out.near.mix = { from: "grip", to: "grip", k: 1 }; out.near.thumb = "up"; out.near.dir = -90; out.near.dirK = 1;
      a._tallSide = true;
    } else if (a.hold && (!ap || !ap.near)) { out.near.t = lerpPt(out.near.t, [-40, 70], 1); out.near.mix = { from: "grip", to: "grip", k: 1 }; out.near.thumb = "up"; }
    // a clasp needs both hands: when one hand is busy, the free one hangs relaxed at the side instead of across the body
    if ((a.hold || (ap && ap.near)) && !(ap && ap.far) && rest === REST.clasp) {
      out.far.t = REST.sides.t.slice(); out.far.t[1] += 1.5 * Math.sin(T * 1.7 + ph + 0.4);
      out.far.pose = REST.sides.pose; out.far.thumb = REST.sides.thumb; out.far.mix = null;
    }
    // talking gestures
    for (const e of g.ev) {
      const k = envOf(e, t);
      if (k <= 0) continue;
      const hand = a.hold || (ap && ap.near) || tall ? "far" : "near";
      // the near hand is busy in front of the body (holding something): the free hand gestures outwards, never across it
      const G = GEST[hand === "far" && (e.type === "chest" || e.type === "count" || e.type === "fist") ? "open_out" : e.type];
      let acc = 0;
      for (const at of e.accents) acc += Math.max(0, 1 - Math.abs(t - at - 0.08) / 0.2) * (G.accent || 0) * 0.5;
      const tg = G.near.slice();
      tg[1] += acc;
      out[hand].t = lerpPt(out[hand].t, tg, k);
      out[hand].mix = { from: out[hand].mix ? out[hand].mix.to : out[hand].pose, to: G.pose, k };
      out[hand].thumb = k > 0.5 ? G.thumb : out[hand].thumb;
      out[hand].dir = G.dir; out[hand].dirK = k; out[hand].fs = Math.max(out[hand].fs || 0, (G.fs || 0) * k);
      if (G.far && hand === "near" && !(ap && ap.far)) {
        const tf = G.far.slice(); tf[1] += acc;
        out.far.t = lerpPt(out.far.t, tf, k);
        out.far.mix = { from: out.far.pose, to: G.pose, k };
        out.far.thumb = k > 0.5 ? G.thumb : out.far.thumb;
        out.far.dir = G.dir; out.far.dirK = k; out.far.fs = Math.max(out.far.fs || 0, (G.fs || 0) * k);
      }
      out.shrug = Math.max(out.shrug, (G.shrug || 0) * k);
      out.brow = Math.max(out.brow, 3 * Math.max(0, 1 - Math.abs(t - e.t0 - 0.2) / 0.35));
      out.nod += 3 * Math.max(0, 1 - Math.abs(t - e.t0 - 0.15) / 0.25);
    }
    for (const n of g.nods) out.nod += 4 * Math.max(0, Math.sin(clamp((t - n) / 0.6) * Math.PI));
    if (talking) {
      out.tilt += env * 1.6 * Math.sin(T * 2.3);
      out.brow = Math.max(out.brow, env * 2.4);
    }
    return out;
  };

  /** side view: 0..1 strength of the talking gesture now (the near hand comes forward on stressed words) */
  M.sideTalk = function (a, ctx) {
    const g = M.schedule(a, ctx.spec);
    let k = 0, acc = 0;
    for (const e of g.ev) {
      const v = envOf(e, ctx.t);
      if (v > k) k = v;
      for (const at of e.accents) acc += Math.max(0, 1 - Math.abs(ctx.t - at - 0.08) / 0.16) * 6 * v;
    }
    return { k, acc, nod: g.nods.reduce((m, n) => m + 4 * Math.max(0, Math.sin(clamp((ctx.t - n) / 0.6) * Math.PI)), 0) };
  };

  M.TALL = new Set(["banner", "flag", "spear", "pilum", "trident", "staff", "broom", "shovel", "rake", "placard", "sign", "cane", "fishing_rod",
                     "banner_standard", "torch", "musket", "rifle", "bow", "umbrella", "umbrella_open"]);
  const lerpPt = (p, q, k) => [lerp(p[0], q[0], k), lerp(p[1], q[1], k)];
})();
