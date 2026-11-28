"""Title cards, end cards, thumbnails and placeholder portraits (Pillow - free)."""
from __future__ import annotations

import subprocess
import textwrap
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps


@lru_cache(maxsize=64)
def font_path(family: str = "Noto Sans", bold: bool = True) -> str | None:
    query = f"{family}:{'bold' if bold else 'regular'}"
    for q in (query, "Noto Sans:bold" if bold else "Noto Sans", "DejaVu Sans:bold" if bold else "DejaVu Sans"):
        try:
            p = subprocess.run(["fc-match", "-f", "%{file}", q], capture_output=True, text=True).stdout.strip()
            if p and Path(p).exists():
                return p
        except FileNotFoundError:
            break
    return None


def font(size: int, family: str = "Noto Sans", bold: bool = True) -> ImageFont.FreeTypeFont:
    p = font_path(family, bold)
    try:
        return ImageFont.truetype(p, size) if p else ImageFont.load_default(size)
    except Exception:
        return ImageFont.load_default()


def cover(img: Image.Image, w: int, h: int) -> Image.Image:
    return ImageOps.fit(img.convert("RGB"), (w, h), Image.LANCZOS, centering=(0.5, 0.4))


def wrap_to_width(draw: ImageDraw.ImageDraw, text: str, fnt, max_w: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    if len(words) <= 1:  # languages without spaces
        chars = max(4, int(len(text) * max_w / max(1, draw.textlength(text, font=fnt))))
        return textwrap.wrap(text, chars) or [text]
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=fnt) <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(img: Image.Image, text: str, *, family: str, size: int, center_y: float,
                    max_w_ratio: float = 0.86, fill=(255, 255, 255), stroke=(0, 0, 0), stroke_w: int | None = None,
                    max_lines: int = 3) -> None:
    draw = ImageDraw.Draw(img)
    W, H = img.size
    for s in range(size, 18, -4):
        fnt = font(s, family)
        lines = wrap_to_width(draw, text, fnt, int(W * max_w_ratio))
        if len(lines) <= max_lines:
            break
    sw = stroke_w if stroke_w is not None else max(2, s // 12)
    line_h = int(s * 1.18)
    y = int(center_y * H - line_h * len(lines) / 2)
    for line in lines:
        w = draw.textlength(line, font=fnt)
        draw.text(((W - w) / 2, y), line, font=fnt, fill=fill, stroke_width=sw, stroke_fill=stroke)
        y += line_h


def darken_blur(img: Image.Image, blur: int = 18, dark: float = 0.45) -> Image.Image:
    return ImageEnhance.Brightness(img.filter(ImageFilter.GaussianBlur(blur))).enhance(dark)


def title_card(bg: Image.Image, W: int, H: int, title: str, channel: str, family: str, out: Path) -> None:
    img = darken_blur(cover(bg, W, H))
    draw_text_block(img, title, family=family, size=int(min(W, H) * 0.10), center_y=0.42)
    if channel:
        draw_text_block(img, channel.upper(), family="Noto Sans", size=int(min(W, H) * 0.035), center_y=0.78,
                        fill=(255, 214, 102), stroke_w=2, max_lines=1)
    img.save(out, quality=95)


def end_card(bg: Image.Image, W: int, H: int, text: str, channel: str, family: str, out: Path) -> None:
    img = darken_blur(cover(bg, W, H), dark=0.38)
    draw_text_block(img, text, family=family, size=int(min(W, H) * 0.075), center_y=0.40)
    d = ImageDraw.Draw(img)
    bw, bh = int(min(W, H) * 0.5), int(min(W, H) * 0.11)
    x0, y0 = (W - bw) // 2, int(H * 0.60)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=bh // 2, fill=(230, 33, 23))
    f = font(int(bh * 0.5), "Noto Sans")
    label = "SUBSCRIBE"
    tw = d.textlength(label, font=f)
    d.text(((W - tw) / 2, y0 + bh * 0.2), label, font=f, fill=(255, 255, 255))
    if channel:
        draw_text_block(img, channel, family="Noto Sans", size=int(min(W, H) * 0.04), center_y=0.80,
                        fill=(230, 230, 230), stroke_w=2, max_lines=1)
    img.save(out, quality=95)


def thumbnail(frame: Image.Image, text: str, family: str, out: Path, portrait: bool) -> None:
    W, H = (1080, 1920) if portrait else (1280, 720)
    img = cover(frame, W, H)
    img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.25)).enhance(1.12)
    # vignette for punch
    vig = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vig).ellipse([-W * 0.25, -H * 0.25, W * 1.25, H * 1.25], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(min(W, H) // 6))
    img = Image.composite(img, ImageEnhance.Brightness(img).enhance(0.45), vig)
    if text:
        draw_text_block(img, text.upper() if text.isascii() else text, family=family,
                        size=int(H * (0.085 if portrait else 0.16)), center_y=0.80 if not portrait else 0.75,
                        fill=(255, 235, 59), stroke=(0, 0, 0), max_w_ratio=0.92, max_lines=2)
    img.save(out, quality=92, optimize=True)
    # YouTube limit is 2 MB
    q = 90
    while out.stat().st_size > 2_000_000 and q > 50:
        img.save(out, quality=q, optimize=True)
        q -= 8


def placeholder_portrait(name: str, appearance: str, W: int, H: int, out: Path, seed: int) -> None:
    import random
    rnd = random.Random(seed)
    c1 = tuple(rnd.randint(40, 120) for _ in range(3))
    c2 = tuple(min(255, v + 90) for v in c1)
    img = Image.new("RGB", (W, H), c1)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(c1, c2)))
    r = int(min(W, H) * 0.18)
    cx, cy = W // 2, int(H * 0.42)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(235, 235, 235))
    d.ellipse([cx - int(r * 1.9), cy + int(r * 1.1), cx + int(r * 1.9), cy + int(r * 4)], fill=(235, 235, 235))
    initials = "".join(p[0] for p in name.split()[:2]).upper() or "?"
    f = font(int(r * 0.9), "Noto Sans")
    tw = d.textlength(initials, font=f)
    d.text((cx - tw / 2, cy - r * 0.6), initials, font=f, fill=c1)
    draw_text_block(img, name, family="Noto Sans", size=int(min(W, H) * 0.07), center_y=0.86, max_lines=1)
    img.save(out)
