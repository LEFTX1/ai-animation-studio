import json
import os
import re
import subprocess
import time
from pathlib import Path

import cv2

ROOT = Path(r"e:\temp\echo-1095")
NODE = r"C:\Users\Administrator\AppData\Local\nvm\v22.22.3\node.exe"
HF_CLI = r"C:\Users\Administrator\AppData\Local\npm-cache\_npx\702923228c2ce1e6\node_modules\hyperframes\dist\cli.js"
SCRATCH = Path(r"C:\Users\Administrator\.gemini\antigravity\brain\a570fee7-1dab-44dd-abcb-10f1ee5132f2\scratch\gpu_bench_60s")
SCRATCH.mkdir(parents=True, exist_ok=True)


def run_case(name: str, extra_args: list[str], extra_env: dict[str, str]):
    out_mp4 = SCRATCH / f"{name}.mp4"
    if out_mp4.exists():
        out_mp4.unlink()
    cmd = [
        NODE, HF_CLI, "render",
        "--fps", "30",
        "--quality", "high",
        "--start", "0",
        "--end", "60",
        "--output", str(out_mp4),
        *extra_args,
    ]
    env = os.environ.copy()
    env.pop("PRODUCER_WINDOWS_BEGINFRAME", None)
    env.pop("PRODUCER_EXPERIMENTAL_FAST_CAPTURE", None)
    env.update(extra_env)

    t0 = time.perf_counter()
    proc = subprocess.Popen(cmd, cwd=str(ROOT), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
    lines = []
    t_f1 = None
    t_f200 = None
    t_fend = None
    f_at_200 = None
    f_at_end = None
    for line in proc.stdout:
        now = time.perf_counter() - t0
        lines.append(line)
        m = re.search(r'"code":"capture","done":(\d+),"total":(\d+)', line)
        if m:
            done = int(m.group(1))
            tot = int(m.group(2))
            if t_f1 is None and done >= 1:
                t_f1 = now
            if t_f200 is None and done >= 200:
                t_f200 = now
                f_at_200 = done
            if done >= tot and t_fend is None:
                t_fend = now
                f_at_end = done
    rc = proc.wait()
    wall = time.perf_counter() - t0
    txt = "".join(lines)
    (SCRATCH / f"{name}.log").write_text(txt, encoding="utf-8")

    steady_fps = 0.0
    if t_f200 is not None and t_fend is not None and t_fend > t_f200:
        steady_fps = round((f_at_end - f_at_200) / (t_fend - t_f200), 2)

    m_cap = re.search(r"capture\s+([0-9m.\s]+s)", txt)
    m_enc = re.search(r"encode\s+([0-9m.\s]+s)", txt)
    m_ren = re.search(r"rendered in\s+([0-9m.\s]+s)", txt)
    mode = ""
    for l in lines:
        if "capture ·" in l:
            mode = l.strip()
            break

    # Verify non-black frames across 0..60s
    black = 0
    nb = 0
    if rc == 0 and out_mp4.exists():
        cap = cv2.VideoCapture(str(out_mp4))
        nb = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        for sec in (2, 15, 32, 45, 58):
            cap.set(cv2.CAP_PROP_POS_FRAMES, min(sec * 30, max(0, nb - 1)))
            ok, fr = cap.read()
            if not ok or fr.mean() < 2.0:
                black += 1
        cap.release()

    proj_8715_cap_s = round(8715.0 / steady_fps + (t_f1 or 8.0), 1) if steady_fps > 0 else -1.0
    res = {
        "name": name,
        "rc": rc,
        "wall_s": round(wall, 1),
        "rendered_in": m_ren.group(1) if m_ren else "",
        "capture_s": m_cap.group(1) if m_cap else "",
        "encode_s": m_enc.group(1) if m_enc else "",
        "first_frame_s": round(t_f1, 1) if t_f1 else None,
        "steady_fps": steady_fps,
        "proj_ep01_cap_s": proj_8715_cap_s,
        "nb_frames": nb,
        "black_frames": black,
        "size_mb": round(out_mp4.stat().st_size / (1024 * 1024), 2) if out_mp4.exists() else 0.0,
        "mode": mode,
    }
    print(json.dumps(res, ensure_ascii=False), flush=True)
    return res


def main():
    cases = [
        ("w6_cpu_baseline", ["--workers", "6"], {}),
        ("w6_gpu_screenshot", ["--gpu", "--workers", "6"], {}),
        ("w8_gpu_screenshot", ["--gpu", "--workers", "8"], {}),
        ("w10_gpu_screenshot", ["--gpu", "--workers", "10"], {}),
        ("w8_gpu_beginframe", ["--gpu", "--workers", "8"], {"PRODUCER_WINDOWS_BEGINFRAME": "true"}),
        ("w10_gpu_beginframe", ["--gpu", "--workers", "10"], {"PRODUCER_WINDOWS_BEGINFRAME": "true"}),
        ("w6_gpu_fastcap", ["--gpu", "--workers", "6", "--experimental-fast-capture"], {}),
        ("w8_gpu_fastcap", ["--gpu", "--workers", "8", "--experimental-fast-capture"], {}),
    ]
    out = [run_case(n, a, e) for n, a, e in cases]
    (SCRATCH / "summary_60s.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE_60S_BENCH")


if __name__ == "__main__":
    main()
