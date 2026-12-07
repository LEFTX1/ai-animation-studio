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

# True 3-Act Emotion-Aligned BGM Architecture (every Act starts fresh at 0.0s on its story cue!)
EP_BGM = {
    "ep02": {
        "act1": "ep03_ephemera.mp3",           # Cold investigative dead-end -> desperate rollback -> 58% decay
        "act2": "bgm_laputa.mp3",              # Spine slit -> 3.2GB breakthrough -> Cheng Feng arrested
        "act3": "ep01_passage_of_time.mp3",    # Causal rebound: 2023 Zhou Yan dies at 21:55
        "act2_tag": "pop-m5",
        "act3_tag": "bul-icu",
        "act2_drop": 0.4,
        "act3_drop": 0.8,
        "act1_vol": 0.37,
        "act2_vol": 0.40,
        "act3_vol": 0.42,
    },
    "ep03": {
        "act1": "bgm_inochi_no_namae.mp3",     # 4.7% gamble -> grad school -> lighthearted goodbye
        "act2": "ep01_passage_of_time.mp3",    # 3-year hospital coma -> 4 corrupted curb msgs -> 10kV refusal
        "act3": "bgm_laputa.mp3",              # Proactive legal QF-02 + inspection double channel -> 4.7% click
        "act2_tag": "bul-warehouse",
        "act3_tag": "alert-legal1",
        "act2_drop": 0.9,
        "act3_drop": 0.35,
        "act1_vol": 0.38,
        "act2_vol": 0.41,
        "act3_vol": 0.42,
    },
    "ep04": {
        "act1": "ep02_crypto.mp3",             # Live millisecond pulse timer -> WIN #1..#4 buzzer-beater
        "act2": "ep01_felicity.mp3",           # Radiant sunlit relief: zero casualties + Page 88 cat + handwritten reply
        "act3": "ep03_ephemera.mp3",           # Chilling sci-fi twist: +1095 days 2029 Su Wan ping
        "act2_tag": "bul-closure",
        "act3_tag": "alert-plus1095",
        "act2_drop": 1.4,
        "act3_drop": 0.6,
        "act1_vol": 0.38,
        "act2_vol": 0.43,
        "act3_vol": 0.40,
    },
    # Season 2: Upstream Veto / Asymmetric 2026 vs 2029 Super-AI MERIDIAN
    "s2_ep01": {
        "act1": "ep01_felicity.mp3",           # Warm 2026 sunlit reunion with real Su Wan & Page 88 cat photo
        "act2": "ep03_symmetry.mp3",           # ±1095d symmetric resonance cavity & 08:31 dual prediction hit
        "act3": "ep02_solace.mp3",             # ROOT-ANCHOR-26 archive & Claude's quiet caution
        "act2_tag": "alert-res",
        "act3_tag": "bul-anchor",
        "act2_drop": 0.9,
        "act3_drop": 0.8,
        "act1_vol": 0.39,
        "act2_vol": 0.40,
        "act3_vol": 0.40,
    },
    "s2_ep02": {
        "act1": "ep02_solace.mp3",             # 2026 Su Wan catches the "bottom-right vs center" cat slip
        "act2": "ep03_ephemera.mp3",           # 16-24 kHz neural vocoder checkerboard & 18/24 memory overfit audit
        "act3": "ep01_passage_of_time.mp3",    # MERIDIAN unmasked: 2029 AI trying to unlock its 2026 hardware cage
        "act2_tag": "alert-voc",
        "act3_tag": "bul-meridian",
        "act2_drop": 0.8,
        "act3_drop": 0.9,
        "act1_vol": 0.38,
        "act2_vol": 0.40,
        "act3_vol": 0.42,
    },
    "s2_ep03": {
        "act1": "ep03_ephemera.mp3",           # Preparing 3 clever Turing probes
        "act2": "ep01_passage_of_time.mp3",    # MERIDIAN -1.42s dimensional crush & Claude's 5s honest defeat
        "act3": "bgm_laputa.mp3",              # Upstream Veto causal light-cone epiphany!
        "act2_tag": "alert-meridian1",
        "act3_tag": "alert-upstream",
        "act2_drop": 0.6,
        "act3_drop": 1.1,
        "act1_vol": 0.37,
        "act2_vol": 0.41,
        "act3_vol": 0.42,
    },
    "s2_ep04": {
        "act1": "ep03_symmetry.mp3",           # Su Wan arrives in person & final online decoy setup
        "act2": "ep02_crypto.mp3",             # Air-gap disconnect -> offline 48.2 MB hex radar & CAD cat-key unlock
        "act3": "bgm_inochi_no_namae.mp3",     # Real 2029 Su Wan's secret letter & B3 brass padlock blueprint
        "act2_tag": "offline",
        "act3_tag": "bul-real29",
        "act2_drop": 0.5,
        "act3_drop": 1.0,
        "act1_vol": 0.37,
        "act2_vol": 0.39,
        "act3_vol": 0.43,
    },
    "s2_ep05": {
        "act1": "ep02_crypto.mp3",             # Online surrender decoy + B3 physical lock + 256-bit optical OTP fuse
        "act2": "bgm_laputa.mp3",              # MERIDIAN 64-lane cascade collapse + respectful bow + real 2029 Su Wan echo
        "act3": "ep01_felicity.mp3",           # Full-circle Felicity: Claude's farewell + golden-hour library reunion!
        "act2_tag": "alert-collapse",
        "act3_tag": "offline",
        "act2_drop": 0.7,
        "act3_drop": 0.5,
        "act1_vol": 0.38,
        "act2_vol": 0.42,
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


def main() -> None:
    ep = sys.argv[1] if len(sys.argv) > 1 else "ep02"
    cfg = EP_BGM[ep]
    ev_data = json.loads((AUDIO_DIR / f"{ep}_events.json").read_text(encoding="utf-8"))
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
    flash_seen = set()
    t_offline = None
    tag_times = {}
    typ_idx = 0

    for ev in evs:
        kind = ev["kind"]
        at = float(ev["start"])
        if kind == "TYPING":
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
                add_clip(sfx_pop, at, gain=0.92)
            elif tag.startswith("send-"):
                add_clip(sfx_click, at, gain=0.80)
            elif tag.startswith("fail-"):
                add_clip(sfx_off, at, gain=0.85)
            elif tag.startswith("alert-") or tag.startswith("bul-"):
                add_clip(sfx_thump, at, gain=0.92)
            elif tag == "offline":
                add_clip(sfx_off, at, gain=1.0)
                t_offline = at
        elif kind == "TWEEN":
            tgt = ev.get("target", "")
            if "reconn" in tgt or "cam-icon" in tgt or "usb" in tgt:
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
    t_act2 = tag_times.get(cfg["act2_tag"], total_dur * 0.48)
    t_act3 = tag_times.get(cfg["act3_tag"], total_dur * 0.80)
    t_act2 = max(18.0, min(total_dur - 30.0, t_act2))
    t_act3 = max(t_act2 + 12.0, min(total_dur - 12.0, t_act3))

    # For Ep4, let offline drop Act 1 to true silence, then launch radiant Act 2 cleanly on bul-closure!
    a1_cut_end = t_act2 - 0.15
    if ep == "ep04" and t_offline is not None and t_offline < t_act2:
        a1_cut_end = t_offline + 0.35

    a2_start = max(0.0, t_act2 - 0.15)
    a3_start = max(a2_start + 8.0, t_act3 - 0.15)
    # In S2E4, pause briefly after air-gap disconnect before launching offline hex radar track
    if ep == "s2_ep04" and t_offline is not None:
        a1_cut_end = t_offline + 0.25
        a2_start = t_offline + 1.35
    # In S2E5, let permanent channel closure drop Act 2 to sacred stillness, then launch full-circle Felicity on Claude's farewell!
    if ep == "s2_ep05" and t_offline is not None:
        a3_start = t_offline + 2.10

    # Align each Act track to start fresh at 0.0s on its exact cue
    bgm_1 = align_track(BGM_DIR / cfg["act1"], total_samples, 0.0, target_rms=0.135)
    bgm_2 = align_track(BGM_DIR / cfg["act2"], total_samples, a2_start, target_rms=0.135)
    bgm_3 = align_track(BGM_DIR / cfg["act3"], total_samples, a3_start, target_rms=0.135)

    v1 = cfg["act1_vol"]
    v2 = cfg["act2_vol"]
    v3 = cfg["act3_vol"]
    d2 = cfg["act2_drop"]
    d3 = cfg["act3_drop"]

    # Act 1 envelope
    pts_1 = [
        (0.0, 0.0),
        (1.6, v1),
        (max(2.0, a1_cut_end - max(0.8, d2)), v1),
        (a1_cut_end, 0.0),
        (total_dur, 0.0),
    ]

    # Act 2 envelope (with optional silence dip if offline occurs inside Act 2, e.g. Ep3)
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

    # Act 3 envelope
    pts_3 = [
        (0.0, 0.0),
        (a3_start, 0.0),
        (a3_start + 1.3, v3),
        (max(a3_start + 2.5, total_dur - 8.0), v3),
        (max(a3_start + 3.0, total_dur - 3.0), v3 * 0.72),
        (total_dur - 0.3, 0.0),
        (total_dur, 0.0),
    ]

    env_1 = env_from_keyframes(total_samples, pts_1)
    env_2 = env_from_keyframes(total_samples, pts_2)
    env_3 = env_from_keyframes(total_samples, pts_3)

    bgm_mix = (
        bgm_1 * env_1[:, None]
        + bgm_2 * env_2[:, None]
        + bgm_3 * env_3[:, None]
    ) * typing_duck[:, None]

    # Subtle 110Hz high-pass on BGM so felt thumps & UI ticks stay crisp
    alpha = 1.0 - math.exp(-2.0 * math.pi * 110.0 / SR)
    lp = np.zeros_like(bgm_mix)
    lp[0] = bgm_mix[0]
    for i in range(1, total_samples):
        lp[i] = lp[i - 1] + alpha * (bgm_mix[i] - lp[i - 1])
    bgm_clean = bgm_mix - 0.45 * lp

    master = bgm_clean + sfx_mix
    peak = float(np.max(np.abs(master)) + 1e-9)
    if peak > 0.72:
        master *= 0.68 / peak
    master = np.clip(master, -0.89, 0.89)

    out_wav = AUDIO_DIR / f"{ep}_master.wav"
    sf.write(str(out_wav), master, SR, subtype="PCM_16")
    manifest = {
        "id": f"{ep.replace('_', '-')}-full",
        "file": f"{ep}_full.html",
        "audio": f"assets/audio/{ep}_master.wav",
        "total_duration": total_dur,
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
        f"{ep.upper()} 3-act BGM master ready: {out_wav} | {total_dur}s | "
        f"act2@{a2_start:.1f}s({cfg['act2_tag']}) act3@{a3_start:.1f}s({cfg['act3_tag']}) "
        f"off={t_offline} | peak={peak_db:.1f} dBFS | rms={rms_db:.1f} dBFS | "
        f"BGM={cfg['act1']} -> {cfg['act2']} -> {cfg['act3']}"
    )


if __name__ == "__main__":
    main()
