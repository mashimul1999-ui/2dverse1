"""
STEP 7 - Delivery.

  * Creates a GitHub Release for the episode with the video, thumbnail, subtitles,
    description and production report (download it from any phone or PC, kept forever).
  * Optionally uploads to YouTube (see youtube_upload.py).
  * Updates the memory (memory/characters.json + memory/series/) so characters keep their look and
    voice, and series remember their episodes - then saves it back to your repository.
  * Writes a summary on the GitHub run page.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import BUNDLE, OUTPUT, env, load_json, log, warn  # noqa: E402


def gh(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args[:3])} failed: {r.stderr[-800:]}")
    return r


def save_memory(manifest: dict) -> list[str]:
    """Characters (look + voice) and series episodes go into memory/ and are committed to the repository."""
    import memory
    added = memory.remember(manifest)
    if manifest.get("series", {}).get("name"):
        memory.record_episode(memory.load_series(manifest["series"]["name"]), manifest)
    if not env("GITHUB_ACTIONS"):
        return added
    try:
        subprocess.run(["git", "config", "user.name", "flat-studio-bot"], check=True)
        subprocess.run(["git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com"], check=True)
        subprocess.run(["git", "add", "memory"], check=True)
        if subprocess.run(["git", "diff", "--cached", "--quiet"]).returncode != 0:
            subprocess.run(["git", "commit", "-m", f"Memory: {manifest.get('title', '')[:60]}"], check=True)
            for _ in range(3):
                if subprocess.run(["git", "push"]).returncode == 0:
                    break
                subprocess.run(["git", "pull", "--rebase"])
    except Exception as e:
        warn(f"Could not save the memory to the repository ({e})")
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

    added = save_memory(manifest)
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
                f.write(f"New characters remembered (look + voice): {', '.join(added)}\n\n")
            f.write(report)


if __name__ == "__main__":
    main()
