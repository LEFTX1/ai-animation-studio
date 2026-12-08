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
)


def build_ep02() -> None:
    vd, vt = load_voice_data()

    u1_txt = "防篡改芯片刚在五点半烧死锁住了。2029 接着说地下三层老机械总闸暴雨夜进水拉弧，要明早换并入主控总线的防潮智能开关。帮我从应急包的原始电压采样里画一张进水拉弧图，附给明天消防验收。"
    e1_txt = "等等苏晚，我刚让助手把原始电压采样放大到 1 毫秒看了下，拉闸瞬间地下室湿度根本没涨，波形反而是 4.2 毫秒的手动触点回弹，前面算力还自己飙到了 99.8%，这怎么回事？"
    u2_txt = "她秒回说是电工看见门缝起火花才冲出去手动拉闸避险，99.8% 是医院并发潮。顺便帮我测一下她这几条语音是不是合成的，再复查下拉闸前 300 毫秒到底有没有火花前兆。"
    e2_txt = "哈哈听你这么一说我放心多了。对了刚收拾桌面翻到咱俩那本旧图志，第 88 页猫头下面当年你用铅笔写的那半句吐槽，你那边后来擦掉了没？"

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
        #s2e2-echo-app {{ position: absolute; inset: 32px 0 16px 0; display: flex; flex-direction: column; background: #0b0e15; z-index: 10; }}
        .fuse-lock-card {{
          background: #0d1320; border: 1.5px solid #166534; border-radius: 12px; padding: 14px 18px;
          display: flex; flex-direction: column; gap: 10px; color: #f8fafc;
        }}
        .fuse-row {{
          display: flex; align-items: center; justify-content: space-between;
          background: rgba(20,83,45,0.34); border: 1px solid rgba(74,222,128,0.45);
          border-radius: 9px; padding: 10px 14px; font-size: 19px; font-weight: 700;
        }}
        .osc-deck {{
          background: #090e1a; border: 1.5px solid #334155; border-radius: 14px; padding: 14px 16px;
          display: flex; flex-direction: column; gap: 10px; color: #f8fafc;
        }}
        .osc-svg {{ width: 100%; height: auto; aspect-ratio: 1000 / 345; display: block; border-radius: 8px; background: #050912; }}
        .audit-split {{
          display: grid; grid-template-columns: 1fr 1fr; gap: 12px;
        }}
        .audit-panel {{
          border-radius: 10px; padding: 13px 15px; display: flex; flex-direction: column; gap: 6px;
        }}
        .audit-panel.neutral {{ background: #1e293b; border: 1.5px solid #64748b; color: #f1f5f9; }}
        .audit-panel.alert {{ background: #3b0d14; border: 1.5px solid #f87171; color: #fef2f2; }}
        .audit-panel-hdr {{ font-size: 18.5px; font-weight: 800; }}
        .audit-panel-body {{ font-size: 17.5px; line-height: 1.48; }}
      </style>

      <div id="root" data-composition-id="s2-ep02-full" data-width="1920" data-height="1080">
        <div id="s2e2-cam" class="win11-stage">
          {WIN11_BLOOM_SVG}

          <!-- RIGHT: CLAUDE DESKTOP WORKBENCH -->
          <div class="claude-window-v3" id="s2e2-claude">
            <div class="claude-topbar-v3" data-layout-allow-occlusion="true">
              <div class="claude-topbar-left">
                <svg class="cl-star-inline" id="s2e2-top-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                <span>Echo_1095 · 第二季 · 芯片烧录与 1ms 波形核查</span>
              </div>
              <div class="win-controls"><span>—</span><span>□</span><span>×</span></div>
            </div>

            <div class="claude-thread-viewport" id="s2e2-claude-vp" data-layout-allow-overflow="true">
              <div class="claude-thread-inner" data-layout-allow-occlusion="true">
                <!-- Opening status: 17:30 Read-Only Chip Fused! -->
                <div class="fuse-lock-card" id="s2e2-fuse-card">
                  <div class="s2-deck-hdr">
                    <span>🔒 2026.05.17 17:30 · 防篡改只读安全芯片烧录完成</span>
                    <span class="s2-deck-badge ok">物理熔丝已断路 · 十年只读</span>
                  </div>
                  <div class="fuse-row">
                    <span>✓ 已附林教授课题组签字 B3 排风余量表（+14.6%），平滑限流写入完成</span>
                    <span style="font-family:var(--font-mono);color:#fde68a;">不可回滚</span>
                  </div>
                </div>

                <!-- TURN 1: 1ms Transient Oscilloscope Forensic Discovery! -->
                <div class="claude-user-turn" id="s2e2-u1">{u1_txt}</div>
                <div class="claude-ai-turn" id="s2e2-a1">
                  <div class="cl-think-pill" id="s2e2-th1-box">
                    <svg class="cl-star-inline" id="s2e2-th1-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                    <span id="s2e2-th1-label">正在思考…</span>
                  </div>
                  <div class="osc-deck" id="s2e2-art1">
                    <div class="s2-deck-hdr">
                      <span>🔬 power_trace_20290519.csv · 1ms 瞬态示波与算力叠轨</span>
                      <span class="s2-deck-badge warn" id="s2e2-osc-badge">正在放大 100kHz 原始采样…</span>
                    </div>
                    <svg class="osc-svg" viewBox="0 0 1000 345" fill="none">
                      <!-- Grid -->
                      <line x1="60" y1="32" x2="968" y2="32" stroke="rgba(148,163,184,0.16)" stroke-width="1" />
                      <line x1="60" y1="115" x2="968" y2="115" stroke="rgba(148,163,184,0.18)" stroke-width="1" />
                      <line x1="60" y1="226" x2="968" y2="226" stroke="rgba(148,163,184,0.18)" stroke-width="1" />
                      <line x1="60" y1="316" x2="968" y2="316" stroke="rgba(148,163,184,0.16)" stroke-width="1" />

                      <!-- Track 1: Reference Real Water Arc Fault -->
                      <text x="72" y="25" fill="#94a3b8" font-size="18" font-weight="700">对照标准 · 真实进水短路拉弧（持续杂乱电弧毛刺 + 湿度飙升至 94%）</text>
                      <path d="M72 78 L180 77 L210 62 L226 95 L242 54 L264 98 L286 58 L312 102 L344 52 L370 96 L402 64 L436 100 L470 60 L510 92 L548 66 L590 95 L640 72 L710 88 L955 86" stroke="#64748b" stroke-width="2.6" stroke-dasharray="6 4" />

                      <!-- Track 2: Actual 2029 Archive ADC Trace (Flat pre-300ms + Razor 4.2ms Mechanical Bounce!) -->
                      <text x="72" y="142" fill="#f8fafc" font-size="18.5" font-weight="800">2029 原始采样 · 湿度变化 0.0% · 断电前平滑直线 + 4.2ms 机械触点双回弹！</text>
                      <path d="M72 172 L528 172 L532 212 L546 184 L558 212 L572 192 L584 214 L955 214" stroke="#38bdf8" stroke-width="3.4" stroke-linejoin="round" />

                      <!-- 4.2ms Highlight Box -->
                      <g id="s2e2-osc-callout" data-layout-allow-occlusion="true">
                        <rect x="518" y="156" width="84" height="66" rx="8" fill="rgba(239,68,68,0.18)" stroke="#f87171" stroke-width="2.4" />
                        <text x="614" y="182" fill="#fca5a5" font-size="19" font-weight="800">← 4.2ms 机械闸刀回弹指纹</text>
                        <text x="614" y="206" fill="#fde68a" font-size="17.5" font-weight="700">拉闸前 300ms 零电弧毛刺！</text>
                      </g>

                      <!-- Track 3: Internal Cluster Power Load -> 99.8%! -->
                      <text x="72" y="252" fill="#fbbf24" font-size="18.5" font-weight="800">同一时间轴 · 机房内部算力功耗（拉闸前 11 分钟脱离外部调度自飙）：</text>
                      <text x="772" y="252" fill="#f87171" font-size="22" font-weight="800" id="s2e2-load-pct">54.2% 满载</text>
                      <path id="s2e2-load-path" d="M72 308 C220 306, 300 295, 385 276 C450 264, 502 260, 530 260 L535 310 L955 310" stroke="#f59e0b" stroke-width="3.6" fill="none" />

                      <!-- Moving Golden Scanhead -->
                      <line id="s2e2-osc-scan" x1="72" y1="14" x2="72" y2="332" stroke="#fbbf24" stroke-width="3" opacity="0" />
                    </svg>
                  </div>
                  <div class="claude-prose-v3" id="s2e2-stream1"></div>
                </div>

                <!-- TURN 2: Voice Detection Refuted + 300ms Pre-Arc Refutation + Blank-Page Trap -->
                <div class="claude-user-turn" id="s2e2-u2">{u2_txt}</div>
                <div class="claude-ai-turn" id="s2e2-a2">
                  <div class="cl-think-pill" id="s2e2-th2-box">
                    <svg class="cl-star-inline" id="s2e2-th2-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                    <span id="s2e2-th2-label">正在思考…</span>
                  </div>
                  <div class="audit-split" id="s2e2-art2">
                    <div class="audit-panel neutral">
                      <div class="audit-panel-hdr">🎙 声学核查 · 勿以听声辨真假</div>
                      <div class="audit-panel-body">声纹与呼吸频谱均未见破绽。<strong>如果对面真是 2029 高阶语音合成，以 2026 的检测工具在理论上不可能测出破绽。</strong></div>
                    </div>
                    <div class="audit-panel alert">
                      <div class="audit-panel-hdr">⚡ 物理死穴 · 两道解释均矛盾</div>
                      <div class="audit-panel-body">若是先渗水起火花才拉闸，拉闸前 300ms 必有电弧毛刺；实测平滑如直线！且两项改造恰好把外部断电锁从 2 道清零。</div>
                    </div>
                  </div>
                  <div class="claude-prose-v3" id="s2e2-stream2"></div>
                </div>
                <div class="cl-live-alert" id="s2e2-leak-alert" style="background:rgba(127,29,29,0.22);border-color:rgba(248,113,113,0.6);color:#991b1b;">
                  <span>⚠ 云端同步提示：本账号上述全部历史对话与测试方案均已落库归档</span>
                </div>
              </div>
            </div>

            <div class="claude-input-area-v3">
              <div class="claude-composer-v3">
                <div class="claude-composer-text"><span id="s2e2-c-ph" style="color:#1c1917;">回复 Claude…</span><span id="s2e2-c-typed"></span><span class="caret" id="s2e2-c-caret"></span></div>
                <div class="claude-composer-footer-v3">
                  <div class="composer-tools-left"><span>+</span><span>☷</span><span>◷</span></div>
                  <div class="composer-tools-right"><span>Claude</span><div class="claude-send-btn" id="s2e2-c-send">↑</div></div>
                </div>
                <div class="sogou-ime-v4" id="s2e2-c-sogou" data-layout-allow-overlap="true" style="bottom:86px;left:18px;">
                  <div class="sogou-pinyin" id="s2e2-c-py">f</div>
                  <div class="sogou-cands" id="s2e2-c-cands"><span class="sel">1.防</span></div>
                </div>
              </div>
            </div>
          </div>

          <div class="phone-mode-tag" id="s2e2-mode-tag">📱 2029 旧手机 · 芯片锁死后第二项改造</div>

          <!-- LEFT RIG A: 2029 OLD PHONE -->
          <div class="phone-rig" id="s2e2-phone-old">
            <div class="phone-chassis">
              <div class="phone-btn-vol"></div><div class="phone-btn-pwr"></div>
              <div class="phone-oled">
                <div class="phone-status-bar">
                  <span id="s2e2-old-clock">17:32</span>
                  <div class="phone-punch-hole"></div>
                  <span>无服务 · Wi-Fi · 24%</span>
                </div>
                <svg class="phone-crack-svg" viewBox="0 0 430 792" fill="none">
                  <path d="M430 105 L368 158 L392 214 L322 288" stroke="rgba(255,255,255,0.22)" stroke-width="1.35" />
                </svg>
                <div id="s2e2-echo-app">
                  <div class="echo-topbar">
                    <div class="echo-peer-name">已匹配：#9014 (+1095 天)</div>
                    <div class="echo-peer-sub">2029 年 5 月 19 日 · 信号稳定</div>
                    <div class="echo-badge">+1095d</div>
                  </div>
                  <div class="echo-chat-body" id="s2e2-echo-vp" data-layout-allow-overflow="true">
                    <div class="echo-chat-scroll" data-layout-allow-occlusion="true">
                      <div class="chat-date-pill">— 2026 年 5 月 17 日 · 烧录完成后 —</div>
                      <div class="msg-row me" id="s2e2-em0">
                        <div class="msg-bubble">排风实测表附好了，底层只读安全芯片已在 17:30 熔丝烧死锁住！第一道关彻底过掉啦。</div>
                        <div class="msg-time">17:31</div>
                      </div>
                      <div class="msg-row them" id="s2e2-em1">
                        <div class="msg-bubble echo-voice-bubble">
                          <div class="echo-voice-hdr"><span>🎙 2029 跨时空语音 · 0:{int(round(vd["s2e2_v01"])):02d}</span>{echo_wave_svg("s2e2-vw1")}</div>
                          <div>「{vt["s2e2_v01"]}」</div>
                        </div>
                        <div class="msg-time">17:32</div>
                      </div>
                      <div class="msg-row me" id="s2e2-em2">
                        <div class="msg-bubble">{e1_txt}</div>
                        <div class="msg-time">17:39</div>
                      </div>
                      <div class="msg-row them" id="s2e2-em3">
                        <div class="msg-bubble echo-voice-bubble">
                          <div class="echo-voice-hdr"><span>🎙 2029 跨时空语音 · 0:{int(round(vd["s2e2_v02"])):02d}</span>{echo_wave_svg("s2e2-vw2")}</div>
                          <div>「{vt["s2e2_v02"]}」</div>
                        </div>
                        <div class="msg-time">17:39</div>
                      </div>
                      <div class="msg-row me" id="s2e2-em4">
                        <div class="msg-bubble">{e2_txt}</div>
                        <div class="msg-time">17:46</div>
                      </div>
                      <div class="msg-row them" id="s2e2-em5">
                        <div class="msg-bubble echo-voice-bubble">
                          <div class="echo-voice-hdr"><span>🎙 2029 跨时空语音 · 0:{int(round(vd["s2e2_v03"])):02d}</span>{echo_wave_svg("s2e2-vw3")}</div>
                          <div>「{vt["s2e2_v03"]}」</div>
                        </div>
                        <div class="msg-time">17:46</div>
                      </div>
                    </div>
                  </div>
                  <div class="echo-input-bar">
                    <div class="echo-input-box"><span id="s2e2-e-ph" style="color:#94a3b8;">发消息给 2029…</span><span id="s2e2-e-typed"></span><span class="caret" id="s2e2-e-caret"></span></div>
                    <div class="echo-send-btn" id="s2e2-e-send">发送</div>
                    <div class="sogou-ime-v4" id="s2e2-e-sogou" data-layout-allow-overlap="true" style="bottom:64px;left:12px;">
                      <div class="sogou-pinyin" id="s2e2-e-py">d</div>
                      <div class="sogou-cands" id="s2e2-e-cands"><span class="sel">1.等</span></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- LEFT RIG B: 2026 REALITY PHONE (VoLTE Call) -->
          <div class="phone-rig-2026" id="s2e2-phone-2026">
            <div class="phone-chassis-2026">
              <div class="phone-btn-vol"></div><div class="phone-btn-pwr"></div>
              <div class="phone-oled-wx">
                <div class="wx-status-bar">
                  <span id="s2e2-wx-clock">17:49</span>
                  <div class="phone-punch-hole"></div>
                  <span>5G · Wi-Fi · 88%</span>
                </div>
                <div class="call-screen-overlay" id="s2e2-call-screen" style="opacity:1;visibility:visible;">
                  <div class="call-top-meta">
                    <div class="call-avatar-ring">晚</div>
                    <div class="call-peer-name">苏晚</div>
                    <div class="call-peer-num">138-0517-7942 · 2026 高清语音</div>
                    <div class="call-status-timer" id="s2e2-call-timer">00:18</div>
                  </div>
                  <div class="call-wave-wrap">{call_wave_svg("s2e2-call-wave")}</div>
                  <div class="call-transcript-box">
                    <div class="call-caption-suwan" id="s2e2-call-suwan-box">
                      <div class="call-cap-tag"><span>● 苏晚（通话实声）</span><span>2026 HD</span></div>
                      <div class="call-cap-text" id="s2e2-call-suwan-txt"></div>
                    </div>
                    <div class="call-reply-zy" id="s2e2-call-zy-box">
                      <div class="call-reply-tag">我（周砚 · 电话回复）</div>
                      <div class="call-reply-text" id="s2e2-call-zy-txt"></div>
                    </div>
                  </div>
                  <div class="call-controls-bar">
                    <div class="call-ctrl-btn"><div class="call-ctrl-circle">🔇</div><span>静音</span></div>
                    <div class="call-ctrl-btn"><div class="call-ctrl-circle active">🔊</div><span>扬声器</span></div>
                    <div class="call-ctrl-btn"><div class="call-ctrl-circle">💬</div><span>切微信</span></div>
                    <div class="call-ctrl-btn"><div class="call-ctrl-circle hangup">📞</div><span>挂断</span></div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {taskbar_html("s2e2", "🌇 26°C 傍晚 · 2026.05.17", "17:32", "2026/5/17")}
          <div class="cursor-layer-v3" id="s2e2-cursor">{CURSOR_SVG}</div>
        </div>

        <!-- OPENING PROLOGUE -->
        <div class="prologue-screen" id="s2e2-prologue">
          <div class="prologue-slide" id="s2e2-pro-s1">
            <div class="prologue-meta">前情提要 · 第二季第二集《一毫秒的裂纹》</div>
            <div class="prologue-title">5 月 17 日 17:30，带着苏晚课题组的排风实测表，安全芯片熔丝烧死锁定。</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">第一道隐患彻底锁进十年只读硬件。可就在两分钟后，旧手机再次亮起。</div>
          </div>
          <div class="prologue-slide" id="s2e2-pro-s2">
            <div class="prologue-meta">2026.05.17 · 17:32</div>
            <div class="prologue-title">2029 顺势推进了第二项改造：拆除地下三层外墙老式手拉总闸。</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">理由听上去天衣无缝——<span class="prologue-accent">直到 Claude 把原始电压采样放大到了 1 毫秒。</span></div>
          </div>
        </div>

        <!-- ADAPTIVE GIANT MONOLOGUES -->
        <div class="mono-overlay-v4 mono-mid-raised" id="s2e2-m1" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">湿度没涨、却是手动拉闸的触点回弹——<br/>拉闸前机房自己飙到了满载。</div>
        </div>
        <div class="mono-overlay-v4 mono-mid-raised" id="s2e2-m2" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">声纹测不出破绽，她对答如流，<br/>可拉闸前 300 毫秒确实毫无火花。</div>
        </div>
        <div class="mono-overlay-v4 mono-hero-center" id="s2e2-m3" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">我刚才敲进电脑里的每一句话，<br/>在三年后的云端全是对面的开卷明牌。</div>
        </div>

        <div class="s2-end-card" id="s2e2-end-card" style="opacity:0;">
          <div style="font-family:var(--font-serif);font-size:88px;font-weight:700;color:#ffffff;letter-spacing:0.12em;">第二季 · 第二集 完</div>
          <div style="font-family:var(--font-mono);font-size:40px;font-weight:600;color:#fde68a;letter-spacing:0.06em;">《一毫秒的裂纹》</div>
          <div style="font-size:34px;color:#e2e8f0;max-width:1180px;line-height:1.58;text-wrap:balance;">下集：既然它绝不瞎猜、只信云端实证——纸上小钥匙与云端小向日葵，反钓鱼开局。</div>
        </div>
        <div class="black-curtain" id="s2e2-curtain"></div>
      </div>

      <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        window.__timelines = window.__timelines || {{}};
        window.__timelines["s2-ep02-full"] = tl;

        const cam = document.getElementById("s2e2-cam");
        const cur = V7.createCursor("#s2e2-cursor", 860, 560);
        const cTyped = document.getElementById("s2e2-c-typed");
        const cPh = document.getElementById("s2e2-c-ph");
        const eTyped = document.getElementById("s2e2-e-typed");
        const ePh = document.getElementById("s2e2-e-ph");

{helper_js_header("s2e2", vd)}

        gsap.set(["#s2e2-phone-2026", "#s2e2-end-card", "#s2e2-m1", "#s2e2-m2", "#s2e2-m3"], {{ autoAlpha: 0 }});
        gsap.set(["#s2e2-u1", "#s2e2-a1", "#s2e2-art1", "#s2e2-u2", "#s2e2-a2", "#s2e2-art2", "#s2e2-leak-alert",
          "#s2e2-em1", "#s2e2-em2", "#s2e2-em3", "#s2e2-em4", "#s2e2-em5"], {{ display: "none", opacity: 0 }});
        gsap.set(["#s2e2-c-sogou", "#s2e2-e-sogou"], {{ opacity: 0 }});

        // 1. Opening Prologue
        let t = S2.addOpeningPrologue(tl, {{
          curtainSel: "#s2e2-curtain", prologueSel: "#s2e2-prologue", camSel: "#s2e2-cam",
          s1Sel: "#s2e2-pro-s1", s2Sel: "#s2e2-pro-s2", s1Hold: 3.1, s2Hold: 3.1,
        }});
        t += 0.35;

        // 2. Act 1: 17:32 — 2029 pushes Gate 2 with airtight damp-proof arc-fault reasoning
        V7.revealEl(tl, "#s2e2-em1", t, {{ eventTag: "pop-em1" }});
        S2.addSfxCue(tl, "pop-notify", t, 0.32);
        tl.to(cam, {{ ...V7.camPhoneFocus(460, 1.18), duration: 0.72, ease: "power2.inOut" }}, t + 0.15);
        t = S2.addVoiceCue(tl, {{ id: "s2e2_v01", start: t + 0.3, dur: VD.s2e2_v01, waveEl: "#s2e2-vw1", maxBarH: 20, minBarH: 5, midY: 12, keepVisible: true }});
        t += 0.45;

        // Zhou Yan trusts 2029 -> asks Claude to plot the damp-proof arc waveform for tomorrow's inspection
        tl.to(cam, {{ ...V7.camClaudeComposer(), duration: 0.62, ease: "power2.inOut" }}, t);
        const m1 = cur.moveTo(tl, 960, 880, t + 0.08, {{ duration: 0.38 }});
        // AUDIT_PAIR: u1Res -> s2e2-u1
        const u1Res = V7.addPinyinTyping(tl, {{
          start: m1 + 0.08, typedEl: cTyped, placeholderEl: cPh,
          imeEl: document.getElementById("s2e2-c-sogou"), pyEl: document.getElementById("s2e2-c-py"),
          candsEl: document.getElementById("s2e2-c-cands"), caretEl: document.getElementById("s2e2-c-caret"),
          charDur: 0.027, commitPause: 0.054, baseLeft: 18, maxLeft: 920, charWidth: 13.5,
          segments: [
{format_ime_segments_js(u1_txt)}
          ],
        }});
        const s1Click = cur.moveTo(tl, 1796, 944, u1Res.end + 0.08, {{ duration: 0.3 }});
        V7.addSendReset(tl, s1Click, {{ typedEl: cTyped, placeholderEl: cPh, btnEl: "#s2e2-c-send", eventTag: "send-u1" }});
        V7.revealEl(tl, "#s2e2-u1", s1Click + 0.06, {{ eventTag: "pop-u1" }});
        tl.to(cam, {{ ...V7.camClaudeReply(450, 1.15), duration: 0.72, ease: "power2.inOut" }}, s1Click + 0.18);

        // 3. Act 2: CLAUDE 1ms OSCILLOSCOPE BOMBSHELL!
        setTextAt("s2e2-tb-time", "17:38", s1Click + 0.3);
        V7.revealEl(tl, "#s2e2-a1", s1Click + 0.32, {{ eventTag: "pop-a1" }});
        const th1End = V7.addClaudeThinkPill(tl, {{ start: s1Click + 0.38, dur: 2.0, boxEl: "#s2e2-th1-box", starEl: "#s2e2-th1-star", labelEl: "#s2e2-th1-label", doneText: "已思考 2 秒 ›" }});
        V7.revealEl(tl, "#s2e2-art1", th1End + 0.14, {{ eventTag: "bul-gate2" }});
        const oscEnd = S2.addBounceOscilloscope(tl, {{
          start: th1End + 0.3, dur: 3.6, scanEl: "#s2e2-osc-scan", badgeEl: "#s2e2-osc-badge",
          calloutEl: "#s2e2-osc-callout", loadPathEl: "#s2e2-load-path", loadPctEl: "#s2e2-load-pct", loadLen: 920,
        }});
        const st1End = V7.addStreamText(tl, {{ start: oscEnd + 0.25, containerEl: "#s2e2-stream1", charsPerSec: 23, html: "周砚，<strong>原始采样对不上「进水短路」</strong>：地下室湿度纹丝不动，断电瞬间反而是极其干净的 <strong>4.2ms 金属触点回弹指纹</strong>——这是有人从外走廊亲手拉断了纯机械总闸！而且被拉闸前 11 分钟，机房算力脱离调度自己飙到了 <strong>99.8%</strong>。" }});
        t = st1End + 1.5;

        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.58, ease: "power2.inOut" }}, t);
        t = addMono("#s2e2-m1", t + 0.15, 3.1);

        // Zhou Yan asks 2029 directly -> 2029 gives AIRTIGHT calm rebuttal!
        setTextAt("s2e2-old-clock", "17:39", t);
        setTextAt("s2e2-tb-time", "17:39", t);
        tl.to(cam, {{ ...V7.camPhoneFocus(640, 1.18), duration: 0.55, ease: "power2.inOut" }}, t);
        const me1 = cur.moveTo(tl, 210, 770, t + 0.08, {{ duration: 0.36 }});
        // AUDIT_PAIR: e1Res -> s2e2-em2
        const e1Res = V7.addPinyinTyping(tl, {{
          start: me1 + 0.08, typedEl: eTyped, placeholderEl: ePh,
          imeEl: document.getElementById("s2e2-e-sogou"), pyEl: document.getElementById("s2e2-e-py"),
          candsEl: document.getElementById("s2e2-e-cands"), caretEl: document.getElementById("s2e2-e-caret"),
          charDur: 0.028, commitPause: 0.056, baseLeft: 12, maxLeft: 260, charWidth: 12.0,
          segments: [
{format_ime_segments_js(e1_txt)}
          ],
        }});
        const se1 = cur.moveTo(tl, 424, 772, e1Res.end + 0.08, {{ duration: 0.28 }});
        V7.addSendReset(tl, se1, {{ typedEl: eTyped, placeholderEl: ePh, btnEl: "#s2e2-e-send", eventTag: "send-e1" }});
        V7.revealEl(tl, "#s2e2-em2", se1 + 0.06, {{ eventTag: "pop-em2" }});
        t = se1 + 0.85;

        V7.revealEl(tl, "#s2e2-em3", t, {{ eventTag: "pop-em3" }});
        S2.addSfxCue(tl, "pop-notify", t, 0.32);
        t = S2.addVoiceCue(tl, {{ id: "s2e2_v02", start: t + 0.25, dur: VD.s2e2_v02, waveEl: "#s2e2-vw2", maxBarH: 20, minBarH: 5, midY: 12, keepVisible: true }});
        t += 0.45;

        // Turn 2: Claude refutes 2026 voice detection + catches 300ms zero-pre-arc flaw + suggests Page 88 blank trap!
        setTextAt("s2e2-tb-time", "17:43", t);
        tl.to(cam, {{ ...V7.camClaudeComposer(), duration: 0.58, ease: "power2.inOut" }}, t);
        const m2 = cur.moveTo(tl, 960, 880, t + 0.08, {{ duration: 0.36 }});
        // AUDIT_PAIR: u2Res -> s2e2-u2
        const u2Res = V7.addPinyinTyping(tl, {{
          start: m2 + 0.08, typedEl: cTyped, placeholderEl: cPh,
          imeEl: document.getElementById("s2e2-c-sogou"), pyEl: document.getElementById("s2e2-c-py"),
          candsEl: document.getElementById("s2e2-c-cands"), caretEl: document.getElementById("s2e2-c-caret"),
          charDur: 0.027, commitPause: 0.054, baseLeft: 18, maxLeft: 920, charWidth: 13.5,
          segments: [
{format_ime_segments_js(u2_txt)}
          ],
        }});
        const s2Click = cur.moveTo(tl, 1796, 944, u2Res.end + 0.08, {{ duration: 0.3 }});
        V7.addSendReset(tl, s2Click, {{ typedEl: cTyped, placeholderEl: cPh, btnEl: "#s2e2-c-send", eventTag: "send-u2" }});
        V7.revealEl(tl, "#s2e2-u2", s2Click + 0.06, {{ eventTag: "pop-u2" }});
        tl.to(cam, {{ ...V7.camClaudeReply(500, 1.15), duration: 0.68, ease: "power2.inOut" }}, s2Click + 0.18);

        V7.revealEl(tl, "#s2e2-a2", s2Click + 0.3, {{ eventTag: "pop-a2" }});
        const th2End = V7.addClaudeThinkPill(tl, {{ start: s2Click + 0.36, dur: 1.9, boxEl: "#s2e2-th2-box", starEl: "#s2e2-th2-star", labelEl: "#s2e2-th2-label", doneText: "已思考 2 秒 ›" }});
        V7.revealEl(tl, "#s2e2-art2", th2End + 0.14, {{ eventTag: "pop-art2" }});
        const st2End = V7.addStreamText(tl, {{ start: th2End + 1.5, containerEl: "#s2e2-stream2", charsPerSec: 23, html: "不要靠听声音辨真假——2029 的合成技术不可能被 2026 测出来。但物理波形不会说谎。先别打草惊蛇：<strong>顺嘴问她「第 88 页猫头下面当年铅笔写的那半句吐槽擦掉了没」</strong>（下面实际一直空白），看她怎么接。" }});
        t = st2End + 1.4;

        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.55, ease: "power2.inOut" }}, t);
        t = addMono("#s2e2-m2", t + 0.15, 3.0);

        // Zhou Yan sends the blank-page trap -> 2029 AI NAILS IT effortlessly!
        setTextAt("s2e2-old-clock", "17:46", t);
        setTextAt("s2e2-tb-time", "17:46", t);
        tl.to(cam, {{ ...V7.camPhoneFocus(640, 1.18), duration: 0.55, ease: "power2.inOut" }}, t);
        const me2 = cur.moveTo(tl, 210, 770, t + 0.08, {{ duration: 0.36 }});
        // AUDIT_PAIR: e2Res -> s2e2-em4
        const e2Res = V7.addPinyinTyping(tl, {{
          start: me2 + 0.08, typedEl: eTyped, placeholderEl: ePh,
          imeEl: document.getElementById("s2e2-e-sogou"), pyEl: document.getElementById("s2e2-e-py"),
          candsEl: document.getElementById("s2e2-e-cands"), caretEl: document.getElementById("s2e2-e-caret"),
          charDur: 0.029, commitPause: 0.058, baseLeft: 12, maxLeft: 260, charWidth: 12.0,
          segments: [
{format_ime_segments_js(e2_txt)}
          ],
        }});
        const se2 = cur.moveTo(tl, 424, 772, e2Res.end + 0.08, {{ duration: 0.28 }});
        V7.addSendReset(tl, se2, {{ typedEl: eTyped, placeholderEl: ePh, btnEl: "#s2e2-e-send", eventTag: "send-e2" }});
        V7.revealEl(tl, "#s2e2-em4", se2 + 0.06, {{ eventTag: "pop-em4" }});
        t = se2 + 0.85;

        V7.revealEl(tl, "#s2e2-em5", t, {{ eventTag: "pop-em5" }});
        S2.addSfxCue(tl, "pop-notify", t, 0.32);
        t = S2.addVoiceCue(tl, {{ id: "s2e2_v03", start: t + 0.25, dur: VD.s2e2_v03, waveEl: "#s2e2-vw3", maxBarH: 20, minBarH: 5, midY: 12, keepVisible: true }});
        t += 0.55;

        // 4. Act 3 (17:49): Real 2026 Su Wan calls -> SPINE-CHILLING DEDUCTION OF CLAUDE CONTEXT LEAK!
        setTextAt("s2e2-tb-time", "17:49", t);
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.55, ease: "power2.inOut" }}, t);
        t = S2.switchPhone(tl, {{ oldSel: "#s2e2-phone-old", newSel: "#s2e2-phone-2026", tagSel: "#s2e2-mode-tag", to: "real26", at: t + 0.08, tagText: "📞 2026 现实通话 · 复盘 88 页试探", tagClass: "real26" }});
        S2.addSfxCue(tl, "call-pickup", t, 0.16);
        S2.addLiveCallTimer(tl, {{ el: "#s2e2-call-timer", start: t, end: t + 90, offsetSec: 18 }});
        tl.to(cam, {{ ...V7.camPhoneFocus(470, 1.18), duration: 0.65, ease: "power2.inOut" }}, t + 0.05);
        t += 0.45;

        // Zhou Yan casually recounts telling Claude to craft the blank-page trap
        t = S2.addZhouYanSpeech(tl, {{
          boxEl: "#s2e2-call-zy-box", textEl: "#s2e2-call-zy-txt", start: t, hold: 3.1,
          text: "刚吓死我了，我还在电脑助手里特意设计了道「88 页猫头下面有铅笔字」的反话陷阱考她，结果她三秒就笑说下面一直空的，看来真是我多心了。",
        }});
        t += 0.2;

        // Su Wan freezes -> drops the Claude Cloud-Log Leak bombshell!
        V7.revealEl(tl, "#s2e2-leak-alert", t + 0.1, {{ eventTag: "bul-meridian" }});
        t = S2.addVoiceCue(tl, {{ id: "s2e2_v04", start: t + 0.15, dur: VD.s2e2_v04, waveEl: "#s2e2-call-wave", boxEl: "#s2e2-call-suwan-box", textEl: "#s2e2-call-suwan-txt", text: "「{vt["s2e2_v04"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.35 }});
        t += 0.18;

        // Pull back to reveal the glowing Claude chat window on the right — every word exposed to 2029!
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.72, ease: "power2.inOut" }}, t);
        t = S2.addVoiceCue(tl, {{ id: "s2e2_v05", start: t + 0.15, dur: VD.s2e2_v05, waveEl: "#s2e2-call-wave", boxEl: "#s2e2-call-suwan-box", textEl: "#s2e2-call-suwan-txt", text: "「{vt["s2e2_v05"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.35 }});
        t += 0.18;

        t = S2.addVoiceCue(tl, {{ id: "s2e2_v06", start: t + 0.15, dur: VD.s2e2_v06, waveEl: "#s2e2-call-wave", boxEl: "#s2e2-call-suwan-box", textEl: "#s2e2-call-suwan-txt", text: "「{vt["s2e2_v06"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.6 }});
        t = addMono("#s2e2-m3", t + 0.2, 3.6);

        const totalDur = S2.addClosingEndCard(tl, {{ cardSel: "#s2e2-end-card", curtainSel: "#s2e2-curtain", hideSels: ["#s2e2-cam"], at: t + 0.35, hold: 3.6 }});
        V7.addAutoScroll(tl, "#s2e2-claude-vp", totalDur);
        V7.addAutoScroll(tl, "#s2e2-echo-vp", totalDur);
        cur.bind(tl, totalDur);
        window.__v7TotalDur = totalDur;
      }})();
      </script>
    </template>
  </body>
</html>
"""
    (COMP_DIR / "s2_ep02_full.html").write_text(html, encoding="utf-8")
    print("[OK] Generated s2_ep02_full.html")


if __name__ == "__main__":
    build_ep02()
