import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"e:\temp\echo-1095")
NODE = r"C:\Users\Administrator\AppData\Local\nvm\v22.22.3\node.exe"
HF_CLI = r"C:\Users\Administrator\AppData\Local\npm-cache\_npx\702923228c2ce1e6\node_modules\hyperframes\dist\cli.js"

JOBS = [
    ("ep03", ["python", "scripts/audit_ep_text.py", "ep03"], ["python", "scripts/build_index_ep.py", "ep03"], "out/_new_ep03.mp4"),
    ("ep04", ["python", "scripts/audit_ep_text.py", "ep04"], ["python", "scripts/build_index_ep.py", "ep04"], "out/_new_ep04.mp4"),
    ("ep01", ["python", "scripts/audit_ep01_v7_text.py"], ["python", "scripts/build_index_v7.py"], "out/_new_ep01.mp4"),
]

def run(cmd, label):
    print(f"\n>>> [{label}] {' '.join(cmd)}", flush=True)
    res = subprocess.run(cmd, cwd=str(ROOT))
    if res.returncode != 0:
        print(f"!!! FAILED [{label}] exit={res.returncode}", flush=True)
        sys.exit(res.returncode)

for ep, audit_cmd, idx_cmd, out_mp4 in JOBS:
    run(audit_cmd, f"{ep}:audit")
    run(idx_cmd, f"{ep}:index")
    print(f"\n>>> [{ep}:check] hyperframes check --json", flush=True)
    chk = subprocess.run([NODE, HF_CLI, "check", "--json"], cwd=str(ROOT), capture_output=True, text=True)
    if chk.returncode != 0:
        print(chk.stdout[-800:], chk.stderr[-800:], flush=True)
        sys.exit(chk.returncode)
    files = sorted((ROOT / ".hyperframes/artifacts/checks").glob("*.json"), key=lambda p: p.stat().st_mtime)
    rep = json.loads(files[-1].read_text(encoding="utf-8"))
    ok = rep.get("ok")
    errs = {sec: rep.get(sec, {}).get("errorCount", 0) for sec in ["lint", "runtime", "layout", "motion", "contrast", "craft", "audio"]}
    print(f"[{ep}:check] report={files[-1].name} ok={ok} errs={errs}", flush=True)
    if not ok or any(v > 0 for v in errs.values()):
        for sec in ["lint", "runtime", "layout", "motion", "contrast", "craft", "audio"]:
            for f in rep.get(sec, {}).get("findings", []):
                if f.get("severity") == "error":
                    print("  ERROR:", sec, f.get("code"), f.get("selector"), f.get("time"), f.get("message"), flush=True)
        sys.exit(2)
    run(["python", "scripts/render_fast.py", "--output", out_mp4], f"{ep}:render")

print("\nALL_REMAINING_EPISODES_CHECKED_AND_RENDERED_OK", flush=True)
