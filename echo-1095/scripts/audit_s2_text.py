import json
import re
import sys
from pathlib import Path

ROOT = Path(r"e:\temp\echo-1095")
S2_EPS = ["s2_ep01", "s2_ep02", "s2_ep03", "s2_ep04", "s2_ep05"]
VOICE_DIR = ROOT / "assets" / "audio" / "s2_v7_voice" / "final"
VOICE_MANIFEST = ROOT / "assets" / "audio" / "s2_v7_voice" / "voice_manifest_out.json"


def get_bubble_text(txt: str, bid: str) -> str:
    idx = txt.find(f'id="{bid}"')
    assert idx != -1, f"Missing DOM id {bid}"
    snippet = txt[idx : idx + 2200]
    depth = 1
    end_idx = len(snippet)
    for tm in re.finditer(r"<div\b|</div>", snippet[4:]):
        if tm.group(0) == "<div":
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                end_idx = tm.end() + 4
                break
    block = snippet[:end_idx]
    if "-em" in bid or "-wx-m" in bid or "-wxpc-m" in bid:
        bm = re.search(r'<div class="(?:msg-bubble|wx-bubble|wxpc-bubble)[^"]*"[^>]*>(.*?)</div>', block, re.S)
        assert bm, f"Missing .msg-bubble/.wx-bubble/.wxpc-bubble inside {bid}"
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", bm.group(1))).strip()
    inner = re.sub(r"^[^>]*>", "", block)
    inner = re.sub(r"</div>\s*$", "", inner)
    inner = re.sub(r"<[^>]+>", " ", inner)
    return re.sub(r"\s+", " ", inner).strip()


def audit_one(ep: str) -> set[str]:
    html_path = ROOT / "compositions" / f"{ep}_full.html"
    assert html_path.exists(), f"Missing {html_path}"
    txt = html_path.read_text(encoding="utf-8")

    # 1) Parse all V7.addPinyinTyping & V7.addCopyPasteToPhone calls
    typed_map = {}
    for m in re.finditer(r"const\s+(\w+)\s*=\s*V7\.addPinyinTyping\(tl,\s*\{(.*?)\}\);", txt, re.S):
        var = m.group(1)
        segs = re.findall(r"\{[^}]+\}", m.group(2))
        s = ""
        for seg in segs:
            m_raw = re.search(r'raw:\s*"([^"]*)"', seg)
            m_com = re.search(r'commit:\s*"([^"]*)"', seg)
            m_bs = re.search(r"backspace:\s*(\d+)", seg)
            if m_raw:
                s += m_raw.group(1)
            if m_com:
                s += m_com.group(1)
            if m_bs:
                n = int(m_bs.group(1))
                s = s[:-n] if n > 0 else s
        typed_map[var] = s
    for m in re.finditer(r"const\s+(\w+)\s*=\s*V7\.addCopyPasteToPhone\(tl,\s*\{(.*?)\}\);", txt, re.S):
        var = m.group(1)
        mt = re.search(r'text:\s*"([^"]*)"', m.group(2))
        if mt:
            typed_map[var] = mt.group(1)

    pairs = re.findall(r"//\s*AUDIT_PAIR:\s*(\w+)\s*->\s*([\w\-]+)", txt)
    assert len(pairs) == len(typed_map), (
        f"[{ep}] Found {len(typed_map)} typing calls ({list(typed_map)}) "
        f"but {len(pairs)} AUDIT_PAIR declarations ({pairs})!"
    )

    print(f"=== [{ep.upper()}] 1. VERBATIM TYPING <-> BUBBLE PARITY ({len(pairs)} MESSAGES) ===")
    mismatches = 0
    for var, bid in pairs:
        assert var in typed_map, f"[{ep}] Missing typing var {var}"
        t_str = typed_map[var]
        b_str = get_bubble_text(txt, bid)
        ok = t_str == b_str
        print(f"  [{'PASS' if ok else 'FAIL'}] {var:8s} <-> {bid:12s}: {t_str}")
        if not ok:
            print(f"         DOM={b_str}")
            mismatches += 1
    assert mismatches == 0, f"[{ep}] Found {mismatches} typing/bubble mismatches!"

    # 1b) Realistic Word-by-Word Sogou Pinyin Chunking Audit (1-4 chars/commit + exact syllable parity!)
    for m in re.finditer(r"const\s+(\w+)\s*=\s*V7\.addPinyinTyping\(tl,\s*\{([\s\S]*?)\}\);", txt):
        var, body = m.group(1), m.group(2)
        for py, commit in re.findall(r'py:\s*"([^"]+)"[^}]*?commit:\s*"([^"]+)"', body):
            assert 1 <= len(commit) <= 4, (
                f"[{ep}.{var}] Oversized Sogou IME commit ({len(commit)} chars > 4): {commit!r}"
            )
            sylls = py.split("'")
            assert len(sylls) == len(commit), (
                f"[{ep}.{var}] Pinyin syllable mismatch: {py!r} ({len(sylls)}) vs {commit!r} ({len(commit)})"
            )

    # 2) Compact thinking pill check
    old_think = len(re.findall(r"V7\.addClaudeThinkSteps\(", txt))
    pill_think = len(re.findall(r"V7\.addClaudeThinkPill\(", txt))
    assert old_think == 0, f"[{ep}] Found {old_think} legacy addClaudeThinkSteps calls!"
    assert pill_think >= 1, f"[{ep}] Expected >=1 compact addClaudeThinkPill calls, found {pill_think}"

    # 3) Zero raster <canvas> text (only data-particles-only="true" allowed; zero fillText/strokeText) & Zero forbidden tokens!
    canvases = re.findall(r"<canvas\b[^>]*>", txt)
    for ctag in canvases:
        assert 'data-particles-only="true"' in ctag, (
            f"[{ep}] Only particle-only <canvas data-particles-only=\"true\"> is allowed! Found {ctag}"
        )
    assert "fillText(" not in txt and "strokeText(" not in txt, (
        f"[{ep}] Raster canvas fillText/strokeText is permanently banned! Use SVG/DOM text >=20px."
    )

    forbidden = [
        "Opus", "4.6 ∨", "5.5 ∨", "Sonnet", "Haiku",
        "Bash(", "WebSearch(", "Read(", "SnapshotDiff(", "IF target_alive_at",
        "timer-chip", "00:00 / 60s", "chrome-window", 'preserveAspectRatio="none"',
        "ROOT-ANCHOR", "共振腔", "副瓣", "主瓣", "dBZ", "转置卷积", "香农熵",
        "OTP", "220kV", "AES-256", "MERIDIAN", "ep03_symmetry",
        "不能光听单方面说法", "7 条空白断连", "搞恶作剧吧", "深信不疑",
        "暴雨夜你救我的样子", "点两杯冰美式等你", "第八周目", "B3-88",
        # v5.0 & v6.0 retired tropes & industrial jargon (permanently banned for v7 《三年后的我》!)
        "真 2029 苏晚", "真正的苏晚", "匿名合规举报", "冻结周砚", "收回权限",
        "开免提", "免提念", "断网核查", "断着网看", "未来没放弃", "GB 50174",
        "自我校正完毕", "软件刚封版，2029 又提出",
        "冰美式", "热拿铁", "黄铜小猫书签", "银杏徽章", "银杏叶",
        "双轨声纹与句间停顿", "停顿方差", "异常机械", "值班员误触", "误触手动闸", "误碰停机",
        "s2_suwan_library_2026.png", "s2_brass_cat_bookmark.png",
        "熔丝", "热力死锁", "共因失效", "直流母线", "YJ-2604-B", "小向日葵",
        "3-1-8", "7-4-9", "红铜锁", "38万", "企联", "来自下游的救命包",
        "一毫秒的裂纹", "向日葵与小钥匙", "四十一秒与红铜锁", "otp_smooth_throttle",
        "南区机房_2029应急包", "硬断电阈值", "平滑限流", "南安城联",
        # v2.0 golden-patch terminology lock (retired terms from v1.0)
        "试块", "四千块", "2024 年 3 月灌", "89.5 小时", "无关人员", "10⁻¹²", "10^-12", "我不认识质检站的人",
    ]
    for tok in forbidden:
        assert tok not in txt, f"[{ep}] Forbidden token/jargon {tok!r} found!"

    # 4) Strict Monologue Length Check (<= 34 spoken characters, <= 38 total visible chars!)
    monos = re.findall(r'<div class="mono-overlay-line">(.*?)</div>', txt, re.S)
    for mtxt in monos:
        clean = re.sub(r"<[^>]+>", "", mtxt).strip()
        vis_all = len(re.sub(r"\s+", "", clean))
        vis_spoken = len(re.sub(r"[\s—…，。？！、：；「」『』（）·\-]", "", clean))
        assert vis_spoken <= 34 and vis_all <= 38, (
            f"[{ep}] Monologue exceeds limit (spoken={vis_spoken}/34, total={vis_all}/38): {clean}"
        )

    # 5) Verify every referenced local asset image & voice clip exists
    imgs = sorted(set(re.findall(r'assets/images/[A-Za-z0-9_.\-/]+\.(?:png|jpg|jpeg|webp|svg)', txt)))
    for rel in imgs:
        p = ROOT / rel
        assert p.exists(), f"[{ep}] Missing image asset: {p}"

    voice_ids = set(re.findall(r'id:\s*"(s2e\d_v\d+)"', txt))
    for vid in sorted(voice_ids):
        vp = VOICE_DIR / f"{vid}.wav"
        assert vp.exists(), f"[{ep}] Missing synthesized voice WAV: {vp}"

    # 6) Verify timeline registration, cursor bind & auto-scroll
    comp_id = f"{ep.replace('_', '-')}-full"
    assert f'id="{comp_id}"' in txt and f'__timelines["{comp_id}"]' in txt, f"[{ep}] Timeline ID mismatch for {comp_id}"
    assert "cur.bind(tl, totalDur)" in txt, f"[{ep}] Missing cur.bind(tl, totalDur)!"
    assert "V7.addAutoScroll(" in txt, f"[{ep}] Missing V7.addAutoScroll!"
    assert "window.__v7TotalDur = totalDur;" in txt, f"[{ep}] Missing window.__v7TotalDur!"

    print(
        f"  [PASS] 0 jargon/canvas | {len(monos)} single-line monos (<=34ch) | "
        f"{len(voice_ids)} voice clips | {len(imgs)} images | pills={pill_think} | id={comp_id}\n"
    )
    return voice_ids


def main() -> None:
    targets = sys.argv[1:] if len(sys.argv) > 1 else S2_EPS
    used_voices: set[str] = set()
    for ep in targets:
        used_voices |= audit_one(ep)

    if len(targets) == len(S2_EPS) and VOICE_MANIFEST.exists():
        all_manifest = {row["id"] for row in json.loads(VOICE_MANIFEST.read_text(encoding="utf-8"))}
        missing = sorted(all_manifest - used_voices)
        assert not missing, f"Unused synthesized voice clips not placed in Season 2: {missing}"
        print(f"  [PASS] 100% voice coverage: all {len(all_manifest)}/{len(all_manifest)} Su Wan voice clips placed!")

    print(f"ALL SEASON 2 v7.0 AUDITS PASS ({len(targets)}/{len(targets)} episodes)")


if __name__ == "__main__":
    main()
