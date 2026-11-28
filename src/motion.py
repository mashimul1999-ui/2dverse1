"""
Motion graphics renderer: plays the HTML animation templates in motion/ inside a hidden
Chromium browser and records them frame by frame into video (free, runs on GitHub's computer).

Templates: title, kinetic, bullets, big_number, bar_chart, line_chart, pie_chart, timeline,
comparison, quote, fact, steps, map, endcard  +  transparent overlays: lower_third, caption, wipe.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import THEMES  # noqa: E402
from common import ROOT, log  # noqa: E402

STAGE = ROOT / "motion" / "stage.html"
FPS = 30


class Motion:
    def __init__(self, W: int, H: int, theme: str, parent: "Motion | None" = None):
        self.W, self.H, self.theme_name = W, H, theme if theme in THEMES else "modern"
        self.theme = dict(THEMES[self.theme_name])
        self._pw = self.browser = self.page = None
        self._parent = parent
        self._geo_loaded: str | None = None

    def child(self, W: int, H: int) -> "Motion":
        """Another canvas size sharing the same browser (Playwright allows one per thread)."""
        return Motion(W, H, self.theme_name, parent=self).__enter__()

    def __enter__(self):
        if self._parent is not None:
            self.browser = self._parent.browser
        else:
            from playwright.sync_api import sync_playwright
            self._pw = sync_playwright().start()
            self.browser = self._pw.chromium.launch(args=["--disable-web-security", "--allow-file-access-from-files",
                                                          "--font-render-hinting=none"])
        self.page = self.browser.new_page(viewport={"width": self.W, "height": self.H}, device_scale_factor=1)
        self.page.goto(STAGE.resolve().as_uri())
        self.page.wait_for_function("window.MG && window.d3")
        return self

    def __exit__(self, *a):
        try:
            if self._parent is not None:
                self.page.close()
            else:
                self.browser.close()
                self._pw.stop()
        except Exception:
            pass

    def _build(self, template: str, data: dict, duration: float, geo_path: Path | None):
        if geo_path is not None and str(geo_path) != self._geo_loaded:
            self.page.evaluate("g => { window.__GEO = g; }", json.loads(Path(geo_path).read_text(encoding="utf-8")))
            self._geo_loaded = str(geo_path)
        spec = {"template": template, "data": data, "duration": duration, "W": self.W, "H": self.H,
                "theme": self.theme, "themeName": self.theme_name}
        self.page.evaluate("s => MG.build(s)", spec)
        self.page.evaluate("() => document.fonts.ready.then(() => true)")
        self.page.evaluate("s => MG.build(s)", spec)  # rebuild so text fitting uses the loaded fonts

    def render(self, template: str, data: dict, duration: float, out: Path, geo_path: Path | None = None) -> Path:
        """Opaque full-frame graphic -> H.264 mp4."""
        self._build(template, data, duration, geo_path)
        n = max(2, round(duration * FPS))
        proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                                 "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15",
                                 "-pix_fmt", "yuv420p", "-r", str(FPS), "-video_track_timescale", "15360", str(out)],
                                stdin=subprocess.PIPE)
        for i in range(n):
            self.page.evaluate(f"MG.seek({i / FPS:.5f})")
            proc.stdin.write(self.page.screenshot(type="jpeg", quality=92))
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed while rendering {template}")
        return out

    def overlay(self, template: str, data: dict, duration: float, out: Path) -> Path:
        """Transparent overlay -> .mov (PNG codec keeps the alpha channel)."""
        self._build(template, data, duration, None)
        n = max(2, round(duration * FPS))
        proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                                 "-c:v", "png", "-i", "-", "-c:v", "png", "-pix_fmt", "rgba", str(out)],
                                stdin=subprocess.PIPE)
        for i in range(n):
            self.page.evaluate(f"MG.seek({i / FPS:.5f})")
            proc.stdin.write(self.page.screenshot(type="png", omit_background=True))
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed while rendering overlay {template}")
        return out

    def still(self, template: str, data: dict, t: float, out: Path, duration: float = 4.0,
              geo_path: Path | None = None) -> Path:
        self._build(template, data, duration, geo_path)
        self.page.evaluate(f"MG.seek({t})")
        self.page.screenshot(path=str(out), type="png")
        return out


if __name__ == "__main__":  # quick visual test: python src/motion.py
    out = ROOT / "build" / "motion_test"
    out.mkdir(parents=True, exist_ok=True)
    with Motion(1920, 1080, sys.argv[1] if len(sys.argv) > 1 else "modern") as m:
        m.still("bar_chart", {"title": "Soldiers at Plassey", "labels": ["Nawab", "Company"], "numbers": [50000, 3000]}, 3.0,
                out / "bar.png")
        log(f"wrote {out}")
