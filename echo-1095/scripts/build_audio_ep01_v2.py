import json
import math
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from audio_common import (
    SR,
    make_claude_ping,
    make_echo_ding,
    make_error_buzz,
    make_glitch_rip,
    make_key_burst,
    make_mouse_click,
    make_sub_hit,
    make_tick,
    make_tx_sent,
    place,
)

ROOT = Path(r"e:\temp\echo-1095")
AUDIO_DIR = ROOT / "assets" / "audio"


def make_win11_usb_chime() -> np.ndarray:
    # Modern gentle ascending F#5 -> B5 glass chime
    dur = 0.72
    t = np.linspace(0, dur, int(SR * dur), False)
    n1 = np.sin(2 * np.pi * 739.99 * t) * np.exp(-t * 7.5) * 0.24
    t2 = np.maximum(0, t - 0.11)
    n2 = (t >= 0.11) * np.sin(2 * np.pi * 987.77 * t2) * np.exp(-t2 * 6.0) * 0.28
    sig = n1 + n2
    return np.column_stack([sig * 0.94, sig]).astype(np.float32)


def make_scroll_ticks() -> np.ndarray:
    dur = 0.42
    buf = np.zeros((int(SR * dur), 2), dtype=np.float32)
    for k in range(5):
        pos = int((0.03 + k * 0.075) * SR)
        kd = int(0.025 * SR)
        t = np.linspace(0, 0.025, kd, False)
        hit = np.exp(-t * 240) * np.sin(2 * np.pi * (1450 + k * 70) * t) * 0.26
        buf[pos : pos + kd, 0] += hit
        buf[pos : pos + kd, 1] += hit
    return buf


def make_backspace_burst(n_keys: int = 4) -> np.ndarray:
    dur = n_keys * 0.14 + 0.08
    buf = np.zeros((int(SR * dur), 2), dtype=np.float32)
    for k in range(n_keys):
        pos = int((k * 0.14 + 0.02) * SR)
        kd = int(0.06 * SR)
        t = np.linspace(0, 0.06, kd, False)
        # Slightly hollow lower thud distinct from normal keystrokes
        hit = (np.exp(-t * 130) * np.sin(2 * np.pi * 260 * t) * 0.55 + np.exp(-t * 200) * np.sin(2 * np.pi * 1450 * t) * 0.25) * 0.36
        buf[pos : pos + kd, 0] += hit
        buf[pos : pos + kd, 1] += hit
    return buf


def make_fluorescent_2305() -> np.ndarray:
    # 3 distinct fluorescent starter clicks + subtle 100Hz ballast hum recovery + SMS chime
    dur = 2.1
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    buf = np.zeros((n, 2), dtype=np.float32)
    for offset in [0.06, 0.42, 0.78]:
        pos = int(offset * SR)
        kd = int(0.11 * SR)
        lt = np.linspace(0, 0.11, kd, False)
        snap = np.exp(-lt * 45) * (np.sin(2 * np.pi * 120 * lt) * 0.42 + np.sin(2 * np.pi * 2600 * lt) * 0.32)
        buf[pos : pos + kd, 0] += snap
        buf[pos : pos + kd, 1] += snap
    # Power ballast hum comes on gently after 3rd click
    hum = (t >= 0.85) * (1 - np.exp(-np.maximum(0, t - 0.85) * 8)) * np.exp(-np.maximum(0, t - 0.85) * 1.4) * (
        np.sin(2 * np.pi * 100 * t) * 0.12 + np.sin(2 * np.pi * 200 * t) * 0.06
    )
    buf[:, 0] += hum
    buf[:, 1] += hum
    # Crisp 10086 SMS double blip at 1.45s
    s = make_echo_ding()
    place(buf, s, 1.38, gain=0.75)
    return buf


def make_ink_shimmer() -> np.ndarray:
    # Ethereal felt piano + gentle glass harmonic when blue-black cat ink appears
    dur = 3.8
    t = np.linspace(0, dur, int(SR * dur), False)
    env = (1 - np.exp(-t * 2.5)) * np.exp(-t * 0.45)
    freqs = [293.66, 440.0, 587.33, 880.0]
    l = sum(np.sin(2 * np.pi * f * t) * (0.18 / (i + 1)) for i, f in enumerate(freqs)) * env
    r = sum(np.sin(2 * np.pi * (f * 1.0018) * t) * (0.18 / (i + 1)) for i, f in enumerate(freqs)) * env
    return np.column_stack([l, r]).astype(np.float32) * 0.65


def make_monologue_breath() -> np.ndarray:
    dur = 3.2
    t = np.linspace(0, dur, int(SR * dur), False)
    env = (1 - np.exp(-t * 14)) * np.exp(-t * 1.15)
    sub = np.sin(2 * np.pi * 73.42 * t) * 0.28 + np.sin(2 * np.pi * 293.66 * t) * 0.16 + np.sin(2 * np.pi * 440.0 * t) * 0.06
    sig = sub * env
    return np.column_stack([sig, sig * 0.96]).astype(np.float32)


def build_ep01_v2_score(total_dur: float, scene_bounds: dict, mute_windows: list[tuple[float, float]]) -> np.ndarray:
    n = int(math.ceil(total_dur * SR))
    t = np.linspace(0, total_dur, n, False)
    rng = np.random.default_rng(2026)

    # Very subtle midnight room air tone
    raw_air = rng.normal(0, 0.012, n).astype(np.float32)
    win = int(0.015 * SR)
    air = np.convolve(raw_air, np.ones(win, dtype=np.float32) / win, mode="same")
    score = np.column_stack([air * 0.4, air * 0.4]).astype(np.float32)

    # Deep D-minor nocturnal drone bed
    drone_l = 0.14 * np.sin(2 * np.pi * 73.42 * t) + 0.08 * np.sin(2 * np.pi * 110.0 * t) + 0.05 * np.sin(2 * np.pi * 174.61 * t)
    drone_r = 0.14 * np.sin(2 * np.pi * 73.42 * t + 0.2) + 0.08 * np.sin(2 * np.pi * 110.0 * t + 0.5) + 0.05 * np.sin(2 * np.pi * 164.81 * t)
    lfo = 0.55 + 0.45 * np.sin(2 * np.pi * 0.075 * t)
    score[:, 0] += drone_l * lfo * 0.34
    score[:, 1] += drone_r * lfo * 0.34

    # Felt piano arpeggio pulse from S2 onward
    notes = [293.66, 349.23, 440.0, 392.0, 329.63, 293.66, 349.23, 261.63]
    cur = scene_bounds["s02"]["start"] + 1.0
    idx = 0
    while cur < total_dur - 4.0:
        f = notes[idx % len(notes)]
        idx += 1
        pos = int(cur * SR)
        nd = int(2.3 * SR)
        nt = np.linspace(0, 2.3, min(nd, n - pos), False)
        if len(nt) > 10:
            note_sig = (np.sin(2 * np.pi * f * nt) * 0.72 + np.sin(2 * np.pi * f * 2 * nt) * 0.16) * np.exp(-nt * 2.0) * (1 - np.exp(-nt * 120)) * 0.14
            pan = 0.38 if idx % 2 == 0 else 0.62
            score[pos : pos + len(nt), 0] += note_sig * (1 - pan + 0.3)
            score[pos : pos + len(nt), 1] += note_sig * (pan + 0.3)
        cur += 1.95

    fade_in = min(n, int(2.0 * SR))
    fade_out = min(n, int(2.5 * SR))
    score[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    score[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]

    # Sudden dramatic drops to true midnight silence around inner monologues & death bulletin
    gain = np.ones(n, dtype=np.float32)
    for ws, we in mute_windows:
        i0 = max(0, int(ws * SR))
        i1 = min(n, int(we * SR))
        ramp = int(0.18 * SR)
        if i1 > i0:
            gain[i0:i1] = 0.04
            if i0 - ramp > 0:
                gain[i0 - ramp : i0] = np.linspace(1.0, 0.04, ramp)
            if i1 + ramp < n:
                gain[i1 : i1 + ramp] = np.linspace(0.04, 1.0, ramp)
    score *= gain[:, None]
    return score


def main() -> None:
    s01_start, s01_dur = 0.0, 46.0
    s02_start, s02_dur = 46.0, 48.0
    s03_start, s03_dur = 94.0, 44.0
    s04_start, s04_dur = 138.0, 52.0
    total_dur = 190.0

    timeline = {
        "s01": {"id": "ep01v2-s01-discovery", "start": s01_start, "duration": s01_dur},
        "s02": {"id": "ep01v2-s02-forensics", "start": s02_start, "duration": s02_dur},
        "s03": {"id": "ep01v2-s03-book-cat", "start": s03_start, "duration": s03_dur},
        "s04": {"id": "ep01v2-s04-worldline-diff", "start": s04_start, "duration": s04_dur},
    }

    sfx_cues = [
        # S1 (0..46s)
        ("win11_usb", 2.2),
        ("mouse_click", 4.6),
        ("monologue_breath", 6.5),
        ("mouse_click", 11.4),
        ("echo_ding", 13.8),
        ("key_burst_16", 18.6),
        ("key_burst_10", 20.1),
        ("tx_sent", 21.8),
        ("echo_ding", 23.0),
        ("echo_ding", 24.4),
        ("mouse_click", 26.6),
        ("scroll_ticks", 29.2),
        ("sub_hit", 36.0),
        ("monologue_breath", 36.8),

        # S2 (46..94s)
        ("mouse_click", 46.8),
        ("key_burst_14", 49.0),
        ("backspace", 50.8),
        ("key_burst_16", 52.0),
        ("tx_sent", 54.4),
        ("claude_ping", 56.2),
        ("claude_ping", 68.5),
        ("key_burst_16", 76.2),
        ("tx_sent", 78.2),
        ("echo_ding", 80.2),
        ("echo_ding", 82.6),
        ("sub_hit", 83.0),
        ("monologue_breath", 83.4),
        ("claude_ping", 88.8),

        # S3 (94..138s)
        ("key_burst_14", 94.6),
        ("tx_sent", 96.4),
        ("echo_ding", 97.6),
        ("key_burst_14", 99.6),
        ("claude_ping", 102.8),
        ("tx_sent", 106.4),
        ("tick", 108.0),
        ("tick", 109.0),
        ("tick", 110.0),
        ("fluorescent_2305", 111.0),
        ("claude_ping", 118.8),
        ("echo_ding", 123.5),
        ("echo_ding", 125.0),
        ("ink_shimmer", 127.6),
        ("monologue_breath", 130.5),

        # S4 (138..190s)
        ("echo_ding", 138.8),
        ("key_burst_10", 142.2),
        ("sub_hit", 146.8),
        ("monologue_breath", 150.2),
        ("key_burst_16", 155.5),
        ("tx_sent", 157.8),
        ("echo_ding", 160.2),
        ("glitch_rip", 163.2),
        ("claude_ping", 165.4),
        ("error_buzz", 169.5),
        ("claude_ping", 174.0),
        ("sub_hit", 181.2),
        ("monologue_breath", 183.0),
    ]

    mute_windows = [
        (35.8, 45.8),
        (82.7, 88.2),
        (146.5, 155.0),
        (182.6, 190.0),
    ]

    total_samples = int(math.ceil(total_dur * SR))
    bgm = build_ep01_v2_score(total_dur, timeline, mute_windows)

    bank = {
        "mouse_click": make_mouse_click(),
        "win11_usb": make_win11_usb_chime(),
        "scroll_ticks": make_scroll_ticks(),
        "backspace": make_backspace_burst(4),
        "key_burst_10": make_key_burst(10, 11.5, seed=101),
        "key_burst_14": make_key_burst(14, 12.0, seed=102),
        "key_burst_16": make_key_burst(16, 13.0, seed=103),
        "echo_ding": make_echo_ding(),
        "claude_ping": make_claude_ping(),
        "tx_sent": make_tx_sent(),
        "fluorescent_2305": make_fluorescent_2305(),
        "ink_shimmer": make_ink_shimmer(),
        "glitch_rip": make_glitch_rip(),
        "sub_hit": make_sub_hit(),
        "tick": make_tick(),
        "error_buzz": make_error_buzz(),
        "monologue_breath": make_monologue_breath(),
    }

    sfx_mix = np.zeros((total_samples, 2), dtype=np.float32)
    for kind, ts in sfx_cues:
        place(sfx_mix, bank[kind], ts, gain=0.82)

    master = bgm * 0.72 + sfx_mix * 0.95
    raw_wav = AUDIO_DIR / "ep01_v2_raw.wav"
    final_wav = AUDIO_DIR / "ep01_v2_master.wav"
    sf.write(raw_wav, master, SR, subtype="PCM_24")

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_wav),
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
            str(final_wav),
        ],
        check=True,
        capture_output=True,
    )
    raw_wav.unlink(missing_ok=True)

    manifest = {"total_duration": total_dur, "scenes": timeline}
    (AUDIO_DIR / "ep01_v2_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Ep1 v2 ZERO-TTS master audio ready: {final_wav} | {total_dur}s")


if __name__ == "__main__":
    main()
