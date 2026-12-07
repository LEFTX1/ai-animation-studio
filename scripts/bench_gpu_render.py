import json
import os
import re
import subprocess
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"e:\temp\echo-1095")
NODE = r"C:\Users\Administrator\AppData\Local\nvm\v22.22.3\node.exe"
HF_CLI = r"C:\Users\Administrator\AppData\Local\npm-cache\_npx\702923228c2ce1e6\node_modules\hyperframes\dist\cli.js"
SCRATCH = Path(r"C:\Users\Administrator\.gemini\antigravity\brain\a570fee7-1dab-44dd-abcb-10f1ee5132f2\scratch\gpu_bench")
SCRATCH.mkdir(parents=True, exist_ok=True)


def sample_frames(mp4_path: Path, times=(1.5, 4.5, 8.0, 12.0, 14.0)):
    cap = cv2.VideoCapture(str(mp4_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frames = []
    for t in times:
        idx = min(int(round(t * fps)), max(0, total - 1))
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, frame = cap.read()
        frames.append(frame if ok else None)
    cap.release()
    return frames, total


def parse_summary(stdout: str):
    capture_mode = ""
    breakdown = ""
    for line in stdout.splitlines():
        s = line.strip()
        if "capture ·" in s or "rendered in" in s:
            if "rendered in" in s:
                breakdown = s
            else:
                capture_mode = s
    # Also parse timings like capture 12.3s · encode 1.2s
    m_cap = re.search(r"capture\s+([0-9m.\s]+s)", stdout)
    m_enc = re.search(r"encode\s+([0-9m.\s]+s)", stdout)
    m_setup = re.search(r"setup\s+([0-9m.\s]+s)", stdout)
    fallback = "falling back" in stdout.lower() or "fallback" in stdout.lower()
    return {
        "capture_mode": capture_mode,
        "breakdown": breakdown,
        "setup": m_setup.group(1) if m_setup else "",
        "capture": m_cap.group(1) if m_cap else "",
        "encode": m_enc.group(1) if m_enc else "",
        "fallback_mentioned": fallback,
    }


def run_case(name: str, extra_args: list[str], extra_env: dict[str, str]):
    out_mp4 = SCRATCH / f"bench_{name}.mp4"
    if out_mp4.exists():
        out_mp4.unlink()
    cmd = [
        NODE,
        HF_CLI,
        "render",
        "--fps", "30",
        "--quality", "high",
        "--start", "0",
        "--end", "15",
        "--output", str(out_mp4),
        *extra_args,
    ]
    env = os.environ.copy()
    # Explicitly clear override env vars unless case sets them
    env.pop("PRODUCER_WINDOWS_BEGINFRAME", None)
    env.pop("PRODUCER_EXPERIMENTAL_FAST_CAPTURE", None)
    env.update(extra_env)

    t0 = time.perf_counter()
    proc = subprocess.run(cmd, cwd=str(ROOT), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    wall = time.perf_counter() - t0
    combined = proc.stdout + "\n" + proc.stderr
    (SCRATCH / f"bench_{name}.log").write_text(combined, encoding="utf-8")

    info = parse_summary(combined)
    frames, nb_frames = sample_frames(out_mp4) if (proc.returncode == 0 and out_mp4.exists()) else ([], 0)
    means = [float(f.mean()) if f is not None else -1.0 for f in frames]
    black_frames = sum(1 for m in means if m < 2.0)

    return {
        "name": name,
        "rc": proc.returncode,
        "wall_s": round(wall, 2),
        "size_mb": round(out_mp4.stat().st_size / (1024 * 1024), 2) if out_mp4.exists() else 0.0,
        "nb_frames": nb_frames,
        "black_frames": black_frames,
        "frame_means": [round(m, 1) for m in means],
        **info,
    }, frames


def main():
    cases = [
        ("baseline_auto6_cpu", [], {}),
        ("comboA1_gpu_w10", ["--gpu", "--workers", "10"], {}),
        ("comboA2_gpu_w12", ["--gpu", "--workers", "12"], {}),
        ("comboB_fastcap_gpu_w10", ["--gpu", "--workers", "10", "--experimental-fast-capture"], {}),
        ("comboC_beginframe_gpu_w10", ["--gpu", "--workers", "10"], {"PRODUCER_WINDOWS_BEGINFRAME": "true"}),
        ("comboC2_beginframe_gpu_w12", ["--gpu", "--workers", "12"], {"PRODUCER_WINDOWS_BEGINFRAME": "true"}),
    ]

    results = []
    ref_frames = None
    for name, args, env in cases:
        print(f"=== RUNNING {name} ===", flush=True)
        res, frames = run_case(name, args, env)
        if name == "baseline_auto6_cpu":
            ref_frames = frames
            res["mae_vs_baseline"] = 0.0
        elif ref_frames and frames and len(frames) == len(ref_frames):
            diffs = []
            for rf, cf in zip(ref_frames, frames):
                if rf is not None and cf is not None and rf.shape == cf.shape:
                    diffs.append(float(np.abs(rf.astype(np.float32) - cf.astype(np.float32)).mean()))
            res["mae_vs_baseline"] = round(sum(diffs) / len(diffs), 2) if diffs else -1.0
        else:
            res["mae_vs_baseline"] = -1.0
        results.append(res)
        print(json.dumps(res, ensure_ascii=False), flush=True)

    summary_path = SCRATCH / "bench_summary.json"
    summary_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print("SAVED_SUMMARY:", summary_path)


if __name__ == "__main__":
    main()
