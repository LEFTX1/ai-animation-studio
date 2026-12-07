import json
import math
import subprocess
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

BGM_DIR = AUDIO_DIR / "bgm"


def load_bgm_stereo(path: Path, target_rms: float = 0.13) -> np.ndarray:
    cmd = [
        "ffmpeg", "-v", "error", "-i", str(path),
        "-ac", "2", "-ar", str(SR), "-f", "f32le", "-",
    ]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    y = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()
    rms = float(np.sqrt(np.mean(y ** 2)) + 1e-9)
    y *= target_rms / rms
    return y


def loop_crossfade(track: np.ndarray, total_samples: int, xfade_sec: float = 4.0) -> np.ndarray:
    xf = min(int(xfade_sec * SR), len(track) // 4)
    if len(track) >= total_samples:
        return track[:total_samples].copy()
    out = np.zeros((total_samples, 2), dtype=np.float32)
    stride = len(track) - xf
    pos = 0
    first = True
    while pos < total_samples:
        seg = track.copy()
        if not first and xf > 0:
            ramp = np.linspace(0.0, 1.0, xf, dtype=np.float32)[:, None]
            seg[:xf] *= ramp
        end = min(pos + len(seg), total_samples)
        chunk = seg[: end - pos]
        if not first and xf > 0:
            ov = min(xf, end - pos)
            fade_out = np.linspace(1.0, 0.0, ov, dtype=np.float32)[:, None]
            out[pos : pos + ov] *= fade_out
        out[pos:end] += chunk
        pos += stride
        first = False
    return out


def env_from_keyframes(total_samples: int, pts: list[tuple[float, float]]) -> np.ndarray:
    pts_sorted = sorted(pts, key=lambda x: x[0])
    xs = np.array([p[0] * SR for p in pts_sorted], dtype=np.float64)
    ys = np.array([p[1] for p in pts_sorted], dtype=np.float64)
    t = np.arange(total_samples, dtype=np.float64)
    return np.interp(t, xs, ys).astype(np.float32)


def main() -> None:
    ev_data = json.loads((AUDIO_DIR / "ep01_v7_events.json").read_text(encoding="utf-8"))
    total_dur = float(ev_data["total_duration"])
    evs = ev_data["events"]

    sfx_click = load_sfx(SFX_HF / "click-soft.mp3", gain=0.16, lowpass_hz=5000)
    sfx_nav = load_sfx(SFX_WIN / "Windows Navigation Start.wav", gain=0.15, lowpass_hz=4500)
    sfx_key = load_sfx(SFX_HF / "key-press.mp3", gain=0.17, lowpass_hz=4800)
    sfx_usb_done = load_sfx(SFX_WIN / "Windows Hardware Insert.wav", gain=0.18, lowpass_hz=4600)
    sfx_pop = load_sfx(SFX_HF / "pop.mp3", gain=0.18, lowpass_hz=3800)

    sfx_ink = make_ink_pen_and_warm_tail()
    sfx_thump = make_felt_thump()
    sfx_day = make_soft_day_chime()
    sfx_tick = make_subtle_archive_tick()
    sfx_off = make_muted_disconnect(sfx_click)

    total_samples = int(math.ceil(total_dur * SR))
    sfx_mix = np.zeros((total_samples, 2), dtype=np.float32)
    typing_duck = np.ones(total_samples, dtype=np.float32)

    def add_clip(clip: np.ndarray, t_sec: float, gain: float = 1.0):
        place(sfx_mix, clip, t_sec, gain=gain)

    day_seen = set()
    t_ink = total_dur * 0.58
    t_bul_orig = total_dur * 0.67
    t_offline = total_dur * 0.82
    t_bul_shim = total_dur * 0.84
    t_mono_final = total_dur - 12.0
    t_flash = 130.0

    typ_idx = 0
    for ev in evs:
        kind = ev["kind"]
        at = float(ev["start"])
        if kind == "TYPING":
            typ_idx += 1
            dur = float(ev["dur"])
            add_clip(make_organic_typing(sfx_key, dur, seed=10 + typ_idx), at)
            # Gentle -2 dB duck during active typing so keystrokes stay crisp
            i0 = max(0, int((at - 0.1) * SR))
            i1 = min(total_samples, int((at + dur + 0.15) * SR))
            if i1 > i0:
                typing_duck[i0:i1] = np.minimum(typing_duck[i0:i1], 0.80)
        elif kind == "SEND":
            add_clip(sfx_nav, at)
        elif kind == "REVEAL":
            tag = ev.get("tag", "")
            if tag.startswith("pop-"):
                add_clip(sfx_pop, at + 0.04)
            elif tag == "bul-orig":
                t_bul_orig = at
                add_clip(sfx_thump, at + 0.12)
            elif tag.startswith("fail-"):
                add_clip(sfx_off, at, gain=0.85)
            elif tag == "offline":
                t_offline = at
                add_clip(sfx_off, at)
        elif kind == "TWEEN":
            tgt = ev.get("target", "")
            if tgt == "#v7-usb-fill":
                add_clip(sfx_usb_done, at + 1.4)
            elif tgt in ("#v7-echo-tile", "#v7-cam-icon", "#v7-pv1-close", "#v7-pv2-close", "#v7-wc-close"):
                add_clip(sfx_click, at)
            elif tgt == "#v7-flash" and ev["dur"] == 0.09:
                t_flash = at
                add_clip(make_fluorescent_2305(sfx_click, sfx_pop), at - 0.56)
            elif tgt == "#v7-ink-svg":
                t_ink = at
                add_clip(sfx_ink, at)
            elif tgt == "#v7-bul-shim" and ev["dur"] == 0.1:
                t_bul_shim = at
                add_clip(sfx_tick, at + 0.1)
            elif tgt in ("#v7-yr-26", "#v7-yr-25", "#v7-yr-24", "#v7-yr-23"):
                add_clip(sfx_tick, at, gain=0.40 if tgt != "#v7-yr-23" else 0.70)
            elif tgt in ("#v7-dl1", "#v7-dl2", "#v7-dl3", "#v7-dl4"):
                add_clip(sfx_tick, at, gain=0.42 if tgt != "#v7-dl4" else 0.72)
            elif tgt in ("#v7-day17", "#v7-day19", "#v7-day20m", "#v7-day20") and tgt not in day_seen:
                day_seen.add(tgt)
                add_clip(sfx_day, at + 0.15)
            elif tgt == "#v7-mono-final":
                t_mono_final = at

    # Smooth typing duck envelope (120ms moving average)
    k = int(0.12 * SR)
    if k > 1:
        typing_duck = np.convolve(typing_duck, np.ones(k, dtype=np.float32) / k, mode="same")

    # 3-Act Emotional Score (distinct musical shift on every narrative turning point!):
    #   Act 1 (0 .. bul-orig):        Release My Soul (Piano Cover) — hushed deep atmospheric solo piano
    #   Act 2 (bul-orig .. offline):  Ryosuke Nakanishi - 有哉と美月 — poignant strings on 5.19 warning & safe lock
    #   Silence Drop (offline .. +2.8s): Clean stark silence on 5.20 14:05 Echo disconnect
    #   Act 3 (shim .. end):          Scott Buckley - Ephemera (cold, tense investigative strings — NO warm romance after murder twist!)
    felicity_raw = load_bgm_stereo(BGM_DIR / "bgm_release_my_soul_piano.mp3", target_rms=0.13)
    passage_raw = load_bgm_stereo(BGM_DIR / "bgm_yuya_mizuki.mp3", target_rms=0.13)
    thriller_raw = load_bgm_stereo(BGM_DIR / "ep03_ephemera.mp3", target_rms=0.13)

    felicity_bed = loop_crossfade(felicity_raw, total_samples, xfade_sec=4.5)

    passage_loop = loop_crossfade(passage_raw, total_samples, xfade_sec=4.0)
    shift_p = max(0, int((t_bul_orig - 3.0) * SR))
    passage_bed = np.zeros((total_samples, 2), dtype=np.float32)
    if shift_p < total_samples:
        passage_bed[shift_p:] = passage_loop[: total_samples - shift_p]

    m3_in = max(t_offline + 2.6, t_bul_shim + 0.4)
    thriller_loop = loop_crossfade(thriller_raw, total_samples, xfade_sec=4.0)
    shift_t = max(0, int((m3_in - 0.5) * SR))
    thriller_bed = np.zeros((total_samples, 2), dtype=np.float32)
    if shift_t < total_samples:
        thriller_bed[shift_t:] = thriller_loop[: total_samples - shift_t]

    env_felicity = env_from_keyframes(total_samples, [
        (0.0, 0.0),
        (2.4, 0.72),
        (9.5, 0.62),
        (t_flash - 4.0, 0.78),
        (t_flash + 3.0, 0.88),
        (t_ink - 1.5, 0.74),
        (t_ink + 2.0, 1.05),
        (t_bul_orig - 5.2, 0.68),
        (t_bul_orig - 0.6, 0.0),
        (total_dur, 0.0),
    ])

    env_passage = env_from_keyframes(total_samples, [
        (0.0, 0.0),
        (t_bul_orig - 1.2, 0.0),
        (t_bul_orig + 1.6, 0.84),
        (t_offline - 0.4, 0.76),
        (t_offline - 0.05, 0.0),   # Stark silence when 5.20 Echo disconnects — warm music NEVER returns!
        (total_dur, 0.0),
    ])

    env_thriller = env_from_keyframes(total_samples, [
        (0.0, 0.0),
        (m3_in - 0.1, 0.0),
        (m3_in + 2.2, 0.80),       # Cold investigative thriller strings enter on 402 rewrite & guilt!
        (t_mono_final - 8.0, 0.96),
        (t_mono_final + 2.5, 1.08),
        (total_dur - 3.2, 0.58),
        (total_dur, 0.0),
    ])

    bgm_mix = (
        felicity_bed * (env_felicity * 0.46)[:, None]
        + passage_bed * (env_passage * 0.48)[:, None]
        + thriller_bed * (env_thriller * 0.50)[:, None]
    ) * typing_duck[:, None]

    master = bgm_mix + sfx_mix

    raw_wav = AUDIO_DIR / "ep01_v7_raw.wav"
    final_wav = AUDIO_DIR / "ep01_v7_master.wav"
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
        "id": "ep01v7-full",
        "file": "ep01v7_full.html",
        "bgm_tracks": [
            "assets/audio/bgm/bgm_release_my_soul_piano.mp3 (yufeiyyy - Release My Soul Piano Cover)",
            "assets/audio/bgm/bgm_yuya_mizuki.mp3 (中西亮輔 - 有哉と美月)",
            "assets/audio/bgm/ep03_ephemera.mp3 (Scott Buckley - Ephemera · Act 3 Thriller)",
        ],
    }
    (AUDIO_DIR / "ep01_v7_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    peak_db = 20 * math.log10(float(np.max(np.abs(master)) or 1e-6))
    rms_db = 20 * math.log10(float(np.sqrt(np.mean(master ** 2)) or 1e-6))
    print(f"Ep1 v9 warm BGM master ready: {final_wav} | {total_dur}s | peak={peak_db:.1f} dBFS | rms={rms_db:.1f} dBFS")


if __name__ == "__main__":
    main()
