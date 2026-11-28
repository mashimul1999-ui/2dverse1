"""
Click-worthy thumbnails: cut-out characters with white outlines and glow, a dramatic background,
huge bold text with a highlighted word, arrows/emoji stickers - in 3 different layouts so you can
use YouTube's "Test & Compare" (A/B test thumbnails).

Cut-outs come from the GPU's expressive thumbnail poses (or the character pictures / keyframes),
with the background removed by rembg (free AI) - or by a simple plain-background remover if rembg
is not available.
"""
from __future__ import annotations

import math
import random
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

from common import ROOT, log, warn

FONTS = ROOT / "motion" / "fonts"
EMOJI = {"shocked": "😱", "surprised": "😲", "excited": "🔥", "laughing": "😂", "amused": "😂", "scared": "😨",
         "terrified": "😱", "angry": "😡", "furious": "🤬", "sad": "😢", "confused": "🤔", "mysterious": "❓",
         "happy": "😄", "proud": "🏆", "worried": "😬"}


def font(size: int, kind: str = "black", text: str = "") -> ImageFont.FreeTypeFont:
    if any("ঀ" <= ch <= "৿" for ch in text):
        path = FONTS / "noto-sans-bengali-bengali-800-normal.woff2"
    elif any("぀" <= ch <= "鿿" or "가" <= ch <= "힯" for ch in text):
        try:
            p = subprocess.run(["fc-match", "-f", "%{file}", "Noto Sans CJK SC:black"], capture_output=True, text=True).stdout
            return ImageFont.truetype(p, size)
        except Exception:
            path = FONTS / "montserrat-latin-900-normal.woff2"
    else:
        path = {"black": FONTS / "montserrat-latin-900-normal.woff2", "bebas": FONTS / "bebas-neue-latin-400-normal.woff2",
                "round": FONTS / "baloo-2-latin-800-normal.woff2"}.get(kind, FONTS / "montserrat-latin-900-normal.woff2")
    try:
        return ImageFont.truetype(str(path), size)
    except Exception:
        import graphics
        return graphics.font(size, "Noto Sans")


def emoji_img(ch: str, size: int) -> Image.Image | None:
    try:
        p = subprocess.run(["fc-match", "-f", "%{file}", "Noto Color Emoji"], capture_output=True, text=True).stdout.strip()
        f = ImageFont.truetype(p, 109)
        im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True)
        bb = im.getbbox()
        return im.crop(bb).resize((size, size), Image.LANCZOS) if bb else None
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Cut-outs
# ---------------------------------------------------------------------------
_SESSION = None


def remove_bg(img: Image.Image) -> Image.Image:
    global _SESSION
    img = img.convert("RGB")
    try:
        from rembg import new_session, remove
        if _SESSION is None:
            _SESSION = new_session("isnet-general-use")
        out = remove(img, session=_SESSION)
        if out.getbbox():
            return out
    except Exception as e:
        warn(f"rembg not available ({str(e)[:80]}); using the simple background remover")
    # plain-background fallback: flood from the borders by colour distance
    a = np.asarray(img).astype(np.int16)
    corners = np.concatenate([a[:8, :8].reshape(-1, 3), a[:8, -8:].reshape(-1, 3), a[-8:, :8].reshape(-1, 3), a[-8:, -8:].reshape(-1, 3)])
    bg = np.median(corners, axis=0)
    dist = np.sqrt(((a - bg) ** 2).sum(axis=2))
    mask = Image.fromarray(((dist > 38) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    out = img.convert("RGBA")
    out.putalpha(mask)
    return out


def stroke(cut: Image.Image, width: int, color=(255, 255, 255, 255), glow=(0, 0, 0, 180)) -> Image.Image:
    a = cut.split()[-1]
    pad = width * 3
    W, H = cut.width + 2 * pad, cut.height + 2 * pad
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    big = Image.new("L", (W, H), 0)
    big.paste(a, (pad, pad))
    grown = big.filter(ImageFilter.MaxFilter(width * 2 + 1)).point(lambda v: 255 if v > 30 else 0)
    shadow = grown.filter(ImageFilter.GaussianBlur(width * 1.4))
    base.paste(Image.new("RGBA", (W, H), glow), (0, 0), shadow)
    base.paste(Image.new("RGBA", (W, H), color), (0, 0), grown)
    base.alpha_composite(cut, (pad, pad))
    return base


def trim(img: Image.Image) -> Image.Image:
    bb = img.split()[-1].point(lambda v: 255 if v > 20 else 0).getbbox()
    return img.crop(bb) if bb else img


def cutouts(manifest: dict, bundle: Path) -> list[Image.Image]:
    out = []
    cast = {c["id"]: c for c in manifest.get("cast", [])}
    for t in manifest.get("thumbnail_art", []):
        p = bundle / f"{t['id']}.png"
        src = p if p.is_file() else (bundle / cast.get(t["character"], {}).get("image", "x") if t.get("character") in cast else None)
        if src and src.is_file():
            try:
                im = Image.open(src)
                im.thumbnail((1400, 1400))
                c = trim(remove_bg(im))
                if c.getbbox() and c.width > 50:
                    out.append(ImageEnhance.Contrast(ImageEnhance.Color(c).enhance(1.15)).enhance(1.08))
            except Exception as e:
                warn(f"cut-out failed ({e})")
    return out[:3]


# ---------------------------------------------------------------------------
# Background + text
# ---------------------------------------------------------------------------
def hexrgb(h: str) -> tuple:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def background(src: Image.Image | None, W: int, H: int, theme: dict, rays: bool) -> Image.Image:
    if src is None:
        bg = Image.new("RGB", (W, H), hexrgb(theme["bg"]))
    else:
        bg = ImageOps.fit(src.convert("RGB"), (W, H), Image.LANCZOS, centering=(0.5, 0.4))
        bg = bg.filter(ImageFilter.GaussianBlur(3))
        bg = ImageEnhance.Contrast(ImageEnhance.Color(bg).enhance(1.35)).enhance(1.15)
        bg = ImageEnhance.Brightness(bg).enhance(0.75)
    if rays:
        ray = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(ray)
        cx, cy = W * 0.62, H * 0.55
        for k in range(18):
            a0 = k * 2 * math.pi / 18
            d.polygon([(cx, cy), (cx + math.cos(a0) * W * 2, cy + math.sin(a0) * W * 2),
                       (cx + math.cos(a0 + 0.12) * W * 2, cy + math.sin(a0 + 0.12) * W * 2)], fill=70)
        ray = ray.filter(ImageFilter.GaussianBlur(6))
        bg.paste(Image.new("RGB", (W, H), hexrgb(theme["accent"])), (0, 0), ray)
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([W * 0.25, H * 0.05, W * 1.0, H * 1.1], fill=110)
    glow = glow.filter(ImageFilter.GaussianBlur(W // 10))
    bg.paste(Image.new("RGB", (W, H), (255, 240, 200)), (0, 0), glow.point(lambda v: v // 3))
    vig = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vig).ellipse([-W * 0.2, -H * 0.25, W * 1.2, H * 1.25], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(W // 8))
    return Image.composite(bg, ImageEnhance.Brightness(bg).enhance(0.35), vig)


def big_text(canvas: Image.Image, text: str, box: tuple, theme: dict, rotate: float = -3.0, highlight: int = -1) -> None:
    x0, y0, x1, y1 = box
    words = text.upper().split() if text.isascii() else text.split()
    if not words:
        return
    if highlight < 0:
        highlight = max(range(len(words)), key=lambda i: len(words[i])) if len(words) > 1 else 0
    bw, bh = int(x1 - x0), int(y1 - y0)
    best = None
    for size in range(int(bh * 0.6), 20, -4):
        f = font(size, "black", text)
        lines, cur = [], []
        dd = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        for i, w in enumerate(words):
            test = " ".join(x for _, x in cur + [(i, w)])
            if dd.textlength(test, font=f) <= bw * 0.96 or not cur:
                cur.append((i, w))
            else:
                lines.append(cur)
                cur = [(i, w)]
        lines.append(cur)
        lh = int(size * 1.08)
        widest = max(dd.textlength(" ".join(w for _, w in ln), font=f) for ln in lines)
        if len(lines) <= 3 and lh * len(lines) <= bh and widest <= bw * 0.9:
            best = (f, lines, lh, size)
            break
    if best is None:
        return
    f, lines, lh, size = best
    layer = Image.new("RGBA", (bw + 200, bh + 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y = 100 + (bh - lh * len(lines)) // 2
    acc, acc2 = hexrgb(theme["accent"]), hexrgb(theme.get("accent2", "#ff3d7f"))
    for line in lines:
        x = 100
        for i, w in line:
            tw = d.textlength(w + " ", font=f)
            if i == highlight:
                pad = size * 0.08
                d.rounded_rectangle([x - pad, y + size * 0.06, x + d.textlength(w, font=f) + pad, y + size * 1.08],
                                    radius=int(size * 0.12), fill=acc2 + (255,))
                d.text((x, y), w, font=f, fill=(255, 255, 255), stroke_width=max(4, size // 14), stroke_fill=(0, 0, 0))
            else:
                d.text((x, y), w, font=f, fill=acc + (255,), stroke_width=max(5, size // 11), stroke_fill=(0, 0, 0))
            x += tw
        y += lh
    shadow = layer.split()[-1].filter(ImageFilter.GaussianBlur(10))
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", layer.size, (0, 0, 0, 200)), (8, 10), shadow)
    sh.alpha_composite(layer)
    sh = sh.rotate(rotate, resample=Image.BICUBIC, expand=False)
    canvas.alpha_composite(sh, (int(x0) - 100, int(y0) - 100))


def arrow(canvas: Image.Image, p0: tuple, p1: tuple, color=(255, 40, 40), width: int = 26) -> None:
    d = ImageDraw.Draw(canvas)
    for w, c in ((width + 14, (255, 255, 255)), (width, color)):
        d.line([p0, p1], fill=c, width=w)
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        L = w * 2.4
        pts = [p1, (p1[0] - L * math.cos(ang - 0.5), p1[1] - L * math.sin(ang - 0.5)),
               (p1[0] - L * math.cos(ang + 0.5), p1[1] - L * math.sin(ang + 0.5))]
        d.polygon(pts, fill=c)


def place_cut(canvas: Image.Image, cut: Image.Image, cx: float, bottom: float, height: float, rot: float = 0, flip=False):
    c = cut.transpose(Image.FLIP_LEFT_RIGHT) if flip else cut
    k = height / c.height
    c = c.resize((max(1, int(c.width * k)), max(1, int(c.height * k))), Image.LANCZOS)
    c = stroke(c, max(6, int(canvas.height * 0.012)))
    if rot:
        c = c.rotate(rot, resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(c, (int(cx - c.width / 2), int(bottom - c.height + c.height * 0.04)))


def best_frame(manifest, bundle, shot_files, durs) -> Image.Image | None:
    pref = ["shocked", "surprised", "excited", "terrified", "scared", "laughing", "angry", "happy", "amused"]
    scenes = sorted(manifest["scenes"], key=lambda sc: (sc["emotion"] not in pref, len(sc["characters"]) == 0,
                                                       sc.get("route") == "graphic"))
    for sc in scenes:
        k = bundle / sc["keyframe"] if sc.get("keyframe") else None
        if k and k.is_file():
            return Image.open(k)
    for sc in scenes:
        f = shot_files.get(sc["scene_id"])
        if f and f.is_file():
            tmp = f.with_suffix(".thumbsrc.png")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{durs[sc['scene_id']] * 0.45:.2f}", "-i", str(f),
                            "-frames:v", "1", str(tmp)])
            if tmp.is_file():
                return Image.open(tmp)
    return None


def make_thumbnails(manifest: dict, bundle: Path, work: Path, out_dir: Path, portrait: bool, theme: dict,
                    family: str, shot_files: dict, durs: dict) -> list[Path]:
    W, H = (1080, 1920) if portrait else (1280, 720)
    text = manifest.get("thumbnail_text") or manifest["title"]
    src = best_frame(manifest, bundle, shot_files, durs)
    cuts = cutouts(manifest, bundle)
    emos = [sc["emotion"] for sc in manifest["scenes"]]
    emo = next((e for e in ("shocked", "terrified", "surprised", "excited", "laughing", "angry", "mysterious") if e in emos), "surprised")
    sticker = emoji_img(EMOJI.get(emo, "😱"), int(H * 0.22))
    rnd = random.Random(manifest["run_id"])
    outs = []
    for v in range(3):
        canvas = background(src, W, H, theme, rays=(v != 1)).convert("RGBA")
        if portrait:
            if cuts:
                for i, c in enumerate(cuts[:2]):
                    place_cut(canvas, c, W * (0.5 if len(cuts) == 1 else 0.32 + 0.38 * i), H * 1.0, H * 0.55, rot=(-4 + 8 * i))
            big_text(canvas, text, (W * 0.06, H * 0.08, W * 0.94, H * 0.36), theme, rotate=-2)
        elif v == 0:  # hero: characters right, text left
            if cuts:
                for i, c in enumerate(cuts[:2][::-1]):
                    place_cut(canvas, c, W * (0.84 - 0.22 * i), H * 1.02, H * (0.98 - 0.08 * i), rot=-3 + 5 * i)
            big_text(canvas, text, (W * 0.03, H * 0.1, W * (0.5 if cuts else 0.95), H * 0.85), theme, rotate=-3)
            if sticker:
                canvas.alpha_composite(sticker.rotate(12, expand=True), (int(W * 0.03), int(H * 0.72)))
        elif v == 1:  # duo / versus: characters at both sides, text in the middle
            if len(cuts) >= 2:
                place_cut(canvas, cuts[0], W * 0.16, H * 1.02, H * 0.92, rot=4)
                place_cut(canvas, cuts[1], W * 0.84, H * 1.02, H * 0.92, rot=-4, flip=True)
                big_text(canvas, text, (W * 0.3, H * 0.2, W * 0.7, H * 0.8), theme, rotate=0)
            else:
                if cuts:
                    place_cut(canvas, cuts[0], W * 0.75, H * 1.02, H * 0.92)
                big_text(canvas, text, (W * 0.04, H * 0.15, W * 0.55, H * 0.85), theme, rotate=0)
        else:  # reaction: one huge face + the key moment as a framed "screenshot" with a red arrow
            if src is not None:
                shot = ImageOps.fit(src.convert("RGB"), (int(W * 0.42), int(H * 0.42)), Image.LANCZOS, centering=(0.5, 0.45))
                shot = ImageOps.expand(shot, border=int(H * 0.012), fill=(255, 255, 255)).convert("RGBA")
                shot = shot.rotate(4, resample=Image.BICUBIC, expand=True)
                canvas.alpha_composite(shot, (int(W * 0.04), int(H * 0.5)))
                d = ImageDraw.Draw(canvas)
                cx, cy, r = W * 0.25, H * 0.72, H * 0.14
                for w, col in ((20, (255, 255, 255)), (11, (255, 30, 30))):
                    d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], outline=col, width=w)
                arrow(canvas, (int(W * 0.58), int(H * 0.62)), (int(cx + r * 1.05), int(cy - r * 0.1)))
            if cuts:
                c = cuts[0]
                head = c.crop((0, 0, c.width, int(c.height * 0.62)))
                place_cut(canvas, head, W * 0.8, H * 1.03, H * 1.0, rot=-6)
            big_text(canvas, text, (W * 0.03, H * 0.04, W * 0.6, H * 0.46), theme, rotate=-4)
            if sticker:
                canvas.alpha_composite(sticker, (int(W * 0.5), int(H * 0.04)))
        final = canvas.convert("RGB")
        final = ImageEnhance.Sharpness(final).enhance(1.25)
        p = out_dir / ("thumbnail.jpg" if v == 0 else f"thumbnail_{'BC'[v - 1]}.jpg")
        q = 92
        final.save(p, quality=q, optimize=True)
        while p.stat().st_size > 2_000_000 and q > 50:
            q -= 8
            final.save(p, quality=q, optimize=True)
        outs.append(p)
        if portrait:
            break
        rnd.random()
    log(f"Thumbnails: {', '.join(p.name for p in outs)} ({len(cuts)} cut-out character(s))")
    return outs
