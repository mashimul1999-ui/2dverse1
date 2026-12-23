# Enterprise 3D Characters & Animations (`assets/3d/`) — 100% Free Guide

Flat Studio v13 supports **three automatic character tiers** (all 100% free, zero credit card):

1. **Custom Named `.vrm` / `.glb` Avatars (Highest Realism):**
   Drop any rigged `.vrm` or `.glb` humanoid named after a cast ID into `assets/3d/characters/` (e.g., `tariq.vrm`, `farhana.glb`, `shafiq.vrm`).
2. **Automatic CC0 Starter Humanoids (`cc0_base_male.vrm`, `cc0_base_female.vrm`, `cc0_base_elder.vrm`):**
   Run `python tools/setup_3d_assets.py --fetch-cc0-avatars` (enabled by default in GitHub Actions) to auto-download free CC0 rigged `.vrm` humanoids from **Open Source Avatars**. Flat Studio v13 dynamically recolors their skin, hair, and outfit fabrics at runtime to match every character's `look` JSON!
3. **Sculpted PBR Procedural 3D Humans (`three3d/procedural_human.js` v2):**
   Zero-dependency built-in fallback with sculpted hair, multi-finger hands, recessed eye sockets, and Bangladeshi Panjabi/Saree/Shawl/Tupi clothing.

---

## Best 100% Free 3D Character Sources (2026)

* **Open Source Avatars (CC0 — 300+ Free Rigged VRM Humanoids):** `github.com/ToxSam/open-source-avatars` — completely public domain (CC0), auto-fetched by `tools/setup_3d_assets.py --fetch-cc0-avatars`.
* **MakeHuman / MPFB2 (Free Open-Source Blender Plugin):** Sculpt photorealistic South Asian / Bangladeshi men, women, and elders with realistic skin pores, facial shape keys, and clothing; export directly as `.glb` (glTF Binary).
* **VRoid Studio (100% Free Desktop/iPad App):** Create expressive stylized 3D humanoids with built-in VRM 1.0 lip-sync visemes (`aa`, `ih`, `ou`, `ee`, `oh`) and export directly as `.vrm`.
* **Mixamo (Free Adobe Account, Zero Credit Card):** Auto-rig any custom `.obj`/`.fbx` humanoid and download free mocap animation `.glb` clips (`idle_breathe.glb`, `talk_gestures.glb`, `argue_point.glb`, `walk_cycle.glb`) into `assets/3d/animations/`.

*(Note: Ready Player Me permanently shut down its public avatar creator on January 31, 2026 and is no longer used.)*
