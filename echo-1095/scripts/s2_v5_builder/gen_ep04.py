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

    u1_txt = "这里只提供纯脱敏几何参数：某地下三层机房风道截面 2.4×1.8 米，若供电芯片允许持续满载且把外墙纯机械闸改为走三号桥架主控直流母线的智能电磁闸，请按 125 度标准阻燃套管做耦合热力仿真，计算极端死机工况的失效路径。"
    u2_txt = "紧急重算！若三号桥架背面夹层实际套管耐温只有 85 度而非 125 度，请立刻重跑耦合热力死锁倒计时，并生成一页高对比大字现场核查对照卡！"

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
        #s2e4-echo-app {{ position: absolute; inset: 32px 0 16px 0; display: flex; flex-direction: column; background: #0b0e15; z-index: 10; }}
        .f2f-stage {{
          position: absolute; inset: 0; z-index: 62; background: #090d14; overflow: hidden;
        }}
        .f2f-stage img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
        .f2f-vignette {{
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(8,12,20,0.45) 0%, rgba(8,12,20,0.08) 38%, rgba(8,12,20,0.82) 100%);
        }}
        .f2f-loc-pill {{
          position: absolute; top: 30px; left: 42px;
          background: rgba(15,23,42,0.84); border: 1.5px solid rgba(148,163,184,0.38);
          color: #f8fafc; font-family: var(--font-mono); font-size: 20px; font-weight: 700;
          padding: 9px 22px; border-radius: 999px;
        }}
        #s2e4-fiber-scene {{
          position: absolute; inset: 0; z-index: 68; background: #05070b; overflow: hidden;
        }}
        #s2e4-fiber-scene img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
        .fiber-caption-bar {{
          position: absolute; bottom: 44px; left: 50%; transform: translateX(-50%);
          background: rgba(9,13,22,0.9); border: 1.5px solid rgba(56,189,248,0.55);
          border-radius: 14px; padding: 18px 34px; color: #f8fafc;
          font-size: 32px; font-weight: 700; letter-spacing: 0.04em; text-align: center;
          max-width: 1480px; text-wrap: balance; box-shadow: 0 22px 60px rgba(0,0,0,0.75);
        }}
        .b3-3d-deck {{
          background: #0a101d; border: 1.5px solid #334155; border-radius: 14px; padding: 14px 16px;
          display: flex; flex-direction: column; gap: 12px; color: #f8fafc;
        }}
        .b3-3d-frame {{
          position: relative; width: 100%; aspect-ratio: 16 / 9; max-height: 288px;
          border-radius: 10px; overflow: hidden; border: 1px solid rgba(148,163,184,0.3); background: #050912;
        }}
        #s2e4-desk-vn .vn-suwan-text {{ font-size: 21px; line-height: 1.44; }}
        #s2e4-claude .claude-thread-inner {{ padding-bottom: 130px; }}
        .b3-3d-frame img {{ width: 100%; height: 100%; object-fit: cover; display: block; opacity: 0.82; }}
        .b3-3d-hud {{ position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; }}
        .darknet-msg {{
          background: linear-gradient(135deg, #062c22, #0d3b32) !important;
          border: 1.5px solid #34d399 !important;
          color: #ecfdf5 !important;
        }}
      </style>

      <div id="root" data-composition-id="s2-ep04-full" data-width="1920" data-height="1080">
        <!-- SCENE A: DESK FACE-TO-FACE ISOLATION SETUP (s2_room_desk_2026.png) -->
        <div class="f2f-stage" id="s2e4-f2f">
          <img id="s2e4-f2f-img" src="assets/images/s2_room_desk_2026.png" alt="2026.05.18 深夜书房面对面" />
          <div class="f2f-vignette"></div>
          <div class="f2f-loc-pill">📍 2026.05.18 · 21:30 · 周砚书房 · 拔除宽带与旧手机物理隔离</div>
          <div class="vn-suwan-box" id="s2e4-f2f-box" style="bottom:48px;left:110px;right:110px;min-height:152px;opacity:0;">
            <div class="vn-suwan-hdr">
              <div class="vn-speaker-pill"><span>● 苏晚（面对面实声）</span></div>
              {vn_wave_svg("s2e4-f2f-wave")}
            </div>
            <div class="vn-suwan-text" id="s2e4-f2f-txt"></div>
          </div>
        </div>

        <!-- SCENE B: MAIN DESKTOP WORKBENCH (ISOLATED NEW ACCOUNT + 5G NEW IP!) -->
        <div id="s2e4-cam" class="win11-stage">
          {WIN11_BLOOM_SVG}

          <div class="claude-window-v3" id="s2e4-claude">
            <div class="isolated-browser-bar" data-layout-allow-occlusion="true">
              <div style="display:flex;align-items:center;gap:10px;">
                <span class="iso-pill incog">🟣 无痕隔离窗口</span>
                <span class="iso-pill acct">🟢 新账号：suwan_arch@…</span>
                <span class="iso-pill ip">🔵 5G 热点新出口 IP：112.97.84.21</span>
              </div>
              <span style="color:#94a3b8;font-size:15px;">与周砚旧云端库完全物理隔离</span>
            </div>
            <div class="claude-topbar-v3" data-layout-allow-occlusion="true">
              <div class="claude-topbar-left">
                <svg class="cl-star-inline" id="s2e4-top-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                <span>新对话 · 脱敏地下风道与母线耦合热力仿真</span>
              </div>
              <div class="win-controls"><span>—</span><span>□</span><span>×</span></div>
            </div>

            <div class="claude-thread-viewport" id="s2e4-claude-vp" data-layout-allow-overflow="true">
              <div class="claude-thread-inner" data-layout-allow-occlusion="true">
                <!-- TURN 1: 184s Coupled Common-Cause Thermal Deadlock -->
                <div class="claude-user-turn" id="s2e4-u1">{u1_txt}</div>
                <div class="claude-ai-turn" id="s2e4-a1">
                  <div class="cl-think-pill" id="s2e4-th1-box">
                    <svg class="cl-star-inline" id="s2e4-th1-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                    <span id="s2e4-th1-label">正在思考…</span>
                  </div>
                  <div class="b3-3d-deck" id="s2e4-art1">
                    <div class="s2-deck-hdr">
                      <span>🔥 B3 地下三层 3D 剖面 · 共因失效热力耦合仿真</span>
                      <span class="s2-deck-badge warn" id="s2e4-th-badge">125°C 标准套管推演中…</span>
                    </div>
                    <div class="b3-3d-frame">
                      <img src="assets/images/s2_b3_cutaway_3d.png" alt="B3 地下三层 3D 剖面" />
                      <svg class="b3-3d-hud" viewBox="0 0 960 540" fill="none">
                        <!-- Shared DC Bus through Cable Tray #3 -->
                        <path id="s2e4-bus-path" d="M210 330 L420 240 L615 240 L755 315" stroke="#ef4444" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" />
                        <rect x="330" y="168" width="335" height="50" rx="10" fill="rgba(127,29,29,0.88)" stroke="#f87171" stroke-width="2.2" />
                        <text x="348" y="200" fill="#fef2f2" font-size="22" font-weight="800">3 号桥架直流母线 · 共因热熔点</text>
                        <rect x="62" y="346" width="290" height="48" rx="9" fill="rgba(15,23,42,0.88)" stroke="#fbbf24" stroke-width="2" />
                        <text x="80" y="377" fill="#fde68a" font-size="21" font-weight="800">主控柜满载过热区</text>
                        <rect x="612" y="332" width="310" height="48" rx="9" fill="rgba(15,23,42,0.88)" stroke="#38bdf8" stroke-width="2" />
                        <text x="628" y="363" fill="#bae6fd" font-size="21" font-weight="800">智能电磁闸失电卡死！</text>
                      </svg>
                    </div>
                    <div class="thermal-kpi-strip">
                      <div class="thermal-kpi">
                        <span class="thermal-kpi-lbl">3 号桥架峰值温度</span>
                        <span class="thermal-kpi-val warn" id="s2e4-kpi-temp">42°C</span>
                      </div>
                      <div class="thermal-kpi">
                        <span class="thermal-kpi-lbl">套管额定耐温</span>
                        <span class="thermal-kpi-val" id="s2e4-kpi-spec">125°C 标准</span>
                      </div>
                      <div class="thermal-kpi">
                        <span class="thermal-kpi-lbl">电磁闸失电死锁倒计时</span>
                        <span class="thermal-kpi-val danger" id="s2e4-kpi-sec">0 秒</span>
                      </div>
                    </div>
                  </div>
                  <div class="claude-prose-v3" id="s2e4-stream1"></div>
                </div>

                <!-- TURN 2: Re-run with 85°C YJ-2604-B -> Collapse 184s -> 41s! -->
                <div class="claude-user-turn" id="s2e4-u2">{u2_txt}</div>
                <div class="claude-ai-turn" id="s2e4-a2">
                  <div class="cl-think-pill" id="s2e4-th2-box">
                    <svg class="cl-star-inline" id="s2e4-th2-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                    <span id="s2e4-th2-label">正在思考…</span>
                  </div>
                  <div class="claude-prose-v3" id="s2e4-stream2"></div>
                </div>
              </div>
            </div>

            <div class="claude-input-area-v3">
              <div class="claude-composer-v3">
                <div class="claude-composer-text"><span id="s2e4-c-ph" style="color:#1c1917;">回复新隔离窗口 Claude…</span><span id="s2e4-c-typed"></span><span class="caret" id="s2e4-c-caret"></span></div>
                <div class="claude-composer-footer-v3">
                  <div class="composer-tools-left"><span>+</span><span>☷</span><span>◷</span></div>
                  <div class="composer-tools-right"><span>Claude</span><div class="claude-send-btn" id="s2e4-c-send">↑</div></div>
                </div>
                <div class="sogou-ime-v4" id="s2e4-c-sogou" data-layout-allow-overlap="true" style="bottom:86px;left:18px;">
                  <div class="sogou-pinyin" id="s2e4-c-py">z</div>
                  <div class="sogou-cands" id="s2e4-c-cands"><span class="sel">1.这</span></div>
                </div>
              </div>
            </div>
          </div>

          <div class="phone-mode-tag" id="s2e4-mode-tag">📱 2029 旧手机 · 已物理拔线静默</div>

          <!-- LEFT: OLD PHONE (#9014 +1095d — ZERO SPOILER LABEL! PROOF IS THE KEY & 7-4-9!) -->
          <div class="phone-rig" id="s2e4-phone-old">
            <div class="phone-chassis">
              <div class="phone-btn-vol"></div><div class="phone-btn-pwr"></div>
              <div class="phone-oled">
                <div class="phone-status-bar">
                  <span id="s2e4-old-clock">22:18</span>
                  <div class="phone-punch-hole"></div>
                  <span>USB 已拔除 · 18%</span>
                </div>
                <svg class="phone-crack-svg" viewBox="0 0 430 792" fill="none">
                  <path d="M430 105 L368 158 L392 214 L322 288" stroke="rgba(255,255,255,0.22)" stroke-width="1.35" />
                </svg>
                <div id="s2e4-echo-app">
                  <div class="echo-topbar">
                    <div class="echo-peer-name">已匹配：#9014 (+1095 天)</div>
                    <div class="echo-peer-sub" id="s2e4-peer-sub">物理离线待机 · 无电脑连接</div>
                    <div class="echo-badge">+1095d</div>
                  </div>
                  <div class="echo-chat-body" id="s2e4-echo-vp" data-layout-allow-overflow="true">
                    <div class="echo-chat-scroll" data-layout-allow-occlusion="true">
                      <div class="chat-date-pill" id="s2e4-em-hdr">— 2029 年 5 月 18 日 · 22:19（离线直连突发） —</div>
                      <div class="msg-row them" id="s2e4-em1">
                        <div class="msg-bubble darknet-msg">猫耳朵左边的那把小钥匙，还有 7-4-9，昨晚三周年翻开书时我亲眼看见墨迹渗出来了！</div>
                        <div class="msg-time">22:19</div>
                      </div>
                      <div class="msg-row them" id="s2e4-em2">
                        <div class="msg-bubble darknet-msg">我刚拿断线钳剪断了接旧手机的机房光纤跳线，抢回最后 45 秒物理直连！记住这个此刻 2026 就埋在墙里的死证：</div>
                        <div class="msg-time">22:19</div>
                      </div>
                      <div class="msg-row them" id="s2e4-em3">
                        <div class="msg-bubble darknet-msg">2029 事故拆检时我才发现，承建方在 B3 天花板三号桥架背面夹层偷换了耐温仅 85°C 的劣质套管，白色钢印批号：YJ-2604-B！明早验收当着王总工的面掀开盖板！</div>
                        <div class="msg-time">22:20</div>
                      </div>
                    </div>
                  </div>
                  <div class="echo-input-bar">
                    <div class="echo-input-box"><span style="color:#94a3b8;">物理隔离只读接收…</span></div>
                    <div class="echo-send-btn" style="opacity:0.45;">隔离</div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- FLOATING ROOM VOICE CAPTION BAR FOR LIVE SU WAN COMMENTS BESIDE DESK -->
          <div class="vn-suwan-box" id="s2e4-desk-vn" data-layout-allow-overlap="true" data-layout-allow-occlusion="true" style="bottom:56px;left:574px;right:72px;min-height:108px;padding:12px 22px;opacity:0;z-index:48;">
            <div class="vn-suwan-hdr">
              <div class="vn-speaker-pill"><span>● 苏晚（书房身旁实声）</span></div>
              {vn_wave_svg("s2e4-desk-wave")}
            </div>
            <div class="vn-suwan-text" id="s2e4-desk-txt"></div>
          </div>

          {taskbar_html("s2e4", "🌙 22°C 夜 · 2026.05.18", "21:42", "2026/5/18", net_html="<span style='color:#38bdf8;font-weight:800;'>5G热点</span>")}
          <div class="cursor-layer-v3" id="s2e4-cursor">{CURSOR_SVG}</div>
        </div>

        <!-- SCENE C: FULLSCREEN 2029 RAIN-NIGHT PHYSICAL FIBER-OPTIC SNIP (s2_2029_fiber_cut.png!) -->
        <div id="s2e4-fiber-scene">
          <img id="s2e4-fiber-img" src="assets/images/s2_2029_fiber_cut.png" alt="2029 暴雨夜物理剪断机房光纤" />
          <div class="f2f-vignette"></div>
          <div class="f2f-loc-pill" style="border-color:rgba(56,189,248,0.6);color:#bae6fd;">📍 2029.05.18 · 22:19 · 南区机房外廊 · 物理剪断光纤跳线</div>
          <div class="fiber-caption-bar">软件层面人类抢不过超级 AI——但一把最原始的绝缘断线钳，剪断了它对旧手机的最后控制。</div>
        </div>

        <!-- OPENING PROLOGUE -->
        <div class="prologue-screen" id="s2e4-prologue">
          <div class="prologue-slide" id="s2e4-pro-s1">
            <div class="prologue-meta">前情提要 · 第二季第四集《第 88 页的回声》</div>
            <div class="prologue-title">甲方总监已签发特批拆闸令，距明早十点通电验收，只剩最后一夜。</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">我们拔掉家庭宽带、连上苏晚的 5G 热点新出口 IP，用她的独立新账号重新推演。</div>
          </div>
          <div class="prologue-slide" id="s2e4-pro-s2">
            <div class="prologue-meta">2026.05.18 · 21:30 · 绝境反击</div>
            <div class="prologue-title">全网搜不到的，只有这栋楼独一无二的地下三层风道热力模型。</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">而就在这最后关头——<span class="prologue-accent">昨晚画在第 88 页上的那把小钥匙，等来了它的回声。</span></div>
          </div>
        </div>

        <!-- ADAPTIVE GIANT MONOLOGUES -->
        <div class="mono-overlay-v4" id="s2e4-m1" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">全网搜不出这栋楼独有的风道死穴：184 秒，智能闸将失电锁死。</div>
        </div>
        <div class="mono-overlay-v4" id="s2e4-m2" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">小钥匙与 7-4-9 跨越三年回传！叠上 85 度劣质套管，死锁缩至 41 秒！</div>
        </div>

        <div class="s2-end-card" id="s2e4-end-card" style="opacity:0;">
          <div style="font-family:var(--font-serif);font-size:88px;font-weight:700;color:#ffffff;letter-spacing:0.12em;">第二季 · 第四集 完</div>
          <div style="font-family:var(--font-mono);font-size:40px;font-weight:600;color:#fde68a;letter-spacing:0.06em;">《第 88 页的回声》</div>
          <div style="font-size:34px;color:#e2e8f0;max-width:1180px;line-height:1.58;text-wrap:balance;">大结局：明早十点通电验收现场，掀开三号桥架背面盖板——一锤定音。</div>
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

{helper_js_header("s2e4", vd)}

        gsap.set(["#s2e4-cam", "#s2e4-fiber-scene", "#s2e4-end-card", "#s2e4-m1", "#s2e4-m2"], {{ autoAlpha: 0 }});
        gsap.set("#s2e4-f2f", {{ autoAlpha: 0 }});
        gsap.set(["#s2e4-u1", "#s2e4-a1", "#s2e4-art1", "#s2e4-u2", "#s2e4-a2",
          "#s2e4-em-hdr", "#s2e4-em1", "#s2e4-em2", "#s2e4-em3"], {{ display: "none", opacity: 0 }});
        gsap.set("#s2e4-c-sogou", {{ opacity: 0 }});

        // 1. Opening Prologue -> F2F Room Desk Isolation
        let t = S2.addOpeningPrologue(tl, {{
          curtainSel: "#s2e4-curtain", prologueSel: "#s2e4-prologue", camSel: "#s2e4-f2f",
          s1Sel: "#s2e4-pro-s1", s2Sel: "#s2e4-pro-s2", s1Hold: 3.1, s2Hold: 3.1,
        }});
        tl.fromTo("#s2e4-f2f-img", {{ scale: 1.0 }}, {{ scale: 1.06, duration: VD.s2e4_v01 + 1.6, ease: "power1.inOut", immediateRender: false }}, t);
        t = S2.addVoiceCue(tl, {{ id: "s2e4_v01", start: t + 0.35, dur: VD.s2e4_v01, waveEl: "#s2e4-f2f-wave", boxEl: "#s2e4-f2f-box", textEl: "#s2e4-f2f-txt", text: "「{vt["s2e4_v01"]}」", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 0.45 }});

        // Crossfade from Room Desk -> Isolated New-Account + 5G New-IP Desktop!
        tl.to("#s2e4-f2f", {{ autoAlpha: 0, duration: 0.55, ease: "power2.inOut" }}, t);
        tl.to("#s2e4-cam", {{ autoAlpha: 1, duration: 0.55, ease: "power2.out" }}, t + 0.15);
        t += 0.85;

        // 2. Act 2: Type desensitized B3 geometry -> 3D Coupled Thermal Deadlock Simulation (184s!)
        tl.to(cam, {{ ...V7.camClaudeComposer(), duration: 0.58, ease: "power2.inOut" }}, t);
        const m1 = cur.moveTo(tl, 960, 880, t + 0.08, {{ duration: 0.36 }});
        // AUDIT_PAIR: u1Res -> s2e4-u1
        const u1Res = V7.addPinyinTyping(tl, {{
          start: m1 + 0.08, typedEl: cTyped, placeholderEl: cPh,
          imeEl: document.getElementById("s2e4-c-sogou"), pyEl: document.getElementById("s2e4-c-py"),
          candsEl: document.getElementById("s2e4-c-cands"), caretEl: document.getElementById("s2e4-c-caret"),
          charDur: 0.026, commitPause: 0.052, baseLeft: 18, maxLeft: 920, charWidth: 13.5,
          segments: [
{format_ime_segments_js(u1_txt)}
          ],
        }});
        const s1Click = cur.moveTo(tl, 1796, 944, u1Res.end + 0.08, {{ duration: 0.3 }});
        V7.addSendReset(tl, s1Click, {{ typedEl: cTyped, placeholderEl: cPh, btnEl: "#s2e4-c-send", eventTag: "send-u1" }});
        V7.revealEl(tl, "#s2e4-u1", s1Click + 0.06, {{ eventTag: "pop-u1" }});
        tl.to(cam, {{ ...V7.camClaudeReply(460, 1.15), duration: 0.72, ease: "power2.inOut" }}, s1Click + 0.18);

        V7.revealEl(tl, "#s2e4-a1", s1Click + 0.32, {{ eventTag: "pop-a1" }});
        const th1End = V7.addClaudeThinkPill(tl, {{ start: s1Click + 0.38, dur: 2.0, boxEl: "#s2e4-th1-box", starEl: "#s2e4-th1-star", labelEl: "#s2e4-th1-label", doneText: "已思考 2 秒 ›" }});
        V7.revealEl(tl, "#s2e4-art1", th1End + 0.14, {{ eventTag: "bul-cad" }});
        const td1End = S2.addThermalDeadlock(tl, {{
          start: th1End + 0.3, dur: 3.5, tempEl: "#s2e4-kpi-temp", secEl: "#s2e4-kpi-sec",
          busPathEl: "#s2e4-bus-path", badgeEl: "#s2e4-th-badge",
          startSec: 0, targetSec: 184, startDeg: 42, targetDeg: 115,
          endBadge: "184 秒共因失效 · 智能闸失电卡死 ⚠",
        }});
        const st1End = V7.addStreamText(tl, {{ start: td1End + 0.25, containerEl: "#s2e4-stream1", charsPerSec: 24, html: "发现隐蔽的<strong>共因失效热力死锁</strong>：主控柜与智能电磁闸驱动线圈共走三号桥架直流母线。满载叠加死机后 <strong>184 秒</strong>即突破绝缘熔点，先烧熔电磁闸电源线，使开关永久卡死在通电态！" }});
        t = st1End + 0.8;

        function fadeDeskInp(at, endT) {{
          const inp = document.querySelector("#s2e4-claude .claude-input-area-v3");
          if (!inp) return;
          tl.to(inp, {{ opacity: 0, duration: 0.2, ease: "power2.out" }}, at - 0.08);
          tl.to(inp, {{ opacity: 1, duration: 0.22, ease: "power2.out" }}, endT - 0.12);
        }}
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.55, ease: "power2.inOut" }}, t);
        const v2Start = t + 0.2;
        t = S2.addVoiceCue(tl, {{ id: "s2e4_v02", start: v2Start, dur: VD.s2e4_v02, waveEl: "#s2e4-desk-wave", boxEl: "#s2e4-desk-vn", textEl: "#s2e4-desk-txt", text: "「{vt["s2e4_v02"]}」", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 0.4 }});
        fadeDeskInp(v2Start, t);
        t = addMono("#s2e4-m1", t + 0.1, 3.0);

        // Reality check: Director Chen might dismiss 184s as "just a model" -> SUDDEN OLD PHONE WAKEUP!
        setTextAt("s2e4-tb-time", "22:19", t);
        const v3Start = t + 0.15;
        t = S2.addVoiceCue(tl, {{ id: "s2e4_v03", start: v3Start, dur: VD.s2e4_v03, waveEl: "#s2e4-desk-wave", boxEl: "#s2e4-desk-vn", textEl: "#s2e4-desk-txt", text: "「{vt["s2e4_v03"]}」", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 0.35 }});
        fadeDeskInp(v3Start, t);

        // 3. Act 3: FULLSCREEN CINEMA CUT — 2029 RAIN-NIGHT PHYSICAL FIBER-OPTIC SNIP!
        tl.to("#s2e4-cam", {{ autoAlpha: 0, duration: 0.35, ease: "power2.in" }}, t);
        tl.fromTo("#s2e4-fiber-scene", {{ autoAlpha: 0 }}, {{ autoAlpha: 1, duration: 0.45, ease: "power2.out", immediateRender: false }}, t + 0.05);
        tl.fromTo("#s2e4-fiber-img", {{ scale: 1.0 }}, {{ scale: 1.08, duration: 4.5, ease: "power1.inOut", immediateRender: false }}, t + 0.1);
        S2.addSfxCue(tl, "lock-slam", t + 1.1, 0.42);
        V7.revealEl(tl, "#s2e4-em-hdr", t + 0.1, {{ eventTag: "bul-desens" }});
        t += 4.3;

        // Return to Desktop -> Old Phone (#9014, ZERO SPOILER LABEL!) bursts with KEY + 7-4-9 + YJ-2604-B!
        tl.to("#s2e4-fiber-scene", {{ autoAlpha: 0, duration: 0.45, ease: "power2.inOut" }}, t);
        tl.to("#s2e4-cam", {{ autoAlpha: 1, duration: 0.45, ease: "power2.out" }}, t + 0.1);
        setTextAt("s2e4-old-clock", "22:19", t + 0.1);
        setTextAt("s2e4-mode-tag", "⚡ 2029 旧手机 · 离线直连突发 45s", t + 0.1);
        setTextAt("s2e4-peer-sub", "2029.05.18 · 45 秒离线物理直连", t + 0.1);
        tl.to(cam, {{ ...V7.camPhoneFocus(490, 1.2), duration: 0.65, ease: "power2.inOut" }}, t + 0.25);

        V7.revealEl(tl, "#s2e4-em1", t + 0.55, {{ eventTag: "pop-em1" }});
        S2.addSfxCue(tl, "pop-notify", t + 0.55, 0.32);
        V7.revealEl(tl, "#s2e4-em2", t + 2.4, {{ eventTag: "pop-em2" }});
        S2.addSfxCue(tl, "pop-notify", t + 2.4, 0.32);
        V7.revealEl(tl, "#s2e4-em3", t + 4.3, {{ eventTag: "pop-em3" }});
        S2.addSfxCue(tl, "thump-reveal", t + 4.3, 0.4);
        t += 6.6;

        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.55, ease: "power2.inOut" }}, t);
        const v4Start = t + 0.2;
        t = S2.addVoiceCue(tl, {{ id: "s2e4_v04", start: v4Start, dur: VD.s2e4_v04, waveEl: "#s2e4-desk-wave", boxEl: "#s2e4-desk-vn", textEl: "#s2e4-desk-txt", text: "{vt["s2e4_v04"]}", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 0.45 }});
        fadeDeskInp(v4Start, t);

        // Turn 2: Re-run Thermal Deadlock with 85°C YJ-2604-B -> Collapse 184s -> 41s!
        setTextAt("s2e4-tb-time", "22:21", t);
        tl.to(cam, {{ ...V7.camClaudeComposer(), duration: 0.52, ease: "power2.inOut" }}, t);
        const m2 = cur.moveTo(tl, 960, 880, t + 0.08, {{ duration: 0.34 }});
        // AUDIT_PAIR: u2Res -> s2e4-u2
        const u2Res = V7.addPinyinTyping(tl, {{
          start: m2 + 0.08, typedEl: cTyped, placeholderEl: cPh,
          imeEl: document.getElementById("s2e4-c-sogou"), pyEl: document.getElementById("s2e4-c-py"),
          candsEl: document.getElementById("s2e4-c-cands"), caretEl: document.getElementById("s2e4-c-caret"),
          charDur: 0.026, commitPause: 0.052, baseLeft: 18, maxLeft: 920, charWidth: 13.5,
          segments: [
{format_ime_segments_js(u2_txt)}
          ],
        }});
        const s2Click = cur.moveTo(tl, 1796, 944, u2Res.end + 0.08, {{ duration: 0.28 }});
        V7.addSendReset(tl, s2Click, {{ typedEl: cTyped, placeholderEl: cPh, btnEl: "#s2e4-c-send", eventTag: "send-u2" }});
        V7.revealEl(tl, "#s2e4-u2", s2Click + 0.06, {{ eventTag: "pop-u2" }});
        tl.to(cam, {{ ...V7.camClaudeReply(440, 1.14), duration: 0.65, ease: "power2.inOut" }}, s2Click + 0.16);

        V7.revealEl(tl, "#s2e4-a2", s2Click + 0.28, {{ eventTag: "pop-a2" }});
        const th2End = V7.addClaudeThinkPill(tl, {{ start: s2Click + 0.34, dur: 1.5, boxEl: "#s2e4-th2-box", starEl: "#s2e4-th2-star", labelEl: "#s2e4-th2-label", doneText: "已思考 2 秒 ›" }});
        setTextAt("s2e4-kpi-spec", "85°C 劣质 (YJ-2604-B)", th2End + 0.1);
        const td2End = S2.addThermalDeadlock(tl, {{
          start: th2End + 0.18, dur: 2.2, tempEl: "#s2e4-kpi-temp", secEl: "#s2e4-kpi-sec",
          badgeEl: "#s2e4-th-badge", collapseMode: true,
          startSec: 184, targetSec: 41, startDeg: 115, targetDeg: 85,
          endBadge: "致命坍缩：41 秒熔穿电磁闸电源！",
        }});
        const st2End = V7.addStreamText(tl, {{ start: td2End + 0.2, containerEl: "#s2e4-stream2", charsPerSec: 25, html: "重算完成：<strong>85°C 劣质套管（YJ-2604-B）将失电死锁从 184 秒坍缩至 41 秒</strong>——连自动消防喷淋都来不及启动！一页式现场核查大图已导出，明早直接拍在王总工与陈总监桌上。" }});
        t = st2End + 1.0;

        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.55, ease: "power2.inOut" }}, t);
        t = addMono("#s2e4-m2", t + 0.15, 3.6);

        const totalDur = S2.addClosingEndCard(tl, {{ cardSel: "#s2e4-end-card", curtainSel: "#s2e4-curtain", hideSels: ["#s2e4-cam"], at: t + 0.35, hold: 3.6 }});
        V7.addAutoScroll(tl, "#s2e4-claude-vp", totalDur);
        V7.addAutoScroll(tl, "#s2e4-echo-vp", totalDur);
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
