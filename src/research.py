"""
Free research helpers (no keys needed):
  * Wikipedia  - real facts, dates and numbers so history / explainer / facts videos are accurate
  * Wikimedia Commons - public-domain / freely licensed archival pictures (paintings, photos, old maps)
  * Freesound (optional free key) - real recorded sound effects (CC0 only, so no credit needed)
Every function fails softly (returns empty) so the pipeline never stops because a site is down.
"""
from __future__ import annotations

import html
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

UA = {"User-Agent": "AnimationStudio/3.0 (free educational video pipeline; github actions)"}


def _get(url: str, timeout: int = 25) -> dict:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def download(url: str, dest: Path, timeout: int = 60) -> Path | None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
        if len(data) < 500:
            return None
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        return dest
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Wikipedia
# ---------------------------------------------------------------------------
def wiki_search(query: str, lang: str = "en", n: int = 3) -> list[str]:
    try:
        q = urllib.parse.urlencode({"action": "query", "list": "search", "srsearch": query, "srlimit": n,
                                    "format": "json"})
        data = _get(f"https://{lang}.wikipedia.org/w/api.php?{q}")
        return [h["title"] for h in data.get("query", {}).get("search", [])]
    except Exception:
        return []


def wiki_extract(title: str, lang: str = "en", max_chars: int = 7000) -> str:
    try:
        q = urllib.parse.urlencode({"action": "query", "prop": "extracts", "explaintext": 1, "titles": title,
                                    "format": "json", "redirects": 1})
        pages = _get(f"https://{lang}.wikipedia.org/w/api.php?{q}").get("query", {}).get("pages", {})
        text = next(iter(pages.values())).get("extract", "") if pages else ""
        text = re.sub(r"\n{2,}", "\n", text)
        text = re.split(r"\n== (See also|References|Notes|External links|Further reading) ==", text)[0]
        return text[:max_chars]
    except Exception:
        return ""


def fact_pack(topic: str, max_chars: int = 12000) -> tuple[str, list[str]]:
    """Return (text, sources) gathered from the most relevant Wikipedia articles."""
    titles = wiki_search(topic, n=3)
    parts, sources, used = [], [], 0
    for t in titles:
        txt = wiki_extract(t, max_chars=max(1500, (max_chars - used) // max(1, len(titles))))
        if txt:
            parts.append(f"### {t}\n{txt}")
            sources.append(f"https://en.wikipedia.org/wiki/{urllib.parse.quote(t.replace(' ', '_'))}")
            used += len(txt)
    return "\n\n".join(parts)[:max_chars], sources


# ---------------------------------------------------------------------------
# Wikimedia Commons archival images
# ---------------------------------------------------------------------------
OK_LICENSES = ("public domain", "pd", "cc0", "cc by", "cc-by")


def commons_images(query: str, n: int = 4, width: int = 1920) -> list[dict]:
    try:
        q = urllib.parse.urlencode({
            "action": "query", "generator": "search", "gsrsearch": f"filetype:bitmap {query}",
            "gsrnamespace": 6, "gsrlimit": 20, "prop": "imageinfo", "iiprop": "url|extmetadata|size",
            "iiurlwidth": width, "format": "json"})
        pages = _get(f"https://commons.wikimedia.org/w/api.php?{q}").get("query", {}).get("pages", {})
    except Exception:
        return []
    results = []
    for p in sorted(pages.values(), key=lambda x: x.get("index", 99)):
        info = (p.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})
        lic = html.unescape(re.sub("<[^>]+>", "", meta.get("LicenseShortName", {}).get("value", ""))).strip()
        if not any(lic.lower().startswith(k) for k in OK_LICENSES):
            continue
        if info.get("width", 0) < 700:
            continue
        artist = html.unescape(re.sub("<[^>]+>", "", meta.get("Artist", {}).get("value", ""))).strip()[:80]
        results.append({"url": info.get("thumburl") or info.get("url"), "page": info.get("descriptionurl", ""),
                        "title": p.get("title", "").replace("File:", ""), "license": lic,
                        "credit": f"{p.get('title', '').replace('File:', '')} - {artist or 'Wikimedia Commons'} ({lic})"})
        if len(results) >= n:
            break
    return results


# ---------------------------------------------------------------------------
# Freesound (optional): CC0 sound effects, needs a free API key in FREESOUND_API_KEY
# ---------------------------------------------------------------------------
def freesound_search(query: str, key: str, max_dur: float = 8.0) -> dict | None:
    if not key:
        return None
    params = {"query": query, "token": key, "page_size": 8, "sort": "score",
              "fields": "id,name,previews,license,duration,username",
              "filter": f'license:"Creative Commons 0" duration:[0.2 TO {max_dur}]'}
    for path in ("search/", "search/text/"):
        try:
            data = _get(f"https://freesound.org/apiv2/{path}?" + urllib.parse.urlencode(params))
            for r in data.get("results", []):
                url = (r.get("previews") or {}).get("preview-hq-mp3")
                if url:
                    return {"url": url, "name": r.get("name", ""), "credit": f"{r.get('name')} by {r.get('username')} (CC0, Freesound)"}
            return None
        except Exception:
            continue
    return None


# ---------------------------------------------------------------------------
# Map data (downloaded at run time, never stored in the repository)
# ---------------------------------------------------------------------------
HIST_BASE = "https://raw.githubusercontent.com/aourednik/historical-basemaps/master/"
MODERN_MAP = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson"


_HIST_INDEX: list | None = None


def historical_index() -> list[dict]:
    """[{year, filename, countries}] for every year that has historical borders."""
    global _HIST_INDEX
    if _HIST_INDEX is None:
        try:
            idx = _get(HIST_BASE + "index.json")
            _HIST_INDEX = [i for i in (idx.get("years", []) if isinstance(idx, dict) else idx)
                           if isinstance(i, dict) and "year" in i]
        except Exception:
            _HIST_INDEX = []
    return _HIST_INDEX


def historical_years() -> list[int]:
    return sorted({int(i["year"]) for i in historical_index()})


def nearest_year(year: int) -> dict | None:
    idx = historical_index()
    if not idx:
        return None
    before = [i for i in idx if int(i["year"]) <= year]
    return max(before, key=lambda i: int(i["year"])) if before else min(idx, key=lambda i: int(i["year"]))


def map_geojson(year: int | None, cache: Path) -> tuple[Path | None, str]:
    """Best map for a year: historical borders for the past, Natural Earth for today."""
    cache.mkdir(parents=True, exist_ok=True)
    if year is not None and year < 2000:
        entry = nearest_year(year)
        if entry:
            name = entry["filename"]
            p = download(HIST_BASE + "geojson/" + name, cache / name, timeout=90)
            if p:
                y = int(entry["year"])
                label = f"{-y} BC" if y < 0 else str(y)
                return p, f"Borders c. {label} - historical-basemaps by A. Ourednik (GPL-3.0)"
    p = download(MODERN_MAP, cache / "modern.geojson", timeout=90)
    return p, "Natural Earth (public domain)" if p else ""
