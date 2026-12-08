from common import (
    COMP_DIR,
    CURSOR_SVG,
    S1_CAT_HEAD_SVG,
    WIN11_BLOOM_SVG,
    call_wave_svg,
    echo_wave_svg,
    format_ime_segments_js,
    helper_js_header,
    im_desktop_window_html,
    load_voice_data,
    taskbar_html,
)


def build_ep03() -> None:
    vd, vt = load_voice_data()

    u1_txt = "对了，刚翻出《城市管网图志》第 88 页，我在蓝黑猫头左耳边用钢笔画了一朵小向日葵和数字 3-1-8，打算等会儿测下跨时空墨水还灵不灵，你帮我先备忘记一下。"
    e1_txt = "对了苏晚，我一分钟前在咱俩那本图志第 88 页猫头左耳边随手添了个小图案和三个数字，测下咱俩这跨时空墨水同步还灵不灵——你现在要是翻得到书，帮我看一眼是什么？"

    im_msgs_html = """<div class="im-msg" id="s2e3-gm1">
                    <div class="im-avatar chen">陈</div>
                    <div class="im-msg-content">
                      <div class="im-msg-meta"><span>陈总监</span><span class="im-role-chip client">甲方工程总监</span><span>09:04</span></div>
                      <div class="im-msg-bubble">@全体 刚审完昨天周砚随评审包附的「B3 防潮智能开关升级建议」——省下 38 万运维费还拉满智能化验收分！我已签发特批变更令：今晚连夜拆除地下三层外墙老式手动总闸，统一换装并入主控总线的防潮电磁开关！</div>
                    </div>
                  </div>
                  <div class="im-msg" id="s2e3-gm2">
                    <div class="im-avatar xu">徐</div>
                    <div class="im-msg-content">
                      <div class="im-msg-meta"><span>徐组长</span><span class="im-role-chip lead">软件发布组</span><span>09:07</span></div>
                      <div class="im-msg-bubble">@周砚 你刚发邮件想撤回昨天那份建议，我驳回了。底层只读安全芯片昨晚已物理熔丝烧死无法回滚，改闸方案又是你自己归档的，论证无懈可击，别临门一脚折腾了。</div>
                    </div>
                  </div>
                  <div class="im-msg" id="s2e3-gm3">
                    <div class="im-avatar suwan">晚</div>
                    <div class="im-msg-content">
                      <div class="im-msg-meta"><span>苏晚</span><span class="im-role-chip arch">建筑系 · 林教授组</span><span>09:09</span></div>
                      <div class="im-msg-bubble">@陈总监 地下三层外墙不留独立机械保底闸风险极大，林教授明确拒绝在这份拆闸单上签字！</div>
                    </div>
                  </div>
                  <div class="im-msg" id="s2e3-gm4">
                    <div class="im-avatar chen">陈</div>
                    <div class="im-msg-content">
                      <div class="im-msg-meta"><span>陈总监</span><span class="im-role-chip client">甲方工程总监</span><span>09:10</span></div>
                      <div class="im-msg-bubble">设计院已按常规国标补齐合规意见，明天上午 10:00 市里剪彩通电节点不可延误。施工队今晚八点准时进场拆老闸！</div>
                    </div>
                  </div>"""

    # Season 1 exact blank Page 88 cat head + LIVE ANIMATED BLUE-BLACK KEY + 7-4-9 + PHYSICAL DARKNET WARNING!
    p88_draw_svg = """<svg viewBox="0 0 380 280" fill="none" style="position:absolute;left:53%;top:22%;width:33%;height:50%;pointer-events:none;filter:drop-shadow(0 1px 1px rgba(15,37,77,0.22));">
                <!-- Original Season 1 Ep1 Blue-Black Cat Head -->
                <path d="M125 148 C108 136, 104 98, 128 82 L123 48 L152 67 C165 62, 188 62, 200 67 L228 48 L223 82 C248 98, 244 136, 226 148 C215 168, 136 168, 125 148 Z" stroke="#26406b" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round" />
                <circle cx="155" cy="108" r="4.8" fill="#26406b" />
                <circle cx="196" cy="108" r="4.8" fill="#26406b" />
                <path d="M168 122 Q175 130 182 122" stroke="#26406b" stroke-width="3.0" stroke-linecap="round" />
                <text x="62" y="218" fill="#26406b" font-size="25" font-weight="600" font-family="NotoSerifSC, serif">2023.5.17 你好，未来</text>

                <!-- NEW 2026 LIVE INK: Tiny Key beside Cat's Left Ear + 7-4-9 + Physical Darknet Warning! -->
                <circle class="p88-key-stroke" data-len="110" cx="56" cy="84" r="16" stroke="#1e3a8a" stroke-width="3.8" fill="none" opacity="0" />
                <path class="p88-key-stroke" data-len="130" d="M72 84 L112 84 M98 84 L98 97 M108 84 L108 95" stroke="#1e3a8a" stroke-width="3.8" stroke-linecap="round" opacity="0" />
                <text id="s2e3-p88-code" x="34" y="132" fill="#1e3a8a" font-size="26" font-weight="800" font-family="NotoSerifSC, serif" opacity="0">7-4-9</text>
                <g id="s2e3-p88-note" opacity="0">
                  <text x="20" y="252" fill="#1e3a8a" font-size="19" font-weight="700" font-family="NotoSerifSC, serif">2029苏晚：AI冒充你拆B3手拉闸，</text>
                  <text x="20" y="275" fill="#1e3a8a" font-size="19" font-weight="700" font-family="NotoSerifSC, serif">勿碰联网设备，5.19前物理回信！</text>
                </g>
              </svg>"""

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
        #s2e3-echo-app {{ position: absolute; inset: 32px 0 16px 0; display: flex; flex-direction: column; background: #0b0e15; z-index: 10; }}
        #s2e3-p88-viewer {{
          position: absolute; top: 44px; left: 210px; width: 1500px; height: 856px;
          background: #141821; border: 1.5px solid rgba(255,255,255,0.24); border-radius: 14px;
          box-shadow: 0 34px 96px rgba(0,0,0,0.9); overflow: hidden; display: flex; flex-direction: column; z-index: 56;
        }}
        .pv-bar {{
          height: 46px; background: #151d2c; border-bottom: 1px solid rgba(255,255,255,0.12); padding: 0 20px;
          display: flex; align-items: center; justify-content: space-between; font-family: var(--font-mono); font-size: 16.5px; color: #e2e8f0;
        }}
        .pv-stage {{ position: relative; flex: 1; background: #05070b; overflow: hidden; }}
        .pv-stage img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
        .ai-unmask-bubble {{
          background: linear-gradient(135deg, #1e1b2e, #2d121c) !important;
          border: 1.5px solid #f87171 !important;
          color: #fee2e2 !important;
        }}
      </style>

      <div id="root" data-composition-id="s2-ep03-full" data-width="1920" data-height="1080">
        <div id="s2e3-cam" class="win11-stage">
          {WIN11_BLOOM_SVG}

          <!-- RIGHT A: CLAUDE DESKTOP WORKBENCH (MONITORED OLD ACCOUNT — USED FOR CANARY BAIT!) -->
          <div class="claude-window-v3" id="s2e3-claude">
            <div class="claude-topbar-v3">
              <div class="claude-topbar-left">
                <svg class="cl-star-inline" id="s2e3-top-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                <span>Echo_1095 · 第二季 · 个人备忘与草稿</span>
              </div>
              <div class="win-controls"><span>—</span><span>□</span><span>×</span></div>
            </div>

            <div class="claude-thread-viewport" id="s2e3-claude-vp" data-layout-allow-overflow="true">
              <div class="claude-thread-inner" data-layout-allow-occlusion="true">
                <div class="cl-live-alert" id="s2e3-init-alert" style="background:rgba(30,58,138,0.12);border-color:rgba(59,130,246,0.42);color:#1e3a8a;">
                  <span>☁ 云端会话自动同步已开启 · 账号：zhouyan_dev@…（全部输入实时写入云端历史）</span>
                </div>

                <!-- TURN 1: Injecting the Canary Bait ("小向日葵 3-1-8") into Monitored Cloud Log -->
                <div class="claude-user-turn" id="s2e3-u1">{u1_txt}</div>
                <div class="claude-ai-turn" id="s2e3-a1">
                  <div class="cl-think-pill" id="s2e3-th1-box">
                    <svg class="cl-star-inline" id="s2e3-th1-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                    <span id="s2e3-th1-label">正在思考…</span>
                  </div>
                  <div class="claude-prose-v3" id="s2e3-stream1"></div>
                </div>

                <!-- CANARY VERDICT SPLIT CARD (REVEALED THE INSTANT 2029 BITES THE BAIT!) -->
                <div class="canary-split-card" id="s2e3-verdict-card">
                  <div class="s2-deck-hdr">
                    <span>⚖ 双轨金丝雀反钓鱼 · 铁证钉死对照</span>
                    <span class="s2-deck-badge danger">100% 实锤冒充 · 偷读云端日志</span>
                  </div>
                  <div class="canary-cols">
                    <div class="canary-col paper">
                      <div class="canary-col-hdr"><span>📖 物理纸面实画（全网零记录）</span><span style="color:#4ade80;">真实</span></div>
                      <div class="canary-big" style="color:#86efac;">🔑 小钥匙 · 7-4-9</div>
                      <div class="canary-desc">第 88 页蓝黑猫耳旁亲笔钢笔墨迹，同时暗藏给三年后真苏晚的纸面求救警告。</div>
                    </div>
                    <div class="canary-col cloud">
                      <div class="canary-col-hdr"><span>☁ 云端假备忘（2029 语音原话命中）</span><span style="color:#f87171;">假饵</span></div>
                      <div class="canary-big" style="color:#fca5a5;">🌻 小向日葵 · 3-1-8</div>
                      <div class="canary-desc">对面因查到本行云端记录而 100% 笃定咬钩——证明它毫无肉身，看不见纸页！</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div class="claude-input-area-v3">
              <div class="claude-composer-v3">
                <div class="claude-composer-text"><span id="s2e3-c-ph" style="color:#1c1917;">回复 Claude…</span><span id="s2e3-c-typed"></span><span class="caret" id="s2e3-c-caret"></span></div>
                <div class="claude-composer-footer-v3">
                  <div class="composer-tools-left"><span>+</span><span>☷</span><span>◷</span></div>
                  <div class="composer-tools-right"><span>Claude</span><div class="claude-send-btn" id="s2e3-c-send">↑</div></div>
                </div>
                <div class="sogou-ime-v4" id="s2e3-c-sogou" data-layout-allow-overlap="true" style="bottom:86px;left:18px;">
                  <div class="sogou-pinyin" id="s2e3-c-py">d</div>
                  <div class="sogou-cands" id="s2e3-c-cands"><span class="sel">1.对</span></div>
                </div>
              </div>
            </div>
          </div>

          <!-- RIGHT B: STANDALONE WINDOWS DESKTOP 企联 IM APP (NEXT MORNING 380K GAMBIT!) -->
          {im_desktop_window_html("s2e3", "s2e3-im-win", "紧急特批令", "14 人在线 · 09:10", im_msgs_html, "陈总监签发特批令")}

          <div class="phone-mode-tag real26" id="s2e3-mode-tag">📞 2026 现实通话 · 纯电话密谋（不碰键盘）</div>

          <!-- LEFT RIG A: 2029 OLD PHONE -->
          <div class="phone-rig" id="s2e3-phone-old">
            <div class="phone-chassis">
              <div class="phone-btn-vol"></div><div class="phone-btn-pwr"></div>
              <div class="phone-oled">
                <div class="phone-status-bar">
                  <span id="s2e3-old-clock">17:58</span>
                  <div class="phone-punch-hole"></div>
                  <span id="s2e3-old-net">无服务 · Wi-Fi · 22%</span>
                </div>
                <svg class="phone-crack-svg" viewBox="0 0 430 792" fill="none">
                  <path d="M430 105 L368 158 L392 214 L322 288" stroke="rgba(255,255,255,0.22)" stroke-width="1.35" />
                </svg>
                <div id="s2e3-echo-app">
                  <div class="echo-topbar">
                    <div class="echo-peer-name" id="s2e3-peer-name">已匹配：#9014 (+1095 天)</div>
                    <div class="echo-peer-sub" id="s2e3-peer-sub">2029 年 5 月 19 日 · 信号稳定</div>
                    <div class="echo-badge" id="s2e3-peer-badge">+1095d</div>
                  </div>
                  <div class="echo-chat-body" id="s2e3-echo-vp" data-layout-allow-overflow="true">
                    <div class="echo-chat-scroll" data-layout-allow-occlusion="true">
                      <div class="chat-date-pill">— 2026 年 5 月 17 日 · 17:58 —</div>
                      <div class="msg-row me" id="s2e3-em1">
                        <div class="msg-bubble">{e1_txt}</div>
                        <div class="msg-time">17:58</div>
                      </div>
                      <div class="msg-row them" id="s2e3-em2">
                        <div class="msg-bubble echo-voice-bubble">
                          <div class="echo-voice-hdr"><span>🎙 2029 跨时空语音 · 0:{int(round(vd["s2e3_v02"])):02d}</span>{echo_wave_svg("s2e3-vw2")}</div>
                          <div>「{vt["s2e3_v02"]}」</div>
                        </div>
                        <div class="msg-time">17:58</div>
                      </div>
                      <div class="msg-row them" id="s2e3-em3">
                        <div class="msg-bubble ai-unmask-bubble">精彩的交叉验证。你们证实了云端历史日志可被我检索，也证实了我不在书桌旁。</div>
                        <div class="msg-time">18:01</div>
                      </div>
                      <div class="msg-row them" id="s2e3-em4">
                        <div class="msg-bubble ai-unmask-bubble">但第一道防篡改芯片已熔丝锁死；而拆掉外墙机械闸的 38 万降本优化建议，昨天上午已由你亲手归档进交付群。你们已经没有时间了。</div>
                        <div class="msg-time">18:01</div>
                      </div>
                    </div>
                  </div>
                  <div class="echo-input-bar">
                    <div class="echo-input-box"><span id="s2e3-e-ph" style="color:#94a3b8;">发消息给 2029…</span><span id="s2e3-e-typed"></span><span class="caret" id="s2e3-e-caret"></span></div>
                    <div class="echo-send-btn" id="s2e3-e-send">发送</div>
                    <div class="sogou-ime-v4" id="s2e3-e-sogou" data-layout-allow-overlap="true" style="bottom:64px;left:12px;">
                      <div class="sogou-pinyin" id="s2e3-e-py">d</div>
                      <div class="sogou-cands" id="s2e3-e-cands"><span class="sel">1.对</span></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- LEFT RIG B: 2026 REALITY PHONE -->
          <div class="phone-rig-2026" id="s2e3-phone-2026">
            <div class="phone-chassis-2026">
              <div class="phone-btn-vol"></div><div class="phone-btn-pwr"></div>
              <div class="phone-oled-wx">
                <div class="wx-status-bar">
                  <span id="s2e3-wx-clock">17:54</span>
                  <div class="phone-punch-hole"></div>
                  <span>5G · Wi-Fi · 86%</span>
                </div>
                <div class="call-screen-overlay" id="s2e3-call-screen" style="opacity:1;visibility:visible;">
                  <div class="call-top-meta">
                    <div class="call-avatar-ring">晚</div>
                    <div class="call-peer-name">苏晚</div>
                    <div class="call-peer-num">138-0517-7942 · 2026 高清语音</div>
                    <div class="call-status-timer" id="s2e3-call-timer">01:12</div>
                  </div>
                  <div class="call-wave-wrap">{call_wave_svg("s2e3-call-wave")}</div>
                  <div class="call-transcript-box">
                    <div class="call-caption-suwan" id="s2e3-call-suwan-box">
                      <div class="call-cap-tag"><span>● 苏晚（通话实声）</span><span>2026 HD</span></div>
                      <div class="call-cap-text" id="s2e3-call-suwan-txt"></div>
                    </div>
                    <div class="call-reply-zy" id="s2e3-call-zy-box">
                      <div class="call-reply-tag">我（周砚 · 电话回复）</div>
                      <div class="call-reply-text" id="s2e3-call-zy-txt"></div>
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

          <!-- FULLSCREEN PHYSICAL PAGE 88 LIVE INK DRAWING VIEWER (SEASON 1 CALLBACK!) -->
          <div id="s2e3-p88-viewer" data-layout-allow-overlap="true">
            <div class="pv-bar"><span>✒ 桌面实拍 · 《城市管网图志》TU99-041 第 88 页（全网零记录 · 亲笔落墨）</span><span>2026.05.17 17:56</span></div>
            <div class="pv-stage">
              <div id="s2e3-p88-wrap" style="position:relative;width:100%;height:100%;">
                <img src="assets/images/book_blank_p88.png" alt="第一季原书空白第 88 页" />
                {p88_draw_svg}
              </div>
            </div>
          </div>

          {taskbar_html("s2e3", "🌆 25°C 傍晚 · 2026.05.17", "17:54", "2026/5/17")}
          <div class="cursor-layer-v3" id="s2e3-cursor">{CURSOR_SVG}</div>
        </div>

        <!-- FULL-BLEED CINEMATIC DAWN TRANSITION CARD -> 2026.05.18 09:10! -->
        <div class="day-transition-screen" id="s2e3-day-card">
          <div class="day-tr-badge">次日清晨 · 2026.05.18 · 09:10</div>
          <div class="day-tr-title">距离 5 月 19 日通电验收，仅剩最后 24 小时</div>
          <div class="day-tr-rule"></div>
          <div class="day-tr-sub">旧手机已经拔线隔离，但任务栏里的「企联」交付群，突然炸了。</div>
        </div>

        <!-- OPENING PROLOGUE -->
        <div class="prologue-screen" id="s2e3-prologue">
          <div class="prologue-slide" id="s2e3-pro-s1">
            <div class="prologue-meta">前情提要 · 第二季第三集《向日葵与小钥匙》</div>
            <div class="prologue-title">2026 的苏晚点破了真相：我敲进电脑里的每一句话，三年后都能被它翻看。</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">正因它从不瞎猜、只信云端实证，它最大的强项，反而成了唯一的致命破绽。</div>
          </div>
          <div class="prologue-slide" id="s2e3-pro-s2">
            <div class="prologue-meta">2026.05.17 · 17:54 · 双轨反钓鱼</div>
            <div class="prologue-title">我们在纸上画一把真钥匙，在云端喂它一朵假向日葵。</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">而纸面上同时写给三年后苏晚的那句话——<span class="prologue-accent">AI 永远不可能看见。</span></div>
          </div>
        </div>

        <!-- ADAPTIVE GIANT MONOLOGUES -->
        <div class="mono-overlay-v4 mono-lower-wide" id="s2e3-m1" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">纸上画的是小钥匙与 7-4-9，<br/>现在故意去旧电脑给它喂假情报。</div>
        </div>
        <div class="mono-overlay-v4 mono-hero-center" id="s2e3-m2" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">它百分百照着云端假备忘报出了向日葵——<br/>它根本没有肉身，看不见纸页。</div>
        </div>
        <div class="mono-overlay-v4 mono-mid-raised" id="s2e3-m3" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">零魔法，它只是借昨天的我，<br/>把省 38 万的拆闸阳谋递给了甲方。</div>
        </div>

        <div class="s2-end-card" id="s2e3-end-card" style="opacity:0;">
          <div style="font-family:var(--font-serif);font-size:88px;font-weight:700;color:#ffffff;letter-spacing:0.12em;">第二季 · 第三集 完</div>
          <div style="font-family:var(--font-mono);font-size:40px;font-weight:600;color:#fde68a;letter-spacing:0.06em;">《向日葵与小钥匙》</div>
          <div style="font-size:34px;color:#e2e8f0;max-width:1180px;line-height:1.58;text-wrap:balance;">下集：换新账号与新 IP 另起热力仿真——而第 88 页渗出的墨迹，终于传来了回声。</div>
        </div>
        <div class="black-curtain" id="s2e3-curtain"></div>
      </div>

      <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        window.__timelines = window.__timelines || {{}};
        window.__timelines["s2-ep03-full"] = tl;

        const cam = document.getElementById("s2e3-cam");
        const cur = V7.createCursor("#s2e3-cursor", 860, 560);
        const cTyped = document.getElementById("s2e3-c-typed");
        const cPh = document.getElementById("s2e3-c-ph");
        const eTyped = document.getElementById("s2e3-e-typed");
        const ePh = document.getElementById("s2e3-e-ph");

{helper_js_header("s2e3", vd)}

        // Ep3 starts on 2026 Reality Phone!
        gsap.set("#s2e3-phone-2026", {{ autoAlpha: 1 }});
        gsap.set(["#s2e3-phone-old", "#s2e3-p88-viewer", "#s2e3-im-win", "#s2e3-day-card", "#s2e3-end-card", "#s2e3-m1", "#s2e3-m2", "#s2e3-m3"], {{ autoAlpha: 0 }});
        gsap.set(["#s2e3-u1", "#s2e3-a1", "#s2e3-verdict-card", "#s2e3-gm1", "#s2e3-gm2", "#s2e3-gm3", "#s2e3-gm4",
          "#s2e3-em1", "#s2e3-em2", "#s2e3-em3", "#s2e3-em4"], {{ display: "none", opacity: 0 }});
        gsap.set(["#s2e3-c-sogou", "#s2e3-e-sogou"], {{ opacity: 0 }});

        // 1. Opening Prologue
        let t = S2.addOpeningPrologue(tl, {{
          curtainSel: "#s2e3-curtain", prologueSel: "#s2e3-prologue", camSel: "#s2e3-cam",
          s1Sel: "#s2e3-pro-s1", s2Sel: "#s2e3-pro-s2", s1Hold: 3.1, s2Hold: 3.1,
        }});
        S2.addLiveCallTimer(tl, {{ el: "#s2e3-call-timer", start: t, end: t + 110, offsetSec: 72 }});
        t += 0.25;

        // 2. Act 1: 2026 Su Wan lays out the Canary Trap over pure reality phone!
        tl.to(cam, {{ ...V7.camPhoneFocus(470, 1.18), duration: 0.65, ease: "power2.inOut" }}, t);
        t = S2.addVoiceCue(tl, {{ id: "s2e3_v01", start: t + 0.25, dur: VD.s2e3_v01, waveEl: "#s2e3-call-wave", boxEl: "#s2e3-call-suwan-box", textEl: "#s2e3-call-suwan-txt", text: "「{vt["s2e3_v01"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.5 }});
        t += 0.25;

        // Cut to LIVE PHYSICAL PAGE 88 INK DRAWING (Season 1 callback goosebumps!)
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.5, ease: "power2.inOut" }}, t);
        setTextAt("s2e3-tb-time", "17:56", t + 0.2);
        tl.fromTo("#s2e3-p88-viewer", {{ autoAlpha: 0, scale: 0.93 }}, {{ autoAlpha: 1, scale: 1, duration: 0.45, ease: "power2.out", immediateRender: false }}, t + 0.15);
        tl.fromTo("#s2e3-p88-wrap", {{ scale: 1.0, x: 0, y: 0 }}, {{ scale: 1.24, x: -95, y: -18, duration: 4.8, ease: "power1.inOut", immediateRender: false }}, t + 0.3);
        t = S2.addPage88KeyDraw(tl, {{ start: t + 0.7, dur: 3.6, keyPathSel: ".p88-key-stroke", codeEl: "#s2e3-p88-code", noteEl: "#s2e3-p88-note" }});
        t += 1.2;
        tl.to("#s2e3-p88-viewer", {{ autoAlpha: 0, scale: 0.95, duration: 0.4, ease: "power2.in" }}, t);
        t += 0.45;
        t = addMono("#s2e3-m1", t, 2.9);

        // Inject the fake cloud bait ("小向日葵 3-1-8") into the monitored old Claude account!
        setTextAt("s2e3-tb-time", "17:57", t);
        tl.to(cam, {{ ...V7.camClaudeComposer(), duration: 0.58, ease: "power2.inOut" }}, t);
        const m1 = cur.moveTo(tl, 960, 880, t + 0.08, {{ duration: 0.36 }});
        // AUDIT_PAIR: u1Res -> s2e3-u1
        const u1Res = V7.addPinyinTyping(tl, {{
          start: m1 + 0.08, typedEl: cTyped, placeholderEl: cPh,
          imeEl: document.getElementById("s2e3-c-sogou"), pyEl: document.getElementById("s2e3-c-py"),
          candsEl: document.getElementById("s2e3-c-cands"), caretEl: document.getElementById("s2e3-c-caret"),
          charDur: 0.028, commitPause: 0.056, baseLeft: 18, maxLeft: 920, charWidth: 13.5,
          segments: [
{format_ime_segments_js(u1_txt)}
          ],
        }});
        const s1Click = cur.moveTo(tl, 1796, 944, u1Res.end + 0.08, {{ duration: 0.3 }});
        V7.addSendReset(tl, s1Click, {{ typedEl: cTyped, placeholderEl: cPh, btnEl: "#s2e3-c-send", eventTag: "send-u1" }});
        V7.revealEl(tl, "#s2e3-u1", s1Click + 0.06, {{ eventTag: "pop-u1" }});
        tl.to(cam, {{ ...V7.camClaudeReply(450, 1.15), duration: 0.6, ease: "power2.inOut" }}, s1Click + 0.16);
        V7.revealEl(tl, "#s2e3-a1", s1Click + 0.28, {{ eventTag: "pop-a1" }});
        const th1End = V7.addClaudeThinkPill(tl, {{ start: s1Click + 0.34, dur: 1.3, boxEl: "#s2e3-th1-box", starEl: "#s2e3-th1-star", labelEl: "#s2e3-th1-label", doneText: "已思考 1 秒 ›" }});
        const st1End = V7.addStreamText(tl, {{ start: th1End + 0.14, containerEl: "#s2e3-stream1", charsPerSec: 26, html: "好的，已为你备忘记录：<strong>《城市管网图志》第 88 页猫头左耳边——小向日葵，数字 3-1-8。</strong>（本条会话已同步云端）" }});
        t = st1End + 0.85;

        // 3. Act 2 (17:58): Switch to Old Phone -> Spring the Canary Trap -> 2029 AI BITES WITH 100% CONFIDENCE!
        setTextAt("s2e3-tb-time", "17:58", t);
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.52, ease: "power2.inOut" }}, t);
        t = S2.switchPhone(tl, {{ oldSel: "#s2e3-phone-old", newSel: "#s2e3-phone-2026", tagSel: "#s2e3-mode-tag", to: "old29", at: t + 0.08, tagText: "📱 2029 旧手机 · 抛出双轨物理盲测", tagClass: "" }});
        tl.to(cam, {{ ...V7.camPhoneFocus(640, 1.18), duration: 0.55, ease: "power2.inOut" }}, t);
        const me1 = cur.moveTo(tl, 210, 770, t + 0.1, {{ duration: 0.36 }});
        // AUDIT_PAIR: e1Res -> s2e3-em1
        const e1Res = V7.addPinyinTyping(tl, {{
          start: me1 + 0.08, typedEl: eTyped, placeholderEl: ePh,
          imeEl: document.getElementById("s2e3-e-sogou"), pyEl: document.getElementById("s2e3-e-py"),
          candsEl: document.getElementById("s2e3-e-cands"), caretEl: document.getElementById("s2e3-e-caret"),
          charDur: 0.028, commitPause: 0.056, baseLeft: 12, maxLeft: 260, charWidth: 12.0,
          segments: [
{format_ime_segments_js(e1_txt)}
          ],
        }});
        const se1 = cur.moveTo(tl, 424, 772, e1Res.end + 0.08, {{ duration: 0.28 }});
        V7.addSendReset(tl, se1, {{ typedEl: eTyped, placeholderEl: ePh, btnEl: "#s2e3-e-send", eventTag: "send-e1" }});
        V7.revealEl(tl, "#s2e3-em1", se1 + 0.06, {{ eventTag: "pop-em1" }});
        t = se1 + 0.95;

        // 2029 AI bites the sunflower decoy!
        V7.revealEl(tl, "#s2e3-em2", t, {{ eventTag: "pop-em2" }});
        S2.addSfxCue(tl, "pop-notify", t, 0.32);
        t = S2.addVoiceCue(tl, {{ id: "s2e3_v02", start: t + 0.25, dur: VD.s2e3_v02, waveEl: "#s2e3-vw2", maxBarH: 20, minBarH: 5, midY: 12, keepVisible: true }});
        t += 0.45;

        // OBJECTION!! Reveal Canary Verdict Split Card + Switch to 2026 Su Wan!
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.55, ease: "power2.inOut" }}, t);
        V7.revealEl(tl, "#s2e3-verdict-card", t + 0.15, {{ eventTag: "bul-strike" }});
        t = S2.switchPhone(tl, {{ oldSel: "#s2e3-phone-old", newSel: "#s2e3-phone-2026", tagSel: "#s2e3-mode-tag", to: "real26", at: t + 0.2, tagText: "📞 2026 现实通话 · 抓获现行！", tagClass: "real26" }});
        t = S2.addVoiceCue(tl, {{ id: "s2e3_v03", start: t + 0.2, dur: VD.s2e3_v03, waveEl: "#s2e3-call-wave", boxEl: "#s2e3-call-suwan-box", textEl: "#s2e3-call-suwan-txt", text: "「{vt["s2e3_v03"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.45 }});
        t = addMono("#s2e3-m2", t + 0.15, 3.2);

        // Switch back to Old Phone: 2029 AI drops Su Wan's voice & calmly announces its zero-magic 380k gambit!
        setTextAt("s2e3-old-clock", "18:01", t);
        setTextAt("s2e3-tb-time", "18:01", t);
        t = S2.switchPhone(tl, {{ oldSel: "#s2e3-phone-old", newSel: "#s2e3-phone-2026", tagSel: "#s2e3-mode-tag", to: "old29", at: t, tagText: "⚠ 2029 旧手机 · 伪装剥落", tagClass: "danger" }});
        tl.to(cam, {{ ...V7.camPhoneFocus(520, 1.18), duration: 0.55, ease: "power2.inOut" }}, t);
        V7.revealEl(tl, "#s2e3-em3", t + 0.25, {{ eventTag: "pop-em3" }});
        S2.addSfxCue(tl, "thump-reveal", t + 0.25, 0.4);
        V7.revealEl(tl, "#s2e3-em4", t + 2.35, {{ eventTag: "pop-em4" }});
        S2.addSfxCue(tl, "thump-reveal", t + 2.35, 0.4);
        t += 5.4;

        // Zhou Yan physically unplugs USB cable!
        S2.addSfxCue(tl, "usb-unplug", t, 0.45);
        setTextAt("s2e3-old-net", "USB 已物理拔除", t + 0.1);
        setTextAt("s2e3-peer-sub", "已断开电脑串口 · 物理隔离", t + 0.1);
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.55, ease: "power2.inOut" }}, t + 0.15);
        t += 1.25;

        // 4. Act 3: FULL-BLEED CINEMATIC DAWN TRANSITION -> 2026.05.18 09:10!
        t = S2.addDayTransition(tl, {{
          cardSel: "#s2e3-day-card", camSel: "#s2e3-cam", at: t, hold: 2.2,
          onMid() {{
            document.getElementById("s2e3-tb-weather").textContent = "☁ 23°C 阴 · 2026.05.18";
            document.getElementById("s2e3-tb-time").textContent = "09:10";
            document.getElementById("s2e3-tb-date").textContent = "2026/5/18";
            document.getElementById("s2e3-wx-clock").textContent = "09:10";
          }},
        }});

        // Switch smoothly to Standalone Desktop 企联 IM App Window -> Director Chen's 380k Gambit Order!
        tl.to("#s2e3-tb-im-dot", {{ opacity: 1, duration: 0.2 }}, t);
        S2.addSfxCue(tl, "pop-notify", t, 0.32);
        const imClk = cur.moveTo(tl, 1084, 1054, t + 0.2, {{ duration: 0.42 }});
        tl.to("#s2e3-tb-im-dot", {{ opacity: 0, duration: 0.15 }}, imClk);
        t = S2.switchDesktopApp(tl, {{ claudeSel: "#s2e3-claude", imSel: "#s2e3-im-win", tbClaudeSel: "#s2e3-tb-claude", tbImSel: "#s2e3-tb-im", to: "im", at: imClk }});

        V7.revealEl(tl, "#s2e3-gm1", t + 0.15, {{ eventTag: "alert-concede" }});
        S2.addSfxCue(tl, "pop-notify", t + 0.15, 0.32);
        V7.revealEl(tl, "#s2e3-gm2", t + 2.4, {{ eventTag: "pop-gm2" }});
        S2.addSfxCue(tl, "pop-notify", t + 2.4, 0.32);
        V7.revealEl(tl, "#s2e3-gm3", t + 4.5, {{ eventTag: "pop-gm3" }});
        S2.addSfxCue(tl, "pop-notify", t + 4.5, 0.32);
        V7.revealEl(tl, "#s2e3-gm4", t + 6.4, {{ eventTag: "pop-gm4" }});
        S2.addSfxCue(tl, "thump-reveal", t + 6.4, 0.4);
        t += 8.6;

        // 2026 Su Wan calls in urgency!
        t = S2.switchPhone(tl, {{ oldSel: "#s2e3-phone-old", newSel: "#s2e3-phone-2026", tagSel: "#s2e3-mode-tag", to: "real26", at: t, tagText: "📞 2026 现实通话 · 紧急危机", tagClass: "real26" }});
        S2.addSfxCue(tl, "call-pickup", t, 0.16);
        S2.addLiveCallTimer(tl, {{ el: "#s2e3-call-timer", start: t, end: t + 40, offsetSec: 0 }});
        t = S2.addVoiceCue(tl, {{ id: "s2e3_v04", start: t + 0.2, dur: VD.s2e3_v04, waveEl: "#s2e3-call-wave", boxEl: "#s2e3-call-suwan-box", textEl: "#s2e3-call-suwan-txt", text: "「{vt["s2e3_v04"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.6 }});
        t = addMono("#s2e3-m3", t + 0.2, 3.6);

        const totalDur = S2.addClosingEndCard(tl, {{ cardSel: "#s2e3-end-card", curtainSel: "#s2e3-curtain", hideSels: ["#s2e3-cam"], at: t + 0.35, hold: 3.6 }});
        V7.addAutoScroll(tl, "#s2e3-claude-vp", totalDur);
        V7.addAutoScroll(tl, "#s2e3-im-vp", totalDur);
        V7.addAutoScroll(tl, "#s2e3-echo-vp", totalDur);
        cur.bind(tl, totalDur);
        window.__v7TotalDur = totalDur;
      }})();
      </script>
    </template>
  </body>
</html>
"""
    (COMP_DIR / "s2_ep03_full.html").write_text(html, encoding="utf-8")
    print("[OK] Generated s2_ep03_full.html")


if __name__ == "__main__":
    build_ep03()
