import json
import os
import subprocess
from pathlib import Path

OUT_DIR = Path(r"e:\temp\echo-1095\out")
EPS = [OUT_DIR / f"echo1095_ep0{i}_v1.mp4" for i in range(1, 5)]
FULL_OUT = OUT_DIR / "echo1095_full_v1.mp4"
LIST_FILE = OUT_DIR / "concat_list.txt"


def probe_streams(path: Path) -> dict:
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    info = json.loads(p.stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    return {
        "duration": float(info["format"]["duration"]),
        "v_codec": v["codec_name"],
        "pix_fmt": v.get("pix_fmt"),
        "w": v["width"],
        "h": v["height"],
        "fps": v["r_frame_rate"],
        "a_codec": a["codec_name"],
        "sr": a["sample_rate"],
        "ch": a["channels"],
    }


def main() -> None:
    specs = []
    for p in EPS:
        if not p.exists():
            raise FileNotFoundError(f"Missing episode MP4: {p}")
        s = probe_streams(p)
        specs.append(s)
        print(f"Found {p.name}: {s['duration']:.2f}s | {s['w']}x{s['h']} {s['fps']} {s['v_codec']}/{s['pix_fmt']} | {s['a_codec']} {s['sr']}Hz {s['ch']}ch")

    # Always use concat filter with clean re-encode to guarantee sample-accurate A/V continuity across all 4 episodes
    inputs = []
    filter_parts = []
    for i, p in enumerate(EPS):
        inputs.extend(["-i", str(p)])
        filter_parts.append(f"[{i}:v:0][{i}:a:0]")
    filter_complex = "".join(filter_parts) + f"concat=n={len(EPS)}:v=1:a=1[v][a]"

    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        str(FULL_OUT),
    ]
    print("Concatenating full 4-episode cut into", FULL_OUT)
    subprocess.run(cmd, check=True)
    LIST_FILE.unlink(missing_ok=True)
    out_spec = probe_streams(FULL_OUT)
    expected = sum(s["duration"] for s in specs)
    print(f"DONE: {FULL_OUT} | size={os.path.getsize(FULL_OUT)} bytes | duration={out_spec['duration']:.2f}s (sum={expected:.2f}s)")


if __name__ == "__main__":
    main()
