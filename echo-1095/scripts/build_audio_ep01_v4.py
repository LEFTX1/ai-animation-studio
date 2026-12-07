import json
import math
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

from audio_common import SR, place

ROOT = Path(r"e:\temp\echo-1095")
AUDIO_DIR = ROOT / "assets" / "audio"
SFX_HF = Path(r"C:\Users\Administrator\AppData\Local\npm-cache\_npx\702923228c2ce1e6\node_modules\hyperframes\dist\skills\media-use\audio\assets\sfx")
SFX_WIN = Path(r"C:\Windows\Media")


def load_sfx(path: Path, gain: float = 1.0, lowpass_hz: float | None = None, trim_sec: float | None = None) -> np.ndarray:
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(path), "-ar", str(SR), "-ac", "2", "-c:a", "pcm_f32le", str(tmp_path)],
            check=True,
            capture_output=True,
        )
        data, _ = sf.read(tmp_path, dtype="float32")
    finally:
        tmp_path.unlink(missing_ok=True)

    if trim_sec is not None:
        max_n = int(trim_sec * SR)
        if len(data) > max_n:
            data = data[:max_n].copy()
            fade = min(int(0.06 * SR), len(data))
            data[-fade:] *= np.linspace(1.0, 0.0, fade)[:, None]

    if lowpass_hz is not None:
        sos = signal.butter(2, lowpass_hz, btype="lowpass", fs=SR, output="sos")
        data[:, 0] = signal.sosfilt(sos, data[:, 0])
        data[:, 1] = signal.sosfilt(sos, data[:, 1])

    peak = float(np.max(np.abs(data)) or 1.0)
    return (data / peak * gain).astype(np.float32)


def make_organic_typing(base_key: np.ndarray, duration_sec: float, seed: int = 11) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = max(int(0.1 * SR), int(duration_sec * SR))
    buf = np.zeros((n, 2), dtype=np.float32)
    single = base_key[: min(len(base_key), int(0.075 * SR))].copy()
    cur = 0.015
    while cur < duration_sec - 0.08:
        amp = float(rng.uniform(0.30, 0.52))
        pos = int(cur * SR)
        end = min(n, pos + len(single))
        buf[pos:end] += single[: end - pos] * amp
        cur += float(rng.uniform(0.068, 0.118))
        if rng.random() < 0.12:
            cur += float(rng.uniform(0.05, 0.10))
    return buf


def make_backspace_taps(base_key: np.ndarray, n_taps: int = 3) -> np.ndarray:
    dur = n_taps * 0.12 + 0.1
    buf = np.zeros((int(dur * SR), 2), dtype=np.float32)
    sos = signal.butter(2, 2400, btype="lowpass", fs=SR, output="sos")
    warm = base_key[: min(len(base_key), int(0.075 * SR))].copy()
    warm[:, 0] = signal.sosfilt(sos, warm[:, 0])
    warm[:, 1] = signal.sosfilt(sos, warm[:, 1])
    for i in range(n_taps):
        place(buf, warm, i * 0.115 + 0.02, gain=0.45)
    return buf


def make_scroll_ticks(click_soft: np.ndarray, duration_sec: float = 1.35) -> np.ndarray:
    buf = np.zeros((int((duration_sec + 0.1) * SR), 2), dtype=np.float32)
    frag = click_soft[: min(len(click_soft), int(0.025 * SR))].copy()
    n_ticks = max(4, int(duration_sec / 0.14))
    for i in range(n_ticks):
        place(buf, frag, 0.03 + i * (duration_sec / n_ticks), gain=0.14)
    return buf


def make_acoustic_fluorescent_2305(click_soft: np.ndarray, pop_sfx: np.ndarray) -> np.ndarray:
    dur = 1.6
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    buf = np.zeros((n, 2), dtype=np.float32)
    relay = click_soft[: min(len(click_soft), int(0.045 * SR))].copy()
    for off in [0.02, 0.28, 0.54]:
        place(buf, relay, off, gain=0.42)
    hum = (t >= 0.56) * (1 - np.exp(-np.maximum(0, t - 0.56) * 7)) * np.exp(-np.maximum(0, t - 0.56) * 2.0) * (
        np.sin(2 * np.pi * 100 * t) * 0.035
    )
    buf[:, 0] += hum
    buf[:, 1] += hum
    place(buf, pop_sfx, 0.58, gain=0.32)
    return buf


def make_paper_rustle_piano() -> np.ndarray:
    dur = 3.8
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    env = (1 - np.exp(-t * 2.4)) * np.exp(-t * 0.55)
    freqs = [293.66, 440.0, 587.33]
    l = sum(np.sin(2 * np.pi * f * t) * (0.065 / (i + 1)) for i, f in enumerate(freqs)) * env
    r = sum(np.sin(2 * np.pi * (f * 1.0012) * t) * (0.065 / (i + 1)) for i, f in enumerate(freqs)) * env
    return np.column_stack([l, r]).astype(np.float32)


def build_clean_underscore(total_dur: float, swell_windows: list[tuple[float, float]]) -> np.ndarray:
    # ZERO air static! Only quiet felt drone during targeted dramatic tension windows (-34 dBFS).
    n = int(math.ceil(total_dur * SR))
    t = np.linspace(0, total_dur, n, False)
    drone_l = 0.018 * np.sin(2 * np.pi * 73.42 * t) + 0.010 * np.sin(2 * np.pi * 110.0 * t)
    drone_r = 0.018 * np.sin(2 * np.pi * 73.42 * t + 0.25) + 0.010 * np.sin(2 * np.pi * 110.0 * t + 0.5)
    lfo = 0.72 + 0.28 * np.sin(2 * np.pi * 0.09 * t)
    pad = np.column_stack([drone_l * lfo, drone_r * lfo]).astype(np.float32)

    gate = np.zeros(n, dtype=np.float32)
    ramp = int(1.1 * SR)
    for ws, we in swell_windows:
        i0 = max(0, int(ws * SR))
        i1 = min(n, int(we * SR))
        if i1 - i0 > 2 * ramp:
            gate[i0 : i0 + ramp] = np.maximum(gate[i0 : i0 + ramp], np.linspace(0.0, 1.0, ramp))
            gate[i0 + ramp : i1 - ramp] = 1.0
            gate[i1 - ramp : i1] = np.maximum(gate[i1 - ramp : i1], np.linspace(1.0, 0.0, ramp))
    pad *= gate[:, None]
    return pad


def main() -> None:
    # Real recorded system & desktop SFX only — gentle natural dBFS levels, zero AI dings
    sfx_click = load_sfx(SFX_HF / "click-soft.mp3", gain=0.14, lowpass_hz=5600)
    sfx_nav = load_sfx(SFX_WIN / "Windows Navigation Start.wav", gain=0.14)
    sfx_key = load_sfx(SFX_HF / "key-press.mp3", gain=0.16, lowpass_hz=5200)
    sfx_usb_done = load_sfx(SFX_WIN / "Windows Hardware Insert.wav", gain=0.18)
    sfx_pop = load_sfx(SFX_HF / "pop.mp3", gain=0.18, lowpass_hz=4800)
    sfx_offline = load_sfx(SFX_WIN / "Windows Critical Stop.wav", gain=0.16, lowpass_hz=4200)
    sfx_glitch = load_sfx(SFX_HF / "glitch-1.mp3", gain=0.22, trim_sec=0.45)
    sfx_impact = load_sfx(SFX_HF / "impact-bass-1.mp3", gain=0.42, lowpass_hz=2400)

    s01_start, s01_dur = 0.0, 37.5
    s02_start, s02_dur = 37.5, 54.5
    s03_start, s03_dur = 92.0, 48.5
    s04_start, s04_dur = 140.5, 44.0
    total_dur = 184.5

    timeline = {
        "s01": {"id": "ep01v4-s01-discovery", "start": s01_start, "duration": s01_dur},
        "s02": {"id": "ep01v4-s02-forensics", "start": s02_start, "duration": s02_dur},
        "s03": {"id": "ep01v4-s03-book-cat", "start": s03_start, "duration": s03_dur},
        "s04": {"id": "ep01v4-s04-worldline-diff", "start": s04_start, "duration": s04_dur},
    }

    total_samples = int(math.ceil(total_dur * SR))
    sfx_mix = np.zeros((total_samples, 2), dtype=np.float32)

    def add_clip(clip: np.ndarray, t_sec: float, gain: float = 1.0):
        place(sfx_mix, clip, t_sec, gain=gain)

    # ===== S1 (0.0 .. 37.5) =====
    add_clip(sfx_usb_done, s01_start + 1.8)
    add_clip(sfx_click, s01_start + 3.4)
    add_clip(sfx_click, s01_start + 8.2)
    add_clip(sfx_pop, s01_start + 9.6)
    add_clip(make_organic_typing(sfx_key, 3.65, seed=11), s01_start + 11.89)
    add_clip(sfx_nav, s01_start + 16.07)
    add_clip(sfx_pop, s01_start + 18.1)
    add_clip(sfx_pop, s01_start + 19.5)
    add_clip(sfx_click, s01_start + 22.0)
    add_clip(make_scroll_ticks(sfx_click, 1.45), s01_start + 23.76)
    add_clip(sfx_click, s01_start + 35.9)

    # ===== S2 (37.5 .. 92.0) — Zero Claude pings =====
    add_clip(sfx_click, s02_start + 0.42)
    add_clip(sfx_click, s02_start + 1.15)
    add_clip(make_organic_typing(sfx_key, 6.45, seed=21), s02_start + 1.94)
    add_clip(make_backspace_taps(sfx_key, 3), s02_start + 4.35)
    add_clip(sfx_nav, s02_start + 8.95)
    # Turn 2
    add_clip(make_organic_typing(sfx_key, 2.40, seed=22), s02_start + 22.06)
    add_clip(sfx_nav, s02_start + 24.88)
    add_clip(sfx_pop, s02_start + 25.73)
    add_clip(sfx_pop, s02_start + 28.13)
    add_clip(sfx_click, s02_start + 28.95)
    add_clip(make_scroll_ticks(sfx_click, 1.05), s02_start + 29.79)
    add_clip(sfx_click, s02_start + 34.49)
    add_clip(sfx_click, s02_start + 35.78)
    add_clip(make_organic_typing(sfx_key, 3.15, seed=23), s02_start + 36.43)
    add_clip(sfx_nav, s02_start + 40.10)
    add_clip(sfx_impact, s02_start + 50.85, gain=0.55)

    # ===== S3 (92.0 .. 140.5) =====
    add_clip(make_organic_typing(sfx_key, 2.20, seed=31), s03_start + 0.69)
    add_clip(sfx_nav, s03_start + 3.32)
    add_clip(sfx_pop, s03_start + 4.17)
    add_clip(make_organic_typing(sfx_key, 3.05, seed=32), s03_start + 5.63)
    add_clip(sfx_nav, s03_start + 9.16)
    add_clip(sfx_nav, s03_start + 16.44)
    add_clip(make_acoustic_fluorescent_2305(sfx_click, sfx_pop), s03_start + 18.94)
    add_clip(sfx_pop, s03_start + 20.49)
    add_clip(make_organic_typing(sfx_key, 3.25, seed=33), s03_start + 21.76)
    add_clip(sfx_nav, s03_start + 25.45)
    add_clip(make_organic_typing(sfx_key, 2.58, seed=34), s03_start + 34.88)
    add_clip(sfx_nav, s03_start + 37.90)
    add_clip(sfx_pop, s03_start + 38.65)
    add_clip(sfx_pop, s03_start + 40.80)
    add_clip(sfx_pop, s03_start + 41.30)
    add_clip(sfx_click, s03_start + 42.50)
    add_clip(make_paper_rustle_piano(), s03_start + 43.15)

    # ===== S4 (140.5 .. 184.5) =====
    add_clip(sfx_pop, s04_start + 0.60)
    add_clip(make_organic_typing(sfx_key, 1.05, seed=41), s04_start + 2.64)
    add_clip(sfx_click, s04_start + 4.22)
    add_clip(sfx_impact, s04_start + 4.51, gain=0.72)
    add_clip(make_organic_typing(sfx_key, 2.62, seed=42), s04_start + 10.17)
    add_clip(sfx_nav, s04_start + 13.22)
    add_clip(sfx_pop, s04_start + 14.07)
    add_clip(sfx_pop, s04_start + 15.37)
    add_clip(sfx_glitch, s04_start + 17.07)
    add_clip(sfx_pop, s04_start + 18.97)
    add_clip(sfx_offline, s04_start + 20.47)
    add_clip(sfx_click, s04_start + 21.86)
    add_clip(make_organic_typing(sfx_key, 3.00, seed=43), s04_start + 22.71)
    add_clip(sfx_nav, s04_start + 26.16)
    add_clip(sfx_impact, s04_start + 36.80, gain=0.78)

    # Restrained -34 dBFS pad strictly on high-tension reveals ONLY (silent everywhere else!)
    swell_windows = [
        (s01_start + 26.5, s01_start + 35.5),
        (s02_start + 47.0, s02_start + 54.0),
        (s03_start + 42.5, s03_start + 47.5),
        (s04_start + 3.8, s04_start + 10.0),
        (s04_start + 34.5, total_dur),
    ]
    pad = build_clean_underscore(total_dur, swell_windows)
    master = pad + sfx_mix

    raw_wav = AUDIO_DIR / "ep01_v4_raw.wav"
    final_wav = AUDIO_DIR / "ep01_v4_master.wav"
    sf.write(raw_wav, master, SR, subtype="PCM_24")

    # NO loudnorm! True-peak safe alimiter preserving quiet room silence.
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_wav),
            "-af", "alimiter=limit=0.70:attack=4:release=60:level=false",
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
            str(final_wav),
        ],
        check=True,
        capture_output=True,
    )
    raw_wav.unlink(missing_ok=True)

    manifest = {"total_duration": total_dur, "scenes": timeline}
    (AUDIO_DIR / "ep01_v4_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    peak_db = 20 * math.log10(float(np.max(np.abs(master)) or 1e-6))
    rms_db = 20 * math.log10(float(np.sqrt(np.mean(master ** 2)) or 1e-6))
    print(f"Ep1 v4 QUIET-CLEAN master ready: {final_wav} | {total_dur}s | peak={peak_db:.1f} dBFS | rms={rms_db:.1f} dBFS")


if __name__ == "__main__":
    main()
