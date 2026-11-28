"""
STEP 3 / STEP 5 - The bridge between GitHub (free CPU) and Kaggle (free GPU).

  python src/kaggle_bridge.py prepare   -> copy character pictures into the episode package
  python src/kaggle_bridge.py dispatch  -> upload the package to a PRIVATE Kaggle dataset and
                                           start the GPU worker (T4 x2)
  python src/kaggle_bridge.py status    -> print what the GPU worker is doing
  python src/kaggle_bridge.py collect   -> if the GPU worker finished, download its results

Nothing secret is ever put inside the Kaggle files: your keys stay in GitHub Secrets.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import BUILD, BUNDLE, CHAR_DIR, ROOT, env, load_config, load_json, log, save_json, warn  # noqa: E402

KERNEL_DIR = BUILD / "kernel"
COLLECT_DIR = BUILD / "kaggle_output"


def kaggle(*args: str, check: bool = True, quiet: bool = False) -> subprocess.CompletedProcess:
    cmd = ["kaggle", *args]
    r = subprocess.run(cmd, text=True, capture_output=True)
    if not quiet:
        out = (r.stdout + r.stderr).strip()
        if out:
            print(out[-3000:], flush=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"kaggle {' '.join(args)} failed:\n{(r.stdout + r.stderr)[-2000:]}")
    return r


def ids() -> tuple[str, str, str]:
    user = env("KAGGLE_USERNAME")
    if not user:
        sys.exit("KAGGLE_USERNAME secret is missing. Add it in GitHub -> Settings -> Secrets -> Actions.")
    cfg = load_config()
    ds = f"{user}/{cfg.get('kaggle_dataset_slug', 'animation-studio-episode')}"
    kn = f"{user}/{cfg.get('kaggle_kernel_slug', 'animation-studio-render')}"
    return user, ds, kn


def set_output(**kv) -> None:
    path = os.environ.get("GITHUB_OUTPUT")
    for k, v in kv.items():
        log(f"output {k}={v}")
        if path:
            with open(path, "a") as f:
                f.write(f"{k}={v}\n")


# ---------------------------------------------------------------------------
def prepare() -> None:
    """Character pictures + archival pictures into the bundle; decide what the GPU must paint."""
    from PIL import Image, ImageOps
    manifest = load_json(BUNDLE / "manifest.json")
    for c in manifest["cast"]:
        src = CHAR_DIR / c.get("image", "") if c.get("image") else None
        if src and src.exists():
            img = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
            img.thumbnail((1920, 1920), Image.LANCZOS)
            dst = BUNDLE / f"cast_{c['id']}.png"
            img.save(dst, optimize=True)
            c["image"] = dst.name
            c["needs_portrait"] = False
            log(f"Character picture ready: {c['name']} ({img.width}x{img.height})")
        else:
            c["image"] = ""
            c["needs_portrait"] = True
            log(f"{c['name']} has no picture - the GPU worker will paint a full-body reference")
    # archival pictures for history videos (Wikimedia Commons, free licences, credited)
    credits = manifest.setdefault("credits", [])
    from research import commons_images, download
    for sc in manifest["scenes"]:
        if sc.get("route") != "archival":
            continue
        hits = commons_images(sc.get("archival_query") or manifest["title"], n=2)
        got = None
        for h in hits:
            got = download(h["url"], BUNDLE / f"arch_{sc['scene_id']}.jpg")
            if got:
                credits.append(h["credit"])
                break
        if got:
            sc["archival_image"] = got.name
            log(f"{sc['scene_id']}: archival picture found ({hits[0]['title'][:60]})")
        else:  # nothing usable -> the GPU paints and animates a re-creation instead
            sc["route"], sc["kind"] = "i2v", "broll"
            log(f"{sc['scene_id']}: no free archival picture found - an AI re-creation will be made instead")
    if manifest["settings"]["render_quality"] == "preview":
        if any(c["needs_portrait"] for c in manifest["cast"]):
            warn("Preview mode has no GPU to paint characters - simple placeholder cards are used")
    save_json(BUNDLE / "manifest.json", manifest)


# ---------------------------------------------------------------------------
def kernel_status(kn: str) -> str:
    r = kaggle("kernels", "status", kn, check=False, quiet=True)
    text = (r.stdout + r.stderr).lower()
    for st in ("queued", "running", "complete", "error", "cancel", "new_script", "newscript"):
        if st in text:
            return st
    if "404" in text or "not found" in text or "denied" in text:
        return "missing"
    return "unknown:" + text[-200:]


def dispatch() -> None:
    user, ds, kn = ids()
    manifest = load_json(BUNDLE / "manifest.json")
    run_id = manifest["run_id"]
    status = kernel_status(kn)
    log(f"GPU worker currently: {status}")
    if status in ("queued", "running") and env("FORCE_NEW_RENDER", "false").lower() != "true":
        sys.exit("A video is still rendering on Kaggle. Wait for it to finish (or tick 'force' to replace it).")

    # 1) upload the episode package as a private dataset (new version each time)
    cfg = load_config()
    save_json(BUNDLE / "dataset-metadata.json", {
        "title": "Animation Studio Episode", "id": ds,
        "licenses": [{"name": "CC0-1.0"}]})
    exists = kaggle("datasets", "status", ds, check=False, quiet=True).returncode == 0
    if exists:
        kaggle("datasets", "version", "-p", str(BUNDLE), "-m", f"episode {run_id}", "--dir-mode", "zip")
    else:
        kaggle("datasets", "create", "-p", str(BUNDLE), "--dir-mode", "zip")
    log("Waiting for Kaggle to process the upload...")
    for i in range(60):
        st = kaggle("datasets", "status", ds, check=False, quiet=True).stdout.strip().lower()
        if "ready" in st:
            break
        time.sleep(10)
    time.sleep(20)  # extra safety: let the new version become the default one

    # 2) push the GPU worker with this episode's id baked in
    if KERNEL_DIR.exists():
        shutil.rmtree(KERNEL_DIR)
    KERNEL_DIR.mkdir(parents=True)
    code = (ROOT / "kaggle_worker" / "render_worker.py").read_text()
    (KERNEL_DIR / "render_worker.py").write_text(code.replace("__RUN_ID__", run_id, 1))
    slug = kn.split("/", 1)[1]
    save_json(KERNEL_DIR / "kernel-metadata.json", {
        "id": kn, "title": slug, "code_file": "render_worker.py", "language": "python",
        "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True,
        "machine_shape": "NvidiaTeslaT4", "dataset_sources": [ds], "competition_sources": [],
        "kernel_sources": [], "model_sources": []})
    for attempt in range(3):
        r = kaggle("kernels", "push", "-p", str(KERNEL_DIR), "--accelerator", "NvidiaTeslaT4", check=False)
        if r.returncode == 0 and "error" not in (r.stdout + r.stderr).lower():
            break
        log("Push failed, retrying in 30 s...")
        time.sleep(30)
    else:
        raise RuntimeError("Could not start the Kaggle GPU worker. Check that your Kaggle phone number is "
                           "verified (needed for GPU + internet).")
    talk = sum(int(sc.get("chunks", 1)) for sc in manifest["scenes"] if sc.get("route") == "s2v")
    motion = sum(1 for sc in manifest["scenes"] if sc.get("route") == "i2v")
    images = len(manifest["scenes"]) + len(manifest.get("locations", [])) + len(manifest.get("cast", [])) + 3
    est = (talk * 16 + motion * 14) / max(1, int(cfg.get("max_gpus", 2))) + images * 0.7 + 15
    log(f"GPU worker started: https://www.kaggle.com/code/{kn}")
    log(f"Estimated GPU time: about {int(est // 60)} h {int(est % 60)} min (plus ~25 min setup and downloads). "
        "Workflow '2 - Finish & Publish' checks automatically every 2 hours, or run it by hand.")
    save_json(BUILD / "dispatch.json", {"run_id": run_id, "kernel": kn, "dataset": ds, "time": time.time()})


def status() -> None:
    _, _, kn = ids()
    st = kernel_status(kn)
    log(f"Kaggle GPU worker status: {st}  (https://www.kaggle.com/code/{kn})")
    set_output(status=st)


def release_exists(tag: str) -> bool:
    if not shutil.which("gh"):
        return False
    r = subprocess.run(["gh", "release", "view", tag], capture_output=True, text=True)
    return r.returncode == 0


def collect() -> None:
    _, _, kn = ids()
    st = kernel_status(kn)
    log(f"Kaggle GPU worker status: {st}")
    if st in ("queued", "running", "missing") or st.startswith("unknown"):
        set_output(ready="false", status=st)
        return
    if COLLECT_DIR.exists():
        shutil.rmtree(COLLECT_DIR)
    COLLECT_DIR.mkdir(parents=True)
    kaggle("kernels", "output", kn, "-p", str(COLLECT_DIR), "--force", check=False)
    manifests = sorted(COLLECT_DIR.rglob("manifest.json"))
    if not manifests:
        log("The GPU worker produced no files (it may have been stopped). Nothing to publish.")
        set_output(ready="false", status=st)
        return
    bundle = manifests[0].parent
    run_id = load_json(bundle / "manifest.json")["run_id"]
    tag = f"episode-{run_id}"
    if release_exists(tag) and env("REPUBLISH", "false").lower() != "true":
        log(f"Episode {run_id} was already published ({tag}). Nothing new to do.")
        set_output(ready="false", status="already_published")
        return
    report = load_json(bundle / "render_report.json", {})
    log(f"Collected episode {run_id}: {report.get('summary', report.get('status', '?'))}")
    for e in report.get("errors", [])[:3]:
        warn("GPU worker: " + e.splitlines()[0][:300])
    if BUNDLE.exists():
        shutil.rmtree(BUNDLE)
    shutil.copytree(bundle, BUNDLE)
    set_output(ready="true", run_id=run_id, status=st)


if __name__ == "__main__":
    {"prepare": prepare, "dispatch": dispatch, "status": status, "collect": collect}[sys.argv[1]]()
