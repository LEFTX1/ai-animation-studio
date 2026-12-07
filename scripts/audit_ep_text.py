import re
import sys
from pathlib import Path

ep = sys.argv[1] if len(sys.argv) > 1 else "ep02"
html_path = Path(rf"e:\temp\echo-1095\compositions\{ep}_full.html")
assert html_path.exists(), f"Missing {html_path}"
txt = html_path.read_text(encoding="utf-8")

# 1) Parse all V7.addPinyinTyping calls and reconstruct exact typed strings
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
    snippet = txt[idx : idx + 1500]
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
    if "-m" in bid:
        bm = re.search(r'<div class="msg-bubble"[^>]*>(.*?)</div>', block, re.S)
        assert bm, f"Missing .msg-bubble inside {bid}"
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", bm.group(1))).strip()
    inner = re.sub(r"^[^>]*>", "", block)
    inner = re.sub(r"</div>\s*$", "", inner)
    inner = re.sub(r"<[^>]+>", " ", inner)
    plain = re.sub(r"\s+", " ", inner).strip()
    plain = re.sub(r"^(?:IMG|SD|FILE)_[A-Za-z0-9_.\-]+\s*(?:图片|文件夹|存档)?\s*·\s*[0-9.]+\s*[MGK]B\s*", "", plain)
    return plain


# Auto-discover pairs from `// AUDIT_PAIR: var -> domId` declarations inside the HTML script
pairs = re.findall(r"//\s*AUDIT_PAIR:\s*(\w+)\s*->\s*([\w\-]+)", txt)
assert len(pairs) == len(typed_map), f"Found {len(typed_map)} addPinyinTyping calls but {len(pairs)} AUDIT_PAIR declarations!"

print(f"=== [{ep.upper()}] 1. VERBATIM TYPING <-> BUBBLE PARITY ({len(pairs)} MESSAGES) ===")
mismatches = 0
for var, bid in pairs:
    assert var in typed_map, f"Missing typing var {var}"
    t_str = typed_map[var]
    b_str = get_bubble_text(bid)
    ok = t_str == b_str
    print(f"  [{'PASS' if ok else 'FAIL'}] {var:10s} <-> {bid:10s}: {t_str}")
    if not ok:
        print(f"         DOM={b_str}")
        mismatches += 1
assert mismatches == 0, f"Found {mismatches} typing/bubble mismatches!"

print(f"\n=== [{ep.upper()}] 2. COMPACT THINKING PILL CHECK ===")
old_think = len(re.findall(r"V7\.addClaudeThinkSteps\(", txt))
pill_think = len(re.findall(r"V7\.addClaudeThinkPill\(", txt))
assert old_think == 0, f"Found {old_think} legacy addClaudeThinkSteps calls!"
assert pill_think >= 2, f"Expected >=2 compact addClaudeThinkPill calls, found {pill_think}"
print(f"  [PASS] addClaudeThinkSteps={old_think}, addClaudeThinkPill={pill_think}")

print(f"\n=== [{ep.upper()}] 3. PLOT-HOLE & FORBIDDEN TOKEN CHECK ===")
forbidden = [
    "窒息", "门锁故障", "煤气味", "从外面卡死", "门锁锈死", "(赌这", "推回干台阶", "脚滑跌入",
    "Opus", "4.6 ∨", "5.5 ∨", "Sonnet", "Haiku",
    "Bash(", "WebSearch(", "Read(", "SnapshotDiff(", "IF target_alive_at",
    "timer-chip", "00:00 / 60s", "耗时 38 秒", "chrome-window", "archive.citynews",
]
if ep in ("ep03", "ep04"):
    forbidden.extend(["18.6%", "81.4%"])
for tok in forbidden:
    assert tok not in txt, f"Forbidden token {tok!r} found in {html_path.name}!"
print(f"  [PASS] Zero forbidden/plot-hole tokens ({len(forbidden)} checked)")
print(f"\nALL_{ep.upper()}_TEXT_AND_LOGIC_AUDITS: PASS ({len(pairs)}/{len(pairs)} verbatim, {pill_think} compact pills, 0 plot holes)")
