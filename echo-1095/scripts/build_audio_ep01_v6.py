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
SFX_HF = Path(
    r"C:\Users\Administrator\AppData\Local\npm-cache\_npx\702923228c2ce1e6\node_modules\hyperframes\dist\skills\media-use\audio\assets\sfx"
)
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
        amp = float(rng.uniform(0.32, 0.56))
        pos = int(cur * SR)
        end = min(n, pos + len(single))
        buf[pos:end] += single[: end - pos] * amp
        cur += float(rng.uniform(0.072, 0.125))
        if rng.random() < 0.12:
            cur += float(rng.uniform(0.045, 0.095))
    return buf


def make_fluorescent_2305(click_soft: np.ndarray, pop_sfx: np.ndarray) -> np.ndarray:
    dur = 1.6
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    buf = np.zeros((n, 2), dtype=np.float32)
    relay = click_soft[: min(len(click_soft), int(0.045 * SR))].copy()
    for off in [0.02, 0.28, 0.54]:
        place(buf, relay, off, gain=0.45)
    hum = (t >= 0.56) * (1 - np.exp(-np.maximum(0, t - 0.56) * 7)) * np.exp(-np.maximum(0, t - 0.56) * 2.1) * (
        np.sin(2 * np.pi * 100 * t) * 0.032
    )
    buf[:, 0] += hum
    buf[:, 1] += hum
    place(buf, pop_sfx, 0.58, gain=0.35)
    return buf


def make_ink_pen_and_warm_tail() -> np.ndarray:
    # Organic paper/fountain-pen stroke grain + heavily warm-filtered felt low note (NO bright cheap sine!)
    dur = 3.2
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    rng = np.random.default_rng(88)
    raw_noise = rng.normal(0, 1.0, n).astype(np.float32)
    sos_bp = signal.butter(3, [1400, 3400], btype="bandpass", fs=SR, output="sos")
    stroke_tex = signal.sosfilt(sos_bp, raw_noise)
    stroke_env = np.zeros(n, dtype=np.float32)
    for st in [0.12, 0.42, 0.78, 1.15, 1.52]:
        dt = np.maximum(0, t - st)
        stroke_env += ((t >= st) & (t < st + 0.24)) * np.sin(np.pi * np.minimum(0.24, dt) / 0.24) * 0.014
    pen_sig = stroke_tex * stroke_env

    # Warm damped felt notes (D3 + A3) passed through 680Hz lowpass so zero cheap synth edge
    note_env = (1 - np.exp(-np.maximum(0, t - 0.15) * 14)) * np.exp(-np.maximum(0, t - 0.15) * 0.85) * (t >= 0.15)
    felt = (np.sin(2 * np.pi * 146.83 * t) * 0.045 + np.sin(2 * np.pi * 220.0 * t) * 0.025) * note_env
    sos_lp = signal.butter(3, 680, btype="lowpass", fs=SR, output="sos")
    felt = signal.sosfilt(sos_lp, felt)
    l = felt + pen_sig * 0.85
    r = felt * 0.96 + np.roll(pen_sig, 90) * 0.85
    return np.column_stack([l, r]).astype(np.float32)


def make_felt_thump() -> np.ndarray:
    # Deep warm organic felt drum / contrabass low thump (replaces cheap impact-bass-1)
    dur = 2.1
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    pitch = 62.0 * np.exp(-t * 4.5) + 41.0
    phase = 2 * np.pi * np.cumsum(pitch) / SR
    env = (1 - np.exp(-t * 48)) * np.exp(-t * 1.9)
    sig = (np.sin(phase) * 0.14 + np.sin(2 * np.pi * 82.0 * t) * 0.045) * env
    sos = signal.butter(3, 240, btype="lowpass", fs=SR, output="sos")
    sig = signal.sosfilt(sos, sig)
    return np.column_stack([sig, sig]).astype(np.float32)


def make_soft_day_chime() -> np.ndarray:
    # Muted warm time-card breath + soft low-passed chime (zero cheap synth ring)
    dur = 1.9
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    env = (1 - np.exp(-t * 6.5)) * np.exp(-t * 1.45)
    sig = (np.sin(2 * np.pi * 196.0 * t) * 0.036 + np.sin(2 * np.pi * 293.66 * t) * 0.022) * env
    sos = signal.butter(3, 560, btype="lowpass", fs=SR, output="sos")
    sig = signal.sosfilt(sos, sig)
    return np.column_stack([sig, sig * 0.94]).astype(np.float32)


def make_subtle_archive_tick() -> np.ndarray:
    # Ultra-restrained DOM/paper shift tick (replaces cheap glitch-1)
    dur = 0.24
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    rng = np.random.default_rng(402)
    tex = rng.normal(0, 1.0, n).astype(np.float32)
    sos = signal.butter(3, [350, 1500], btype="bandpass", fs=SR, output="sos")
    tex = signal.sosfilt(sos, tex)
    env = np.exp(-t * 24) * 0.035
    sig = tex * env + np.sin(2 * np.pi * 88 * t) * np.exp(-t * 20) * 0.055
    return np.column_stack([sig, sig * 0.92]).astype(np.float32)


def make_muted_disconnect(click_soft: np.ndarray) -> np.ndarray:
    # Subtle cold relay disconnect double-click + quiet sub drop (replaces cheap Windows Critical Stop)
    dur = 0.75
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    buf = np.zeros((n, 2), dtype=np.float32)
    sos = signal.butter(3, 950, btype="lowpass", fs=SR, output="sos")
    warm = click_soft[: min(len(click_soft), int(0.05 * SR))].copy()
    warm[:, 0] = signal.sosfilt(sos, warm[:, 0])
    warm[:, 1] = signal.sosfilt(sos, warm[:, 1])
    place(buf, warm, 0.02, gain=0.75)
    place(buf, warm, 0.14, gain=0.48)
    drop = np.sin(2 * np.pi * (95 * np.exp(-t * 6) + 48) * t) * np.exp(-t * 8.0) * 0.055
    buf[:, 0] += drop
    buf[:, 1] += drop
    return buf


def build_clean_underscore(total_dur: float, swell_windows: list[tuple[float, float, float]]) -> np.ndarray:
    # Clean warm low-string felt drone strictly inside targeted revelation windows (3-pole 420Hz LPF = zero buzz/static)
    n = int(math.ceil(total_dur * SR))
    t = np.linspace(0, total_dur, n, False)
    drone_l = 0.022 * np.sin(2 * np.pi * 73.42 * t) + 0.012 * np.sin(2 * np.pi * 110.0 * t)
    drone_r = 0.022 * np.sin(2 * np.pi * 73.42 * t + 0.22) + 0.012 * np.sin(2 * np.pi * 110.0 * t + 0.45)
    lfo = 0.74 + 0.26 * np.sin(2 * np.pi * 0.08 * t)
    pad = np.column_stack([drone_l * lfo, drone_r * lfo]).astype(np.float32)
    sos = signal.butter(3, 420, btype="lowpass", fs=SR, output="sos")
    pad[:, 0] = signal.sosfilt(sos, pad[:, 0])
    pad[:, 1] = signal.sosfilt(sos, pad[:, 1])

    gate = np.zeros(n, dtype=np.float32)
    ramp = int(1.2 * SR)
    for ws, we, level in swell_windows:
        i0 = max(0, int(ws * SR))
        i1 = min(n, int(we * SR))
        if i1 - i0 > 2 * ramp:
            seg = np.full(i1 - i0, level, dtype=np.float32)
            seg[:ramp] = np.linspace(0.0, level, ramp)
            seg[-ramp:] = np.linspace(level, 0.0, ramp)
            gate[i0:i1] = np.maximum(gate[i0:i1], seg)
    pad *= gate[:, None]
    return pad


def main() -> None:
    ev_data = json.loads((AUDIO_DIR / "ep01_v6_events.json").read_text(encoding="utf-8"))
    total_dur = float(ev_data["total_duration"])
    scenes = ev_data["scenes"]

    sfx_click = load_sfx(SFX_HF / "click-soft.mp3", gain=0.14, lowpass_hz=5000)
    sfx_nav = load_sfx(SFX_WIN / "Windows Navigation Start.wav", gain=0.13, lowpass_hz=4500)
    sfx_key = load_sfx(SFX_HF / "key-press.mp3", gain=0.15, lowpass_hz=4800)
    sfx_usb_done = load_sfx(SFX_WIN / "Windows Hardware Insert.wav", gain=0.16, lowpass_hz=4600)
    sfx_pop = load_sfx(SFX_HF / "pop.mp3", gain=0.16, lowpass_hz=3800)

    sfx_ink = make_ink_pen_and_warm_tail()
    sfx_thump = make_felt_thump()
    sfx_day = make_soft_day_chime()
    sfx_tick = make_subtle_archive_tick()
    sfx_off = make_muted_disconnect(sfx_click)

    total_samples = int(math.ceil(total_dur * SR))
    sfx_mix = np.zeros((total_samples, 2), dtype=np.float32)

    def add_clip(clip: np.ndarray, t_sec: float, gain: float = 1.0):
        place(sfx_mix, clip, t_sec, gain=gain)

    # Automatic frame-accurate placement for every TYPING span + key narrative cues per scene
    for idx_s, key in enumerate(["s01", "s02", "s03", "s04", "s05"]):
        sc = scenes[key]
        s0 = float(sc["start"])
        evs = sc["events"]

        # 1. Typing Foley & Send clicks
        typ_seed = (idx_s + 1) * 10
        for t_idx, ev in enumerate(evs):
            if ev["kind"] == "TYPING":
                add_clip(make_organic_typing(sfx_key, ev["dur"], seed=typ_seed + t_idx), s0 + ev["start"])
                add_clip(sfx_nav, s0 + ev["end"] + 0.35)

        # 2. Message pop arrivals & custom scene beats
        for ev in evs:
            if ev["kind"] != "TWEEN":
                continue
            tgt = ev.get("target", "")
            at = s0 + ev["start"]
            if "usb-fill" in tgt:
                add_clip(sfx_usb_done, at + 1.4)
            elif "echo-tile" in tgt or "cam-icon" in tgt or "pv-close" in tgt or "wc-close" in tgt:
                add_clip(sfx_click, at)
            elif any(x in tgt for x in ("-m1", "-m2", "-m3", "-m4")) and "st" not in tgt:
                add_clip(sfx_pop, at + 0.04)
            elif "voice" in tgt:
                add_clip(sfx_pop, at)
            elif "flash" in tgt and ev["dur"] == 0.09:
                add_clip(make_fluorescent_2305(sfx_click, sfx_pop), at - 0.56)
            elif "ink-svg" in tgt:
                add_clip(sfx_ink, at)
            elif "bul" in tgt and "shim" not in tgt:
                add_clip(sfx_thump, at + 0.12)
            elif "bul-shim" in tgt and ev["dur"] == 0.1:
                add_clip(sfx_tick, at + 0.1)
            elif "offline" in tgt:
                add_clip(sfx_off, at)
            elif ("day-card" in tgt or "day19" in tgt or "day20" in tgt) and ev["start"] in (
                min(e["start"] for e in evs if e.get("target") == tgt),
            ):
                add_clip(sfx_day, at + 0.15)

    # Tactful -30..-25 dBFS warm underscore strictly on tense/emotional beats
    s1 = scenes["s01"]["start"]
    s2 = scenes["s02"]["start"]
    s3 = scenes["s03"]["start"]
    s4 = scenes["s04"]["start"]
    s5 = scenes["s05"]["start"]

    swell_windows = [
        (s1 + 25.0, s1 + 33.0, 0.85),
        (s2 + 54.5, s2 + 61.5, 1.0),
        (s3 + 60.0, s3 + 66.5, 0.85),
        (s3 + 73.5, s3 + 79.5, 0.8),
        (s4 + 19.8, s4 + 27.0, 1.05),
        (s4 + 63.8, s4 + 69.0, 0.9),
        (s5 + 29.0, total_dur - 0.8, 1.15),
    ]
    pad = build_clean_underscore(total_dur, swell_windows)
    master = pad + sfx_mix

    raw_wav = AUDIO_DIR / "ep01_v6_raw.wav"
    final_wav = AUDIO_DIR / "ep01_v6_master.wav"
    sf.write(raw_wav, master, SR, subtype="PCM_24")

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_wav),
            "-af", "alimiter=limit=0.72:attack=5:release=80:level=false",
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
            str(final_wav),
        ],
        check=True,
        capture_output=True,
    )
    raw_wav.unlink(missing_ok=True)

    manifest = {
        "total_duration": total_dur,
        "scenes": {
            k: {"id": sc["id"], "file": sc["file"], "start": sc["start"], "duration": sc["duration"]}
            for k, sc in scenes.items()
        },
    }
    (AUDIO_DIR / "ep01_v6_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    peak_db = 20 * math.log10(float(np.max(np.abs(master)) or 1e-6))
    rms_db = 20 * math.log10(float(np.sqrt(np.mean(master ** 2)) or 1e-6))
    print(f"Ep1 v6 master ready: {final_wav} | {total_dur}s | peak={peak_db:.1f} dBFS | rms={rms_db:.1f} dBFS")


if __name__ == "__main__":
    main()
