import argparse
import json
import os
import subprocess
from pathlib import Path

import cv2
from PIL import Image, ImageDraw

OUT_DIR = Path(r"e:\temp\echo-1095\out")
SCRATCH_DIR = Path(r"C:\Users\Administrator\.gemini\antigravity\brain\a570fee7-1dab-44dd-abcb-10f1ee5132f2\scratch")
SCRATCH_DIR.mkdir(parents=True, exist_ok=True)


def verify(ep: str) -> None:
    if ep == "full":
        mp4_path = OUT_DIR / "echo1095_full_v1.mp4"
        out_sheet = SCRATCH_DIR / "full_final_sheet.png"
    else:
        n = int(ep)
        mp4_path = OUT_DIR / f"echo1095_ep0{n}_v1.mp4"
        out_sheet = SCRATCH_DIR / f"ep0{n}_final_sheet.png"

    if not mp4_path.exists():
        raise FileNotFoundError(f"Missing MP4: {mp4_path}")

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(mp4_path)],
        capture_output=True,
        text=True,
        check=True,
    )
    info = json.loads(probe.stdout)
    fmt = info.get("format", {})
    print("FILE:", mp4_path)
    print("SIZE_BYTES:", os.path.getsize(mp4_path))
    print("DURATION:", fmt.get("duration"))
    print("BIT_RATE:", fmt.get("bit_rate"))
    for s in info.get("streams", []):
        print(
            "STREAM:",
            s.get("index"),
            s.get("codec_type"),
            s.get("codec_name"),
            s.get("width"),
            s.get("height"),
            s.get("r_frame_rate"),
            s.get("sample_rate"),
            s.get("channels"),
            s.get("nb_frames"),
        )

    cap = cv2.VideoCapture(str(mp4_path))
    if not cap.isOpened():
        raise RuntimeError(f"Failed to open {mp4_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps

    # Sample 16 evenly spaced frames across 2% .. 98% of the video
    timestamps = [round(duration * (0.018 + i * (0.962 / 15.0)), 1) for i in range(16)]
    tile_w, tile_h = 480, 270
    cols, rows = 4, 4
    sheet = Image.new("RGB", (cols * tile_w, rows * tile_h), (12, 14, 18))
    draw = ImageDraw.Draw(sheet)

    for idx, ts in enumerate(timestamps):
        frame_idx = min(int(round(ts * fps)), max(0, total_frames - 1))
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ok, frame = cap.read()
        if not ok:
            print(f"WARN: failed frame at {ts}s")
            continue
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb).resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        r, c = divmod(idx, cols)
        x0, y0 = c * tile_w, r * tile_h
        sheet.paste(img, (x0, y0))
        label = f"#{idx+1:02d}  {ts:6.1f}s"
        draw.rectangle([x0 + 8, y0 + 8, x0 + 132, y0 + 30], fill=(0, 0, 0))
        draw.text((x0 + 14, y0 + 13), label, fill=(255, 220, 120))

    cap.release()
    sheet.save(out_sheet)
    print("SAVED_SHEET:", out_sheet, sheet.size)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", required=True, help="1, 2, 3, 4, or full")
    args = ap.parse_args()
    verify(args.ep)
