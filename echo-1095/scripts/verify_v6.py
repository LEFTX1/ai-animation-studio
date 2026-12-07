import json
import os
import subprocess
from pathlib import Path

import cv2
from PIL import Image, ImageDraw

ROOT = Path(r"e:\temp\echo-1095")
MP4 = ROOT / "out" / "echo1095_ep01_v6.mp4"
SCRATCH = Path(r"C:\Users\Administrator\.gemini\antigravity\brain\a570fee7-1dab-44dd-abcb-10f1ee5132f2\scratch")
SCRATCH.mkdir(parents=True, exist_ok=True)


def run_static_audit() -> None:
    forbidden_html = [
        "Opus",
        "4.6 ∨",
        "5.5 ∨",
        "Sonnet",
        "Haiku",
        "Bash(",
        "WebSearch(",
        "Read(",
        "SnapshotDiff(",
        "IF target_alive_at",
        "timer-chip",
        "00:00 / 60s",
        "耗时 38 秒",
        "chrome-window",
        "archive.citynews",
    ]
    for fn in sorted((ROOT / "compositions").glob("ep01v6_*.html")):
        txt = fn.read_text(encoding="utf-8")
        for tok in forbidden_html:
            if tok in txt:
                raise AssertionError(f"Forbidden token {tok!r} found in {fn.name}")

    aud_lines = [
        ln for ln in (ROOT / "scripts" / "build_audio_ep01_v6.py").read_text(encoding="utf-8").splitlines()
        if not ln.lstrip().startswith("#")
    ]
    aud_code = "\n".join(aud_lines)
    for bad_sfx in ["make_paper_rustle_piano", "impact-bass-1", "glitch-1", "Windows Critical Stop", "loudnorm"]:
        if bad_sfx in aud_code:
            raise AssertionError(f"Banned audio pattern {bad_sfx!r} found in build_audio_ep01_v6.py")
    print("STATIC_AUDIT: PASS (0 forbidden tokens across all 5 v6 HTML files & audio script)")


def main() -> None:
    run_static_audit()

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

    manifest = json.loads((ROOT / "assets" / "audio" / "ep01_v6_manifest.json").read_text(encoding="utf-8"))
    s1 = manifest["scenes"]["s01"]["start"]
    s2 = manifest["scenes"]["s02"]["start"]
    s3 = manifest["scenes"]["s03"]["start"]
    s4 = manifest["scenes"]["s04"]["start"]
    s5 = manifest["scenes"]["s05"]["start"]

    # 20 contact-sheet timestamps spanning all 5 scenes & boundaries
    ts_list = [
        s1 + 13.8, s1 + 21.0, s2 + 0.2, s2 + 12.2,
        s2 + 17.5, s2 + 27.6, s2 + 32.2, s2 + 58.2,
        s3 + 0.2, s3 + 17.8, s3 + 33.8, s3 + 65.8,
        s3 + 74.8, s4 + 0.2, s4 + 10.5, s4 + 20.5,
        s4 + 51.8, s4 + 58.0, s4 + 62.0, s5 + 0.2,
    ]
    # Note: let's also extract targeted full-res frames including S5 finale!
    cap = cv2.VideoCapture(str(MP4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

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
        draw.rectangle([x0 + 8, y0 + 8, x0 + 138, y0 + 30], fill=(0, 0, 0))
        draw.text((x0 + 14, y0 + 13), f"#{idx+1:02d} {ts:6.1f}s", fill=(255, 220, 120))

    sheet_path = SCRATCH / "ep01_v6_sheet.png"
    sheet.save(sheet_path)
    print("SAVED_SHEET:", sheet_path)

    fullres_targets = [
        (s2 + 0.2, SCRATCH / "v6_01_s2_continuity_start.png"),
        (s2 + 12.2, SCRATCH / "v6_02_s2_claude_think_tools.png"),
        (s2 + 32.0, SCRATCH / "v6_03_s2_phone_compact_7391.png"),
        (s3 + 0.2, SCRATCH / "v6_04_s3_continuity_start.png"),
        (s3 + 65.8, SCRATCH / "v6_05_s3_day17_transition.png"),
        (s4 + 1.8, SCRATCH / "v6_06_s4_suwan_phone_hold.png"),
        (s4 + 20.5, SCRATCH / "v6_07_s4_claude_bulletin_card.png"),
        (s4 + 62.0, SCRATCH / "v6_08_s4_520_phone_final.png"),
        (s5 + 25.0, SCRATCH / "v6_09_s5_gradual_deduction_timeline.png"),
        (s5 + 37.5, SCRATCH / "v6_10_s5_final_verdict.png"),
        (s3 + 33.8, SCRATCH / "v6_11_s3_vague_question_book_plan.png"),
        (s3 + 56.8, SCRATCH / "v6_12_s3_late_night_claude.png"),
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
