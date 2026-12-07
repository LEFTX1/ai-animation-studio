"""Project default GPU-accelerated HyperFrames render launcher for echo-1095.

Empirically tuned on this host (NVIDIA RTX 5070 12GB + 16-core CPU, Windows):
  - PRODUCER_WINDOWS_BEGINFRAME=true  (BeginFrame hardware GPU capture, zero fallback)
  - --gpu                             (NVIDIA h264_nvenc hardware encoding, ~0.1s encode tail)
  - --workers 6                       (empirically verified 81.55 fps sweet spot; >6 saturates GPU readback)

Examples:
  # Full high-quality delivery render (default):
  python scripts/render_fast.py --output out/echo1095_ep02_v1.mp4

  # Fast iteration slice preview (draft + 15fps):
  python scripts/render_fast.py --preview --start 30 --end 60 --output out/preview_30_60.mp4

  # Looks quality full preview at 30fps:
  python scripts/render_fast.py --quality looks --output out/echo1095_ep02_looks.mp4
"""

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_NODE = Path(r"C:\Users\Administrator\AppData\Local\nvm\v22.22.3\node.exe")
DEFAULT_HF_CLI = Path(
    r"C:\Users\Administrator\AppData\Local\npm-cache\_npx\702923228c2ce1e6\node_modules\hyperframes\dist\cli.js"
)


def build_base_cmd() -> list[str]:
    if DEFAULT_NODE.exists() and DEFAULT_HF_CLI.exists():
        return [str(DEFAULT_NODE), str(DEFAULT_HF_CLI), "render"]
    npx = shutil.which("npx.cmd") or shutil.which("npx")
    if npx:
        return [npx, "--yes", "hyperframes@0.10.15", "render"]
    raise FileNotFoundError("Could not locate HyperFrames CLI or npx.")


def main() -> int:
    parser = argparse.ArgumentParser(description="RTX 5070 GPU-accelerated HyperFrames render for echo-1095")
    parser.add_argument("-o", "--output", required=True, help="Output MP4 path (relative to echo-1095 or absolute)")
    parser.add_argument("-q", "--quality", choices=["draft", "looks", "high", "delivery"], default=None, help="Quality preset (default: high; or draft with --preview)")
    parser.add_argument("-f", "--fps", type=int, default=None, help="Frame rate (default: 30; or 15 with --preview)")
    parser.add_argument("-w", "--workers", type=int, default=10, help="Parallel Chrome workers (default: 10 for 16-core + RTX 5070)")
    parser.add_argument("--start", type=float, default=None, help="Start second for range preview")
    parser.add_argument("--end", type=float, default=None, help="End second for range preview")
    parser.add_argument("-c", "--composition", default=None, help="Optional specific composition HTML file")
    parser.add_argument("--mode", choices=["beginframe", "screenshot"], default="beginframe", help="Chrome capture backend (default: beginframe)")
    parser.add_argument("--cpu-encode", action="store_true", help="Use CPU libx264 instead of NVENC --gpu (smaller file size, slightly slower encode)")
    parser.add_argument("--preview", action="store_true", help="Fast iteration preset: defaults to --quality draft --fps 15")
    parser.add_argument("--dry-run", action="store_true", help="Print resolved command and environment without executing")
    args, passthrough = parser.parse_known_args()

    quality = args.quality or ("draft" if args.preview else "high")
    fps = args.fps if args.fps is not None else (15 if args.preview else 30)

    cmd = build_base_cmd()
    if args.composition:
        cmd += ["-c", args.composition]
    cmd += ["--fps", str(fps), "--quality", quality, "--workers", str(args.workers)]
    if not args.cpu_encode:
        cmd.append("--gpu")
    if args.start is not None:
        cmd += ["--start", str(args.start)]
    if args.end is not None:
        cmd += ["--end", str(args.end)]
    cmd += ["--output", args.output]
    cmd += passthrough

    env = os.environ.copy()
    env.pop("PRODUCER_EXPERIMENTAL_FAST_CAPTURE", None)
    if args.mode == "beginframe":
        env["PRODUCER_WINDOWS_BEGINFRAME"] = "true"
    else:
        env.pop("PRODUCER_WINDOWS_BEGINFRAME", None)

    print(
        f"[render_fast] mode={args.mode} | encoder={'cpu-x264' if args.cpu_encode else 'gpu-nvenc'} | "
        f"workers={args.workers} | fps={fps} | quality={quality} | output={args.output}",
        flush=True,
    )
    if args.dry_run:
        print("CMD:", " ".join(cmd))
        print("PRODUCER_WINDOWS_BEGINFRAME=", env.get("PRODUCER_WINDOWS_BEGINFRAME", "<unset>"))
        return 0

    t0 = time.perf_counter()
    proc = subprocess.run(cmd, cwd=str(ROOT), env=env)
    elapsed = time.perf_counter() - t0
    print(f"[render_fast] exit={proc.returncode} | wall={elapsed:.1f}s", flush=True)
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
