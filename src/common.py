"""Shared helpers used by every step of the Animation Studio pipeline."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
BUNDLE = BUILD / "bundle"          # the plan, voices and everything the renderer needs
OUTPUT = ROOT / "output"
CHAR_DIR = ROOT / "assets" / "characters"
MUSIC_DIR = ROOT / "assets" / "music"
BRAND_DIR = ROOT / "assets" / "branding"

S2V_CHUNK_SECONDS = 5.0     # one Wan2.2-S2V chunk = 80 frames at 16 fps
AUDIO_OFFSET = 2 / 16       # (legacy timing constant)
LEAD_IN = 0.25              # silence before a line starts
TAIL = 0.45                 # breathing room after a line
MIN_SHOT = 2.0              # shortest shot we allow (seconds)
REACTION_SHOT = 3.0         # length of a silent reaction / narration-free shot

T0 = time.time()


def log(msg: str) -> None:
    print(f"[{time.time() - T0:6.1f}s] {msg}", flush=True)


def warn(msg: str) -> None:
    log(f"WARNING: {msg}")
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::warning::{msg}", flush=True)


def run(cmd: list, quiet: bool = True, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run([str(c) for c in cmd], text=True, capture_output=quiet)
    if check and r.returncode != 0:
        tail = (r.stderr or r.stdout or "")[-1500:] if quiet else ""
        raise RuntimeError(f"Command failed ({r.returncode}): {' '.join(map(str, cmd))[:300]}\n{tail}")
    return r


def ffprobe_duration(path: Path) -> float:
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
             "default=noprint_wrappers=1:nokey=1", path], check=False)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def ffprobe_video(path: Path) -> dict:
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height,r_frame_rate,nb_frames", "-of", "json", path], check=False)
    try:
        return json.loads(r.stdout)["streams"][0]
    except Exception:
        return {}


def load_json(path: Path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        if default is not None:
            return default
        raise


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def load_config() -> dict:
    cfg = load_json(ROOT / "studio_config.json", {})
    return cfg


def slugify(text: str, max_len: int = 60) -> str:
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE).strip().lower()
    text = re.sub(r"[\s_-]+", "-", text)
    return (text[:max_len].strip("-")) or "episode"


def env(name: str, default: str = "") -> str:
    v = os.environ.get(name, "")
    return v.strip() if v and v.strip() else default


def need_tool(name: str) -> None:
    if shutil.which(name) is None:
        sys.exit(f"'{name}' is not installed. On GitHub this is installed automatically.")


# ---------------------------------------------------------------------------
# Languages & voices (all free Microsoft Edge neural voices via edge-tts)
# ---------------------------------------------------------------------------
LANGUAGES = {
    # name: (gTTS code, [male voices], [female voices], narrator voice, font family)
    "english":    ("en", ["en-US-AndrewMultilingualNeural", "en-US-BrianMultilingualNeural", "en-US-GuyNeural",
                          "en-US-ChristopherNeural", "en-US-EricNeural", "en-US-RogerNeural"],
                   ["en-US-AvaMultilingualNeural", "en-US-EmmaMultilingualNeural", "en-US-AriaNeural",
                    "en-US-JennyNeural", "en-US-MichelleNeural"], "en-GB-RyanNeural", "Noto Sans"),
    # Bangladeshi voices only (the bn-IN voices have a West Bengal accent; set voice_overrides to use them on purpose)
    "bangla":     ("bn", ["bn-BD-PradeepNeural"], ["bn-BD-NabanitaNeural"], "bn-BD-PradeepNeural", "Noto Sans Bengali"),
    "hindi":      ("hi", ["hi-IN-MadhurNeural"], ["hi-IN-SwaraNeural"], "hi-IN-MadhurNeural", "Noto Sans Devanagari"),
    "urdu":       ("ur", ["ur-PK-AsadNeural", "ur-IN-SalmanNeural"], ["ur-PK-UzmaNeural", "ur-IN-GulNeural"],
                   "ur-PK-AsadNeural", "Noto Sans Arabic"),
    "spanish":    ("es", ["es-MX-JorgeNeural", "es-ES-AlvaroNeural"], ["es-MX-DaliaNeural", "es-ES-ElviraNeural"],
                   "es-ES-AlvaroNeural", "Noto Sans"),
    "french":     ("fr", ["fr-FR-HenriNeural", "fr-FR-RemyMultilingualNeural"],
                   ["fr-FR-DeniseNeural", "fr-FR-VivienneMultilingualNeural"], "fr-FR-HenriNeural", "Noto Sans"),
    "german":     ("de", ["de-DE-ConradNeural", "de-DE-FlorianMultilingualNeural"],
                   ["de-DE-KatjaNeural", "de-DE-SeraphinaMultilingualNeural"], "de-DE-ConradNeural", "Noto Sans"),
    "portuguese": ("pt", ["pt-BR-AntonioNeural"], ["pt-BR-FranciscaNeural", "pt-BR-ThalitaMultilingualNeural"],
                   "pt-BR-AntonioNeural", "Noto Sans"),
    "italian":    ("it", ["it-IT-DiegoNeural", "it-IT-GiuseppeMultilingualNeural"], ["it-IT-ElsaNeural", "it-IT-IsabellaNeural"],
                   "it-IT-DiegoNeural", "Noto Sans"),
    "arabic":     ("ar", ["ar-SA-HamedNeural", "ar-EG-ShakirNeural"], ["ar-SA-ZariyahNeural", "ar-EG-SalmaNeural"],
                   "ar-SA-HamedNeural", "Noto Sans Arabic"),
    "indonesian": ("id", ["id-ID-ArdiNeural"], ["id-ID-GadisNeural"], "id-ID-ArdiNeural", "Noto Sans"),
    "turkish":    ("tr", ["tr-TR-AhmetNeural"], ["tr-TR-EmelNeural"], "tr-TR-AhmetNeural", "Noto Sans"),
    "russian":    ("ru", ["ru-RU-DmitryNeural"], ["ru-RU-SvetlanaNeural"], "ru-RU-DmitryNeural", "Noto Sans"),
    "japanese":   ("ja", ["ja-JP-KeitaNeural"], ["ja-JP-NanamiNeural"], "ja-JP-KeitaNeural", "Noto Sans CJK JP"),
    "korean":     ("ko", ["ko-KR-InJoonNeural", "ko-KR-HyunsuMultilingualNeural"], ["ko-KR-SunHiNeural"],
                   "ko-KR-InJoonNeural", "Noto Sans CJK KR"),
    "chinese":    ("zh-CN", ["zh-CN-YunxiNeural", "zh-CN-YunjianNeural"], ["zh-CN-XiaoxiaoNeural", "zh-CN-XiaoyiNeural"],
                   "zh-CN-YunjianNeural", "Noto Sans CJK SC"),
}
MULTILINGUAL = (["en-US-AndrewMultilingualNeural", "en-US-BrianMultilingualNeural"],
                ["en-US-AvaMultilingualNeural", "en-US-EmmaMultilingualNeural"])
LANG_ALIASES = {"bengali": "bangla", "bn": "bangla", "en": "english", "hi": "hindi", "es": "spanish",
                "fr": "french", "de": "german", "pt": "portuguese", "ar": "arabic", "ja": "japanese",
                "zh": "chinese", "mandarin": "chinese", "ko": "korean", "ru": "russian", "tr": "turkish",
                "it": "italian", "id": "indonesian", "ur": "urdu"}


def language_key(language: str) -> str:
    k = (language or "english").strip().lower()
    k = LANG_ALIASES.get(k, k)
    return k


def language_info(language: str) -> tuple:
    k = language_key(language)
    if k in LANGUAGES:
        return LANGUAGES[k]
    # Unknown language: multilingual neural voices can still speak it.
    return ("en", MULTILINGUAL[0], MULTILINGUAL[1], MULTILINGUAL[0][1], "Noto Sans")


def voice_locale(voice: str) -> str:
    return "-".join(voice.split("-")[:2]).lower()


def is_multilingual(voice: str) -> bool:
    return "Multilingual" in voice
