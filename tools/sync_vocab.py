"""
Reads the drawing engine (flat/*.js) and writes src/engine_vocab.json - the list of every set, prop,
costume, headwear, animal, icon, expression and infographic the engine can draw. The AI director and
the prompt kit read this file, so they can never ask for something the engine cannot draw.
Run after changing flat/*.js:   python tools/sync_vocab.py
"""
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    b = p.chromium.launch(args=["--allow-file-access-from-files"])
    pg = b.new_page()
    pg.goto((ROOT / "flat" / "flat.html").as_uri())
    pg.wait_for_function("window.FS && FS.gfx")
    v = pg.evaluate("""() => ({sets: FS.sets.NAMES, labels: Object.fromEntries(FS.sets.NAMES.map(n => [n, FS.sets.info(n).label])),
        props: FS.props.KINDS, icons: FS.ICONS, expr: FS.rig.EXPRESSIONS, tmpl: FS.gfx.TEMPLATES, costumes: FS.wardrobe.COSTUMES,
        headwear: FS.wardrobe.HEADWEAR, animals: FS.animals.KINDS})""")
    b.close()
(ROOT / "src" / "engine_vocab.json").write_text(json.dumps(v, indent=1), encoding="utf-8")
print("wrote src/engine_vocab.json:", {k: len(x) for k, x in v.items()})
