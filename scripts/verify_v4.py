import json
import os
import subprocess
from pathlib import Path

import cv2
from PIL import Image, ImageDraw

MP4 = Path(r"e:\temp\echo-1095\out\echo1095_ep01_v5.mp4")
SCRATCH = Path(r"C:\Users\Administrator\.gemini\antigravity\brain\a570fee7-1dab-44dd-abcb-10f1ee5132f2\scratch")
SCRATCH.mkdir(parents=True, exist_ok=True)


def main() -> None:
    if not MP4.exists():
        raise FileNotFoundError(f"Missing {MP4}")

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(MP4)],
        capture_output=True,
        text=True,
        check=True,
    )
    info = json.loads(probe.stdout)
    fmt = info["format"]
    print("FILE:", MP4)
    print("SIZE_BYTES:", os.path.getsize(MP4))
    print("DURATION:", fmt.get("duration"))
    for s in info["streams"]:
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

    cap = cv2.VideoCapture(str(MP4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    # 20 tiles covering S1 (0..37.5), S2 (37.5..92.0), S3 (92.0..140.5), S4 (140.5..184.5)
    ts_list = [
        6.0, 13.6, 20.2, 31.8,
        43.0, 46.1, 51.0, 61.5,
        66.0, 81.5, 90.0, 96.7,
        120.5, 133.2, 137.5, 147.2,
        151.9, 156.4, 175.4, 182.5,
    ]
    tile_w, tile_h = 480, 270
    cols, rows = 4, 5
    sheet = Image.new("RGB", (cols * tile_w, rows * tile_h), (10, 12, 18))
    draw = ImageDraw.Draw(sheet)

    for idx, ts in enumerate(ts_list):
        f_idx = min(int(round(ts * fps)), max(0, total_frames - 1))
        cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
        ok, frame = cap.read()
        if not ok:
            continue
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb).resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        r, c = divmod(idx, cols)
        x0, y0 = c * tile_w, r * tile_h
        sheet.paste(img, (x0, y0))
        draw.rectangle([x0 + 8, y0 + 8, x0 + 132, y0 + 30], fill=(0, 0, 0))
        draw.text((x0 + 14, y0 + 13), f"#{idx+1:02d}  {ts:6.1f}s", fill=(255, 220, 120))

    sheet_path = SCRATCH / "ep01_v4_sheet.png"
    sheet.save(sheet_path)
    print("SAVED_SHEET:", sheet_path)

    fullres_targets = [
        (13.6, SCRATCH / "v4_cam_01_s1_typing_with_msg.png"),
        (20.2, SCRATCH / "v4_cam_02_s1_post_send_chat.png"),
        (66.0, SCRATCH / "v4_cam_03_s2_t2_post_send.png"),
        (96.7, SCRATCH / "v4_cam_04_s3_b1_post_send.png"),
        (151.9, SCRATCH / "v4_cam_05_s4_warn_typing.png"),
        (156.4, SCRATCH / "v4_cam_06_s4_post_send_safe.png"),
    ]
    for ts, out_p in fullres_targets:
        f_idx = min(int(round(ts * fps)), max(0, total_frames - 1))
        cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
        ok, frame = cap.read()
        if ok:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            Image.fromarray(rgb).save(out_p)
            print("SAVED_FULLRES:", out_p)

    cap.release()


if __name__ == "__main__":
    main()
