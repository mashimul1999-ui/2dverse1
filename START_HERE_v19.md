# Flat Studio v19 — Quick GitHub Upload Guide

1. **Delete old unencrypted Mixamo `.fbx` files** in `assets/3d/animations/` and `assets/3d/characters/` on GitHub (they are now safely encrypted inside `studio_core.enc`, while `assets/3d/characters/` stays open for any NEW custom cartoon `.fbx`/`.glb` you upload later!).
2. **Upload everything from `2dverse1-pure3d-v19-encrypted.zip`** to your `2dverse1` repo (replacing `studio_core.enc`, `features.json`, `ASSET_LICENSES.md`, `.github/workflows/make_video.yml`, `.github/workflows/ci_tests.yml`, and adding `studio_assets_6.tar`).
3. **Also upload `studio_assets_1.tar` through `studio_assets_5.tar`** (the 5 CC0 asset archives, each under GitHub's 25 MB limit) into the root of your `2dverse1` repo so all 26 sets, 185+ props, HDRIs, and CC0 audio unpack automatically on every runner.
4. Wait ~30s for **CI** to turn green (all 9 test suites passing!).
5. Go to **Actions → Make a 3D Animation Video (Flat Studio v19.0)** and run a 25-second test with:
   - `cast_style`: **`custom_cartoon`** (default — your cartoon character inside all 26 real sets!)
   - `script_writer`: **`groq`** (or **`offline`**) to save Gemini free quota
   - `voice_engine`: **`microsoft`** (free unlimited Edge Neural)
