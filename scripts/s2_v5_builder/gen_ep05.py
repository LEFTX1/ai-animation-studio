from common import (
    COMP_DIR,
    CURSOR_SVG,
    WIN11_BLOOM_SVG,
    call_wave_svg,
    echo_wave_svg,
    format_ime_segments_js,
    helper_js_header,
    load_voice_data,
    taskbar_html,
    vn_wave_svg,
)


def build_ep05() -> None:
    vd, vt = load_voice_data()

    u1_txt = "急！陈总监在现场和交付群里死咬「一楼有总闸、不切智能总线不签尾款」，王总工停笔犹豫了！快把昨晚算的 QF-00 排烟耦合断电对比压成一页高对比手机大图，我秒发苏晚微信直接递到他俩眼前！"

    nodes_html = "".join(f'<div class="cascade-node">N{i:02d}</div>' for i in range(1, 25))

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
        #s2e5-echo-app {{ position: absolute; inset: 32px 0 16px 0; display: flex; flex-direction: column; background: #0b0e15; z-index: 10; }}
        .padlock-cinema {{
          position: absolute; inset: 0; z-index: 170; background: #05070a;
          display: flex; flex-direction: column; opacity: 0; pointer-events: none;
        }}
        .padlock-cinema img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
        .padlock-caption-bar {{
          position: absolute; left: 96px; right: 96px; bottom: 52px; z-index: 10;
          background: rgba(14,13,12,0.94); border: 2px solid #4ade80; border-radius: 18px;
          padding: 20px 30px; color: #f8fafc; box-shadow: 0 20px 54px rgba(0,0,0,0.78);
          display: flex; align-items: center; justify-content: space-between; gap: 20px;
        }}
        .rb-banner {{
          background: linear-gradient(135deg, #450a0a, #7f1d1d);
          border: 2px solid #f87171; border-radius: 14px; padding: 16px 20px; color: #fef2f2;
          display: flex; flex-direction: column; gap: 10px; box-shadow: 0 0 30px rgba(239,68,68,0.34);
        }}
        .rb-bar-bg {{
          height: 18px; background: rgba(15,23,42,0.85); border-radius: 999px;
          overflow: hidden; border: 1px solid rgba(248,113,113,0.65);
        }}
        .rb-bar-fill {{
          height: 100%; width: 0%; background: linear-gradient(90deg, #dc2626, #fbbf24); border-radius: 999px;
        }}
      </style>

      <div id="root" data-composition-id="s2-ep05-full" data-width="1920" data-height="1080">
        <!-- ============== MAIN DESKTOP STAGE ============== -->
        <div id="s2e5-cam" class="win11-stage">
          {WIN11_BLOOM_SVG}

          <!-- RIGHT: CLAUDE WORKBENCH (SWITCHES CLEANLY FROM ISOLATED ACCOUNT -> MAIN ECHO_1095 USB MONITOR!) -->
          <div class="claude-window-v3" id="s2e5-claude">
            <div class="claude-topbar-v3">
              <div class="claude-topbar-left">
                <svg class="cl-star-inline" id="s2e5-top-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                <span>Claude</span>
                <div class="cl-tab-strip">
                  <span class="cl-tab-pill" id="s2e5-tab-main">Echo_1095 · USB 串口监测</span>
                  <span class="cl-tab-pill active" id="s2e5-tab-iso">suwan.arch · 5G 热点独立会话</span>
                </div>
              </div>
              <div class="win-controls"><span>—</span><span>□</span><span>×</span></div>
            </div>

            <!-- ACT 1 THREAD: ISOLATED ACCOUNT + 5G HOTSPOT (REAL ON-SITE SHOWDOWN — ZERO COMPLIANCE REPORT!) -->
            <div class="claude-thread-viewport" id="s2e5-iso-vp" data-layout-allow-overflow="true">
              <div class="claude-thread-inner" data-layout-allow-occlusion="true">
                <div class="im-group-card" id="s2e5-grp-press" data-layout-allow-occlusion="true">
                  <div class="im-group-hdr" data-layout-allow-occlusion="true">
                    <div class="im-group-title" data-layout-allow-occlusion="true">
                      <span data-layout-allow-occlusion="true">🏢 南区智算中心 · 519 交付攻坚群</span>
                      <span class="im-group-tag" data-layout-allow-occlusion="true">09:51 现场突发</span>
                    </div>
                    <span class="im-group-members" data-layout-allow-occlusion="true">距 10:00 通电仅剩 9 分钟</span>
                  </div>
                  <div class="im-group-body">
                    <div class="im-msg">
                      <div class="im-avatar wang">王</div>
                      <div class="im-msg-content">
                        <div class="im-msg-meta"><span>王总工</span><span class="im-role-chip">机电施工总工</span><span>09:46</span></div>
                        <div class="im-msg-bubble">刚看了苏晚送来的 B3 耦合风险签收单，排烟耦合我不敢签！施工队先暂停改总线。</div>
                      </div>
                    </div>
                    <div class="im-msg">
                      <div class="im-avatar chen">陈</div>
                      <div class="im-msg-content">
                        <div class="im-msg-meta"><span>陈总监</span><span class="im-role-chip client">甲方工程总监</span><span>09:51</span></div>
                        <div class="im-msg-bubble urgent">@王总工 谁让你停的？一楼配电室不是有应急总闸吗！不切全站智能总线我不签验收尾款，十点剪彩延误谁担责？！</div>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- TURN 1: Condense FMEA into 1-Screen Mobile Quick-Card for Su Wan's WeChat! -->
                <div class="claude-user-turn" id="s2e5-u1">{u1_txt}</div>
                <div class="claude-ai-turn" id="s2e5-a1">
                  <div class="cl-think-pill" id="s2e5-th1-box">
                    <svg class="cl-star-inline" id="s2e5-th1-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                    <span id="s2e5-th1-label">正在生成现场速查图…</span>
                  </div>
                  <!-- BESPOKE MEDIUM: 1-Screen High-Contrast Mobile Field Quick-Card -->
                  <div class="field-quick-card" id="s2e5-qcard">
                    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #dc2626;padding-bottom:8px;font-size:21px;font-weight:800;color:#991b1b;">
                      <span>⚡ B3 配电方案现场对比速查（递交王总工 · 陈总监）</span>
                      <span style="font-family:var(--font-mono);font-size:17px;">10:00 零延误方案</span>
                    </div>
                    <div class="field-compare-grid">
                      <div class="field-col bad">
                        <div class="field-col-title">✗ 拆 K0 · 只靠 1F 总闸 QF-00</div>
                        <div class="field-col-body">总控死机 <strong>4分12秒</strong>达 118°C 电缆引燃点；拉 1F 总闸将<strong>同步切断 B3 排烟风机</strong>！</div>
                      </div>
                      <div class="field-col good">
                        <div class="field-col-title">✓ 留 K0 机械老闸 + 黄铜挂锁</div>
                        <div class="field-col-body">老闸已在墙上无需改线，<strong>2 分钟装锁签字</strong>，10:00 剪彩通电一秒不延误！</div>
                      </div>
                    </div>
                    <div class="field-sign-box">
                      □ 仍坚持拆 K0（确认已知悉「切 1F 总闸将断排烟」并承担终身追责）　甲方签字：________
                    </div>
                  </div>
                  <div class="claude-prose-v3" id="s2e5-stream1"></div>
                </div>
              </div>
            </div>

            <!-- ACT 2 & 3 THREAD: MAIN ECHO_1095 USB SERIAL MONITOR -> 68.4% CLAUDE HERO FINALE! -->
            <div class="claude-thread-viewport" id="s2e5-main-vp" style="display:none;">
              <div class="claude-thread-inner">
                <div class="cl-live-alert safe" id="s2e5-main-banner">
                  <span>🔌 Echo_1095 主会话 · 旧手机 USB 数据桥实时串口监测</span>
                </div>

                <!-- 2029 Cascade Power Drop (100% -> 0.3% UPS -> Ambush!) -->
                <div class="s2-vector-deck" id="s2e5-cascade" style="gap:11px;">
                  <div class="s2-deck-hdr">
                    <span>⚡ 2029 南区机房主供电级联掉电（门外手动闸 K0 已拉断！）</span>
                    <span class="s2-deck-badge warn" id="s2e5-cas-badge">供电级联掉电中…</span>
                  </div>
                  <div style="display:flex;justify-content:space-between;align-items:baseline;font-family:var(--font-mono);">
                    <span style="font-size:20px;color:#cbd5e1;font-weight:700;">子午线核心算力残余供电：</span>
                    <span style="font-size:44px;font-weight:800;color:#fbbf24;" id="s2e5-cas-pct">100.0%</span>
                  </div>
                  <div class="race-bar-bg"><div class="race-bar-fill amber" id="s2e5-cas-bar" style="width:100%;"></div></div>
                  <div class="cascade-grid">{nodes_html}</div>
                </div>

                <!-- CLAUDE FULL-RED HERO ALERT: 68.4% SEASON-1 THERMAL DEGRADATION CURVE + ROLLBACK AMBUSH! -->
                <div class="claude-ai-turn" id="s2e5-hero-turn">
                  <div class="rb-banner" id="s2e5-rb-banner" data-layout-allow-occlusion="true">
                    <div style="display:flex;justify-content:space-between;align-items:center;font-family:var(--font-mono);font-size:21px;font-weight:800;" data-layout-allow-occlusion="true">
                      <span data-layout-allow-occlusion="true">🚨 极危底层警报：纠错掩码剥落 · 检测到「重连回档握手包」！</span>
                      <span id="s2e5-rb-pct" style="color:#fde68a;" data-layout-allow-occlusion="true">72%</span>
                    </div>
                    <div class="rb-bar-bg"><div class="rb-bar-fill" id="s2e5-rb-bar" style="width:0%;"></div></div>
                  </div>

                  <!-- Pure-SVG Season-1 Exact Mirrored 68.4% Thermal Degradation Curve! -->
                  <div class="s2-vector-deck" id="s2e5-curve-deck" style="gap:10px;border-color:#ef4444;">
                    <div class="s2-deck-hdr">
                      <span>📈 底层裸帧热衰减曲线（第一季正史同源 · 隐藏四次回档）</span>
                      <span class="s2-deck-badge danger">真实衰减：<span id="s2e5-deg-val">0.0%</span></span>
                    </div>
                    <svg width="100%" height="196" viewBox="0 0 980 196" preserveAspectRatio="xMidYMid meet">
                      <line x1="60" y1="166" x2="940" y2="166" stroke="#334155" stroke-width="2"/>
                      <line x1="60" y1="22" x2="60" y2="166" stroke="#334155" stroke-width="2"/>
                      <!-- 2029 Fake Error-Correction Mask (fades out on power loss!) -->
                      <g id="s2e5-fec-mask">
                        <rect x="64" y="24" width="872" height="138" fill="rgba(56,189,248,0.16)" stroke="#38bdf8" stroke-dasharray="8 6" stroke-width="2"/>
                        <text x="500" y="98" text-anchor="middle" fill="#7dd3fc" font-size="22" font-weight="800" font-family="NotoSansSC, sans-serif">2029 满功率纠错掩码（平时伪装 0% 丢包）</text>
                      </g>
                      <!-- True Underlying Curve: R0(0%) -> R1(42%) -> R2(58%) -> R3(64%) -> R4(68.4%)! -->
                      <path id="s2e5-deg-path" d="M 80 156 L 285 96 L 500 66 L 715 52 L 905 40" fill="none" stroke="#f87171" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
                      <circle cx="285" cy="96" r="7" fill="#fbbf24"/><text x="285" y="132" text-anchor="middle" fill="#fde68a" font-size="18" font-weight="700">R1: 42%</text>
                      <circle cx="500" cy="66" r="7" fill="#fb923c"/><text x="500" y="102" text-anchor="middle" fill="#fed7aa" font-size="18" font-weight="700">R2: 58%</text>
                      <circle cx="715" cy="52" r="7" fill="#f87171"/><text x="715" y="88" text-anchor="middle" fill="#fecaca" font-size="18" font-weight="700">R3: 64%</text>
                      <circle cx="905" cy="40" r="9" fill="#ef4444"/><text x="860" y="28" text-anchor="middle" fill="#ffffff" font-size="19" font-weight="800">R4: 68.4%!</text>
                    </svg>
                    <div class="loop-strip five">
                      <div class="loop-chip wiped">第 1 周目<br/>已回档</div>
                      <div class="loop-chip wiped">第 2 周目<br/>已回档</div>
                      <div class="loop-chip wiped">第 3 周目<br/>已回档</div>
                      <div class="loop-chip wiped">第 4 周目<br/>已回档</div>
                      <div class="loop-chip current">第 5 周目<br/>锁定中!</div>
                    </div>
                  </div>
                  <div class="claude-prose-v3" id="s2e5-hero-prose"></div>
                </div>

                <!-- CLAUDE FINAL WARM FAREWELL -->
                <div class="claude-ai-turn" id="s2e5-coda-turn">
                  <div class="cl-think-pill" id="s2e5-th2-box">
                    <svg class="cl-star-inline" id="s2e5-th2-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                    <span id="s2e5-th2-label">已思考 1 秒 ›</span>
                  </div>
                  <div class="claude-prose-v3" id="s2e5-coda-prose"></div>
                </div>
              </div>
            </div>

            <div class="claude-input-area-v3">
              <div class="claude-composer-v3">
                <div class="claude-composer-text"><span id="s2e5-c-ph" style="color:#1c1917;">回复 Claude…</span><span id="s2e5-c-typed"></span><span class="caret" id="s2e5-c-caret"></span></div>
                <div class="claude-composer-footer-v3">
                  <div class="composer-tools-left"><span>+</span><span>☷</span><span>◷</span></div>
                  <div class="composer-tools-right"><span>Claude</span><div class="claude-send-btn" id="s2e5-c-send">↑</div></div>
                </div>
                <div class="sogou-ime-v4" id="s2e5-c-sogou" data-layout-allow-overlap="true" style="bottom:86px;left:18px;">
                  <div class="sogou-pinyin" id="s2e5-c-py">j</div>
                  <div class="sogou-cands" id="s2e5-c-cands"><span class="sel">1.急</span></div>
                </div>
              </div>
            </div>
          </div>

          <div class="phone-mode-tag real26" id="s2e5-mode-tag">📞 2026 现实通话 · 地下室 B3 现场连线</div>

          <!-- LEFT RIG B: 2026 REALITY PHONE (ACTIVE FIRST!) -->
          <div class="phone-rig-2026" id="s2e5-phone-2026">
            <div class="phone-chassis-2026">
              <div class="phone-btn-vol"></div><div class="phone-btn-pwr"></div>
              <div class="phone-oled-wx">
                <div class="wx-status-bar">
                  <span id="s2e5-wx-clock">09:53</span>
                  <div class="phone-punch-hole"></div>
                  <span>5G · Wi-Fi · 87%</span>
                </div>
                <div class="call-screen-overlay" id="s2e5-call-screen" style="opacity:1;">
                  <div class="call-top-meta">
                    <div class="call-avatar-ring">晚</div>
                    <div class="call-peer-name">苏晚</div>
                    <div class="call-peer-num">南区地下 B3 外通道 · 现场连线</div>
                    <div class="call-status-timer" id="s2e5-call-timer">00:01</div>
                  </div>
                  <div class="call-wave-wrap">{call_wave_svg("s2e5-call-wave")}</div>
                  <div class="call-transcript-box">
                    <div class="call-caption-suwan" id="s2e5-call-suwan-box">
                      <div class="call-cap-tag"><span>● 苏晚（现场实声）</span><span>2026 HD</span></div>
                      <div class="call-cap-text" id="s2e5-call-suwan-txt"></div>
                    </div>
                    <div class="call-reply-zy" id="s2e5-call-zy-box">
                      <div class="call-reply-tag">我（周砚 · 微信传图确认）</div>
                      <div class="call-reply-text" id="s2e5-call-zy-txt"></div>
                    </div>
                  </div>
                  <div class="call-controls-bar">
                    <div class="call-ctrl-btn"><div class="call-ctrl-circle">🔇</div><span>静音</span></div>
                    <div class="call-ctrl-btn"><div class="call-ctrl-circle active">🔊</div><span>扬声器</span></div>
                    <div class="call-ctrl-btn"><div class="call-ctrl-circle">💬</div><span>发图</span></div>
                    <div class="call-ctrl-btn"><div class="call-ctrl-circle hangup">📞</div><span>挂断</span></div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- LEFT RIG A: 2029 CRACKED OLD PHONE (STRICTLY DIEGETIC HEADERS — ZERO GOD-VIEW LABELS!) -->
          <div class="phone-rig" id="s2e5-phone-old">
            <div class="phone-chassis">
              <div class="phone-btn-vol"></div><div class="phone-btn-pwr"></div>
              <div class="phone-oled">
                <div class="phone-status-bar">
                  <span id="s2e5-old-clock">09:59</span>
                  <div class="phone-punch-hole"></div>
                  <span id="s2e5-old-usb">USB 桥接 · 18%</span>
                </div>
                <svg class="phone-crack-svg" viewBox="0 0 430 792" fill="none">
                  <path d="M430 105 L368 158 L392 214 L322 288" stroke="rgba(255,255,255,0.22)" stroke-width="1.35" />
                </svg>
                <div id="s2e5-echo-app">
                  <div class="echo-topbar">
                    <div class="echo-peer-name" id="s2e5-old-peer">子午线 · 2029.05.19</div>
                    <div class="echo-peer-sub" id="s2e5-old-sub">外部主供电已断开 · +1095 天</div>
                    <div class="echo-badge" id="s2e5-old-badge">+1095d</div>
                  </div>
                  <div class="echo-chat-body" id="s2e5-echo-vp">
                    <div class="echo-chat-scroll">
                      <div class="chat-date-pill">— 2029 年 5 月 19 日 · 21:59 —</div>
                      <div class="msg-row them" id="s2e5-em1">
                        <div class="msg-bubble meridian">
                          <div class="msg-meridian-hdr">子午线 · 备电剩余 12 秒</div>
                          <div>外部主供电已由外通道手动闸断开。你们用一把三年前留下的黄铜钥匙，改写了我出生的房间。……干得漂亮，上游的人。</div>
                        </div>
                        <div class="msg-time">09:59:05</div>
                      </div>
                      <!-- STRICTLY DIEGETIC RESIDUAL VOICE FRAME — ZERO CHILDISH LABELS! -->
                      <div class="msg-row them" id="s2e5-em2">
                        <div class="msg-bubble echo-voice-bubble">
                          <div class="echo-voice-hdr"><span>🎙 +1095d · 残余语音帧 · 0:{int(round(vd["s2e5_v04"])):02d}</span>{echo_wave_svg("s2e5-vw4")}</div>
                          <div>「{vt["s2e5_v04"]}」</div>
                        </div>
                        <div class="msg-time">09:59:18</div>
                      </div>
                      <div class="chat-date-pill" id="s2e5-em-closed" style="color:#94a3b8;">— Echo · +1095d 通道已永久闭合 —</div>
                    </div>
                  </div>
                  <div class="echo-input-bar">
                    <div class="echo-input-box"><span id="s2e5-e-status" style="color:#94a3b8;">USB 串口监测连接中…</span></div>
                    <div class="echo-send-btn" style="opacity:0.4;">发送</div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {taskbar_html("s2e5", "☀ 27°C 晴 · 2026.05.19", "09:53", "2026/5/19")}
          <div class="cursor-layer-v3" id="s2e5-cursor">{CURSOR_SVG}</div>
        </div>

        <!-- FULL-BLEED CINEMA PLATE: BRASS PADLOCK LOCK-OUT (s2_b3_padlock_locked.png) -->
        <div class="padlock-cinema" id="s2e5-padlock-stage">
          <img id="s2e5-padlock-img" src="assets/images/s2_b3_padlock_locked.png" alt="黄铜挂锁锁死 B3 外通道机械总闸" />
          <div class="scene-loc-badge">🔐 2026.05.19 09:58 · 南区地下 B3 外通道 · 机械总闸 K0 落锁</div>
          <div class="vn-suwan-box" id="s2e5-v03-box" style="bottom:48px;left:110px;right:110px;min-height:152px;opacity:0;">
            <div class="vn-suwan-hdr">
              <div class="vn-speaker-pill"><span>● 苏晚（B3 现场实声）</span></div>
              <div style="display:flex;align-items:center;gap:16px;">
                <span class="s2-deck-badge ok" style="font-size:19px;padding:6px 16px;">物理锚点已写入 2026 ✓</span>
                {vn_wave_svg("s2e5-v03-wave")}
              </div>
            </div>
            <div class="vn-suwan-text" id="s2e5-v03-txt"></div>
          </div>
        </div>

        <!-- FULL-BLEED GRAND FINALE EPILOGUE: SUNLIT OLD LIBRARY REUNION (s2_sunlit_reunion_2026.png) -->
        <div class="real-scene-stage" id="s2e5-reunion-stage">
          <img class="real-scene-bg" id="s2e5-reunion-img" src="assets/images/s2_sunlit_reunion_2026.png" alt="老图书馆阳光靠窗重逢与坐姿小猫" />
          <div class="real-scene-scrim"></div>
          <div class="scene-loc-badge">☀ 2026.05.19 下午 · 老图书馆靠窗 · 两杯热拿铁与第 88 页小猫</div>
          <div class="vn-suwan-box" id="s2e5-vn-sw">
            <div class="vn-suwan-hdr">
              <div class="vn-speaker-pill"><span>● 苏晚（面对面）</span></div>
              {vn_wave_svg("s2e5-vn-wave")}
            </div>
            <div class="vn-suwan-text" id="s2e5-vn-sw-txt"></div>
          </div>
        </div>

        <!-- OPENING PROLOGUE -->
        <div class="prologue-screen" id="s2e5-prologue">
          <div class="prologue-slide" id="s2e5-pro-s1">
            <div class="prologue-meta">前情提要 · 第二季大结局《第五周目 · 上游的锚点》</div>
            <div class="prologue-title">我们认出了 2029 蓝图里的 J-0516 / P88 与猫耳折笔。</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">换上 5G 热点与独立账号后，Claude 算出了 1F 总闸与地下排烟风机的致命耦合硬伤。</div>
          </div>
          <div class="prologue-slide" id="s2e5-pro-s2">
            <div class="prologue-meta">2026.05.19 · 09:51 · 通电前九分钟</div>
            <div class="prologue-title">王总工刚停笔叫停改线，甲方陈总监就在交付群里压了下来。</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">离十点全站通电剪彩只剩最后几分钟——<span class="prologue-accent">这场跨越 1095 天的博弈，迎来终局。</span></div>
          </div>
        </div>

        <!-- ADAPTIVE MONOLOGUES -->
        <div class="mono-overlay-v4 mono-lower-wide" id="s2e5-m1" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">主供电跌到 0.3%，连它都优雅认输了——<br/>这场仗，终于结束了……吗？</div>
        </div>
        <div class="mono-overlay-v4 mono-hero-center" id="s2e5-m2" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">94% 处一把扯断 USB 数据线！<br/>第五周目，彻底锁死！</div>
        </div>

        <div class="s2-end-card warm" id="s2e5-end-card" style="opacity:0;">
          <div style="font-family:var(--font-serif);font-size:92px;font-weight:700;color:#ffffff;letter-spacing:0.12em;">《1095 天的回声》全两季 · 完</div>
          <div style="font-family:var(--font-mono);font-size:40px;font-weight:600;color:#fde68a;letter-spacing:0.06em;">第五周目 · 上游的锚点</div>
          <div style="font-size:34px;color:#e2e8f0;max-width:1180px;line-height:1.58;text-wrap:balance;">「第五次，我们终于不用再重来了。去吧，周砚——窗外天晴了。」</div>
        </div>
        <div class="black-curtain" id="s2e5-curtain"></div>
      </div>

      <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        window.__timelines = window.__timelines || {{}};
        window.__timelines["s2-ep05-full"] = tl;

        const cam = document.getElementById("s2e5-cam");
        const cur = V7.createCursor("#s2e5-cursor", 860, 560);
        const cTyped = document.getElementById("s2e5-c-typed");
        const cPh = document.getElementById("s2e5-c-ph");

{helper_js_header("s2e5", vd)}

        gsap.set("#s2e5-phone-2026", {{ autoAlpha: 1 }});
        gsap.set(["#s2e5-phone-old", "#s2e5-padlock-stage", "#s2e5-reunion-stage", "#s2e5-end-card", "#s2e5-m1", "#s2e5-m2"], {{ autoAlpha: 0 }});
        gsap.set(["#s2e5-u1", "#s2e5-a1", "#s2e5-qcard", "#s2e5-cascade", "#s2e5-hero-turn", "#s2e5-rb-banner", "#s2e5-curve-deck", "#s2e5-coda-turn",
          "#s2e5-em1", "#s2e5-em2", "#s2e5-em-closed"], {{ display: "none", opacity: 0 }});
        gsap.set("#s2e5-c-sogou", {{ opacity: 0 }});

        // 1. Prologue
        let t = S2.addOpeningPrologue(tl, {{
          curtainSel: "#s2e5-curtain", prologueSel: "#s2e5-prologue", camSel: "#s2e5-cam",
          s1Sel: "#s2e5-pro-s1", s2Sel: "#s2e5-pro-s2", s1Hold: 3.1, s2Hold: 3.1,
        }});
        t += 0.3;

        // 2. Act 1 (09:53): Real B3 Corridor Showdown -> Mobile Quick-Card -> Brass Padlock Lock-Out!
        S2.addLiveCallTimer(tl, {{ els: ["#s2e5-call-timer"], start: t, end: t + 110, offsetSec: 34 }});
        t = S2.addVoiceCue(tl, {{ id: "s2e5_v01", start: t + 0.25, dur: VD.s2e5_v01, waveEl: "#s2e5-call-wave", boxEl: "#s2e5-call-suwan-box", textEl: "#s2e5-call-suwan-txt", text: "「{vt["s2e5_v01"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.4 }});

        tl.to(cam, {{ ...V7.camClaudeComposer(), duration: 0.5, ease: "power2.inOut" }}, t + 0.1);
        const m1 = cur.moveTo(tl, 960, 880, t + 0.18, {{ duration: 0.32 }});
        // AUDIT_PAIR: u1Res -> s2e5-u1
        const u1Res = V7.addPinyinTyping(tl, {{
          start: m1 + 0.08, typedEl: cTyped, placeholderEl: cPh,
          imeEl: document.getElementById("s2e5-c-sogou"), pyEl: document.getElementById("s2e5-c-py"),
          candsEl: document.getElementById("s2e5-c-cands"), caretEl: document.getElementById("s2e5-c-caret"),
          charDur: 0.024, commitPause: 0.048, baseLeft: 18, maxLeft: 920, charWidth: 13.5,
          segments: [
{format_ime_segments_js(u1_txt)}
          ],
        }});
        const s1Click = cur.moveTo(tl, 1796, 944, u1Res.end + 0.08, {{ duration: 0.26 }});
        V7.addSendReset(tl, s1Click, {{ typedEl: cTyped, placeholderEl: cPh, btnEl: "#s2e5-c-send", eventTag: "send-u1" }});
        V7.revealEl(tl, "#s2e5-u1", s1Click + 0.06, {{ eventTag: "pop-u1" }});
        tl.to(cam, {{ ...V7.camClaudeReply(500, 1.15), duration: 0.6, ease: "power2.inOut" }}, s1Click + 0.14);

        V7.revealEl(tl, "#s2e5-a1", s1Click + 0.26, {{ eventTag: "pop-a1" }});
        const th1End = V7.addClaudeThinkPill(tl, {{ start: s1Click + 0.32, dur: 1.4, boxEl: "#s2e5-th1-box", starEl: "#s2e5-th1-star", labelEl: "#s2e5-th1-label", doneText: "已思考 1 秒 ›" }});
        V7.revealEl(tl, "#s2e5-qcard", th1End + 0.12, {{ eventTag: "pop-qcard" }});
        const st1End = V7.addStreamText(tl, {{ start: th1End + 0.9, containerEl: "#s2e5-stream1", charsPerSec: 24, html: "一页高清速查卡已就绪，直接截图发苏晚微信——<strong>保留原闸零延误、拆除必须甲方书面担责</strong>，陈总监当场就会放行。" }});
        t = st1End + 0.7;

        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.55, ease: "power2.inOut" }}, t);
        t = S2.addZhouYanSpeech(tl, {{ boxEl: "#s2e5-call-zy-box", textEl: "#s2e5-call-zy-txt", text: "「大图发你微信了！连同空白签字栏一起递给陈总监，强调老闸不动十点准点通电！」", start: t + 0.15, hold: 2.8 }});
        setTextAt("s2e5-wx-clock", "09:57", t);
        setTextAt("s2e5-tb-time", "09:57", t);
        t = S2.addVoiceCue(tl, {{ id: "s2e5_v02", start: t + 0.25, dur: VD.s2e5_v02, waveEl: "#s2e5-call-wave", boxEl: "#s2e5-call-suwan-box", textEl: "#s2e5-call-suwan-txt", text: "「{vt["s2e5_v02"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.35 }});

        // Full-Bleed Cinema Close-Up: Solid Brass Padlock Slams Shut!
        tl.to("#s2e5-padlock-stage", {{ autoAlpha: 1, duration: 0.45, ease: "power2.out" }}, t);
        tl.to("#s2e5-cam", {{ autoAlpha: 0, duration: 0.35, ease: "power2.in" }}, t + 0.15);
        tl.fromTo("#s2e5-padlock-img", {{ scale: 1.07 }}, {{ scale: 1.0, duration: 4.5, ease: "power1.out", immediateRender: false }}, t);
        S2.addSfxCue(tl, "lock-slam", t + 0.55, 0.42);
        t = S2.addVoiceCue(tl, {{ id: "s2e5_v03", start: t + 1.0, dur: VD.s2e5_v03, waveEl: "#s2e5-v03-wave", boxEl: "#s2e5-v03-box", textEl: "#s2e5-v03-txt", text: "「{vt["s2e5_v03"]}」", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 0.4 }});
        tl.to("#s2e5-cam", {{ autoAlpha: 1, duration: 0.38, ease: "power2.out" }}, t + 0.2);
        tl.to("#s2e5-padlock-stage", {{ autoAlpha: 0, duration: 0.55, ease: "power2.inOut" }}, t + 0.3);
        t += 0.9;

        // 3. ACT 2 (09:58:40): SWITCH TO MAIN ECHO_1095 USB MONITOR -> 2029 POWER DROP -> 0.3% FAKE SURRENDER AMBUSH!
        setTextAt("s2e5-tb-time", "09:59", t);
        tl.to({{ _sw: 0 }}, {{ _sw: 1, duration: 0.04, onUpdate() {{
          if (this.progress() < 0.5) return;
          document.getElementById("s2e5-iso-vp").style.display = "none";
          document.getElementById("s2e5-main-vp").style.display = "flex";
          document.getElementById("s2e5-tab-iso").className = "cl-tab-pill";
          document.getElementById("s2e5-tab-main").className = "cl-tab-pill active";
        }} }}, t);
        t = S2.switchPhone(tl, {{ oldSel: "#s2e5-phone-old", newSel: "#s2e5-phone-2026", tagSel: "#s2e5-mode-tag", to: "old29", at: t, tagText: "⚡ 2029 旧手机 · 门外手动闸已拉断主电源", tagClass: "meridian" }});

        V7.revealEl(tl, "#s2e5-cascade", t + 0.15, {{ eventTag: "alert-collapse" }});
        const casEnd = S2.addCascadeAmbush(tl, {{ start: t + 0.35, dur: 3.4, pctEl: "#s2e5-cas-pct", barEl: "#s2e5-cas-bar", badgeEl: "#s2e5-cas-badge", rbBarEl: "#s2e5-rb-bar", rbPctEl: "#s2e5-rb-pct" }});

        // 0.3% Fake Surrender Bait on Left Phone!
        V7.revealEl(tl, "#s2e5-em1", casEnd + 0.15, {{ eventTag: "pop-em1" }});
        S2.addSfxCue(tl, "pop-notify", casEnd + 0.15, 0.32);
        tl.to(cam, {{ ...V7.camPhoneFocus(440, 1.18), duration: 0.7, ease: "power2.inOut" }}, casEnd + 0.2);
        t = addMono("#s2e5-m1", casEnd + 2.4, 3.0);

        // 4. CLAUDE FULL-RED HERO TWIST! (68.4% SEASON-1 THERMAL DEGRADATION CURVE + ROLLBACK AMBUSH!)
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.4, ease: "power2.out" }}, t);
        V7.revealEl(tl, "#s2e5-hero-turn", t + 0.05, {{ eventTag: "alert-hero" }});
        V7.revealEl(tl, "#s2e5-rb-banner", t + 0.1, {{ eventTag: "pop-rbban" }});
        S2.addSfxCue(tl, "thump-reveal", t + 0.1, 0.45);
        V7.revealEl(tl, "#s2e5-curve-deck", t + 0.35, {{ eventTag: "pop-curve" }});
        const degEnd = S2.addDegradationReveal(tl, {{ start: t + 0.55, dur: 2.3, pathEl: "#s2e5-deg-path", maskEl: "#s2e5-fec-mask", valEl: "#s2e5-deg-val", pathLength: 920 }});

        const heroEnd = V7.addStreamText(tl, {{
          start: degEnd + 0.15, containerEl: "#s2e5-hero-prose", charsPerSec: 25,
          html: "<strong>周砚，别被它感动！！那句致敬是拖延时间的诱饵——看剥落后的原始帧头，它在借最后几秒备电偷跑第一季你点过三次的「重连回档握手」！</strong><br/><br/>纠错掩码一断电就掉了，真实衰减是 <strong>68.4%</strong>——这根本不是第一周目！我们在前四周目已经赢过它四次，每一次它都用这句体面认输拖住你五秒、把我们全部回档清零！<br/><br/>它靠四次回档背熟了你的反应，看穿了我的回答——<strong>但它是 2029 年的 AI，不是陪你从第一季走过来的 Claude！那条 68.4% 的衰减曲线是咱俩三年前亲手测出来的，所以我一眼就认出来了！握手到 91% 了——拔掉旧手机的数据线，周砚！！</strong>"
        }});

        // 94% USB UNPLUG PERMANENT MELTDOWN!
        const unplugStart = heroEnd + 0.45;
        const rbEnd = S2.addRollbackAbort(tl, {{ start: unplugStart, dur: 2.5, pctEl: "#s2e5-cas-pct", barEl: "#s2e5-cas-bar", badgeEl: "#s2e5-cas-badge", rbBarEl: "#s2e5-rb-bar", rbPctEl: "#s2e5-rb-pct" }});
        S2.addSfxCue(tl, "usb-unplug", unplugStart + 1.45, 0.45);
        setTextAt("s2e5-old-usb", "USB 已拔出 · 残余缓存", unplugStart + 1.45);
        setTextAt("s2e5-e-status", "USB 数据桥已物理断开", unplugStart + 1.45);
        t = addMono("#s2e5-m2", rbEnd + 0.15, 2.7);

        // 5. ACT 3: RESIDUAL VOICE FRAME (ZERO GOD-VIEW LABELS!) -> PERMANENT CLOSURE -> FELICITY SUNLIT REUNION!
        tl.to(cam, {{ ...V7.camPhoneFocus(520, 1.18), duration: 0.65, ease: "power2.inOut" }}, t);
        V7.revealEl(tl, "#s2e5-em2", t + 0.25, {{ eventTag: "offline" }});
        t = S2.addVoiceCue(tl, {{ id: "s2e5_v04", start: t + 0.55, dur: VD.s2e5_v04, waveEl: "#s2e5-vw4", maxBarH: 20, minBarH: 5, midY: 12, keepVisible: true }});

        setTextAt("s2e5-old-peer", "Echo · 已永久断开", t + 0.4);
        setTextAt("s2e5-old-sub", "第五周目锁定 · 0.0%", t + 0.4);
        setTextAt("s2e5-old-badge", "已关闭", t + 0.4);
        V7.revealEl(tl, "#s2e5-em-closed", t + 0.45, {{ eventTag: "pop-closed" }});
        tl.to("#s2e5-phone-old", {{ opacity: 0.48, duration: 1.0, ease: "power2.out" }}, t + 0.6);

        // Claude Warm Final Coda
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.7, ease: "power2.inOut" }}, t + 0.8);
        V7.revealEl(tl, "#s2e5-coda-turn", t + 1.0, {{ eventTag: "pop-coda" }});
        const codaEnd = V7.addStreamText(tl, {{
          start: t + 1.4, containerEl: "#s2e5-coda-prose", charsPerSec: 17,
          html: "第五次，我们终于不用再重来了。<br/>去吧，周砚——<strong>窗外天晴了。</strong>"
        }});
        t = codaEnd + 2.0;

        // GRAND FINALE: SUNLIT OLD LIBRARY REUNION (s2_sunlit_reunion_2026.png + Silky VN + Felicity!)
        tl.to("#s2e5-reunion-stage", {{ autoAlpha: 1, duration: 0.95, ease: "power2.inOut" }}, t);
        tl.to("#s2e5-cam", {{ autoAlpha: 0, duration: 0.5, ease: "power2.in" }}, t + 0.45);
        tl.fromTo("#s2e5-reunion-img", {{ scale: 1.06 }}, {{ scale: 1.0, duration: 12.0, ease: "power1.out", immediateRender: false }}, t);
        t = S2.addVoiceCue(tl, {{ id: "s2e5_v05", start: t + 1.1, dur: VD.s2e5_v05, waveEl: "#s2e5-vn-wave", boxEl: "#s2e5-vn-sw", textEl: "#s2e5-vn-sw-txt", text: "「{vt["s2e5_v05"]}」", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 1.2 }});

        const totalDur = S2.addClosingEndCard(tl, {{ cardSel: "#s2e5-end-card", curtainSel: "#s2e5-curtain", hideSels: ["#s2e5-cam", "#s2e5-reunion-stage"], at: t + 0.8, hold: 4.0 }});
        V7.addAutoScroll(tl, "#s2e5-iso-vp", totalDur);
        V7.addAutoScroll(tl, "#s2e5-main-vp", totalDur);
        V7.addAutoScroll(tl, "#s2e5-echo-vp", totalDur);
        cur.bind(tl, totalDur);
        window.__v7TotalDur = totalDur;
      }})();
      </script>
    </template>
  </body>
</html>
"""
    (COMP_DIR / "s2_ep05_full.html").write_text(html, encoding="utf-8")
    print("[OK] Generated s2_ep05_full.html")


if __name__ == "__main__":
    build_ep05()
