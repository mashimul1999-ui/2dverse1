# 3D Animation Studio (Protected Vault)

Core source code is AES-256 encrypted in `studio_core.enc` and decrypts automatically at runtime inside GitHub Actions using `secrets.RUN_SECRET`.

* Upload custom rigged characters (`.fbx`/`.glb`) into `assets/3d/characters/`.
* Upload Mixamo animations (`.fbx`) into `assets/3d/animations/`.
* Upload scripts (`.docx`, `.pdf`, `.txt`, `.json`, `.md`, `.srt`) into `scripts/`.
