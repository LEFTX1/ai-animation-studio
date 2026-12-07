import json
import os
import subprocess
from pathlib import Path

import cv2
from PIL import Image, ImageDraw

ROOT = Path(r"e:\temp\echo-1095")
MP4 = ROOT / "out" / "echo1095_ep01_v7.mp4"
SCRATCH = Path(r"C:\Users\Administrator\.gemini\antigravity\brain\a570fee7-1dab-44dd-abcb-10f1ee5132f2\scratch")
SCRATCH.mkdir(parents=True, exist_ok=True)


def run_static_audit() -> None:
    forbidden = [
        "Opus", "4.6 ∨", "5.5 ∨", "Sonnet", "Haiku",
        "Bash(", "WebSearch(", "Read(", "SnapshotDiff(",
        "IF target_alive_at", "timer-chip", "00:00 / 60s",
        "耗时 38 秒", "chrome-window", "archive.citynews",
    ]
    txt = (ROOT / "compositions" / "ep01v7_full.html").read_text(encoding="utf-8")
    for tok in forbidden:
        if tok in txt:
            raise AssertionError(f"Forbidden token {tok!r} in ep01v7_full.html")
    print("STATIC_AUDIT_V7: PASS")


def main() -> None:
    run_static_audit()
    if not MP4.exists():
        raise FileNotFoundError(f"Missing {MP4}")

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(MP4)],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(probe.stdout)
    print("FILE:", MP4)
    print("SIZE_BYTES:", os.path.getsize(MP4))
    print("DURATION:", info["format"].get("duration"))
    for s in info["streams"]:
        print("STREAM:", s.get("index"), s.get("codec_type"), s.get("codec_name"), s.get("width"), s.get("height"), s.get("r_frame_rate"), s.get("nb_frames"))

    cap = cv2.VideoCapture(str(MP4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    # 20 timestamps specifically checking Act transitions (ZERO jump!), curved drags, and every key moment
    ts_list = [
        13.5, 19.5, 31.8, 32.8,
        33.5, 45.0, 50.0, 64.5,
        92.5, 95.8, 129.0, 152.0,
        161.5, 170.5, 177.2, 196.5,
        228.0, 237.5, 243.5, 281.0,
    ]
    tile_w, tile_h = 480, 270
    sheet = Image.new("RGB", (4 * tile_w, 5 * tile_h), (10, 12, 18))
    draw = ImageDraw.Draw(sheet)
    for idx, ts in enumerate(ts_list):
        f_idx = min(int(round(ts * fps)), max(0, total_frames - 1))
        cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
        ok, frame = cap.read()
        if not ok:
            continue
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb).resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        r, c = divmod(idx, 4)
        x0, y0 = c * tile_w, r * tile_h
        sheet.paste(img, (x0, y0))
        draw.rectangle([x0 + 8, y0 + 8, x0 + 138, y0 + 30], fill=(0, 0, 0))
        draw.text((x0 + 14, y0 + 13), f"#{idx+1:02d} {ts:6.1f}s", fill=(255, 220, 120))
    sheet_path = SCRATCH / "ep01_v7_sheet.png"
    sheet.save(sheet_path)
    print("SAVED_SHEET:", sheet_path)

    fullres = [
        (31.8, SCRATCH / "v7_01_post_photos_unbroken.png"),
        (33.2, SCRATCH / "v7_02_curved_drag_to_claude.png"),
        (64.5, SCRATCH / "v7_03_phone_7391_passive_ts.png"),
        (95.5, SCRATCH / "v7_04_act2_to_act3_unbroken.png"),
        (177.5, SCRATCH / "v7_05_suwan_grad_phone_focus.png"),
        (238.0, SCRATCH / "v7_06_520_phone_final.png"),
        (244.0, SCRATCH / "v7_07_live_watcher_rewrite.png"),
        (281.0, SCRATCH / "v7_08_final_verdict.png"),
    ]
    for ts, out_p in fullres:
        f_idx = min(int(round(ts * fps)), max(0, total_frames - 1))
        cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
        ok, frame = cap.read()
        if ok:
            Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).save(out_p)
            print("SAVED_FULLRES:", out_p)
    cap.release()


if __name__ == "__main__":
    main()
