import re
from pathlib import Path

txt = Path(r"e:\temp\echo-1095\compositions\ep01v7_full.html").read_text(encoding="utf-8")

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


def get_bubble_text(bid: str) -> str:
    idx = txt.find(f'id="{bid}"')
    assert idx != -1, f"Missing DOM id {bid}"
    snippet = txt[idx : idx + 1200]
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
    if bid.startswith("v7-m"):
        bm = re.search(r'<div class="msg-bubble"[^>]*>(.*?)</div>', block, re.S)
        assert bm, f"Missing .msg-bubble inside {bid}"
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", bm.group(1))).strip()
    inner = re.sub(r"^[^>]*>", "", block)
    inner = re.sub(r"</div>\s*$", "", inner)
    inner = re.sub(r"<[^>]+>", " ", inner)
    plain = re.sub(r"\s+", " ", inner).strip()
    plain = re.sub(r"^IMG_[A-Za-z0-9_]+\.jpg\s*图片\s*·\s*[0-9.]+\s*MB\s*", "", plain)
    return plain


pairs = [
    ("p1Res", "v7-m2"),
    ("c1Res", "v7-u1"),
    ("p2Res", "v7-m5"),
    ("c2Res", "v7-u2"),
    ("p3Res", "v7-m8"),
    ("c3Res", "v7-u3"),
    ("pPredRes", "v7-m10"),
    ("c4Res", "v7-u4"),
    ("pBookRes", "v7-m12"),
    ("c5Res", "v7-u5"),
    ("pMornRes", "v7-m15"),
    ("c6Res", "v7-u6"),
    ("p4Res", "v7-m19"),
    ("c7Res", "v7-u7"),
    ("pSafe1Res", "v7-m21b"),
    ("pSafe2Res", "v7-m21d"),
    ("pMorn20Res", "v7-m21f"),
    ("pMorn20bRes", "v7-m21h"),
    ("pPanic20Res", "v7-m22b"),
    ("c8Res", "v7-u8"),
]

print(f"=== 1. VERBATIM TYPING <-> SENT BUBBLE PARITY CHECK (ALL {len(pairs)} LIVE OUTGOING MESSAGES) ===")
mismatches = 0
for var, bid in pairs:
    assert var in typed_map, f"Missing typing variable {var}"
    t_str = typed_map[var]
    b_str = get_bubble_text(bid)
    ok = t_str == b_str
    print(f"  [{'PASS' if ok else 'FAIL'}] {var:9s} <-> {bid:6s}: {t_str}")
    if not ok:
        print(f"         DOM={b_str}")
        mismatches += 1
assert mismatches == 0, f"Found {mismatches} typing/bubble mismatches!"

print("\n=== 2. COMPACT THINKING PILL CHECK (NO HIDDEN THINKING-CHAIN TEXT BOXES) ===")
old_think = len(re.findall(r"V7\.addClaudeThinkSteps\(", txt))
pill_think = len(re.findall(r"V7\.addClaudeThinkPill\(", txt))
assert old_think == 0, f"Found {old_think} legacy addClaudeThinkSteps calls!"
assert pill_think == 9, f"Expected 9 compact addClaudeThinkPill calls, found {pill_think}"
print(f"  [PASS] addClaudeThinkSteps={old_think}, addClaudeThinkPill={pill_think}")

print("\n=== 3. PLOT-HOLE & FORBIDDEN TOKEN CHECK ===")
forbidden = [
    "窒息", "门锁故障", "煤气味", "从外面卡死", "门锁锈死", "Opus", "4.6 ∨", "5.5 ∨", "Sonnet", "Haiku",
    "Bash(", "WebSearch(", "Read(", "SnapshotDiff(", "IF target_alive_at",
    "timer-chip", "00:00 / 60s", "耗时 38 秒", "chrome-window", "archive.citynews",
]
for tok in forbidden:
    assert tok not in txt, f"Forbidden token {tok!r} found in ep01v7_full.html!"
print(f"  [PASS] Zero forbidden/plot-hole tokens ({len(forbidden)} checked)")
print(f"\nALL_V8_TEXT_AND_LOGIC_AUDITS: PASS ({len(pairs)}/{len(pairs)} verbatim parity, 9/9 compact pills, 0 plot holes)")
