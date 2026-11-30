"""
Flat-Studio v9 Automated Cut-Out Puppet Importer (tools/import_puppet.py).
100% Free & Offline (uses only Pillow + NumPy from requirements.txt).

Takes an artist-drawn 2D cut-out puppet sheet on a flat green (#00FF00) background
with magenta (#FF00FF) joint dots:
  1. Cleanly chroma-keys out the green background with anti-spill alpha edge smoothing.
  2. Finds all magenta (#FF00FF) joint-dot centers and removes the dots cleanly (inpainting from local neighbor pixels).
  3. Extracts each connected body-part island into its own cropped transparent PNG.
  4. Classifies pieces by row/geometry (head, torso, near_upper_arm, far_upper_arm, near_forearm, far_forearm, legs)
     and writes a ready-to-animate rig_map.json into assets/library/puppets/<puppet_id>/
     + registers it inside assets/library/manifest.json.

Usage:
  python tools/import_puppet.py path/to/rakib_sheet.png --id rakib
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from common import load_json, log, save_json  # noqa: E402


def _connected_components(mask: np.ndarray, min_area: int = 250) -> list[tuple[int, int, int, int, int, np.ndarray]]:
    """Pure-NumPy/Python BFS connected components on a boolean mask. Returns [(x0, y0, x1, y1, area, coords)]."""
    h, w = mask.shape
    visited = np.zeros((h, w), dtype=bool)
    ys, xs = np.nonzero(mask)
    comps = []
    # Downsample grid scan via BFS
    for y0, x0 in zip(ys.tolist(), xs.tolist()):
        if visited[y0, x0]:
            continue
        q = deque([(y0, x0)])
        visited[y0, x0] = True
        min_x = max_x = x0
        min_y = max_y = y0
        pts = []
        while q:
            cy, cx = q.popleft()
            pts.append((cy, cx))
            if cx < min_x: min_x = cx
            if cx > max_x: max_x = cx
            if cy < min_y: min_y = cy
            if cy > max_y: max_y = cy
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                    visited[ny, nx] = True
                    q.append((ny, nx))
        if len(pts) >= min_area:
            comps.append((min_x, min_y, max_x + 1, max_y + 1, len(pts), np.array(pts, dtype=np.int32)))
    return comps


def chroma_key_and_detect_joints(img: Image.Image) -> tuple[np.ndarray, list[tuple[float, float]]]:
    """Remove #00FF00 green screen (with green despill) and detect #FF00FF magenta joint dots."""
    rgba = np.array(img.convert("RGBA"), dtype=np.uint8)
    r = rgba[:, :, 0].astype(np.int16)
    g = rgba[:, :, 1].astype(np.int16)
    b = rgba[:, :, 2].astype(np.int16)

    # 1. Detect magenta (#FF00FF) joint dots: high R, high B, low G
    magenta_mask = (r > 180) & (b > 180) & (g < 90) & ((r - g) > 100) & ((b - g) > 100)
    dot_comps = _connected_components(magenta_mask, min_area=6)
    joints: list[tuple[float, float]] = []
    for x0, y0, x1, y1, _area, pts in dot_comps:
        cy = float(pts[:, 0].mean())
        cx = float(pts[:, 1].mean())
        joints.append((cx, cy))
        # Paint over joint dot pixels with median of surrounding non-magenta ring
        pad = 4
        ry0, ry1 = max(0, y0 - pad), min(rgba.shape[0], y1 + pad)
        rx0, rx1 = max(0, x0 - pad), min(rgba.shape[1], x1 + pad)
        patch = rgba[ry0:ry1, rx0:rx1]
        pmask = ~magenta_mask[ry0:ry1, rx0:rx1] & ~((patch[:, :, 1].astype(np.int16) > 170) & (patch[:, :, 0].astype(np.int16) < 100))
        if pmask.any():
            fill_rgb = np.median(patch[pmask][:, :3], axis=0).astype(np.uint8)
            rgba[pts[:, 0], pts[:, 1], :3] = fill_rgb

    # 2. Chroma-key flat green (#00FF00) background + green edge despill
    green_dom = g - np.maximum(r, b)
    bg_mask = (g > 140) & (green_dom > 55)
    alpha = np.where(bg_mask, 0, 255).astype(np.uint8)
    # Soft anti-spill on border fringe pixels
    fringe = (~bg_mask) & (green_dom > 18) & (g > 110)
    if fringe.any():
        rgba[fringe, 1] = np.minimum(rgba[fringe, 1], np.maximum(rgba[fringe, 0], rgba[fringe, 2]))
    rgba[:, :, 3] = alpha
    return rgba, joints


def import_puppet_sheet(sheet_path: Path, puppet_id: str, out_root: Path | None = None) -> dict:
    """Import a green-screen + magenta-dot puppet sheet into assets/library/puppets/<puppet_id>/."""
    img = Image.open(sheet_path)
    rgba, joints = chroma_key_and_detect_joints(img)
    fg_mask = rgba[:, :, 3] > 20
    # Scale down slightly for fast BFS if image is huge, then map bboxes cleanly
    h, w = fg_mask.shape
    scale = max(1, max(h, w) // 512)
    small = fg_mask[::scale, ::scale]
    comps = _connected_components(small, min_area=max(20, int(300 / (scale * scale))))

    boxes = []
    for x0, y0, x1, y1, area, _ in comps:
        bx0, by0 = max(0, x0 * scale - 2), max(0, y0 * scale - 2)
        bx1, by1 = min(w, x1 * scale + 2), min(h, y1 * scale + 2)
        boxes.append({"x0": bx0, "y0": by0, "x1": bx1, "y1": by1, "cx": (bx0 + bx1) / 2, "cy": (by0 + by1) / 2, "area": area * scale * scale})

    # Sort top-to-bottom, then left-to-right (matches standard 3-row cut-out sheet: row1=head+torso, row2=upper arms, row3=forearms/legs)
    boxes.sort(key=lambda b: (int(b["cy"] / max(1, h / 3.2)), b["cx"]))
    default_slots = ["head", "torso", "far_upper_arm", "near_upper_arm", "far_forearm", "near_forearm", "legs"]

    out_root = out_root or (ROOT / "assets" / "library" / "puppets")
    pdir = out_root / puppet_id
    pdir.mkdir(parents=True, exist_ok=True)

    # Target world placement coordinates for Flat-Studio character local space (feet at y=0)
    WORLD_LAYOUT = {
        "head":           {"x": -70, "y": -485, "w": 140, "h": 145, "pivot": [0, -345]},
        "torso":          {"x": -85, "y": -355, "w": 170, "h": 175, "pivot": [0, -200]},
        "far_upper_arm":  {"x": -115, "y": -340, "w": 55, "h": 95,  "pivot": [-55, -325]},
        "near_upper_arm": {"x": 55,  "y": -340, "w": 55, "h": 95,  "pivot": [55, -325]},
        "far_forearm":    {"x": -120, "y": -255, "w": 50, "h": 95,  "pivot": [-75, -245]},
        "near_forearm":   {"x": 65,  "y": -255, "w": 50, "h": 95,  "pivot": [75, -245]},
        "legs":           {"x": -75, "y": -205, "w": 150, "h": 205, "pivot": [0, -200]},
    }

    parts: dict[str, dict] = {}
    for idx, b in enumerate(boxes):
        name = default_slots[idx] if idx < len(default_slots) else f"extra_{idx}"
        crop = Image.fromarray(rgba[b["y0"]:b["y1"], b["x0"]:b["x1"]], mode="RGBA")
        out_png = pdir / f"{name}.png"
        crop.save(out_png)
        # Collect local normalized joint coordinates falling inside this piece
        local_joints = [
            [round((jx - b["x0"]) / max(1, b["x1"] - b["x0"]), 3), round((jy - b["y0"]) / max(1, b["y1"] - b["y0"]), 3)]
            for jx, jy in joints if b["x0"] <= jx <= b["x1"] and b["y0"] <= jy <= b["y1"]
        ]
        lay = dict(WORLD_LAYOUT.get(name, {"x": -60, "y": -250, "w": 120, "h": 120, "pivot": [0, -200]}))
        lay["uri"] = out_png.resolve().as_uri()
        lay["file"] = f"{puppet_id}/{name}.png"
        lay["detected_joints"] = local_joints
        parts[name] = lay

    rig = {
        "puppet_id": puppet_id,
        "scale": 1.0,
        "source_sheet": sheet_path.name,
        "total_joints_detected": len(joints),
        "parts": parts,
    }
    save_json(pdir / "rig_map.json", rig)

    # Register in assets/library/manifest.json if under standard library
    lib_manifest = out_root.parent / "manifest.json"
    if lib_manifest.is_file():
        data = load_json(lib_manifest)
        data.setdefault("puppets", {})[puppet_id] = {"puppet_id": puppet_id, "rig_map": f"puppets/{puppet_id}/rig_map.json", "parts": len(parts)}
        save_json(lib_manifest, data)

    log(f"Imported puppet '{puppet_id}': {len(parts)} parts, {len(joints)} joint dots -> {pdir / 'rig_map.json'}")
    return rig


def main() -> None:
    ap = argparse.ArgumentParser(description="Import a green-screen (#00FF00) + magenta-dot (#FF00FF) puppet sheet into Flat-Studio v9.")
    ap.add_argument("sheet", type=Path, help="Path to the PNG/JPG puppet sheet")
    ap.add_argument("--id", required=True, help="Puppet ID (e.g., rakib)")
    args = ap.parse_args()
    import_puppet_sheet(args.sheet, args.id)


if __name__ == "__main__":
    main()
