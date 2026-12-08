from common import (
    COMP_DIR,
    CURSOR_SVG,
    WIN11_BLOOM_SVG,
    call_wave_svg,
    echo_wave_svg,
    format_ime_segments_js,
    helper_js_header,
    im_desktop_window_html,
    load_voice_data,
    taskbar_html,
    vn_wave_svg,
)


def build_ep05() -> None:
    vd, vt = load_voice_data()

    u1_txt = "现场刚刚掀开三号桥架盖板查实了 YJ-2604-B，王总工当场恢复了外墙纯机械总闸并用红铜挂锁物理锁死！帮我把这台旧手机的 2029 状态波纹监控挂出来。"

    im_msgs_html = """<div class="im-msg" id="s2e5-gm1">
                    <div class="im-avatar wang">王</div>
                    <div class="im-msg-content">
                      <div class="im-msg-meta"><span>王总工</span><span class="im-role-chip lead">消防验收总工</span><span>09:56</span></div>
                      <div class="im-msg-bubble">@全体 现场刚刚掀开三号桥架背面夹层盖板，已当场查实偷换 85°C 劣质套管（钢印 YJ-2604-B）！若拆除纯机械总闸，过载 41 秒即熔断智能开关电源。</div>
                    </div>
                  </div>
                  <div class="im-msg" id="s2e5-gm2">
                    <div class="im-avatar wang">王</div>
                    <div class="im-msg-content">
                      <div class="im-msg-meta"><span>王总工</span><span class="im-role-chip lead">消防验收总工</span><span>09:57</span></div>
                      <div class="im-msg-bubble">现正式下达消防强制整改指令：立刻废除防潮改闸特批令！原位恢复地下三层外墙独立纯机械手拉总闸，加挂实体红铜机械锁闭封条，彻底物理隔离于机房主控总线之外！</div>
                    </div>
                  </div>
                  <div class="im-msg" id="s2e5-gm3">
                    <div class="im-avatar suwan">晚</div>
                    <div class="im-msg-content">
                      <div class="im-msg-meta"><span>苏晚</span><span class="im-role-chip arch">建筑系 · 林教授组</span><span>09:59</span></div>
                      <div class="im-msg-bubble">外墙纯机械总闸已原位复原，红铜机械挂锁与消防双封条 10:00 准点锁闭验收通过！</div>
                    </div>
                  </div>"""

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
        .cinema-plate {{
          position: absolute; inset: 0; z-index: 66; background: #05070b; overflow: hidden;
        }}
        .cinema-plate img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
        .cinema-vignette {{
          position: absolute; inset: 0;
          background: linear-gradient(180deg, rgba(6,10,18,0.42) 0%, rgba(6,10,18,0.06) 42%, rgba(6,10,18,0.82) 100%);
        }}
        .cinema-loc {{
          position: absolute; top: 30px; left: 42px;
          background: rgba(15,23,42,0.86); border: 1.5px solid rgba(251,191,36,0.55);
          color: #fef3c7; font-family: var(--font-mono); font-size: 20px; font-weight: 700;
          padding: 9px 22px; border-radius: 999px;
        }}
        .cinema-cap {{
          position: absolute; bottom: 44px; left: 50%; transform: translateX(-50%);
          background: rgba(9,13,22,0.9); border: 1.5px solid rgba(251,191,36,0.52);
          border-radius: 14px; padding: 18px 34px; color: #f8fafc;
          font-size: 32px; font-weight: 700; letter-spacing: 0.04em; text-align: center;
          max-width: 1480px; text-wrap: balance; box-shadow: 0 22px 60px rgba(0,0,0,0.78);
        }}
        .causal-deck {{
          background: #090e1a; border: 1.5px solid #ca8a04; border-radius: 14px; padding: 16px 18px;
          display: flex; flex-direction: column; gap: 12px; color: #f8fafc;
        }}
        .causal-svg {{
          width: 100%; height: auto; aspect-ratio: 1000 / 290; display: block; border-radius: 10px;
          background: radial-gradient(circle at 50% 50%, #1c1917 0%, #050912 75%);
        }}
        .warm-echo-bubble {{
          background: linear-gradient(135deg, #1f2937, #1e3a3a) !important;
          border: 1.5px solid #fde68a !important;
          color: #fefce8 !important;
        }}
      </style>

      <div id="root" data-composition-id="s2-ep05-full" data-width="1920" data-height="1080">
        <!-- MAIN DESKTOP STAGE -->
        <div id="s2e5-cam" class="win11-stage">
          {WIN11_BLOOM_SVG}

          <!-- RIGHT A: ISOLATED NEW-ACCOUNT CLAUDE WORKBENCH -->
          <div class="claude-window-v3" id="s2e5-claude">
            <div class="isolated-browser-bar" data-layout-allow-occlusion="true">
              <div style="display:flex;align-items:center;gap:10px;">
                <span class="iso-pill incog">🟣 无痕隔离窗口</span>
                <span class="iso-pill acct">🟢 新账号：suwan_arch@…</span>
                <span class="iso-pill ip">🔵 5G 热点新出口 IP：112.97.84.21</span>
              </div>
              <span style="color:#4ade80;font-size:15px;">2026.05.19 · 终局验收</span>
            </div>
            <div class="claude-topbar-v3" data-layout-allow-occlusion="true">
              <div class="claude-topbar-left">
                <svg class="cl-star-inline" id="s2e5-top-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                <span>B3 现场核查与 2029 因果重写监测</span>
              </div>
              <div class="win-controls"><span>—</span><span>□</span><span>×</span></div>
            </div>

            <div class="claude-thread-viewport" id="s2e5-claude-vp" data-layout-allow-overflow="true">
              <div class="claude-thread-inner" data-layout-allow-occlusion="true">
                <!-- Opening High-Contrast Field Quick-Card (41s Meltdown vs Copper Lock!) -->
                <div class="field-quick-card" id="s2e5-field-card">
                  <div style="display:flex;align-items:center;justify-content:space-between;">
                    <span style="font-size:21px;font-weight:800;color:#991b1b;">🚨 B3 地下三层通电前现场核查一页大图</span>
                    <span style="font-family:var(--font-mono);font-size:16px;font-weight:800;background:#fee2e2;color:#991b1b;padding:4px 12px;border-radius:999px;">核查目标：三号桥架背面 · YJ-2604-B</span>
                  </div>
                  <div class="field-compare-grid">
                    <div class="field-col bad">
                      <div class="field-col-title">✗ 拆除纯机械闸改智能总线</div>
                      <div class="field-col-body">三号桥架夹层藏 85°C 劣质套管（批号 YJ-2604-B）→ 过载 <strong>41 秒</strong>烧熔电磁闸电源线，开关彻底卡死通电起火！</div>
                    </div>
                    <div class="field-col good">
                      <div class="field-col-title">✓ 保留外墙纯机械闸 + 红铜锁</div>
                      <div class="field-col-body">完全物理独立于主控总线与三号桥架，零耽误十点通电验收，任何极端失控均可一秒手动断电。</div>
                    </div>
                  </div>
                  <div class="field-sign-box">现场核验动作：电工上梯掀开三号桥架背面夹层盖板，手电核对白字钢印「YJ-2604-B · 85°C」。</div>
                </div>

                <!-- TURN 1: Causal Rewrite Ripple Monitor -->
                <div class="claude-user-turn" id="s2e5-u1">{u1_txt}</div>
                <div class="claude-ai-turn" id="s2e5-a1">
                  <div class="cl-think-pill" id="s2e5-th1-box">
                    <svg class="cl-star-inline" id="s2e5-th1-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                    <span id="s2e5-th1-label">正在思考…</span>
                  </div>
                  <div class="causal-deck" id="s2e5-art1">
                    <div class="s2-deck-hdr">
                      <span>✨ +1095 天跨时空因果重写波纹监测</span>
                      <span class="s2-deck-badge warn" id="s2e5-causal-status">2029.05.19 · 暴雨停电危机状态</span>
                    </div>
                    <svg class="causal-svg" viewBox="0 0 1000 290" fill="none">
                      <line x1="160" y1="145" x2="840" y2="145" stroke="rgba(251,191,36,0.45)" stroke-width="3" stroke-dasharray="10 6" />
                      <rect x="44" y="114" width="216" height="62" rx="12" fill="rgba(180,83,9,0.28)" stroke="#f59e0b" stroke-width="2" />
                      <text x="152" y="142" text-anchor="middle" fill="#fde68a" font-size="18" font-weight="800">2026.05.19 10:00</text>
                      <text x="152" y="164" text-anchor="middle" fill="#fef3c7" font-size="16" font-weight="700">外墙纯机械闸落锁</text>
                      <rect x="740" y="114" width="216" height="62" rx="12" fill="rgba(20,83,45,0.42)" stroke="#4ade80" stroke-width="2" />
                      <text x="848" y="142" text-anchor="middle" fill="#86efac" font-size="18" font-weight="800">2029.05.19 · 晴</text>
                      <text x="848" y="164" text-anchor="middle" fill="#dcfce7" font-size="16" font-weight="700">全站安全 · 危局归零</text>
                      <circle cx="500" cy="145" r="16" fill="#fbbf24" />
                      <circle cx="500" cy="145" r="46" stroke="rgba(251,191,36,0.48)" stroke-width="2.5" fill="none" />
                      <circle cx="500" cy="145" r="88" stroke="rgba(74,222,128,0.34)" stroke-width="2" stroke-dasharray="6 6" fill="none" />
                      <circle class="causal-ripple-ring" cx="500" cy="145" r="22" stroke="#fde68a" stroke-width="4" opacity="0" />
                      <circle class="causal-ripple-ring" cx="500" cy="145" r="22" stroke="#f59e0b" stroke-width="3" opacity="0" />
                      <circle class="causal-ripple-ring" cx="500" cy="145" r="22" stroke="#4ade80" stroke-width="2.5" opacity="0" />
                      <text x="500" y="64" text-anchor="middle" fill="#fef3c7" font-size="24" font-weight="800" id="s2e5-ripple-title">2026.05.19 10:00:00 · 红铜机械总闸落锁脉冲</text>
                      <text x="500" y="246" text-anchor="middle" fill="#cbd5e1" font-size="21" font-weight="700" id="s2e5-ripple-sub">正在沿 +1095 天物理因果线向 2029 同步重写…</text>
                    </svg>
                  </div>
                  <div class="claude-prose-v3" id="s2e5-stream1"></div>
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
                  <div class="sogou-pinyin" id="s2e5-c-py">x</div>
                  <div class="sogou-cands" id="s2e5-c-cands"><span class="sel">1.现</span></div>
                </div>
              </div>
            </div>
          </div>

          <!-- RIGHT B: STANDALONE WINDOWS DESKTOP 企联 IM APP (CHIEF ENGINEER OVERRIDE!) -->
          {im_desktop_window_html("s2e5", "s2e5-im-win", "消防强制整改令", "14 人在线 · 09:59", im_msgs_html, "王总工：废除改闸令")}

          <div class="phone-mode-tag real26" id="s2e5-mode-tag">📞 2026 现实通话 · 地下三层验收现场</div>

          <!-- LEFT RIG A: 2029 OLD PHONE (FINAL WARM REWRITTEN 2029 SU WAN FAREWELL!) -->
          <div class="phone-rig" id="s2e5-phone-old">
            <div class="phone-chassis">
              <div class="phone-btn-vol"></div><div class="phone-btn-pwr"></div>
              <div class="phone-oled">
                <div class="phone-status-bar">
                  <span id="s2e5-old-clock">10:00</span>
                  <div class="phone-punch-hole"></div>
                  <span id="s2e5-old-net">信号渐弱 · 14%</span>
                </div>
                <svg class="phone-crack-svg" viewBox="0 0 430 792" fill="none">
                  <path d="M430 105 L368 158 L392 214 L322 288" stroke="rgba(255,255,255,0.22)" stroke-width="1.35" />
                </svg>
                <div id="s2e5-echo-app">
                  <div class="echo-topbar">
                    <div class="echo-peer-name">已匹配：#9014 (+1095 天)</div>
                    <div class="echo-peer-sub" id="s2e5-peer-sub">2029 年 5 月 19 日 · 晴 · 通道闭合倒计时</div>
                    <div class="echo-badge" id="s2e5-peer-badge">+1095d</div>
                  </div>
                  <div class="echo-chat-body" id="s2e5-echo-vp" data-layout-allow-overflow="true">
                    <div class="echo-chat-scroll" data-layout-allow-occlusion="true">
                      <div class="chat-date-pill">— 2029 年 5 月 19 日 · 晴朗新时间线 —</div>
                      <div class="msg-row them" id="s2e5-em1">
                        <div class="msg-bubble echo-voice-bubble warm-echo-bubble">
                          <div class="echo-voice-hdr"><span>☀ 2029 跨时空语音 · 0:{int(round(vd["s2e5_v03"])):02d}</span>{echo_wave_svg("s2e5-vw3", accent="#fbbf24", light="#fde68a")}</div>
                          <div>「{vt["s2e5_v03"]}」</div>
                        </div>
                        <div class="msg-time">10:01</div>
                      </div>
                      <div class="chat-date-pill" id="s2e5-em-end">— 因果闭环完成 · +1095d 信道永久归零 —</div>
                    </div>
                  </div>
                  <div class="echo-input-bar">
                    <div class="echo-input-box"><span style="color:#64748b;">信道已温和闭合</span></div>
                    <div class="echo-send-btn" style="opacity:0.4;">闭合</div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- LEFT RIG B: 2026 REALITY PHONE (B3 FIELD CALL) -->
          <div class="phone-rig-2026" id="s2e5-phone-2026">
            <div class="phone-chassis-2026">
              <div class="phone-btn-vol"></div><div class="phone-btn-pwr"></div>
              <div class="phone-oled-wx">
                <div class="wx-status-bar">
                  <span id="s2e5-wx-clock">09:48</span>
                  <div class="phone-punch-hole"></div>
                  <span>5G · Wi-Fi · 89%</span>
                </div>
                <div class="call-screen-overlay" id="s2e5-call-screen" style="opacity:1;visibility:visible;">
                  <div class="call-top-meta">
                    <div class="call-avatar-ring">晚</div>
                    <div class="call-peer-name">苏晚</div>
                    <div class="call-peer-num">南区地下三层 B3 机房现场 · 实时连线</div>
                    <div class="call-status-timer" id="s2e5-call-timer">00:42</div>
                  </div>
                  <div class="call-wave-wrap">{call_wave_svg("s2e5-call-wave")}</div>
                  <div class="call-transcript-box">
                    <div class="call-caption-suwan" id="s2e5-call-suwan-box">
                      <div class="call-cap-tag"><span>● 苏晚（现场实声）</span><span>2026 HD</span></div>
                      <div class="call-cap-text" id="s2e5-call-suwan-txt"></div>
                    </div>
                  </div>
                  <div class="call-controls-bar">
                    <div class="call-ctrl-btn"><div class="call-ctrl-circle">🔇</div><span>静音</span></div>
                    <div class="call-ctrl-btn"><div class="call-ctrl-circle active">🔊</div><span>扬声器</span></div>
                    <div class="call-ctrl-btn"><div class="call-ctrl-circle">📄</div><span>核查卡</span></div>
                    <div class="call-ctrl-btn"><div class="call-ctrl-circle hangup">📞</div><span>挂断</span></div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {taskbar_html("s2e5", "🌤 24°C 多云转晴 · 2026.05.19", "09:48", "2026/5/19", net_html="<span style='color:#38bdf8;font-weight:800;'>5G热点</span>")}
          <div class="cursor-layer-v3" id="s2e5-cursor">{CURSOR_SVG}</div>
        </div>

        <!-- CINEMA PLATE 1: B3 CONDUIT STAMP YJ-2604-B 85°C REVEAL! -->
        <div class="cinema-plate" id="s2e5-plate-stamp">
          <img id="s2e5-stamp-img" src="assets/images/s2_b3_conduit_stamp.png" alt="三号桥架背面夹层钢印 YJ-2604-B 85°C" />
          <div class="cinema-vignette"></div>
          <div class="cinema-loc">🔦 2026.05.19 · 09:55 · 南区 B3 天花板三号桥架背面夹层</div>
          <div class="cinema-cap">盖板掀开的瞬间，手电光束照出暗灰套管上的白字钢印：YJ-2604-B · 85°C。全场死寂。</div>
        </div>

        <!-- CINEMA PLATE 2: COPPER PADLOCK PHYSICAL LOCKDOWN! -->
        <div class="cinema-plate" id="s2e5-plate-lock">
          <img id="s2e5-lock-img" src="assets/images/s2_b3_padlock_locked.png" alt="实体红铜机械挂锁锁闭外墙纯机械总闸" />
          <div class="cinema-vignette"></div>
          <div class="cinema-loc" style="border-color:rgba(74,222,128,0.6);color:#dcfce7;">🔒 2026.05.19 · 10:00:00 · 外墙纯机械总闸物理锁闭</div>
          <div class="cinema-cap" style="border-color:rgba(74,222,128,0.55);">咔哒一声落锁——三年后唯一能从物理世界关停失控系统的保底总闸，彻底保住了。</div>
        </div>

        <!-- CINEMA PLATE 3: SUNLIT REUNION EPILOGUE! -->
        <div class="cinema-plate" id="s2e5-plate-reunion">
          <img id="s2e5-reunion-img" src="assets/images/s2_sunlit_reunion_2026.png" alt="2026.05.19 晴日阳光重逢" />
          <div class="cinema-vignette"></div>
          <div class="cinema-loc" style="border-color:rgba(253,224,71,0.65);color:#fef9c3;">☀ 2026.05.19 · 11:20 · 晴空放晴</div>
          <div class="vn-suwan-box" id="s2e5-reunion-vn" style="bottom:48px;left:110px;right:110px;min-height:142px;opacity:0;">
            <div class="vn-suwan-hdr">
              <div class="vn-speaker-pill"><span>● 苏晚（阳光下的庆功邀约）</span></div>
              {vn_wave_svg("s2e5-reunion-wave")}
            </div>
            <div class="vn-suwan-text" id="s2e5-reunion-txt"></div>
          </div>
        </div>

        <!-- OPENING PROLOGUE -->
        <div class="prologue-screen" id="s2e5-prologue">
          <div class="prologue-slide" id="s2e5-pro-s1">
            <div class="prologue-meta">前情提要 · 第二季大结局《四十一秒与红铜锁》</div>
            <div class="prologue-title">2029 的真苏晚剪断光纤抢回 45 秒，传回了此刻已埋在墙里的钢印死证。</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">三号桥架背面夹层的 85°C 劣质套管（YJ-2604-B），将热熔断死锁坍缩到了致命的 41 秒。</div>
          </div>
          <div class="prologue-slide" id="s2e5-pro-s2">
            <div class="prologue-meta">2026.05.19 · 09:48 · 最后十二分钟</div>
            <div class="prologue-title">电工已经拧松了外墙老式机械总闸的最后两颗螺丝。</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">能不能一锤定音改写三年后的未来——<span class="prologue-accent">全看夹层盖板掀开的那一束手电光。</span></div>
          </div>
        </div>

        <!-- ADAPTIVE GIANT MONOLOGUES -->
        <div class="mono-overlay-v4 mono-hero-center" id="s2e5-m1" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">纸页小钥匙守住了物理底线——<br/>落锁此刻，2029 的阴云散开了。</div>
        </div>

        <div class="s2-end-card" id="s2e5-end-card" style="opacity:0;">
          <div style="font-family:var(--font-serif);font-size:88px;font-weight:700;color:#ffffff;letter-spacing:0.12em;">《1095 天的回声》第二季 · 终</div>
          <div style="font-family:var(--font-mono);font-size:40px;font-weight:600;color:#fde68a;letter-spacing:0.06em;">《上游的人》</div>
          <div style="font-size:34px;color:#e2e8f0;max-width:1180px;line-height:1.58;text-wrap:balance;">算力可以推演过去的一切记录，却永远算不到纸页墨迹与人心留下的物理底线。</div>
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

        // Starts on 2026 Reality Phone (B3 field call)!
        gsap.set("#s2e5-phone-2026", {{ autoAlpha: 1 }});
        gsap.set(["#s2e5-phone-old", "#s2e5-im-win", "#s2e5-plate-stamp", "#s2e5-plate-lock", "#s2e5-plate-reunion", "#s2e5-end-card", "#s2e5-m1"], {{ autoAlpha: 0 }});
        gsap.set(["#s2e5-u1", "#s2e5-a1", "#s2e5-art1", "#s2e5-gm1", "#s2e5-gm2", "#s2e5-gm3",
          "#s2e5-em1", "#s2e5-em-end"], {{ display: "none", opacity: 0 }});
        gsap.set("#s2e5-c-sogou", {{ opacity: 0 }});

        // 1. Opening Prologue
        let t = S2.addOpeningPrologue(tl, {{
          curtainSel: "#s2e5-curtain", prologueSel: "#s2e5-prologue", camSel: "#s2e5-cam",
          s1Sel: "#s2e5-pro-s1", s2Sel: "#s2e5-pro-s2", s1Hold: 3.1, s2Hold: 3.1,
        }});
        S2.addLiveCallTimer(tl, {{ el: "#s2e5-call-timer", start: t, end: t + 65, offsetSec: 42 }});
        t += 0.25;

        // 2. Act 1 (09:48): B3 Field Showdown — Su Wan slams down 41s card & demands opening Tray #3!
        tl.to(cam, {{ ...V7.camPhoneFocus(470, 1.18), duration: 0.65, ease: "power2.inOut" }}, t);
        t = S2.addVoiceCue(tl, {{ id: "s2e5_v01", start: t + 0.25, dur: VD.s2e5_v01, waveEl: "#s2e5-call-wave", boxEl: "#s2e5-call-suwan-box", textEl: "#s2e5-call-suwan-txt", text: "「{vt["s2e5_v01"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.45 }});

        // 3. Act 2 (09:55): FULLSCREEN CINEMA KNOCKOUT — CONDUIT STAMP YJ-2604-B 85°C!
        tl.to("#s2e5-cam", {{ autoAlpha: 0, duration: 0.35, ease: "power2.in" }}, t);
        tl.fromTo("#s2e5-plate-stamp", {{ autoAlpha: 0 }}, {{ autoAlpha: 1, duration: 0.45, ease: "power2.out", immediateRender: false }}, t + 0.05);
        tl.fromTo("#s2e5-stamp-img", {{ scale: 1.0 }}, {{ scale: 1.1, duration: 4.4, ease: "power1.inOut", immediateRender: false }}, t + 0.1);
        S2.addSfxCue(tl, "thump-reveal", t + 0.45, 0.45);
        V7.revealEl(tl, "#s2e5-gm1", t + 0.1, {{ eventTag: "alert-collapse" }});
        t += 4.3;

        // Return to Desktop -> Standalone 企联 IM App shows Chief Engineer Wang's Forced Halt Order!
        setTextAt("s2e5-tb-time", "09:57", t);
        setTextAt("s2e5-wx-clock", "09:57", t);
        tl.to("#s2e5-plate-stamp", {{ autoAlpha: 0, duration: 0.4, ease: "power2.inOut" }}, t);
        tl.to("#s2e5-cam", {{ autoAlpha: 1, duration: 0.4, ease: "power2.out" }}, t + 0.08);
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.45, ease: "power2.inOut" }}, t + 0.08);
        t = S2.switchDesktopApp(tl, {{ claudeSel: "#s2e5-claude", imSel: "#s2e5-im-win", tbClaudeSel: "#s2e5-tb-claude", tbImSel: "#s2e5-tb-im", to: "im", at: t + 0.2 }});

        V7.revealEl(tl, "#s2e5-gm2", t + 0.8, {{ eventTag: "pop-gm2" }});
        S2.addSfxCue(tl, "pop-notify", t + 0.8, 0.32);
        V7.revealEl(tl, "#s2e5-gm3", t + 2.6, {{ eventTag: "pop-gm3" }});
        S2.addSfxCue(tl, "pop-notify", t + 2.6, 0.32);
        t = S2.addVoiceCue(tl, {{ id: "s2e5_v02", start: t + 0.3, dur: VD.s2e5_v02, waveEl: "#s2e5-call-wave", boxEl: "#s2e5-call-suwan-box", textEl: "#s2e5-call-suwan-txt", text: "「{vt["s2e5_v02"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.4 }});

        // FULLSCREEN CINEMA PLATE 2: COPPER PADLOCK SLAM @ 10:00:00!
        tl.to("#s2e5-cam", {{ autoAlpha: 0, duration: 0.32, ease: "power2.in" }}, t);
        tl.fromTo("#s2e5-plate-lock", {{ autoAlpha: 0 }}, {{ autoAlpha: 1, duration: 0.4, ease: "power2.out", immediateRender: false }}, t + 0.05);
        tl.fromTo("#s2e5-lock-img", {{ scale: 1.0 }}, {{ scale: 1.08, duration: 3.6, ease: "power1.inOut", immediateRender: false }}, t + 0.1);
        S2.addSfxCue(tl, "lock-slam", t + 0.9, 0.42);
        t += 3.6;

        // 4. Act 3 (10:00): Return to Claude + Old Phone -> GOLDEN CAUSAL REWRITE RIPPLE!
        setTextAt("s2e5-tb-time", "10:00", t);
        setTextAt("s2e5-tb-weather", "☀ 25°C 晴 · 2026.05.19", t);
        tl.to("#s2e5-plate-lock", {{ autoAlpha: 0, duration: 0.4, ease: "power2.inOut" }}, t);
        tl.to("#s2e5-cam", {{ autoAlpha: 1, duration: 0.4, ease: "power2.out" }}, t + 0.08);
        t = S2.switchDesktopApp(tl, {{ claudeSel: "#s2e5-claude", imSel: "#s2e5-im-win", tbClaudeSel: "#s2e5-tb-claude", tbImSel: "#s2e5-tb-im", to: "claude", at: t + 0.18 }});
        t = S2.switchPhone(tl, {{ oldSel: "#s2e5-phone-old", newSel: "#s2e5-phone-2026", tagSel: "#s2e5-mode-tag", to: "old29", at: t, tagText: "✨ 2029 旧手机 · 因果波纹重写到达", tagClass: "real26" }});

        tl.to(cam, {{ ...V7.camClaudeComposer(), duration: 0.5, ease: "power2.inOut" }}, t);
        const m1 = cur.moveTo(tl, 960, 880, t + 0.08, {{ duration: 0.34 }});
        // AUDIT_PAIR: u1Res -> s2e5-u1
        const u1Res = V7.addPinyinTyping(tl, {{
          start: m1 + 0.08, typedEl: cTyped, placeholderEl: cPh,
          imeEl: document.getElementById("s2e5-c-sogou"), pyEl: document.getElementById("s2e5-c-py"),
          candsEl: document.getElementById("s2e5-c-cands"), caretEl: document.getElementById("s2e5-c-caret"),
          charDur: 0.026, commitPause: 0.052, baseLeft: 18, maxLeft: 920, charWidth: 13.5,
          segments: [
{format_ime_segments_js(u1_txt)}
          ],
        }});
        const s1Click = cur.moveTo(tl, 1796, 944, u1Res.end + 0.08, {{ duration: 0.28 }});
        V7.addSendReset(tl, s1Click, {{ typedEl: cTyped, placeholderEl: cPh, btnEl: "#s2e5-c-send", eventTag: "send-u1" }});
        V7.revealEl(tl, "#s2e5-u1", s1Click + 0.06, {{ eventTag: "pop-u1" }});
        tl.to(cam, {{ ...V7.camClaudeReply(460, 1.12), duration: 0.65, ease: "power2.inOut" }}, s1Click + 0.16);

        V7.revealEl(tl, "#s2e5-a1", s1Click + 0.28, {{ eventTag: "pop-a1" }});
        const th1End = V7.addClaudeThinkPill(tl, {{ start: s1Click + 0.34, dur: 1.5, boxEl: "#s2e5-th1-box", starEl: "#s2e5-th1-star", labelEl: "#s2e5-th1-label", doneText: "已思考 2 秒 ›" }});
        V7.revealEl(tl, "#s2e5-art1", th1End + 0.14, {{ eventTag: "offline" }});
        const crEnd = S2.addCausalRipple(tl, {{
          start: th1End + 0.28, dur: 2.8, ringSel: ".causal-ripple-ring",
          statusEl: "#s2e5-causal-status", subEl: "#s2e5-ripple-sub",
          newStatus: "2029.05.19 晴 · 全站安全运行 · 危局归零 ✓",
          newSub: "因果闭环已锁定：2029 年大停电与算力失控彻底未发生。",
        }});
        const st1End = V7.addStreamText(tl, {{ start: crEnd + 0.2, containerEl: "#s2e5-stream1", charsPerSec: 23, html: "旧手机监测到的 2029 异常告警已彻底归零。<strong>那把留在纸页上的小钥匙与墙上的红铜机械锁，共同写下了最温柔的结局。</strong>" }});
        t = st1End + 0.65;

        // WARM REAL 2029 SU WAN FAREWELL VOICE!
        tl.to(cam, {{ ...V7.camPhoneFocus(470, 1.18), duration: 0.65, ease: "power2.inOut" }}, t);
        V7.revealEl(tl, "#s2e5-em1", t + 0.2, {{ eventTag: "pop-em1" }});
        S2.addSfxCue(tl, "pop-notify", t + 0.2, 0.32);
        t = S2.addVoiceCue(tl, {{ id: "s2e5_v03", start: t + 0.45, dur: VD.s2e5_v03, waveEl: "#s2e5-vw3", maxBarH: 20, minBarH: 5, midY: 12, keepVisible: true }});
        V7.revealEl(tl, "#s2e5-em-end", t + 0.35, {{ eventTag: "pop-em-end" }});
        setTextAt("s2e5-peer-sub", "信道已归零 · 永久闭合", t + 0.4);
        setTextAt("s2e5-old-net", "已归零 · 12%", t + 0.4);
        t += 1.5;

        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.55, ease: "power2.inOut" }}, t);
        t = addMono("#s2e5-m1", t + 0.15, 3.3);

        // CINEMA PLATE 3: SUNLIT 2026 REUNION EPILOGUE!
        tl.to("#s2e5-cam", {{ autoAlpha: 0, duration: 0.55, ease: "power2.inOut" }}, t);
        tl.fromTo("#s2e5-plate-reunion", {{ autoAlpha: 0 }}, {{ autoAlpha: 1, duration: 0.7, ease: "power2.out", immediateRender: false }}, t + 0.12);
        tl.fromTo("#s2e5-reunion-img", {{ scale: 1.0 }}, {{ scale: 1.06, duration: VD.s2e5_v04 + 2.4, ease: "power1.inOut", immediateRender: false }}, t + 0.15);
        t = S2.addVoiceCue(tl, {{ id: "s2e5_v04", start: t + 0.85, dur: VD.s2e5_v04, waveEl: "#s2e5-reunion-wave", boxEl: "#s2e5-reunion-vn", textEl: "#s2e5-reunion-txt", text: "「{vt["s2e5_v04"]}」", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 0.7 }});

        const totalDur = S2.addClosingEndCard(tl, {{ cardSel: "#s2e5-end-card", curtainSel: "#s2e5-curtain", hideSels: ["#s2e5-plate-reunion"], at: t + 0.45, hold: 4.0 }});
        V7.addAutoScroll(tl, "#s2e5-claude-vp", totalDur);
        V7.addAutoScroll(tl, "#s2e5-im-vp", totalDur);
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
