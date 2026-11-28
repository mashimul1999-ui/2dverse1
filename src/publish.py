"""
STEP 7 - Delivery.

  * Creates a GitHub Release for the episode with the video, thumbnail, subtitles,
    description and production report (download it from any phone or PC, kept forever).
  * Optionally uploads to YouTube (see youtube_upload.py).
  * Saves brand-new AI-invented characters into assets/characters/ so they can star in
    future episodes with the same face.
  * Writes a summary on the GitHub run page.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import BUNDLE, CHAR_DIR, OUTPUT, env, load_config, load_json, log, save_json, slugify, warn  # noqa: E402


def gh(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args[:3])} failed: {r.stderr[-800:]}")
    return r


def save_new_characters(manifest: dict) -> list[str]:
    cfg = load_config()
    if not cfg.get("save_new_characters", True) or manifest["settings"].get("render_quality") == "preview":
        return []
    lib_path = CHAR_DIR / "characters.json"
    lib = load_json(lib_path)
    known = {c["name"].lower() for c in lib["characters"]} | {c["id"] for c in lib["characters"]}
    added = []
    for c in manifest["cast"]:
        src = BUNDLE / c.get("image", "") if c.get("image") else None
        if not src or not src.is_file() or c["name"].lower() in known or c["id"] in known:
            continue
        new_id = slugify(c["name"], 30).replace("-", "_") or c["id"]
        while any(x["id"] == new_id for x in lib["characters"]):
            new_id += "_2"
        dst = CHAR_DIR / f"{new_id}.png"
        shutil.copy(src, dst)
        lib["characters"].append({"id": new_id, "name": c["name"], "image": dst.name,
                                  "gender": c.get("gender", "male"), "age": c.get("age", 30),
                                  "species": c.get("species", "human"), "appearance": c.get("appearance", ""),
                                  "personality": c.get("personality", ""), "voice_effect": c.get("voice_effect", "none"),
                                  "voice_style": c.get("voice_style", "")})
        added.append(c["name"])
    if not added:
        return []
    save_json(lib_path, lib)
    try:
        subprocess.run(["git", "config", "user.name", "animation-studio-bot"], check=True)
        subprocess.run(["git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com"], check=True)
        subprocess.run(["git", "add", str(CHAR_DIR)], check=True)
        subprocess.run(["git", "commit", "-m", f"Save new characters: {', '.join(added)}"], check=True)
        subprocess.run(["git", "pull", "--rebase", "-q"], check=False)
        subprocess.run(["git", "push", "-q"], check=True)
        log(f"Saved new characters to your library: {', '.join(added)}")
    except Exception as e:
        warn(f"Could not save the new characters into the repository ({e})")
    return added


def main() -> None:
    meta = load_json(OUTPUT / "youtube_metadata.json")
    manifest = load_json(BUNDLE / "manifest.json")
    run_id = meta["run_id"]
    tag = f"episode-{run_id}"
    if gh("release", "view", tag, check=False).returncode == 0:
        tag = f"{tag}-r{env('GITHUB_RUN_NUMBER', '2')}"

    # optional YouTube upload first, so the link can go into the release notes
    yt_link = None
    try:
        from youtube_upload import upload
        yt_link = upload()
    except Exception as e:
        warn(f"YouTube upload failed: {e}")

    report = (OUTPUT / "production_report.md").read_text(encoding="utf-8")
    notes = [f"## {meta['title']}", ""]
    if yt_link:
        notes += [f"**YouTube:** {yt_link}", ""]
    notes += ["**Download the video below (Assets).** Thumbnail, subtitles (.srt) and the ready-to-paste "
              "description are attached too.", "", "### Description to paste on YouTube", "```",
              (OUTPUT / "description.txt").read_text(encoding="utf-8")[:3500], "```", "", report]
    notes_file = OUTPUT / "release_notes.md"
    notes_file.write_text("\n".join(notes), encoding="utf-8")
    files = [str(OUTPUT / meta["video_file"]), str(OUTPUT / "thumbnail.jpg"), str(OUTPUT / "thumbnail_B.jpg"),
             str(OUTPUT / "thumbnail_C.jpg"), str(OUTPUT / "subtitles.srt"),
             str(OUTPUT / "description.txt"), str(OUTPUT / "youtube_metadata.json"),
             str(OUTPUT / "production_report.md")]
    files = [f for f in files if Path(f).exists()]
    published = False
    try:
        gh("release", "create", tag, *files, "--title", f"🎬 {meta['title'][:90]}", "--notes-file", str(notes_file))
        published = True
        repo = env("GITHUB_REPOSITORY")
        log(f"Published: https://github.com/{repo}/releases/tag/{tag}")
    except Exception as e:
        warn(f"Could not create the GitHub Release ({e}). The video is still attached to this run as an artifact.")

    added = save_new_characters(manifest)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(f"# 🎬 {meta['title']}\n\n")
            repo = env("GITHUB_REPOSITORY")
            if published:
                f.write(f"**Download:** https://github.com/{repo}/releases/tag/{tag}\n\n")
            else:
                f.write("**Download:** see *Artifacts* at the bottom of this run page\n\n")
            if yt_link:
                f.write(f"**YouTube:** {yt_link}\n\n")
            if added:
                f.write(f"New characters saved to your library: {', '.join(added)}\n\n")
            f.write(report)


if __name__ == "__main__":
    main()
