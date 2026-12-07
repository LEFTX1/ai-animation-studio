import json
from pathlib import Path

files = sorted(Path(r"e:\temp\echo-1095\.hyperframes\artifacts\checks").glob("*.json"), key=lambda p: p.stat().st_mtime)
rep = json.loads(files[-1].read_text(encoding="utf-8"))
print("LATEST_CHECK:", files[-1].name, "ok=", rep.get("ok"))
for sec in ["lint", "runtime", "layout", "motion", "contrast", "craft", "audio"]:
    s = rep.get(sec, {})
    print(f"=== {sec.upper()} ok={s.get('ok')} err={s.get('errorCount')} warn={s.get('warningCount')} ===")
    for f in s.get("findings", [])[:15]:
        print(" ", f.get("severity"), f.get("code"), Path(f.get("sourceFile", "")).name, f.get("selector"), f.get("time"), f.get("message", "")[:160])
