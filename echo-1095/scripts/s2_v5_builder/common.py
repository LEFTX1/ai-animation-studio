import json
import re
from pathlib import Path

import jieba
from pypinyin import Style, lazy_pinyin

ROOT = Path(r"e:\temp\echo-1095")
COMP_DIR = ROOT / "compositions"
VOICE_SRC = ROOT / "scripts" / "s2_v5_voice_lines.json"
VOICE_OUT = ROOT / "assets" / "audio" / "s2_voice" / "voice_manifest_out.json"

# Custom vocabulary so jieba segments domain words cleanly (1-4 chars)
for _w in [
    "旧手机", "应急包", "平滑限流", "硬断电", "排风图", "实测表", "连接池",
    "连接句柄", "假死", "热拿铁", "冰美式", "牛皮纸", "小信封", "林教授",
    "徐组长", "陈总监", "王总工", "项目群", "交付群", "封版", "主干",
    "手动闸", "总控总线", "电动联动", "拓扑图", "备用闸", "铅封", "孤点",
    "铅笔字", "书签", "黄铜", "小猫", "银杏", "子午线", "预判", "回滚",
    "木马", "落库", "云端库", "热点", "无痕窗口", "新账号", "蓝图",
    "排烟风机", "热失控", "签收单", "引燃点", "机械锁", "挂锁", "拔线",
    "数据线", "回档", "第五周目", "图集索引", "双折收笔", "老图书馆",
    "烧录", "只读芯片", "防篡改", "熔丝", "定时器", "堆内存", "返潮",
    "渗水", "拉弧", "企联", "小程序", "干区", "猫头", "应急包",
    "小钥匙", "向日葵", "金丝雀", "触点", "回弹", "桥架", "套管",
    "钢印", "夹层", "热力", "仿真", "母线", "红铜", "断线钳", "光纤",
    "云端日志", "假备忘", "防潮开关", "特批令", "三周年", "庆功饭",
]:
    jieba.add_word(_w)

# Natural homophone/near-match alternatives for realistic Sogou 2nd/3rd candidates
ALT_MAP = {
    "旧手机": ("旧手", "就"), "应急包": ("应急", "应"), "平滑": ("评话", "平"),
    "限流": ("线流", "限"), "补丁": ("不顶", "补"), "排风": ("牌风", "排"),
    "机房": ("几方", "机"), "南区": ("难取", "南"), "封版": ("风板", "封"),
    "苏晚": ("素碗", "苏"), "周砚": ("周研", "周"), "总闸": ("总扎", "总"),
    "总线": ("宗线", "总"), "手动": ("首动", "手"), "电动": ("电东", "电"),
    "联动": ("连动", "联"), "拓扑": ("拓朴", "拓"), "语音": ("余音", "语"),
    "停顿": ("庭顿", "停"), "铅笔": ("前笔", "铅"), "书签": ("数签", "书"),
    "黄铜": ("皇统", "黄"), "信封": ("新风", "信"), "银杏": ("银行", "银"),
    "回滚": ("回棍", "回"), "木马": ("牧马", "木"), "落库": ("罗库", "落"),
    "蓝图": ("兰图", "蓝"), "排烟": ("排盐", "排"), "风机": ("分机", "风"),
    "热点": ("热电", "热"), "账号": ("张号", "账"), "挂锁": ("瓜锁", "挂"),
    "钥匙": ("要事", "钥"), "拔线": ("把线", "拔"), "数据线": ("数据", "数"),
    "回档": ("回当", "回"), "算力": ("蒜泥", "算"), "评审": ("平身", "评"),
    "连接": ("廉洁", "连"), "句柄": ("举兵", "句"), "压测": ("雅策", "压"),
    "绝杀": ("决杀", "绝"), "球赛": ("求塞", "球"), "验证": ("严正", "验"),
    "的": ("得", "地"), "了": ("乐", "勒"), "是": ("事", "时"), "我": ("握", "沃"),
    "你": ("拟", "尼"), "她": ("他", "它"), "它": ("他", "她"), "在": ("再", "载"),
    "有": ("又", "由"), "就": ("旧", "救"), "不": ("步", "部"), "也": ("业", "夜"),
    "都": ("斗", "读"), "把": ("吧", "爸"), "刚": ("港", "钢"), "说": ("硕", "烁"),
    "看": ("砍", "刊"), "发": ("法", "罚"), "给": ("个", "跟"), "会": ("回", "汇"),
    "能": ("嫩", "农"), "这": ("着", "者"), "那": ("拿", "哪"), "吗": ("嘛", "妈"),
    "吧": ("把", "八"), "啊": ("阿", "呵"), "呢": ("那", "内"), "再": ("在", "载"),
}


def load_voice_data() -> tuple[dict[str, float], dict[str, str]]:
    """Return (durations_by_id, display_text_by_id) synced to latest VoxCPM2 manifest."""
    src_items = json.loads(VOICE_SRC.read_text(encoding="utf-8"))
    texts = {it["id"]: it["text"] for it in src_items}
    durs = {it["id"]: round(max(2.6, len(it.get("tts_text", it["text"])) * 0.195), 2) for it in src_items}
    if VOICE_OUT.exists():
        for rec in json.loads(VOICE_OUT.read_text(encoding="utf-8")):
            if rec["id"] in durs and rec.get("duration_sec"):
                durs[rec["id"]] = round(float(rec["duration_sec"]), 2)
    return durs, texts


def _is_cjk(ch: str) -> bool:
    return "\u4e00" <= ch <= "\u9fff"


def _clean_syll(s: str) -> str:
    s = s.lower().replace("ü", "v")
    s = re.sub(r"[^a-z]", "", s)
    return s or "a"


def text_to_ime_segments(text: str) -> list[dict]:
    """Convert any Chinese+ASCII text into realistic 1-4 char word-by-word Sogou IME segments."""
    segs: list[dict] = []
    # Split into runs of pure CJK vs non-CJK (punctuation/ASCII/digits/spaces)
    tokens = re.findall(r"[\u4e00-\u9fff]+|[^\u4e00-\u9fff]+", text)
    for tok in tokens:
        if not _is_cjk(tok[0]):
            segs.append({"raw": tok})
            continue
        words = list(jieba.cut(tok, cut_all=False))
        # Ensure every word is strictly 1..4 chars
        chunks: list[str] = []
        for w in words:
            while len(w) > 4:
                chunks.append(w[:2])
                w = w[2:]
            if w:
                chunks.append(w)
        for ch in chunks:
            sylls = [_clean_syll(p) for p in lazy_pinyin(ch, style=Style.NORMAL, errors="default")]
            # Guarantee exact 1:1 syllable count
            if len(sylls) != len(ch):
                sylls = [_clean_syll(lazy_pinyin(c, style=Style.NORMAL)[0]) for c in ch]
            py = "'".join(sylls)
            if ch in ALT_MAP:
                c2, c3 = ALT_MAP[ch]
            elif len(ch) >= 2:
                c2, c3 = ch[:-1], ch[0]
            else:
                c2, c3 = ch + "的", ch + "了"
            segs.append({"py": py, "cands": [f"1.{ch}", f"2.{c2}", f"3.{c3}"], "commit": ch})

    # Verbatim parity invariant check
    rebuilt = "".join(s.get("raw", "") + s.get("commit", "") for s in segs)
    assert rebuilt == text, f"IME parity error!\n  expected={text!r}\n  rebuilt ={rebuilt!r}"
    return segs


def format_ime_segments_js(text: str, indent: str = "              ") -> str:
    segs = text_to_ime_segments(text)
    lines = []
    for s in segs:
        if "raw" in s:
            lines.append(f'{indent}{{ raw: {json.dumps(s["raw"], ensure_ascii=False)} }},')
        else:
            cands_js = json.dumps(s["cands"], ensure_ascii=False)
            lines.append(f'{indent}{{ py: "{s["py"]}", cands: {cands_js}, commit: {json.dumps(s["commit"], ensure_ascii=False)} }},')
    return "\n".join(lines)


def echo_wave_svg(svg_id: str, accent: str = "#38bdf8", light: str = "#7dd3fc") -> str:
    bars = []
    for i in range(11):
        x = 2 + i * 8
        col = accent if 3 <= i <= 6 else light
        bars.append(f'<rect x="{x}" y="9.5" width="4" height="5" rx="2" fill="{col}" />')
    return f'<svg id="{svg_id}" width="96" height="24" viewBox="0 0 96 24">{"".join(bars)}</svg>'


def call_wave_svg(svg_id: str) -> str:
    bars = []
    for i in range(24):
        x = 6 + i * 11
        col = "#22c55e" if 9 <= i <= 13 else ("#4ade80" if 5 <= i <= 17 else "#86efac")
        bars.append(f'<rect x="{x}" y="21" width="5" height="6" rx="2.5" fill="{col}" />')
    return f'<svg id="{svg_id}" width="268" height="48" viewBox="0 0 268 48">{"".join(bars)}</svg>'


def vn_wave_svg(svg_id: str) -> str:
    bars = []
    for i in range(14):
        x = 4 + i * 10
        col = "#d97757" if 4 <= i <= 9 else "#f6b595"
        bars.append(f'<rect x="{x}" y="11" width="4" height="6" rx="2" fill="{col}" />')
    return f'<svg id="{svg_id}" width="144" height="28" viewBox="0 0 144 28">{"".join(bars)}</svg>'


WIN11_BLOOM_SVG = """<svg class="win11-bloom-svg" viewBox="0 0 1920 1080" fill="none">
            <path d="M980 540 C1080 310, 1460 280, 1540 520 C1610 740, 1280 910, 1020 760 C820 645, 890 360, 1140 240" stroke="rgba(96,165,250,0.22)" stroke-width="48" stroke-linecap="round" />
          </svg>"""

CURSOR_SVG = """<svg width="30" height="34" viewBox="0 0 30 34" fill="none">
              <path d="M4 3 L4 27 L10.5 21.2 L15.2 31 L18.8 29.3 L14.1 19.6 L23.5 19.6 Z" fill="#ffffff" stroke="#0f172a" stroke-width="2" stroke-linejoin="round" />
            </svg>"""

# 100% PIXEL-CONSISTENT SEASON 1 EP1 BLUE-BLACK CAT HEAD SVG (exact path from ep01v7_full.html!)
S1_CAT_HEAD_SVG = """<svg viewBox="0 0 380 280" fill="none" style="position:absolute;left:53%;top:22%;width:33%;height:50%;pointer-events:none;filter:drop-shadow(0 1px 1px rgba(15,37,77,0.18));">
                <path d="M125 148 C108 136, 104 98, 128 82 L123 48 L152 67 C165 62, 188 62, 200 67 L228 48 L223 82 C248 98, 244 136, 226 148 C215 168, 136 168, 125 148 Z" stroke="#26406b" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round" />
                <circle cx="155" cy="108" r="4.8" fill="#26406b" />
                <circle cx="196" cy="108" r="4.8" fill="#26406b" />
                <path d="M168 122 Q175 130 182 122" stroke="#26406b" stroke-width="3.0" stroke-linecap="round" />
                <text x="62" y="218" fill="#26406b" font-size="25" font-weight="600" font-family="NotoSerifSC, serif">2023.5.17 你好，未来</text>
              </svg>"""


def im_desktop_window_html(prefix: str, win_id: str, subtitle: str, members_txt: str, messages_html: str, active_preview: str = "新消息同步") -> str:
    return f"""<div class="im-app-window" id="{win_id}">
            <div class="im-app-titlebar">
              <div class="im-app-title-left">
                <span class="im-app-logo">企</span>
                <span>企联桌面端 · 项目协作群</span>
              </div>
              <div class="win-controls" style="color:#cbd5e1;"><span>—</span><span>□</span><span>×</span></div>
            </div>
            <div class="im-app-main">
              <div class="im-sidebar">
                <div class="im-sidebar-search">🔍 搜索群组或联系人</div>
                <div class="im-chan-item active">
                  <div class="im-chan-icon">519</div>
                  <div class="im-chan-meta">
                    <div class="im-chan-name">519 交付攻坚群</div>
                    <div class="im-chan-sub">{active_preview}</div>
                  </div>
                  <span class="im-unread-pill" id="{prefix}-im-badge">3</span>
                </div>
                <div class="im-chan-item">
                  <div class="im-chan-icon muted">电</div>
                  <div class="im-chan-meta">
                    <div class="im-chan-name">芯片研发组</div>
                    <div class="im-chan-sub">徐组长：日志已归档</div>
                  </div>
                </div>
                <div class="im-chan-item">
                  <div class="im-chan-icon arch">建</div>
                  <div class="im-chan-meta">
                    <div class="im-chan-name">B3 建筑暖通组</div>
                    <div class="im-chan-sub">苏晚：排风表已核对</div>
                  </div>
                </div>
              </div>
              <div class="im-chat-pane">
                <div class="im-chat-topbar">
                  <div class="im-group-title">
                    <span>🏢 南区智算中心 · 519 交付攻坚群</span>
                    <span class="im-group-tag">{subtitle}</span>
                  </div>
                  <span class="im-group-members">{members_txt}</span>
                </div>
                <div class="im-chat-vp" id="{prefix}-im-vp" data-layout-allow-overflow="true">
                  {messages_html}
                </div>
                <div class="im-chat-composer">
                  <span>发消息到「519 交付攻坚群」…</span>
                  <span style="font-family:var(--font-mono);font-size:14px;color:#64748b;">Enter 发送</span>
                </div>
              </div>
            </div>
          </div>"""


def taskbar_html(prefix: str, weather: str, time_str: str, date_str: str, net_html: str = "<span>📶</span>", im_active: bool = False) -> str:
    cl_cls = "tb-icon" if im_active else "tb-icon active"
    im_cls = "tb-icon tb-im-wrap active" if im_active else "tb-icon tb-im-wrap"
    return f"""<div class="win11-taskbar" id="{prefix}-tb">
            <div class="tb-weather" id="{prefix}-tb-weather">{weather}</div>
            <div class="tb-center">
              <div class="tb-icon"><svg width="16" height="16" viewBox="0 0 16 16" fill="#38bdf8"><rect x="1" y="1" width="6.5" height="6.5" rx="1" /><rect x="8.5" y="1" width="6.5" height="6.5" rx="1" /><rect x="1" y="8.5" width="6.5" height="6.5" rx="1" /><rect x="8.5" y="8.5" width="6.5" height="6.5" rx="1" /></svg></div>
              <div class="tb-search"><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2.4"><circle cx="11" cy="11" r="7" /><path d="M20 20l-4-4" /></svg><span>搜索</span></div>
              <div class="{cl_cls}" id="{prefix}-tb-claude"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#d97757" stroke-width="2.5"><path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9L4.9 19.1" /></svg></div>
              <div class="{im_cls}" id="{prefix}-tb-im" title="企联 · 项目群"><svg width="17" height="17" viewBox="0 0 24 24" fill="#3b82f6"><path d="M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-5 4v-4H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"/></svg><span class="tb-im-dot" id="{prefix}-tb-im-dot"></span></div>
            </div>
            <div class="tb-tray">
              <span>⌃</span>{net_html}<span>🔊</span><span>中</span>
              <div class="tb-clock"><span id="{prefix}-tb-time">{time_str}</span><span id="{prefix}-tb-date">{date_str}</span></div>
            </div>
          </div>"""


def helper_js_header(prefix: str, vd: dict[str, float]) -> str:
    vd_js = json.dumps(vd, ensure_ascii=False)
    return f"""          const VD = {vd_js};
          function setTextAt(id, val, at) {{
            const el = document.getElementById(id);
            if (!el) return;
            tl.to({{ _t: 0 }}, {{ _t: 1, duration: 0.04, onUpdate() {{ if (this.progress() >= 0.5) el.textContent = val; }} }}, at);
          }}
          function addMono(sel, at, hold) {{
            const h = hold || 3.4;
            const el = document.querySelector(sel);
            const inp = document.querySelector("#{prefix}-claude .claude-input-area-v3");
            if (inp) tl.to(inp, {{ opacity: 0, duration: 0.22, ease: "power2.out" }}, at);
            tl.fromTo(el, {{ autoAlpha: 0, y: 16 }}, {{ autoAlpha: 1, y: 0, duration: 0.36, ease: "power3.out", immediateRender: false }}, at);
            tl.to(el, {{ autoAlpha: 0, y: -6, duration: 0.32, ease: "power2.in" }}, at + 0.36 + h);
            if (inp) tl.to(inp, {{ opacity: 1, duration: 0.24, ease: "power2.out" }}, at + 0.36 + h + 0.14);
            return at + 0.36 + h + 0.38;
          }}"""
