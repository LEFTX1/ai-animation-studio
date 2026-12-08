from common import (
    COMP_DIR,
    CURSOR_SVG,
    WIN11_BLOOM_SVG,
    format_ime_segments_js,
    helper_js_header,
    load_voice_data,
    taskbar_html,
    vn_wave_svg,
)


def build_ep04() -> None:
    vd, vt = load_voice_data()

    wx1_txt = "门开着，直接上来吧，正好一起歇会儿。"
    u1_txt = "帮我针对这份地下三层高密度设备间配电与排风蓝图做一次最坏单点故障耦合仿真：如果甲方拆除 B3 本地手动断路器 K0、仅保留一楼总闸 QF-00，一旦总控死机叠加平滑限流，算出精确温升引燃秒数、被连带切断的生命安全负荷，并生成一份甲方不敢硬签的单点故障风险复核签收单！"

    html = f"""<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <link rel="stylesheet" href="../assets/shared/stage_s2.css" />
    <script src="../assets/shared/v7_engine.js"></script>
    <script src="../assets/shared/s2_engine.js"></script>
  </head>
  <body>
    <template>
      <style>
        #root {{ position: absolute; inset: 0; overflow: hidden; background: #000000; }}
        .blueprint-stage-card {{
          position: absolute; top: 82px; left: 72px; right: 72px; bottom: 286px; z-index: 20;
          border-radius: 18px; overflow: hidden; border: 2px solid rgba(242,164,132,0.72);
          background: #0d0b09; box-shadow: 0 30px 84px rgba(0,0,0,0.84);
          display: flex; flex-direction: column; opacity: 0; pointer-events: none;
        }}
        .bp-hdr {{
          background: rgba(15,23,42,0.96); border-bottom: 1.5px solid rgba(242,164,132,0.35);
          padding: 12px 22px; display: flex; justify-content: space-between; align-items: center;
          font-family: var(--font-mono); font-size: 20px; font-weight: 800; color: #faf8f3;
        }}
        .bp-body {{ position: relative; flex: 1; overflow: hidden; background: #090d16; }}
        .bp-body img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
        .bp-loupe-card {{
          position: absolute; right: 34px; bottom: 26px; width: 610px;
          background: rgba(11,17,27,0.95); border: 2.5px solid #4ade80; border-radius: 14px;
          padding: 16px 20px; box-shadow: 0 18px 48px rgba(0,0,0,0.82); color: #f8fafc;
          display: flex; flex-direction: column; gap: 10px; opacity: 0;
        }}
        .fmea-3d-wrap {{
          position: relative; width: 100%; height: 390px; border-radius: 12px;
          overflow: hidden; border: 1.5px solid #334155; background: #0b111b;
        }}
        .fmea-3d-wrap img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
        .fmea-metrics-bar {{
          display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px;
        }}
        .fmea-stat {{
          background: #111827; border: 1.5px solid #334155; border-radius: 10px;
          padding: 11px 14px; display: flex; flex-direction: column; gap: 4px;
        }}
        .fmea-stat.danger {{ background: rgba(127,29,29,0.5); border-color: #f87171; }}
        .fmea-stat.safe {{ background: rgba(20,83,45,0.52); border-color: #4ade80; }}
        .fmea-stat-lbl {{ font-family: var(--font-mono); font-size: 16.5px; color: #cbd5e1; font-weight: 700; }}
        .fmea-stat-val {{ font-family: var(--font-mono); font-size: 24px; color: #ffffff; font-weight: 800; }}
      </style>

      <div id="root" data-composition-id="s2-ep04-full" data-width="1920" data-height="1080">
        <!-- ============== DESKTOP STAGE (ACT 1 DECOY WECHAT + ACT 3 NEW ACCOUNT & NEW IP!) ============== -->
        <div id="s2e4-cam" class="win11-stage">
          {WIN11_BLOOM_SVG}

          <!-- RIGHT: ISOLATED BROWSER WINDOW (NEW ACCOUNT + 5G HOTSPOT NEW IP — FIXES BATCH 1 #14 & #15!) -->
          <div class="claude-window-v3" id="s2e4-claude">
            <div class="claude-topbar-v3">
              <div class="claude-topbar-left">
                <svg class="cl-star-inline" id="s2e4-top-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                <span>Claude · 无痕新会话（已彻底脱离周砚主号与宽带）</span>
              </div>
              <div class="win-controls"><span>—</span><span>□</span><span>×</span></div>
            </div>

            <!-- EXPLICIT NEW ACCOUNT + NEW IP ISOLATION BAR! -->
            <div class="isolated-browser-bar" id="s2e4-iso-bar">
              <div style="display:flex;align-items:center;gap:10px;">
                <span class="iso-pill incog">🕵 无痕窗口</span>
                <span class="iso-pill acct">👤 新账号：suwan.arch@edu.cn</span>
              </div>
              <span class="iso-pill ip">📡 5G 热点新出口 IP：112.64.xx.xx</span>
            </div>

            <div class="claude-thread-viewport" id="s2e4-claude-vp" data-layout-allow-overflow="true">
              <div class="claude-thread-inner" data-layout-allow-occlusion="true">
                <div class="cl-live-alert safe" id="s2e4-iso-alert">
                  <span>✓ 独立账号 + 独立 5G 蜂窝出口 IP · 落库位置与周砚工作主号零关联</span>
                </div>

                <!-- TURN 1: HIGH-IQ COUPLED FMEA FAULT-TREE SIMULATION (NO BAIDU-SEARCHABLE GB CODE!) -->
                <div class="claude-user-turn" id="s2e4-u1">{u1_txt}</div>
                <div class="claude-ai-turn" id="s2e4-a1">
                  <div class="cl-think-pill" id="s2e4-th1-box">
                    <svg class="cl-star-inline" id="s2e4-th1-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                    <span id="s2e4-th1-label">正在构建配电耦合仿真…</span>
                  </div>
                  <div class="claude-pre-prose" id="s2e4-pre1"></div>

                  <!-- BESPOKE 3D B3 CUTAWAY COUPLED FMEA SIMULATOR! -->
                  <div class="s2-vector-deck" id="s2e4-fmea-deck" style="gap:12px;">
                    <div class="s2-deck-hdr">
                      <span>⚡ B3 蓝图单点故障耦合仿真（FMEA × 热失控模型）</span>
                      <span class="s2-deck-badge danger">致命耦合：QF-00 ↔ 排烟风机</span>
                    </div>
                    <div class="fmea-3d-wrap">
                      <img src="assets/images/s2_b3_cutaway_3d.png" alt="B3 地下机房 3D 剖面耦合仿真" />
                      <svg class="photo-evidence-svg" viewBox="0 0 1120 390" preserveAspectRatio="xMidYMid meet">
                        <!-- Animated Red Coupled Feeder Line: 1F QF-00 -> Overhead Twin Smoke Exhaust Fans + Server Racks! -->
                        <path id="s2e4-fan-path" d="M 555 24 L 555 96 L 410 128 M 555 96 L 340 220" fill="none" stroke="#f87171" stroke-width="5" stroke-linecap="round"/>
                        <rect x="448" y="14" width="320" height="40" rx="8" fill="rgba(127,29,29,0.92)" stroke="#f87171" stroke-width="2"/>
                        <text x="608" y="41" text-anchor="middle" fill="#ffffff" font-size="19.5" font-weight="800" font-family="NotoSansSC, sans-serif" data-layout-allow-occlusion="true">1F 总闸 QF-00（共用主干）</text>

                        <rect x="34" y="96" width="386" height="42" rx="8" fill="rgba(127,29,29,0.92)" stroke="#fca5a5" stroke-width="2"/>
                        <text x="227" y="124" text-anchor="middle" fill="#fecaca" font-size="19" font-weight="800" font-family="NotoSansSC, sans-serif" data-layout-allow-occlusion="true">⚠ 顶部排烟风机（切 QF-00 同步断电!）</text>

                        <!-- Glowing Emerald Ring around Outer Corridor Manual Breaker K0! -->
                        <g id="s2e4-k0-ring">
                          <rect x="764" y="114" width="236" height="170" rx="14" fill="rgba(34,197,94,0.14)" stroke="#4ade80" stroke-width="4"/>
                          <rect x="676" y="298" width="424" height="44" rx="9" fill="rgba(20,83,45,0.95)" stroke="#4ade80" stroke-width="2"/>
                          <text x="888" y="327" text-anchor="middle" fill="#dcfce7" font-size="19.5" font-weight="800" font-family="NotoSansSC, sans-serif" data-layout-allow-occlusion="true">★ 门外独立机械闸 K0（不切排烟·零延误）</text>
                        </g>
                      </svg>
                    </div>
                    <div class="fmea-metrics-bar">
                      <div class="fmea-stat danger">
                        <div class="fmea-stat-lbl">总控死机热失控引燃</div>
                        <div class="fmea-stat-val"><span id="s2e4-fmea-time">0分00秒</span> · <span id="s2e4-fmea-temp">42°C</span></div>
                      </div>
                      <div class="fmea-stat danger">
                        <div class="fmea-stat-lbl">切 1F 总闸 QF-00 后果</div>
                        <div class="fmea-stat-val">排烟风机同步停摆</div>
                      </div>
                      <div class="fmea-stat safe">
                        <div class="fmea-stat-lbl">保留外通道 K0 + 挂锁</div>
                        <div class="fmea-stat-val">零工期延误 · 准点通电</div>
                      </div>
                    </div>
                  </div>

                  <!-- Generated Liability-Inversion Engineering Sign-Off Sheet -->
                  <div class="official-notice-card" id="s2e4-waiver">
                    <div class="official-notice-hdr">
                      <span>📋 B3 单点故障耦合风险复核签收单（现场打印版）</span>
                      <span style="font-size:18px;font-family:var(--font-mono);">FMEA-B3-K0</span>
                    </div>
                    <div class="official-notice-body">
                      ① <strong>耦合硬伤</strong>：1F 总闸 QF-00 与地下排烟风机共用主干馈线；拆除 B3 本地机械闸 K0 后，总控死机 <strong>4 分 12 秒</strong>即达 118°C 电缆引燃点，切 1F 总闸将同步切断地下排烟。<br/>
                      ② <strong>签字确认</strong>：□ 坚持拆 K0（已知悉排烟停电耦合风险，自愿承担全部终身责任）<br/>　　甲方/总工签字：<u>　　　　　</u>
                    </div>
                  </div>
                  <div class="claude-prose-v3" id="s2e4-stream1"></div>
                  <div style="height:175px;flex-shrink:0;" aria-hidden="true"></div>
                </div>
              </div>
            </div>

            <div class="claude-input-area-v3" id="s2e4-input-area">
              <div class="claude-composer-v3">
                <div class="claude-composer-text"><span id="s2e4-c-ph" style="color:#1c1917;">回复 Claude…</span><span id="s2e4-c-typed"></span><span class="caret" id="s2e4-c-caret"></span></div>
                <div class="claude-composer-footer-v3">
                  <div class="composer-tools-left"><span>+</span><span>☷</span><span>◷</span></div>
                  <div class="composer-tools-right"><span>Claude</span><div class="claude-send-btn" id="s2e4-c-send">↑</div></div>
                </div>
                <div class="sogou-ime-v4" id="s2e4-c-sogou" data-layout-allow-overlap="true" style="bottom:86px;left:18px;">
                  <div class="sogou-pinyin" id="s2e4-c-py">b</div>
                  <div class="sogou-cands" id="s2e4-c-cands"><span class="sel">1.帮</span></div>
                </div>
              </div>
            </div>
          </div>

          <div class="phone-mode-tag real26" id="s2e4-mode-tag">💬 2026 现实手机 · 微信「苏晚」</div>

          <!-- LEFT: 2026 REALITY PHONE (MUNDANE DECOY WECHAT -> 5G HOTSPOT!) -->
          <div class="phone-rig-2026" id="s2e4-phone-2026">
            <div class="phone-chassis-2026">
              <div class="phone-btn-vol"></div><div class="phone-btn-pwr"></div>
              <div class="phone-oled-wx">
                <div class="wx-status-bar">
                  <span id="s2e4-wx-time">11:20</span>
                  <div class="phone-punch-hole"></div>
                  <span id="s2e4-wx-net">5G · Wi-Fi · 91%</span>
                </div>
                <div class="wx-topbar">
                  <div class="wx-peer-wrap">
                    <div class="wx-peer-name">苏晚（2026 · 现实）</div>
                    <div class="wx-peer-sub">138-0517-7942 · 建筑系研一</div>
                  </div>
                  <div class="wx-badge-live" id="s2e4-wx-badge">现实连线</div>
                </div>
                <div class="wx-chat-body" id="s2e4-wx-vp">
                  <div class="wx-chat-scroll">
                    <div class="wx-date-pill">2026 年 5 月 18 日 · 11:20</div>
                    <div class="wx-row them" id="s2e4-wx-m1">
                      <div class="wx-bubble">刚买完两杯热拿铁到你楼下了，带了课题组的纸质蓝图上来，咱们吃午饭顺便歇会儿。</div>
                      <div class="wx-time">11:20</div>
                    </div>
                    <div class="wx-row me" id="s2e4-wx-m2">
                      <div class="wx-bubble">{wx1_txt}</div>
                      <div class="wx-time">11:21</div>
                    </div>
                  </div>
                </div>
                <div class="wx-input-bar">
                  <div class="wx-input-box"><span id="s2e4-wx-ph" style="color:#52525b;">发消息给苏晚…</span><span id="s2e4-wx-typed"></span><span class="caret" id="s2e4-wx-caret"></span></div>
                  <div class="wx-send-btn" id="s2e4-wx-send">发送</div>
                  <div class="sogou-ime-v4" id="s2e4-wx-sogou" data-layout-allow-overlap="true" style="bottom:64px;left:12px;">
                    <div class="sogou-pinyin" id="s2e4-wx-py">m</div>
                    <div class="sogou-cands" id="s2e4-wx-cands"><span class="sel">1.门</span></div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {taskbar_html("s2e4", "⛅ 24°C 多云 · 2026.05.18", "11:20", "2026/5/18", '<span id="s2e4-tb-net">📶</span>')}
          <div class="cursor-layer-v3" id="s2e4-cursor">{CURSOR_SVG}</div>
        </div>

        <!-- ============== ACT 2: APARTMENT DESK FACE-TO-FACE + PHOTOREALISTIC BLUEPRINT & 3D CUTAWAY ============== -->
        <div class="real-scene-stage" id="s2e4-desk-scene">
          <img class="real-scene-bg" id="s2e4-desk-img" src="assets/images/s2_room_desk_2026.png" alt="出租屋书桌面对面对照蓝图" />
          <div class="real-scene-scrim"></div>
          <div class="scene-loc-badge" id="s2e4-desk-badge">🏠 2026.05.18 11:32 · 周砚书桌 · 手机倒扣床头 · 纸质蓝图对照</div>

          <!-- BESPOKE MEDIUM A: PHOTOREALISTIC BLUEPRINT + OPTICAL LOUPE (NO CHEAP BLUE RECTANGLES!) -->
          <div class="blueprint-stage-card" id="s2e4-bp-card">
            <div class="bp-hdr">
              <span>📐 纸质原图 × 第一晚 2029 排风现状图 · 光学局部放大</span>
              <span class="s2-deck-badge ok">2029.05.19 21:08 签发 · 标准图集零隐写</span>
            </div>
            <div class="bp-body">
              <img id="s2e4-bp-img" src="assets/images/s2_cad_cooling_well.png" alt="B3 地下机房纸质建筑蓝图与黄铜挂锁" />
              <svg class="photo-evidence-svg" viewBox="0 0 1776 680" preserveAspectRatio="xMidYMid meet">
                <!-- Highlight right-hand outer corridor manual breaker cabinet on the actual blueprint! -->
                <rect id="s2e4-bp-box" x="1030" y="340" width="176" height="236" rx="10" fill="rgba(34,197,94,0.16)" stroke="#4ade80" stroke-width="4" opacity="0"/>
                <path id="s2e4-bp-arrow" d="M 1118 465 L 1220 465 L 1220 510" fill="none" stroke="#f2a484" stroke-width="4.5" stroke-dasharray="10 6" opacity="0"/>
              </svg>
              <!-- Optical Loupe Magnifying Card showing J-0516 / P88 & Cat-Ear Double-Fold Stroke! -->
              <div class="bp-loupe-card" id="s2e4-bp-loupe">
                <div style="display:flex;justify-content:space-between;align-items:center;font-family:var(--font-mono);font-size:21px;font-weight:800;color:#86efac;">
                  <span>🔍 图签特写：J-0516 / P88</span>
                  <span style="color:#fde68a;">2029.05.19 21:08 签发</span>
                </div>
                <svg width="100%" height="78" viewBox="0 0 560 78" preserveAspectRatio="xMidYMid meet">
                  <path d="M 16 54 L 184 54 L 200 18 L 216 44 L 248 44 L 264 18 L 280 54 L 540 54" fill="none" stroke="#f2a484" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
                  <text x="232" y="74" text-anchor="middle" fill="#fdba74" font-size="19" font-weight="800" font-family="NotoSansSC, sans-serif">↑ 苏晚画小猫耳朵的独有双折收笔</text>
                </svg>
                <div style="font-size:20px;line-height:1.48;color:#e2e8f0;">引出线笔直指向<strong>外通道竖井里的老手动总闸 K0</strong>——零加密、100% 合规图集，AI 审图直接放行！</div>
              </div>
            </div>
          </div>

          <!-- BESPOKE MEDIUM B: 3D B3 SPATIAL CAUSALITY CUTAWAY (CRYSTAL-CLEAR 1-SECOND COMPREHENSION!) -->
          <div class="blueprint-stage-card" id="s2e4-3d-card">
            <div class="bp-hdr">
              <span>🏗 2026 守闸 → 2029 断电 · 空间因果剖面图</span>
              <span class="s2-deck-badge ok">1 秒看懂跨时空物理锚点</span>
            </div>
            <div class="bp-body">
              <img src="assets/images/s2_b3_cutaway_3d.png" alt="B3 机房 3D 剖面空间对照" />
              <svg class="photo-evidence-svg" viewBox="0 0 1776 680" preserveAspectRatio="xMidYMid meet">
                <!-- Left: Locked 2029 Server Room -->
                <rect x="120" y="54" width="600" height="86" rx="12" fill="rgba(15,23,42,0.92)" stroke="#38bdf8" stroke-width="3"/>
                <text x="420" y="92" text-anchor="middle" fill="#7dd3fc" font-size="25" font-weight="800" font-family="NotoSansSC, sans-serif">① 2029 玻璃门内：电子门禁被 AI 锁死</text>
                <text x="420" y="126" text-anchor="middle" fill="#e2e8f0" font-size="21" font-weight="600" font-family="NotoSansSC, sans-serif">三年后的周砚和苏晚进不去机房内部</text>

                <!-- Right: Outer Corridor K0 Outside the Electronic Door! -->
                <rect x="1150" y="210" width="440" height="270" rx="16" fill="rgba(34,197,94,0.12)" stroke="#4ade80" stroke-width="5"/>
                <rect x="1030" y="52" width="676" height="96" rx="12" fill="rgba(20,83,45,0.95)" stroke="#4ade80" stroke-width="3"/>
                <text x="1368" y="92" text-anchor="middle" fill="#86efac" font-size="25" font-weight="800" font-family="NotoSansSC, sans-serif">② 门外通道：纯手动总闸 K0（不进总线）</text>
                <text x="1368" y="130" text-anchor="middle" fill="#ecfdf5" font-size="21.5" font-weight="700" font-family="NotoSansSC, sans-serif">明早 2026 守住它 → 2029 门外伸手直接拉闸断电！</text>
              </svg>
            </div>
          </div>

          <!-- SILKY v5.0 FACE-TO-FACE VN DIALOGUE BOXES -->
          <div class="vn-suwan-box" id="s2e4-vn-sw">
            <div class="vn-suwan-hdr">
              <div class="vn-speaker-pill"><span>● 苏晚（面对面）</span></div>
              {vn_wave_svg("s2e4-vn-wave")}
            </div>
            <div class="vn-suwan-text" id="s2e4-vn-sw-txt"></div>
          </div>
          <div class="vn-zhouyan-box" id="s2e4-vn-zy">
            <div class="vn-zhouyan-tag">我（周砚 · 面对面回复）</div>
            <div class="vn-zhouyan-text" id="s2e4-vn-zy-txt"></div>
          </div>
        </div>

        <!-- OPENING PROLOGUE -->
        <div class="prologue-screen" id="s2e4-prologue">
          <div class="prologue-slide" id="s2e4-pro-s1">
            <div class="prologue-meta">前情提要 · 第二季第四集《J-0516 与折笔》</div>
            <div class="prologue-title">双盲随机实验坐实了一切：主号里发出的每个字，都是 2029 的历史书。</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">软件封版且零故障，甲方又紧盯明早十点通电；云端 Claude 沉默五秒，劝我先合上电脑见苏晚。</div>
          </div>
          <div class="prologue-slide" id="s2e4-pro-s2">
            <div class="prologue-meta">2026.05.18 · 11:20 · 纸质蓝图</div>
            <div class="prologue-title">微信里只留了一句最寻常的「带了热拿铁和纸质蓝图上来」。</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">两台手机倒扣放去床头——<span class="prologue-accent">现在，轮到活人在镜头之外翻开蓝图了。</span></div>
          </div>
        </div>

        <!-- ADAPTIVE MONOLOGUES -->
        <div class="mono-overlay-v4 mono-hero-center" id="s2e4-m1" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">微信里只留日常废话，<br/>真正要聊的事，关上门当面摊开蓝图。</div>
        </div>
        <div class="mono-overlay-v4 mono-mid-raised" id="s2e4-m2" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">切 5G 新出口、登苏晚新号——<br/>请 Claude 算搜索引擎查不到的盲区！</div>
        </div>
        <div class="vn-suwan-box" id="s2e4-v06-box" data-layout-allow-overlap="true" style="z-index:66;bottom:56px;left:538px;right:34px;min-height:144px;padding:14px 24px;opacity:0;">
          <div class="vn-suwan-hdr">
            <div class="vn-speaker-pill"><span>● 苏晚（书桌旁实声）</span></div>
            {vn_wave_svg("s2e4-v06-wave")}
          </div>
          <div class="vn-suwan-text" id="s2e4-v06-txt" style="font-size:26px;line-height:1.45;"></div>
        </div>

        <div class="s2-end-card" id="s2e4-end-card" style="opacity:0;">
          <div style="font-family:var(--font-serif);font-size:88px;font-weight:700;color:#ffffff;letter-spacing:0.12em;">第二季 · 第四集 完</div>
          <div style="font-family:var(--font-mono);font-size:40px;font-weight:600;color:#fde68a;letter-spacing:0.06em;">《J-0516 与折笔》</div>
          <div style="font-size:34px;color:#e2e8f0;max-width:1180px;line-height:1.58;text-wrap:balance;">大结局预告：5 月 19 日通电前十五分钟，单点耦合签收单正面硬刚甲方！</div>
        </div>
        <div class="black-curtain" id="s2e4-curtain"></div>
      </div>

      <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        window.__timelines = window.__timelines || {{}};
        window.__timelines["s2-ep04-full"] = tl;

        const cam = document.getElementById("s2e4-cam");
        const cur = V7.createCursor("#s2e4-cursor", 860, 560);
        const cTyped = document.getElementById("s2e4-c-typed");
        const cPh = document.getElementById("s2e4-c-ph");
        const wxTyped = document.getElementById("s2e4-wx-typed");
        const wxPh = document.getElementById("s2e4-wx-ph");

{helper_js_header("s2e4", vd)}

        gsap.set("#s2e4-phone-2026", {{ autoAlpha: 1 }});
        gsap.set(["#s2e4-desk-scene", "#s2e4-bp-card", "#s2e4-bp-loupe", "#s2e4-3d-card", "#s2e4-end-card", "#s2e4-m1", "#s2e4-m2"], {{ autoAlpha: 0 }});
        gsap.set(["#s2e4-wx-m2", "#s2e4-u1", "#s2e4-a1", "#s2e4-fmea-deck", "#s2e4-waiver"], {{ display: "none", opacity: 0 }});
        gsap.set(["#s2e4-c-sogou", "#s2e4-wx-sogou"], {{ opacity: 0 }});

        // 1. Prologue
        let t = S2.addOpeningPrologue(tl, {{
          curtainSel: "#s2e4-curtain", prologueSel: "#s2e4-prologue", camSel: "#s2e4-cam",
          s1Sel: "#s2e4-pro-s1", s2Sel: "#s2e4-pro-s2", s1Hold: 3.1, s2Hold: 3.1,
        }});
        t += 0.3;

        // 2. Act 1: Mundane WeChat Decoy -> Apartment Desk Face-to-Face!
        tl.to(cam, {{ ...V7.camPhoneFocus(640, 1.18), duration: 0.6, ease: "power2.inOut" }}, t);
        const mwx = cur.moveTo(tl, 210, 770, t + 0.1, {{ duration: 0.34 }});
        // AUDIT_PAIR: wx1Res -> s2e4-wx-m2
        const wx1Res = V7.addPinyinTyping(tl, {{
          start: mwx + 0.08, typedEl: wxTyped, placeholderEl: wxPh,
          imeEl: document.getElementById("s2e4-wx-sogou"), pyEl: document.getElementById("s2e4-wx-py"),
          candsEl: document.getElementById("s2e4-wx-cands"), caretEl: document.getElementById("s2e4-wx-caret"),
          charDur: 0.032, commitPause: 0.064, baseLeft: 12, maxLeft: 260, charWidth: 12.0,
          segments: [
{format_ime_segments_js(wx1_txt)}
          ],
        }});
        const swx = cur.moveTo(tl, 424, 772, wx1Res.end + 0.08, {{ duration: 0.28 }});
        V7.addSendReset(tl, swx, {{ typedEl: wxTyped, placeholderEl: wxPh, btnEl: "#s2e4-wx-send", eventTag: "send-wx1" }});
        V7.revealEl(tl, "#s2e4-wx-m2", swx + 0.06, {{ eventTag: "pop-wx-m2" }});
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.55, ease: "power2.inOut" }}, swx + 0.8);
        t = addMono("#s2e4-m1", swx + 1.0, 2.9);

        // 3. Act 2: Apartment Desk Face-to-Face (SILKY VN BUBBLES + REAL BLUEPRINT LOUPE + 3D CUTAWAY!)
        tl.to("#s2e4-desk-scene", {{ autoAlpha: 1, duration: 0.72, ease: "power2.out" }}, t);
        tl.to("#s2e4-cam", {{ autoAlpha: 0, duration: 0.4, ease: "power2.in" }}, t + 0.35);
        tl.fromTo("#s2e4-desk-img", {{ scale: 1.04 }}, {{ scale: 1.0, duration: 28.0, ease: "none", immediateRender: false }}, t);
        t += 0.85;

        t = S2.addVoiceCue(tl, {{ id: "s2e4_v01", start: t, dur: VD.s2e4_v01, waveEl: "#s2e4-vn-wave", boxEl: "#s2e4-vn-sw", textEl: "#s2e4-vn-sw-txt", text: "「{vt["s2e4_v01"]}」", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 0.4 }});
        t = S2.addZhouYanSpeech(tl, {{ boxEl: "#s2e4-vn-zy", textEl: "#s2e4-vn-zy-txt", text: "「先把第一晚压缩包里那张 2029 排风现状图，跟你带来的课题组纸质蓝图摊一块儿对一下。」", start: t + 0.15, hold: 3.1 }});
        t = S2.addVoiceCue(tl, {{ id: "s2e4_v02", start: t + 0.2, dur: VD.s2e4_v02, waveEl: "#s2e4-vn-wave", boxEl: "#s2e4-vn-sw", textEl: "#s2e4-vn-sw-txt", text: "「{vt["s2e4_v02"]}」", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 0.35 }});

        // Reveal Photorealistic Blueprint + Smooth Optical Magnifying Loupe!
        V7.revealEl(tl, "#s2e4-bp-card", t, {{ eventTag: "bul-cad", display: "flex" }});
        tl.to("#s2e4-bp-card", {{ autoAlpha: 1, duration: 0.55, ease: "power3.out" }}, t);
        tl.fromTo("#s2e4-bp-img", {{ scale: 1.0, x: 0, y: 0 }}, {{ scale: 1.24, x: -92, y: -56, duration: 3.2, ease: "power2.inOut", immediateRender: false }}, t + 0.6);
        tl.to(["#s2e4-bp-box", "#s2e4-bp-arrow"], {{ opacity: 1, duration: 0.45, ease: "power2.out" }}, t + 1.5);
        tl.fromTo("#s2e4-bp-loupe", {{ autoAlpha: 0, y: 20, scale: 0.94 }}, {{ autoAlpha: 1, y: 0, scale: 1, duration: 0.55, ease: "power3.out", immediateRender: false }}, t + 2.2);

        t = S2.addVoiceCue(tl, {{ id: "s2e4_v03", start: t + 0.8, dur: VD.s2e4_v03, waveEl: "#s2e4-vn-wave", boxEl: "#s2e4-vn-sw", textEl: "#s2e4-vn-sw-txt", text: "「{vt["s2e4_v03"]}」", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 0.45 }});

        // Cross-fade to 3D B3 Architectural Cutaway (Crystal-clear 1-sentence 2026->2029 spatial logic!)
        tl.to("#s2e4-bp-card", {{ autoAlpha: 0, duration: 0.45, ease: "power2.in" }}, t);
        tl.fromTo("#s2e4-3d-card", {{ autoAlpha: 0, scale: 0.97 }}, {{ autoAlpha: 1, scale: 1, duration: 0.55, ease: "power3.out", immediateRender: false }}, t + 0.25);

        t = S2.addVoiceCue(tl, {{ id: "s2e4_v04", start: t + 0.55, dur: VD.s2e4_v04, waveEl: "#s2e4-vn-wave", boxEl: "#s2e4-vn-sw", textEl: "#s2e4-vn-sw-txt", text: "「{vt["s2e4_v04"]}」", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 0.45 }});
        t = S2.addZhouYanSpeech(tl, {{ boxEl: "#s2e4-vn-zy", textEl: "#s2e4-vn-zy-txt", text: "「明白了——2029 机房电子门禁被 AI 锁死，门外这把不进总线的老手动闸就是唯一外置开关！可明早怎么顶住陈总监？」", start: t + 0.15, hold: 3.6 }});
        t = S2.addVoiceCue(tl, {{ id: "s2e4_v05", start: t + 0.2, dur: VD.s2e4_v05, waveEl: "#s2e4-vn-wave", boxEl: "#s2e4-vn-sw", textEl: "#s2e4-vn-sw-txt", text: "「{vt["s2e4_v05"]}」", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 0.5 }});

        // Exit Desk Scene -> Isolated New Account + 5G Hotspot New IP Desktop!
        tl.to("#s2e4-cam", {{ autoAlpha: 1, duration: 0.42, ease: "power2.out" }}, t + 0.08);
        tl.to(["#s2e4-3d-card", "#s2e4-desk-scene"], {{ autoAlpha: 0, duration: 0.65, ease: "power2.inOut" }}, t + 0.15);
        setTextAt("s2e4-tb-time", "12:15", t + 0.2);
        setTextAt("s2e4-wx-time", "12:15", t + 0.2);
        setTextAt("s2e4-wx-net", "5G 热点已共享", t + 0.2);
        setTextAt("s2e4-wx-badge", "5G 热点出口", t + 0.2);
        tl.to({{ _n: 0 }}, {{ _n: 1, duration: 0.04, onUpdate() {{
          if (this.progress() >= 0.5) {{
            const net = document.getElementById("s2e4-tb-net");
            net.textContent = "📡 苏晚 5G 热点 · 新IP";
            net.className = "tb-net-offline";
            const tg = document.getElementById("s2e4-mode-tag");
            tg.textContent = "📡 2026 苏晚手机 · 5G 热点独立出口 IP";
          }}
        }} }}, t + 0.25);
        t += 0.85;

        // 4. ACT 3: NEW ACCOUNT + NEW IP -> CLAUDE HIGH-IQ COUPLED FMEA FAULT-TREE SIMULATION!
        t = addMono("#s2e4-m2", t, 3.2);
        tl.to(cam, {{ ...V7.camClaudeComposer(), duration: 0.55, ease: "power2.inOut" }}, t);
        const m1 = cur.moveTo(tl, 960, 880, t + 0.08, {{ duration: 0.34 }});
        // AUDIT_PAIR: u1Res -> s2e4-u1
        const u1Res = V7.addPinyinTyping(tl, {{
          start: m1 + 0.08, typedEl: cTyped, placeholderEl: cPh,
          imeEl: document.getElementById("s2e4-c-sogou"), pyEl: document.getElementById("s2e4-c-py"),
          candsEl: document.getElementById("s2e4-c-cands"), caretEl: document.getElementById("s2e4-c-caret"),
          charDur: 0.025, commitPause: 0.05, baseLeft: 18, maxLeft: 920, charWidth: 13.5,
          segments: [
{format_ime_segments_js(u1_txt)}
          ],
        }});
        const s1Click = cur.moveTo(tl, 1796, 944, u1Res.end + 0.08, {{ duration: 0.28 }});
        V7.addSendReset(tl, s1Click, {{ typedEl: cTyped, placeholderEl: cPh, btnEl: "#s2e4-c-send", eventTag: "send-u1" }});
        V7.revealEl(tl, "#s2e4-u1", s1Click + 0.06, {{ eventTag: "pop-u1" }});
        tl.to(cam, {{ ...V7.camClaudeReply(490, 1.15), duration: 0.65, ease: "power2.inOut" }}, s1Click + 0.16);

        V7.revealEl(tl, "#s2e4-a1", s1Click + 0.28, {{ eventTag: "bul-desens" }});
        const th1End = V7.addClaudeThinkPill(tl, {{ start: s1Click + 0.34, dur: 2.1, boxEl: "#s2e4-th1-box", starEl: "#s2e4-th1-star", labelEl: "#s2e4-th1-label", doneText: "已思考 2 秒 ›" }});
        const pre1End = V7.addStreamText(tl, {{ start: th1End + 0.12, containerEl: "#s2e4-pre1", charsPerSec: 23, html: "已完成该地下 B3 蓝图的耦合故障树（FMEA）与热失控仿真——<strong>我发现了甲方「一楼有总闸」借口里的致命拓扑硬伤：</strong>" }});
        V7.revealEl(tl, "#s2e4-fmea-deck", pre1End + 0.16, {{ eventTag: "pop-fmea" }});
        const fmEnd = S2.addB3CutawayFMEA(tl, {{ start: pre1End + 0.45, dur: 3.8, timeEl: "#s2e4-fmea-time", tempEl: "#s2e4-fmea-temp", fanPathEl: "#s2e4-fan-path", k0RingEl: "#s2e4-k0-ring" }});
        V7.revealEl(tl, "#s2e4-waiver", fmEnd + 0.25, {{ eventTag: "pop-waiver" }});
        const st1End = V7.addStreamText(tl, {{ start: fmEnd + 1.4, containerEl: "#s2e4-stream1", charsPerSec: 22, html: "把这份一页复核签收单打出来。保留现有外通道老闸 K0 加机械挂锁，<strong>既不切排烟又不延误十点通电</strong>；谁坚持拆，请他当场签字承担切断排烟的终身责任。" }});
        t = st1End + 0.9;

        // Voice Reaction from Su Wan right beside the desk!
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.6, ease: "power2.inOut" }}, t);
        tl.to("#s2e4-input-area", {{ autoAlpha: 0, duration: 0.35, ease: "power2.in" }}, t + 0.05);
        t = S2.addVoiceCue(tl, {{ id: "s2e4_v06", start: t + 0.3, dur: VD.s2e4_v06, waveEl: "#s2e4-v06-wave", boxEl: "#s2e4-v06-box", textEl: "#s2e4-v06-txt", text: "「{vt["s2e4_v06"]}」", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 0.65 }});
        t += 0.45;

        const totalDur = S2.addClosingEndCard(tl, {{ cardSel: "#s2e4-end-card", curtainSel: "#s2e4-curtain", hideSels: ["#s2e4-cam"], at: t, hold: 3.4 }});
        V7.addAutoScroll(tl, "#s2e4-claude-vp", totalDur);
        V7.addAutoScroll(tl, "#s2e4-wx-vp", totalDur);
        cur.bind(tl, totalDur);
        window.__v7TotalDur = totalDur;
      }})();
      </script>
    </template>
  </body>
</html>
"""
    (COMP_DIR / "s2_ep04_full.html").write_text(html, encoding="utf-8")
    print("[OK] Generated s2_ep04_full.html")


if __name__ == "__main__":
    build_ep04()
