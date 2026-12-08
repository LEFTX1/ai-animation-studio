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
    vn_wave_svg,
)


def build_ep01() -> None:
    vd, vt = load_voice_data()

    # Verbatim typing messages (100% matched with DOM bubbles)
    u1_txt = "旧手机连上 2029 后立刻传来了加密应急包 ARCHIVE_2029_URGENT.7z，说三年后暴雨夜机房硬断电误触发致市一院急救断联 47 分钟！那块安全芯片明天五点半就要一次性烧死锁住了，快帮我拆包核对里面是什么。"
    u2_txt = "2029 那边顺手查了今晚的公开赛果，说两分钟后 92 分 18 秒主队会 2:1 绝杀，帮我挂个实时比分窗口盯着验证一下！"
    u3_txt = "一早刚到工位，2029 顺手提醒我查重试循环第 142 行，说高并发循环里直接调定时等待会导致十万级压测堆内存暴涨假死，帮我本地压测复现并改成复用定时器！"
    e1_txt = "太及时了！刚修完十万级压测堆内存从 4.2GB 降到了 18MB，防潮开关升级建议也顺手归档进企联评审群了。下午核完排风表就送芯片烧录。"
    wx1_txt = "刚被三年后的你顺手救了一次高并发代码评审！下午两点建筑系实验室门口见，咱俩当面核对排风实测表。"

    im_msgs_html = """<div class="im-msg" id="s2e1-gm1">
                    <div class="im-avatar xu">徐</div>
                    <div class="im-msg-content">
                      <div class="im-msg-meta"><span>徐组长</span><span class="im-role-chip lead">软件发布组</span><span>09:58</span></div>
                      <div class="im-msg-bubble">@周砚 高并发循环里 time.After 导致的定时堆内存暴涨平时单测根本看不出来，竟被你提前揪出来了？今天代码评审直接过！</div>
                    </div>
                  </div>
                  <div class="im-msg" id="s2e1-gm2">
                    <div class="im-avatar chen">陈</div>
                    <div class="im-msg-content">
                      <div class="im-msg-meta"><span>陈总监</span><span class="im-role-chip client">甲方工程总监</span><span>10:02</span></div>
                      <div class="im-msg-bubble">同步全体：5 月 19 日上午 10:00 市里剪彩通电节点锁死，各组今天 17:30 前必须完成底层只读安全芯片一次性烧录封装！</div>
                    </div>
                  </div>
                  <div class="im-msg" id="s2e1-gm3">
                    <div class="im-avatar suwan">晚</div>
                    <div class="im-msg-content">
                      <div class="im-msg-meta"><span>苏晚</span><span class="im-role-chip arch">建筑系 · 林教授组</span><span>10:05</span></div>
                      <div class="im-msg-bubble">收到陈总监，林教授带我们刚测完 B3 排风散热余量，下午两点跟 @周砚 当面核完就盖章上传，赶五点半前烧录。</div>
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
        #s2e1-echo-app {{ position: absolute; inset: 32px 0 16px 0; display: flex; flex-direction: column; background: #0b0e15; z-index: 10; }}
        #s2e1-pv1 {{
          position: absolute; top: 44px; left: 210px; width: 1500px; height: 856px;
          background: #141821; border: 1.5px solid rgba(255,255,255,0.24); border-radius: 14px;
          box-shadow: 0 34px 96px rgba(0,0,0,0.88); overflow: hidden; display: flex; flex-direction: column; z-index: 54;
        }}
        .pv-bar {{
          height: 46px; background: #151d2c; border-bottom: 1px solid rgba(255,255,255,0.12); padding: 0 20px;
          display: flex; align-items: center; justify-content: space-between; font-family: var(--font-mono); font-size: 16px; color: #cbd5e1;
        }}
        .pv-stage {{ position: relative; flex: 1; background: #05070b; overflow: hidden; }}
        .pv-stage img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
        .zip-manifest-box {{
          background: #0d1320; border: 1.5px solid #26354d; border-radius: 12px; padding: 14px 18px;
          display: flex; flex-direction: column; gap: 10px; font-family: var(--font-mono); color: #e2e8f0;
        }}
        .zip-file-row {{
          display: flex; align-items: center; justify-content: space-between; gap: 12px;
          background: rgba(30,41,59,0.72); border: 1px solid rgba(148,163,184,0.28); border-radius: 9px; padding: 11px 15px;
        }}
        .zip-file-row.crit {{
          background: rgba(127,29,29,0.42); border-color: rgba(248,113,113,0.55);
        }}
        .zip-file-name {{ font-size: 19.5px; font-weight: 700; color: #f8fafc; }}
        .zip-file-desc {{ font-family: var(--font-sans); font-size: 18.5px; color: #cbd5e1; margin-top: 3px; }}
        .score-stage {{
          display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 16px;
          background: rgba(15,23,42,0.8); border: 1px solid rgba(148,163,184,0.26); border-radius: 10px; padding: 16px 22px;
        }}
        .score-team {{ display: flex; flex-direction: column; gap: 4px; }}
        .score-team.right {{ align-items: flex-end; }}
        .score-name {{ font-size: 24px; font-weight: 700; color: #f8fafc; }}
        .score-sub {{ font-family: var(--font-mono); font-size: 18px; color: #cbd5e1; }}
        .score-center {{ display: flex; flex-direction: column; align-items: center; gap: 6px; }}
        .score-num {{ font-family: var(--font-mono); font-size: 52px; font-weight: 800; color: #f8fafc; letter-spacing: 0.06em; }}
        .score-clock {{
          font-family: var(--font-mono); font-size: 21px; font-weight: 700; color: #fde68a;
          background: rgba(245,158,11,0.18); border: 1px solid rgba(251,191,36,0.5); padding: 4px 16px; border-radius: 999px;
        }}
      </style>

      <div id="root" data-composition-id="s2-ep01-full" data-width="1920" data-height="1080">
        <div id="s2e1-cam" class="win11-stage">
          {WIN11_BLOOM_SVG}

          <!-- ============== RIGHT A: CLAUDE DESKTOP WORKBENCH ============== -->
          <div class="claude-window-v3" id="s2e1-claude">
            <div class="claude-topbar-v3">
              <div class="claude-topbar-left">
                <svg class="cl-star-inline" id="s2e1-top-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                <span>Echo_1095 · 第二季 · 2029 紧急应急包核验</span>
              </div>
              <div class="win-controls"><span>—</span><span>□</span><span>×</span></div>
            </div>

            <div class="claude-thread-viewport" id="s2e1-claude-vp" data-layout-allow-overflow="true">
              <div class="claude-thread-inner" data-layout-allow-occlusion="true">
                <div class="cl-live-alert" id="s2e1-init-alert">
                  <span>⚡ 已同步第一季结尾来信：2029.05.16 紧急求救包「ARCHIVE_2029_URGENT.7z · 48.2 MB」</span>
                </div>

                <!-- TURN 1: Direct S1E4 Continuation + Read-Only Fuse Chip Explanation -->
                <div class="claude-user-turn" id="s2e1-u1">{u1_txt}</div>
                <div class="claude-ai-turn" id="s2e1-a1">
                  <div class="cl-think-pill" id="s2e1-th1-box">
                    <svg class="cl-star-inline" id="s2e1-th1-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                    <span id="s2e1-th1-label">正在思考…</span>
                  </div>
                  <div class="claude-pre-prose" id="s2e1-pre1"></div>
                  <div class="zip-manifest-box" id="s2e1-art1" data-layout-allow-occlusion="true">
                    <div class="s2-deck-hdr" data-layout-allow-occlusion="true">
                      <span data-layout-allow-occlusion="true">📦 ARCHIVE_2029_URGENT.7z · 解包清单（48.2 MB）</span>
                      <span class="s2-deck-badge warn" data-layout-allow-occlusion="true">只读芯片烧录倒计时 &lt; 18h</span>
                    </div>
                    <div class="zip-file-row crit" data-layout-allow-occlusion="true">
                      <div data-layout-allow-occlusion="true">
                        <div class="zip-file-name" data-layout-allow-occlusion="true">🚨 2029_0519_市一院急救算力断联事故简报.pdf</div>
                        <div class="zip-file-desc" data-layout-allow-occlusion="true">暴雨夜硬断电芯片误触发，全市医院急救与手术导航算力拉黑 47 分钟</div>
                      </div>
                      <span class="s2-deck-badge danger" data-layout-allow-occlusion="true">2029 危机</span>
                    </div>
                    <div class="zip-file-row" data-layout-allow-occlusion="true">
                      <div data-layout-allow-occlusion="true">
                        <div class="zip-file-name" data-layout-allow-occlusion="true">💾 otp_smooth_throttle.go</div>
                        <div class="zip-file-desc" data-layout-allow-occlusion="true">平滑限流补丁 · 5.17 17:30 一次性烧死进防篡改只读芯片后十年不可改写</div>
                      </div>
                      <span class="s2-deck-badge" data-layout-allow-occlusion="true">只读芯片</span>
                    </div>
                    <div class="zip-file-row" data-layout-allow-occlusion="true">
                      <div data-layout-allow-occlusion="true">
                        <div class="zip-file-name" data-layout-allow-occlusion="true">📈 power_trace_20290519.csv · 原始电压采样与防潮升级建议</div>
                        <div class="zip-file-desc" data-layout-allow-occlusion="true">100kHz 原始采样流、B3 排风现状图及防潮开关优化建议，须与建筑系苏晚核对余量</div>
                      </div>
                      <span class="s2-deck-badge ok" data-layout-allow-occlusion="true">原始采样</span>
                    </div>
                  </div>
                  <div class="claude-prose-v3" id="s2e1-stream1"></div>
                </div>

                <!-- TURN 2: Live Sports Scoreboard Verification -->
                <div class="claude-user-turn" id="s2e1-u2">{u2_txt}</div>
                <div class="claude-ai-turn" id="s2e1-a2">
                  <div class="cl-think-pill" id="s2e1-th2-box">
                    <svg class="cl-star-inline" id="s2e1-th2-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                    <span id="s2e1-th2-label">正在思考…</span>
                  </div>
                  <div class="s2-vector-deck" id="s2e1-art2" style="gap:12px;">
                    <div class="s2-deck-hdr">
                      <span>⚽ 2026.05.16 23:48 · 实况比分核验</span>
                      <span class="s2-deck-badge warn" id="s2e1-fb-badge">补时实时同步中…</span>
                    </div>
                    <div class="score-stage">
                      <div class="score-team">
                        <span class="score-name">南安城联（主）</span>
                        <span class="score-sub">主场 · 补时压上</span>
                      </div>
                      <div class="score-center">
                        <span class="score-num" id="s2e1-fb-score">1 : 1</span>
                        <span class="score-clock" id="s2e1-fb-clock">91'55"</span>
                      </div>
                      <div class="score-team right">
                        <span class="score-name">海港竞技（客）</span>
                        <span class="score-sub">客场 · 全线退守</span>
                      </div>
                    </div>
                    <div style="display:flex;justify-content:space-between;font-family:var(--font-mono);font-size:19.5px;font-weight:600;color:#e2e8f0;">
                      <span>2029 记录：补时 92'18" 主队 2:1 绝杀</span>
                      <span style="color:#4ade80;font-weight:800;">时间误差 0.0 秒</span>
                    </div>
                    <div class="race-bar-bg"><div class="race-bar-fill cyan" id="s2e1-fb-bar" style="width:0%;"></div></div>
                  </div>
                  <div class="claude-prose-v3" id="s2e1-stream2"></div>
                </div>

                <!-- TURN 3: Authentic Senior Go Production Bug (for-select time.After Timer Leak!) -->
                <div class="claude-user-turn" id="s2e1-u3">{u3_txt}</div>
                <div class="claude-ai-turn" id="s2e1-a3">
                  <div class="cl-think-pill" id="s2e1-th3-box">
                    <svg class="cl-star-inline" id="s2e1-th3-star" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.4"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg>
                    <span id="s2e1-th3-label">正在思考…</span>
                  </div>
                  <div class="ide-diff-card" id="s2e1-art3">
                    <div class="ide-diff-top">
                      <span>💻 power_retry.go · 第 140–147 行高并发压测复现</span>
                      <span class="s2-deck-badge ok">10 万 QPS 堆内存 4.2GB → 18MB ✓</span>
                    </div>
                    <div class="ide-diff-lines">
                      <div class="ide-line ctx"><span class="ln">141</span><span>for {{ select {{ case req := &lt;-ch: handle(req)</span></div>
                      <div class="ide-line del"><span class="ln">142</span><span>- case &lt;-time.After(30 * time.Second): // 单测全绿，10万QPS下Timer堆积4.2GB OOM</span></div>
                      <div class="ide-line add"><span class="ln">142</span><span>+ case &lt;-timer.C: // 复用单一定时器 + Stop/Drain/Reset，内存恒定 18MB</span></div>
                    </div>
                  </div>
                  <div class="claude-prose-v3" id="s2e1-stream3"></div>
                </div>
              </div>
            </div>

            <div class="claude-input-area-v3">
              <div class="claude-composer-v3">
                <div class="claude-composer-text"><span id="s2e1-c-ph" style="color:#1c1917;">回复 Claude…</span><span id="s2e1-c-typed"></span><span class="caret" id="s2e1-c-caret"></span></div>
                <div class="claude-composer-footer-v3">
                  <div class="composer-tools-left"><span>+</span><span>☷</span><span>◷</span></div>
                  <div class="composer-tools-right"><span>Claude</span><div class="claude-send-btn" id="s2e1-c-send">↑</div></div>
                </div>
                <div class="sogou-ime-v4" id="s2e1-c-sogou" data-layout-allow-overlap="true" style="bottom:86px;left:18px;">
                  <div class="sogou-pinyin" id="s2e1-c-py">j</div>
                  <div class="sogou-cands" id="s2e1-c-cands"><span class="sel">1.旧</span></div>
                </div>
              </div>
            </div>
          </div>

          <!-- ============== RIGHT B: STANDALONE WINDOWS DESKTOP ENTERPRISE IM APP (企联) ============== -->
          {im_desktop_window_html("s2e1", "s2e1-im-win", "项目群", "14 人在线 · 09:58", im_msgs_html, "评审群 3 条新消息")}

          <div class="phone-mode-tag" id="s2e1-mode-tag">📱 2029 旧手机 · +1095d 紧急求救</div>

          <!-- LEFT RIG A: 2029 CRACKED OLD PHONE -->
          <div class="phone-rig" id="s2e1-phone-old">
            <div class="phone-chassis">
              <div class="phone-btn-vol"></div><div class="phone-btn-pwr"></div>
              <div class="phone-oled">
                <div class="phone-status-bar">
                  <span id="s2e1-old-clock">23:41</span>
                  <div class="phone-punch-hole"></div>
                  <span>无服务 · Wi-Fi · 26%</span>
                </div>
                <svg class="phone-crack-svg" viewBox="0 0 430 792" fill="none">
                  <path d="M430 105 L368 158 L392 214 L322 288" stroke="rgba(255,255,255,0.22)" stroke-width="1.35" />
                  <path d="M368 158 L314 148" stroke="rgba(255,255,255,0.14)" stroke-width="0.9" />
                </svg>
                <div id="s2e1-echo-app">
                  <div class="echo-topbar">
                    <div class="echo-peer-name">已匹配：#9014 (+1095 天)</div>
                    <div class="echo-peer-sub">2029 年 5 月 16 日 · 信号稳定</div>
                    <div class="echo-badge">+1095d</div>
                  </div>
                  <div class="echo-chat-body" id="s2e1-echo-vp" data-layout-allow-overflow="true">
                    <div class="echo-chat-scroll" data-layout-allow-occlusion="true">
                      <div class="chat-date-pill">— 2029 年 5 月 16 日 (+1095 天) —</div>
                      <div class="msg-row them" id="s2e1-em0">
                        <div class="msg-bubble">2029 年出大事了——只有 2026 年能拦住它。立刻解开我刚传过去的 ARCHIVE_2029_URGENT.7z！</div>
                        <div class="msg-time">23:41</div>
                      </div>
                      <div class="msg-row them" id="s2e1-em1">
                        <div class="msg-bubble echo-voice-bubble">
                          <div class="echo-voice-hdr"><span>🎙 2029 跨时空语音 · 0:{int(round(vd["s2e1_v01"])):02d}</span>{echo_wave_svg("s2e1-vw1")}</div>
                          <div>「{vt["s2e1_v01"]}」</div>
                        </div>
                        <div class="msg-time">23:41</div>
                      </div>
                      <div class="msg-row them" id="s2e1-em2">
                        <div class="msg-bubble echo-voice-bubble">
                          <div class="echo-voice-hdr"><span>🎙 2029 跨时空语音 · 0:{int(round(vd["s2e1_v02"])):02d}</span>{echo_wave_svg("s2e1-vw2")}</div>
                          <div>「{vt["s2e1_v02"]}」</div>
                        </div>
                        <div class="msg-time">23:42</div>
                      </div>
                      <div class="msg-row them" id="s2e1-em3">
                        <div class="msg-bubble echo-voice-bubble">
                          <div class="echo-voice-hdr"><span>🎙 2029 跨时空语音 · 0:{int(round(vd["s2e1_v05"])):02d}</span>{echo_wave_svg("s2e1-vw5")}</div>
                          <div>「{vt["s2e1_v05"]}」</div>
                        </div>
                        <div class="msg-time">23:46</div>
                      </div>
                      <div class="chat-date-pill" id="s2e1-em-day2">— 次日 · 2026 年 5 月 17 日 09:40 —</div>
                      <div class="msg-row them" id="s2e1-em4">
                        <div class="msg-bubble echo-voice-bubble">
                          <div class="echo-voice-hdr"><span>🎙 2029 跨时空语音 · 0:{int(round(vd["s2e1_v07"])):02d}</span>{echo_wave_svg("s2e1-vw7")}</div>
                          <div>「{vt["s2e1_v07"]}」</div>
                        </div>
                        <div class="msg-time">09:40</div>
                      </div>
                      <div class="msg-row me" id="s2e1-em5">
                        <div class="msg-bubble">{e1_txt}</div>
                        <div class="msg-time">10:12</div>
                      </div>
                      <div class="msg-row them" id="s2e1-em6">
                        <div class="msg-bubble">太好了，省得你今天通宵排查。下午跟 2026 的我核完排风表，务必赶在五点半前把平滑限流烧死进芯片。</div>
                        <div class="msg-time">10:13</div>
                      </div>
                    </div>
                  </div>
                  <div class="echo-input-bar">
                    <div class="echo-input-box"><span id="s2e1-e-ph" style="color:#94a3b8;">发消息给 2029…</span><span id="s2e1-e-typed"></span><span class="caret" id="s2e1-e-caret"></span></div>
                    <div class="echo-send-btn" id="s2e1-e-send">发送</div>
                    <div class="sogou-ime-v4" id="s2e1-e-sogou" data-layout-allow-overlap="true" style="bottom:64px;left:12px;">
                      <div class="sogou-pinyin" id="s2e1-e-py">t</div>
                      <div class="sogou-cands" id="s2e1-e-cands"><span class="sel">1.太</span></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- LEFT RIG B: 2026 REALITY PHONE -->
          <div class="phone-rig-2026" id="s2e1-phone-2026">
            <div class="phone-chassis-2026">
              <div class="phone-btn-vol"></div><div class="phone-btn-pwr"></div>
              <div class="phone-oled-wx">
                <div class="wx-status-bar">
                  <span id="s2e1-wx-clock">23:44</span>
                  <div class="phone-punch-hole"></div>
                  <span>5G · Wi-Fi · 94%</span>
                </div>
                <div class="wx-push-toast" id="s2e1-push-goal" data-layout-allow-overlap="true">
                  <div class="wx-push-hdr"><span>⚽ 体育快讯 · 刚刚</span><span>23:48:18</span></div>
                  <div class="wx-push-body">补时 92 分 18 秒绝杀！南安城联 2:1 绝杀海港竞技！</div>
                </div>
                <div id="s2e1-wx-pane" style="display:flex;flex-direction:column;flex:1;min-height:0;">
                  <div class="wx-active-call-pill" id="s2e1-wx-call-pill" style="display:none;">
                    <div class="wx-active-call-left"><span class="wx-call-dot"></span><span>正在与 苏晚 通话中</span></div>
                    <span id="s2e1-wx-pill-timer">00:22</span>
                  </div>
                  <div class="wx-topbar">
                    <div class="wx-peer-wrap">
                      <span class="wx-peer-name">苏晚（2026 · 现实）</span>
                      <span class="wx-peer-sub">138-0517-7942 · 建筑系研一</span>
                    </div>
                    <span class="wx-badge-live">现实连线</span>
                  </div>
                  <div class="wx-chat-body" id="s2e1-wx-vp" data-layout-allow-overflow="true">
                    <div class="wx-chat-scroll" data-layout-allow-occlusion="true">
                      <div class="wx-date-pill">2026 年 5 月 16 日 · 23:45</div>
                      <div class="wx-row me" id="s2e1-wx-photo">
                        <div class="wx-photo-card" id="s2e1-wx-photo-card" style="position:relative;">
                          <img src="assets/images/book_blank_p88.png" alt="第一季原版第 88 页空白页" />
                          {S1_CAT_HEAD_SVG}
                          <div class="wx-photo-cap">周砚桌面实拍 · 第 88 页蓝黑猫头</div>
                        </div>
                        <div class="wx-time">23:45</div>
                      </div>
                      <div class="wx-date-pill" id="s2e1-wx-day2">2026 年 5 月 17 日 · 10:15</div>
                      <div class="wx-row me" id="s2e1-wx-m1">
                        <div class="wx-bubble">{wx1_txt}</div>
                        <div class="wx-time">10:15</div>
                      </div>
                      <div class="wx-row them" id="s2e1-wx-m2">
                        <div class="wx-bubble">哇太稳了！林教授刚在 B3 排风实测表上签完字，下午两点实验室门口见，咱俩一定赶五点半前把芯片送去烧录！</div>
                        <div class="wx-time">10:16</div>
                      </div>
                    </div>
                  </div>
                  <div class="wx-input-bar">
                    <div class="wx-input-box"><span id="s2e1-wx-ph" style="color:#52525b;">发消息给苏晚…</span><span id="s2e1-wx-typed"></span><span class="caret" id="s2e1-wx-caret"></span></div>
                    <div class="wx-send-btn" id="s2e1-wx-send">发送</div>
                    <div class="sogou-ime-v4" id="s2e1-wx-sogou" data-layout-allow-overlap="true" style="bottom:64px;left:12px;">
                      <div class="sogou-pinyin" id="s2e1-wx-py">g</div>
                      <div class="sogou-cands" id="s2e1-wx-cands"><span class="sel">1.刚</span></div>
                    </div>
                  </div>
                </div>

                <!-- VoLTE Call Screen -->
                <div class="call-screen-overlay" id="s2e1-call-screen">
                  <div class="call-top-meta">
                    <div class="call-avatar-ring">晚</div>
                    <div class="call-peer-name">苏晚</div>
                    <div class="call-peer-num">138-0517-7942 · 2026 高清语音</div>
                    <div class="call-status-timer" id="s2e1-call-timer">正在呼叫…</div>
                  </div>
                  <div class="call-wave-wrap">{call_wave_svg("s2e1-call-wave")}</div>
                  <div class="call-transcript-box">
                    <div class="call-caption-suwan" id="s2e1-call-suwan-box">
                      <div class="call-cap-tag"><span>● 苏晚（通话实声）</span><span>2026 HD</span></div>
                      <div class="call-cap-text" id="s2e1-call-suwan-txt"></div>
                    </div>
                    <div class="call-reply-zy" id="s2e1-call-zy-box">
                      <div class="call-reply-tag">我（周砚 · 电话回复）</div>
                      <div class="call-reply-text" id="s2e1-call-zy-txt"></div>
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

          <!-- 100% SEASON-1 PIXEL-CONSISTENT PAGE 88 BLUE-BLACK CAT HEAD VIEWER -->
          <div id="s2e1-pv1" data-layout-allow-overlap="true">
            <div class="pv-bar"><span>📷 桌面相机实拍 · 《城市管网图志》TU99-041 第 88 页（第一季原书原页）</span><span>2026.05.16 23:45</span></div>
            <div class="pv-stage">
              <div id="s2e1-pv1-wrap" style="position:relative;width:100%;height:100%;">
                <img id="s2e1-pv1-img" src="assets/images/book_blank_p88.png" alt="第一季原版第 88 页空白页" />
                {S1_CAT_HEAD_SVG}
              </div>
              <div class="vn-suwan-box" id="s2e1-v04-box" style="bottom:28px;left:50px;right:50px;min-height:132px;opacity:0;">
                <div class="vn-suwan-hdr">
                  <div class="vn-speaker-pill"><span>● 苏晚（2026 通话实声）</span></div>
                  {vn_wave_svg("s2e1-v04-wave")}
                </div>
                <div class="vn-suwan-text" id="s2e1-v04-txt"></div>
              </div>
            </div>
          </div>

          {taskbar_html("s2e1", "🌙 21°C 晴夜 · 2026.05.16", "23:41", "2026/5/16")}
          <div class="cursor-layer-v3" id="s2e1-cursor">{CURSOR_SVG}</div>
        </div>

        <!-- FULL-BLEED CINEMATIC DAWN TRANSITION CARD (FIXES MISSING NEXT-DAY TRANSITION!) -->
        <div class="day-transition-screen" id="s2e1-day-card">
          <div class="day-tr-badge">次日清晨 · 2026.05.17 · 09:40</div>
          <div class="day-tr-title">距离只读安全芯片 17:30 烧录锁死</div>
          <div class="day-tr-rule"></div>
          <div class="day-tr-sub">只剩最后不到八小时。刚到工位，左边的旧手机震动了。</div>
        </div>

        <!-- OPENING PROLOGUE (DIRECT SEAMLESS CONTINUATION OF S1E4!) -->
        <div class="prologue-screen" id="s2e1-prologue">
          <div class="prologue-slide" id="s2e1-pro-s1">
            <div class="prologue-meta">前情提要 · 第二季第一集《来自下游的救命包》</div>
            <div class="prologue-title">我们在 2023 年救下了苏晚，书末页浮现了她的手机号：138-0517-7942。</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">可信道闭合三秒后，旧手机逆向连上了 2029 年，发来一份 48.2 MB 的紧急求救包。</div>
          </div>
          <div class="prologue-slide" id="s2e1-pro-s2">
            <div class="prologue-meta">2026.05.16 · 23:41 · +1095 天</div>
            <div class="prologue-title">「2029 年出大事了——这一次，只有 2026 年能拦住它。」</div>
            <div class="prologue-rule"></div>
            <div class="prologue-sub">耳机里传来三年后苏晚的声音：<span class="prologue-accent">底层保护代码一旦烧死进芯片，2029 根本改不动。</span></div>
          </div>
        </div>

        <!-- ADAPTIVE GIANT MONOLOGUES (<=34 chars, 0.5s plain-language clarity!) -->
        <div class="mono-overlay-v4 mono-hero-center" id="s2e1-m1" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">底层代码明晚烧死进防篡改芯片，<br/>2029 改不动，只有今天能拦住大停电。</div>
        </div>
        <div class="mono-overlay-v4 mono-lower-wide" id="s2e1-m2" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">先拨通书末页留下的号码，<br/>找今年的苏晚一起核对排风余量。</div>
        </div>
        <div class="mono-overlay-v4 mono-mid-raised" id="s2e1-m3" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">92 分 18 秒绝杀分秒不差——<br/>对面确实是三年后的未来。</div>
        </div>
        <div class="mono-overlay-v4 mono-mid-raised" id="s2e1-m4" data-layout-allow-overlap="true">
          <div class="mono-overlay-line">排掉高并发定时泄漏过审，企联群正好<br/>撞上苏晚——下午两点当面核图。</div>
        </div>

        <div class="s2-end-card" id="s2e1-end-card" style="opacity:0;">
          <div style="font-family:var(--font-serif);font-size:88px;font-weight:700;color:#ffffff;letter-spacing:0.12em;">第二季 · 第一集 完</div>
          <div style="font-family:var(--font-mono);font-size:40px;font-weight:600;color:#fde68a;letter-spacing:0.06em;">《来自下游的救命包》</div>
          <div style="font-size:34px;color:#e2e8f0;max-width:1180px;line-height:1.58;text-wrap:balance;">下集：17:30 只读安全芯片熔丝锁死后，2029 提出了第二项防潮改造。</div>
        </div>
        <div class="black-curtain" id="s2e1-curtain"></div>
      </div>

      <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        window.__timelines = window.__timelines || {{}};
        window.__timelines["s2-ep01-full"] = tl;

        const cam = document.getElementById("s2e1-cam");
        const cur = V7.createCursor("#s2e1-cursor", 860, 560);
        const cTyped = document.getElementById("s2e1-c-typed");
        const cPh = document.getElementById("s2e1-c-ph");
        const eTyped = document.getElementById("s2e1-e-typed");
        const ePh = document.getElementById("s2e1-e-ph");
        const wxTyped = document.getElementById("s2e1-wx-typed");
        const wxPh = document.getElementById("s2e1-wx-ph");

{helper_js_header("s2e1", vd)}

        gsap.set(["#s2e1-phone-2026", "#s2e1-pv1", "#s2e1-push-goal", "#s2e1-im-win", "#s2e1-day-card", "#s2e1-end-card", "#s2e1-m1", "#s2e1-m2", "#s2e1-m3", "#s2e1-m4"], {{ autoAlpha: 0 }});
        gsap.set(["#s2e1-u1", "#s2e1-a1", "#s2e1-art1", "#s2e1-u2", "#s2e1-a2", "#s2e1-art2", "#s2e1-u3", "#s2e1-a3", "#s2e1-art3", "#s2e1-gm1", "#s2e1-gm2", "#s2e1-gm3",
          "#s2e1-em0", "#s2e1-em1", "#s2e1-em2", "#s2e1-em3", "#s2e1-em-day2", "#s2e1-em4", "#s2e1-em5", "#s2e1-em6",
          "#s2e1-wx-photo", "#s2e1-wx-day2", "#s2e1-wx-m1", "#s2e1-wx-m2"], {{ display: "none", opacity: 0 }});
        gsap.set(["#s2e1-c-sogou", "#s2e1-e-sogou", "#s2e1-wx-sogou"], {{ opacity: 0 }});

        // 1. Opening Prologue (Seamless S1E4 Cliffhanger Bridge)
        let t = S2.addOpeningPrologue(tl, {{
          curtainSel: "#s2e1-curtain", prologueSel: "#s2e1-prologue", camSel: "#s2e1-cam",
          s1Sel: "#s2e1-pro-s1", s2Sel: "#s2e1-pro-s2", s1Hold: 3.2, s2Hold: 3.2,
        }});
        t += 0.3;

        // 2. Act 1: 2029 Hospital Blackout Crisis + Read-Only Fuse Chip Burn Explanation
        V7.revealEl(tl, "#s2e1-em0", t, {{ eventTag: "pop-em0" }});
        S2.addSfxCue(tl, "pop-notify", t, 0.32);
        tl.to(cam, {{ ...V7.camPhoneFocus(460, 1.18), duration: 0.75, ease: "power2.inOut" }}, t + 0.15);
        t += 1.0;

        V7.revealEl(tl, "#s2e1-em1", t, {{ eventTag: "pop-em1" }});
        t = S2.addVoiceCue(tl, {{ id: "s2e1_v01", start: t + 0.25, dur: VD.s2e1_v01, waveEl: "#s2e1-vw1", maxBarH: 20, minBarH: 5, midY: 12, keepVisible: true }});
        t += 0.35;

        V7.revealEl(tl, "#s2e1-em2", t, {{ eventTag: "pop-em2" }});
        t = S2.addVoiceCue(tl, {{ id: "s2e1_v02", start: t + 0.25, dur: VD.s2e1_v02, waveEl: "#s2e1-vw2", maxBarH: 20, minBarH: 5, midY: 12, keepVisible: true }});
        t += 0.45;

        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.65, ease: "power2.inOut" }}, t);
        t = addMono("#s2e1-m1", t + 0.2, 3.4);

        // Turn 1: Unpack ARCHIVE_2029_URGENT.7z with Claude
        tl.to(cam, {{ ...V7.camClaudeComposer(), duration: 0.6, ease: "power2.inOut" }}, t);
        const m1 = cur.moveTo(tl, 960, 880, t + 0.1, {{ duration: 0.42 }});
        // AUDIT_PAIR: u1Res -> s2e1-u1
        const u1Res = V7.addPinyinTyping(tl, {{
          start: m1 + 0.08, typedEl: cTyped, placeholderEl: cPh,
          imeEl: document.getElementById("s2e1-c-sogou"), pyEl: document.getElementById("s2e1-c-py"),
          candsEl: document.getElementById("s2e1-c-cands"), caretEl: document.getElementById("s2e1-c-caret"),
          charDur: 0.028, commitPause: 0.056, baseLeft: 18, maxLeft: 920, charWidth: 13.5,
          segments: [
{format_ime_segments_js(u1_txt)}
          ],
        }});
        const s1Click = cur.moveTo(tl, 1796, 944, u1Res.end + 0.08, {{ duration: 0.32 }});
        V7.addSendReset(tl, s1Click, {{ typedEl: cTyped, placeholderEl: cPh, btnEl: "#s2e1-c-send", eventTag: "send-u1" }});
        V7.revealEl(tl, "#s2e1-u1", s1Click + 0.06, {{ eventTag: "pop-u1" }});
        tl.to(cam, {{ ...V7.camClaudeReply(460, 1.16), duration: 0.72, ease: "power2.inOut" }}, s1Click + 0.18);

        V7.revealEl(tl, "#s2e1-a1", s1Click + 0.32, {{ eventTag: "pop-a1" }});
        const th1End = V7.addClaudeThinkPill(tl, {{ start: s1Click + 0.38, dur: 2.0, boxEl: "#s2e1-th1-box", starEl: "#s2e1-th1-star", labelEl: "#s2e1-th1-label", doneText: "已思考 2 秒 ›" }});
        const pre1End = V7.addStreamText(tl, {{ start: th1End + 0.15, containerEl: "#s2e1-pre1", charsPerSec: 23, html: "已解包 ARCHIVE_2029_URGENT.7z：底层供电保护芯片确为出厂一次性防篡改只读设计，<strong>明晚 17:30 烧录熔丝锁死后，未来十年无法远程改写。</strong>" }});
        V7.revealEl(tl, "#s2e1-art1", pre1End + 0.2, {{ eventTag: "pop-art1" }});
        const st1End = V7.addStreamText(tl, {{ start: pre1End + 1.8, containerEl: "#s2e1-stream1", charsPerSec: 21, html: "事故波形与平滑限流补丁逻辑自洽，但放宽硬断电前必须确认地下室排风散热余量扛得住。<strong>先拨通书末页号码，找建筑系研一的苏晚核对实测表吧。</strong>" }});
        t = st1End + 2.0;
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.6, ease: "power2.inOut" }}, t);
        t = addMono("#s2e1-m2", t + 0.2, 3.2);

        // 3. Act 2 (23:44): Real 2026 VoLTE Call + EXACT SEASON-1 PAGE 88 BLUE-BLACK CAT HEAD!
        setTextAt("s2e1-tb-time", "23:44", t);
        tl.set("#s2e1-wx-pane", {{ autoAlpha: 0 }}, t);
        tl.set("#s2e1-call-screen", {{ autoAlpha: 1 }}, t);
        t = S2.switchPhone(tl, {{ oldSel: "#s2e1-phone-old", newSel: "#s2e1-phone-2026", tagSel: "#s2e1-mode-tag", to: "real26", at: t, tagText: "📞 2026 现实手机 · 拨打 138-0517-7942", tagClass: "real26" }});
        tl.to(cam, {{ ...V7.camPhoneFocus(470, 1.18), duration: 0.75, ease: "power2.inOut" }}, t);
        t += 0.35;
        t = S2.addSfxCue(tl, "call-ring", t, 2.3);
        S2.addSfxCue(tl, "call-pickup", t, 0.16);
        S2.addLiveCallTimer(tl, {{ els: ["#s2e1-call-timer", "#s2e1-wx-pill-timer"], start: t, end: t + 140, offsetSec: 0 }});
        t += 0.45;

        t = S2.addVoiceCue(tl, {{ id: "s2e1_v03", start: t, dur: VD.s2e1_v03, waveEl: "#s2e1-call-wave", boxEl: "#s2e1-call-suwan-box", textEl: "#s2e1-call-suwan-txt", text: "「{vt["s2e1_v03"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.5 }});
        t += 0.3;

        // Zhou Yan switches to WeChat & opens his OWN desk book Page 88 (EXACT S1 book_blank_p88.png + cat head!)
        const mWx = cur.moveTo(tl, 326, 774, t, {{ duration: 0.4 }});
        tl.to("#s2e1-call-screen", {{ autoAlpha: 0, duration: 0.28, ease: "power2.in" }}, mWx + 0.06);
        tl.set("#s2e1-wx-call-pill", {{ display: "flex", opacity: 1 }}, mWx + 0.08);
        tl.to("#s2e1-wx-pane", {{ autoAlpha: 1, duration: 0.28, ease: "power2.out" }}, mWx + 0.12);
        setTextAt("s2e1-wx-clock", "23:45", mWx + 0.12);
        t = mWx + 0.55;
        V7.revealEl(tl, "#s2e1-wx-photo", t, {{ eventTag: "pop-wx-photo" }});
        S2.addSfxCue(tl, "pop-notify", t, 0.32);
        t += 1.05;

        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.6, ease: "power2.inOut" }}, t);
        const mPh = cur.moveTo(tl, 240, 480, t, {{ duration: 0.42 }});
        tl.fromTo("#s2e1-pv1", {{ autoAlpha: 0, scale: 0.92 }}, {{ autoAlpha: 1, scale: 1.0, duration: 0.42, ease: "power2.out", immediateRender: false }}, mPh + 0.08);
        tl.fromTo("#s2e1-pv1-wrap", {{ scale: 1.0, x: 0, y: 0 }}, {{ scale: 1.18, x: -75, y: -22, duration: VD.s2e1_v04 + 0.8, ease: "power1.inOut", immediateRender: false }}, mPh + 0.35);
        t = S2.addVoiceCue(tl, {{ id: "s2e1_v04", start: mPh + 0.35, dur: VD.s2e1_v04, waveEl: "#s2e1-v04-wave", boxEl: "#s2e1-v04-box", textEl: "#s2e1-v04-txt", text: "「{vt["s2e1_v04"]}」", maxBarH: 22, minBarH: 5, midY: 14, hideAfter: 0.35 }});
        t += 0.45;
        tl.to("#s2e1-pv1", {{ autoAlpha: 0, scale: 0.94, duration: 0.38, ease: "power2.in" }}, t);
        t += 0.55;

        // 23:46: 2029 sends football verification voice -> Live Scoreboard!
        setTextAt("s2e1-old-clock", "23:46", t);
        setTextAt("s2e1-tb-time", "23:46", t);
        t = S2.switchPhone(tl, {{ oldSel: "#s2e1-phone-old", newSel: "#s2e1-phone-2026", tagSel: "#s2e1-mode-tag", to: "old29", at: t, tagText: "📱 2029 旧手机 · 23:46 赛果核验到达", tagClass: "" }});
        t += 0.3;
        V7.revealEl(tl, "#s2e1-em3", t, {{ eventTag: "pop-em3" }});
        t = S2.addVoiceCue(tl, {{ id: "s2e1_v05", start: t + 0.25, dur: VD.s2e1_v05, waveEl: "#s2e1-vw5", maxBarH: 20, minBarH: 5, midY: 12, keepVisible: true }});
        t += 0.45;

        tl.to(cam, {{ ...V7.camClaudeComposer(), duration: 0.55, ease: "power2.inOut" }}, t);
        const m2 = cur.moveTo(tl, 960, 880, t + 0.08, {{ duration: 0.38 }});
        // AUDIT_PAIR: u2Res -> s2e1-u2
        const u2Res = V7.addPinyinTyping(tl, {{
          start: m2 + 0.08, typedEl: cTyped, placeholderEl: cPh,
          imeEl: document.getElementById("s2e1-c-sogou"), pyEl: document.getElementById("s2e1-c-py"),
          candsEl: document.getElementById("s2e1-c-cands"), caretEl: document.getElementById("s2e1-c-caret"),
          charDur: 0.03, commitPause: 0.06, baseLeft: 18, maxLeft: 920, charWidth: 13.5,
          segments: [
{format_ime_segments_js(u2_txt)}
          ],
        }});
        const s2Click = cur.moveTo(tl, 1796, 944, u2Res.end + 0.08, {{ duration: 0.3 }});
        V7.addSendReset(tl, s2Click, {{ typedEl: cTyped, placeholderEl: cPh, btnEl: "#s2e1-c-send", eventTag: "send-u2" }});
        V7.revealEl(tl, "#s2e1-u2", s2Click + 0.06, {{ eventTag: "pop-u2" }});
        tl.to(cam, {{ ...V7.camClaudeReply(490, 1.18), duration: 0.65, ease: "power2.inOut" }}, s2Click + 0.18);

        V7.revealEl(tl, "#s2e1-a2", s2Click + 0.3, {{ eventTag: "pop-a2" }});
        const th2End = V7.addClaudeThinkPill(tl, {{ start: s2Click + 0.36, dur: 1.6, boxEl: "#s2e1-th2-box", starEl: "#s2e1-th2-star", labelEl: "#s2e1-th2-label", doneText: "已思考 2 秒 ›" }});
        V7.revealEl(tl, "#s2e1-art2", th2End + 0.14, {{ eventTag: "alert-match" }});
        const fbEnd = S2.addFootballVerify(tl, {{ start: th2End + 0.35, dur: 3.6, clockEl: "#s2e1-fb-clock", scoreEl: "#s2e1-fb-score", badgeEl: "#s2e1-fb-badge", barEl: "#s2e1-fb-bar" }});
        const st2End = V7.addStreamText(tl, {{ start: fbEnd + 0.25, containerEl: "#s2e1-stream2", charsPerSec: 22, html: "实时流已同步：<strong>补时 92 分 18 秒，主队南安城联 2:1 绝杀命中，误差 0.0 秒。</strong>" }});
        t = st2End + 0.7;

        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.55, ease: "power2.inOut" }}, t);
        t = S2.switchPhone(tl, {{ oldSel: "#s2e1-phone-old", newSel: "#s2e1-phone-2026", tagSel: "#s2e1-mode-tag", to: "real26", at: t + 0.1, tagText: "📞 2026 现实通话 · 体育快讯命中", tagClass: "real26" }});
        tl.set("#s2e1-wx-pane", {{ autoAlpha: 0 }}, t);
        tl.set("#s2e1-call-screen", {{ autoAlpha: 1 }}, t);
        tl.fromTo("#s2e1-push-goal", {{ autoAlpha: 0, y: -18 }}, {{ autoAlpha: 1, y: 0, duration: 0.36, ease: "power2.out", immediateRender: false }}, t + 0.15);
        S2.addSfxCue(tl, "pop-notify", t + 0.15, 0.32);
        tl.to("#s2e1-push-goal", {{ autoAlpha: 0, y: -12, duration: 0.32 }}, t + 3.4);

        t = S2.addVoiceCue(tl, {{ id: "s2e1_v06", start: t + 0.55, dur: VD.s2e1_v06, waveEl: "#s2e1-call-wave", boxEl: "#s2e1-call-suwan-box", textEl: "#s2e1-call-suwan-txt", text: "「{vt["s2e1_v06"]}」", maxBarH: 40, minBarH: 6, midY: 24, hideAfter: 0.6 }});
        t = addMono("#s2e1-m3", t + 0.25, 3.0);

        // 4. CINEMATIC DAWN TRANSITION CARD -> NEXT MORNING (5.17 09:40)!
        t = S2.addDayTransition(tl, {{
          cardSel: "#s2e1-day-card", camSel: "#s2e1-cam", at: t + 0.1, hold: 2.1,
          onMid() {{
            document.getElementById("s2e1-tb-weather").textContent = "☀ 25°C 晴 · 2026.05.17";
            document.getElementById("s2e1-tb-time").textContent = "09:40";
            document.getElementById("s2e1-tb-date").textContent = "2026/5/17";
            document.getElementById("s2e1-old-clock").textContent = "09:40";
          }},
        }});

        // Act 3 (5.17 09:40): Senior Go time.After Bug -> Standalone Desktop 企联 IM App!
        t = S2.switchPhone(tl, {{ oldSel: "#s2e1-phone-old", newSel: "#s2e1-phone-2026", tagSel: "#s2e1-mode-tag", to: "old29", at: t, tagText: "📱 次日 09:40 · 2029 代码评审提醒", tagClass: "" }});
        V7.revealEl(tl, "#s2e1-em-day2", t + 0.1, {{ eventTag: "day-0517" }});
        V7.revealEl(tl, "#s2e1-em4", t + 0.45, {{ eventTag: "pop-em4" }});
        t = S2.addVoiceCue(tl, {{ id: "s2e1_v07", start: t + 0.7, dur: VD.s2e1_v07, waveEl: "#s2e1-vw7", maxBarH: 20, minBarH: 5, midY: 12, keepVisible: true }});
        t += 0.45;

        tl.to(cam, {{ ...V7.camClaudeComposer(), duration: 0.55, ease: "power2.inOut" }}, t);
        const m3 = cur.moveTo(tl, 960, 880, t + 0.08, {{ duration: 0.36 }});
        // AUDIT_PAIR: u3Res -> s2e1-u3
        const u3Res = V7.addPinyinTyping(tl, {{
          start: m3 + 0.08, typedEl: cTyped, placeholderEl: cPh,
          imeEl: document.getElementById("s2e1-c-sogou"), pyEl: document.getElementById("s2e1-c-py"),
          candsEl: document.getElementById("s2e1-c-cands"), caretEl: document.getElementById("s2e1-c-caret"),
          charDur: 0.028, commitPause: 0.056, baseLeft: 18, maxLeft: 920, charWidth: 13.5,
          segments: [
{format_ime_segments_js(u3_txt)}
          ],
        }});
        const s3Click = cur.moveTo(tl, 1796, 944, u3Res.end + 0.08, {{ duration: 0.3 }});
        V7.addSendReset(tl, s3Click, {{ typedEl: cTyped, placeholderEl: cPh, btnEl: "#s2e1-c-send", eventTag: "send-u3" }});
        V7.revealEl(tl, "#s2e1-u3", s3Click + 0.06, {{ eventTag: "pop-u3" }});
        tl.to(cam, {{ ...V7.camClaudeReply(500, 1.15), duration: 0.65, ease: "power2.inOut" }}, s3Click + 0.18);

        V7.revealEl(tl, "#s2e1-a3", s3Click + 0.3, {{ eventTag: "pop-a3" }});
        const th3End = V7.addClaudeThinkPill(tl, {{ start: s3Click + 0.36, dur: 1.7, boxEl: "#s2e1-th3-box", starEl: "#s2e1-th3-star", labelEl: "#s2e1-th3-label", doneText: "已思考 2 秒 ›" }});
        V7.revealEl(tl, "#s2e1-art3", th3End + 0.14, {{ eventTag: "bul-review" }});
        const st3End = V7.addStreamText(tl, {{ start: th3End + 1.35, containerEl: "#s2e1-stream3", charsPerSec: 23, html: "复现成功！<code>for-select</code> 里直调 <code>time.After</code> 在 10 万 QPS 下会让未到期定时器瞬间吃光 4.2GB 内存。已切换为复用 <code>time.NewTimer</code>，堆内存稳在 18MB——<strong>你任务栏的「企联」项目群亮红点了。</strong>" }});
        t = st3End + 0.55;

        // Switch smoothly from Claude -> Standalone Desktop 企联 IM App Window!
        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.55, ease: "power2.inOut" }}, t);
        tl.to("#s2e1-tb-im-dot", {{ opacity: 1, duration: 0.25 }}, t + 0.1);
        S2.addSfxCue(tl, "pop-notify", t + 0.1, 0.32);
        const imClk = cur.moveTo(tl, 1084, 1054, t + 0.25, {{ duration: 0.45 }});
        tl.to("#s2e1-tb-im-dot", {{ opacity: 0, duration: 0.15 }}, imClk);
        t = S2.switchDesktopApp(tl, {{ claudeSel: "#s2e1-claude", imSel: "#s2e1-im-win", tbClaudeSel: "#s2e1-tb-claude", tbImSel: "#s2e1-tb-im", to: "im", at: imClk }});
        setTextAt("s2e1-tb-time", "10:05", t);

        V7.revealEl(tl, "#s2e1-gm1", t + 0.15, {{ eventTag: "pop-gm1" }});
        S2.addSfxCue(tl, "pop-notify", t + 0.15, 0.32);
        V7.revealEl(tl, "#s2e1-gm2", t + 1.9, {{ eventTag: "pop-gm2" }});
        S2.addSfxCue(tl, "pop-notify", t + 1.9, 0.32);
        V7.revealEl(tl, "#s2e1-gm3", t + 3.8, {{ eventTag: "pop-gm3" }});
        S2.addSfxCue(tl, "pop-notify", t + 3.8, 0.32);
        t += 6.2;

        // Reply to 2029 on Old Phone
        setTextAt("s2e1-old-clock", "10:12", t);
        setTextAt("s2e1-tb-time", "10:12", t);
        tl.to(cam, {{ ...V7.camPhoneFocus(640, 1.18), duration: 0.55, ease: "power2.inOut" }}, t);
        const me1 = cur.moveTo(tl, 210, 770, t + 0.1, {{ duration: 0.36 }});
        // AUDIT_PAIR: e1Res -> s2e1-em5
        const e1Res = V7.addPinyinTyping(tl, {{
          start: me1 + 0.08, typedEl: eTyped, placeholderEl: ePh,
          imeEl: document.getElementById("s2e1-e-sogou"), pyEl: document.getElementById("s2e1-e-py"),
          candsEl: document.getElementById("s2e1-e-cands"), caretEl: document.getElementById("s2e1-e-caret"),
          charDur: 0.03, commitPause: 0.06, baseLeft: 12, maxLeft: 260, charWidth: 12.0,
          segments: [
{format_ime_segments_js(e1_txt)}
          ],
        }});
        const se1 = cur.moveTo(tl, 424, 772, e1Res.end + 0.08, {{ duration: 0.28 }});
        V7.addSendReset(tl, se1, {{ typedEl: eTyped, placeholderEl: ePh, btnEl: "#s2e1-e-send", eventTag: "send-e1" }});
        V7.revealEl(tl, "#s2e1-em5", se1 + 0.06, {{ eventTag: "pop-em5" }});
        V7.revealEl(tl, "#s2e1-em6", se1 + 1.4, {{ eventTag: "pop-em6" }});
        t = se1 + 3.0;

        // WeChat 2026 Su Wan: meet at café at 2 PM
        setTextAt("s2e1-wx-clock", "10:15", t);
        setTextAt("s2e1-tb-time", "10:15", t);
        tl.set("#s2e1-call-screen", {{ autoAlpha: 0 }}, t);
        tl.set("#s2e1-wx-call-pill", {{ display: "none" }}, t);
        tl.set("#s2e1-wx-pane", {{ autoAlpha: 1 }}, t);
        t = S2.switchPhone(tl, {{ oldSel: "#s2e1-phone-old", newSel: "#s2e1-phone-2026", tagSel: "#s2e1-mode-tag", to: "real26", at: t, tagText: "💬 2026 微信 · 约下午两点核对排风表", tagClass: "real26" }});
        V7.revealEl(tl, "#s2e1-wx-day2", t + 0.1, {{ eventTag: "pop-wx-day2" }});
        const mwx1 = cur.moveTo(tl, 210, 770, t + 0.25, {{ duration: 0.36 }});
        // AUDIT_PAIR: wx1Res -> s2e1-wx-m1
        const wx1Res = V7.addPinyinTyping(tl, {{
          start: mwx1 + 0.08, typedEl: wxTyped, placeholderEl: wxPh,
          imeEl: document.getElementById("s2e1-wx-sogou"), pyEl: document.getElementById("s2e1-wx-py"),
          candsEl: document.getElementById("s2e1-wx-cands"), caretEl: document.getElementById("s2e1-wx-caret"),
          charDur: 0.032, commitPause: 0.064, baseLeft: 12, maxLeft: 260, charWidth: 12.0,
          segments: [
{format_ime_segments_js(wx1_txt)}
          ],
        }});
        const swx1 = cur.moveTo(tl, 424, 772, wx1Res.end + 0.08, {{ duration: 0.28 }});
        V7.addSendReset(tl, swx1, {{ typedEl: wxTyped, placeholderEl: wxPh, btnEl: "#s2e1-wx-send", eventTag: "send-wx1" }});
        V7.revealEl(tl, "#s2e1-wx-m1", swx1 + 0.06, {{ eventTag: "pop-wx-m1" }});
        V7.revealEl(tl, "#s2e1-wx-m2", swx1 + 1.5, {{ eventTag: "pop-wx-m2" }});
        t = swx1 + 3.2;

        tl.to(cam, {{ x: 0, y: 0, scale: 1, duration: 0.65, ease: "power2.inOut" }}, t);
        t = addMono("#s2e1-m4", t + 0.2, 3.3);

        const totalDur = S2.addClosingEndCard(tl, {{ cardSel: "#s2e1-end-card", curtainSel: "#s2e1-curtain", hideSels: ["#s2e1-cam"], at: t + 0.35, hold: 3.4 }});
        V7.addAutoScroll(tl, "#s2e1-claude-vp", totalDur);
        V7.addAutoScroll(tl, "#s2e1-im-vp", totalDur);
        V7.addAutoScroll(tl, "#s2e1-echo-vp", totalDur);
        V7.addAutoScroll(tl, "#s2e1-wx-vp", totalDur);
        cur.bind(tl, totalDur);
        window.__v7TotalDur = totalDur;
      }})();
      </script>
    </template>
  </body>
</html>
"""
    (COMP_DIR / "s2_ep01_full.html").write_text(html, encoding="utf-8")
    print("[OK] Generated s2_ep01_full.html")


if __name__ == "__main__":
    build_ep01()
