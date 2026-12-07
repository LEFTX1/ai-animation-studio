import json
import os
import subprocess
import sys
from pathlib import Path

import cv2
from PIL import Image, ImageDraw

ROOT = Path(r"e:\temp\echo-1095")


def grab(cap, fps: float, total_frames: int, ts: float):
    idx = min(max(0, int(round(ts * fps))), max(0, total_frames - 1))
    cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
    ok, frame = cap.read()
    assert ok, f"Failed reading frame at {ts}s"
    return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)


def make_grid(cap, fps, total_frames, items, cols, tile_w, tile_h, out_path: Path):
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tile_w, rows * tile_h), (8, 10, 16))
    draw = ImageDraw.Draw(sheet)
    for idx, (ts, label) in enumerate(items):
        rgb = grab(cap, fps, total_frames, ts)
        img = Image.fromarray(rgb).resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        r, c = divmod(idx, cols)
        x0, y0 = c * tile_w, r * tile_h
        sheet.paste(img, (x0, y0))
        bw = min(tile_w - 16, max(160, len(label) * 8 + 76))
        draw.rectangle([x0 + 8, y0 + 8, x0 + 8 + bw, y0 + 30], fill=(0, 0, 0))
        draw.text((x0 + 14, y0 + 13), f"{ts:5.1f}s  {label}", fill=(255, 224, 120))
    sheet.save(out_path)
    print("SAVED:", out_path)


def main() -> None:
    ep = sys.argv[1] if len(sys.argv) > 1 else "ep02"
    mp4 = Path(sys.argv[2]) if len(sys.argv) > 2 else (ROOT / "out" / f"echo1095_{ep}_v2.mp4")
    assert mp4.exists(), f"Missing {mp4}"
    ev_data = json.loads((ROOT / "assets" / "audio" / f"{ep}_events.json").read_text(encoding="utf-8"))
    dur = float(ev_data["total_duration"])

    scratch = Path(rf"C:\Users\Administrator\.gemini\antigravity\brain\a570fee7-1dab-44dd-abcb-10f1ee5132f2\scratch\{ep}_review")
    scratch.mkdir(parents=True, exist_ok=True)

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(mp4)],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(probe.stdout)
    print("FILE:", mp4, "SIZE_MB:", round(os.path.getsize(mp4) / (1024 * 1024), 2), "DUR:", info["format"].get("duration"))
    for s in info["streams"]:
        print("STREAM:", s.get("index"), s.get("codec_type"), s.get("codec_name"), s.get("width"), s.get("height"), s.get("r_frame_rate"), s.get("nb_frames"))

    cap = cv2.VideoCapture(str(mp4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    # 1) Prologue 4-strip
    make_grid(cap, fps, total_frames, [
        (0.2, "PROLOGUE 1"),
        (3.4, "PROLOGUE 1 HOLD"),
        (6.4, "PROLOGUE 2"),
        (10.0, "LIVE DESKTOP"),
    ], cols=2, tile_w=800, tile_h=450, out_path=scratch / f"{ep}_prologue_4strip.png")

    # 2) Full 32-frame evenly-spaced overview
    step = (dur - 4.0) / 31.0
    full32 = [(round(0.8 + i * step, 1), f"#{i+1:02d}") for i in range(32)]
    make_grid(cap, fps, total_frames, full32, cols=4, tile_w=480, tile_h=270, out_path=scratch / f"{ep}_full_32sheet.png")

    # 3) Save 6 evenly distributed high-res 1080p key showcase frames (custom timestamps via extra args or default fractions)
    if len(sys.argv) > 3:
        key_ts = [float(x) for x in sys.argv[3:]]
    else:
        key_ts = [round(dur * f, 1) for f in (0.18, 0.34, 0.50, 0.66, 0.80, 0.92)]
    for i, ts in enumerate(key_ts, 1):
        out_p = scratch / f"{ep}_full_{i:02d}.png"
        Image.fromarray(grab(cap, fps, total_frames, ts)).save(out_p)
        print(f"SAVED_1080P: {out_p} @{ts:.1f}s")

    cap.release()


if __name__ == "__main__":
    main()
