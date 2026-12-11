# Live2D 2.5D Studio (Silver Crown & Pink Demon)

Zero-SDK WebGL2 2.5D character rigging, Physics3 coupled-pendulum simulation, multi-layer PSD export, and MTAG talking chibi studio supporting both **Silver Crown (Royalty of the Night)** and **Pink Demon (Barmaid of the Night)**.

## Repository Structure

```text
live2d-studio/
├── .github/workflows/
│   └── build-windows-setup.yml   # Auto-builds dist/setup.exe on Windows via Inno Setup 6
├── character0.md                 # Active 45-part Silver Crown layer hierarchy (zIndex 0..44)
├── character_pink_demon.md       # 46-part Pink Demon layer hierarchy (zIndex 0..45)
├── docs/
│   ├── character_physic.md       # Nano Banana 3 N-part decomposition pipeline
│   └── webgl2-rig-physics-anime.md
├── scripts/
│   ├── process_rig.py            # Pink Demon RGBA extraction & rig.json builder
│   ├── process_silver_crown_rig.py # Silver Crown RGBA extraction & rig.json builder
│   ├── export_psd.py             # Multi-layer Photoshop PSD exporter
│   └── build_preview.py          # Unified WebGL2 Studio HTML bundler (--char all)
├── assets/
│   ├── model/                    # Pink Demon rig.json & 46 RGBA parts
│   ├── silver_crown_model/       # Silver Crown rig.json & 45 RGBA parts
│   ├── stage_bgs.json            # Embedded anime stage backgrounds
│   └── chibi_sprites.json        # Q-version chibi sprites
├── dist/
│   ├── silver_crown_rig_preview.html  # Standalone WebGL2 Studio (Silver Crown / Pink Demon switcher)
│   ├── pink_demon_rig_preview.html    # Standalone WebGL2 Studio (Pink Demon / Silver Crown switcher)
│   └── pink_demon_rig.psd             # 46-layer RGBA Photoshop PSD
├── index.html                    # Dual-character launcher page
├── start_web.bat                 # Windows one-click local server & browser launcher
├── start_web.sh                  # macOS/Linux one-click launcher
├── setup.iss                     # Inno Setup 6 script to compile Windows setup.exe
├── .gitignore
└── LICENSE
```

## Quick Start

- **Run directly in browser**: Open `dist/silver_crown_rig_preview.html` (or `index.html` via `start_web.bat` / `start_web.sh`), and click **角色选择** in the top bar to switch between **Silver Crown** and **Pink Demon**.
- **Build Windows `setup.exe`**: Open `setup.iss` in [Inno Setup 6](https://jrsoftware.org/isinfo.php) on Windows (`iscc setup.iss`), or push this repository to GitHub to let GitHub Actions build `dist/setup.exe` automatically.
