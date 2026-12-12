# Live2D 2.5D Studio

> A zero-SDK WebGL2 studio for Live2D-style 2.5D character rigging — three characters, coupled-pendulum physics, multi-layer PSD export, and a voice-driven chibi companion.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![WebGL2](https://img.shields.io/badge/renderer-WebGL2-brightgreen.svg)](#architecture)
[![Zero SDK](https://img.shields.io/badge/Live2D%20SDK-not%20required-success.svg)](#architecture)
[![Parts](https://img.shields.io/badge/parts-45%20%2F%2046%20%2F%2046-orange.svg)](#characters)
[![Python](https://img.shields.io/badge/python-3.8%2B-3776AB.svg)](#build-pipeline)

**English** | [中文](#中文说明)

---

## What is this

Most Live2D-style 2.5D avatars depend on the closed-source Cubism SDK and its proprietary `.moc3` runtime. This repository takes a different path: it implements an equivalent 2.5D rigging and rendering pipeline **from scratch in plain WebGL2 + vanilla JavaScript**. A model is nothing more than an open `rig.json` plus a folder of transparent PNG layers, and the output is a single self-contained HTML file — double-click to run, no build step, no network, no license key.

The repo doubles as a **reproducible character production pipeline**: starting from one 864×1152 front-facing master sheet, you decompose layers against a written contract, auto-slice parts and emit `rig.json`, bundle an interactive Studio, and export a multi-layer PSD. Swapping characters means replacing a single layer-manifest document — not touching the engine.

## Features

**Rendering & deformation**

- 4×4 cubic Bézier surface FFD: Bernstein polynomial evaluation (`B_i(u) * B_j(v)`) over a 16-control-point lattice, driving cheek puff, jaw expansion, and S-shaped back-hair sway
- 1D cubic Bézier path deformer: shapes upper lashes, brows, and the open-mouth lip along 4 control points
- Hardware stencil masking: eyeballs (`ref=1/2`), mouth cavity (`ref=3`), neck shadow (`ref=4`) — iris, tongue/teeth, and jaw shadow are clipped strictly inside their containers
- Unified `Body → Neck → Head` forward kinematics with a three-tier neck bend (0% → 45% → 100%), so the head never detaches from the neck at extreme angles

**Physics**

- 10 independent `MultiPendulumChain` instances — coupled damped spring-pendulum chains where each child link inherits its parent's angular velocity and acceleration
- Covers front hair, side hair, back hair, ahoge, demon horns, eye-jelly X/Y, lash wiggle, skirt, and ribbons
- `dt` clamped to `0.001–0.05` to survive frame drops; ships with randomized auto-blink (2.2–5.0 s) and sinusoidal breathing

**Anime rendering conventions**

- Translucent brows: brows are redrawn over the bangs at `alpha=0.68` so raised expressions stay readable through hair
- Translucent lashes: upper lash contours redrawn over the bangs at `alpha=0.28`
- Bangs cast shadow: a tinted multiply shader (`u_mode==3`) offset by head pose and clipped onto the face silhouette

**Interactive Studio**

| Module | Capability |
| --- | --- |
| Character switch | Pink Demon ⇄ Silver Crown ⇄ Blue Rose Cafe live switching, plus a two-character duet mode |
| Expressions | Happy / Shy / Angry / Tired / Starry, layered over an Idle baseline |
| Poses | Manual pose, both-hands cheer, right-hand wave, arm swing |
| Stage | Five backdrops: pink bedroom, wilderness, city, underwater, wasteland |
| Theme | Midnight default, midnight blue, classic charcoal |
| Outfit | Independent toggles for neck bow, back accessory, head accessory |
| Face tracking | Webcam-driven head pose, blink, and mouth open, with a simulation mode |
| Voice | Local weights or microphone input driving the background chibi companion |
| Extras | Snapshot export, bilingual UI (ZH/EN), parameter panel (blink bounds, mouth response, switch frequency) |

## Quick Start

### Option 1 — open it directly (zero dependencies)

Double-click `dist/blue_rose_rig_preview.html`, `dist/pink_demon_rig_preview.html` or `dist/silver_crown_rig_preview.html`. All three files are **fully self-contained** (PNG assets are base64-inlined, zero external requests, all three characters embedded with in-app switching), 9.8 MB each, work offline, and can be dropped onto any static host as-is.

### Option 2 — one-click launcher

```bash
# Windows
start_web.bat

# macOS / Linux
./start_web.sh
```

The script serves a static server on `127.0.0.1:8765` and opens the `index.html` character picker. If Python is missing, `start_web.bat` degrades gracefully to opening the local file directly.

### Option 3 — manual server

```bash
python -m http.server 8765 --bind 127.0.0.1
# then visit http://127.0.0.1:8765/index.html
```

> Webcam face tracking requires a secure context. Use `http://127.0.0.1` or `https://` — opening via `file://` will not grant camera access.

## Repository Structure

```text
jiu_live2dstudio/
├── index.html                        # Three-character launcher page (character cards)
├── start_web.bat / start_web.sh      # One-click local server + browser launcher
├── setup.iss                         # Inno Setup 6 packaging script
├── README.md / LICENSE (MIT) / .gitignore
├── .github/workflows/
│   ├── build-windows-setup.yml       # Compiles dist/setup.exe and uploads the artifact
│   └── deploy.yml                    # Deploys GitHub Pages on push to main
├── character0.md                     # Silver Crown layer contract (45 slots, 2 † non-mirrored parts)
├── character_pink_demon.md           # Pink Demon layer contract (46 slots)
├── character1.md                     # Blue Rose Cafe layer contract (46 slots, 1 † non-mirrored part)
├── docs/
│   ├── character_physic.md           # Master sheet → per-layer generation → auto-slicing
│   └── webgl2-rig-physics-anime.md   # Engine math, masking, pitfalls and fixes
├── scripts/
│   ├── process_rig.py                # Pink Demon slicing + rig.json generation
│   ├── process_silver_crown_rig.py   # Silver Crown slicing + rig.json generation
│   ├── process_blue_rose_rig.py      # Blue Rose Cafe slicing + rig.json generation
│   ├── build_preview.py              # Inlines engine + assets into standalone HTML (--char all)
│   └── export_psd.py                 # Hand-rolled PSD writer, 46 layers
├── assets/
│   ├── model/                        # Pink Demon: rig.json + 46 parts + 2 wave arms (48 PNGs)
│   ├── silver_crown_model/           # Silver Crown: rig.json + 45 parts + 2 wave arms (47 PNGs)
│   ├── blue_rose_model/              # Blue Rose Cafe: rig.json + 46 parts + 2 wave arms (48 PNGs)
│   ├── stage_bgs.json                # 5 stage backdrops (base64-inlined)
│   └── chibi_sprites.json            # 2 chibi sprite sets
└── dist/
    ├── pink_demon_rig_preview.html   # 9.8 MB standalone Studio (all 3 characters embedded)
    ├── silver_crown_rig_preview.html # 9.8 MB standalone Studio
    ├── blue_rose_rig_preview.html    # 9.8 MB standalone Studio
    └── pink_demon_rig.psd            # 7.9 MB / 864×1152 / 46 layers
```

## Architecture

### Where the engine actually lives

This is the most misunderstood part, so let's be explicit:

- **There is no `src/` directory, and no `.ts` / `.js` source file is committed.**
- The WebGL2 engine (shaders, Bézier deformation, physics, UI logic) is **embedded as a template string inside `scripts/build_preview.py`** — the f-string template starts at line 60, and the `<script>` block spans lines 613–2027.
- The `src/engine/bezierWarp.ts`, `src/engine/webglRenderer.ts`, and `src/engine/physics.ts` paths referenced in `docs/webgl2-rig-physics-anime.md` are **historical TypeScript paths that no longer exist in this repo**. Treat the implementation inside `build_preview.py` as the source of truth.

To change rendering or physics behaviour, edit the template section of `build_preview.py` and re-bundle.

### Data flow

```text
Master sheet (864×1152 transparent PNG)
   │  character*.md defines slots and zIndex contract
   ▼
process_rig.py / process_silver_crown_rig.py / process_blue_rose_rig.py
   │  slice RGBA parts + emit rig.json (partCount / anchors / parts / waveArms)
   ▼
assets/model/parts/*.png  +  assets/model/rig.json
   │  build_preview.py reads, base64-inlines, injects into the engine template
   ▼
dist/*_preview.html (single file, runs offline)
   │
   ├─ export_psd.py → dist/pink_demon_rig.psd (46 layers)
   └─ setup.iss → dist/setup.exe (Windows installer)
```

### Coordinates and anchors

The canvas is fixed at `864×1152` (3:4). `rig.json` chains the kinematics through three anchors — the values below are Pink Demon's; Silver Crown sits slightly lower (`460 → 470`, `266 → 275`, `242 → 250`):

```json
"anchors": { "bodyPivot": [432, 460], "neckPivot": [432, 266], "headPivot": [432, 242] }
```

Each part declares `id` / `group` / `zIndex` / `meshCols` / `meshRows` / `bounds` / `pivot` / `src`. Mesh density determines how smoothly that part deforms — `body_inner`, for example, uses `16×36` to buy 8–10 vertical subdivisions across the neck band. Besides the `parts` array, `rig.json` carries a `waveArms` field holding the `arm_L_wave` / `arm_R_wave` wave-pose variants, which occupy no `zIndex` slot.

## Characters

| Character | Parts | Canvas | Signature pieces | Non-mirrored (†) |
| --- | --- | --- | --- | --- |
| Pink Demon (Barmaid of the Night) | 46 | 864×1152 | `ahoge` cowlick, `horn_L/R` curved horns, `neck_bow_bell` silver-bell choker | none (fully symmetric) |
| Silver Crown (Royalty of the Night) | 45 | 864×1152 | `crown` royal crown, `hair_rose_bow_L` single-side rose, `neck_choker_pendant` ruby pendant | `hair_rose_bow_L`, `crown` |
| Blue Rose Cafe (Cat Girl Maid) | 46 | 864×1152 | `cat_ear_L/R` cat ears, `cat_tail` white fluffy tail, `hair_bow_L/R` twin ribbons, `neck_choker` velvet choker | `cat_tail` |

**The `†` contract**: parts marked `†` exist on one side only or are inherently asymmetric, and must be explicitly skipped during mirror generation. Centre-line single parts (`back_bow`, `hair_bangs`, `face_base`, `nose`, `mouth_*`, …) must never be duplicated left/right either. Unmarked L/R pairs must be generated in the same batch — generating them separately produces visible mismatches in lighting and line weight.

## Build Pipeline

```bash
# 1) Slice parts + emit rig.json (requires numpy and Pillow)
python scripts/process_rig.py
python scripts/process_silver_crown_rig.py
python scripts/process_blue_rose_rig.py

# 2) Bundle standalone HTML (standard library only, no third-party deps)
python scripts/build_preview.py --char all
#    --char pink_demon | silver_crown | blue_rose | all

# 3) Export the multi-layer PSD (requires numpy and Pillow)
python scripts/export_psd.py
```

## Adding a New Character

Swapping characters **requires no engine changes** — only the layer manifest:

1. Copy `character_pink_demon.md` to a new file and rewrite the §6 part table following the fixed band order in §2;
2. Derive `N` from the table (sum of slots = max `zIndex` + 1), guaranteeing `0..N-1` is contiguous with no gaps or duplicates;
3. Mark one-sided and asymmetric parts with `†`, and annotate centre-line parts as non-duplicable;
4. Feed the manifest through `docs/character_physic.md` §1 → §3 → §4 to generate and slice each band;
5. Run the three §5 validations (entry count = `N`, `zIndex` fully covered, no mirrored twins of `†` parts in `parts/`). Only then is the character considered integrated.

## Windows Installer

```bash
# with Inno Setup 6 installed locally
iscc setup.iss
```

Or just push to `main` — `.github/workflows/build-windows-setup.yml` compiles on `windows-latest` and uploads `dist/setup.exe` as a workflow artifact (`dist/setup.exe` is gitignored and never committed).

## Deploying to GitHub Pages

The repo ships `deploy.yml`, but Pages must be enabled once by hand:

1. Open **Settings → Pages**;
2. Set **Source** to **GitHub Actions**;
3. Re-run (or push to `main` to trigger) the `Deploy Pink Demon Studio to GitHub Pages` workflow.

The site then lives at `https://<username>.github.io/jiu_live2dstudio/`. Note that `deploy.yml` publishes the repository root (`path: '.'`), and `index.html` already sits there as the entry point.

## Known Limitations

- **No standalone engine source**: the logic is embedded in the `build_preview.py` template string, so any change requires re-running the bundler. The `src/engine/*.ts` paths in `docs/` are dead links.
- **Hard-coded paths in the slicing scripts**: `process_rig.py`, `process_silver_crown_rig.py`, `process_blue_rose_rig.py`, and `export_psd.py` read from and write to `artifacts/file_generation/ttl=63d/...` (the Blue Rose script uses `user_uploaded_files/ttl=63d/...` instead). Reusing them elsewhere means editing those constants first.
- **Large artifacts**: each Studio HTML is ~9.8 MB and the PSD is ~7.9 MB, a consequence of base64 inlining and lossless layers. Keep this in mind when cloning.
- **Hand-rolled PSD**: `export_psd.py` assembles the PSD with `struct` directly. It reads correctly in mainstream tools but carries no smart objects or nested layer groups.
- **Camera permission required**: face tracking needs an `https://` or `127.0.0.1` context and explicit user consent on first use.

## Requirements

| Purpose | Dependency |
| --- | --- |
| Run the Studio | A modern browser with WebGL2 + stencil support |
| Bundle the HTML | Python 3.8+, standard library only |
| Slice parts / export PSD | Python 3.8+, `numpy`, `Pillow` |
| Build the installer | Inno Setup 6 (Windows) |

## License

[MIT](LICENSE) © 2026 Pink Demon Live2D Studio Contributors

---

# 中文说明

> 零 SDK 依赖的 WebGL2 Live2D 2.5D 角色绑定工作室 —— 三角色、耦合摆链物理、多图层 PSD 导出、语音驱动 Q 版小人。

## 这是什么

大多数 Live2D 风格的 2.5D 虚拟形象都依赖闭源的 Cubism SDK 与专有 `.moc3` 运行时。这个仓库走了另一条路：**用纯 WebGL2 + 原生 JavaScript 从零实现一套等效的 2.5D 绑定与渲染管线**。模型数据只是一个开放的 `rig.json` 加一堆透明 PNG 分层图，产物是单文件 HTML，双击即开、无需构建、无需联网、无需授权。

仓库同时是一套**可复现的角色生产管线**：从一张 864×1152 的正面母版图出发，按契约拆层 → 自动切图与生成 `rig.json` → 打包成可交互 Studio → 导出多图层 PSD。换角色只需替换一份图层清单文档，不必改动引擎。

## 核心特性

**渲染与变形**

- 4×4 三次贝塞尔曲面 FFD：16 控制点网格上的 Bernstein 多项式求值（`B_i(u) * B_j(v)`），驱动脸颊鼓起、下颌张合、后发 S 形波动
- 1D 三次贝塞尔路径变形：沿 4 个控制点塑造上睫毛、眉毛、张口唇形
- 硬件 Stencil 遮罩：眼球（`ref=1/2`）、口腔（`ref=3`）、颈部投影（`ref=4`），虹膜/舌齿/颈影严格裁剪在容器轮廓内
- 统一 `Body → Neck → Head` 前向运动学，三层颈部平滑弯曲（0% → 45% → 100%），大角度侧头时头颈不脱节

**物理**

- 10 条独立 `MultiPendulumChain` 耦合阻尼摆链，子链继承父链角速度与角加速度
- 覆盖前发、侧发、后发、呆毛、恶魔角、眼球果冻 X/Y、睫毛抖动、裙摆、丝带
- `dt` 钳制在 `0.001–0.05` 保证低帧率下不炸开；附带随机间隔（2.2–5.0s）自动眨眼与正弦呼吸

**二次元渲染约定**

- 透眉：刘海上以 `alpha=0.68` 二次绘制眉毛，保证挑眉在发丝后依然可读
- 透眼：以 `alpha=0.28` 二次绘制上睫毛轮廓
- 刘海投影：`u_mode==3` 的染色叠加着色器，随头部姿态偏移并裁剪在脸型内

**交互 Studio**

| 模块 | 能力 |
| --- | --- |
| 角色选择 | Pink Demon ⇄ Silver Crown ⇄ Blue Rose Cafe 实时切换，双人模式同台 |
| 表情 | 开心 / 害羞 / 生气 / 疲惫 / 星芒惊喜，叠加 Idle 待机 |
| 姿态 | 手动姿态、双手欢呼、右手挥手、手臂挥动 |
| 舞台 | 粉色卧室 / 旷野 / 城市 / 海底世界 / 末日废土 五套背景 |
| 主题 | 暗夜默认 / 午夜深蓝 / 经典炭黑 |
| 服饰 | 领结、背部饰品、头部饰品独立开关 |
| 面捕 | 摄像头驱动头部姿态、眨眼、张嘴，含模拟演示模式 |
| 语音 | 本地权重或麦克风输入，驱动后台 Q 版小人对话 |
| 其他 | 快照导出、中英双语切换、参数面板（眨眼上下限、张嘴响应、切换频率） |

## 快速开始

**方式一：直接打开（零依赖）** —— 双击 `dist/blue_rose_rig_preview.html`、`dist/pink_demon_rig_preview.html` 或 `dist/silver_crown_rig_preview.html`。三个文件完全自包含（PNG 以 base64 内联，无外部请求，三个角色全部内嵌、可应用内切换），各约 9.8 MB，离线可用，也可直接拖进任意静态托管。

**方式二：一键启动器** —— Windows 运行 `start_web.bat`，macOS/Linux 运行 `./start_web.sh`。脚本会在 `127.0.0.1:8765` 起静态服务器并打开 `index.html` 角色选择页；若未安装 Python，`start_web.bat` 会自动降级为直接打开本地文件。

**方式三：手动起服务**

```bash
python -m http.server 8765 --bind 127.0.0.1
# 浏览器访问 http://127.0.0.1:8765/index.html
```

> 摄像头面捕需要安全上下文，请使用 `http://127.0.0.1` 或 `https://`，用 `file://` 直接开无法获得摄像头权限。

## 目录结构

```text
jiu_live2dstudio/
├── index.html                        # 三角色启动页（角色选择卡片）
├── start_web.bat / start_web.sh      # 一键本地服务器 + 打开浏览器
├── setup.iss                         # Inno Setup 6 打包脚本
├── README.md / LICENSE (MIT) / .gitignore
├── .github/workflows/
│   ├── build-windows-setup.yml       # 自动编译 dist/setup.exe 并上传产物
│   └── deploy.yml                    # 推送到 main 时部署 GitHub Pages
├── character0.md                     # Silver Crown 图层契约（45 槽位，2 个 † 禁镜像件）
├── character_pink_demon.md           # Pink Demon 图层契约（46 槽位）
├── character1.md                     # Blue Rose Cafe 图层契约（46 槽位，1 个 † 禁镜像件）
├── docs/
│   ├── character_physic.md           # 母版图 → 逐层生成 → 自动拆层 生产流程
│   └── webgl2-rig-physics-anime.md   # 引擎数学、遮罩、踩坑与修复记录
├── scripts/
│   ├── process_rig.py                # Pink Demon 切图 + rig.json 生成
│   ├── process_silver_crown_rig.py   # Silver Crown 切图 + rig.json 生成
│   ├── process_blue_rose_rig.py      # Blue Rose Cafe 切图 + rig.json 生成
│   ├── build_preview.py              # 内嵌引擎 + 资产打包成独立 HTML（--char all）
│   └── export_psd.py                 # 手写 PSD 结构，导出 46 图层
├── assets/
│   ├── model/                        # Pink Demon：rig.json + 46 部件 + 2 挥手臂（48 PNG）
│   ├── silver_crown_model/           # Silver Crown：rig.json + 45 部件 + 2 挥手臂（47 PNG）
│   ├── blue_rose_model/              # Blue Rose Cafe：rig.json + 46 部件 + 2 挥手臂（48 PNG）
│   ├── stage_bgs.json                # 5 套舞台背景（base64 内嵌）
│   └── chibi_sprites.json            # 2 套 Q 版小人精灵
└── dist/
    ├── pink_demon_rig_preview.html   # 9.8 MB 独立 Studio（内嵌全部 3 个角色）
    ├── silver_crown_rig_preview.html # 9.8 MB 独立 Studio
    ├── blue_rose_rig_preview.html    # 9.8 MB 独立 Studio
    └── pink_demon_rig.psd            # 7.9 MB / 864×1152 / 46 图层
```

## 技术架构

### 引擎在哪里

这是最容易误解的一点，先说清楚：

- **没有 `src/` 目录，也没有 `.ts` / `.js` 源文件被单独提交。**
- WebGL2 引擎（着色器、贝塞尔变形、物理、UI 逻辑）以模板字符串形式**内嵌在 `scripts/build_preview.py` 中**（f-string 模板起始于第 60 行，`<script>` 段落为第 613–2027 行）。
- `docs/webgl2-rig-physics-anime.md` 里引用的 `src/engine/bezierWarp.ts`、`src/engine/webglRenderer.ts`、`src/engine/physics.ts` 是**早期 TypeScript 工程的历史路径**，当前仓库已不再包含，请以 `build_preview.py` 内的实现为准。

要改渲染或物理行为，直接编辑 `build_preview.py` 的模板段，然后重新打包。

### 数据流

```text
母版图 (864×1152 透明 PNG)
   │  character*.md 定义槽位与 zIndex 契约
   ▼
process_rig.py / process_silver_crown_rig.py / process_blue_rose_rig.py
   │  切分 RGBA 部件 + 生成 rig.json（partCount / anchors / parts / waveArms）
   ▼
assets/model/parts/*.png  +  assets/model/rig.json
   │  build_preview.py 读取、base64 内联、注入引擎模板
   ▼
dist/*_preview.html（单文件，离线可跑）
   │
   ├─ export_psd.py → dist/pink_demon_rig.psd（46 图层）
   └─ setup.iss → dist/setup.exe（Windows 安装包）
```

### 坐标与锚点

画布固定 `864×1152`（3:4），`rig.json` 用三个锚点串起运动学链。下例为 Pink Demon 的数值，Silver Crown 的锚点略有下移（`460 → 470`、`266 → 275`、`242 → 250`）：

```json
"anchors": { "bodyPivot": [432, 460], "neckPivot": [432, 266], "headPivot": [432, 242] }
```

每个部件声明 `id` / `group` / `zIndex` / `meshCols` / `meshRows` / `bounds` / `pivot` / `src`，网格密度决定该部件的变形平滑度（如 `body_inner` 用 `16×36` 换取颈部 8–10 段纵向细分）。除 `parts` 数组外，`rig.json` 还有一个 `waveArms` 字段，挂载 `arm_L_wave` / `arm_R_wave` 两个挥手姿态变体，不占用 `zIndex` 槽位。

## 角色资产

| 角色 | 部件数 | 画布 | 特色件 | 禁镜像件（†） |
| --- | --- | --- | --- | --- |
| Pink Demon（暗夜女仆） | 46 | 864×1152 | `ahoge` 呆毛、`horn_L/R` 弯曲恶魔角、`neck_bow_bell` 银铃颈环 | 无（双侧对称） |
| Silver Crown（暗夜皇室） | 45 | 864×1152 | `crown` 皇家皇冠、`hair_rose_bow_L` 单侧白玫瑰、`neck_choker_pendant` 红宝石吊坠 | `hair_rose_bow_L`、`crown` |
| Blue Rose Cafe（蓝玫瑰猫耳女仆） | 46 | 864×1152 | `cat_ear_L/R` 猫耳、`cat_tail` 白色毛绒猫尾、`hair_bow_L/R` 双侧蝴蝶结、`neck_choker` 丝绒颈环 | `cat_tail` |

**`†` 契约**：标 `†` 的部件只存在于单侧或本身非对称，镜像生成时必须显式跳过；中轴单件（`back_bow`、`hair_bangs`、`face_base`、`nose`、`mouth_*` 等）同样不得复制成左右两份。未标 `†` 的 L/R 对必须同批生成，否则光照与线宽会出现肉眼可见的不一致。

## 构建管线

```bash
# 1) 切图 + 生成 rig.json（需要 numpy 与 Pillow）
python scripts/process_rig.py
python scripts/process_silver_crown_rig.py
python scripts/process_blue_rose_rig.py

# 2) 打包独立 HTML（仅标准库，无需第三方依赖）
python scripts/build_preview.py --char all
#    --char pink_demon | silver_crown | blue_rose | all

# 3) 导出多图层 PSD（需要 numpy 与 Pillow）
python scripts/export_psd.py
```

## 自定义角色

换角色**不需要改动引擎**，只要换掉图层清单：

1. 复制 `character_pink_demon.md` 为新角色文件，按 §2 的 10 条层带顺序重写 §6 部件表；
2. 由表推算 `N`（槽位数之和 = 最大 `zIndex` + 1），保证 `0..N-1` 连续、无空缺、无重复；
3. 单边件与非对称件标 `†`，中轴件注明禁止复制；
4. 把新清单喂给 `docs/character_physic.md` 的 §1 → §3 → §4 流程，逐带生成并拆层；
5. 跑 §5 三条校验（条目数 = `N`、`zIndex` 全覆盖、`parts/` 中不存在 `†` 件镜像副件），全过才算接入成功。

## Windows 安装包

```bash
# 本机已装 Inno Setup 6
iscc setup.iss
```

或直接推送到 `main`，`.github/workflows/build-windows-setup.yml` 会在 `windows-latest` 上自动编译并把 `dist/setup.exe` 作为 artifact 上传（`dist/setup.exe` 已被 `.gitignore` 排除，不入库）。

## 部署到 GitHub Pages

仓库自带 `deploy.yml`，但 Pages 需要手动启用一次：

1. 打开仓库 **Settings → Pages**；
2. **Source** 选择 **GitHub Actions**；
3. 重新运行（或推一次 `main` 触发）`Deploy Pink Demon Studio to GitHub Pages` 工作流。

启用后站点地址为 `https://<用户名>.github.io/jiu_live2dstudio/`。注意 `deploy.yml` 的 `path: '.'` 会发布整个仓库根目录，而 `index.html` 已在根目录，可直接作为入口。

## 已知限制

- **引擎无独立源文件**：逻辑内嵌在 `build_preview.py` 的模板字符串中，改动需重新运行打包脚本；`docs/` 中的 `src/engine/*.ts` 路径已失效。
- **切图脚本路径写死**：`process_rig.py`、`process_silver_crown_rig.py`、`process_blue_rose_rig.py`、`export_psd.py` 的输入输出指向 `artifacts/file_generation/ttl=63d/...`（Blue Rose 脚本用的是 `user_uploaded_files/ttl=63d/...`），在别处复用需先改这些常量。
- **产物偏大**：两个 Studio HTML 各约 9.8 MB，PSD 约 7.9 MB，均由 base64 内联与无损图层导致；克隆时请留意仓库体积。
- **PSD 为手写结构**：`export_psd.py` 用 `struct` 直接拼 PSD，兼容主流读取器，但不包含智能对象、图层组嵌套等高级特性。
- **面捕依赖浏览器权限**：需 `https://` 或 `127.0.0.1` 上下文，且首次使用需授权摄像头。

## 环境依赖

| 用途 | 依赖 |
| --- | --- |
| 运行 Studio | 现代浏览器（WebGL2 + Stencil 支持） |
| 打包 HTML | Python 3.8+，仅标准库 |
| 切图 / 导出 PSD | Python 3.8+、`numpy`、`Pillow` |
| 编译安装包 | Inno Setup 6（Windows） |

## 许可

[MIT](LICENSE) © 2026 Pink Demon Live2D Studio Contributors
