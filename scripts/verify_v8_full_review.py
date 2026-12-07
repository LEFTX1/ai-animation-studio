import json
import os
import subprocess
from pathlib import Path

import cv2
from PIL import Image, ImageDraw

ROOT = Path(r"e:\temp\echo-1095")
MP4 = ROOT / "out" / "echo1095_ep01_v8.mp4"
EV_PATH = ROOT / "assets" / "audio" / "ep01_v7_events.json"
SCRATCH = Path(r"C:\Users\Administrator\.gemini\antigravity\brain\a570fee7-1dab-44dd-abcb-10f1ee5132f2\scratch\v8_review")
SCRATCH.mkdir(parents=True, exist_ok=True)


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
        bw = min(tile_w - 16, max(150, len(label) * 8 + 70))
        draw.rectangle([x0 + 8, y0 + 8, x0 + 8 + bw, y0 + 30], fill=(0, 0, 0))
        draw.text((x0 + 14, y0 + 13), f"{ts:5.1f}s  {label}", fill=(255, 224, 120))
    sheet.save(out_path)
    print("SAVED:", out_path)


def main() -> None:
    assert MP4.exists(), f"Missing {MP4}"
    ev_data = json.loads(EV_PATH.read_text(encoding="utf-8"))
    dur = float(ev_data["total_duration"])
    evs = ev_data["events"]

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(MP4)],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(probe.stdout)
    print("FILE:", MP4, "SIZE_MB:", round(os.path.getsize(MP4) / (1024 * 1024), 2), "DUR:", info["format"].get("duration"))
    for s in info["streams"]:
        print("STREAM:", s.get("index"), s.get("codec_type"), s.get("codec_name"), s.get("width"), s.get("height"), s.get("r_frame_rate"), s.get("nb_frames"))

    # Locate exact event timestamps dynamically from events.json
    typings = [e for e in evs if e["kind"] == "TYPING"]
    by_tag = {e.get("tag"): e for e in evs if e.get("tag")}
    by_tgt = {}
    for e in evs:
        if e["kind"] == "TWEEN" and e.get("target") not in by_tgt:
            by_tgt[e["target"]] = e

    t_c1_end = typings[1]["end"]       # c1Res end (~40.9s)
    t_yr26 = by_tgt["#v7-yr-26"]["start"]
    t_c2_end = typings[3]["end"]       # c2Res end (~84.1s)
    t_m15_start = typings[10]["start"] # pMornRes
    t_m15_end = typings[10]["end"]
    t_c5_end = typings[9]["end"]       # c5Res (Turn 5 Echo loopback)
    t_bul_shim = by_tgt["#v7-bul-shim"]["start"]
    t_m22 = by_tag["pop-m22"]["start"]

    cap = cv2.VideoCapture(str(MP4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    # 1) 32-frame evenly spaced FULL-FILM review sheet (zero blind spots!)
    step = (dur - 4.0) / 31.0
    full32 = [(round(1.5 + i * step, 1), f"#{i+1:02d}") for i in range(32)]
    make_grid(cap, fps, total_frames, full32, cols=4, tile_w=480, tile_h=270, out_path=SCRATCH / "v8_full_32sheet.png")

    # 2) LIVE AI PROCESS #1: LED Super-Resolution 4-step sequence
    led_start = t_yr26 - 4.50
    make_grid(cap, fps, total_frames, [
        (led_start + 0.5, "LED 1: ROI zoom"),
        (led_start + 2.5, "LED 2: Mid-deblur wipe"),
        (led_start + 4.5, "LED 3: Sharp + OCR"),
        (t_yr26 + 2.2,    "LED 4: 4yr cards + reply"),
    ], cols=2, tile_w=800, tile_h=450, out_path=SCRATCH / "v8_proc1_led.png")

    # 3) LIVE AI PROCESS #2: 7391 Physical Forensics 4-step sequence
    # pre2 starts ~ t_c2_end + 3.0, lasts ~2.4s -> forensics runs ~6.2s after
    for_start = t_c2_end + 5.7
    make_grid(cap, fps, total_frames, [
        (for_start + 1.5, "FOR 1: SVG rays +14.2m"),
        (for_start + 3.4, "FOR 2: ELA highpass wipe"),
        (for_start + 5.6, "FOR 3: PRNU wave lock"),
        (for_start + 11.5, "FOR 4: 1095d verdict"),
    ], cols=2, tile_w=800, tile_h=450, out_path=SCRATCH / "v8_proc2_forensics.png")

    # 4) Pre-Send vs Post-Send Typing Parity Sheet (check c1, p2, pPred, pBook, pMorn, c8)
    parity_items = []
    for idx_t, name in [(1, "c1"), (2, "p2"), (6, "pPred"), (8, "pBook"), (10, "pMorn"), (14, "c8")]:
        te = typings[idx_t]["end"]
        parity_items.append((te - 0.03, f"{name} PRE-SEND"))
        parity_items.append((te + 0.85, f"{name} SENT"))
    make_grid(cap, fps, total_frames, parity_items, cols=4, tile_w=480, tile_h=270, out_path=SCRATCH / "v8_typing_parity.png")

    # 5) Targeted Full-Res 1080p Inspection Frames
    fullres = [
        (t_c1_end + 1.4,  SCRATCH / "v8_full_01_compact_pill_and_pre1.png"),
        (led_start + 4.5, SCRATCH / "v8_full_02_led_restored_ocr.png"),
        (for_start + 3.4, SCRATCH / "v8_full_03_forensics_ela.png"),
        (t_c5_end + 6.5,  SCRATCH / "v8_full_04_echo_loopback.png"),
        (t_m15_end - 0.05, SCRATCH / "v8_full_05_may17_vn_typing.png"),
        (t_m22 + 2.2,     SCRATCH / "v8_full_06_520_co_msg.png"),
        (t_bul_shim + 1.4, SCRATCH / "v8_full_07_402_co_bulletin.png"),
        (dur - 12.0,      SCRATCH / "v8_full_08_finale.png"),
    ]
    for ts, out_p in fullres:
        Image.fromarray(grab(cap, fps, total_frames, ts)).save(out_p)
        print("SAVED_1080P:", out_p, f"@{ts:.1f}s")

    cap.release()


if __name__ == "__main__":
    main()
