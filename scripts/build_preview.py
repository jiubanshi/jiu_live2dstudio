import base64
import json
import os

import argparse
parser = argparse.ArgumentParser()
parser.add_argument("--char", choices=["pink_demon", "silver_crown", "blue_rose", "all"], default="all")
args, _ = parser.parse_known_args()

CHAR_CONFIGS = {
    "pink_demon": {
        "model_dir": "assets/model",
        "out_html": "dist/pink_demon_rig_preview.html",
        "title": "Pink Demon — VTuber 2.5D Studio",
        "card_title": "Pink Demon — 暗夜女仆",
        "card_desc": "46 图层 · 独立呆毛 &amp; 恶魔角物理 · WebGL2 Stencil",
    },
    "silver_crown": {
        "model_dir": "assets/silver_crown_model",
        "out_html": "dist/silver_crown_rig_preview.html",
        "title": "Silver Crown — VTuber 2.5D Studio",
        "card_title": "Silver Crown — 暗夜皇室",
        "card_desc": "45 图层 · 皇家皇冠 &amp; 单侧玫瑰发饰 (†禁镜像) · WebGL2 Stencil",
    },
    "blue_rose": {
        "model_dir": "assets/blue_rose_model",
        "out_html": "dist/blue_rose_rig_preview.html",
        "title": "Blue Rose Cafe — VTuber 2.5D Studio",
        "card_title": "Blue Rose Cafe — 蓝玫瑰猫耳女仆",
        "card_desc": "46 图层 · 灵动猫耳 &amp; 猫尾物理 (†禁镜像) · WebGL2 Stencil",
    },
}

targets = list(CHAR_CONFIGS.keys()) if args.char == "all" else [args.char]
def load_rig_bundle(model_dir):
    with open(os.path.join(model_dir, "rig.json")) as f:
        r = json.load(f)
    for p in r["parts"]:
        png_path = os.path.join(model_dir, "parts", f"{p['id']}.png")
        with open(png_path, "rb") as pf:
            b64 = base64.b64encode(pf.read()).decode("ascii")
        p["dataUri"] = f"data:image/png;base64,{b64}"
    for wid, wmeta in r.get("waveArms", {}).items():
        png_path = os.path.join(model_dir, "parts", f"{wid}.png")
        with open(png_path, "rb") as pf:
            b64 = base64.b64encode(pf.read()).decode("ascii")
        wmeta["dataUri"] = f"data:image/png;base64,{b64}"
    return r

all_rigs = {
    "silver_crown": load_rig_bundle("assets/silver_crown_model"),
    "pink_demon": load_rig_bundle("assets/model"),
    "blue_rose": load_rig_bundle("assets/blue_rose_model"),
}
char_rigs_json_str = json.dumps(all_rigs, separators=(",", ":"))

for char_key in targets:
    cfg = CHAR_CONFIGS[char_key]
    MODEL_DIR = cfg["model_dir"]
    OUT_HTML = cfg["out_html"]
    os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
    default_char_key = char_key
    with open("assets/stage_bgs.json") as bf:
        stage_bgs_str = bf.read()
    with open("assets/chibi_sprites.json") as cf:
        chibi_sprites_str = cf.read()

    html = f"""<!DOCTYPE html>
    <html lang="zh-CN">
    <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{cfg['title']}</title>
    <style>
      :root {{
        --bg: #121016;
        --stage-bg: radial-gradient(circle at 42% 38%, #261c2a 0%, #121016 72%);
        --panel: rgba(24, 20, 30, 0.94);
        --topbar: rgba(18, 15, 24, 0.96);
        --border: rgba(224, 144, 158, 0.24);
        --pink: #e0909e;
        --pink-bright: #f5b8c4;
        --crimson: #d43d59;
        --text: #f4eef1;
        --muted: #a698a2;
        --card-bg: rgba(255, 255, 255, 0.04);
      }}
      body.theme-sakura {{
        --bg: #261822;
        --stage-bg: radial-gradient(circle at 42% 38%, #47283b 0%, #22141e 75%);
        --panel: rgba(46, 28, 40, 0.92);
        --topbar: rgba(38, 22, 33, 0.96);
        --border: rgba(255, 182, 203, 0.32);
        --pink: #ff9ebb;
        --pink-bright: #ffd0df;
        --crimson: #e85582;
        --text: #fff5f8;
        --muted: #d4b2c0;
      }}
      body.theme-midnight {{
        --bg: #0c1220;
        --stage-bg: radial-gradient(circle at 42% 38%, #182542 0%, #0b101d 75%);
        --panel: rgba(15, 22, 38, 0.94);
        --topbar: rgba(11, 17, 30, 0.96);
        --border: rgba(125, 175, 255, 0.24);
        --pink: #8ab4f8;
        --pink-bright: #c2d9ff;
        --crimson: #4f7df3;
        --text: #eef3ff;
        --muted: #93a5c6;
      }}
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      html, body {{
        width: 100%; height: 100%; overflow: hidden;
        background: var(--bg);
        color: var(--text);
        font-family: Inter, "PingFang SC", "Microsoft YaHei", -apple-system, sans-serif;
        font-size: 13px;
      }}
      .shell {{
        display: flex;
        flex-direction: column;
        width: 100%; height: 100%;
      }}
      /* Top Toolbar */
      .topbar {{
        height: 48px;
        min-height: 48px;
        background: var(--topbar);
        border-bottom: 1px solid var(--border);
        padding: 0 14px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        z-index: 20;
      }}
      .brand {{
        display: flex; align-items: center; gap: 9px; white-space: nowrap;
      }}
      .dot {{
        width: 8px; height: 8px; border-radius: 50%;
        background: #5eead4; box-shadow: 0 0 8px #5eead4;
      }}
      .brand-title {{ font-weight: 700; font-size: 13.5px; color: var(--pink-bright); }}
      .brand-sub {{ font-size: 11px; color: var(--muted); }}
      .top-actions {{
        display: flex; align-items: center; gap: 6px; overflow-x: auto;
      }}
      .top-btn {{
        background: var(--card-bg);
        border: 1px solid var(--border);
        color: var(--text);
        padding: 5px 10px;
        border-radius: 7px;
        cursor: pointer;
        font-size: 12px;
        font-weight: 500;
        white-space: nowrap;
        transition: all 0.15s;
      }}
      .top-btn:hover {{ border-color: var(--pink); background: rgba(224,144,158,0.14); }}
      .top-btn.active {{ background: var(--crimson); border-color: var(--crimson); color: #fff; }}

      /* Main Workspace: Left Stage + Right Menu */
      .workspace {{
        flex: 1;
        display: grid;
        grid-template-columns: 1fr 320px;
        min-height: 0;
        transition: grid-template-columns 0.2s ease;
      }}
      .workspace.menu-hidden {{
        grid-template-columns: 1fr 0px;
      }}
      @media (max-width: 820px) {{
        .workspace {{ grid-template-columns: 1fr; grid-template-rows: 1fr 320px; }}
        .workspace.menu-hidden {{ grid-template-rows: 1fr 0px; }}
      }}
      .stage-wrap {{
        position: relative;
        width: 100%; height: 100%;
        background: var(--stage-bg);
        overflow: hidden;
        display: flex; align-items: center; justify-content: center;
      }}
      .stage-wrap.stage-sakura {{
        background: radial-gradient(circle at 50% 42%, #4e293d 0%, #23131f 75%);
      }}
      .stage-wrap.stage-studio {{
        background: linear-gradient(180deg, #1b1d24 0%, #0f1014 100%);
      }}
      .stage-wrap.stage-chroma {{
        background: #00b140;
      }}
      canvas#glCanvas {{
        width: 100%; height: 100%;
        display: block; cursor: grab; touch-action: none;
      }}
      canvas#glCanvas:active {{ cursor: grabbing; }}

      .stage-hud {{
        position: absolute; top: 12px; left: 14px;
        display: flex; gap: 6px; align-items: center;
        pointer-events: none;
      }}
      .mode-pills {{
        pointer-events: auto;
        display: flex; gap: 3px;
        background: var(--panel);
        border: 1px solid var(--border);
        border-radius: 9px; padding: 3px;
      }}
      .pill {{
        border: none; background: transparent; color: var(--muted);
        padding: 4px 9px; border-radius: 6px; cursor: pointer;
        font-size: 11.5px; font-weight: 500; transition: all 0.15s;
      }}
      .pill.active {{ background: var(--crimson); color: #fff; }}

      .show-menu-fab {{
        position: absolute; top: 12px; right: 14px;
        display: none;
        background: var(--panel); border: 1px solid var(--border);
        color: var(--pink-bright); padding: 6px 12px; border-radius: 8px;
        cursor: pointer; font-size: 12px; font-weight: 600; z-index: 15;
      }}
      .workspace.menu-hidden .show-menu-fab {{ display: block; }}

      /* Right Menu */
      .panel {{
        background: var(--panel);
        border-left: 1px solid var(--border);
        padding: 13px;
        overflow-y: auto;
        display: flex;
        flex-direction: column;
        gap: 13px;
        min-width: 0;
      }}
      .workspace.menu-hidden .panel {{
        padding: 0; border-left: none; overflow: hidden;
      }}
      .card {{
        background: var(--card-bg);
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 10px;
        padding: 10px;
      }}
      .sec-title {{
        font-size: 11px; font-weight: 700;
        letter-spacing: 0.06em; color: var(--pink);
        margin-bottom: 8px;
        display: flex; justify-content: space-between; align-items: center;
      }}
      .expr-grid-5 {{
        display: grid; grid-template-columns: repeat(2, 1fr); gap: 6px;
      }}
      .expr-grid-5 .btn:last-child {{
        grid-column: span 2;
      }}
      .expr-grid {{
        display: grid; grid-template-columns: 1fr 1fr; gap: 6px;
      }}
      .btn {{
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        color: var(--text);
        padding: 7px 8px; border-radius: 8px;
        cursor: pointer; font-size: 12px; font-weight: 500;
        transition: all 0.15s; text-align: center;
      }}
      .btn:hover {{ border-color: var(--pink); background: rgba(224,144,158,0.12); }}
      .btn.active {{ background: rgba(212,61,89,0.32); border-color: var(--crimson); color: #fff; }}
      .toggle-row {{
        display: flex; justify-content: space-between; align-items: center;
        padding: 4px 0; font-size: 12px; color: var(--text);
      }}
      .toggle-row input {{ accent-color: var(--crimson); width: 15px; height: 15px; cursor: pointer; }}

      /* Voice & Face Capture */
      .file-label {{
        display: block; width: 100%; text-align: center;
        background: rgba(224,144,158,0.12); border: 1px dashed var(--border);
        color: var(--pink-bright); padding: 7px; border-radius: 8px;
        cursor: pointer; font-size: 11.5px; margin-bottom: 7px;
      }}
      .file-label:hover {{ background: rgba(224,144,158,0.2); }}
      .meter-bar {{
        height: 6px; width: 100%; background: rgba(255,255,255,0.08);
        border-radius: 4px; overflow: hidden; margin-top: 6px;
      }}
      .meter-fill {{
        height: 100%; width: 0%; background: linear-gradient(90deg, var(--pink), var(--crimson));
        transition: width 0.05s linear;
      }}
      .cam-preview {{
        width: 100%; height: 92px; border-radius: 8px;
        background: #0c0a10; border: 1px solid rgba(255,255,255,0.08);
        object-fit: cover; margin-top: 7px; display: none;
      }}
      .cam-preview.active {{ display: block; }}
      .status-mini {{
        font-size: 11px; color: var(--muted); margin-top: 5px;
        white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
      }}

      /* Modal & Toast */
      .modal-backdrop {{
        position: fixed; inset: 0; background: rgba(0,0,0,0.62);
        display: none; align-items: center; justify-content: center; z-index: 50;
      }}
      .modal-backdrop.open {{ display: flex; }}
      .modal {{
        width: 340px; max-width: 92vw;
        background: var(--panel); border: 1px solid var(--border);
        border-radius: 14px; padding: 16px;
        box-shadow: 0 20px 50px rgba(0,0,0,0.5);
      }}
      .modal-head {{
        display: flex; justify-content: space-between; align-items: center;
        margin-bottom: 12px; font-weight: 700; color: var(--pink-bright);
      }}
      .toast {{
        position: fixed; bottom: 18px; left: 50%; transform: translateX(-50%);
        background: var(--topbar); border: 1px solid var(--pink);
        color: var(--pink-bright); padding: 8px 16px; border-radius: 20px;
        font-size: 12px; z-index: 60; opacity: 0; pointer-events: none;
        transition: opacity 0.2s;
      }}
      .toast.show {{ opacity: 1; }}
    </style>
    </head>
    <body>
    <div class="shell">
      <!-- Top Bar -->
      <header class="topbar">
        <div class="brand">
          <div class="dot"></div>
          <div>
            <div class="brand-title" id="brandTitle">{cfg['card_title']}</div>
            <div class="brand-sub" id="statusText">WebGL2 Stencil + Physics3 · 46/46</div>
          </div>
        </div>
        <div class="top-actions">
          <button class="top-btn" id="btnCharSelect" data-i18n="charSelect">角色选择</button>
          <button class="top-btn" id="btnChibiStudio" data-i18n="chibiBtn">后台小人（施工中）</button>
          <button class="top-btn" id="btnSnapshot" data-i18n="snapshot">快照</button>
          <button class="top-btn" id="btnStage" data-i18n="stage">角色舞台</button>
          <button class="top-btn" id="btnDuo" data-i18n="duoMode">双人模式</button>
          <button class="top-btn" id="btnLang" data-i18n="langSwitch">切换语言</button>
          <button class="top-btn" id="btnTheme" data-i18n="themeSwitch">切换主题</button>
          <button class="top-btn" id="btnToggleMenu" title="隐藏菜单" aria-label="隐藏/显示菜单" style="display:inline-flex;align-items:center;justify-content:center;padding:5px 9px;">
            <svg id="iconEyeOpen" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
            <svg id="iconEyeClosed" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="display:none;"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"/><path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/><path d="M14.12 14.12a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/></svg>
          </button>
        </div>
      </header>

      <div class="workspace" id="workspace">
        <!-- Left: Character Stage -->
        <div class="stage-wrap" id="stageWrap">
          <canvas id="glCanvas"></canvas>
          <div class="stage-hud">
            <div class="mode-pills">
              <button class="pill active" id="modeTrack" data-i18n="modeTrack">鼠标追踪</button>
              <button class="pill" id="modeIdle" data-i18n="modeIdle">自动待机</button>
              <button class="pill" id="modeManual" data-i18n="modeManual">手动姿态</button>
            </div>
          </div>
          <!-- Floating Chibi Dock -->
          <div id="chibiDock" style="display:none;position:absolute;bottom:14px;left:14px;width:150px;background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:8px;z-index:30;text-align:center;box-shadow:0 8px 24px rgba(0,0,0,0.45);backdrop-filter:blur(8px);">
            <canvas id="chibiDockCanvas" width="132" height="132" style="width:132px;height:132px;display:block;margin:0 auto;"></canvas>
            <div id="chibiDockBubble" style="font-size:11px;color:var(--pink-bright);margin-top:4px;max-height:36px;overflow:hidden;">Ready</div>
          </div>
        </div>

        <!-- Right: Menu Bar -->
        <aside class="panel" id="rightPanel">
          <!-- 1. Top: 5 Expression Buttons -->
          <div class="card">
            <div class="sec-title"><span data-i18n="secExpr">表情切换</span></div>
            <div class="expr-grid-5">
              <button class="btn active" data-expr="happy" data-i18n="exprHappy">开心</button>
              <button class="btn" data-expr="shy" data-i18n="exprShy">害羞</button>
              <button class="btn" data-expr="angry" data-i18n="exprAngry">生气</button>
              <button class="btn" data-expr="tired" data-i18n="exprTired">疲惫</button>
              <button class="btn" data-expr="starry" data-i18n="exprStarry">星芒惊喜</button>
            </div>
          </div>

          <!-- 2. Preserved Interactive Features: Arm Wave & Outfit Modification -->
          <div class="card">
            <div class="sec-title"><span data-i18n="secWave">手臂挥动</span></div>
            <div class="expr-grid">
              <button class="btn" id="btnWaveR" data-i18n="waveR">右手挥手</button>
              <button class="btn" id="btnWaveBoth" data-i18n="waveBoth">双手欢呼</button>
            </div>
          </div>

          <div class="card">
            <div class="sec-title"><span data-i18n="secOutfit">服饰修改</span></div>
            <div class="expr-grid" style="margin-bottom:8px;">
              <button class="btn active" data-outfit="classic" data-i18n="outClassic">经典炭黑</button>
              <button class="btn" data-outfit="crimson" data-i18n="outCrimson">绯红天鹅绒</button>
              <button class="btn" data-outfit="navy" data-i18n="outNavy">午夜深蓝</button>
              <button class="btn" data-outfit="ivory" data-i18n="outIvory">象牙粉玫瑰</button>
            </div>
            <label class="toggle-row">
              <span data-i18n="togSkirt">裙摆</span>
              <input type="checkbox" id="chkSkirtFront" checked />
            </label>
            <label class="toggle-row">
              <span data-i18n="togNeckBow">显示领结</span>
              <input type="checkbox" id="chkNeckBow" checked />
            </label>
            <label class="toggle-row">
              <span data-i18n="togBackBow">显示背部饰品</span>
              <input type="checkbox" id="chkBackBow" checked />
            </label>
            <label class="toggle-row">
              <span data-i18n="togHorns">头部饰品</span>
              <input type="checkbox" id="chkHorns" checked />
            </label>
          </div>

          <!-- 3. Above Face Capture: Voice Function -->
          <div class="card">
            <div class="sec-title">
              <span data-i18n="secVoice">语音功能</span>
              <span style="font-size:10px;color:var(--muted);" id="voiceBadge">Ready</span>
            </div>
            <label class="file-label" for="voiceFileInput" data-i18n="uploadVoice">上传语音模型 / 音频 (.wav/.mp3/.onnx)</label>
            <input type="file" id="voiceFileInput" accept=".wav,.mp3,.ogg,.m4a,.onnx,.pth,.json" style="display:none;" />
            <div style="display:flex;gap:5px;margin-bottom:7px;">
              <input type="text" id="ttsInput" placeholder="输入文字转语音..." style="flex:1;min-width:0;background:rgba(255,255,255,0.06);border:1px solid var(--border);border-radius:7px;padding:6px 8px;color:var(--text);font-size:12px;" />
              <button class="btn" id="btnTtsSpeak" data-i18n="ttsSpeak" style="white-space:nowrap;">朗读</button>
            </div>
            <div class="expr-grid">
              <button class="btn" id="btnMicSync" data-i18n="micSync">麦克风口型</button>
              <button class="btn" id="btnVoiceDemo" data-i18n="voiceDemo">语音演示</button>
            </div>
            <div class="meter-bar"><div class="meter-fill" id="voiceMeter"></div></div>
            <div class="status-mini" id="voiceStatus" data-i18n="voiceHint">等待上传语音模型或开启麦克风</div>
          </div>

          <!-- 4. Bottom: Face Capture Function -->
          <div class="card">
            <div class="sec-title">
              <span data-i18n="secFaceCap">面捕功能</span>
              <span style="font-size:10px;color:var(--muted);" id="faceCapBadge">Idle</span>
            </div>
            <div class="expr-grid">
              <button class="btn" id="btnCamFace" data-i18n="startCam">开启摄像头面捕</button>
              <button class="btn" id="btnSimFace" data-i18n="simFace">模拟面捕演示</button>
            </div>
            <video id="camVideo" class="cam-preview" autoplay playsinline muted></video>
            <div class="status-mini" id="faceCapStatus" data-i18n="faceCapHint">支持实时头部姿态与眨眼张嘴捕捉</div>
          </div>
        </aside>
      </div>
    </div>

    <!-- Hidden Backend-Only Controls (Head & Body Pose, Face & Micro-Rig, Arm Swing, Anime Conventions & Debug) -->
    <div id="backendControls" style="display:none;" aria-hidden="true">
      <input type="range" id="slAngleX" min="-20" max="20" step="0.5" value="0" /><span id="valAngleX">0.0°</span>
      <input type="range" id="slAngleY" min="-15" max="15" step="0.5" value="0" /><span id="valAngleY">0.0°</span>
      <input type="range" id="slAngleZ" min="-12" max="12" step="0.5" value="0" /><span id="valAngleZ">0.0°</span>
      <input type="range" id="slBodyZ" min="-10" max="10" step="0.5" value="0" /><span id="valBodyZ">0.0°</span>
      <input type="range" id="slEyeOpen" min="0" max="1.1" step="0.02" value="1" /><span id="valEyeOpen">1.00</span>
      <input type="range" id="slEyeSmile" min="0" max="1" step="0.02" value="0" /><span id="valEyeSmile">0.00</span>
      <input type="range" id="slMouthOpen" min="0" max="1" step="0.02" value="0.36" /><span id="valMouthOpen">0.00</span>
      <input type="range" id="slMouthForm" min="-1" max="1" step="0.02" value="0.2" /><span id="valMouthForm">0.20</span>
      <input type="range" id="slCheek" min="0" max="1" step="0.02" value="0" /><span id="valCheek">0.00</span>
      <input type="range" id="slPhys" min="0" max="2.5" step="0.05" value="1.25" /><span id="valPhys">1.25</span>
      <input type="range" id="slArmR" min="-45" max="45" step="1" value="0" /><span id="valArmR">0.0°</span>
      <input type="range" id="slArmL" min="-45" max="45" step="1" value="0" /><span id="valArmL">0.0°</span>
      <input type="checkbox" id="chkTransBrows" checked />
      <input type="checkbox" id="chkTransLashes" checked />
      <input type="checkbox" id="chkBangShadow" checked />
      <input type="checkbox" id="chkStarry" />
      <input type="checkbox" id="chkAutoBlink" checked />
      <input type="checkbox" id="chkWireframe" />
      <button id="btnReset">Reset</button>
    </div>

    <!-- Character Selection Modal -->
    <div class="modal-backdrop" id="charModal">
      <div class="modal">
        <div class="modal-head">
          <span data-i18n="charSelectTitle">角色选择</span>
          <button class="top-btn" id="btnCloseModal">✕</button>
        </div>
        <div style="display:flex;flex-direction:column;gap:8px;">
          <button class="btn" data-char="silver_crown" style="text-align:left;padding:12px;">
            <div style="font-weight:700;color:var(--pink-bright);">Silver Crown</div>
            <div style="font-size:11px;color:var(--muted);margin-top:2px;">45 图层 · 暗夜皇室 · 皇冠 &amp; 单侧玫瑰发饰</div>
          </button>
          <button class="btn" data-char="pink_demon" style="text-align:left;padding:12px;">
            <div style="font-weight:700;color:var(--pink-bright);">Pink Demon</div>
            <div style="font-size:11px;color:var(--muted);margin-top:2px;">46 图层 · 暗夜女仆 · 呆毛 &amp; 恶魔角</div>
          </button>
          <button class="btn" data-char="blue_rose" style="text-align:left;padding:12px;">
            <div style="font-weight:700;color:var(--pink-bright);">Blue Rose Cafe</div>
            <div style="font-size:11px;color:var(--muted);margin-top:2px;">46 图层 · 蓝玫瑰猫耳女仆 · 猫耳 &amp; 猫尾物理</div>
          </button>
        </div>
      </div>
    </div>

    <!-- Stage Background Modal -->
    <div class="modal-backdrop" id="stageModal">
      <div class="modal" style="width:420px;max-width:94vw;">
        <div class="modal-head">
          <span data-i18n="stageModalTitle">角色舞台背景</span>
          <button class="top-btn" id="btnCloseStageModal">✕</button>
        </div>
        <div class="expr-grid" id="stageGrid" style="margin-bottom:10px;">
          <button class="btn active" data-stage="default" data-i18n="stDefault">暗夜默认</button>
          <button class="btn" data-stage="bedroom" data-i18n="stBedroom">粉色卧室</button>
          <button class="btn" data-stage="wilderness" data-i18n="stWilderness">旷野</button>
          <button class="btn" data-stage="city" data-i18n="stCity">城市</button>
          <button class="btn" data-stage="underwater" data-i18n="stUnderwater">海底世界</button>
          <button class="btn" data-stage="wasteland" data-i18n="stWasteland">末日废土</button>
          <button class="btn" data-stage="chroma" data-i18n="stChroma" style="grid-column:span 2;">绿幕抠像 (#00B140)</button>
        </div>
        <label class="file-label" for="bgFileInput" data-i18n="uploadBg">上传自定义背景图 (.png/.jpg/.webp)</label>
        <input type="file" id="bgFileInput" accept="image/*" style="display:none;" />
      </div>
    </div>

    <!-- 后台小人 (MTAG Talking Chibi Studio) Modal -->
    <div class="modal-backdrop" id="chibiModal">
      <div class="modal" style="width:680px;max-width:95vw;max-height:90vh;overflow-y:auto;">
        <div class="modal-head">
          <span data-i18n="chibiTitle">后台小人（施工中） — 说话小人生成器 (MTAG)</span>
          <button class="top-btn" id="btnCloseChibiModal">✕</button>
        </div>
        <div style="display:grid;grid-template-columns:250px 1fr;gap:12px;">
          <!-- Left: Chibi Preview + Chat -->
          <div style="display:flex;flex-direction:column;gap:8px;">
            <div class="card" style="text-align:center;padding:8px;">
              <canvas id="chibiCanvas" width="220" height="220" style="width:220px;height:220px;display:block;margin:0 auto;background:radial-gradient(circle,rgba(255,255,255,0.06),transparent);border-radius:10px;"></canvas>
              <div class="expr-grid" style="margin-top:6px;margin-bottom:6px;">
                <button class="btn active" data-chibi="pink">Pink Demon Q版</button>
                <button class="btn" data-chibi="silver">Silver Crown Q版</button>
              </div>
              <div class="expr-grid" style="margin-bottom:6px;">
                <button class="btn" id="btnToggleChibiDock" data-i18n="dockChibi" style="border-color:var(--pink);">启用后台小人（施工中）</button>
                <button class="btn" id="btnChibiBlink">眨眼</button>
              </div>

            </div>
            <div class="card">
              <div class="sec-title"><span data-i18n="chibiChatTitle">小人对话 (语音驱动)</span></div>
              <div id="chibiReplyBox" style="min-height:42px;max-height:74px;overflow-y:auto;font-size:11.5px;color:var(--pink-bright);background:rgba(0,0,0,0.22);padding:6px 8px;border-radius:7px;margin-bottom:6px;">点击发送即可让 Q版小人用语音模型对话~</div>
              <div style="display:flex;gap:5px;">
                <input type="text" id="chibiChatInput" placeholder="和小人对话..." style="flex:1;min-width:0;background:rgba(255,255,255,0.06);border:1px solid var(--border);border-radius:7px;padding:6px 8px;color:var(--text);font-size:12px;" />
                <button class="btn" id="btnChibiSend" data-i18n="chibiSend" style="white-space:nowrap;">发送</button>
              </div>
            </div>
          </div>

          <!-- Right: Model Config + MTAG Motion & Lip-Sync Params -->
          <div style="display:flex;flex-direction:column;gap:8px;max-height:460px;overflow-y:auto;padding-right:2px;">
            <div class="card">
              <div class="sec-title"><span data-i18n="chibiModelTitle">对话模型接口 (API / 本地模型)</span></div>
              <div class="expr-grid" style="margin-bottom:7px;">
                <button class="btn active" id="btnModelApi">API 接口</button>
                <button class="btn" id="btnModelLocal">本地模型</button>
              </div>
              <div id="apiConfigBox">
                <input type="text" id="apiEndpoint" placeholder="API URL (e.g. https://api.openai.com/v1/chat/completions)" style="width:100%;margin-bottom:5px;background:rgba(255,255,255,0.05);border:1px solid var(--border);border-radius:6px;padding:5px 7px;color:var(--text);font-size:11.5px;" />
                <div style="display:flex;gap:5px;">
                  <input type="password" id="apiKeyInput" placeholder="API Key (sk-...)" style="flex:1;background:rgba(255,255,255,0.05);border:1px solid var(--border);border-radius:6px;padding:5px 7px;color:var(--text);font-size:11.5px;" />
                  <input type="text" id="apiModelName" value="gpt-4o-mini" style="width:105px;background:rgba(255,255,255,0.05);border:1px solid var(--border);border-radius:6px;padding:5px 7px;color:var(--text);font-size:11.5px;" />
                </div>
              </div>
              <div id="localConfigBox" style="display:none;">
                <label class="file-label" for="localModelFile" style="margin-bottom:5px;">上传本地模型文件 (.gguf / .onnx / .bin / .json)</label>
                <input type="file" id="localModelFile" accept=".gguf,.onnx,.bin,.json,.safetensors" style="display:none;" />
                <input type="text" id="localEndpoint" placeholder="本地推理地址 (如 Ollama / vLLM, 留空则使用内置角色对话)" style="width:100%;background:rgba(255,255,255,0.05);border:1px solid var(--border);border-radius:6px;padding:5px 7px;color:var(--text);font-size:11.5px;" />
                <div class="status-mini" id="localModelStatus">未加载本地权重，支持随时上传</div>
              </div>
            </div>

            <div class="card">
              <div class="sec-title"><span>附加动效</span></div>
              <label class="toggle-row"><span>说话弹跳 (Squash &amp; Stretch)</span><input type="checkbox" id="mtagBounce" checked /></label>
              <div style="display:flex;gap:8px;font-size:11px;color:var(--muted);margin-bottom:5px;">
                <label style="flex:1;">强度 <input type="number" id="mtagBounceAmp" value="0.03" step="0.01" min="0" max="0.2" style="width:52px;background:rgba(255,255,255,0.06);border:1px solid var(--border);color:var(--text);border-radius:4px;padding:2px 4px;" /></label>
                <label style="flex:1;">频率(Hz) <input type="number" id="mtagBounceFreq" value="3" step="0.5" min="0.5" max="12" style="width:48px;background:rgba(255,255,255,0.06);border:1px solid var(--border);color:var(--text);border-radius:4px;padding:2px 4px;" /></label>
              </div>
              <label class="toggle-row"><span>说话摇摆 (Rotate)</span><input type="checkbox" id="mtagRotate" /></label>
              <div style="display:flex;gap:8px;font-size:11px;color:var(--muted);margin-bottom:5px;">
                <label style="flex:1;">轴点 <select id="mtagRotatePivot" style="background:#1c1824;color:var(--text);border:1px solid var(--border);border-radius:4px;"><option value="bottom">底部</option><option value="center">中心</option></select></label>
                <label style="flex:1;">强度 <input type="number" id="mtagRotateAmp" value="1" step="0.5" min="0" max="10" style="width:48px;background:rgba(255,255,255,0.06);border:1px solid var(--border);color:var(--text);border-radius:4px;padding:2px 4px;" /></label>
              </div>
              <label class="toggle-row"><span>说话放大 (Zoom)</span><input type="checkbox" id="mtagZoom" /></label>
              <div style="display:flex;gap:8px;font-size:11px;color:var(--muted);">
                <label style="flex:1;">比例 <input type="number" id="mtagZoomScale" value="1.05" step="0.01" min="1" max="1.3" style="width:52px;background:rgba(255,255,255,0.06);border:1px solid var(--border);color:var(--text);border-radius:4px;padding:2px 4px;" /></label>
                <label style="flex:1;">频率(Hz) <input type="number" id="mtagZoomFreq" value="3" step="0.5" min="0.5" max="10" style="width:48px;background:rgba(255,255,255,0.06);border:1px solid var(--border);color:var(--text);border-radius:4px;padding:2px 4px;" /></label>
              </div>
            </div>

            <div class="card">
              <div class="sec-title"><span>口型参数 &amp; 眨眼</span></div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;font-size:11px;color:var(--muted);">
                <label>振幅阈值 <input type="number" id="mtagThresh" value="0.025" step="0.005" style="width:54px;background:rgba(255,255,255,0.06);border:1px solid var(--border);color:var(--text);border-radius:4px;padding:2px 4px;" /></label>
                <label>切换频率(Hz) <input type="number" id="mtagAltFreq" value="4.5" step="0.5" style="width:48px;background:rgba(255,255,255,0.06);border:1px solid var(--border);color:var(--text);border-radius:4px;padding:2px 4px;" /></label>
                <label>张嘴响应(ms) <input type="number" id="mtagAttack" value="20" step="10" min="0" max="300" style="width:48px;background:rgba(255,255,255,0.06);border:1px solid var(--border);color:var(--text);border-radius:4px;padding:2px 4px;" /></label>
                <label>闭嘴保持(ms) <input type="number" id="mtagRelease" value="120" step="10" min="0" max="500" style="width:48px;background:rgba(255,255,255,0.06);border:1px solid var(--border);color:var(--text);border-radius:4px;padding:2px 4px;" /></label>
                <label>眨眼下限(s) <input type="number" id="mtagBlinkMin" value="2" step="0.5" style="width:48px;background:rgba(255,255,255,0.06);border:1px solid var(--border);color:var(--text);border-radius:4px;padding:2px 4px;" /></label>
                <label>眨眼上限(s) <input type="number" id="mtagBlinkMax" value="5" step="0.5" style="width:48px;background:rgba(255,255,255,0.06);border:1px solid var(--border);color:var(--text);border-radius:4px;padding:2px 4px;" /></label>
              </div>
              <label class="toggle-row" style="margin-top:4px;"><span>交替变化 (张嘴/闭嘴循环)</span><input type="checkbox" id="mtagAlternate" checked /></label>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="toast" id="toast"></div>

    <script>
    const CHAR_RIGS = {char_rigs_json_str};
    let currentCharId = '{default_char_key}';
    let RIG_DATA = CHAR_RIGS[currentCharId];
    const STAGE_BGS = {stage_bgs_str};
    const CHIBI_SPRITES = {chibi_sprites_str};

    // --- i18n Dictionary ---
    const I18N = {{
      zh: {{
        charSelect: '角色选择', snapshot: '快照', stage: '角色舞台', duoMode: '双人模式',
        langSwitch: '切换语言', hideMenu: '隐藏菜单', showMenu: '显示菜单', themeSwitch: '切换主题', chibiBtn: '后台小人（施工中）', chibiTitle: '后台小人（施工中） — 说话小人生成器 (MTAG)', dockChibi: '启用后台小人（施工中）', chibiChatTitle: '小人对话 (语音驱动)', chibiSend: '发送', chibiModelTitle: '对话模型接口 (API / 本地模型)',
        modeTrack: '鼠标追踪', modeIdle: '自动待机', modeManual: '手动姿态',
        secExpr: '表情切换', exprHappy: '开心', exprShy: '害羞', exprAngry: '生气', exprTired: '疲惫', exprStarry: '星芒惊喜',
        secWave: '手臂挥动', waveR: '右手挥手', waveBoth: '双手欢呼',
        secOutfit: '服饰修改', outClassic: '经典炭黑', outCrimson: '绯红天鹅绒', outNavy: '午夜深蓝', outIvory: '象牙粉玫瑰',
        togSkirt: '裙摆', togNeckBow: '显示领结', togBackBow: '显示背部饰品', togHorns: '头部饰品',
        secVoice: '语音功能', uploadVoice: '上传语音模型 / 音频 (.wav/.mp3/.onnx)', micSync: '麦克风口型', voiceDemo: '语音演示',
        voiceHint: '等待上传语音模型或开启麦克风',
        secFaceCap: '面捕功能', startCam: '开启摄像头面捕', simFace: '模拟面捕演示',
        faceCapHint: '支持实时头部姿态与眨眼张嘴捕捉',
        charSelectTitle: '角色选择 & 双人搭档', mainCharLabel: '当前主角色', duoPartnerLabel: '双人模式搭档选择', toggleDuoNow: '开启 / 关闭双人同台',
        stageModalTitle: '角色舞台背景', stDefault: '暗夜默认', stBedroom: '粉色卧室', stWilderness: '旷野', stCity: '城市', stUnderwater: '海底世界', stWasteland: '末日废土', stChroma: '绿幕抠像 (#00B140)', uploadBg: '上传自定义背景图 (.png/.jpg/.webp)', ttsSpeak: '朗读',
      }},
      en: {{
        charSelect: 'Character', snapshot: 'Snapshot', stage: 'Stage', duoMode: 'Duo Mode',
        langSwitch: 'Language', hideMenu: 'Hide Menu', showMenu: 'Show Menu', themeSwitch: 'Theme', chibiBtn: 'Chibi Bot', chibiTitle: 'Background Chibi — Talking Avatar (MTAG)', dockChibi: 'Enable Chibi', chibiChatTitle: 'Chibi Chat (Voice)', chibiSend: 'Send', chibiModelTitle: 'Dialogue Model (API / Local)',
        modeTrack: 'Mouse Track', modeIdle: 'Auto Idle', modeManual: 'Manual',
        secExpr: 'Expressions', exprHappy: 'Happy', exprShy: 'Shy', exprAngry: 'Angry', exprTired: 'Tired', exprStarry: 'Starry Surprise',
        secWave: 'Arm Waving', waveR: 'Wave Right', waveBoth: 'Cheer Both',
        secOutfit: 'Outfit Modification', outClassic: 'Classic Charcoal', outCrimson: 'Crimson Velvet', outNavy: 'Midnight Navy', outIvory: 'Ivory Rose',
        togSkirt: 'Show Front Skirt', togNeckBow: 'Show Neck Bell', togBackBow: 'Show Back Bow', togHorns: 'Show Demon Horns',
        secVoice: 'Voice & Lip-Sync', uploadVoice: 'Upload Voice Model / Audio (.wav/.mp3/.onnx)', micSync: 'Mic Lip-Sync', voiceDemo: 'Voice Demo',
        voiceHint: 'Upload a voice model or enable mic',
        secFaceCap: 'Face Capture', startCam: 'Start Camera', simFace: 'Sim Face-Cap',
        faceCapHint: 'Real-time head pose, blink & mouth tracking',
        charSelectTitle: 'Character & Duo Partner', mainCharLabel: 'Primary Character', duoPartnerLabel: 'Duo Mode Partner', toggleDuoNow: 'Toggle Duo Mode',
        stageModalTitle: 'Stage Background', stDefault: 'Night Default', stBedroom: 'Pink Bedroom', stWilderness: 'Wilderness', stCity: 'City', stUnderwater: 'Underwater', stWasteland: 'Wasteland', stChroma: 'Chroma Green', uploadBg: 'Upload Custom Background (.png/.jpg)', ttsSpeak: 'Speak',
      }}
    }};

    function applyLang(lang) {{
      state.lang = lang;
      const dict = I18N[lang];
      document.querySelectorAll('[data-i18n]').forEach(el => {{
        const k = el.getAttribute('data-i18n');
        if (dict[k]) el.textContent = dict[k];
      }});
    }}

    function showToast(msg) {{
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.classList.add('show');
      clearTimeout(showToast._tid);
      showToast._tid = setTimeout(() => t.classList.remove('show'), 2200);
    }}

    // --- 1. Core Math ---
    function bernstein3(t, i) {{
      const u = 1 - t;
      if (i === 0) return u * u * u;
      if (i === 1) return 3 * u * u * t;
      if (i === 2) return 3 * u * t * t;
      return t * t * t;
    }}

    function evalBezierSurface(u, v, cp) {{
      let dx = 0, dy = 0;
      for (let j = 0; j < 4; j++) {{
        const bj = bernstein3(v, j);
        for (let i = 0; i < 4; i++) {{
          const w = bernstein3(u, i) * bj;
          const idx = j * 4 + i;
          dx += cp[idx][0] * w;
          dy += cp[idx][1] * w;
        }}
      }}
      return [dx, dy];
    }}

    function evalBezier1D(t, p0, p1, p2, p3) {{
      return bernstein3(t, 0)*p0 + bernstein3(t, 1)*p1 + bernstein3(t, 2)*p2 + bernstein3(t, 3)*p3;
    }}

    class MultiPendulumChain {{
      constructor(links) {{
        this.links = links.map(l => ({{
          length: l.length ?? 1.0,
          reaction: l.reaction ?? 1.0,
          damping: l.damping ?? 4.2,
          stiffness: l.stiffness ?? 45.0,
          scale: l.scale ?? 1.0,
          angle: 0,
          vel: 0,
        }}));
      }}
      step(dt, driveAcc) {{
        let parentAcc = driveAcc;
        for (let i = 0; i < this.links.length; i++) {{
          const L = this.links[i];
          const force = -L.stiffness * L.angle - L.damping * L.vel + parentAcc * L.reaction;
          L.vel += (force / Math.max(0.25, L.length)) * dt;
          L.angle += L.vel * dt;
          L.angle = Math.max(-0.65, Math.min(0.65, L.angle));
          parentAcc = parentAcc * 0.65 + L.vel * 1.6;
        }}
      }}
      get offset() {{
        let sum = 0;
        for (const L of this.links) sum += L.angle * L.scale;
        return sum;
      }}
      linkOffset(idx) {{
        const L = this.links[Math.min(idx, this.links.length - 1)];
        return L.angle * L.scale;
      }}
    }}

    // --- 2. Physics3 Engine ---
    const physics = {{
      hairFront: new MultiPendulumChain([
        {{ length: 0.75, reaction: 1.5, damping: 2.5, stiffness: 42, scale: 18 }},
        {{ length: 0.95, reaction: 1.75, damping: 2.3, stiffness: 34, scale: 26 }},
        {{ length: 1.15, reaction: 2.0, damping: 2.1, stiffness: 28, scale: 32 }},
      ]),
      hairSideR: new MultiPendulumChain([
        {{ length: 0.95, reaction: 1.35, damping: 3.2, stiffness: 42, scale: 17 }},
        {{ length: 1.15, reaction: 1.55, damping: 2.9, stiffness: 34, scale: 24 }},
        {{ length: 1.35, reaction: 1.75, damping: 2.7, stiffness: 27, scale: 30 }},
      ]),
      hairSideL: new MultiPendulumChain([
        {{ length: 0.98, reaction: 1.32, damping: 3.3, stiffness: 40, scale: 17 }},
        {{ length: 1.18, reaction: 1.52, damping: 3.0, stiffness: 32, scale: 24 }},
        {{ length: 1.38, reaction: 1.72, damping: 2.8, stiffness: 26, scale: 30 }},
      ]),
      catTail: new MultiPendulumChain([
        {{ length: 0.90, reaction: 1.30, damping: 3.0, stiffness: 32, scale: 16 }},
        {{ length: 1.25, reaction: 1.65, damping: 2.6, stiffness: 22, scale: 24 }},
      ]),
      hairBack: new MultiPendulumChain([
        {{ length: 1.05, reaction: 1.25, damping: 3.2, stiffness: 36, scale: 18 }},
        {{ length: 1.25, reaction: 1.45, damping: 2.9, stiffness: 28, scale: 28 }},
        {{ length: 1.45, reaction: 1.65, damping: 2.7, stiffness: 22, scale: 36 }},
      ]),
      ahoge: new MultiPendulumChain([
        {{ length: 0.65, reaction: 2.0, damping: 2.5, stiffness: 52, scale: 28 }},
        {{ length: 0.85, reaction: 2.35, damping: 2.3, stiffness: 42, scale: 34 }},
      ]),
      hornEar: new MultiPendulumChain([{{ length: 0.8, reaction: 0.85, damping: 5.5, stiffness: 88, scale: 8 }}]),
      eyeJellyX: new MultiPendulumChain([{{ length: 0.6, reaction: 1.3, damping: 4.8, stiffness: 95, scale: 3.5 }}]),
      eyeJellyY: new MultiPendulumChain([{{ length: 0.6, reaction: 1.3, damping: 4.8, stiffness: 95, scale: 3.0 }}]),
      lashWiggle: new MultiPendulumChain([{{ length: 0.5, reaction: 1.2, damping: 5.2, stiffness: 120, scale: 3.2 }}]),
      skirt: new MultiPendulumChain([{{ length: 1.45, reaction: 1.1, damping: 3.8, stiffness: 32, scale: 16 }}]),
      ribbon: new MultiPendulumChain([
        {{ length: 0.9, reaction: 1.2, damping: 3.1, stiffness: 40, scale: 13 }},
        {{ length: 1.15, reaction: 1.35, damping: 3.1, stiffness: 32, scale: 16 }},
      ]),
      armR: new MultiPendulumChain([{{ length: 1.0, reaction: 1.15, damping: 4.4, stiffness: 50, scale: 14 }}]),
      armL: new MultiPendulumChain([{{ length: 1.0, reaction: 1.15, damping: 4.4, stiffness: 50, scale: 14 }}]),
    }};

    // --- 3. State ---
    const state = {{
      lang: 'zh',
      themeIdx: 0,
      stageIdx: 0,
      duoMode: false, duoPartner: 'silver', stageId: 'default', customBgUrl: null, ttsActive: false,
      mode: 'track',
      expr: 'happy',
      AngleX: 0, AngleY: 0, AngleZ: 0, BodyAngleZ: 0,
      GazeX: 0, GazeY: 0,
      EyeOpen: 1, EyeSmile: 0.2,
      MouthOpen: 0.36, MouthForm: 0.65,
      CheekPuff: 0, StarryEyes: 0,
      PhysStrength: 1.25,
      transBrows: true, transLashes: true, bangShadow: true,
      autoBlink: true, wireframe: false,
      waveMode: 'none',
      ArmR: 0, ArmL: 0,
      outfit: 'classic',
      showSkirtFront: true, showNeckBow: true, showBackBow: true, showHorns: true,
      targetX: 0, targetY: 0,
      zoom: 1.0, panX: 0, panY: 0,
      prevAngleX: 0, prevAngleY: 0, prevGazeX: 0, prevGazeY: 0,
      blinkTimer: 2.8, blinkPhase: 0,
      voiceDemoActive: false,
      micActive: false,
      simFaceActive: false,
      camFaceActive: false,
      voiceMouthOverride: 0,
    }};

    const EXPR_PRESETS = {{
      happy:  {{ EyeOpen: 1.0,  EyeSmile: 0.35, MouthOpen: 0.36, MouthForm: 0.65, CheekPuff: 0.06, StarryEyes: 0 }},
      shy:    {{ EyeOpen: 0.82, EyeSmile: 0.45, MouthOpen: 0.05, MouthForm: 0.35, CheekPuff: 0.72, StarryEyes: 0 }},
      angry:  {{ EyeOpen: 0.78, EyeSmile: 0.0,  MouthOpen: 0.25, MouthForm: -0.75, CheekPuff: 0.15, StarryEyes: 0 }},
      tired:  {{ EyeOpen: 0.38, EyeSmile: 0.08, MouthOpen: 0.15, MouthForm: -0.45, CheekPuff: 0.1,  StarryEyes: 0 }},
      starry: {{ EyeOpen: 1.08, EyeSmile: 0.75, MouthOpen: 0.85, MouthForm: 0.9,  CheekPuff: 0.25, StarryEyes: 1 }},
    }};

    // --- 4. WebGL2 Renderer ---
    const canvas = document.getElementById('glCanvas');
    const gl = canvas.getContext('webgl2', {{
      alpha: true, antialias: true, stencil: true, premultipliedAlpha: true, preserveDrawingBuffer: true
    }});

    const VS_SRC = `#version 300 es
    in vec2 a_pos;
    in vec2 a_uv;
    uniform vec2 u_res;
    uniform vec2 u_canvasSize;
    uniform float u_zoom;
    uniform vec2 u_pan;
    out vec2 v_uv;
    void main() {{
      v_uv = a_uv;
      float aspectCanvas = u_res.x / u_res.y;
      float aspectModel = u_canvasSize.x / u_canvasSize.y;
      float scale = (aspectCanvas > aspectModel)
        ? (u_res.y * 0.94 / u_canvasSize.y)
        : (u_res.x * 0.94 / u_canvasSize.x);
      scale *= u_zoom;
      vec2 centered = (a_pos - u_canvasSize * 0.5) * scale + u_pan;
      vec2 clip = vec2(centered.x / (u_res.x * 0.5), -centered.y / (u_res.y * 0.5));
      gl_Position = vec4(clip, 0.0, 1.0);
    }}`;

    const FS_SRC = `#version 300 es
    precision mediump float;
    in vec2 v_uv;
    uniform sampler2D u_tex;
    uniform float u_alpha;
    uniform int u_mode;
    uniform vec3 u_tint;
    out vec4 outColor;
    void main() {{
      vec4 c = texture(u_tex, v_uv);
      if (u_mode == 1) {{
        if (c.a < 0.08) discard;
        outColor = vec4(0.0);
        return;
      }}
      if (u_mode == 3) {{
        float a = c.a * u_alpha;
        outColor = vec4(u_tint * a, a);
        return;
      }}
      if (u_mode == 2) {{
        float a = c.a * u_alpha;
        vec3 tinted = mix(c.rgb, c.rgb * u_tint * 1.45, 0.72);
        outColor = vec4(clamp(tinted, 0.0, 1.0) * a, a);
        return;
      }}
      float a = c.a * u_alpha;
      outColor = vec4(c.rgb * a, a);
    }}`;

    function compileShader(type, src) {{
      const s = gl.createShader(type);
      gl.shaderSource(s, src);
      gl.compileShader(s);
      return s;
    }}

    const prog = gl.createProgram();
    gl.attachShader(prog, compileShader(gl.VERTEX_SHADER, VS_SRC));
    gl.attachShader(prog, compileShader(gl.FRAGMENT_SHADER, FS_SRC));
    gl.linkProgram(prog);
    gl.useProgram(prog);

    const loc = {{
      a_pos: gl.getAttribLocation(prog, 'a_pos'),
      a_uv: gl.getAttribLocation(prog, 'a_uv'),
      u_res: gl.getUniformLocation(prog, 'u_res'),
      u_canvasSize: gl.getUniformLocation(prog, 'u_canvasSize'),
      u_zoom: gl.getUniformLocation(prog, 'u_zoom'),
      u_pan: gl.getUniformLocation(prog, 'u_pan'),
      u_tex: gl.getUniformLocation(prog, 'u_tex'),
      u_alpha: gl.getUniformLocation(prog, 'u_alpha'),
      u_mode: gl.getUniformLocation(prog, 'u_mode'),
      u_tint: gl.getUniformLocation(prog, 'u_tint'),
    }};

    let partMap = {{}};
    let partList = [];
    let gpuParts = [];
    let waveTextures = {{}};
    const rigGpuCache = {{}};

    function initPartGPU(p) {{
      const cols = p.meshCols, rows = p.meshRows;
      const vCount = (cols + 1) * (rows + 1);
      const posArr = new Float32Array(vCount * 2);
      const uvArr = new Float32Array(vCount * 2);
      const idx = [];
      for (let r = 0; r <= rows; r++) {{
        const v = r / rows;
        for (let c = 0; c <= cols; c++) {{
          const u = c / cols;
          const i = (r * (cols + 1) + c) * 2;
          uvArr[i] = u; uvArr[i + 1] = v;
          posArr[i] = p.bounds.x + u * p.bounds.w;
          posArr[i + 1] = p.bounds.y + v * p.bounds.h;
        }}
      }}
      for (let r = 0; r < rows; r++) {{
        for (let c = 0; c < cols; c++) {{
          const i0 = r * (cols + 1) + c, i1 = i0 + 1, i2 = i0 + cols + 1, i3 = i2 + 1;
          idx.push(i0, i1, i2, i1, i3, i2);
        }}
      }}
      const posBuf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, posBuf);
      gl.bufferData(gl.ARRAY_BUFFER, posArr, gl.DYNAMIC_DRAW);
      const uvBuf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, uvBuf);
      gl.bufferData(gl.ARRAY_BUFFER, uvArr, gl.STATIC_DRAW);
      const idxBuf = gl.createBuffer();
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, idxBuf);
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(idx), gl.STATIC_DRAW);
      const tex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      const img = new Image();
      img.onload = () => {{
        gl.bindTexture(gl.TEXTURE_2D, tex);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
      }};
      img.src = p.dataUri;
      return {{ ...p, posArr, posBuf, uvBuf, idxBuf, idxCount: idx.length, tex }};
    }}

    let ANCHOR_BODY = RIG_DATA.anchors.bodyPivot;
    let ANCHOR_NECK = RIG_DATA.anchors.neckPivot;
    let ANCHOR_HEAD = RIG_DATA.anchors.headPivot;

    function buildGpuCacheFor(cid) {{
      if (rigGpuCache[cid]) return rigGpuCache[cid];
      const rd = CHAR_RIGS[cid];
      const pList = [...rd.parts].sort((a, b) => a.zIndex - b.zIndex);
      const pMap = {{}};
      const gParts = pList.map(p => {{
        const gp = initPartGPU(p);
        pMap[p.id] = gp;
        return gp;
      }});
      const wTex = {{}};
      if (rd.waveArms) {{
        for (const [wid, wm] of Object.entries(rd.waveArms)) {{
          const wtex = gl.createTexture();
          gl.bindTexture(gl.TEXTURE_2D, wtex);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
          const wimg = new Image();
          wimg.onload = () => {{
            gl.bindTexture(gl.TEXTURE_2D, wtex);
            gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, wimg);
          }};
          wimg.src = wm.dataUri;
          wTex[wid] = {{ tex: wtex, bounds: wm.bounds }};
        }}
      }}
      rigGpuCache[cid] = {{ rd, pList, pMap, gParts, wTex }};
      return rigGpuCache[cid];
    }}

    function switchCharacter(cid) {{
      if (!CHAR_RIGS[cid]) return;
      currentCharId = cid;
      const c = buildGpuCacheFor(cid);
      RIG_DATA = c.rd;
      partList = c.pList;
      partMap = c.pMap;
      gpuParts = c.gParts;
      waveTextures = c.wTex;
      ANCHOR_BODY = RIG_DATA.anchors.bodyPivot;
      ANCHOR_NECK = RIG_DATA.anchors.neckPivot;
      ANCHOR_HEAD = RIG_DATA.anchors.headPivot;
      document.querySelectorAll('[data-char]').forEach(b => {{
        b.classList.toggle('active', b.getAttribute('data-char') === cid);
      }});
      const CHAR_TITLES = {{
        silver_crown: ['Silver Crown — VTuber 2.5D Studio', 'Silver Crown — 暗夜皇室'],
        pink_demon: ['Pink Demon — VTuber 2.5D Studio', 'Pink Demon — 暗夜女仆'],
        blue_rose: ['Blue Rose Cafe — VTuber 2.5D Studio', 'Blue Rose Cafe — 蓝玫瑰猫耳女仆'],
      }};
      const [docTitle, cardTitle] = CHAR_TITLES[cid] || CHAR_TITLES.pink_demon;
      document.title = docTitle;
      const bt = document.getElementById('brandTitle');
      if (bt) bt.textContent = cardTitle;
    }}
    switchCharacter(currentCharId);

    // --- 5. Unified Body -> Neck -> Head FK ---

    function evalBodyPoint(x, y, breath) {{
      const radZ = (state.BodyAngleZ * Math.PI) / 180;
      const dy = y - ANCHOR_BODY[1], dx = x - ANCHOR_BODY[0];
      const upperWeight = y < ANCHOR_BODY[1] ? Math.min(1, (ANCHOR_BODY[1] - y) / 180) : 0;
      const ang = radZ * upperWeight;
      const ca = Math.cos(ang), sa = Math.sin(ang);
      const rx = ANCHOR_BODY[0] + dx * ca - dy * sa;
      const ry = ANCHOR_BODY[1] + dx * sa + dy * ca;
      const chestW = (y > 250 && y < 430) ? Math.sin(Math.max(0, Math.min(1, (430 - y) / 180)) * Math.PI) : 0;
      return [rx, ry - breath * 2.2 * chestW];
    }}

    function applyNeckDeform(pt) {{
      const [x, y] = pt;
      const t = Math.max(0, Math.min(1, (ANCHOR_NECK[1] - y) / Math.max(1, ANCHOR_NECK[1] - ANCHOR_HEAD[1])));
      const blend = Math.min(1, t < 0.5 ? (t * 0.9) : (0.45 + (t - 0.5) * 1.1));
      const yawRad = (state.AngleX * Math.PI) / 180;
      const pitchRad = (state.AngleY * Math.PI) / 180;
      const rollRad = (state.AngleZ * Math.PI) / 180 * blend;
      const ox = x - ANCHOR_NECK[0], oy = y - ANCHOR_NECK[1];
      const ca = Math.cos(rollRad), sa = Math.sin(rollRad);
      return [
        ANCHOR_NECK[0] + ox * ca - oy * sa + Math.sin(yawRad) * 14 * blend,
        ANCHOR_NECK[1] + ox * sa + oy * ca - Math.sin(pitchRad) * 9 * blend,
      ];
    }}

    function applyHeadTransform(x, y, liveHeadPivot, parallaxX = 1.0, parallaxY = parallaxX) {{
      const yawRad = (state.AngleX * Math.PI) / 180;
      const pitchRad = (state.AngleY * Math.PI) / 180;
      const rollRad = (state.AngleZ * Math.PI) / 180;
      let dx = x - ANCHOR_HEAD[0], dy = y - ANCHOR_HEAD[1];
      dx = dx * (0.92 + 0.08 * Math.cos(yawRad * 0.65)) + Math.sin(yawRad) * 18 * parallaxX;
      dy = dy * (0.95 + 0.05 * Math.cos(pitchRad)) - Math.sin(pitchRad) * 15 * parallaxY;
      const ca = Math.cos(rollRad), sa = Math.sin(rollRad);
      return [liveHeadPivot[0] + dx * ca - dy * sa, liveHeadPivot[1] + dx * sa + dy * ca];
    }}

    function deformAllParts(t, dt) {{
      const breath = Math.sin(t * 2.1);
      const ps = state.PhysStrength;

      const accX = (state.AngleX - state.prevAngleX) / dt * 0.08;
      const accY = (state.AngleY - state.prevAngleY) / dt * 0.08;
      const gAccX = (state.GazeX - state.prevGazeX) / dt * 0.15;
      const gAccY = (state.GazeY - state.prevGazeY) / dt * 0.15;
      state.prevAngleX = state.AngleX; state.prevAngleY = state.AngleY;
      state.prevGazeX = state.GazeX; state.prevGazeY = state.GazeY;

      const wind = Math.sin(t * 1.7) * 0.55 + Math.sin(t * 3.1 + 0.8) * 0.28;
      const waveEnergy = state.waveMode !== 'none' ? Math.sin(t * 5.1) * 0.45 : 0;
      const bodyDrive = -state.BodyAngleZ * 0.55 - accX * 0.55 + wind + waveEnergy * 0.5;

      physics.hairFront.step(dt, -state.AngleZ * 0.90 - accX * 1.25 - accY * 0.40 + wind * 1.10 + waveEnergy * 0.55);
      physics.hairSideR.step(dt, -state.AngleZ * 0.85 - accX * 1.05 + wind * 1.00 + waveEnergy * 0.35);
      physics.hairSideL.step(dt, -state.AngleZ * 0.85 - accX * 1.05 + wind * 0.92 - waveEnergy * 0.30);
      physics.hairBack.step(dt, bodyDrive * 1.15 - accX * 0.65 + wind * 0.85);
      physics.catTail.step(dt, bodyDrive * 1.10 + Math.sin(t * 1.8) * 0.35);
      physics.ahoge.step(dt, -state.AngleZ * 1.05 - accX * 1.45 - accY * 0.75 + wind * 2.2 + waveEnergy * 0.9);
      physics.hornEar.step(dt, -accX * 0.35);
      physics.eyeJellyX.step(dt, gAccX + accX * 0.35);
      physics.eyeJellyY.step(dt, gAccY + accY * 0.35);
      physics.lashWiggle.step(dt, (1 - state.EyeOpen) * 1.8);
      physics.skirt.step(dt, bodyDrive * 1.2);
      physics.ribbon.step(dt, bodyDrive * 1.1 - accX * 0.5);
      physics.armR.step(dt, -state.ArmR * 0.12 + bodyDrive * 0.8);
      physics.armL.step(dt, state.ArmL * 0.12 + bodyDrive * 0.8);

      const liveHeadPivot = applyNeckDeform(evalBodyPoint(ANCHOR_HEAD[0], ANCHOR_HEAD[1], breath));
      const cpCheek = Array.from({{ length: 16 }}, (_, idx) => {{
        const i = idx % 4, j = Math.floor(idx / 4);
        const bulge = (j === 2 && (i === 0 || i === 3)) ? (i === 0 ? -1 : 1) * state.CheekPuff * 4.5 : 0;
        return [bulge, (j === 2 && (i === 1 || i === 2)) ? state.CheekPuff * 1.4 : 0];
      }});

      for (const p of gpuParts) {{
        const cols = p.meshCols, rows = p.meshRows;
        const arr = p.posArr;
        for (let r = 0; r <= rows; r++) {{
          const v = r / rows;
          for (let c = 0; c <= cols; c++) {{
            const u = c / cols;
            const x0 = p.bounds.x + u * p.bounds.w;
            const y0 = p.bounds.y + v * p.bounds.h;
            let x = x0, y = y0;

            if (p.id === 'body_inner') {{
              const bp = evalBodyPoint(x0, y0, breath);
              if (y0 < ANCHOR_NECK[1]) {{ const np = applyNeckDeform(bp); x = np[0]; y = np[1]; }}
              else {{ x = bp[0]; y = bp[1]; }}
            }} else if (p.id === 'neck_shadow') {{
              const np = applyNeckDeform(evalBodyPoint(x0, y0, breath));
              x = np[0] + state.AngleX * 0.16; y = np[1] + Math.max(0, state.AngleY) * 0.10;
            }} else if (p.id === 'bodice') {{
              const bp = evalBodyPoint(x0, y0, breath);
              x = bp[0] + state.AngleX * 0.18 * (1 - v);
              y = bp[1] - breath * 1.4 * Math.sin(v * Math.PI);
            }} else if (p.id === 'neck_bow_bell' || p.id === 'neck_choker_pendant' || p.id === 'neck_choker') {{
              const bp = evalBodyPoint(x0, y0, breath);
              x = bp[0] + state.AngleX * 0.25 + physics.ribbon.linkOffset(0) * 0.35 * v * ps;
              y = bp[1] + state.AngleY * 0.15;
            }} else if (p.id === 'arm_R' || p.id === 'arm_L') {{
              const isR = p.id === 'arm_R';
              const useWave = (isR && (state.waveMode === 'right' || state.waveMode === 'both')) || (!isR && state.waveMode === 'both');
              const wb = useWave && waveTextures[p.id + '_wave'] ? waveTextures[p.id + '_wave'].bounds : p.bounds;
              const ax0 = wb.x + u * wb.w, ay0 = wb.y + v * wb.h;
              const shX = p.bounds.x + p.bounds.w * (isR ? 0.85 : 0.15);
              const shY = p.bounds.y + p.bounds.h * 0.08;
              const shPt = evalBodyPoint(shX, shY, breath);
              if (useWave) {{
                const outerW = isR ? Math.max(0, 1 - u * 1.15) : Math.max(0, (u - 0.15) * 1.15);
                const waveDeg = isR ? state.ArmR : -state.ArmL;
                const ang = (waveDeg * 0.45 * Math.PI / 180) * outerW + state.BodyAngleZ * 0.008;
                const pivX = wb.x + wb.w * (isR ? 0.65 : 0.35), pivY = wb.y + wb.h * 0.72;
                const rx = ax0 - pivX, ry = ay0 - pivY;
                const ca = Math.cos(ang), sa = Math.sin(ang);
                x = (pivX + rx * ca - ry * sa) + (shPt[0] - shX);
                y = (pivY + rx * sa + ry * ca) + (shPt[1] - shY);
              }} else {{
                const baseDeg = isR ? state.ArmR : -state.ArmL;
                const shBlend = Math.min(1.0, v / 0.14);
                const elbowFollow = Math.max(0, v - 0.45) * 0.008 * (isR ? physics.armR.offset : physics.armL.offset) * ps;
                const ang = (baseDeg * Math.PI / 180) * shBlend + state.BodyAngleZ * 0.012 * shBlend + elbowFollow;
                const rx = ax0 - shX, ry = ay0 - shY;
                const ca = Math.cos(ang), sa = Math.sin(ang);
                x = shPt[0] + rx * ca - ry * sa;
                y = shPt[1] + rx * sa + ry * ca;
              }}
            }} else if (p.id === 'skirt_front' || p.id === 'skirt_back') {{
              const bp = evalBodyPoint(x0, y0, breath);
              x = bp[0] + (x0 - ANCHOR_BODY[0]) * Math.abs(state.BodyAngleZ) * 0.012 * v + physics.skirt.offset * v * v * ps;
              y = bp[1];
            }} else if (p.id === 'back_bow') {{
              const bp = evalBodyPoint(x0, y0, breath);
              const wingW = Math.max(0, (v - 0.12) / 0.88);
              x = bp[0] + physics.ribbon.linkOffset(v < 0.45 ? 0 : 1) * wingW * ps; y = bp[1];
            }} else if (p.id === 'cat_tail') {{
              const bp = evalBodyPoint(x0, y0, breath);
              const rootDist = Math.max(0, Math.min(1, (0.85 - u) * 0.65 + (v - 0.1) * 0.85));
              const tipW = rootDist * rootDist;
              const sway = physics.catTail.linkOffset(rootDist < 0.48 ? 0 : 1) * tipW * ps + Math.sin(t * 2.1) * 3.2 * tipW * ps;
              x = bp[0] + sway;
              y = bp[1] + Math.cos(t * 2.1) * 1.4 * tipW * ps;
            }} else if (p.id === 'back_hair') {{
              const bhPar = 0.90 - 0.35 * Math.min(1, v / 0.45);
              const hp = applyHeadTransform(x0, y0, liveHeadPivot, bhPar);
              const rootLock = Math.max(0, (v - 0.10) / 0.90);
              const sWave = Math.sin(v * Math.PI * 1.8 - t * 2.0) * 2.4 * rootLock * rootLock * ps;
              const linkIdx = v < 0.35 ? 0 : (v < 0.7 ? 1 : 2);
              x = hp[0] + physics.hairBack.linkOffset(linkIdx) * rootLock * ps + sWave;
              y = hp[1] + Math.cos(t * 1.9 + v * 2.2) * 1.2 * rootLock * ps;
            }} else if (p.id === 'hair_side_R' || p.id === 'hair_side_L') {{
              const hp = applyHeadTransform(x0, y0, liveHeadPivot, 1.0 + 0.06 * Math.min(1, v / 0.35));
              const isL = p.id === 'hair_side_L';
              const chain = isL ? physics.hairSideL : physics.hairSideR;
              const rootLock = Math.max(0, (v - 0.08) / 0.92);
              const linkIdx = v < 0.35 ? 0 : (v < 0.7 ? 1 : 2);
              const curlWave = Math.sin(v * Math.PI * 1.6 - t * 2.2 + (isL ? 0.6 : 0)) * 1.8 * rootLock * rootLock * ps;
              x = hp[0] + chain.linkOffset(linkIdx) * rootLock * ps + curlWave;
              y = hp[1] + Math.sin(t * 2.0 + v * 1.8) * 1.0 * rootLock * ps;
            }} else if (p.id === 'hair_bangs') {{
              const hp = applyHeadTransform(x0, y0, liveHeadPivot, 1.15);
              const fIdx = v < 0.35 ? 0 : (v < 0.7 ? 1 : 2);
              const linkOff = physics.hairFront.linkOffset(fIdx);
              const rootLock = Math.max(0, (v - 0.14) / 0.86), w2 = rootLock * rootLock;
              const isOuter = (u < 0.28 || u > 0.72) ? 1.0 : 0.0;
              const strandSway = Math.sin(v * Math.PI * 2.0 - t * 2.4 + (u > 0.5 ? 0.7 : 0)) * 1.8 * w2 * isOuter * ps;
              const bangFlutter = Math.sin(u * Math.PI * 3.5 + t * 2.6) * 1.1 * w2 * (1 - isOuter * 0.4) * ps;
              const airLiftY = Math.cos(t * 2.2 + u * 3.5 + v * 2.0) * 0.9 * rootLock * ps - Math.abs(linkOff) * 0.05 * w2 * ps;
              x = hp[0] + linkOff * w2 * ps + bangFlutter + strandSway;
              y = hp[1] + airLiftY;
            }} else if (p.id === 'ahoge') {{
              const hp = applyHeadTransform(x0, y0, liveHeadPivot, 1.05);
              const tip = 1 - v;
              const ahogeOff = (tip < 0.5 ? physics.ahoge.linkOffset(0) : physics.ahoge.linkOffset(1)) * tip * ps;
              x = hp[0] + ahogeOff + Math.sin(t * 2.4) * 2.0 * tip * tip * ps;
              y = hp[1] + Math.sin(t * 3.0) * 1.5 * tip * ps - Math.abs(ahogeOff) * 0.18;
            }} else if (p.id === 'hair_rose_bow_L') {{
              const hp = applyHeadTransform(x0, y0, liveHeadPivot, 1.08);
              const rootLock = Math.max(0, (v - 0.08) / 0.92);
              x = hp[0] + physics.hairSideL.linkOffset(0) * rootLock * 0.85 * ps;
              y = hp[1] + Math.sin(t * 2.0 + v * 1.8) * 0.9 * rootLock * ps;
            }} else if (p.id === 'crown') {{
              const hp = applyHeadTransform(x0, y0, liveHeadPivot, 0.96);
              x = hp[0];
              y = hp[1];
            }} else if (p.id === 'horn_R' || p.id === 'horn_L') {{
              const pivX = p.bounds.x + p.bounds.w * p.pivot[0];
              const pivY = p.bounds.y + p.bounds.h * p.pivot[1];
              const hAng = physics.hornEar.offset * 0.004 * ps;
              const dx = x0 - pivX, dy = y0 - pivY;
              const rx = pivX + dx * Math.cos(hAng) - dy * Math.sin(hAng);
              const ry = pivY + dx * Math.sin(hAng) + dy * Math.cos(hAng);
              const hp = applyHeadTransform(rx, ry, liveHeadPivot, 0.92);
              x = hp[0]; y = hp[1];
            }} else if (p.id === 'cat_ear_R' || p.id === 'cat_ear_L') {{
              const isL = p.id === 'cat_ear_L';
              const pivX = p.bounds.x + p.bounds.w * p.pivot[0];
              const pivY = p.bounds.y + p.bounds.h * p.pivot[1];
              const dx = x0 - pivX, dy = y0 - pivY;
              // Lively periodic cat-ear twitch + reactive head-motion bounce
              const waveA = Math.sin(t * 1.35 + (isL ? 0.45 : 0));
              const waveB = Math.sin(t * 6.4 + (isL ? 0.6 : 0));
              const twitchPulse = Math.pow(Math.max(0, waveA * waveB), 2) * (isL ? 1 : -1) * 0.16;
              const idleWiggle = Math.sin(t * 2.2 + (isL ? 0.8 : 0)) * 0.032 * (isL ? 1 : -1);
              const earAng = (twitchPulse + idleWiggle + physics.hornEar.offset * 0.011 * (isL ? 1 : -1)) * ps;
              const ca = Math.cos(earAng), sa = Math.sin(earAng);
              const rx = pivX + dx * ca - dy * sa;
              const ry = pivY + dx * sa + dy * ca;
              const hp = applyHeadTransform(rx, ry, liveHeadPivot, 0.96);
              x = hp[0]; y = hp[1];
            }} else if (p.id === 'hair_bow_R' || p.id === 'hair_bow_L') {{
              const hp = applyHeadTransform(x0, y0, liveHeadPivot, 1.08);
              x = hp[0] + physics.ribbon.linkOffset(0) * 0.35 * v * ps;
              y = hp[1] + Math.sin(t * 2.2 + (p.id === 'hair_bow_L' ? 0.5 : 0)) * 0.9 * v * ps;
            }} else if (p.id === 'ear_R' || p.id === 'ear_L') {{
              if (currentCharId === 'silver_crown') {{
                const hp = applyHeadTransform(x0, y0, liveHeadPivot, 0.55, 0.90);
                const dangle = v > 0.48 ? Math.pow((v - 0.48) / 0.52, 1.3) : 0;
                x = hp[0] + physics.ribbon.linkOffset(0) * 0.42 * dangle * ps;
                y = hp[1];
              }} else {{
                const hp = applyHeadTransform(x0, y0, liveHeadPivot, 0.55, 0.90);
                const tipW = p.id === 'ear_R' ? (1 - u) : u;
                x = hp[0] + physics.hornEar.offset * tipW * 0.18 * ps;
                y = hp[1] + physics.hornEar.offset * tipW * 0.35 * ps;
              }}
            }} else if (p.id === 'face_base') {{
              const [cx, cy] = evalBezierSurface(u, v, cpCheek);
              const hp = applyHeadTransform(x0 + cx, y0 + cy, liveHeadPivot, 1.0);
              x = hp[0]; y = hp[1];
            }} else if (p.id === 'nose') {{
              const hp = applyHeadTransform(x0, y0, liveHeadPivot, 1.24);
              x = hp[0]; y = hp[1];
            }} else if (p.id.startsWith('eye_')) {{
              const isREye = p.id.startsWith('eye_R_');
              const scl = isREye ? partMap.eye_R_sclera : partMap.eye_L_sclera;
              const eyeCx0 = scl ? (scl.bounds.x + scl.bounds.w * 0.5) : (p.bounds.x + p.bounds.w * 0.5);
              const eyeCy0 = scl ? (scl.bounds.y + scl.bounds.h * 0.5) : (p.bounds.y + p.bounds.h * 0.5);
              const eyeScale = 0.88;
              const sx0 = eyeCx0 + (x0 - eyeCx0) * eyeScale;
              const sy0 = eyeCy0 + (y0 - eyeCy0) * eyeScale;
              const hp = applyHeadTransform(sx0, sy0, liveHeadPivot, 1.04);
              const socketGx = state.GazeX * 1.8;
              const socketGy = state.GazeY * 1.3;
              x = hp[0] + socketGx;
              y = hp[1] + socketGy;
              const hpMid = applyHeadTransform(sx0, eyeCy0, liveHeadPivot, 1.04);
              const midY = hpMid[1] + socketGy;
              if (p.id.endsWith('_iris')) {{
                const irisGx = Math.max(-2.8, Math.min(2.8, state.GazeX * 2.2 + physics.eyeJellyX.offset * 0.18 * ps));
                const irisGy = Math.max(-1.8, Math.min(1.8, state.GazeY * 1.5 + physics.eyeJellyY.offset * 0.18 * ps)) * Math.min(1.0, state.EyeOpen);
                const hpC = applyHeadTransform(eyeCx0, eyeCy0, liveHeadPivot, 1.04);
                x = (hpC[0] + socketGx) + (x - (hpC[0] + socketGx)) * 0.92 + irisGx;
                y = (hpC[1] + socketGy) + (y - (hpC[1] + socketGy)) * 0.92 + irisGy;
              }} else if (p.id.includes('_highlight_') || p.id.endsWith('_starry')) {{
                const irisGx = Math.max(-2.8, Math.min(2.8, state.GazeX * 2.0 + physics.eyeJellyX.offset * 0.45 * ps));
                const irisGy = Math.max(-1.8, Math.min(1.8, state.GazeY * 1.4 + physics.eyeJellyY.offset * 0.45 * ps)) * Math.min(1.0, state.EyeOpen);
                x += irisGx;
                y += irisGy;
              }} else if (p.id.endsWith('_sclera')) {{
                y = midY + (y - midY) * Math.max(0.08, state.EyeOpen);
                if (v > 0.6) y -= state.EyeSmile * 3.8;
              }} else if (p.id.endsWith('_lashes_lower')) {{
                y -= state.EyeSmile * 3.8 + (1 - state.EyeOpen) * 2.8;
              }} else if (p.id.endsWith('_lashes_upper')) {{
                const outerT = isREye ? (1 - u) : u;
                const drop = (1 - state.EyeOpen) * 12.0;
                const arch = evalBezier1D(u, 0, -state.EyeSmile * 3.2, -state.EyeSmile * 3.2, 0);
                y += drop + arch + physics.lashWiggle.offset * 0.6 * outerT * ps;
              }} else if (p.id.endsWith('_crease')) {{
                y += (1 - state.EyeOpen) * 8.5;
              }}
            }} else if (p.id.startsWith('mouth_')) {{
              const hp = applyHeadTransform(x0, y0, liveHeadPivot, 1.06);
              x = hp[0]; y = hp[1];
              const effMouth = Math.max(state.MouthOpen, state.voiceMouthOverride);
              if (p.id === 'mouth_lip_open' || p.id === 'mouth_cavity' || p.id === 'mouth_tongue' || p.id === 'mouth_teeth') {{
                const openY = 0.40 + effMouth * 0.68;
                const cav = partMap.mouth_cavity || p;
                const midY = applyHeadTransform(x0, cav.bounds.y + cav.bounds.h * 0.42, liveHeadPivot, 1.06)[1];
                y = midY + (y - midY) * openY;
                x += (u - 0.5) * state.MouthForm * 4.2;
              }} else if (p.id === 'mouth_closed') {{
                y += (u - 0.5) * (u - 0.5) * -8.0 * state.MouthForm;
              }}
            }} else if (p.id.startsWith('brow_')) {{
              const hp = applyHeadTransform(x0, y0, liveHeadPivot, 1.05);
              const innerU = p.id === 'brow_R' ? u : (1 - u);
              const angrySlant = state.expr === 'angry' ? (1 - innerU) * 4.5 : 0;
              const arch = evalBezier1D(innerU, 0, -state.EyeSmile * 3.5 + state.MouthForm * 1.5, -state.EyeSmile * 2.5, 0);
              x = hp[0]; y = hp[1] + arch + angrySlant - (state.EyeOpen - 1) * 4.0;
            }}
            const idx = (r * (cols + 1) + c) * 2;
            arr[idx] = x; arr[idx + 1] = y;
          }}
        }}
        gl.bindBuffer(gl.ARRAY_BUFFER, p.posBuf);
        gl.bufferSubData(gl.ARRAY_BUFFER, 0, arr);
      }}
    }}

    function drawPart(p, alpha = 1.0, mode = 0, tint = [0.22, 0.18, 0.38]) {{
      if (alpha <= 0.01) return;
      gl.bindBuffer(gl.ARRAY_BUFFER, p.posBuf);
      gl.enableVertexAttribArray(loc.a_pos);
      gl.vertexAttribPointer(loc.a_pos, 2, gl.FLOAT, false, 0, 0);
      gl.bindBuffer(gl.ARRAY_BUFFER, p.uvBuf);
      gl.enableVertexAttribArray(loc.a_uv);
      gl.vertexAttribPointer(loc.a_uv, 2, gl.FLOAT, false, 0, 0);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, p.idxBuf);
      gl.activeTexture(gl.TEXTURE0);
      let activeTex = p.tex;
      if (p.id === 'arm_R' && (state.waveMode === 'right' || state.waveMode === 'both') && waveTextures.arm_R_wave) activeTex = waveTextures.arm_R_wave.tex;
      else if (p.id === 'arm_L' && state.waveMode === 'both' && waveTextures.arm_L_wave) activeTex = waveTextures.arm_L_wave.tex;
      gl.bindTexture(gl.TEXTURE_2D, activeTex);
      gl.uniform1i(loc.u_tex, 0);
      gl.uniform1f(loc.u_alpha, alpha);
      gl.uniform1i(loc.u_mode, mode);
      gl.uniform3fv(loc.u_tint, tint);
      gl.drawElements(state.wireframe ? gl.LINE_STRIP : gl.TRIANGLES, p.idxCount, gl.UNSIGNED_SHORT, 0);
    }}

    function renderCharacterPass(panOffsetX, scaleMul, alphaMul, partnerMode = null) {{
      const dpr = window.devicePixelRatio || 1;
      gl.uniform1f(loc.u_zoom, state.zoom * scaleMul);
      gl.uniform2f(loc.u_pan, (state.panX + panOffsetX) * dpr, state.panY * dpr);

      const effMouth = Math.max(state.MouthOpen, state.voiceMouthOverride);
      const eyeOpenFade = Math.max(0, Math.min(1, (state.EyeOpen - 0.15) / 0.25)) * alphaMul;
      const eyeClosedFade = Math.max(0, Math.min(1, (0.25 - state.EyeOpen) / 0.15)) * alphaMul;
      const mouthOpenFade = Math.max(0, Math.min(1, (effMouth - 0.04) / 0.14)) * alphaMul;
      const isPout = state.MouthForm < -0.35 && effMouth > 0.08 && effMouth < 0.55;
      const mouthClosedFade = (1 - Math.max(0, Math.min(1, effMouth / 0.10))) * alphaMul;

      const OUTFIT_TINTS = {{
        classic: null,
        crimson: [1.35, 0.52, 0.62],
        navy: [0.58, 0.72, 1.38],
        ivory: [1.75, 1.55, 1.62],
      }};

      for (const p of gpuParts) {{
        if (p.id === 'body_inner') {{
          gl.enable(gl.STENCIL_TEST);
          gl.stencilFunc(gl.ALWAYS, 4, 0xff);
          gl.stencilOp(gl.KEEP, gl.KEEP, gl.REPLACE);
          drawPart(p, alphaMul, 0);
          gl.disable(gl.STENCIL_TEST);
          continue;
        }}
        if (p.id === 'neck_shadow') {{
          gl.enable(gl.STENCIL_TEST);
          gl.stencilFunc(gl.EQUAL, 4, 0xff);
          gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP);
          drawPart(p, 0.85 * alphaMul, 0);
          gl.disable(gl.STENCIL_TEST);
          continue;
        }}
        if (p.id === 'face_base') {{
          gl.enable(gl.STENCIL_TEST);
          gl.stencilFunc(gl.ALWAYS, 5, 0xff);
          gl.stencilOp(gl.KEEP, gl.KEEP, gl.REPLACE);
          drawPart(p, alphaMul, 0);
          if (state.bangShadow && partMap.hair_bangs) {{
            gl.stencilFunc(gl.EQUAL, 5, 0xff);
            gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP);
            drawPart(partMap.hair_bangs, 0.16 * alphaMul, 3, [0.28, 0.18, 0.34]);
          }}
          gl.disable(gl.STENCIL_TEST);
          continue;
        }}
        if (p.id === 'eye_R_sclera' || p.id === 'eye_L_sclera') {{
          if (eyeOpenFade <= 0.01) continue;
          gl.enable(gl.STENCIL_TEST);
          gl.stencilFunc(gl.ALWAYS, p.id === 'eye_R_sclera' ? 1 : 2, 0xff);
          gl.stencilOp(gl.KEEP, gl.KEEP, gl.REPLACE);
          drawPart(p, eyeOpenFade, 0);
          gl.disable(gl.STENCIL_TEST);
          continue;
        }}
        if (p.id.startsWith('eye_') && (p.id.endsWith('_iris') || p.id.includes('_highlight_') || p.id.endsWith('_starry'))) {{
          if (eyeOpenFade <= 0.01) continue;
          const a = p.id.endsWith('_starry') ? (eyeOpenFade * state.StarryEyes) : eyeOpenFade;
          if (a <= 0.01) continue;
          gl.enable(gl.STENCIL_TEST);
          gl.stencilFunc(gl.EQUAL, p.id.startsWith('eye_R_') ? 1 : 2, 0xff);
          gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP);
          drawPart(p, a, 0);
          gl.disable(gl.STENCIL_TEST);
          continue;
        }}
        if (p.id.endsWith('_lashes_upper') || p.id.endsWith('_lashes_lower') || p.id.endsWith('_crease')) {{
          drawPart(p, eyeOpenFade, 0); continue;
        }}
        if (p.id.endsWith('_closed')) {{
          drawPart(p, eyeClosedFade, 0); continue;
        }}
        if (p.id === 'mouth_cavity') {{
          if (mouthOpenFade <= 0.01 || isPout) continue;
          gl.enable(gl.STENCIL_TEST);
          gl.stencilFunc(gl.ALWAYS, 3, 0xff);
          gl.stencilOp(gl.KEEP, gl.KEEP, gl.REPLACE);
          drawPart(p, mouthOpenFade, 0);
          gl.disable(gl.STENCIL_TEST);
          continue;
        }}
        if (p.id === 'mouth_tongue' || p.id === 'mouth_teeth') {{
          if (mouthOpenFade <= 0.01 || isPout) continue;
          gl.enable(gl.STENCIL_TEST);
          gl.stencilFunc(gl.EQUAL, 3, 0xff);
          gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP);
          drawPart(p, mouthOpenFade, 0);
          gl.disable(gl.STENCIL_TEST);
          continue;
        }}
        if (p.id === 'mouth_lip_open') {{ if (!isPout) drawPart(p, mouthOpenFade, 0); continue; }}
        if (p.id === 'mouth_pout') {{ if (isPout) drawPart(p, mouthOpenFade, 0); continue; }}
        if (p.id === 'mouth_closed') {{ drawPart(p, mouthClosedFade, 0); continue; }}

        if (p.id === 'skirt_front' && !state.showSkirtFront) continue;
        if ((p.id === 'neck_bow_bell' || p.id === 'neck_choker_pendant' || p.id === 'neck_choker') && !state.showNeckBow) continue;
        if (p.id === 'back_bow' && !state.showBackBow) continue;
        if ((p.id === 'horn_R' || p.id === 'horn_L' || p.id === 'crown' || p.id === 'hair_rose_bow_L' || p.id === 'cat_ear_R' || p.id === 'cat_ear_L' || p.id === 'hair_bow_R' || p.id === 'hair_bow_L') && !state.showHorns) continue;

        const isCloth = ['bodice', 'skirt_front', 'skirt_back', 'arm_R', 'arm_L', 'back_bow', 'neck_bow_bell', 'neck_choker_pendant', 'neck_choker', 'hair_rose_bow_L', 'hair_bow_R', 'hair_bow_L'].includes(p.id);
        const isHair = ['back_hair', 'hair_side_R', 'hair_side_L', 'hair_bangs', 'ahoge'].includes(p.id);
        if (partnerMode === 'silver') {{
          if (isHair) {{ drawPart(p, alphaMul, 2, [0.85, 0.88, 0.98]); continue; }}
          if (isCloth) {{ drawPart(p, alphaMul, 2, [0.55, 0.72, 1.42]); continue; }}
        }} else if (partnerMode === 'shadow') {{
          if (isHair) {{ drawPart(p, alphaMul, 2, [0.48, 0.42, 0.72]); continue; }}
          if (isCloth) {{ drawPart(p, alphaMul, 2, [1.35, 0.52, 0.62]); continue; }}
        }}
        const tint = OUTFIT_TINTS[state.outfit];
        drawPart(p, alphaMul, (isCloth && tint) ? 2 : 0, tint || [1, 1, 1]);
      }}

      if (state.transBrows) {{
        if (partMap.brow_R) drawPart(partMap.brow_R, 0.68 * alphaMul, 0);
        if (partMap.brow_L) drawPart(partMap.brow_L, 0.68 * alphaMul, 0);
      }}
      if (state.transLashes && eyeOpenFade > 0.01) {{
        if (partMap.eye_R_lashes_upper) drawPart(partMap.eye_R_lashes_upper, 0.28 * eyeOpenFade, 0);
        if (partMap.eye_L_lashes_upper) drawPart(partMap.eye_L_lashes_upper, 0.28 * eyeOpenFade, 0);
      }}
    }}

    function renderFrame() {{
      const dpr = window.devicePixelRatio || 1;
      const cw = canvas.clientWidth * dpr, ch = canvas.clientHeight * dpr;
      if (canvas.width !== cw || canvas.height !== ch) {{ canvas.width = cw; canvas.height = ch; }}
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.clearColor(0, 0, 0, 0);
      gl.clearStencil(0);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.STENCIL_BUFFER_BIT);
      gl.useProgram(prog);
      gl.uniform2f(loc.u_res, canvas.width, canvas.height);
      gl.uniform2f(loc.u_canvasSize, RIG_DATA.canvasWidth, RIG_DATA.canvasHeight);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.disable(gl.STENCIL_TEST);

      if (state.duoMode) {{
        const offset = Math.min(180, canvas.clientWidth * 0.2);
        renderCharacterPass(-offset, 0.88, 1.0, null);
        gl.clear(gl.STENCIL_BUFFER_BIT);
        renderCharacterPass(offset, 0.88, 0.96, state.duoPartner);
      }} else {{
        renderCharacterPass(0, 1.0, 1.0);
      }}
    }}

    // --- 6. Audio / Voice & Face Capture ---
    let audioCtx = null, analyser = null, micStream = null, audioEl = null;
    function ensureAudioAnalyser(sourceNode) {{
      analyser = audioCtx.createAnalyser();
      analyser.fftSize = 256;
      sourceNode.connect(analyser);
    }}

    document.getElementById('voiceFileInput').addEventListener('change', e => {{
      const file = e.target.files?.[0];
      if (!file) return;
      document.getElementById('voiceBadge').textContent = file.name.slice(0, 14);
      if (/\.(wav|mp3|ogg|m4a)$/i.test(file.name)) {{
        const url = URL.createObjectURL(file);
        if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        if (audioEl) audioEl.pause();
        audioEl = new Audio(url);
        const src = audioCtx.createMediaElementSource(audioEl);
        ensureAudioAnalyser(src);
        src.connect(audioCtx.destination);
        audioEl.play().catch(() => {{}});
        document.getElementById('voiceStatus').textContent = 'Playing audio lip-sync: ' + file.name;
        showToast('已加载音频并驱动口型: ' + file.name);
      }} else {{
        document.getElementById('voiceStatus').textContent = 'Model staged: ' + file.name;
        showToast('语音模型已挂载: ' + file.name);
      }}
    }});

    document.getElementById('btnMicSync').addEventListener('click', async () => {{
      const btn = document.getElementById('btnMicSync');
      if (state.micActive) {{
        state.micActive = false;
        if (micStream) micStream.getTracks().forEach(t => t.stop());
        btn.classList.remove('active');
        document.getElementById('voiceBadge').textContent = 'Idle';
        return;
      }}
      try {{
        micStream = await navigator.mediaDevices.getUserMedia({{ audio: true }});
        if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        const src = audioCtx.createMediaStreamSource(micStream);
        ensureAudioAnalyser(src);
        state.micActive = true;
        btn.classList.add('active');
        document.getElementById('voiceBadge').textContent = 'Mic Live';
        document.getElementById('voiceStatus').textContent = 'Microphone lip-sync active';
      }} catch (err) {{
        showToast('无法访问麦克风，可使用语音演示测试口型');
      }}
    }});

    document.getElementById('btnVoiceDemo').addEventListener('click', () => {{
      state.voiceDemoActive = !state.voiceDemoActive;
      document.getElementById('btnVoiceDemo').classList.toggle('active', state.voiceDemoActive);
      document.getElementById('voiceBadge').textContent = state.voiceDemoActive ? 'Demo' : 'Ready';
    }});

    let camStream = null;
    document.getElementById('btnCamFace').addEventListener('click', async () => {{
      const btn = document.getElementById('btnCamFace');
      const vid = document.getElementById('camVideo');
      if (state.camFaceActive) {{
        state.camFaceActive = false;
        if (camStream) camStream.getTracks().forEach(t => t.stop());
        vid.classList.remove('active');
        btn.classList.remove('active');
        document.getElementById('faceCapBadge').textContent = 'Idle';
        return;
      }}
      try {{
        camStream = await navigator.mediaDevices.getUserMedia({{ video: {{ width: 320, height: 240 }} }});
        vid.srcObject = camStream;
        vid.classList.add('active');
        state.camFaceActive = true;
        state.simFaceActive = true;
        btn.classList.add('active');
        document.getElementById('faceCapBadge').textContent = 'Cam Live';
        document.getElementById('faceCapStatus').textContent = 'Camera feed active · tracking head & blink';
      }} catch (err) {{
        showToast('摄像头不可用，已切换为模拟面捕演示');
        document.getElementById('btnSimFace').click();
      }}
    }});

    document.getElementById('btnSimFace').addEventListener('click', () => {{
      state.simFaceActive = !state.simFaceActive;
      document.getElementById('btnSimFace').classList.toggle('active', state.simFaceActive);
      document.getElementById('faceCapBadge').textContent = state.simFaceActive ? 'Tracking' : 'Idle';
    }});

    // --- 7. Main Loop ---
    let lastTime = performance.now(), frames = 0, fpsTimer = 0;
    function tick(now) {{
      const dtRaw = (now - lastTime) / 1000;
      lastTime = now;
      const dt = Math.max(0.001, Math.min(0.05, dtRaw));
      const t = now / 1000;

      frames++; fpsTimer += dtRaw;
      if (fpsTimer >= 0.5) {{
        const fps = Math.round(frames / fpsTimer);
        frames = 0; fpsTimer = 0;
        document.getElementById('statusText').textContent = `WebGL2 Stencil + Physics3 · ${{RIG_DATA.partCount}}/${{RIG_DATA.partCount}} · ${{fps}} FPS`;
      }}

      // Voice lip-sync meter
      let vLevel = 0;
      if (analyser && (state.micActive || (audioEl && !audioEl.paused))) {{
        const buf = new Uint8Array(analyser.frequencyBinCount);
        analyser.getByteFrequencyData(buf);
        const avg = buf.reduce((a, b) => a + b, 0) / buf.length;
        vLevel = Math.min(1, avg / 75);
      }} else if (state.voiceDemoActive || state.ttsActive) {{
        vLevel = Math.max(0, Math.sin(t * 10.5) * 0.48 + Math.sin(t * 16.4) * 0.34 + 0.18);
      }}
      state.voiceMouthOverride = vLevel;
      document.getElementById('voiceMeter').style.width = Math.round(vLevel * 100) + '%';

      // Pose tracking
      if (state.simFaceActive) {{
        state.AngleX = Math.sin(t * 1.4) * 14 + Math.cos(t * 0.8) * 4;
        state.AngleY = Math.sin(t * 1.1) * 9;
        state.AngleZ = Math.sin(t * 0.9) * 8;
        state.BodyAngleZ = state.AngleZ * 0.45;
        state.GazeX = Math.sin(t * 1.6) * 0.6;
        state.GazeY = Math.cos(t * 1.2) * 0.35;
      }} else if (state.mode === 'track') {{
        state.AngleX += (state.targetX * 18 - state.AngleX) * 0.12;
        state.AngleY += (state.targetY * 13 - state.AngleY) * 0.12;
        state.AngleZ += (state.targetX * 8 - state.AngleZ) * 0.10;
        state.BodyAngleZ += (state.targetX * 5 - state.BodyAngleZ) * 0.08;
        state.GazeX += (state.targetX - state.GazeX) * 0.18;
        state.GazeY += (-state.targetY - state.GazeY) * 0.18;
      }} else if (state.mode === 'idle') {{
        state.AngleX = Math.sin(t * 0.7) * 9 + Math.sin(t * 1.3) * 3;
        state.AngleY = Math.sin(t * 0.9 + 1) * 5;
        state.AngleZ = Math.sin(t * 0.55) * 6;
        state.BodyAngleZ = Math.sin(t * 0.55 - 0.4) * 3.5;
        state.GazeX = Math.sin(t * 0.8) * 0.55;
        state.GazeY = Math.sin(t * 1.1) * 0.3;
      }}

      if (state.waveMode === 'right') state.ArmR = Math.sin(t * 5.2) * 16;
      else if (state.waveMode === 'both') {{ state.ArmR = Math.sin(t * 5.0) * 16; state.ArmL = Math.sin(t * 5.0 + Math.PI) * 16; }}

      const baseOpen = EXPR_PRESETS[state.expr]?.EyeOpen ?? 1.0;
      if (state.autoBlink && state.mode !== 'manual' && baseOpen > 0.2) {{
        state.blinkTimer -= dt;
        if (state.blinkTimer <= 0) {{
          state.blinkPhase += dt * 7.5;
          if (state.blinkPhase >= Math.PI) {{
            state.blinkPhase = 0; state.blinkTimer = 2.2 + Math.random() * 2.8; state.EyeOpen = baseOpen;
          }} else {{
            state.EyeOpen = baseOpen * (1 - Math.sin(state.blinkPhase));
          }}
        }}
      }}

      deformAllParts(t, dt);
      renderFrame();

      if (typeof stepChibi === 'function') stepChibi(t, dt);
      requestAnimationFrame(tick);
    }}

    // --- 8. Topbar & Menu Event Bindings ---
    let dragging = false, lastPx = 0, lastPy = 0;
    canvas.addEventListener('pointermove', e => {{
      const rect = canvas.getBoundingClientRect();
      state.targetX = Math.max(-1, Math.min(1, ((e.clientX - rect.left) / rect.width - 0.5) * 2));
      state.targetY = Math.max(-1, Math.min(1, (0.35 - (e.clientY - rect.top) / rect.height) * 2));
      if (dragging) {{ state.panX += e.clientX - lastPx; state.panY += e.clientY - lastPy; lastPx = e.clientX; lastPy = e.clientY; }}
    }});
    canvas.addEventListener('pointerdown', e => {{ dragging = true; lastPx = e.clientX; lastPy = e.clientY; }});
    window.addEventListener('pointerup', () => dragging = false);
    canvas.addEventListener('wheel', e => {{
      e.preventDefault();
      state.zoom = Math.max(0.6, Math.min(2.8, state.zoom * (e.deltaY < 0 ? 1.08 : 0.92)));
    }}, {{ passive: false }});

    // Topbar buttons
    document.getElementById('btnCharSelect').addEventListener('click', () => document.getElementById('charModal').classList.add('open'));
    document.getElementById('btnCloseModal').addEventListener('click', () => document.getElementById('charModal').classList.remove('open'));
    document.getElementById('charModal').addEventListener('click', e => {{
      if (e.target.id === 'charModal') document.getElementById('charModal').classList.remove('open');
    }});

    document.getElementById('btnSnapshot').addEventListener('click', () => {{
      renderFrame();
      const a = document.createElement('a');
      a.download = `${{currentCharId}}_snapshot.png`;
      a.href = canvas.toDataURL('image/png');
      a.click();
      showToast(state.lang === 'zh' ? '已保存角色高清快照 PNG' : 'Saved PNG snapshot');
    }});

    function applyStage(id, customUrl = null) {{
      state.stageId = id;
      if (customUrl) state.customBgUrl = customUrl;
      const wrap = document.getElementById('stageWrap');
      wrap.classList.remove('stage-sakura', 'stage-studio', 'stage-chroma');
      wrap.style.backgroundImage = '';
      wrap.style.backgroundSize = 'cover';
      wrap.style.backgroundPosition = 'center';
      if (id === 'custom' && state.customBgUrl) {{
        wrap.style.backgroundImage = `url("${{state.customBgUrl}}")`;
      }} else if (id === 'chroma') {{
        wrap.classList.add('stage-chroma');
      }} else if (STAGE_BGS[id]) {{
        wrap.style.backgroundImage = `url("${{STAGE_BGS[id].dataUri}}")`;
      }}
      document.querySelectorAll('[data-stage]').forEach(b => b.classList.toggle('active', b.getAttribute('data-stage') === id));
    }}

    document.getElementById('btnStage').addEventListener('click', () => document.getElementById('stageModal').classList.add('open'));
    document.getElementById('btnCloseStageModal').addEventListener('click', () => document.getElementById('stageModal').classList.remove('open'));
    document.getElementById('stageModal').addEventListener('click', e => {{
      if (e.target.id === 'stageModal') document.getElementById('stageModal').classList.remove('open');
    }});
    document.querySelectorAll('[data-stage]').forEach(btn => {{
      btn.addEventListener('click', () => {{
        applyStage(btn.getAttribute('data-stage'));
        document.getElementById('stageModal').classList.remove('open');
      }});
    }});
    document.getElementById('bgFileInput').addEventListener('change', e => {{
      const file = e.target.files?.[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = ev => {{
        applyStage('custom', ev.target.result);
        document.getElementById('stageModal').classList.remove('open');
        showToast(state.lang === 'zh' ? '已应用自定义背景图' : 'Custom background applied');
      }};
      reader.readAsDataURL(file);
    }});

    // Duo Mode & Partner Selection
    function toggleDuoMode() {{
      state.duoMode = !state.duoMode;
      document.getElementById('btnDuo').classList.toggle('active', state.duoMode);
    }}
    document.getElementById('btnDuo').addEventListener('click', () => {{
      if (!state.duoMode) {{
        toggleDuoMode();
        showToast(state.lang === 'zh' ? '已开启双人模式（可在角色选择切换搭档）' : 'Duo mode ON (pick partner in Character)');
      }} else {{
        toggleDuoMode();
      }}
    }});
    document.querySelectorAll('[data-char]').forEach(btn => {{
      btn.addEventListener('click', () => {{
        const cid = btn.getAttribute('data-char');
        switchCharacter(cid);
        document.getElementById('charModal').classList.remove('open');
        const names = {{ silver_crown: 'Silver Crown', pink_demon: 'Pink Demon', blue_rose: 'Blue Rose Cafe' }}; showToast('已切换角色: ' + (names[cid] || cid));
      }});
    }});

    // Text-to-Speech (TTS)
    let ttsTimeout = null;
    document.getElementById('btnTtsSpeak').addEventListener('click', () => {{
      const text = (document.getElementById('ttsInput').value || '').trim() || (state.lang === 'zh' ? '欢迎来到暗夜酒吧，今晚想喝点什么呢？' : 'Welcome to the Night Bar! What can I get you?');
      if ('speechSynthesis' in window) {{
        try {{
          window.speechSynthesis.cancel();
          const utt = new SpeechSynthesisUtterance(text);
          utt.lang = state.lang === 'zh' ? 'zh-CN' : 'en-US';
          utt.pitch = 1.15;
          utt.rate = 1.0;
          state.ttsActive = true;
          document.getElementById('voiceBadge').textContent = 'TTS';
          document.getElementById('voiceStatus').textContent = 'Speaking: ' + text.slice(0, 18);
          utt.onend = () => {{ state.ttsActive = false; clearTimeout(ttsTimeout); document.getElementById('voiceBadge').textContent = 'Ready'; }};
          utt.onerror = () => {{ state.ttsActive = false; clearTimeout(ttsTimeout); }};
          window.speechSynthesis.speak(utt);
          clearTimeout(ttsTimeout);
          ttsTimeout = setTimeout(() => {{ state.ttsActive = false; document.getElementById('voiceBadge').textContent = 'Ready'; }}, Math.max(1800, text.length * 240));
        }} catch (e) {{
          state.ttsActive = true;
          setTimeout(() => {{ state.ttsActive = false; }}, 2200);
        }}
      }} else {{
        state.ttsActive = true;
        document.getElementById('voiceBadge').textContent = 'TTS Sim';
        setTimeout(() => {{ state.ttsActive = false; document.getElementById('voiceBadge').textContent = 'Ready'; }}, 2200);
      }}
    }});

    document.getElementById('btnLang').addEventListener('click', () => {{
      applyLang(state.lang === 'zh' ? 'en' : 'zh');
    }});

    document.getElementById('btnToggleMenu').addEventListener('click', () => {{
      const ws = document.getElementById('workspace');
      const hidden = ws.classList.toggle('menu-hidden');
      document.getElementById('iconEyeOpen').style.display = hidden ? 'none' : 'block';
      document.getElementById('iconEyeClosed').style.display = hidden ? 'block' : 'none';
      document.getElementById('btnToggleMenu').title = hidden ? '显示菜单' : '隐藏菜单';
    }});

    const THEMES = ['', 'theme-sakura', 'theme-midnight'];
    document.getElementById('btnTheme').addEventListener('click', () => {{
      THEMES.forEach(t => t && document.body.classList.remove(t));
      state.themeIdx = (state.themeIdx + 1) % THEMES.length;
      if (THEMES[state.themeIdx]) document.body.classList.add(THEMES[state.themeIdx]);
    }});

    // Mode pills
    ['modeTrack', 'modeIdle', 'modeManual'].forEach(id => {{
      document.getElementById(id).addEventListener('click', () => {{
        document.querySelectorAll('.pill').forEach(b => b.classList.remove('active'));
        document.getElementById(id).classList.add('active');
        state.mode = id === 'modeTrack' ? 'track' : id === 'modeIdle' ? 'idle' : 'manual';
      }});
    }});

    // 5 Expression Buttons
    document.querySelectorAll('[data-expr]').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('[data-expr]').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        state.expr = btn.getAttribute('data-expr');
        Object.assign(state, EXPR_PRESETS[state.expr]);
      }});
    }});

    // Arm waving
    document.getElementById('btnWaveR').addEventListener('click', () => {{
      state.waveMode = state.waveMode === 'right' ? 'none' : 'right';
      document.getElementById('btnWaveR').classList.toggle('active', state.waveMode === 'right');
      document.getElementById('btnWaveBoth').classList.remove('active');
    }});
    document.getElementById('btnWaveBoth').addEventListener('click', () => {{
      state.waveMode = state.waveMode === 'both' ? 'none' : 'both';
      document.getElementById('btnWaveBoth').classList.toggle('active', state.waveMode === 'both');
      document.getElementById('btnWaveR').classList.remove('active');
    }});

    // Outfit modification
    document.querySelectorAll('[data-outfit]').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('[data-outfit]').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        state.outfit = btn.getAttribute('data-outfit');
      }});
    }});
    document.getElementById('chkSkirtFront').addEventListener('change', e => state.showSkirtFront = e.target.checked);
    document.getElementById('chkNeckBow').addEventListener('change', e => state.showNeckBow = e.target.checked);
    document.getElementById('chkBackBow').addEventListener('change', e => state.showBackBow = e.target.checked);
    document.getElementById('chkHorns').addEventListener('change', e => state.showHorns = e.target.checked);

    // Backend-only API bindings
    function bindBackendSlider(id, key) {{
      document.getElementById(id).addEventListener('input', e => state[key] = parseFloat(e.target.value));
    }}
    bindBackendSlider('slAngleX', 'AngleX'); bindBackendSlider('slAngleY', 'AngleY');
    bindBackendSlider('slAngleZ', 'AngleZ'); bindBackendSlider('slBodyZ', 'BodyAngleZ');
    bindBackendSlider('slEyeOpen', 'EyeOpen'); bindBackendSlider('slEyeSmile', 'EyeSmile');
    bindBackendSlider('slMouthOpen', 'MouthOpen'); bindBackendSlider('slMouthForm', 'MouthForm');
    bindBackendSlider('slCheek', 'CheekPuff'); bindBackendSlider('slPhys', 'PhysStrength');
    bindBackendSlider('slArmR', 'ArmR'); bindBackendSlider('slArmL', 'ArmL');
    document.getElementById('chkTransBrows').addEventListener('change', e => state.transBrows = e.target.checked);
    document.getElementById('chkTransLashes').addEventListener('change', e => state.transLashes = e.target.checked);
    document.getElementById('chkBangShadow').addEventListener('change', e => state.bangShadow = e.target.checked);
    document.getElementById('chkStarry').addEventListener('change', e => state.StarryEyes = e.target.checked ? 1 : 0);
    document.getElementById('chkAutoBlink').addEventListener('change', e => state.autoBlink = e.target.checked);
    document.getElementById('chkWireframe').addEventListener('change', e => state.wireframe = e.target.checked);
    document.getElementById('btnReset').addEventListener('click', () => {{
      state.zoom = 1; state.panX = 0; state.panY = 0;
      document.querySelector('[data-expr="happy"]').click();
    }});

    applyLang('zh');

    // --- 9. 后台小人 (MTAG Talking Chibi Engine & Dialogue) ---
    const chibiState = {{
      charId: currentCharId === 'silver_crown' ? 'silver' : 'pink',
      modelMode: 'api', // 'api' | 'local'
      docked: false,
      talking: false,
      demoTalk: false,
      talkEnvelope: 0,
      mouthOpen: false,
      blinkEnabled: false,
      blinkActive: false,
      blinkTimer: 3.0,
      talkHoldTimer: 0,
      imgs: {{}},
    }};

    for (const [cid, data] of Object.entries(CHIBI_SPRITES)) {{
      chibiState.imgs[cid] = {{}};
      for (const k of ['A', 'B', 'C', 'D']) {{
        if (!data[k]) continue;
        const img = new Image();
        img.src = data[k];
        chibiState.imgs[cid][k] = img;
      }}
    }}

    function renderChibiCanvas(ctx, w, h, t) {{
      ctx.clearRect(0, 0, w, h);
      const set = chibiState.imgs[chibiState.charId];
      if (!set) return;
      let key = 'A';
      if (chibiState.blinkActive) {{
        key = (chibiState.mouthOpen && set.D && set.D.complete) ? 'D' : 'C';
      }} else if (chibiState.mouthOpen) {{
        key = 'B';
      }}
      const img = set[key] || set.A;
      if (!img || !img.complete) return;

      const isTalking = chibiState.talking || state.voiceMouthOverride > parseFloat(document.getElementById('mtagThresh').value || 0.025);
      let sx = 1, sy = 1, rot = 0;

      if (isTalking) {{
        if (document.getElementById('mtagBounce').checked) {{
          const amp = parseFloat(document.getElementById('mtagBounceAmp').value) || 0.03;
          const freq = parseFloat(document.getElementById('mtagBounceFreq').value) || 3;
          const wave = Math.sin(t * Math.PI * 2 * freq);
          sy = 1 + wave * amp;
          sx = 1 - wave * amp * 0.5;
        }}
        if (document.getElementById('mtagRotate').checked) {{
          const rAmp = parseFloat(document.getElementById('mtagRotateAmp').value) || 1;
          rot = Math.sin(t * 7.5) * rAmp * 0.04;
        }}
        if (document.getElementById('mtagZoom').checked) {{
          const zMax = parseFloat(document.getElementById('mtagZoomScale').value) || 1.05;
          const zFreq = parseFloat(document.getElementById('mtagZoomFreq').value) || 3;
          const z = 1 + ((Math.sin(t * Math.PI * 2 * zFreq) + 1) * 0.5) * (zMax - 1);
          sx *= z; sy *= z;
        }}
      }}

      ctx.save();
      const pivBottom = document.getElementById('mtagRotatePivot').value === 'bottom';
      ctx.translate(w * 0.5, pivBottom ? h * 0.94 : h * 0.5);
      ctx.rotate(rot);
      ctx.scale(sx, sy);
      const asp = (img.naturalWidth && img.naturalHeight) ? (img.naturalWidth / img.naturalHeight) : 1;
      const drawH = h * 0.88;
      const drawW = drawH * asp;
      ctx.drawImage(img, -drawW * 0.5, pivBottom ? -drawH * 0.94 : -drawH * 0.5, drawW, drawH);
      ctx.restore();
    }}

    function stepChibi(t, dt) {{
      const thresh = parseFloat(document.getElementById('mtagThresh').value) || 0.025;
      const altFreq = parseFloat(document.getElementById('mtagAltFreq').value) || 4.5;
      const bMin = parseFloat(document.getElementById('mtagBlinkMin').value) || 2;
      const bMax = parseFloat(document.getElementById('mtagBlinkMax').value) || 5;

      // When 眨眼 is enabled: occasionally insert C (闭嘴闭眼) or D (张嘴闭眼) on top of A/B talking
      if (chibiState.blinkEnabled) {{
        chibiState.blinkTimer -= dt;
        if (chibiState.blinkTimer <= 0) {{
          chibiState.blinkHold = (chibiState.blinkHold || 0.18) - dt;
          chibiState.blinkActive = true;
          if (chibiState.blinkHold <= 0) {{
            chibiState.blinkActive = false;
            chibiState.blinkHold = 0.18;
            chibiState.blinkTimer = bMin + Math.random() * Math.max(0.5, bMax - bMin);
          }}
        }} else {{
          chibiState.blinkActive = false;
        }}
      }} else {{
        chibiState.blinkActive = false;
      }}

      // Mouth state with attack (ms) & release (ms)
      const attackSec = (parseFloat(document.getElementById('mtagAttack').value) || 20) / 1000;
      const releaseSec = (parseFloat(document.getElementById('mtagRelease').value) || 120) / 1000;
      const rawVoice = chibiState.demoTalk || state.voiceMouthOverride > thresh || state.ttsActive;
      if (rawVoice) {{
        chibiState.talkHoldTimer = releaseSec;
        chibiState.attackTimer = (chibiState.attackTimer || 0) + dt;
        if (chibiState.attackTimer >= attackSec) chibiState.talking = true;
      }} else {{
        chibiState.attackTimer = 0;
        chibiState.talkHoldTimer = Math.max(0, (chibiState.talkHoldTimer || 0) - dt);
        if (chibiState.talkHoldTimer <= 0) chibiState.talking = false;
      }}

      if (chibiState.talking) {{
        chibiState.mouthOpen = document.getElementById('mtagAlternate').checked
          ? (Math.sin(t * Math.PI * 2 * altFreq) > 0)
          : true;
      }} else {{
        chibiState.mouthOpen = false;
      }}



      const cModal = document.getElementById('chibiCanvas');
      if (document.getElementById('chibiModal').classList.contains('open')) {{
        renderChibiCanvas(cModal.getContext('2d'), cModal.width, cModal.height, t);
      }}
      if (chibiState.docked) {{
        const cDock = document.getElementById('chibiDockCanvas');
        renderChibiCanvas(cDock.getContext('2d'), cDock.width, cDock.height, t);
      }}
    }}

    // Sync initial chibi button active state
    document.querySelectorAll('[data-chibi]').forEach(b => b.classList.toggle('active', b.getAttribute('data-chibi') === chibiState.charId));

    // Chibi UI Listeners
    document.getElementById('btnChibiStudio').addEventListener('click', () => document.getElementById('chibiModal').classList.add('open'));
    document.getElementById('btnCloseChibiModal').addEventListener('click', () => document.getElementById('chibiModal').classList.remove('open'));
    document.getElementById('chibiModal').addEventListener('click', e => {{
      if (e.target.id === 'chibiModal') document.getElementById('chibiModal').classList.remove('open');
    }});
    document.getElementById('btnToggleChibiDock').addEventListener('click', () => {{
      chibiState.docked = !chibiState.docked;
      document.getElementById('chibiDock').style.display = chibiState.docked ? 'block' : 'none';
      document.getElementById('btnToggleChibiDock').classList.toggle('active', chibiState.docked);
    }});
    document.querySelectorAll('[data-chibi]').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('[data-chibi]').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        chibiState.charId = btn.getAttribute('data-chibi');
      }});
    }});
    document.getElementById('btnModelApi').addEventListener('click', () => {{
      chibiState.modelMode = 'api';
      document.getElementById('btnModelApi').classList.add('active');
      document.getElementById('btnModelLocal').classList.remove('active');
      document.getElementById('apiConfigBox').style.display = 'block';
      document.getElementById('localConfigBox').style.display = 'none';
    }});
    document.getElementById('btnModelLocal').addEventListener('click', () => {{
      chibiState.modelMode = 'local';
      document.getElementById('btnModelLocal').classList.add('active');
      document.getElementById('btnModelApi').classList.remove('active');
      document.getElementById('localConfigBox').style.display = 'block';
      document.getElementById('apiConfigBox').style.display = 'none';
    }});
    document.getElementById('localModelFile').addEventListener('change', e => {{
      const f = e.target.files?.[0];
      if (!f) return;
      document.getElementById('localModelStatus').textContent = '已挂载本地模型: ' + f.name;
      showToast('已挂载本地模型: ' + f.name);
    }});

    async function chibiSpeakAndReply(userMsg) {{
      const box = document.getElementById('chibiReplyBox');
      const dockB = document.getElementById('chibiDockBubble');
      box.textContent = '思考中...';
      let reply = '';
      const persona = chibiState.charId === 'pink' ? 'Pink Demon（调皮可爱的暗夜酒吧女仆）' : 'Silver Crown（优雅温柔的银冠少女）';

      if (chibiState.modelMode === 'api') {{
        const url = (document.getElementById('apiEndpoint').value || '').trim();
        const key = (document.getElementById('apiKeyInput').value || '').trim();
        const model = (document.getElementById('apiModelName').value || 'gpt-4o-mini').trim();
        if (url && key) {{
          try {{
            const res = await fetch(url, {{
              method: 'POST',
              headers: {{ 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key }},
              body: JSON.stringify({{
                model,
                messages: [
                  {{ role: 'system', content: `你是${{persona}}，请用简短可爱的二次元口吻回复。` }},
                  {{ role: 'user', content: userMsg }}
                ]
              }})
            }});
            const data = await res.json();
            reply = data.choices?.[0]?.message?.content || '';
          }} catch (err) {{}}
        }}
      }} else {{
        const localUrl = (document.getElementById('localEndpoint').value || '').trim();
        if (localUrl) {{
          try {{
            const res = await fetch(localUrl, {{
              method: 'POST',
              headers: {{ 'Content-Type': 'application/json' }},
              body: JSON.stringify({{ model: 'local', prompt: userMsg, stream: false }})
            }});
            const data = await res.json();
            reply = data.response || data.message?.content || '';
          }} catch (err) {{}}
        }}
      }}

      if (!reply) {{
        reply = chibiState.charId === 'pink'
          ? `哼哼~ 听到你说「${{userMsg}}」啦！今晚暗夜酒吧特调已经准备好咯♪`
          : `收到你的消息「${{userMsg}}」~ 我会一直在舞台上陪着你的！`;
      }}

      box.textContent = reply;
      dockB.textContent = reply;
      // Trigger Voice TTS / Audio lip-sync
      document.getElementById('ttsInput').value = reply;
      document.getElementById('btnTtsSpeak').click();
    }}

    document.getElementById('btnChibiBlink').addEventListener('click', () => {{
      chibiState.blinkEnabled = !chibiState.blinkEnabled;
      document.getElementById('btnChibiBlink').classList.toggle('active', chibiState.blinkEnabled);
    }});



    document.getElementById('btnChibiSend').addEventListener('click', () => {{
      const inp = document.getElementById('chibiChatInput');
      const txt = (inp.value || '').trim() || '你好呀！';
      inp.value = '';
      chibiSpeakAndReply(txt);
    }});

    requestAnimationFrame(tick);
    </script>
    </body>
    </html>
    """

    with open(OUT_HTML, "w") as f:
        f.write(html)

    print(f"Wrote {OUT_HTML} ({os.path.getsize(OUT_HTML) / 1024:.1f} KB)")
