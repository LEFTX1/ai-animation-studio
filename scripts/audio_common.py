import asyncio
import json
import math
import re
import subprocess
from pathlib import Path

import edge_tts
import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(r"e:\temp\echo-1095")
AUDIO_DIR = ROOT / "assets" / "audio"
RAW_DIR = AUDIO_DIR / "raw_tts"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
RAW_DIR.mkdir(parents=True, exist_ok=True)

SR = 48000


async def synth_lines(vo_lines: list[dict], subdir: str = "") -> None:
    out_dir = RAW_DIR / subdir if subdir else RAW_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    for item in vo_lines:
        mp3_path = out_dir / f"{item['id']}.mp3"
        wav_path = out_dir / f"{item['id']}.wav"
        if wav_path.exists() and wav_path.stat().st_size > 1000:
            continue
        comm = edge_tts.Communicate(
            item["text"],
            item["voice"],
            rate=item["rate"],
            pitch=item["pitch"],
        )
        await comm.save(str(mp3_path))
        cmd = [
            "ffmpeg", "-y", "-i", str(mp3_path),
            "-ar", str(SR), "-ac", "1", "-c:a", "pcm_f32le",
            str(wav_path),
        ]
        subprocess.run(cmd, check=True, capture_output=True)


def trim_silence(arr: np.ndarray, thresh: float = 0.008) -> np.ndarray:
    idx = np.where(np.abs(arr) > thresh)[0]
    if len(idx) == 0:
        return arr
    pad = int(0.06 * SR)
    s = max(0, idx[0] - pad)
    e = min(len(arr), idx[-1] + pad)
    return arr[s:e]


def apply_phone_fx(mono: np.ndarray, seed: int = 2023) -> np.ndarray:
    sos = signal.butter(4, [320, 3400], btype="bandpass", fs=SR, output="sos")
    filtered = signal.sosfilt(sos, mono)
    filtered = np.tanh(filtered * 1.6) * 0.72
    rng = np.random.default_rng(seed)
    hiss = rng.normal(0, 0.008, len(filtered)).astype(np.float32)
    return (filtered + hiss).astype(np.float32)


def load_vo_clips(vo_lines: list[dict], subdir: str = "") -> dict[str, np.ndarray]:
    out_dir = RAW_DIR / subdir if subdir else RAW_DIR
    clips = {}
    for item in vo_lines:
        data, _ = sf.read(out_dir / f"{item['id']}.wav", dtype="float32")
        data = trim_silence(data)
        if item.get("phone_fx"):
            data = apply_phone_fx(data)
        peak = float(np.max(np.abs(data)) or 1.0)
        data = (data * (0.78 / peak)).astype(np.float32)
        clips[item["id"]] = data
        print(f"  {item['id']}: {len(data)/SR:.2f}s | {item['text'][:20]}...")
    return clips


def split_subtitle_chunks(text: str, start: float, end: float) -> list[dict]:
    parts = [p.strip() for p in re.split(r"(?<=[。！？，；：——])", text) if p.strip()]
    merged = []
    buf = ""
    for p in parts:
        if len(buf) + len(p) <= 22:
            buf += p
        else:
            if buf:
                merged.append(buf.rstrip("，。；"))
            buf = p
    if buf:
        merged.append(buf.rstrip("，。；"))
    if not merged:
        merged = [text]
    total_chars = sum(max(1, len(m)) for m in merged)
    dur = end - start
    cur = start
    out = []
    for i, m in enumerate(merged):
        frac = max(1, len(m)) / total_chars
        seg_dur = dur * frac if i < len(merged) - 1 else (end - cur)
        out.append({"start": round(cur, 3), "end": round(cur + seg_dur, 3), "text": m})
        cur += seg_dur
    return out


# ---- Procedural Foley & SFX Library ----
def make_mouse_click() -> np.ndarray:
    dur = 0.06
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    rng = np.random.default_rng(11)
    click1 = np.exp(-t * 180) * np.sin(2 * np.pi * 1850 * t) * 0.45
    click2 = np.exp(-np.maximum(0, t - 0.012) * 240) * (t >= 0.012) * np.sin(2 * np.pi * 2400 * t) * 0.25
    thump = np.exp(-t * 110) * np.sin(2 * np.pi * 220 * t) * 0.25
    noise = rng.normal(0, 0.05, n) * np.exp(-t * 200)
    sig = click1 + click2 + thump + noise
    return np.column_stack([sig, sig]).astype(np.float32) * 0.55


def make_key_burst(n_keys: int = 12, cps: float = 11.0, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    total_dur = n_keys / cps + 0.12
    buf = np.zeros((int(SR * total_dur), 2), dtype=np.float32)
    for k in range(n_keys):
        jitter = rng.uniform(-0.012, 0.015)
        pos = max(0, int((k / cps + jitter) * SR))
        kd = int(0.055 * SR)
        t = np.linspace(0, 0.055, kd, False)
        f0 = rng.uniform(320, 520)
        f1 = rng.uniform(1900, 2900)
        amp = rng.uniform(0.16, 0.28)
        hit = (
            np.exp(-t * 150) * np.sin(2 * np.pi * f0 * t) * 0.6
            + np.exp(-t * 220) * np.sin(2 * np.pi * f1 * t) * 0.35
            + np.exp(-t * 260) * rng.normal(0, 0.25, kd)
        ) * amp
        pan = rng.uniform(0.42, 0.58)
        end = min(len(buf), pos + kd)
        seg = hit[: end - pos]
        buf[pos:end, 0] += seg * (1 - pan + 0.3)
        buf[pos:end, 1] += seg * (pan + 0.3)
    return buf


def make_echo_ding() -> np.ndarray:
    dur = 0.55
    t = np.linspace(0, dur, int(SR * dur), False)
    tone1 = np.sin(2 * np.pi * 880 * t) * np.exp(-t * 8.5) * 0.28
    tone2 = np.sin(2 * np.pi * 1318.5 * np.maximum(0, t - 0.07)) * (t >= 0.07) * np.exp(-np.maximum(0, t - 0.07) * 7.5) * 0.26
    sig = tone1 + tone2
    return np.column_stack([sig * 0.9, sig]).astype(np.float32)


def make_claude_ping() -> np.ndarray:
    dur = 0.70
    t = np.linspace(0, dur, int(SR * dur), False)
    sig = (
        np.sin(2 * np.pi * 523.25 * t) * np.exp(-t * 6.0) * 0.22
        + np.sin(2 * np.pi * 783.99 * t) * np.exp(-t * 7.5) * 0.14
        + np.sin(2 * np.pi * 1046.5 * np.maximum(0, t - 0.05)) * (t >= 0.05) * np.exp(-np.maximum(0, t - 0.05) * 8.0) * 0.12
    )
    return np.column_stack([sig, sig * 0.92]).astype(np.float32)


def make_light_flicker() -> np.ndarray:
    dur = 1.4
    buf = np.zeros((int(SR * dur), 2), dtype=np.float32)
    for offset in [0.05, 0.36, 0.68]:
        pos = int(offset * SR)
        kd = int(0.09 * SR)
        t = np.linspace(0, 0.09, kd, False)
        buzz = np.exp(-t * 45) * (np.sin(2 * np.pi * 120 * t) * 0.3 + np.sin(2 * np.pi * 2400 * t) * 0.25)
        buf[pos : pos + kd, 0] += buzz
        buf[pos : pos + kd, 1] += buzz
    return buf * 0.8


def make_sub_hit() -> np.ndarray:
    dur = 1.8
    t = np.linspace(0, dur, int(SR * dur), False)
    freq = 92 * np.exp(-t * 2.2) + 34
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * np.exp(-t * 2.4) * 0.65
    tail = np.sin(2 * np.pi * 58 * t) * np.exp(-t * 1.4) * 0.25
    sig = np.tanh((sub + tail) * 1.3) * 0.7
    return np.column_stack([sig, sig]).astype(np.float32)


def make_glitch_rip() -> np.ndarray:
    dur = 0.65
    n = int(SR * dur)
    rng = np.random.default_rng(999)
    t = np.linspace(0, dur, n, False)
    noise = rng.normal(0, 0.45, n)
    gate = ((np.sin(2 * np.pi * 28 * t) > 0) | (np.sin(2 * np.pi * 43 * t) > 0.3)).astype(np.float32)
    sweep = np.sin(2 * np.pi * (1600 - 1300 * t / dur) * t) * 0.28
    env = np.exp(-t * 3.5)
    l = (noise * gate * 0.55 + sweep) * env
    r = (np.roll(noise, 130) * gate * 0.55 - sweep * 0.8) * env
    return np.column_stack([l, r]).astype(np.float32) * 0.75


def make_tick() -> np.ndarray:
    dur = 0.04
    t = np.linspace(0, dur, int(SR * dur), False)
    sig = np.sin(2 * np.pi * 1100 * t) * np.exp(-t * 140) * 0.22
    return np.column_stack([sig, sig]).astype(np.float32)


def make_sd_drop() -> np.ndarray:
    # Subtle razor slit rustle followed by sharp plastic-on-keycap click + mini bounce
    dur = 0.75
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    rng = np.random.default_rng(313)
    slit = np.exp(-t * 12) * (t < 0.28) * rng.normal(0, 0.14, n)
    # Clack 1 at 0.36s, smaller bounce at 0.45s
    t1 = np.maximum(0, t - 0.36)
    clack1 = (t >= 0.36) * np.exp(-t1 * 140) * (np.sin(2 * np.pi * 1950 * t1) * 0.55 + np.sin(2 * np.pi * 4200 * t1) * 0.3)
    t2 = np.maximum(0, t - 0.45)
    clack2 = (t >= 0.45) * np.exp(-t2 * 180) * (np.sin(2 * np.pi * 2300 * t2) * 0.28)
    sig = slit + clack1 + clack2
    return np.column_stack([sig * 0.92, sig]).astype(np.float32) * 0.78


def make_error_buzz() -> np.ndarray:
    dur = 0.52
    t = np.linspace(0, dur, int(SR * dur), False)
    # Dissonant minor-second cold system hardware buzz
    tone = (
        np.sin(2 * np.pi * 246.94 * t) * 0.35
        + np.sin(2 * np.pi * 261.63 * t) * 0.35
        + np.sin(2 * np.pi * 493.88 * t) * 0.18
    )
    env = np.exp(-t * 5.2) * (1 - np.exp(-t * 180))
    sig = np.tanh(tone * 1.4) * env * 0.65
    return np.column_stack([sig, sig]).astype(np.float32)


def make_claude_alert() -> np.ndarray:
    # Urgent double chime (C5 -> G5 crisp crystal warning)
    dur = 0.55
    t = np.linspace(0, dur, int(SR * dur), False)
    p1 = (t < 0.20) * np.sin(2 * np.pi * 659.25 * t) * np.exp(-t * 11) * 0.34
    t2 = np.maximum(0, t - 0.14)
    p2 = (t >= 0.14) * np.sin(2 * np.pi * 987.77 * t2) * np.exp(-t2 * 8.5) * 0.40
    sig = p1 + p2
    return np.column_stack([sig * 0.94, sig]).astype(np.float32)


def make_tinnitus_swell() -> np.ndarray:
    # Subtle restrained high-frequency tension ring fading down cleanly (never harsh)
    dur = 2.6
    t = np.linspace(0, dur, int(SR * dur), False)
    env = np.sin(np.pi * t / dur) ** 1.4 * np.exp(-t * 0.55)
    sig = (np.sin(2 * np.pi * 2850 * t) * 0.12 + np.sin(2 * np.pi * 1425 * t) * 0.08 + np.sin(2 * np.pi * 58 * t) * 0.32) * env
    return np.column_stack([sig, sig]).astype(np.float32) * 0.75


def make_pulse_lock() -> np.ndarray:
    dur = 0.32
    t = np.linspace(0, dur, int(SR * dur), False)
    sig = (np.sin(2 * np.pi * 1174.66 * t) * 0.25 + np.sin(2 * np.pi * 1760.0 * t) * 0.14) * np.exp(-t * 14.0)
    return np.column_stack([sig, sig * 0.9]).astype(np.float32)


def make_tx_fail() -> np.ndarray:
    dur = 0.36
    t = np.linspace(0, dur, int(SR * dur), False)
    b1 = (t < 0.12) * np.sin(2 * np.pi * 196.0 * t) * np.exp(-t * 16) * 0.38
    t2 = np.maximum(0, t - 0.14)
    b2 = (t >= 0.14) * np.sin(2 * np.pi * 164.81 * t2) * np.exp(-t2 * 14) * 0.42
    sig = b1 + b2
    return np.column_stack([sig, sig]).astype(np.float32)


def make_tx_sent() -> np.ndarray:
    dur = 0.62
    t = np.linspace(0, dur, int(SR * dur), False)
    t1 = np.maximum(0, t - 0.08)
    s1 = np.sin(2 * np.pi * 659.25 * t) * np.exp(-t * 10) * 0.24
    s2 = (t >= 0.08) * np.sin(2 * np.pi * 987.77 * t1) * np.exp(-t1 * 8) * 0.28
    s3 = (t >= 0.16) * np.sin(2 * np.pi * 1318.51 * np.maximum(0, t - 0.16)) * np.exp(-np.maximum(0, t - 0.16) * 6.5) * 0.26
    sig = s1 + s2 + s3
    return np.column_stack([sig * 0.95, sig]).astype(np.float32)


def make_warm_chord() -> np.ndarray:
    dur = 3.8
    t = np.linspace(0, dur, int(SR * dur), False)
    env = (1 - np.exp(-t * 2.2)) * np.exp(-t * 0.42)
    # F major 9 luminous pad/piano bloom (F3, A3, C4, E4, G4)
    freqs = [174.61, 220.0, 261.63, 329.63, 392.0]
    l = np.zeros_like(t)
    r = np.zeros_like(t)
    for idx, f in enumerate(freqs):
        l += np.sin(2 * np.pi * f * t + idx * 0.2) * (0.20 / (1 + 0.25 * idx))
        r += np.sin(2 * np.pi * (f * 1.0015) * t + idx * 0.4) * (0.20 / (1 + 0.25 * idx))
    return np.column_stack([l * env, r * env]).astype(np.float32) * 0.55


def make_purple_handshake() -> np.ndarray:
    dur = 2.4
    t = np.linspace(0, dur, int(SR * dur), False)
    env = (1 - np.exp(-t * 3.5)) * np.exp(-t * 0.65)
    # Eerie futuristic crystal shimmer + deep sub fifth
    l = (
        np.sin(2 * np.pi * 65.41 * t) * 0.40
        + np.sin(2 * np.pi * 493.88 * t) * 0.15
        + np.sin(2 * np.pi * 1479.98 * t) * 0.08 * np.exp(-t * 1.5)
    ) * env
    r = (
        np.sin(2 * np.pi * 65.41 * t + 0.3) * 0.40
        + np.sin(2 * np.pi * 495.5 * t) * 0.15
        + np.sin(2 * np.pi * 1484.0 * t) * 0.08 * np.exp(-t * 1.5)
    ) * env
    return np.column_stack([l, r]).astype(np.float32) * 0.65


SFX_FACTORIES = {
    "mouse_click": make_mouse_click,
    "key_burst_10": lambda: make_key_burst(10, 11.5, seed=10),
    "key_burst_14": lambda: make_key_burst(14, 12.0, seed=14),
    "key_burst_16": lambda: make_key_burst(16, 12.5, seed=16),
    "echo_ding": make_echo_ding,
    "claude_ping": make_claude_ping,
    "light_flicker": make_light_flicker,
    "sub_hit": make_sub_hit,
    "glitch_rip": make_glitch_rip,
    "tick": make_tick,
    "sd_drop": make_sd_drop,
    "error_buzz": make_error_buzz,
    "claude_alert": make_claude_alert,
    "tinnitus_swell": make_tinnitus_swell,
    "pulse_lock": make_pulse_lock,
    "tx_fail": make_tx_fail,
    "tx_sent": make_tx_sent,
    "warm_chord": make_warm_chord,
    "purple_handshake": make_purple_handshake,
}


def build_bgm_mood(
    total_dur: float,
    scene_bounds: dict,
    mute_windows: list[tuple[float, float]],
    mood: str = "tense_investigation",
) -> np.ndarray:
    n = int(math.ceil(total_dur * SR))
    t = np.linspace(0, total_dur, n, False)
    bgm = np.zeros((n, 2), dtype=np.float32)

    s3_start = scene_bounds.get("s03", {}).get("start", total_dur * 0.5)
    s4_start = scene_bounds.get("s04", {}).get("start", total_dur * 0.75)

    if mood == "tense_investigation":
        # Ep2: D minor drone + pulse piano progression every 1.6s from S2 onward
        drone_l = 0.15 * np.sin(2 * np.pi * 73.42 * t) + 0.09 * np.sin(2 * np.pi * 110.0 * t + 0.4) + 0.05 * np.sin(2 * np.pi * 174.61 * t)
        drone_r = 0.15 * np.sin(2 * np.pi * 73.42 * t + 0.15) + 0.09 * np.sin(2 * np.pi * 110.0 * t + 0.9) + 0.05 * np.sin(2 * np.pi * 164.81 * t)
        lfo = 0.55 + 0.45 * np.sin(2 * np.pi * 0.11 * t)
        bgm[:, 0] = drone_l * lfo * 0.36
        bgm[:, 1] = drone_r * lfo * 0.36
        notes = [293.66, 329.63, 349.23, 440.0, 392.0, 349.23, 329.63, 261.63]
        cur = scene_bounds["s02"]["start"] + 0.6
        step = 1.6
    elif mood == "fragile_piano_minor":
        # Ep3: Delicate tragic minor felt-piano arpeggios + soft sub warmth
        drone_l = 0.12 * np.sin(2 * np.pi * 65.41 * t) + 0.08 * np.sin(2 * np.pi * 98.0 * t)
        drone_r = 0.12 * np.sin(2 * np.pi * 65.41 * t + 0.2) + 0.08 * np.sin(2 * np.pi * 98.0 * t + 0.5)
        lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t)
        bgm[:, 0] = drone_l * lfo * 0.32
        bgm[:, 1] = drone_r * lfo * 0.32
        notes = [261.63, 311.13, 392.0, 466.16, 233.08, 293.66, 349.23, 392.0]
        cur = 1.2
        step = 1.45
    else:
        # Ep4 ("urgent_to_luminous_to_scifi"): urgent minor pulse in S1-S2 -> warm F major in S3 -> eerie sci-fi in S4
        drone_l = 0.14 * np.sin(2 * np.pi * 73.42 * t) + 0.08 * np.sin(2 * np.pi * 110.0 * t)
        drone_r = 0.14 * np.sin(2 * np.pi * 73.42 * t + 0.18) + 0.08 * np.sin(2 * np.pi * 110.0 * t + 0.6)
        lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.14 * t)
        bgm[:, 0] = drone_l * lfo * 0.34
        bgm[:, 1] = drone_r * lfo * 0.34
        notes = [293.66, 349.23, 440.0, 523.25, 440.0, 349.23]
        warm_notes = [349.23, 440.0, 523.25, 659.25, 587.33, 523.25, 440.0, 392.0]
        cur = 0.8
        idx = 0
        while cur < s4_start - 1.5:
            active_notes = warm_notes if cur >= s3_start else notes
            f = active_notes[idx % len(active_notes)]
            idx += 1
            pos = int(cur * SR)
            nd = int(2.2 * SR)
            nt = np.linspace(0, 2.2, min(nd, n - pos), False)
            if len(nt) > 10:
                amp = 0.17 if cur >= s3_start else 0.13
                note_sig = (np.sin(2 * np.pi * f * nt) * 0.7 + np.sin(2 * np.pi * f * 2 * nt) * 0.18) * np.exp(-nt * 1.9) * (1 - np.exp(-nt * 120)) * amp
                pan = 0.38 if idx % 2 == 0 else 0.62
                bgm[pos : pos + len(nt), 0] += note_sig * (1 - pan + 0.3)
                bgm[pos : pos + len(nt), 1] += note_sig * (pan + 0.3)
            cur += 1.55 if cur >= s3_start else 1.25
        # Subtle high crystalline sci-fi fifth pad in S4
        i4 = max(0, int(s4_start * SR))
        t4 = np.linspace(0, (n - i4) / SR, n - i4, False)
        scifi = (np.sin(2 * np.pi * 293.66 * t4) * 0.04 + np.sin(2 * np.pi * 440.0 * t4) * 0.03) * (1 - np.exp(-t4 * 1.5))
        bgm[i4:, 0] += scifi
        bgm[i4:, 1] += scifi
        cur = total_dur + 10  # skip default loop below

    idx = 0
    while cur < total_dur - 3.5:
        f = notes[idx % len(notes)]
        idx += 1
        pos = int(cur * SR)
        nd = int(2.2 * SR)
        nt = np.linspace(0, 2.2, min(nd, n - pos), False)
        if len(nt) > 10:
            note_sig = (
                np.sin(2 * np.pi * f * nt) * 0.72
                + np.sin(2 * np.pi * f * 2 * nt) * 0.18
            ) * np.exp(-nt * 2.1) * (1 - np.exp(-nt * 120)) * 0.14
            pan = 0.36 if idx % 2 == 0 else 0.64
            bgm[pos : pos + len(nt), 0] += note_sig * (1 - pan + 0.3)
            bgm[pos : pos + len(nt), 1] += note_sig * (pan + 0.3)
        cur += step

    fade_in = min(n, int(2.0 * SR))
    fade_out = min(n, int(2.5 * SR))
    bgm[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    bgm[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]

    gain = np.ones(n, dtype=np.float32)
    for ws, we in mute_windows:
        i0 = max(0, int(ws * SR))
        i1 = min(n, int(we * SR))
        ramp = int(0.25 * SR)
        if i1 > i0:
            gain[i0:i1] = 0.08
            if i0 - ramp > 0:
                gain[i0 - ramp : i0] = np.linspace(1.0, 0.08, ramp)
            if i1 + ramp < n:
                gain[i1 : i1 + ramp] = np.linspace(0.08, 1.0, ramp)
    bgm *= gain[:, None]
    return bgm


def place(mix: np.ndarray, clip: np.ndarray, t_sec: float, gain: float = 1.0) -> None:
    pos = int(round(t_sec * SR))
    if pos < 0 or pos >= len(mix):
        return
    end = min(len(mix), pos + len(clip))
    mix[pos:end] += clip[: end - pos] * gain


def finalize_master(
    ep_tag: str,
    total_dur: float,
    events: list[dict],
    clips: dict[str, np.ndarray],
    sfx_cues: list[tuple[str, float]],
    timeline: dict,
    subtitles: list[dict],
    mute_windows: list[tuple[float, float]],
    mood: str,
) -> None:
    total_samples = int(math.ceil(total_dur * SR))
    speech_mix = np.zeros((total_samples, 2), dtype=np.float32)
    for ev in events:
        mono = clips[ev["id"]]
        stereo = np.column_stack([mono, mono])
        place(speech_mix, stereo, ev["start"], gain=0.95)

    speech_env = np.abs(speech_mix[:, 0])
    win = int(0.35 * SR)
    kernel = np.ones(win, dtype=np.float32) / win
    smooth_env = np.convolve(speech_env, kernel, mode="same")
    duck = np.clip(1.0 - smooth_env * 9.0, 0.24, 1.0)

    bgm = build_bgm_mood(total_dur, timeline, mute_windows, mood=mood)
    bgm *= duck[:, None]

    sfx_bank = {k: fn() for k, fn in SFX_FACTORIES.items()}
    sfx_mix = np.zeros((total_samples, 2), dtype=np.float32)
    for kind, ts in sfx_cues:
        place(sfx_mix, sfx_bank[kind], ts, gain=0.68)

    master = speech_mix * 1.0 + bgm * 0.55 + sfx_mix * 0.80
    raw_wav = AUDIO_DIR / f"{ep_tag}_raw.wav"
    final_wav = AUDIO_DIR / f"{ep_tag}_master.wav"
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

    manifest = {
        "total_duration": total_dur,
        "scenes": timeline,
        "speech_events": [
            {"id": e["id"], "start": round(e["start"], 3), "end": round(e["end"], 3)}
            for e in events
        ],
    }
    (AUDIO_DIR / f"{ep_tag}_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (AUDIO_DIR / f"{ep_tag}_subtitles.json").write_text(
        json.dumps(subtitles, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Master audio ready: {final_wav} | total_duration={total_dur:.2f}s | {len(subtitles)} subtitles")
