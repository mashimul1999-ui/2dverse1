"""
OPTIONAL - upload the finished video straight to your YouTube channel (free YouTube Data API).

Needs three GitHub secrets (see docs/YOUTUBE_SETUP.md, ~10 minutes, no credit card):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN

Uploads the video with title, description, tags, language, "made for kids" setting and the
"altered or synthetic content" disclosure, then sets the thumbnail and adds the subtitles.
Note: Google keeps videos uploaded by brand-new (unaudited) API projects PRIVATE. You can
switch them to Public with one click in YouTube Studio.
"""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUTPUT, env, load_json, log, warn  # noqa: E402


def access_token() -> str:
    data = urllib.parse.urlencode({
        "client_id": env("YT_CLIENT_ID"), "client_secret": env("YT_CLIENT_SECRET"),
        "refresh_token": env("YT_REFRESH_TOKEN"), "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", data=data, timeout=30) as r:
        return json.loads(r.read())["access_token"]


def start_session(token: str, meta: dict, size: int, include_synthetic: bool) -> str:
    status = {"privacyStatus": meta["privacy"], "selfDeclaredMadeForKids": meta["made_for_kids"],
              "embeddable": True}
    if include_synthetic:
        status["containsSyntheticMedia"] = meta.get("contains_synthetic_media", True)
    body = {"snippet": {"title": meta["title"], "description": meta["description"], "tags": meta["tags"],
                        "categoryId": meta["category_id"], "defaultLanguage": meta["default_language"],
                        "defaultAudioLanguage": meta["default_language"]},
            "status": status}
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=json.dumps(body).encode(), method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.headers["Location"]


def upload_file(url: str, token: str, path: Path) -> dict:
    size = path.stat().st_size
    chunk = 16 * 1024 * 1024
    pos = 0
    with open(path, "rb") as f:
        while pos < size:
            f.seek(pos)
            data = f.read(chunk)
            end = pos + len(data) - 1
            req = urllib.request.Request(url, data=data, method="PUT", headers={
                "Authorization": f"Bearer {token}", "Content-Length": str(len(data)),
                "Content-Range": f"bytes {pos}-{end}/{size}"})
            for attempt in range(5):
                try:
                    with urllib.request.urlopen(req, timeout=300) as r:
                        return json.loads(r.read())
                except urllib.error.HTTPError as e:
                    if e.code == 308:  # chunk accepted, continue
                        rng = e.headers.get("Range", f"bytes=0-{end}")
                        pos = int(rng.split("-")[-1]) + 1
                        break
                    if e.code in (500, 502, 503, 504) and attempt < 4:
                        time.sleep(5 * (attempt + 1))
                        continue
                    raise
                except (urllib.error.URLError, TimeoutError):
                    if attempt == 4:
                        raise
                    time.sleep(5 * (attempt + 1))
            log(f"Uploaded {min(pos, size) / 1e6:.0f}/{size / 1e6:.0f} MB")
    raise RuntimeError("upload ended without a response")


def set_thumbnail(token: str, vid: str, thumb: Path) -> None:
    req = urllib.request.Request(
        f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}&uploadType=media",
        data=thumb.read_bytes(), method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "image/jpeg"})
    urllib.request.urlopen(req, timeout=60).read()


def add_captions(token: str, vid: str, srt: Path, lang: str) -> None:
    boundary = uuid.uuid4().hex
    meta = json.dumps({"snippet": {"videoId": vid, "language": lang, "name": "", "isDraft": False}})
    body = (f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{meta}\r\n"
            f"--{boundary}\r\nContent-Type: application/octet-stream\r\n\r\n").encode() + srt.read_bytes() + \
        f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/captions?part=snippet&uploadType=multipart",
        data=body, method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": f"multipart/related; boundary={boundary}"})
    urllib.request.urlopen(req, timeout=60).read()


def upload() -> str | None:
    meta = load_json(OUTPUT / "youtube_metadata.json")
    if meta.get("privacy", "off") == "off":
        log("YouTube upload is off for this video.")
        return None
    if not all(env(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")):
        warn("YouTube upload was requested but the YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN secrets "
             "are missing. See docs/YOUTUBE_SETUP.md. The video is still in the GitHub Release.")
        return None
    video = OUTPUT / meta["video_file"]
    token = access_token()
    try:
        url = start_session(token, meta, video.stat().st_size, True)
    except urllib.error.HTTPError as e:
        if e.code == 400:  # older API without the synthetic-media field
            url = start_session(token, meta, video.stat().st_size, False)
        else:
            raise RuntimeError(f"YouTube refused the upload: {e.code} {e.read().decode(errors='ignore')[:500]}")
    result = upload_file(url, token, video)
    vid = result["id"]
    log(f"Uploaded to YouTube: https://youtu.be/{vid} (privacy: {result.get('status', {}).get('privacyStatus')})")
    try:
        set_thumbnail(token, vid, OUTPUT / meta["thumbnail_file"])
        log("Thumbnail set")
    except Exception as e:
        warn(f"Thumbnail not set ({e}). Custom thumbnails need a phone-verified channel: youtube.com/verify")
    srt = OUTPUT / meta["subtitles_file"]
    if srt.exists() and srt.stat().st_size > 10:
        try:
            add_captions(token, vid, srt, meta["default_language"])
            log("Subtitles added")
        except Exception as e:
            warn(f"Subtitles not added ({e})")
    return f"https://youtu.be/{vid}"


if __name__ == "__main__":
    link = upload()
    if link:
        (OUTPUT / "youtube_link.txt").write_text(link + "\n")
