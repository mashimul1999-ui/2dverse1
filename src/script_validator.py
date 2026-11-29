"""
Flat-Studio v7 Script Validator, Auto-Repair & Readable Production Script Exporter.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import speech_text  # noqa: E402
from common import ROOT, load_json, save_json  # noqa: E402

BLACKLIST_FILE = Path(__file__).resolve().parent / "blacklist.json"
HISTORY_FILE = ROOT / "memory" / "episode_history.json"
STRIP_CHARS = ".,!?।—–\"'“”‘’"

BN_NUM_WORDS = (
    "এক", "দুই", "তিন", "চার", "পাঁচ", "ছয়", "সাত", "আট", "নয়", "দশ",
    "বিশ", "ত্রিশ", "চল্লিশ", "পঞ্চাশ", "একশো", "হাজার", "লাখ", "লক্ষ", "কোটি",
    "বছর", "মাস", "দিন", "টাকা", "গুণ", "শতাংশ", "চাকরি", "সম্পর্ক", "বিশ্বাস",
)
EN_NUM_WORDS = (
    "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
    "hundred", "thousand", "million", "years", "months", "dollars", "taka", "cost", "lost", "times",
)


def load_blacklist() -> dict:
    if BLACKLIST_FILE.is_file():
        return load_json(BLACKLIST_FILE)
    return {"forbidden_names": [], "forbidden_motifs": [], "fresh_bangla_names": {"male": [], "female": []}}


def load_history() -> list[dict]:
    if HISTORY_FILE.is_file():
        data = load_json(HISTORY_FILE)
        return data if isinstance(data, list) else data.get("episodes", [])
    return []


def _is_bangla(language: str, text_sample: str = "") -> bool:
    lang = (language or "").strip().lower()
    if lang.startswith(("bangla", "bengali", "বাংলা")):
        return True
    if not lang and re.search(r"[\u0980-\u09FF]", text_sample):
        return True
    return False


def _all_text(sp: dict) -> str:
    parts = [str(sp.get("title") or ""), str(sp.get("description") or ""), str(sp.get("thumbnail_text") or "")]
    for c in sp.get("cast") or []:
        if isinstance(c, dict):
            parts.extend([str(c.get("id") or ""), str(c.get("name") or ""), str(c.get("role") or "")])
    for b in sp.get("beats") or []:
        if isinstance(b, dict):
            parts.append(str(b.get("line") or ""))
            parts.append(str(b.get("shows") or ""))
            for p in b.get("props") or []:
                parts.append(str(p))
    return " ".join(parts)


def check_originality(sp: dict) -> list[str]:
    bl = load_blacklist()
    blob = _all_text(sp).lower()
    issues: list[str] = []

    hit_motifs = [m for m in bl.get("forbidden_motifs", []) if m.lower() in blob]
    if hit_motifs:
        issues.append(f"reused forbidden cliche motif(s): {', '.join(hit_motifs[:4])} - invent a 100% original scenario")

    cast_names = " ".join(
        f"{c.get('id', '')} {c.get('name', '')}" for c in (sp.get("cast") or []) if isinstance(c, dict)
    ).lower()
    hit_names = []
    for name in bl.get("forbidden_names", []):
        nl = name.lower()
        if re.search(rf"(?<!\w){re.escape(nl)}(?!\w)", cast_names) or (
            len(nl) >= 3 and nl in cast_names and any("\u0980" <= ch <= "\u09ff" for ch in nl)
        ):
            hit_names.append(name)
    if hit_names:
        issues.append(f"reused banned character name(s): {', '.join(sorted(set(hit_names))[:4])} - use fresh names")

    title = str(sp.get("title") or "").strip().lower()
    if title:
        for ep in load_history()[-30:]:
            prev_t = str(ep.get("title") or "").strip().lower()
            if prev_t and prev_t == title:
                issues.append(f"duplicate episode title '{sp.get('title')}' already produced earlier")
                break
    return issues


def validate_screenplay_v7(
    sp,
    target: int,
    language: str = "",
    video_type: str = "story",
    strict_lesson: bool = False,
) -> bool | str:
    if not isinstance(sp, dict):
        return "the answer was not one valid JSON object"

    probs: list[str] = []
    beats = [b for b in (sp.get("beats") or []) if isinstance(b, dict)]
    cast_list = [c for c in (sp.get("cast") or []) if isinstance(c, dict) and c.get("id")]
    cast_ids = {str(c["id"]) for c in cast_list}

    if video_type == "lesson" and target == 28 and strict_lesson:
        if len(beats) != 28:
            probs.append(f"got {len(beats)} beats - lesson videos must have EXACTLY 28 beats")
    else:
        need = max(5, int(target * 0.75))
        if len(beats) < need:
            probs.append(f"only {len(beats)} beats - write {target} beats")

    if not cast_ids and any(b.get("speaker") not in (None, "", "narrator") for b in beats):
        probs.append("cast list is empty")
    unknown_sp = sorted({
        str(b.get("speaker"))
        for b in beats
        if b.get("speaker") not in (None, "", "narrator") and str(b.get("speaker")) not in cast_ids
    })
    if unknown_sp:
        probs.append(f"speakers not in cast: {', '.join(unknown_sp[:5])}")

    empty_lines = sum(1 for b in beats if not str(b.get("line") or "").strip())
    if empty_lines > max(1, len(beats) // 10):
        probs.append(f"{empty_lines} beats have no spoken line")

    max_w = 20 if (video_type == "lesson" and strict_lesson) else 30
    too_long = sum(1 for b in beats if len(str(b.get("line") or "").split()) > max_w)
    if too_long > max(1, len(beats) // 8):
        probs.append(f"{too_long} lines are too long - keep each beat to 1 short spoken sentence (4-16 words)")

    sample = " ".join(str(b.get("line") or "") for b in beats[:6])
    is_bn = _is_bangla(language, sample)
    if is_bn:
        latin_lines = sum(1 for b in beats if re.search(r"[A-Za-z]{2,}", str(b.get("line") or "")))
        latin_limit = 0 if strict_lesson else max(2, len(beats) // 5)
        if latin_lines > latin_limit:
            probs.append(f"{latin_lines} Bangla lines contain English letters - transliterate into Bangla script (e.g. অফিস, মোবাইল)")
        if strict_lesson:
            digit_lines = sum(1 for b in beats if re.search(r"[0-9০-৯]", str(b.get("line") or "")))
            if digit_lines > 0:
                probs.append(f"{digit_lines} Bangla lines contain raw digits - write numbers/money/years as spoken Bangla words")

    if video_type == "lesson" or strict_lesson:
        probs.extend(check_originality(sp))

    if video_type == "lesson" and strict_lesson and len(beats) == 28:
        hook_cost_text = (str(beats[0].get("line") or "") + " " + str(beats[1].get("line") or "")).lower()
        cost_words = BN_NUM_WORDS if is_bn else EN_NUM_WORDS
        if not any(w in hook_cost_text for w in cost_words):
            probs.append("beats 1-2 must state a concrete cost (exact money, years, or relationship lost)")

        has_flashback_tag = any(bool(str(b.get("tag") or "").strip()) for b in beats[2:6])
        if not has_flashback_tag:
            probs.append("beat 3 should include a time-jump 'tag' (e.g. 'তিন বছর আগে') to open the flashback")

        has_title_card = any(
            isinstance(b.get("graphic"), dict) and b["graphic"].get("template") == "title_card"
            for b in beats[14:17]
        )
        if not has_title_card:
            probs.append("beat 16 must include a 'title_card' graphic revealing the book, author, and rule")

        g27 = beats[26].get("graphic")
        if not (isinstance(g27, dict) and g27.get("template") == "lesson_card"):
            probs.append("beat 27 must include a 'lesson_card' with the sharp one-line contrast takeaway")

        line28 = str(beats[27].get("line") or "").strip()
        if "?" not in line28 and "কি" not in line28 and "কী" not in line28:
            probs.append("beat 28 must end with a direct question inviting viewers to comment")

        streak = 0
        max_streak = 0
        for b in beats[2:14]:
            if str(b.get("speaker") or "narrator") == "narrator":
                streak += 1
                max_streak = max(max_streak, streak)
            else:
                streak = 0
        if max_streak > 4:
            probs.append(f"{max_streak} narrator beats in a row during the story - mix in crisp character dialogue (max 3 narrator beats in a row)")

        shot_streak = 1
        prev_shot = ""
        for idx, b in enumerate(beats, start=1):
            sh = str(b.get("shot") or (b.get("camera") or {}).get("shot") or "")
            if sh and sh == prev_shot:
                shot_streak += 1
                if shot_streak >= 4:
                    probs.append(f"beat {idx}: same camera shot '{sh}' used 4+ times in a row")
                    break
            else:
                shot_streak = 1
                prev_shot = sh

    return True if not probs else "; ".join(probs)


def _pick_highlight(line: str, is_bn: bool) -> list[str]:
    words = [w.strip(STRIP_CHARS) for w in str(line or "").split()]
    words = [w for w in words if len(w) >= 2]
    if not words:
        return []
    targets = BN_NUM_WORDS if is_bn else EN_NUM_WORDS
    for i, w in enumerate(words):
        if w.lower() in targets:
            if i + 1 < len(words) and words[i + 1].lower() in ("টাকা", "লাখ", "লক্ষ", "হাজার", "বছর", "মাস", "গুণ", "taka", "dollars", "years", "times"):
                return [f"{w} {words[i + 1]}"]
            return [w]
    return [max(words[-5:], key=len)]


def auto_repair_screenplay(sp: dict, language: str = "", video_type: str = "story") -> tuple[dict, list[str]]:
    if not isinstance(sp, dict):
        return sp, []
    out = json.loads(json.dumps(sp, ensure_ascii=False))
    notes: list[str] = []
    beats = out.get("beats") or []
    cast = out.get("cast") or []
    sample = " ".join(str(b.get("line") or "") for b in beats[:6] if isinstance(b, dict))
    is_bn = _is_bangla(language, sample)

    bl = load_blacklist()
    forbidden = {n.lower() for n in bl.get("forbidden_names", [])}
    fresh_m = list(bl.get("fresh_bangla_names", {}).get("male" if is_bn else "male_latin", ["তারিক", "রুবেল", "মাহবুব"]))
    fresh_f = list(bl.get("fresh_bangla_names", {}).get("female" if is_bn else "female_latin", ["ফারহানা", "নাবিলা", "সাদিয়া"]))
    used_names = {str(c.get("name", "")).lower() for c in cast if isinstance(c, dict)}
    rename_map: dict[str, str] = {}
    for c in cast:
        if not isinstance(c, dict):
            continue
        nm = str(c.get("name") or "")
        if any(f in nm.lower() for f in forbidden if len(f) >= 3):
            pool = fresh_f if str(c.get("gender", "")).lower() == "female" else fresh_m
            replacement = next((x for x in pool if x.lower() not in used_names), pool[0])
            used_names.add(replacement.lower())
            rename_map[nm] = replacement
            c["name"] = replacement
            notes.append(f"Validator auto-renamed banned character '{nm}' -> '{replacement}'")
    if rename_map:
        for b in beats:
            if not isinstance(b, dict):
                continue
            for old_n, new_n in rename_map.items():
                if old_n and old_n in str(b.get("line") or ""):
                    b["line"] = str(b["line"]).replace(old_n, new_n)

    prev_shot = ""
    shot_streak = 0
    last_who: list[dict] = []
    last_place = ""
    cast_ids = [str(c["id"]) for c in cast if isinstance(c, dict) and c.get("id")]

    for i, b in enumerate(beats):
        if not isinstance(b, dict):
            continue
        line = str(b.get("line") or "").strip()
        if is_bn and re.search(r"[0-9০-৯]", line):
            fixed_line = speech_text.clean(line, "Bangla")
            if fixed_line != line:
                b["line"] = fixed_line
                line = fixed_line
                notes.append(f"Beat {i + 1}: converted digits to spoken Bangla words")

        hls = [h for h in (b.get("highlight") or []) if isinstance(h, str) and h.strip() and h.strip() in line]
        if not hls and line:
            b["highlight"] = _pick_highlight(line, is_bn)

        if b.get("place"):
            last_place = str(b["place"])
        elif last_place:
            b["place"] = last_place

        who = b.get("who")
        if isinstance(who, list):
            if who:
                last_who = [dict(w) for w in who if isinstance(w, dict)]
            elif last_who:
                b["who"] = [dict(w, action="idle") for w in last_who[:2]]
                who = b["who"]
            sp_id = str(b.get("speaker") or "narrator")
            if sp_id != "narrator" and sp_id in cast_ids and isinstance(who, list):
                if not any(str(w.get("id")) == sp_id for w in who if isinstance(w, dict)):
                    who.insert(0, {"id": sp_id, "view": "three_quarter", "pose": "stand", "action": "talk", "expression": "neutral", "slot": "center"})
                    notes.append(f"Beat {i + 1}: added speaking character '{sp_id}' into 'who'")

        cam = b.get("camera") if isinstance(b.get("camera"), dict) else None
        mv = b.get("move") or (cam.get("move") if cam else "")
        if mv == "static":
            if cam is not None:
                cam["move"] = "drift"
            if "move" in b:
                b["move"] = "drift"
        sh = str(b.get("shot") or (cam.get("shot") if cam else "") or "")
        if sh:
            if sh == prev_shot:
                shot_streak += 1
                if shot_streak >= 4:
                    alt = "close" if sh == "medium" else "medium"
                    if "shot" in b:
                        b["shot"] = alt
                    if cam is not None and "shot" in cam:
                        cam["shot"] = alt
                    sh = alt
                    shot_streak = 1
                    notes.append(f"Beat {i + 1}: varied repeated camera shot to '{alt}'")
            else:
                shot_streak = 1
            prev_shot = sh

    out["beats"] = beats
    return out, notes


def export_readable_script(sp: dict, out_path: Path, language: str = "Bangla") -> Path:
    is_bn = _is_bangla(language, str(sp.get("title") or ""))
    title = str(sp.get("title") or "Untitled Video").strip()
    thumb = str(sp.get("thumbnail_text") or "").strip()
    cast = [c for c in (sp.get("cast") or []) if isinstance(c, dict)]
    cast_map = {str(c.get("id")): str(c.get("name") or c.get("id")) for c in cast}
    beats = [b for b in (sp.get("beats") or []) if isinstance(b, dict)]

    t1 = title
    t2 = f"{thumb} — {title}"[:70] if thumb and thumb.lower() not in title.lower() else (
        f"কেন সবাই এই ভুলটা করে? | {title}"[:70] if is_bn else f"Why Most People Fail This | {title}"[:70]
    )
    t3 = f"একটা ছোট ভুলেই সব শেষ! | {title}"[:70] if is_bn else f"One Small Mistake Changed Everything | {title}"[:70]

    lines: list[str] = []
    if is_bn:
        lines.extend([f"# প্রোডাকশন স্ক্রিপ্ট — {title}", "", "## ভিডিও টাইটেল আইডিয়া (৩টি)", f"1. {t1}", f"2. {t2}", f"3. {t3}", "", "## চরিত্র পরিচিতি"])
    else:
        lines.extend([f"# Production Script — {title}", "", "## Video Title Ideas (3)", f"1. {t1}", f"2. {t2}", f"3. {t3}", "", "## Cast Overview"])

    for c in cast:
        outfit = c.get("outfit") or (c.get("look") or {}).get("costume", "")
        lines.append(f"- **{c.get('name', c.get('id'))}** (`{c.get('id')}`): {c.get('role') or c.get('age_group', 'adult')} — {outfit}")

    lines.extend([
        "",
        "## দৃশ্যভিত্তিক সম্পূর্ণ স্ক্রিপ্ট" if is_bn else "## Beat-by-Beat Production Script",
        "",
        "| Beat | সময় | বক্তা | সংলাপ / ভয়েসওভার | [Visual Cue] | [On-Screen Kinetic Text] | [SFX/BGM] |"
        if is_bn else
        "| Beat | Time | Speaker | Dialogue / VO | [Visual Cue] | [On-Screen Kinetic Text] | [SFX/BGM] |",
        "|---|---|---|---|---|---|---|",
    ])

    t = 0.0
    for idx, b in enumerate(beats, start=1):
        dur = float(b.get("duration") or 3.2)
        t_str = f"{int(t // 60)}:{int(t % 60):02d}–{int((t + dur) // 60)}:{int((t + dur) % 60):02d}"
        t += dur
        sp_id = str(b.get("speaker") or "narrator")
        sp_name = ("বর্ণনাকারী" if is_bn else "Narrator") if sp_id == "narrator" else cast_map.get(sp_id, sp_id)
        line_txt = str(b.get("line") or b.get("dialogue") or "").replace("|", "/")
        acting = str(b.get("acting") or b.get("emotion") or "")
        if acting:
            line_txt = f"({acting}) {line_txt}"
        place = str(b.get("place") or b.get("set") or "")
        shot = str(b.get("shot") or (b.get("camera") or {}).get("shot") or "medium")
        move = str(b.get("move") or (b.get("camera") or {}).get("move") or "push_in")
        shows = str(b.get("shows") or "")
        who_desc = ", ".join(
            f"{w.get('id')}({w.get('action', 'idle')}/{w.get('expression', 'neutral')})"
            for w in (b.get("who") or b.get("actors") or []) if isinstance(w, dict)
        )
        visual = f"{place} [{shot}/{move}] {shows or who_desc}".strip().replace("|", "/")
        hl = ", ".join(b.get("highlight") or [])
        g = b.get("graphic")
        g_txt = f"CARD:{g.get('template')}" if isinstance(g, dict) and g.get("template") else ""
        tag = f"TAG:{b.get('tag')}" if b.get("tag") else ""
        kinetic = " · ".join(x for x in [tag, hl, g_txt] if x).replace("|", "/") or "-"
        sfx_list = b.get("sfx") or []
        sfx = ", ".join(sfx_list) if sfx_list else ("BGM: " + str(sp.get("music_mood") or "calm"))
        lines.append(f"| {idx:02d} | {t_str} | {sp_name} | {line_txt} | {visual} | {kinetic} | {sfx} |")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path


def record_episode_history(sp: dict) -> None:
    hist = load_history()
    entry = {
        "title": str(sp.get("title") or "").strip(),
        "cast": [str(c.get("name") or c.get("id")) for c in (sp.get("cast") or []) if isinstance(c, dict)],
        "hook": str(((sp.get("beats") or [{}])[0]).get("line") or "")[:120],
    }
    if not entry["title"]:
        return
    if not any(h.get("title") == entry["title"] for h in hist):
        hist.append(entry)
        try:
            save_json(HISTORY_FILE, {"episodes": hist[-100:]})
        except OSError:
            pass
