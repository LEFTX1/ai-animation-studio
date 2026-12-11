import json
import math
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

from audio_common import SR, place
from build_audio_ep01_v6 import (
    AUDIO_DIR,
    SFX_HF,
    SFX_WIN,
    load_sfx,
    make_felt_thump,
    make_fluorescent_2305,
    make_ink_pen_and_warm_tail,
    make_muted_disconnect,
    make_organic_typing,
    make_soft_day_chime,
    make_subtle_archive_tick,
)
from build_audio_ep01_v7 import BGM_DIR, env_from_keyframes, load_bgm_stereo, loop_crossfade

VOICE_DIR = AUDIO_DIR / "s2_v7_voice" / "final"

# True 3-Act Emotion-Aligned BGM Architecture (ZERO spooky ep03_symmetry.mp3!)
EP_BGM = {
    "ep02": {
        "act1": "ep03_ephemera.mp3",
        "act2": "bgm_laputa.mp3",
        "act3": "ep01_passage_of_time.mp3",
        "act2_tag": "pop-m5",
        "act3_tag": "bul-icu",
        "act2_drop": 0.4,
        "act3_drop": 0.8,
        "act1_vol": 0.37,
        "act2_vol": 0.40,
        "act3_vol": 0.42,
    },
    "ep03": {
        "act1": "bgm_inochi_no_namae.mp3",
        "act2": "ep01_passage_of_time.mp3",
        "act3": "bgm_laputa.mp3",
        "act2_tag": "bul-warehouse",
        "act3_tag": "alert-legal1",
        "act2_drop": 0.9,
        "act3_drop": 0.35,
        "act1_vol": 0.38,
        "act2_vol": 0.41,
        "act3_vol": 0.42,
    },
    "ep04": {
        "act1": "ep02_crypto.mp3",
        "act2": "ep01_felicity.mp3",
        "act3": "ep03_ephemera.mp3",
        "act2_tag": "bul-closure",
        "act3_tag": "alert-plus1095",
        "act2_drop": 1.4,
        "act3_drop": 0.6,
        "act1_vol": 0.38,
        "act2_vol": 0.43,
        "act3_vol": 0.40,
    },
    # Season 2 v7.0 《三年后的我》: Full-Length Warm Piano & Restrained Cinema Tension (100% Zero Spooky Tracks!)
    "s2_ep01": {
        "act1": "ep02_solace.mp3",             # Late-night 23:11 7z unlock + dossier inspection + equity confirmation bias
        "act2": "ep01_felicity.mp3",           # Next-day campus reunion sequence + WeChat merged-forward relief
        "act3": "ep01_passage_of_time.mp3",    # 16:54 Su Wan chilling question + 17h 30m ghost scroll-back cliffhanger
        "act2_tag": "scene-day2",
        "act3_tag": "bul-ghost17h",
        "act2_drop": 0.9,
        "act3_drop": 0.7,
        "act1_vol": 0.36,
        "act2_vol": 0.39,
        "act3_vol": 0.41,
    },
    "s2_ep02": {
        "act1": "ep02_solace.mp3",             # Rational reconciliation + late-night probe #1 (Zhao drawer ledger)
        "act2": "ep02_crypto.mp3",             # Morning probe #2 (provincial inspection 20m block & Monday scrap cart)
        "act3": "ep03_ephemera.mp3",           # Counterfactual zero-source audit + third-person slip identity chill
        "act2_tag": "scene-day3",
        "act3_tag": "bul-audit",
        "act2_drop": 0.8,
        "act3_drop": 0.9,
        "act1_vol": 0.37,
        "act2_vol": 0.39,
        "act3_vol": 0.41,
    },
    "s2_ep03": {
        "act1": "ep02_crypto.mp3",             # 3-hypothesis matrix + Prof Wang fork checkmate eliminating H2
        "act2": "bgm_yuya_mizuki.mp3",         # Win+L lock screen -> sunlit warm desk drawing 4.5mm blue-black bell
        "act3": "ep01_passage_of_time.mp3",    # 4.8s freeze + 4-loop floor + 0xEC10 DNA reveal -> [VOICE_SYNTHESIS: OFF]
        "act2_tag": "scene-bell",
        "act3_tag": "bul-dna",
        "act2_drop": 0.9,
        "act3_drop": 0.8,
        "act1_vol": 0.38,
        "act2_vol": 0.40,
        "act3_vol": 0.42,
    },
    "s2_ep04": {
        "act1": "ep03_ephemera.mp3",           # Two-era Claude confrontation + 89.5h ICU + #01 lock silence
        "act2": "ep02_crypto.mp3",             # 5-year water-glass dissolution + 380t vs 45t cement gap
        "act3": "bgm_laputa.mp3",              # 3.5h dual-track city pincer + 17:15 twilight OA popup + red-team challenge
        "act2_tag": "bul-dissolve",
        "act3_tag": "scene-pincer",
        "act2_drop": 0.8,
        "act3_drop": 0.8,
        "act1_vol": 0.37,
        "act2_vol": 0.38,
        "act3_vol": 0.41,
    },
    "s2_ep05": {
        "act1": "ep02_crypto.mp3",             # Cold vault capture -> overturned 4-tier cart + 36 vs 252 arithmetic deadlock
        "act2": "bgm_inochi_no_namae.mp3",     # Dark-red iron siltstone + 2024 close-up wipe match (<0.32mm / 10^-12)
        "act3": "ep01_felicity.mp3",           # Dawn reinforcement + final 17KB 19-lives unlock + 2029 sunlit study Page 88
        "act2_tag": "bul-match",
        "act3_tag": "offline",
        "act2_drop": 0.8,
        "act3_drop": 0.7,
        "act1_vol": 0.38,
        "act2_vol": 0.41,
        "act3_vol": 0.43,
    },
}


def align_track(track_path: Path, total_samples: int, start_sec: float, target_rms: float = 0.135) -> np.ndarray:
    """Place a looped stereo track starting cleanly at 0.0s right at `start_sec`."""
    raw = load_bgm_stereo(track_path, target_rms=target_rms)
    i0 = max(0, min(total_samples, int(round(start_sec * SR))))
    need = total_samples - i0
    out = np.zeros((total_samples, 2), dtype=np.float32)
    if need > 0:
        out[i0:] = loop_crossfade(raw, need, xfade_sec=4.5)
    return out


def load_voice_stereo(wav_path: Path, target_rms: float = 0.145) -> np.ndarray:
    """Load synthesized Su Wan voice WAV cleanly to 48kHz stereo with natural cinema headroom."""
    data, sr = sf.read(str(wav_path), dtype="float32")
    if data.ndim > 1:
        mono = np.mean(data, axis=1)
    else:
        mono = data
    if sr != SR:
        n_out = int(round(len(mono) * SR / sr))
        x_old = np.linspace(0.0, 1.0, len(mono), endpoint=False)
        x_new = np.linspace(0.0, 1.0, n_out, endpoint=False)
        mono = np.interp(x_new, x_old, mono).astype(np.float32)
    active = mono[np.abs(mono) > 0.008]
    rms = float(np.sqrt(np.mean(active ** 2)) + 1e-9) if len(active) > 100 else float(np.sqrt(np.mean(mono ** 2)) + 1e-9)
    mono = mono * (target_rms / rms)
    peak = float(np.max(np.abs(mono)) + 1e-9)
    if peak > 0.78:
        mono *= 0.76 / peak
    # Tiny 12ms fade in/out to prevent any digital click
    fade = min(int(0.012 * SR), len(mono) // 4)
    if fade > 0:
        ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)
        mono[:fade] *= ramp
        mono[-fade:] *= ramp[::-1]
    return np.column_stack([mono, mono]).astype(np.float32)


def make_cn_ringback(dur_sec: float = 2.3) -> np.ndarray:
    """Realistic Chinese 450Hz VoLTE ringback tone (1.0s on, 0.75s off, 0.55s second pulse cut by pickup)."""
    n = int(round(dur_sec * SR))
    t = np.arange(n, dtype=np.float32) / SR
    tone = 0.11 * np.sin(2.0 * math.pi * 450.0 * t) + 0.018 * np.sin(2.0 * math.pi * 900.0 * t)
    env = np.zeros(n, dtype=np.float32)
    for a, b in [(0.04, 1.04), (1.76, min(dur_sec - 0.02, 2.26))]:
        i0, i1 = int(a * SR), int(b * SR)
        if i1 > i0:
            seg = np.ones(i1 - i0, dtype=np.float32)
            f = min(int(0.025 * SR), (i1 - i0) // 3)
            if f > 0:
                seg[:f] = np.linspace(0.0, 1.0, f)
                seg[-f:] = np.linspace(1.0, 0.0, f)
            env[i0:i1] = seg
    sig = tone * env
    return np.column_stack([sig, sig]).astype(np.float32)


def make_call_pickup() -> np.ndarray:
    n = int(round(0.16 * SR))
    t = np.arange(n, dtype=np.float32) / SR
    sig = (0.14 * np.sin(2.0 * math.pi * 680.0 * t) * np.exp(-t * 28.0)
           + 0.09 * np.sin(2.0 * math.pi * 1020.0 * np.maximum(0.0, t - 0.04)) * np.exp(-np.maximum(0.0, t - 0.04) * 32.0) * (t >= 0.04))
    return np.column_stack([sig, sig]).astype(np.float32)


def make_notify_chime() -> np.ndarray:
    n = int(round(0.32 * SR))
    t = np.arange(n, dtype=np.float32) / SR
    sig = (0.14 * np.sin(2.0 * math.pi * 880.0 * t) * np.exp(-t * 14.0)
           + 0.13 * np.sin(2.0 * math.pi * 1318.5 * np.maximum(0.0, t - 0.08)) * np.exp(-np.maximum(0.0, t - 0.08) * 12.0) * (t >= 0.08))
    return np.column_stack([sig, sig]).astype(np.float32)


def make_alarm_pulse(dur_sec: float = 9.5) -> np.ndarray:
    """Restrained, crisp rhythmic distant fire-drill pulse underneath 2029 Su Wan's 30s countdown."""
    n = int(round(dur_sec * SR))
    sig = np.zeros(n, dtype=np.float32)
    step = 0.95
    t_cur = 0.0
    while t_cur < dur_sec - 0.25:
        i0 = int(t_cur * SR)
        m = min(int(0.18 * SR), n - i0)
        tt = np.arange(m, dtype=np.float32) / SR
        beep = 0.055 * (np.sin(2.0 * math.pi * 740.0 * tt) + 0.35 * np.sin(2.0 * math.pi * 1480.0 * tt)) * np.exp(-tt * 14.0)
        sig[i0 : i0 + m] += beep
        t_cur += step
    return np.column_stack([sig, sig]).astype(np.float32)


def make_lock_slam() -> np.ndarray:
    """Mechanical steel breaker slam + crisp brass padlock snap."""
    n = int(round(0.42 * SR))
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(20260519)
    noise = rng.standard_normal(n).astype(np.float32)
    low_thud = 0.28 * np.sin(2.0 * math.pi * 92.0 * t * np.exp(-t * 3.0)) * np.exp(-t * 16.0)
    clack = 0.14 * noise * np.exp(-np.abs(t - 0.03) * 110.0)
    snap = 0.16 * np.sin(2.0 * math.pi * 2400.0 * np.maximum(0.0, t - 0.16)) * np.exp(-np.maximum(0.0, t - 0.16) * 42.0) * (t >= 0.16)
    sig = low_thud + clack + snap
    return np.column_stack([sig, sig]).astype(np.float32)


def make_piano_low_hit() -> np.ndarray:
    """Restrained, haunting low felt-piano single note (C2 + warm octave harmonic) for dramatic reveals."""
    n = int(round(2.4 * SR))
    t = np.arange(n, dtype=np.float32) / SR
    f0 = 65.41  # C2
    att = np.minimum(1.0, t / 0.018)
    dec = np.exp(-t * 1.45)
    sig = (
        0.22 * np.sin(2.0 * math.pi * f0 * t)
        + 0.14 * np.sin(2.0 * math.pi * (f0 * 2.0) * t) * np.exp(-t * 0.4)
        + 0.055 * np.sin(2.0 * math.pi * (f0 * 3.0) * t) * np.exp(-t * 1.1)
        + 0.025 * np.sin(2.0 * math.pi * (f0 * 4.0) * t) * np.exp(-t * 2.0)
    ) * att * dec
    return np.column_stack([sig, sig]).astype(np.float32)


def make_zip_unlock_chime() -> np.ndarray:
    """Crisp soft two-tone unlock confirmation chime for 7z archive decryption."""
    n = int(round(0.42 * SR))
    t = np.arange(n, dtype=np.float32) / SR
    s1 = 0.13 * np.sin(2.0 * math.pi * 587.33 * t) * np.exp(-t * 14.0)
    t2 = np.maximum(0.0, t - 0.09)
    s2 = 0.14 * np.sin(2.0 * math.pi * 880.0 * t2) * np.exp(-t2 * 11.0) * (t >= 0.09)
    sig = s1 + s2
    return np.column_stack([sig, sig]).astype(np.float32)


def make_usb_unplug() -> np.ndarray:
    """Crisp physical USB cable unplug + clean descending two-note disconnect."""
    n = int(round(0.45 * SR))
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(8888)
    click = 0.16 * rng.standard_normal(n).astype(np.float32) * np.exp(-t * 130.0)
    n1 = 0.13 * np.sin(2.0 * math.pi * 660.0 * t) * np.exp(-t * 16.0)
    t2 = np.maximum(0.0, t - 0.11)
    n2 = 0.13 * np.sin(2.0 * math.pi * 440.0 * t2) * np.exp(-t2 * 12.0) * (t >= 0.11)
    sig = click + n1 + n2
    return np.column_stack([sig, sig]).astype(np.float32)


def apply_smooth_duck(duck_arr: np.ndarray, start_sec: float, end_sec: float, target_gain: float = 0.30,
                      attack_sec: float = 0.28, release_sec: float = 0.38) -> None:
    """Smoothly duck BGM underneath speech so Su Wan's voice floats cleanly over piano."""
    n = len(duck_arr)
    a0 = max(0, int((start_sec - attack_sec) * SR))
    a1 = max(a0, min(n, int(start_sec * SR)))
    b0 = max(a1, min(n, int(end_sec * SR)))
    b1 = max(b0, min(n, int((end_sec + release_sec) * SR)))
    if a1 > a0:
        ramp_dn = np.linspace(1.0, target_gain, a1 - a0, dtype=np.float32)
        duck_arr[a0:a1] = np.minimum(duck_arr[a0:a1], ramp_dn)
    if b0 > a1:
        duck_arr[a1:b0] = np.minimum(duck_arr[a1:b0], target_gain)
    if b1 > b0:
        ramp_up = np.linspace(target_gain, 1.0, b1 - b0, dtype=np.float32)
        duck_arr[b0:b1] = np.minimum(duck_arr[b0:b1], ramp_up)


def main() -> None:
    ep = sys.argv[1] if len(sys.argv) > 1 else "ep02"
    cfg = EP_BGM[ep]
    ev_data = json.loads((AUDIO_DIR / f"{ep}_events.json").read_text(encoding="utf-8"))
    total_dur = float(ev_data["total_duration"])
    evs = ev_data["events"]

    sfx_click = load_sfx(SFX_HF / "click-soft.mp3", gain=0.16, lowpass_hz=5000)
    sfx_nav = load_sfx(SFX_WIN / "Windows Navigation Start.wav", gain=0.15, lowpass_hz=4500)
    sfx_key = load_sfx(SFX_HF / "key-press.mp3", gain=0.16, lowpass_hz=4800)
    sfx_usb_done = load_sfx(SFX_WIN / "Windows Hardware Insert.wav", gain=0.18, lowpass_hz=4600)
    sfx_pop = load_sfx(SFX_HF / "pop.mp3", gain=0.17, lowpass_hz=3800)

    sfx_ink = make_ink_pen_and_warm_tail()
    sfx_thump = make_felt_thump()
    sfx_day = make_soft_day_chime()
    sfx_tick = make_subtle_archive_tick()
    sfx_off = make_muted_disconnect(sfx_click)
    sfx_pickup = make_call_pickup()
    sfx_notify = make_notify_chime()
    sfx_lock = make_lock_slam()
    sfx_unplug = make_usb_unplug()
    sfx_piano_low = make_piano_low_hit()
    sfx_zip_unlock = make_zip_unlock_chime()

    total_samples = int(math.ceil(total_dur * SR))
    sfx_mix = np.zeros((total_samples, 2), dtype=np.float32)
    voice_mix = np.zeros((total_samples, 2), dtype=np.float32)
    typing_duck = np.ones(total_samples, dtype=np.float32)
    voice_duck = np.ones(total_samples, dtype=np.float32)

    def add_clip(clip: np.ndarray, t_sec: float, gain: float = 1.0):
        place(sfx_mix, clip, t_sec, gain=gain)

    day_seen = set()
    flash_seen = set()
    t_offline = None
    tag_times = {}
    typ_idx = 0
    voice_count = 0

    for ev in evs:
        kind = ev["kind"]
        at = float(ev["start"])
        if kind == "VOICE":
            vid = ev["id"]
            vpath = VOICE_DIR / f"{vid}.wav"
            vclip = load_voice_stereo(vpath)
            place(voice_mix, vclip, at, gain=1.0)
            dur_v = len(vclip) / SR
            apply_smooth_duck(voice_duck, at, at + dur_v, target_gain=0.28, attack_sec=0.26, release_sec=0.38)
            voice_count += 1
        elif kind == "SFX":
            stag = ev.get("tag", "")
            sdur = float(ev.get("dur", 0.4))
            if stag == "call-ring":
                add_clip(make_cn_ringback(sdur), at, gain=1.0)
                apply_smooth_duck(voice_duck, at, at + sdur, target_gain=0.45, attack_sec=0.18, release_sec=0.25)
            elif stag == "call-pickup":
                add_clip(sfx_pickup, at, gain=1.0)
            elif stag == "pop-notify":
                add_clip(sfx_notify, at, gain=1.0)
            elif stag == "thump-reveal":
                add_clip(sfx_thump, at, gain=1.05)
            elif stag == "alarm-30s":
                add_clip(make_alarm_pulse(sdur), at, gain=0.95)
            elif stag == "lock-slam":
                add_clip(sfx_lock, at, gain=1.0)
            elif stag == "usb-unplug":
                add_clip(sfx_unplug, at, gain=1.05)
            elif stag == "day-chime":
                add_clip(sfx_day, at, gain=1.0)
            elif stag == "ink-pen":
                add_clip(sfx_ink, at, gain=1.0)
            elif stag == "piano-low":
                add_clip(sfx_piano_low, at, gain=1.0)
            elif stag == "zip-unlock":
                add_clip(sfx_zip_unlock, at, gain=1.0)
            elif stag == "shutter-flash":
                add_clip(sfx_tick, at, gain=1.05)
            elif stag == "silence-pause":
                apply_smooth_duck(voice_duck, at, at + sdur, target_gain=0.0, attack_sec=0.18, release_sec=0.55)
        elif kind == "TYPING":
            typ_idx += 1
            dur = float(ev["dur"])
            add_clip(make_organic_typing(sfx_key, dur, seed=40 + typ_idx), at)
            i0 = max(0, int((at - 0.1) * SR))
            i1 = min(total_samples, int((at + dur + 0.15) * SR))
            if i1 > i0:
                typing_duck[i0:i1] = np.minimum(typing_duck[i0:i1], 0.82)
        elif kind == "CANVAS":
            add_clip(sfx_tick, at, gain=0.88)
        elif kind == "SEND":
            add_clip(sfx_nav, at)
        elif kind == "REVEAL":
            tag = ev.get("tag", "")
            if tag and tag not in tag_times:
                tag_times[tag] = at
            if tag.startswith("pop-"):
                add_clip(sfx_pop, at, gain=0.90)
            elif tag.startswith("send-"):
                add_clip(sfx_click, at, gain=0.78)
            elif tag.startswith("fail-"):
                add_clip(sfx_off, at, gain=0.85)
            elif tag.startswith("alert-") or tag.startswith("bul-"):
                add_clip(sfx_thump, at, gain=0.92)
            elif tag == "offline":
                add_clip(sfx_off, at, gain=1.0)
                t_offline = at
        elif kind == "TWEEN":
            tgt = ev.get("target", "")
            if "reconn" in tgt or "cam-icon" in tgt:
                add_clip(sfx_usb_done, at, gain=0.78)
            elif "flash" in tgt and tgt not in flash_seen:
                flash_seen.add(tgt)
                add_clip(make_fluorescent_2305(sfx_click, sfx_pop), at)
            elif "day" in tgt and tgt not in day_seen:
                day_seen.add(tgt)
                add_clip(sfx_day, at + 0.05)
            elif "ink" in tgt:
                add_clip(sfx_ink, at)
            elif "shim" in tgt:
                add_clip(sfx_tick, at)
                add_clip(sfx_thump, at + 0.18, gain=0.90)

    # Resolve exact event-locked Act 2 & Act 3 cue timestamps
    t_act2 = tag_times.get(cfg["act2_tag"], total_dur * 0.45)
    t_act3 = tag_times.get(cfg["act3_tag"], total_dur * 0.78)
    t_act2 = max(18.0, min(total_dur - 30.0, t_act2))
    t_act3 = max(t_act2 + 12.0, min(total_dur - 12.0, t_act3))

    a1_cut_end = t_act2 - 0.15
    if ep == "ep04" and t_offline is not None and t_offline < t_act2:
        a1_cut_end = t_offline + 0.35

    a2_start = max(0.0, t_act2 - 0.15)
    a3_start = max(a2_start + 8.0, t_act3 - 0.15)
    if ep == "s2_ep05" and t_offline is not None:
        a3_start = t_offline + 1.65

    bgm_1 = align_track(BGM_DIR / cfg["act1"], total_samples, 0.0, target_rms=0.135)
    bgm_2 = align_track(BGM_DIR / cfg["act2"], total_samples, a2_start, target_rms=0.135)
    bgm_3 = align_track(BGM_DIR / cfg["act3"], total_samples, a3_start, target_rms=0.135)

    v1 = cfg["act1_vol"]
    v2 = cfg["act2_vol"]
    v3 = cfg["act3_vol"]
    d2 = cfg["act2_drop"]
    d3 = cfg["act3_drop"]

    # Smooth episode-boundary fade-in (0.25s silence -> 2.4s swell) & closing fade-out (-2.8s before 0.55s silence tail!)
    is_s2 = ep.startswith("s2_")
    open_sil = 0.25 if is_s2 else 0.0
    open_full = 2.65 if is_s2 else 1.6
    close_fade_start = max(a3_start + 2.5, total_dur - 3.35) if is_s2 else max(a3_start + 3.0, total_dur - 3.0)
    close_sil = total_dur - 0.52 if is_s2 else total_dur - 0.3

    pts_1 = [
        (0.0, 0.0),
        (open_sil, 0.0),
        (open_full, v1),
        (max(open_full + 0.5, a1_cut_end - max(0.8, d2)), v1),
        (a1_cut_end, 0.0),
        (total_dur, 0.0),
    ]

    pts_2 = [
        (0.0, 0.0),
        (a2_start, 0.0),
        (a2_start + 1.4, v2),
    ]
    if t_offline is not None and (a2_start + 4.0) < t_offline < (a3_start - 6.0):
        pts_2.extend([
            (t_offline - 0.25, v2),
            (t_offline + 0.20, 0.018),
            (t_offline + 2.10, 0.018),
            (t_offline + 3.80, v2),
        ])
    pts_2.extend([
        (max(a2_start + 2.0, a3_start - max(0.7, d3)), v2),
        (a3_start - 0.10, 0.0),
        (total_dur, 0.0),
    ])

    pts_3 = [
        (0.0, 0.0),
        (a3_start, 0.0),
        (a3_start + 1.3, v3),
        (close_fade_start, v3),
        (close_sil, 0.0),
        (total_dur, 0.0),
    ]

    env_1 = env_from_keyframes(total_samples, pts_1)
    env_2 = env_from_keyframes(total_samples, pts_2)
    env_3 = env_from_keyframes(total_samples, pts_3)

    combined_duck = np.minimum(typing_duck, voice_duck)
    bgm_mix = (
        bgm_1 * env_1[:, None]
        + bgm_2 * env_2[:, None]
        + bgm_3 * env_3[:, None]
    ) * combined_duck[:, None]

    # Subtle 110Hz high-pass on BGM so felt thumps, voices & UI ticks stay crisp
    alpha = 1.0 - math.exp(-2.0 * math.pi * 110.0 / SR)
    lp = np.zeros_like(bgm_mix)
    lp[0] = bgm_mix[0]
    for i in range(1, total_samples):
        lp[i] = lp[i - 1] + alpha * (bgm_mix[i] - lp[i - 1])
    bgm_clean = bgm_mix - 0.45 * lp

    master = bgm_clean + sfx_mix + voice_mix
    peak = float(np.max(np.abs(master)) + 1e-9)
    if peak > 0.84:
        master *= 0.80 / peak
    master = np.clip(master, -0.90, 0.90)

    out_wav = AUDIO_DIR / f"{ep}_master.wav"
    sf.write(str(out_wav), master, SR, subtype="PCM_16")
    manifest = {
        "id": f"{ep.replace('_', '-')}-full",
        "file": f"{ep}_full.html",
        "audio": f"assets/audio/{ep}_master.wav",
        "total_duration": total_dur,
        "voice_clips": voice_count,
        "bgm_act1": cfg["act1"],
        "bgm_act2": cfg["act2"],
        "bgm_act3": cfg["act3"],
        "act2_sec": round(a2_start, 2),
        "act3_sec": round(a3_start, 2),
        "offline_sec": round(t_offline, 2) if t_offline is not None else None,
    }
    (AUDIO_DIR / f"{ep}_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    peak_db = 20 * math.log10(float(np.max(np.abs(master)) + 1e-9))
    rms_db = 20 * math.log10(float(np.sqrt(np.mean(master ** 2)) + 1e-9))
    print(
        f"{ep.upper()} master ready: {out_wav} | {total_dur}s | voices={voice_count} | "
        f"act2@{a2_start:.1f}s({cfg['act2_tag']}) act3@{a3_start:.1f}s({cfg['act3_tag']}) "
        f"off={t_offline} | peak={peak_db:.1f} dBFS | rms={rms_db:.1f} dBFS | "
        f"BGM={cfg['act1']} -> {cfg['act2']} -> {cfg['act3']}"
    )


if __name__ == "__main__":
    main()
