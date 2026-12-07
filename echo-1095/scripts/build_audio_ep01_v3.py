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


def make_organic_typing(base_key: np.ndarray, typing_loop: np.ndarray, duration_sec: float, seed: int = 11) -> np.ndarray:
    # Layer softened real key-press events with subtle organic human cadence (no synthetic beep/thud!)
    rng = np.random.default_rng(seed)
    n = int(duration_sec * SR)
    buf = np.zeros((n, 2), dtype=np.float32)
    single = base_key[: min(len(base_key), int(0.09 * SR))].copy()
    cur = 0.02
    while cur < duration_sec - 0.12:
        amp = float(rng.uniform(0.32, 0.56))
        pos = int(cur * SR)
        end = min(n, pos + len(single))
        buf[pos:end] += single[: end - pos] * amp
        # Natural human typing interval (~90–145ms, occasional slight pause)
        cur += float(rng.uniform(0.085, 0.145))
        if rng.random() < 0.16:
            cur += float(rng.uniform(0.08, 0.16))
    return buf


def make_backspace_taps(base_key: np.ndarray, n_taps: int = 4) -> np.ndarray:
    # Slower deliberate backspaces using real recorded key sound pitch-warmed gently
    dur = n_taps * 0.16 + 0.1
    buf = np.zeros((int(dur * SR), 2), dtype=np.float32)
    sos = signal.butter(2, 2600, btype="lowpass", fs=SR, output="sos")
    warm = base_key[: min(len(base_key), int(0.09 * SR))].copy()
    warm[:, 0] = signal.sosfilt(sos, warm[:, 0])
    warm[:, 1] = signal.sosfilt(sos, warm[:, 1])
    for i in range(n_taps):
        place(buf, warm, i * 0.155 + 0.02, gain=0.58)
    return buf


def make_scroll_ticks(click_soft: np.ndarray) -> np.ndarray:
    # Tactile tiny mouse-wheel detents built from faint highpassed fragments of click-soft
    dur = 0.55
    buf = np.zeros((int(dur * SR), 2), dtype=np.float32)
    frag = click_soft[: min(len(click_soft), int(0.032 * SR))].copy()
    for i in range(6):
        place(buf, frag, 0.02 + i * 0.08, gain=0.22)
    return buf


def make_acoustic_fluorescent_2305(click_soft: np.ndarray, pop_sfx: np.ndarray) -> np.ndarray:
    # Authentic muffled room light relay clicks + mains hum recovery + soft Echo SMS pop (NO synth zap, NO TTS!)
    dur = 2.0
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    buf = np.zeros((n, 2), dtype=np.float32)
    relay = click_soft[: min(len(click_soft), int(0.05 * SR))].copy()
    for off in [0.05, 0.42, 0.80]:
        place(buf, relay, off, gain=0.62)
    # Soft 100Hz acoustic ballast bloom
    hum = (t >= 0.85) * (1 - np.exp(-np.maximum(0, t - 0.85) * 6)) * np.exp(-np.maximum(0, t - 0.85) * 1.6) * (
        np.sin(2 * np.pi * 100 * t) * 0.08 + np.sin(2 * np.pi * 200 * t) * 0.03
    )
    buf[:, 0] += hum
    buf[:, 1] += hum
    place(buf, pop_sfx, 1.38, gain=0.35)
    return buf


def make_paper_rustle_piano() -> np.ndarray:
    # Subtle warm felt-piano chord + soft paper brush texture when Page 88 ink materializes
    dur = 4.2
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    env = (1 - np.exp(-t * 2.2)) * np.exp(-t * 0.42)
    freqs = [293.66, 440.0, 587.33]
    l = sum(np.sin(2 * np.pi * f * t) * (0.14 / (i + 1)) for i, f in enumerate(freqs)) * env
    r = sum(np.sin(2 * np.pi * (f * 1.0015) * t) * (0.14 / (i + 1)) for i, f in enumerate(freqs)) * env
    return np.column_stack([l, r]).astype(np.float32) * 0.72


def build_nocturnal_score(total_dur: float, scene_bounds: dict, mute_windows: list[tuple[float, float]]) -> np.ndarray:
    n = int(math.ceil(total_dur * SR))
    t = np.linspace(0, total_dur, n, False)
    rng = np.random.default_rng(202605)

    # Soft muffled midnight AC air bed
    raw_air = rng.normal(0, 0.010, n).astype(np.float32)
    win = int(0.018 * SR)
    air = np.convolve(raw_air, np.ones(win, dtype=np.float32) / win, mode="same")
    score = np.column_stack([air * 0.35, air * 0.35]).astype(np.float32)

    # Restrained cinema cello/pad drone
    drone_l = 0.12 * np.sin(2 * np.pi * 73.42 * t) + 0.07 * np.sin(2 * np.pi * 110.0 * t)
    drone_r = 0.12 * np.sin(2 * np.pi * 73.42 * t + 0.2) + 0.07 * np.sin(2 * np.pi * 110.0 * t + 0.5)
    lfo = 0.55 + 0.45 * np.sin(2 * np.pi * 0.07 * t)
    score[:, 0] += drone_l * lfo * 0.32
    score[:, 1] += drone_r * lfo * 0.32

    # Subtle felt piano motif starting in S2
    notes = [293.66, 349.23, 440.0, 392.0, 329.63, 293.66, 349.23, 261.63]
    cur = scene_bounds["s02"]["start"] + 3.0
    idx = 0
    while cur < total_dur - 4.0:
        f = notes[idx % len(notes)]
        idx += 1
        pos = int(cur * SR)
        nd = int(2.4 * SR)
        nt = np.linspace(0, 2.4, min(nd, n - pos), False)
        if len(nt) > 10:
            note_sig = (np.sin(2 * np.pi * f * nt) * 0.72 + np.sin(2 * np.pi * f * 2 * nt) * 0.12) * np.exp(-nt * 2.0) * (1 - np.exp(-nt * 90)) * 0.11
            pan = 0.40 if idx % 2 == 0 else 0.60
            score[pos : pos + len(nt), 0] += note_sig * (1 - pan + 0.3)
            score[pos : pos + len(nt), 1] += note_sig * (pan + 0.3)
        cur += 2.2

    fade_in = min(n, int(2.0 * SR))
    fade_out = min(n, int(2.5 * SR))
    score[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    score[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]

    gain = np.ones(n, dtype=np.float32)
    for ws, we in mute_windows:
        i0 = max(0, int(ws * SR))
        i1 = min(n, int(we * SR))
        ramp = int(0.18 * SR)
        if i1 > i0:
            gain[i0:i1] = 0.03
            if i0 - ramp > 0:
                gain[i0 - ramp : i0] = np.linspace(1.0, 0.03, ramp)
            if i1 + ramp < n:
                gain[i1 : i1 + ramp] = np.linspace(0.03, 1.0, ramp)
    score *= gain[:, None]
    return score


def main() -> None:
    # Load genuine recorded system & SFX assets (ZERO synthetic "biubiu/jiujiu", ZERO Claude dings!)
    sfx_click = load_sfx(SFX_HF / "click-soft.mp3", gain=0.48, lowpass_hz=6200)
    sfx_nav = load_sfx(SFX_WIN / "Windows Navigation Start.wav", gain=0.36)
    sfx_key = load_sfx(SFX_HF / "key-press.mp3", gain=0.52, lowpass_hz=5800)
    sfx_typing_loop = load_sfx(SFX_HF / "typing.mp3", gain=0.42, lowpass_hz=5800)
    sfx_usb_done = load_sfx(SFX_WIN / "Windows Hardware Insert.wav", gain=0.55)
    sfx_pop = load_sfx(SFX_HF / "pop.mp3", gain=0.38, lowpass_hz=5200)
    sfx_offline = load_sfx(SFX_WIN / "Windows Critical Stop.wav", gain=0.35, lowpass_hz=4500)
    sfx_glitch = load_sfx(SFX_HF / "glitch-1.mp3", gain=0.46, trim_sec=0.44)
    sfx_impact = load_sfx(SFX_HF / "impact-bass-1.mp3", gain=0.72, lowpass_hz=3200)

    s01_start, s01_dur = 0.0, 46.0
    s02_start, s02_dur = 46.0, 62.0
    s03_start, s03_dur = 108.0, 44.0
    s04_start, s04_dur = 152.0, 54.0
    total_dur = 206.0

    timeline = {
        "s01": {"id": "ep01v3-s01-discovery", "start": s01_start, "duration": s01_dur},
        "s02": {"id": "ep01v3-s02-forensics", "start": s02_start, "duration": s02_dur},
        "s03": {"id": "ep01v3-s03-book-cat", "start": s03_start, "duration": s03_dur},
        "s04": {"id": "ep01v3-s04-worldline-diff", "start": s04_start, "duration": s04_dur},
    }

    total_samples = int(math.ceil(total_dur * SR))
    sfx_mix = np.zeros((total_samples, 2), dtype=np.float32)

    # Helper to drop clips cleanly
    def add_clip(clip: np.ndarray, t_sec: float, gain: float = 1.0):
        place(sfx_mix, clip, t_sec, gain=gain)

    # ===== S1 (0..46s) =====
    add_clip(sfx_usb_done, 2.2)
    add_clip(sfx_click, 4.6)
    add_clip(sfx_click, 11.4)
    add_clip(sfx_pop, 13.8, gain=0.85)
    add_clip(make_organic_typing(sfx_key, sfx_typing_loop, 2.9, seed=11), 18.6)
    add_clip(sfx_nav, 21.7)
    add_clip(sfx_pop, 23.0, gain=0.8)
    add_clip(sfx_pop, 24.4, gain=0.8)
    add_clip(sfx_click, 26.6)
    add_clip(make_scroll_ticks(sfx_click), 29.2)

    # ===== S2 (46..108s) — Note: CLAUDE MAKES ZERO PINGS! Only authentic human clicks/typing + Echo pops =====
    # Turn 1 drag rainy_mall -> type -> backspace -> retype -> click send -> Claude thinks & streams silently
    add_clip(sfx_click, 46.6)
    add_clip(make_organic_typing(sfx_key, sfx_typing_loop, 2.0, seed=21), 49.0)
    add_clip(make_backspace_taps(sfx_key, 4), 51.0)
    add_clip(make_organic_typing(sfx_key, sfx_typing_loop, 2.5, seed=22), 52.0)
    add_clip(sfx_nav, 54.6)
    # Turn 2: Zhou Yan sends "7391" in Echo -> timer -> glass_7391 arrives -> opens -> drags glass_7391 -> Claude!
    add_clip(make_organic_typing(sfx_key, sfx_typing_loop, 1.9, seed=23), 71.5)
    add_clip(sfx_nav, 73.6)
    add_clip(sfx_pop, 75.2, gain=0.8)
    add_clip(sfx_pop, 78.2, gain=0.85)
    add_clip(sfx_click, 79.4)
    add_clip(sfx_click, 85.0)  # close photo
    add_clip(sfx_click, 86.2)  # grab & drag glass_7391 to Claude
    add_clip(make_organic_typing(sfx_key, sfx_typing_loop, 2.1, seed=24), 88.2)
    add_clip(sfx_nav, 90.5)

    # ===== S3 (108..152s) =====
    add_clip(make_organic_typing(sfx_key, sfx_typing_loop, 1.6, seed=31), 108.6)
    add_clip(sfx_nav, 110.3)
    add_clip(sfx_pop, 111.5, gain=0.85)
    add_clip(make_organic_typing(sfx_key, sfx_typing_loop, 1.8, seed=32), 113.0)
    add_clip(sfx_nav, 115.0)
    add_clip(make_organic_typing(sfx_key, sfx_typing_loop, 1.2, seed=33), 120.2)
    add_clip(sfx_nav, 121.6)
    add_clip(make_acoustic_fluorescent_2305(sfx_click, sfx_pop), 125.0)
    add_clip(sfx_pop, 137.4, gain=0.8)
    add_clip(sfx_pop, 139.0, gain=0.8)
    add_clip(make_paper_rustle_piano(), 141.6)

    # ===== S4 (152..206s) =====
    add_clip(sfx_pop, 152.8, gain=0.85)
    add_clip(make_organic_typing(sfx_key, sfx_typing_loop, 1.6, seed=41), 156.2)
    add_clip(sfx_nav, 158.0)
    add_clip(sfx_impact, 160.5, gain=0.9)  # Death bulletin shock!
    add_clip(make_organic_typing(sfx_key, sfx_typing_loop, 2.0, seed=42), 169.5)
    add_clip(sfx_nav, 171.7)
    add_clip(sfx_pop, 174.0, gain=0.85)
    add_clip(sfx_glitch, 177.2)  # Worldline Diff #1 reload
    add_clip(sfx_pop, 181.0, gain=0.75)
    add_clip(sfx_offline, 183.2)  # Subtle Win11 disconnect cue
    add_clip(make_organic_typing(sfx_key, sfx_typing_loop, 2.2, seed=43), 184.4)
    add_clip(sfx_nav, 186.8)
    add_clip(sfx_impact, 198.6, gain=0.85)

    mute_windows = [
        (35.8, 45.8),
        (79.0, 84.8),
        (160.3, 168.8),
        (198.4, 206.0),
    ]
    bgm = build_nocturnal_score(total_dur, timeline, mute_windows)
    master = bgm * 0.72 + sfx_mix * 0.92

    raw_wav = AUDIO_DIR / "ep01_v3_raw.wav"
    final_wav = AUDIO_DIR / "ep01_v3_master.wav"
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
    (AUDIO_DIR / "ep01_v3_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Ep1 v3 REAL-SFX ZERO-TTS master ready: {final_wav} | {total_dur}s")


if __name__ == "__main__":
    main()
