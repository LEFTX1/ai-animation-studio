import re
import sys
from pathlib import Path

ROOT = Path(r"e:\temp\echo-1095")
S2_EPS = ["s2_ep01", "s2_ep02", "s2_ep03", "s2_ep04", "s2_ep05"]


def get_bubble_text(txt: str, bid: str) -> str:
    idx = txt.find(f'id="{bid}"')
    assert idx != -1, f"Missing DOM id {bid}"
    snippet = txt[idx : idx + 2000]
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
    if "-m" in bid or "-wx-" in bid:
        bm = re.search(r'<div class="(?:msg-bubble|wx-bubble)[^"]*"[^>]*>(.*?)</div>', block, re.S)
        assert bm, f"Missing .msg-bubble/.wx-bubble inside {bid}"
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", bm.group(1))).strip()
    inner = re.sub(r"^[^>]*>", "", block)
    inner = re.sub(r"</div>\s*$", "", inner)
    inner = re.sub(r"<[^>]+>", " ", inner)
    plain = re.sub(r"\s+", " ", inner).strip()
    plain = re.sub(r"^(?:IMG|SD|FILE|AUD|CAD)_[A-Za-z0-9_.\-]+\s*(?:图片|文件夹|存档|音频|图纸)?\s*·\s*[0-9.]+\s*[MGK]B\s*", "", plain)
    return plain


def audit_one(ep: str) -> None:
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

    # 2) Compact thinking pill check
    old_think = len(re.findall(r"V7\.addClaudeThinkSteps\(", txt))
    pill_think = len(re.findall(r"V7\.addClaudeThinkPill\(", txt))
    assert old_think == 0, f"[{ep}] Found {old_think} legacy addClaudeThinkSteps calls!"
    assert pill_think >= 1, f"[{ep}] Expected >=1 compact addClaudeThinkPill calls, found {pill_think}"
    print(f"  [PASS] Compact think pills: addClaudeThinkSteps={old_think}, addClaudeThinkPill={pill_think}")

    # 3) Forbidden tokens & aspect-ratio redlines
    forbidden = [
        "Opus", "4.6 ∨", "5.5 ∨", "Sonnet", "Haiku",
        "Bash(", "WebSearch(", "Read(", "SnapshotDiff(", "IF target_alive_at",
        "timer-chip", "00:00 / 60s", "chrome-window", 'preserveAspectRatio="none"',
    ]
    for tok in forbidden:
        assert tok not in txt, f"[{ep}] Forbidden token {tok!r} found!"

    # 4) Verify every <canvas> uses 1:1 matching aspect-ratio
    canvases = re.findall(r"<canvas\b[^>]*>", txt)
    for ctag in canvases:
        mw = re.search(r'width="(\d+)"', ctag)
        mh = re.search(r'height="(\d+)"', ctag)
        assert mw and mh, f"[{ep}] Canvas missing width/height: {ctag}"
        w, h = mw.group(1), mh.group(1)
        assert f"aspect-ratio:{w}/{h}" in ctag.replace(" ", ""), f"[{ep}] Canvas missing 1:1 aspect-ratio:{w}/{h}: {ctag}"

    # 5) Verify every referenced local asset image exists
    imgs = sorted(set(re.findall(r'assets/images/[A-Za-z0-9_.\-]+', txt)))
    for rel in imgs:
        p = ROOT / rel
        assert p.exists(), f"[{ep}] Missing image asset: {p}"

    # 6) Verify timeline registration id matches hyphenated convention
    comp_id = f"{ep.replace('_', '-')}-full"
    assert f'id="{comp_id}"' in txt and f'__timelines["{comp_id}"]' in txt, f"[{ep}] Timeline ID mismatch for {comp_id}"
    print(f"  [PASS] 0 forbidden tokens | {len(canvases)} 1:1 canvases | {len(imgs)} verified images | id={comp_id}\n")


def main() -> None:
    targets = sys.argv[1:] if len(sys.argv) > 1 else S2_EPS
    for ep in targets:
        audit_one(ep)
    print(f"ALL SEASON 2 AUDITS PASS ({len(targets)}/{len(targets)} episodes)")


if __name__ == "__main__":
    main()
