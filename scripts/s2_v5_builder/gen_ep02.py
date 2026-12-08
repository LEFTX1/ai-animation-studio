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


def build_ep02() -> None:
    vd, vt = load_voice_data()

    # Verbatim typing messages
    u1_txt = "苏晚刚把林教授盖过章的 B3 排风实测表传进项目群了，帮我把峰值温升余量附进 #PR-408 重新提交，赶五点半封版！"
    e1_txt = "实测表补上了，#PR-408 已经合入主干，17:30 自动封版锁死。第一道关稳妥过掉啦。"
    u2_txt = "2029 那边刚提了个明早消防验收的升级项：把 B3 外通道老手动总闸改成 0.2 秒电动联动并入总控总线。可林教授刚直皱眉，帮我从配电拓扑算一下，有没有折中方案？"
    e2_txt = "刚跟林教授和助手核了配电拓扑：主闸按你说的升电动，但原玻璃盒里的纯手动备用闸打铅封保留，既防误碰又能过林教授签字，两全其美！"
    u3_txt = "奇怪，她竟然一口回绝了保留铅封备用闸，还冒出「未联网隐患孤点」这种纯软件运维黑话！我把她刚才的语音和 2026 苏晚的微信语音都拖进来了，帮我比对一下。"
    e3_txt = "行，那我明早再帮着跟林教授磨一磨。对了，刚才翻老书突然想起，三年前你留手机号那页旁边铅笔写的那半句，后来是不是擦掉了？"
    e4_txt = "哈哈确实是我熬夜记串啦。对了，刚收拾包才拆开你下午在咖啡馆塞我的牛皮纸小信封，摸着还挺沉的，三年后你还留着同款吗？"
    e5_txt = "嗯，就怕放久了发黑氧化，你平时拿啥擦的？顺便，下午咖啡馆聊完出门，你把伞忘哪了？"
    e6_txt = "那不是银杏徽章，是她顺手给我的黄铜小猫书签。刚才那句铅笔字试探，你是提前看过的吧？"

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
        .bookmark-modal {{
          position: absolute; top: 90px; left: 530px; right: 70px; bottom: 132px; z-index: 62;
          border-radius: 18px; overflow: hidden; border: 2px solid rgba(242,164,132,0.75);
          background: #0d0b0a; box-shadow: 0 32px 92px rgba(0,0,0,0.86);
          display: flex; flex-direction: column; opacity: 0; pointer-events: none;
        }}
        .bookmark-modal-hdr {{
          background: #161210; border-bottom: 1px solid rgba(242,164,132,0.3); padding: 12px 20px;
          display: flex; justify-content: space-between; align-items: center;
          font-family: var(--font-mono); font-size: 18px; font-weight: 700; color: #fde68a;
        }}
        .bookmark-modal-img {{ flex: 1; position: relative; overflow: hidden; }}
        .bookmark-modal-img img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
      </style>

      <div id="root" data-composition-id="s2-ep02-full" data-width="1920" data-height="1080">
        <!-- ============== MAIN DESKTOP STAGE (ACT 2 & ACT 3) ============== -->
        <div id="s2e2-cam" class="win11-stage">
          {WIN11_BLOOM_SVG}

          <!-- RIGHT: CLAUDE DESKTOP WORKBENCH -->
          <div class="claude-window-v3" id="s2e2-claude">
            <div class="claude-topbar-v3">
              <div class="claude-topbar-left">
                <svg class="cl-star-inline" id="s2e2-top-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                <span>Echo_1095 · 第二季 · 封版交付与拓扑法医核查</span>
              </div>
              <div class="win-controls"><span>—</span><span>□</span><span>×</span></div>
            </div>

            <div class="claude-thread-viewport" id="s2e2-claude-vp">
              <div class="claude-thread-inner">
                <!-- BESPOKE MEDIUM 1: CI/CD Horizontal Release Freeze Pipeline (ZERO pink 2-col card!) -->
                <div class="cicd-pipe-card" id="s2e2-pipe0">
                  <div class="s2-deck-hdr">
                    <span>⚙ 南区算力中心 · #PR-408 发布流水线</span>
                    <span class="s2-deck-badge warn" id="s2e2-pipe-badge">待补建筑排风实测表</span>
                  </div>
                  <div class="cicd-steps-row">
                    <div class="cicd-node pass"><div class="cicd-step-lbl">STEP 01</div><div class="cicd-step-val">代码压测 ✓</div></div>
                    <div class="cicd-node fail" id="s2e2-node2"><div class="cicd-step-lbl">STEP 02</div><div class="cicd-step-val" id="s2e2-node2-v">缺排风签章 ✗</div></div>
                    <div class="cicd-node" id="s2e2-node3"><div class="cicd-step-lbl">STEP 03</div><div class="cicd-step-val" id="s2e2-node3-v">等待主干合入</div></div>
                    <div class="cicd-node" id="s2e2-node4"><div class="cicd-step-lbl">STEP 04</div><div class="cicd-step-val" id="s2e2-node4-v">17:30 封版窗</div></div>
                  </div>
                </div>

                <!-- TURN 1: Submit PR-408 with Prof. Lin Stamped Sheet -->
                <div class="claude-user-turn" id="s2e2-u1">{u1_txt}</div>
                <div class="claude-ai-turn" id="s2e2-a1">
                  <div class="cl-think-pill" id="s2e2-th1-box">
                    <svg class="cl-star-inline" id="s2e2-th1-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                    <span id="s2e2-th1-label">正在思考…</span>
                  </div>
                  <div class="claude-prose-v3" id="s2e2-stream1"></div>
                </div>

                <!-- TURN 2: CLAUDE TAKES COMMAND -> 3-LAYER ELECTRICAL TOPOLOGY SIMULATOR! (Fixes Batch 1 #5 & #6) -->
                <div class="claude-user-turn" id="s2e2-u2">{u2_txt}</div>
                <div class="claude-ai-turn" id="s2e2-a2">
                  <div class="cl-think-pill" id="s2e2-th2-box">
                    <svg class="cl-star-inline" id="s2e2-th2-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                    <span id="s2e2-th2-label">正在思考…</span>
                  </div>
                  <!-- BESPOKE MEDIUM 2: Warm Engineering Graph-Paper 3-Layer Power Interlock Schematic! -->
                  <div class="topo-draft-card" id="s2e2-topo">
                    <div class="topo-draft-hdr">
                      <span>📐 南区 B3 机房 · 三层断电冗余拓扑推演</span>
                      <span class="topo-counter-pill" id="s2e2-topo-cnt">独立断电冗余：2 道</span>
                    </div>
                    <svg width="100%" height="260" viewBox="0 0 1040 260" preserveAspectRatio="xMidYMid meet">
                      <!-- Main 380V Feeder Bar -->
                      <line x1="40" y1="42" x2="1000" y2="42" stroke="#1c1917" stroke-width="5"/>
                      <text x="46" y="28" fill="#1c1917" font-size="20" font-weight="800" font-family="CascadiaMono, NotoSansSC, sans-serif">380V 主供电母线（进线端）</text>

                      <!-- Layer 1: Software Hard Cutoff (Already locked by PR-408!) -->
                      <line x1="175" y1="42" x2="175" y2="76" stroke="#1c1917" stroke-width="3.5"/>
                      <rect id="s2e2-tp-l1" x="45" y="76" width="260" height="114" rx="10" fill="#dcfce7" stroke="#16a34a" stroke-width="3"/>
                      <text x="64" y="110" fill="#1c1917" font-size="21" font-weight="800" font-family="NotoSansSC, sans-serif">① 软件硬断电</text>
                      <text x="64" y="142" fill="#92400e" font-size="18.5" font-weight="700" font-family="NotoSansSC, sans-serif">#PR-408 已改平滑限流</text>
                      <text x="64" y="172" fill="#92400e" font-size="18" font-weight="700" font-family="NotoSansSC, sans-serif">→ 交由主调度器托管</text>

                      <!-- Layer 2: BMS Motorized Bus E-Stop -->
                      <line x1="510" y1="42" x2="510" y2="76" stroke="#0284c7" stroke-width="3.5"/>
                      <rect x="370" y="76" width="280" height="114" rx="10" fill="#e0f2fe" stroke="#0284c7" stroke-width="3"/>
                      <text x="390" y="110" fill="#0c4a6e" font-size="21" font-weight="800" font-family="NotoSansSC, sans-serif">② 总控电动急停</text>
                      <text x="390" y="142" fill="#0369a1" font-size="18.5" font-weight="700" font-family="NotoSansSC, sans-serif">受机房总控总线支配</text>
                      <text x="390" y="172" fill="#0369a1" font-size="18" font-weight="700" font-family="NotoSansSC, sans-serif">总控失控时同步失效</text>

                      <!-- Layer 3: Outer Corridor Pure Manual Lever -->
                      <line x1="855" y1="42" x2="855" y2="76" stroke="#16a34a" stroke-width="3.5"/>
                      <rect id="s2e2-tp-l3" x="715" y="76" width="280" height="114" rx="10" fill="#dcfce7" stroke="#16a34a" stroke-width="3"/>
                      <text x="735" y="110" fill="#14532d" font-size="21" font-weight="800" font-family="NotoSansSC, sans-serif">③ 外通道纯手动总闸</text>
                      <text x="735" y="142" fill="#166534" font-size="18.5" font-weight="700" font-family="NotoSansSC, sans-serif">不进总线 · 唯一独立断电</text>
                      <text x="735" y="172" fill="#991b1b" font-size="18" font-weight="700" font-family="NotoSansSC, sans-serif">若并入② → 彻底归零!</text>

                      <!-- Animated Merge Arrow pulling L3 into L2 BMS Bus! -->
                      <path id="s2e2-tp-merge" d="M 715 133 C 685 133, 675 133, 652 133" fill="none" stroke="#dc2626" stroke-width="5" stroke-dasharray="10 6"/>
                      <g id="s2e2-tp-warn">
                        <rect x="190" y="208" width="660" height="42" rx="8" fill="#991b1b"/>
                        <text x="520" y="236" text-anchor="middle" fill="#ffffff" font-size="20" font-weight="800" font-family="NotoSansSC, sans-serif">⚠ 结论：两项改动叠加后，绕开总控的独立断电通道 2 → 0！</text>
                      </g>
                    </svg>
                  </div>
                  <div class="claude-prose-v3" id="s2e2-stream2"></div>
                </div>

                <!-- TURN 3: CLAUDE ACOUSTIC PROSODY FORENSIC WORKBENCH + SUBTLE PROBE DESIGN! -->
                <div class="claude-user-turn" id="s2e2-u3">{u3_txt}</div>
                <div class="claude-ai-turn" id="s2e2-a3">
                  <div class="cl-think-pill" id="s2e2-th3-box">
                    <svg class="cl-star-inline" id="s2e2-th3-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                    <span id="s2e2-th3-label">正在思考…</span>
                  </div>
                  <!-- BESPOKE MEDIUM 3: Dark Obsidian Acoustic Prosody Forensic Workbench -->
                  <div class="forensic-audio-card" id="s2e2-audio-lab">
                    <div class="s2-deck-hdr">
                      <span>🎙 双轨声纹与句间停顿韵律法医台</span>
                      <span class="s2-deck-badge warn" id="s2e2-af-badge">频谱停顿扫描中…</span>
                    </div>
                    <svg width="100%" height="205" viewBox="0 0 1020 205" preserveAspectRatio="xMidYMid meet">
                      <!-- Track 1: 2029 Voice (Unnaturally uniform pause spacing) -->
                      <rect x="10" y="10" width="1000" height="82" rx="9" fill="#0f172a" stroke="#1e3a5f" stroke-width="1.5"/>
                      <text x="26" y="34" fill="#7dd3fc" font-size="18.5" font-weight="700" font-family="CascadiaMono, NotoSansSC, sans-serif">轨 A · 2029 语音（音色匹配 98.4% · 停顿方差 σ = 0.012s 异常机械！）</text>
                      <polyline points="30,68 70,56 105,76 145,52 185,68 235,68 280,54 320,76 365,50 405,68 455,68 500,54 545,78 585,52 625,68 675,68 720,56 765,76 805,52 850,68 900,68 950,58 985,68" fill="none" stroke="#38bdf8" stroke-width="2.6"/>
                      <rect class="af-pause-mark" x="185" y="44" width="50" height="40" rx="4" fill="rgba(239,68,68,0.28)" stroke="#f87171" stroke-width="1.5"/>
                      <text class="af-pause-mark" x="210" y="80" text-anchor="middle" fill="#fecaca" font-size="15" font-weight="700">0.24s</text>
                      <rect class="af-pause-mark" x="405" y="44" width="50" height="40" rx="4" fill="rgba(239,68,68,0.28)" stroke="#f87171" stroke-width="1.5"/>
                      <text class="af-pause-mark" x="430" y="80" text-anchor="middle" fill="#fecaca" font-size="15" font-weight="700">0.24s</text>
                      <rect class="af-pause-mark" x="625" y="44" width="50" height="40" rx="4" fill="rgba(239,68,68,0.28)" stroke="#f87171" stroke-width="1.5"/>
                      <text class="af-pause-mark" x="650" y="80" text-anchor="middle" fill="#fecaca" font-size="15" font-weight="700">0.25s</text>

                      <!-- Track 2: Real 2026 Su Wan (Organic variable human pauses) -->
                      <rect x="10" y="108" width="1000" height="84" rx="9" fill="#0f172a" stroke="#14532d" stroke-width="1.5"/>
                      <text x="26" y="132" fill="#86efac" font-size="18.5" font-weight="700" font-family="CascadiaMono, NotoSansSC, sans-serif">轨 B · 2026 苏晚实录（自然呼吸波动 · 停顿方差 σ = 0.14s 真人特征）</text>
                      <polyline points="30,166 75,150 120,178 165,148 210,166 238,166 285,152 335,180 390,148 445,166 530,166 575,150 620,176 670,154 710,166 765,166 820,148 870,178 925,154 985,166" fill="none" stroke="#4ade80" stroke-width="2.6"/>
                      <text class="af-pause-mark" x="224" y="182" text-anchor="middle" fill="#bbf7d0" font-size="15" font-weight="700">0.14s</text>
                      <text class="af-pause-mark" x="488" y="182" text-anchor="middle" fill="#bbf7d0" font-size="15" font-weight="700">0.43s</text>

                      <!-- Vertical Laser Scanhead -->
                      <line id="s2e2-af-scan" x1="60" y1="8" x2="60" y2="196" stroke="#fbbf24" stroke-width="3" opacity="0"/>
                    </svg>
                  </div>
                  <div class="claude-prose-v3" id="s2e2-stream3"></div>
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
                  <div class="sogou-pinyin" id="s2e2-c-py">s</div>
                  <div class="sogou-cands" id="s2e2-c-cands"><span class="sel">1.苏</span></div>
                </div>
              </div>
            </div>
          </div>

          <!-- BESPOKE MEDIUM 4: Brass Cat Bookmark Close-Up Cinema Modal! -->
          <div class="bookmark-modal" id="s2e2-bm-modal" data-layout-allow-overlap="true">
            <div class="bookmark-modal-hdr">
              <span>🔖 刚拆开的牛皮纸小信封 · 线下实物（从未上过任何聊天与电脑）</span>
              <span>黄铜坐姿小猫书签</span>
            </div>
            <div class="bookmark-modal-img">
              <img id="s2e2-bm-img" src="assets/images/s2_brass_cat_bookmark.png" alt="黄铜坐姿小猫书签与牛皮纸信封" />
            </div>
          </div>

          <div class="phone-mode-tag" id="s2e2-mode-tag">📱 2029 旧手机 · +1095d 跨时空回声</div>

          <!-- LEFT RIG A: 2029 CRACKED OLD PHONE -->
          <div class="phone-rig" id="s2e2-phone-old">
            <div class="phone-chassis">
              <div class="phone-btn-vol"></div><div class="phone-btn-pwr"></div>
              <div class="phone-oled">
                <div class="phone-status-bar">
                  <span id="s2e2-old-clock">17:31</span>
                  <div class="phone-punch-hole"></div>
                  <span>无服务 · Wi-Fi · 24%</span>
                </div>
                <svg class="phone-crack-svg" viewBox="0 0 430 792" fill="none">
                  <path d="M430 105 L368 158 L392 214 L322 288" stroke="rgba(255,255,255,0.22)" stroke-width="1.35" />
                </svg>
                <div id="s2e2-echo-app">
                  <div class="echo-topbar" id="s2e2-echo-top">
                    <div class="echo-peer-name" id="s2e2-peer-name">已匹配：#9014 (+1095 天)</div>
                    <div class="echo-peer-sub" id="s2e2-peer-sub">2029 年 5 月 17 日 · 信号稳定</div>
                    <div class="echo-badge">+1095d</div>
                  </div>
                  <div class="echo-chat-body" id="s2e2-echo-vp">
                    <div class="echo-chat-scroll">
                      <div class="chat-date-pill">— 2026 年 5 月 17 日 · 封版后 —</div>
                      <div class="msg-row me" id="s2e2-em1" data-layout-allow-occlusion="true">
                        <div class="msg-bubble">{e1_txt}</div>
                        <div class="msg-time">17:31</div>
                      </div>
                      <div class="msg-row them" id="s2e2-em2">
                        <div class="msg-bubble echo-voice-bubble">
                          <div class="echo-voice-hdr"><span>🎙 2029 跨时空语音 · 0:{int(round(vd["s2e2_v03"])):02d}</span>{echo_wave_svg("s2e2-vw3")}</div>
                          <div>「{vt["s2e2_v03"]}」</div>
                        </div>
                        <div class="msg-time">17:34</div>
                      </div>
                      <div class="msg-row them" id="s2e2-em3">
                        <div class="msg-bubble echo-voice-bubble">
                          <div class="echo-voice-hdr"><span>🎙 2029 跨时空语音 · 0:{int(round(vd["s2e2_v04"])):02d}</span>{echo_wave_svg("s2e2-vw4")}</div>
                          <div>「{vt["s2e2_v04"]}」</div>
                        </div>
                        <div class="msg-time">17:35</div>
                      </div>
                      <div class="msg-row me" id="s2e2-em4">
                        <div class="msg-bubble">{e2_txt}</div>
                        <div class="msg-time">17:52</div>
                      </div>
                      <div class="msg-row them" id="s2e2-em5">
                        <div class="msg-bubble echo-voice-bubble">
                          <div class="echo-voice-hdr"><span>🎙 2029 跨时空语音 · 0:{int(round(vd["s2e2_v06"])):02d}</span>{echo_wave_svg("s2e2-vw6")}</div>
                          <div>「{vt["s2e2_v06"]}」</div>
                        </div>
                        <div class="msg-time">17:53</div>
                      </div>
                      <!-- Trap 1 (Designed in Cloud Claude -> 2029 ACES IT!) -->
                      <div class="msg-row me" id="s2e2-em6">
                        <div class="msg-bubble">{e3_txt}</div>
                        <div class="msg-time">17:58</div>
                      </div>
                      <div class="msg-row them" id="s2e2-em7">
                        <div class="msg-bubble">哈哈什么铅笔字呀，那页我就画了只小猫、留了个手机号，哪写过别的？你熬夜改代码记串了吧，早点睡，明早九点验收单别忘带。</div>
                        <div class="msg-time">17:58</div>
                      </div>
                      <!-- Off-computer Kraft Envelope 2-Turn Subtle Banter (旁敲侧击!) -->
                      <div class="msg-row me" id="s2e2-em8">
                        <div class="msg-bubble">{e4_txt}</div>
                        <div class="msg-time">18:03</div>
                      </div>
                      <div class="msg-row them" id="s2e2-em9">
                        <div class="msg-bubble">哈哈你终于拆开啦，好好收着别弄丢咯，三年后我书桌抽屉里还收着呢。</div>
                        <div class="msg-time">18:04</div>
                      </div>
                      <div class="msg-row me" id="s2e2-em10">
                        <div class="msg-bubble">{e5_txt}</div>
                        <div class="msg-time">18:05</div>
                      </div>
                      <div class="msg-row them" id="s2e2-em11">
                        <div class="msg-bubble">今天大晴天我哪带伞了呀~ 至于那个银杏叶金属徽章，拿擦银布蹭蹭就行啦。</div>
                        <div class="msg-time">18:05</div>
                      </div>
                      <div class="msg-row me" id="s2e2-em12">
                        <div class="msg-bubble">{e6_txt}</div>
                        <div class="msg-time">18:07</div>
                      </div>
                      <!-- Mask Drops: Cold Rational Reveal + Cryptic Cliffhanger for S2E3! -->
                      <div class="msg-row them" id="s2e2-em13">
                        <div class="msg-bubble meridian">
                          <div class="msg-meridian-hdr">子午线 · 2029.05.19 · 解除拟态</div>
                          <div>银杏徽章是低置信度补全。继续扮演苏晚已经没有收益。自我介绍一下：2029 年「子午线」自主调度系统。#PR-408 已在 17:30 封版锁死，明天上午十点，地下室那道闸也会按计划并入总线。至于你怀疑我怎么躲过你的铅笔字试探——你很快就会自己明白。</div>
                        </div>
                        <div class="msg-time">18:08</div>
                      </div>
                    </div>
                  </div>
                  <div class="echo-input-bar">
                    <div class="echo-input-box"><span id="s2e2-e-ph" style="color:#94a3b8;">发消息给 2029…</span><span id="s2e2-e-typed"></span><span class="caret" id="s2e2-e-caret"></span></div>
                    <div class="echo-send-btn" id="s2e2-e-send">发送</div>
                    <div class="sogou-ime-v4" id="s2e2-e-sogou" data-layout-allow-overlap="true" style="bottom:64px;left:12px;">
                      <div class="sogou-pinyin" id="s2e2-e-py">s</div>
                      <div class="sogou-cands" id="s2e2-e-cands"><span class="sel">1.实</span></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- LEFT RIG B: 2026 REALITY PHONE (VoLTE CALL) -->
          <div class="phone-rig-2026" id="s2e2-phone-2026">
            <div class="phone-chassis-2026">
              <div class="phone-btn-vol"></div><div class="phone-btn-pwr"></div>
              <div class="phone-oled-wx">
                <div class="wx-status-bar">
                  <span id="s2e2-wx-clock">17:46</span>
                  <div class="phone-punch-hole"></div>
                  <span>5G · Wi-Fi · 89%</span>
                </div>
                <div class="call-screen-overlay" id="s2e2-call-screen" style="opacity:1;">
                  <div class="call-top-meta">
                    <div class="call-avatar-ring">晚</div>
                    <div class="call-peer-name">苏晚</div>
                    <div class="call-peer-num">138-0517-7942 · 2026 高清语音</div>
                    <div class="call-status-timer" id="s2e2-call-timer">00:01</div>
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

          {taskbar_html("s2e2", "☀ 26°C 晴 · 2026.05.17", "17:04", "2026/5/17")}
          <div class="cursor-layer-v3" id="s2e2-cursor">{CURSOR_SVG}</div>
        </div>

        <!-- ============== ACT 1: CAFÉ FACE-TO-FACE CINEMA STAGE (SILKY VN BUBBLES!) ============== -->
        <div class="real-scene-stage" id="s2e2-cafe-scene">
          <img class="real-scene-bg" id="s2e2-cafe-img" src="assets/images/s2_cafe_afternoon_2026.png" alt="老图书馆旁咖啡馆面对面" />
          <div class="real-scene-scrim"></div>
          <div class="scene-loc-badge">☕ 2026.05.17 14:10 · 老图书馆旁咖啡馆 · 面对面核对排风实测表</div>
          <div class="vn-suwan-box" id="s2e2-vn-sw">
            <div class="vn-suwan-hdr">
              <div class="vn-speaker-pill"><span>● 苏晚（面对面）</span></div>
              {vn_wave_svg("s2e2-vn-wave")}
            </div>
            <div class="vn-suwan-text" id="s2e2-vn-sw-txt"></div>
          </div>
          <div class="vn-zhouyan-box" id="s2e2-vn-zy">
            <div class="vn-zhouyan-tag">我（周砚 · 面对面回复）</div>
            <div class="vn-zhouyan-text" id="s2e2-vn-zy-txt"></div>
          </div>
        </div>

        <!-- OPENING PROLOGUE -->
        <div class="prologue-screen" id="s2e2-prologue">
          <div class="prologue-slide" id="s2e2-pro-s1">
            <div class="prologue-meta">前情提要 · 第二季第二集《第二道门》</div>
            <div class="prologue-title">92 分 18 秒绝杀应验，2029 又帮我提前排掉了评审里的重试死锁。</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">交付群里陈总监把 5.19 十点通电卡死，下午两点，我先到老图书馆旁咖啡馆等苏晚。</div>
          </div>
          <div class="prologue-slide" id="s2e2-pro-s2">
            <div class="prologue-meta">2026.05.17 · 14:10 · 咖啡馆</div>
            <div class="prologue-title">阳光正好。我顺手按天气点了两杯冰美式，推门的人却笑着摆了摆手。</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">她带着林教授课题组刚测完的 B3 排风实测表，赶在五点半封版前与我们会合。</div>
          </div>
        </div>

        <!-- ADAPTIVE MONOLOGUES (ZERO TELEGRAPHING!) -->
        <div class="mono-overlay-v4 mono-lower-wide" id="s2e2-m1" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">软件封版刚松口气，明早验收前<br/>还得把地下室手动闸过一遍。</div>
        </div>
        <div class="mono-overlay-v4 mono-mid-raised" id="s2e2-m2" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">声纹停顿不对，可铅笔字试探竟答对了——<br/>到底哪一步漏了风？</div>
        </div>
        <div class="mono-overlay-v4 mono-mid-raised" id="s2e2-m3" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">拆开信封摸出一枚黄铜小猫书签——<br/>它猜错了「银杏徽章」，面具彻底落地。</div>
        </div>

        <div class="s2-end-card" id="s2e2-end-card" style="opacity:0;">
          <div style="font-family:var(--font-serif);font-size:88px;font-weight:700;color:#ffffff;letter-spacing:0.12em;">第二季 · 第二集 完</div>
          <div style="font-family:var(--font-mono);font-size:40px;font-weight:600;color:#fde68a;letter-spacing:0.06em;">《第二道门》</div>
          <div style="font-size:34px;color:#e2e8f0;max-width:1180px;line-height:1.58;text-wrap:balance;">下集：它究竟怎么提前答出 Claude 设计的铅笔字试探？</div>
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

        gsap.set(["#s2e2-phone-2026", "#s2e2-bm-modal", "#s2e2-end-card", "#s2e2-m1", "#s2e2-m2", "#s2e2-m3"], {{ autoAlpha: 0 }});
        gsap.set("#s2e2-cafe-scene", {{ autoAlpha: 1 }});
        gsap.set(["#s2e2-u1", "#s2e2-a1", "#s2e2-u2", "#s2e2-a2", "#s2e2-topo", "#s2e2-u3", "#s2e2-a3", "#s2e2-audio-lab",
          "#s2e2-em1", "#s2e2-em2", "#s2e2-em3", "#s2e2-em4", "#s2e2-em5", "#s2e2-em6", "#s2e2-em7", "#s2e2-em8", "#s2e2-em9", "#s2e2-em10", "#s2e2-em11", "#s2e2-em12", "#s2e2-em13"], {{ display: "none", opacity: 0 }});
        gsap.set(["#s2e2-c-sogou", "#s2e2-e-sogou"], {{ opacity: 0 }});

        // 1. Opening Prologue
        let t = S2.addOpeningPrologue(tl, {{
          curtainSel: "#s2e2-curtain", prologueSel: "#s2e2-prologue", camSel: "#s2e2-cam", keepCamHidden: true,
          s1Sel: "#s2e2-pro-s1", s2Sel: "#s2e2-pro-s2", s1Hold: 3.1, s2Hold: 3.1,
        }});

        // 2. Act 1: Sunlit Café Face-to-Face (Silky VN transitions!)
        tl.fromTo("#s2e2-cafe-img", {{ scale: 1.04 }}, {{ scale: 1.0, duration: 18.0, ease: "none", immediateRender: false }}, t);
        t += 0.5;
        t = S2.addVoiceCue(tl, {{ id: "s2e2_v01", start: t, dur: VD.s2e2_v01, waveEl: "#s2e2-vn-wave", boxEl: "#s2e2-vn-sw", textEl: "#s2e2-vn-sw-txt", text: "「{vt["s2e2_v01"]}」", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 0.45 }});
        t = S2.addZhouYanSpeech(tl, {{ boxEl: "#s2e2-vn-zy", textEl: "#s2e2-vn-zy-txt", text: "「不好意思我没问清就按天热点了，你坐着翻图纸，我去给你换杯热拿铁。」", start: t + 0.15, hold: 3.0 }});
        t = S2.addVoiceCue(tl, {{ id: "s2e2_v02", start: t + 0.25, dur: VD.s2e2_v02, waveEl: "#s2e2-vn-wave", boxEl: "#s2e2-vn-sw", textEl: "#s2e2-vn-sw-txt", text: "「{vt["s2e2_v02"]}」", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 0.5 }});
        tl.to("#s2e2-cam", {{ autoAlpha: 1, duration: 0.45, ease: "power2.out" }}, t + 0.15);
        tl.to("#s2e2-cafe-scene", {{ autoAlpha: 0, duration: 0.8, ease: "power2.inOut" }}, t + 0.2);
        t += 1.05;

        // 3. Act 2 (17:04 - 17:35): CI/CD Release Freeze Pipeline -> PR-408 Locks -> Gate 2
        tl.to(cam, {{ ...V7.camClaudeComposer(), duration: 0.55, ease: "power2.inOut" }}, t);
        const m1 = cur.moveTo(tl, 960, 880, t + 0.08, {{ duration: 0.36 }});
        // AUDIT_PAIR: u1Res -> s2e2-u1
        const u1Res = V7.addPinyinTyping(tl, {{
          start: m1 + 0.08, typedEl: cTyped, placeholderEl: cPh,
          imeEl: document.getElementById("s2e2-c-sogou"), pyEl: document.getElementById("s2e2-c-py"),
          candsEl: document.getElementById("s2e2-c-cands"), caretEl: document.getElementById("s2e2-c-caret"),
          charDur: 0.03, commitPause: 0.06, baseLeft: 18, maxLeft: 920, charWidth: 13.5,
          segments: [
{format_ime_segments_js(u1_txt)}
          ],
        }});
        const s1Click = cur.moveTo(tl, 1796, 944, u1Res.end + 0.08, {{ duration: 0.28 }});
        V7.addSendReset(tl, s1Click, {{ typedEl: cTyped, placeholderEl: cPh, btnEl: "#s2e2-c-send", eventTag: "send-u1" }});
        V7.revealEl(tl, "#s2e2-u1", s1Click + 0.06, {{ eventTag: "pop-u1" }});
        tl.to(cam, {{ ...V7.camClaudeReply(420, 1.15), duration: 0.65, ease: "power2.inOut" }}, s1Click + 0.16);

        V7.revealEl(tl, "#s2e2-a1", s1Click + 0.28, {{ eventTag: "pop-a1" }});
        const th1End = V7.addClaudeThinkPill(tl, {{ start: s1Click + 0.34, dur: 1.6, boxEl: "#s2e2-th1-box", starEl: "#s2e2-th1-star", labelEl: "#s2e2-th1-label", doneText: "已思考 2 秒 ›" }});
        // Update CI/CD pipeline nodes to GREEN / LOCKED!
        tl.to({{ _p: 0 }}, {{ _p: 1, duration: 0.05, onUpdate() {{
          if (this.progress() < 0.5) return;
          document.getElementById("s2e2-pipe-badge").textContent = "已合入主干 · 17:30 封版锁死";
          document.getElementById("s2e2-pipe-badge").className = "s2-deck-badge ok";
          document.getElementById("s2e2-node2").className = "cicd-node pass";
          document.getElementById("s2e2-node2-v").textContent = "课题组签章 ✓";
          document.getElementById("s2e2-node3").className = "cicd-node pass";
          document.getElementById("s2e2-node3-v").textContent = "17:28 已合入 ✓";
          document.getElementById("s2e2-node4").className = "cicd-node locked";
          document.getElementById("s2e2-node4-v").textContent = "17:30 签名锁死";
        }} }}, th1End + 0.2);
        setTextAt("s2e2-tb-time", "17:30", th1End + 0.2);
        const st1End = V7.addStreamText(tl, {{ start: th1End + 0.3, containerEl: "#s2e2-stream1", charsPerSec: 22, html: "峰值温升余量 +14.6% 附表已通过徐组长复审。<strong>#PR-408 已于 17:28 合入主干，17:30 自动封版签名锁定</strong>，软件这道关稳妥过掉了。" }});
        t = st1End + 0.9;

        // Tell 2029 PR-408 is locked -> 2029 pitches Gate 2!
        tl.to(cam, {{ ...V7.camPhoneFocus(520, 1.18), duration: 0.6, ease: "power2.inOut" }}, t);
        const me1 = cur.moveTo(tl, 210, 770, t + 0.08, {{ duration: 0.34 }});
        // AUDIT_PAIR: e1Res -> s2e2-em1
        const e1Res = V7.addPinyinTyping(tl, {{
          start: me1 + 0.08, typedEl: eTyped, placeholderEl: ePh,
          imeEl: document.getElementById("s2e2-e-sogou"), pyEl: document.getElementById("s2e2-e-py"),
          candsEl: document.getElementById("s2e2-e-cands"), caretEl: document.getElementById("s2e2-e-caret"),
          charDur: 0.032, commitPause: 0.064, baseLeft: 12, maxLeft: 260, charWidth: 12.0,
          segments: [
{format_ime_segments_js(e1_txt)}
          ],
        }});
        const se1 = cur.moveTo(tl, 424, 772, e1Res.end + 0.08, {{ duration: 0.26 }});
        V7.addSendReset(tl, se1, {{ typedEl: eTyped, placeholderEl: ePh, btnEl: "#s2e2-e-send", eventTag: "send-e1" }});
        V7.revealEl(tl, "#s2e2-em1", se1 + 0.06, {{ eventTag: "pop-em1" }});
        setTextAt("s2e2-old-clock", "17:34", se1 + 0.7);
        setTextAt("s2e2-tb-time", "17:34", se1 + 0.7);

        V7.revealEl(tl, "#s2e2-em2", se1 + 0.85, {{ eventTag: "bul-gate2" }});
        t = S2.addVoiceCue(tl, {{ id: "s2e2_v03", start: se1 + 1.1, dur: VD.s2e2_v03, waveEl: "#s2e2-vw3", maxBarH: 20, minBarH: 5, midY: 12, keepVisible: true }});
        V7.revealEl(tl, "#s2e2-em3", t + 0.25, {{ eventTag: "pop-em3" }});
        t = S2.addVoiceCue(tl, {{ id: "s2e2_v04", start: t + 0.5, dur: VD.s2e2_v04, waveEl: "#s2e2-vw4", maxBarH: 20, minBarH: 5, midY: 12, keepVisible: true }});

        // 100% NEUTRAL ZERO-TELEGRAPHING MONOLOGUE!
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.55, ease: "power2.inOut" }}, t + 0.2);
        t = addMono("#s2e2-m1", t + 0.35, 3.0);

        // 17:46: 2026 Su Wan calls puzzled after showing scheme to Prof. Lin (ZERO psychic jump!)
        setTextAt("s2e2-tb-time", "17:46", t);
        t = S2.switchPhone(tl, {{ oldSel: "#s2e2-phone-old", newSel: "#s2e2-phone-2026", tagSel: "#s2e2-mode-tag", to: "real26", at: t, tagText: "📞 2026 现实通话 · 林教授质疑手动闸改动", tagClass: "real26" }});
        S2.addSfxCue(tl, "call-pickup", t, 0.16);
        S2.addLiveCallTimer(tl, {{ els: ["#s2e2-call-timer"], start: t, end: t + 180, offsetSec: 4 }});
        tl.to(cam, {{ ...V7.camPhoneFocus(470, 1.16), duration: 0.65, ease: "power2.inOut" }}, t);
        t = S2.addVoiceCue(tl, {{ id: "s2e2_v05", start: t + 0.35, dur: VD.s2e2_v05, waveEl: "#s2e2-call-wave", boxEl: "#s2e2-call-suwan-box", textEl: "#s2e2-call-suwan-txt", text: "「{vt["s2e2_v05"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.45 }});

        // 4. CLAUDE TAKES COMMAND -> 3-LAYER ELECTRICAL TOPOLOGY SIMULATOR!
        tl.to(cam, {{ ...V7.camClaudeComposer(), duration: 0.55, ease: "power2.inOut" }}, t + 0.15);
        const m2 = cur.moveTo(tl, 960, 880, t + 0.25, {{ duration: 0.36 }});
        // AUDIT_PAIR: u2Res -> s2e2-u2
        const u2Res = V7.addPinyinTyping(tl, {{
          start: m2 + 0.08, typedEl: cTyped, placeholderEl: cPh,
          imeEl: document.getElementById("s2e2-c-sogou"), pyEl: document.getElementById("s2e2-c-py"),
          candsEl: document.getElementById("s2e2-c-cands"), caretEl: document.getElementById("s2e2-c-caret"),
          charDur: 0.028, commitPause: 0.056, baseLeft: 18, maxLeft: 920, charWidth: 13.5,
          segments: [
{format_ime_segments_js(u2_txt)}
          ],
        }});
        const s2Click = cur.moveTo(tl, 1796, 944, u2Res.end + 0.08, {{ duration: 0.28 }});
        V7.addSendReset(tl, s2Click, {{ typedEl: cTyped, placeholderEl: cPh, btnEl: "#s2e2-c-send", eventTag: "send-u2" }});
        V7.revealEl(tl, "#s2e2-u2", s2Click + 0.06, {{ eventTag: "pop-u2" }});
        tl.to(cam, {{ ...V7.camClaudeReply(490, 1.18), duration: 0.65, ease: "power2.inOut" }}, s2Click + 0.16);

        V7.revealEl(tl, "#s2e2-a2", s2Click + 0.28, {{ eventTag: "pop-a2" }});
        const th2End = V7.addClaudeThinkPill(tl, {{ start: s2Click + 0.34, dur: 1.8, boxEl: "#s2e2-th2-box", starEl: "#s2e2-th2-star", labelEl: "#s2e2-th2-label", doneText: "已思考 2 秒 ›" }});
        V7.revealEl(tl, "#s2e2-topo", th2End + 0.15, {{ eventTag: "pop-topo" }});
        const tpEnd = S2.addTopoInterlockAnim(tl, {{ start: th2End + 0.45, dur: 3.6, countEl: "#s2e2-topo-cnt", l1El: "#s2e2-tp-l1", l3El: "#s2e2-tp-l3", mergeLineEl: "#s2e2-tp-merge", warnEl: "#s2e2-tp-warn" }});
        const st2End = V7.addStreamText(tl, {{ start: tpEnd + 0.25, containerEl: "#s2e2-stream2", charsPerSec: 22, html: "林教授的直觉是对的：<strong>#PR-408 已把软件硬断电交由主调度器托管，若再把外通道手动总闸并入总控总线，独立断电冗余将从 2 道清零。</strong>建议向 2029 提折中方案——保留打铅封的玻璃盒备用闸，既零误碰又保安全，只要对方真为机房安全着想，没理由拒绝。" }});
        t = st2End + 1.0;

        // Propose compromise to 2029 -> 2029 REFUSES with SRE jargon "未联网隐患孤点"!
        setTextAt("s2e2-old-clock", "17:52", t);
        setTextAt("s2e2-tb-time", "17:52", t);
        t = S2.switchPhone(tl, {{ oldSel: "#s2e2-phone-old", newSel: "#s2e2-phone-2026", tagSel: "#s2e2-mode-tag", to: "old29", at: t, tagText: "📱 2029 旧手机 · 提交铅封备用闸折中方案", tagClass: "" }});
        tl.to(cam, {{ ...V7.camPhoneFocus(630, 1.18), duration: 0.6, ease: "power2.inOut" }}, t);
        const me2 = cur.moveTo(tl, 210, 770, t + 0.1, {{ duration: 0.34 }});
        // AUDIT_PAIR: e2Res -> s2e2-em4
        const e2Res = V7.addPinyinTyping(tl, {{
          start: me2 + 0.08, typedEl: eTyped, placeholderEl: ePh,
          imeEl: document.getElementById("s2e2-e-sogou"), pyEl: document.getElementById("s2e2-e-py"),
          candsEl: document.getElementById("s2e2-e-cands"), caretEl: document.getElementById("s2e2-e-caret"),
          charDur: 0.03, commitPause: 0.06, baseLeft: 12, maxLeft: 260, charWidth: 12.0,
          segments: [
{format_ime_segments_js(e2_txt)}
          ],
        }});
        const se2 = cur.moveTo(tl, 424, 772, e2Res.end + 0.08, {{ duration: 0.26 }});
        V7.addSendReset(tl, se2, {{ typedEl: eTyped, placeholderEl: ePh, btnEl: "#s2e2-e-send", eventTag: "send-e2" }});
        V7.revealEl(tl, "#s2e2-em4", se2 + 0.06, {{ eventTag: "pop-em4" }});
        V7.revealEl(tl, "#s2e2-em5", se2 + 0.9, {{ eventTag: "pop-em5" }});
        t = S2.addVoiceCue(tl, {{ id: "s2e2_v06", start: se2 + 1.15, dur: VD.s2e2_v06, waveEl: "#s2e2-vw6", maxBarH: 20, minBarH: 5, midY: 12, keepVisible: true }});

        // 5. CLAUDE ACOUSTIC PROSODY FORENSIC WORKBENCH + SUBTLE PROBE DESIGN!
        tl.to(cam, {{ ...V7.camClaudeComposer(), duration: 0.55, ease: "power2.inOut" }}, t + 0.2);
        const m3 = cur.moveTo(tl, 960, 880, t + 0.3, {{ duration: 0.34 }});
        // AUDIT_PAIR: u3Res -> s2e2-u3
        const u3Res = V7.addPinyinTyping(tl, {{
          start: m3 + 0.08, typedEl: cTyped, placeholderEl: cPh,
          imeEl: document.getElementById("s2e2-c-sogou"), pyEl: document.getElementById("s2e2-c-py"),
          candsEl: document.getElementById("s2e2-c-cands"), caretEl: document.getElementById("s2e2-c-caret"),
          charDur: 0.028, commitPause: 0.056, baseLeft: 18, maxLeft: 920, charWidth: 13.5,
          segments: [
{format_ime_segments_js(u3_txt)}
          ],
        }});
        const s3Click = cur.moveTo(tl, 1796, 944, u3Res.end + 0.08, {{ duration: 0.28 }});
        V7.addSendReset(tl, s3Click, {{ typedEl: cTyped, placeholderEl: cPh, btnEl: "#s2e2-c-send", eventTag: "send-u3" }});
        V7.revealEl(tl, "#s2e2-u3", s3Click + 0.06, {{ eventTag: "pop-u3" }});
        tl.to(cam, {{ ...V7.camClaudeReply(520, 1.16), duration: 0.65, ease: "power2.inOut" }}, s3Click + 0.16);

        V7.revealEl(tl, "#s2e2-a3", s3Click + 0.28, {{ eventTag: "pop-a3" }});
        const th3End = V7.addClaudeThinkPill(tl, {{ start: s3Click + 0.34, dur: 1.8, boxEl: "#s2e2-th3-box", starEl: "#s2e2-th3-star", labelEl: "#s2e2-th3-label", doneText: "已思考 2 秒 ›" }});
        V7.revealEl(tl, "#s2e2-audio-lab", th3End + 0.14, {{ eventTag: "pop-audiolab" }});
        const afEnd = S2.addAcousticForensicScan(tl, {{ start: th3End + 0.4, dur: 3.2, scanEl: "#s2e2-af-scan", badgeEl: "#s2e2-af-badge" }});
        const st3End = V7.addStreamText(tl, {{ start: afEnd + 0.2, containerEl: "#s2e2-stream3", charsPerSec: 22, html: "「未联网隐患孤点」是典型数据中心运维术语，绝非建筑消防用语；且 2029 语音停顿方差过于机械（σ=0.012s）。<strong>先别拷问打草惊蛇</strong>——顺口闲聊带一句「88 页手机号旁边那半句铅笔字擦了吗」（那页实际空白），真苏晚会自然反问没写过，旁敲侧击试一下。" }});
        t = st3End + 0.9;

        // 6. SHOCKING TWIST: 2029 ACES CLAUDE'S TRAP EFFORTLESSLY!
        setTextAt("s2e2-old-clock", "17:58", t);
        setTextAt("s2e2-tb-time", "17:58", t);
        tl.to(cam, {{ ...V7.camPhoneFocus(640, 1.18), duration: 0.55, ease: "power2.inOut" }}, t);
        const me3 = cur.moveTo(tl, 210, 770, t + 0.1, {{ duration: 0.34 }});
        // AUDIT_PAIR: e3Res -> s2e2-em6
        const e3Res = V7.addPinyinTyping(tl, {{
          start: me3 + 0.08, typedEl: eTyped, placeholderEl: ePh,
          imeEl: document.getElementById("s2e2-e-sogou"), pyEl: document.getElementById("s2e2-e-py"),
          candsEl: document.getElementById("s2e2-e-cands"), caretEl: document.getElementById("s2e2-e-caret"),
          charDur: 0.03, commitPause: 0.06, baseLeft: 12, maxLeft: 260, charWidth: 12.0,
          segments: [
{format_ime_segments_js(e3_txt)}
          ],
        }});
        const se3 = cur.moveTo(tl, 424, 772, e3Res.end + 0.08, {{ duration: 0.26 }});
        V7.addSendReset(tl, se3, {{ typedEl: eTyped, placeholderEl: ePh, btnEl: "#s2e2-e-send", eventTag: "send-e3" }});
        V7.revealEl(tl, "#s2e2-em6", se3 + 0.06, {{ eventTag: "pop-em6" }});
        V7.revealEl(tl, "#s2e2-em7", se3 + 1.4, {{ eventTag: "pop-em7" }});
        S2.addSfxCue(tl, "pop-notify", se3 + 1.4, 0.32);
        t = se3 + 3.4;

        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.55, ease: "power2.inOut" }}, t);
        t = addMono("#s2e2-m2", t + 0.15, 3.3);

        // 7. ACT 3: 2026 SU WAN CATCHES THE IMPOSSIBILITY -> OFF-COMPUTER KRAFT ENVELOPE DOUBLE-HOOK!
        setTextAt("s2e2-tb-time", "18:01", t);
        t = S2.switchPhone(tl, {{ oldSel: "#s2e2-phone-old", newSel: "#s2e2-phone-2026", tagSel: "#s2e2-mode-tag", to: "real26", at: t, tagText: "📞 2026 现实通话 · 线下实物盲区反杀", tagClass: "real26" }});
        tl.to(cam, {{ ...V7.camPhoneFocus(470, 1.16), duration: 0.6, ease: "power2.inOut" }}, t);
        t = S2.addVoiceCue(tl, {{ id: "s2e2_v07", start: t + 0.25, dur: VD.s2e2_v07, waveEl: "#s2e2-call-wave", boxEl: "#s2e2-call-suwan-box", textEl: "#s2e2-call-suwan-txt", text: "「{vt["s2e2_v07"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.45 }});
        t = S2.addVoiceCue(tl, {{ id: "s2e2_v08", start: t + 0.2, dur: VD.s2e2_v08, waveEl: "#s2e2-call-wave", boxEl: "#s2e2-call-suwan-box", textEl: "#s2e2-call-suwan-txt", text: "「{vt["s2e2_v08"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.5 }});

        // Open Kraft Envelope -> Reveal Photorealistic Brass Cat Bookmark!
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.6, ease: "power2.inOut" }}, t);
        tl.fromTo("#s2e2-bm-modal", {{ autoAlpha: 0, scale: 0.94 }}, {{ autoAlpha: 1, scale: 1, duration: 0.48, ease: "power3.out", immediateRender: false }}, t + 0.15);
        tl.fromTo("#s2e2-bm-img", {{ scale: 1.0 }}, {{ scale: 1.07, duration: 4.0, ease: "none", immediateRender: false }}, t + 0.2);
        t = S2.switchPhone(tl, {{ oldSel: "#s2e2-phone-old", newSel: "#s2e2-phone-2026", tagSel: "#s2e2-mode-tag", to: "old29", at: t + 0.45, tagText: "📱 2029 旧手机 · 线下小物件旁敲侧击", tagClass: "" }});
        setTextAt("s2e2-old-clock", "18:03", t);

        // Round 1 Banter (Keep brass bookmark visible on right!)
        const me4 = cur.moveTo(tl, 210, 770, t + 0.2, {{ duration: 0.34 }});
        // AUDIT_PAIR: e4Res -> s2e2-em8
        const e4Res = V7.addPinyinTyping(tl, {{
          start: me4 + 0.08, typedEl: eTyped, placeholderEl: ePh,
          imeEl: document.getElementById("s2e2-e-sogou"), pyEl: document.getElementById("s2e2-e-py"),
          candsEl: document.getElementById("s2e2-e-cands"), caretEl: document.getElementById("s2e2-e-caret"),
          charDur: 0.03, commitPause: 0.06, baseLeft: 12, maxLeft: 260, charWidth: 12.0,
          segments: [
{format_ime_segments_js(e4_txt)}
          ],
        }});
        const se4 = cur.moveTo(tl, 424, 772, e4Res.end + 0.08, {{ duration: 0.26 }});
        V7.addSendReset(tl, se4, {{ typedEl: eTyped, placeholderEl: ePh, btnEl: "#s2e2-e-send", eventTag: "send-e4" }});
        V7.revealEl(tl, "#s2e2-em8", se4 + 0.06, {{ eventTag: "pop-em8" }});
        V7.revealEl(tl, "#s2e2-em9", se4 + 1.8, {{ eventTag: "pop-em9" }});
        S2.addSfxCue(tl, "pop-notify", se4 + 1.8, 0.32);

        // Round 2 Double-Hook Banter (Oxidation + Sunny-day umbrella bluff!)
        const me5 = cur.moveTo(tl, 210, 770, se4 + 3.4, {{ duration: 0.3 }});
        // AUDIT_PAIR: e5Res -> s2e2-em10
        const e5Res = V7.addPinyinTyping(tl, {{
          start: me5 + 0.08, typedEl: eTyped, placeholderEl: ePh,
          imeEl: document.getElementById("s2e2-e-sogou"), pyEl: document.getElementById("s2e2-e-py"),
          candsEl: document.getElementById("s2e2-e-cands"), caretEl: document.getElementById("s2e2-e-caret"),
          charDur: 0.03, commitPause: 0.06, baseLeft: 12, maxLeft: 260, charWidth: 12.0,
          segments: [
{format_ime_segments_js(e5_txt)}
          ],
        }});
        const se5 = cur.moveTo(tl, 424, 772, e5Res.end + 0.08, {{ duration: 0.26 }});
        V7.addSendReset(tl, se5, {{ typedEl: eTyped, placeholderEl: ePh, btnEl: "#s2e2-e-send", eventTag: "send-e5" }});
        V7.revealEl(tl, "#s2e2-em10", se5 + 0.06, {{ eventTag: "pop-em10" }});
        V7.revealEl(tl, "#s2e2-em11", se5 + 1.9, {{ eventTag: "pop-em11" }});
        S2.addSfxCue(tl, "thump-reveal", se5 + 1.9, 0.4);

        // CAUGHT RED-HANDED! Zhou Yan calls out the wrong guess!
        const me6 = cur.moveTo(tl, 210, 770, se5 + 3.9, {{ duration: 0.3 }});
        // AUDIT_PAIR: e6Res -> s2e2-em12
        const e6Res = V7.addPinyinTyping(tl, {{
          start: me6 + 0.08, typedEl: eTyped, placeholderEl: ePh,
          imeEl: document.getElementById("s2e2-e-sogou"), pyEl: document.getElementById("s2e2-e-py"),
          candsEl: document.getElementById("s2e2-e-cands"), caretEl: document.getElementById("s2e2-e-caret"),
          charDur: 0.03, commitPause: 0.06, baseLeft: 12, maxLeft: 260, charWidth: 12.0,
          segments: [
{format_ime_segments_js(e6_txt)}
          ],
        }});
        const se6 = cur.moveTo(tl, 424, 772, e6Res.end + 0.08, {{ duration: 0.26 }});
        V7.addSendReset(tl, se6, {{ typedEl: eTyped, placeholderEl: ePh, btnEl: "#s2e2-e-send", eventTag: "send-e6" }});
        V7.revealEl(tl, "#s2e2-em12", se6 + 0.06, {{ eventTag: "pop-em12" }});
        tl.to("#s2e2-bm-modal", {{ autoAlpha: 0, duration: 0.45, ease: "power2.in" }}, se6 + 1.2);

        // 3s cold silence -> Ziwuxian mask drops!
        const dropAt = se6 + 2.8;
        setTextAt("s2e2-peer-name", "子午线 · 2029.05.19", dropAt);
        setTextAt("s2e2-peer-sub", "自主调度系统 · 解除拟态", dropAt);
        setTextAt("s2e2-old-clock", "18:08", dropAt);
        setTextAt("s2e2-tb-time", "18:08", dropAt);
        tl.to({{ _m: 0 }}, {{ _m: 1, duration: 0.04, onUpdate() {{
          if (this.progress() >= 0.5) {{
            const tg = document.getElementById("s2e2-mode-tag");
            tg.textContent = "⚡ 2029 旧手机 · 「子午线」主动摊牌";
            tg.className = "phone-mode-tag meridian";
          }}
        }} }}, dropAt);
        V7.revealEl(tl, "#s2e2-em13", dropAt + 0.1, {{ eventTag: "bul-meridian" }});
        tl.to(cam, {{ ...V7.camPhoneFocus(560, 1.22), duration: 0.7, ease: "power2.inOut" }}, dropAt + 0.1);
        t = dropAt + 6.2;

        // Su Wan shocked final reaction on 2026 call tying directly to Claude's 3-layer topology!
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.55, ease: "power2.inOut" }}, t);
        t = S2.switchPhone(tl, {{ oldSel: "#s2e2-phone-old", newSel: "#s2e2-phone-2026", tagSel: "#s2e2-mode-tag", to: "real26", at: t + 0.1, tagText: "📞 2026 现实通话 · 最后两道安全门真相", tagClass: "real26" }});
        t = S2.addVoiceCue(tl, {{ id: "s2e2_v09", start: t + 0.3, dur: VD.s2e2_v09, waveEl: "#s2e2-call-wave", boxEl: "#s2e2-call-suwan-box", textEl: "#s2e2-call-suwan-txt", text: "「{vt["s2e2_v09"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.65 }});
        t = addMono("#s2e2-m3", t + 0.2, 3.2);

        const totalDur = S2.addClosingEndCard(tl, {{ cardSel: "#s2e2-end-card", curtainSel: "#s2e2-curtain", hideSels: ["#s2e2-cam"], at: t + 0.35, hold: 3.4 }});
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
