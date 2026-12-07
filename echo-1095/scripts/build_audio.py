import asyncio
import json
import math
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

# Episode 1 Narration & Voice Script
VO_LINES = [
    # Scene 1: s01_discovery
    {"id": "vo_01", "scene": "s01", "voice": "zh-CN-YunxiNeural", "rate": "+4%", "pitch": "-2Hz",
     "text": "搬家清纸箱，翻出大三那年摔碎屏的旧手机。插上电脑导老照片时，我愣了一下。"},
    {"id": "vo_02", "scene": "s01", "voice": "zh-CN-YunxiNeural", "rate": "+4%", "pitch": "-2Hz",
     "text": "Echo 这款随机匿名聊天软件，两年前公司就倒闭停服了。可它居然亮着红点。"},
    {"id": "vo_03", "scene": "s01", "voice": "zh-CN-YunxiNeural", "rate": "+3%", "pitch": "-2Hz",
     "text": "那座广场离我现在的出租屋只有三公里。可楼顶那块巨型霓虹大屏，二零二四年修地铁口的时候，就已经拆掉了。"},

    # Scene 2: s02_forensics
    {"id": "vo_04", "scene": "s02", "voice": "zh-CN-YunxiNeural", "rate": "+4%", "pitch": "-2Hz",
     "text": "我以为是哪个无聊的人拿老照片逗我玩，顺手把图拖给了正在帮我写代码的 Claude。"},
    {"id": "vo_05", "scene": "s02", "voice": "zh-CN-YunxiNeural", "rate": "+3%", "pitch": "-2Hz",
     "text": "三十八秒后，新照片发过来了。湿漉漉的玻璃上，挂着我刚报出的四个数字。而数字后面，那块早就被拆掉的大屏，正在暴雨里实时闪烁。"},
    {"id": "vo_06", "scene": "s02", "voice": "zh-CN-YunxiNeural", "rate": "+0%", "pitch": "-3Hz",
     "text": "Claude 沉默了四秒，只给了一个客观结论：这条连接，延迟了一千零九十五天。"},

    # Scene 3: s03_book_cat
    {"id": "vo_07", "scene": "s03", "voice": "zh-CN-YunxiNeural", "rate": "+4%", "pitch": "-2Hz",
     "text": "对面当然以为我疯了。直到 Claude 从公开抢修归档里，翻出四十五秒后精准到分钟的来电与短信记录。"},
    {"id": "suwan_voice", "scene": "s03", "voice": "zh-CN-XiaoyiNeural", "rate": "+12%", "pitch": "+3Hz", "phone_fx": True,
     "text": "真的来电了！走廊灯真的闪了三下！短信也来了！"},
    {"id": "vo_08", "scene": "s03", "voice": "zh-CN-YunxiNeural", "rate": "+3%", "pitch": "-2Hz",
     "text": "她彻底信了。随后 Claude 提出了一个更疯狂的物理验证，用我显示器底下那本，大三从图书馆借走、至今还留着的旧书。"},
    {"id": "vo_09", "scene": "s03", "voice": "zh-CN-YunxiNeural", "rate": "+3%", "pitch": "-2Hz",
     "text": "第二天，她说在图书馆第八十八页，用蓝黑水笔画了一只小猫。紧接着，我眼前这张泛黄的空白纸页上，墨迹凭空浮现了出来。"},

    # Scene 4: s04_worldline_diff
    {"id": "vo_10", "scene": "s04", "voice": "zh-CN-YunxiNeural", "rate": "+4%", "pitch": "-2Hz",
     "text": "信任建立后，她笑着让我查查，三年后的自己考上研没有。可搜索结果跳出来的那一刻，空气彻底冷了下来。"},
    {"id": "vo_11", "scene": "s04", "voice": "zh-CN-YunxiNeural", "rate": "+4%", "pitch": "-2Hz",
     "text": "二零二三年五月十九日晚九点四十，南区地下通道老化电箱漏电，苏晚意外身亡。我立刻让她后天晚上死守宿舍，一步都别出门。"},
    {"id": "vo_12", "scene": "s04", "voice": "zh-CN-YunxiNeural", "rate": "+3%", "pitch": "-2Hz",
     "text": "五月十九日九点四十，她一步没出去。可一分钟后，我电脑上的二零二六年新闻网页，突然在我眼前被活生生改写了。"},
    {"id": "vo_13", "scene": "s04", "voice": "zh-CN-YunxiNeural", "rate": "+3%", "pitch": "-2Hz",
     "text": "地下通道无人伤亡。但仅仅三十分钟后，她的宿舍楼突发电路检修，她搬进校外公寓，死在了第二天的反锁房间里。"},
    {"id": "vo_14", "scene": "s04", "voice": "zh-CN-YunxiNeural", "rate": "+2%", "pitch": "-2Hz",
     "text": "我一度以为这是躲不掉的宿命。但 Claude 调出了两条世界线的校园后勤公示：原本的世界线里，她死了，宿舍楼电路完好无损；新世界线里，她活着，三十分钟后宿舍楼才坏。"},
    {"id": "vo_15", "scene": "s04", "voice": "zh-CN-YunxiNeural", "rate": "+0%", "pitch": "-3Hz",
     "text": "这不是命运。二零二三年，有人在实时盯着她的死活，并在三十分钟内，替她换了第二种死法。"},
]


async def synth_all_tts():
    for item in VO_LINES:
        mp3_path = RAW_DIR / f"{item['id']}.mp3"
        wav_path = RAW_DIR / f"{item['id']}.wav"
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


def apply_phone_fx(mono: np.ndarray) -> np.ndarray:
    sos = signal.butter(4, [320, 3400], btype="bandpass", fs=SR, output="sos")
    filtered = signal.sosfilt(sos, mono)
    filtered = np.tanh(filtered * 1.6) * 0.72
    # Add faint rain/room hiss + 3 fluorescent starter clicks at start
    rng = np.random.default_rng(2023)
    hiss = rng.normal(0, 0.008, len(filtered))
    return filtered + hiss


def split_subtitle_chunks(text: str, start: float, end: float) -> list[dict]:
    # Split long VO into comfortable <=24-char Chinese subtitle lines proportional to char count
    import re
    parts = [p.strip() for p in re.split(r"(?<=[。！？，；：——])", text) if p.strip()]
    merged = []
    buf = ""
    for p in parts:
        clean = p.rstrip("，。；：")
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


# ---- Procedural Foley & Music Generators ----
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
    # Gate into choppy digital bursts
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


def build_bgm_and_rain(total_dur: float, scene_bounds: dict, mute_windows: list[tuple[float, float]]) -> np.ndarray:
    n = int(math.ceil(total_dur * SR))
    t = np.linspace(0, total_dur, n, False)
    bgm = np.zeros((n, 2), dtype=np.float32)

    # Subtle dark pad drone in D minor (D2=73.42, A2=110.0, F3=174.61, E3=164.81)
    drone_l = (
        0.16 * np.sin(2 * np.pi * 73.42 * t)
        + 0.10 * np.sin(2 * np.pi * 110.0 * t + 0.4)
        + 0.06 * np.sin(2 * np.pi * 174.61 * t + 0.9)
    )
    drone_r = (
        0.16 * np.sin(2 * np.pi * 73.42 * t + 0.15)
        + 0.10 * np.sin(2 * np.pi * 110.0 * t + 0.9)
        + 0.06 * np.sin(2 * np.pi * 164.81 * t + 0.2)
    )
    # Slow breathing LFO
    lfo = 0.55 + 0.45 * np.sin(2 * np.pi * 0.08 * t)
    bgm[:, 0] = drone_l * lfo * 0.35
    bgm[:, 1] = drone_r * lfo * 0.35

    # Sparse mystery piano pulses every 2.0s in scenes 2-4
    notes = [293.66, 349.23, 329.63, 261.63, 293.66, 440.0, 392.0, 349.23]
    s2_start = scene_bounds["s02"]["start"]
    cur = s2_start + 1.0
    idx = 0
    while cur < total_dur - 4.0:
        f = notes[idx % len(notes)]
        idx += 1
        pos = int(cur * SR)
        nd = int(2.2 * SR)
        nt = np.linspace(0, 2.2, min(nd, n - pos), False)
        if len(nt) > 10:
            note_sig = (
                np.sin(2 * np.pi * f * nt) * 0.7
                + np.sin(2 * np.pi * f * 2 * nt) * 0.2
            ) * np.exp(-nt * 2.1) * (1 - np.exp(-nt * 120)) * 0.14
            pan = 0.35 if idx % 2 == 0 else 0.65
            bgm[pos : pos + len(nt), 0] += note_sig * (1 - pan + 0.3)
            bgm[pos : pos + len(nt), 1] += note_sig * (pan + 0.3)
        cur += 2.0

    # Fade in & out
    fade_in = min(n, int(2.5 * SR))
    fade_out = min(n, int(3.0 * SR))
    bgm[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    bgm[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]

    # Mute windows (dramatic silence on death shock & ending punchline)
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


def place(mix: np.ndarray, clip: np.ndarray, t_sec: float, gain: float = 1.0):
    pos = int(round(t_sec * SR))
    if pos < 0 or pos >= len(mix):
        return
    end = min(len(mix), pos + len(clip))
    mix[pos:end] += clip[: end - pos] * gain


def main():
    print("Synthesizing Edge-TTS lines...")
    asyncio.run(synth_all_tts())

    # Load and measure every VO clip
    clips = {}
    for item in VO_LINES:
        data, _ = sf.read(RAW_DIR / f"{item['id']}.wav", dtype="float32")
        data = trim_silence(data)
        if item.get("phone_fx"):
            data = apply_phone_fx(data)
        # Peak normalize speech cleanly
        peak = np.max(np.abs(data)) or 1.0
        data = data * (0.78 / peak)
        clips[item["id"]] = data
        print(f"  {item['id']}: {len(data)/SR:.2f}s | {item['text'][:18]}...")

    # Assemble precise non-overlapping timeline with breathing room for UI beats
    timeline = {}
    events = []
    subtitles = []
    sfx_cues = []

    t = 0.0

    # ============ SCENE 1: s01_discovery ============
    s01_start = t
    # 0.0 - 2.2: Desktop + USB finish + click Scrcpy/Echo
    sfx_cues.append(("mouse_click", t + 1.4))
    sfx_cues.append(("mouse_click", t + 2.3))

    t_vo1 = t + 1.0
    d_vo1 = len(clips["vo_01"]) / SR
    events.append({"id": "vo_01", "start": t_vo1, "end": t_vo1 + d_vo1})

    # Pause for Echo launch + message chime
    t_echo1 = t_vo1 + d_vo1 + 0.6
    sfx_cues.append(("echo_ding", t_echo1))

    t_vo2 = t_echo1 + 0.8
    d_vo2 = len(clips["vo_02"]) / SR
    events.append({"id": "vo_02", "start": t_vo2, "end": t_vo2 + d_vo2})

    # Typing reply + rainy photo arrives
    t_type1 = t_vo2 + d_vo2 + 0.6
    sfx_cues.append(("key_burst_14", t_type1))
    sfx_cues.append(("mouse_click", t_type1 + 1.5))
    t_photo1 = t_type1 + 2.4
    sfx_cues.append(("echo_ding", t_photo1))
    sfx_cues.append(("mouse_click", t_photo1 + 1.0))  # open photo zoom

    t_vo3 = t_photo1 + 1.4
    d_vo3 = len(clips["vo_03"]) / SR
    events.append({"id": "vo_03", "start": t_vo3, "end": t_vo3 + d_vo3})
    sfx_cues.append(("sub_hit", t_vo3 + d_vo3 - 0.6))

    s01_end = t_vo3 + d_vo3 + 1.8
    timeline["s01"] = {
        "id": "s01-discovery",
        "start": round(s01_start, 3),
        "duration": round(s01_end - s01_start, 3),
        "cues": {
            "usb_done": round(0.8, 3),
            "open_echo": round(2.3, 3),
            "show_msg1": round(t_echo1 - s01_start, 3),
            "type_reply": round(t_type1 - s01_start, 3),
            "photo_arrives": round(t_photo1 - s01_start, 3),
            "photo_zoom": round(t_photo1 + 1.0 - s01_start, 3),
        },
    }

    # ============ SCENE 2: s02_forensics ============
    t = s01_end
    s02_start = t
    sfx_cues.append(("mouse_click", t + 0.6))  # drag photo to Claude
    t_vo4 = t + 0.8
    d_vo4 = len(clips["vo_04"]) / SR
    events.append({"id": "vo_04", "start": t_vo4, "end": t_vo4 + d_vo4})
    sfx_cues.append(("key_burst_16", t_vo4 + 1.2))

    t_claude1 = t_vo4 + d_vo4 + 0.6
    sfx_cues.append(("claude_ping", t_claude1))
    # 5.5s for Forensic Modal (billboard sharpen + weather match + 50Hz pass)
    t_challenge = t_claude1 + 5.8
    sfx_cues.append(("key_burst_14", t_challenge))
    sfx_cues.append(("mouse_click", t_challenge + 1.6))

    # 38s condensed into 3.2s tense countdown ticks
    t_cd = t_challenge + 2.2
    for step in range(4):
        sfx_cues.append(("tick", t_cd + step * 0.7))

    t_7391 = t_cd + 3.0
    sfx_cues.append(("echo_ding", t_7391))
    sfx_cues.append(("sub_hit", t_7391 + 0.5))

    t_vo5 = t_7391 + 0.7
    d_vo5 = len(clips["vo_05"]) / SR
    events.append({"id": "vo_05", "start": t_vo5, "end": t_vo5 + d_vo5})

    t_claude2 = t_vo5 + d_vo5 + 1.2
    sfx_cues.append(("claude_ping", t_claude2))

    t_vo6 = t_claude2 + 0.6
    d_vo6 = len(clips["vo_06"]) / SR
    events.append({"id": "vo_06", "start": t_vo6, "end": t_vo6 + d_vo6})

    s02_end = t_vo6 + d_vo6 + 2.2
    timeline["s02"] = {
        "id": "s02-forensics",
        "start": round(s02_start, 3),
        "duration": round(s02_end - s02_start, 3),
        "cues": {
            "drag_to_claude": 0.6,
            "claude_forensic_open": round(t_claude1 - s02_start, 3),
            "send_7391_prompt": round(t_challenge - s02_start, 3),
            "countdown_start": round(t_cd - s02_start, 3),
            "photo_7391_arrives": round(t_7391 - s02_start, 3),
            "claude_1095_verdict": round(t_claude2 - s02_start, 3),
        },
    }

    # ============ SCENE 3: s03_book_cat ============
    t = s02_end
    s03_start = t
    sfx_cues.append(("echo_ding", t + 0.5))  # "神经病吧？那你倒是说说下一秒会发生什么？"
    t_vo7 = t + 1.4
    d_vo7 = len(clips["vo_07"]) / SR
    events.append({"id": "vo_07", "start": t_vo7, "end": t_vo7 + d_vo7})
    sfx_cues.append(("claude_ping", t_vo7 + 2.5))

    # Countdown to 23:05:00 + light flicker + Suwan voice clip!
    t_2305 = t_vo7 + d_vo7 + 1.8
    for step in range(3):
        sfx_cues.append(("tick", t_2305 - 1.6 + step * 0.55))
    sfx_cues.append(("echo_ding", t_2305))
    sfx_cues.append(("light_flicker", t_2305 + 0.15))

    t_suwan = t_2305 + 0.35
    d_suwan = len(clips["suwan_voice"]) / SR
    events.append({"id": "suwan_voice", "start": t_suwan, "end": t_suwan + d_suwan})

    t_vo8 = t_suwan + d_suwan + 1.0
    d_vo8 = len(clips["vo_08"]) / SR
    events.append({"id": "vo_08", "start": t_vo8, "end": t_vo8 + d_vo8})
    sfx_cues.append(("claude_ping", t_vo8 + 1.6))

    # Next day library photo + webcam open + blue-black cat ink materialize
    t_lib = t_vo8 + d_vo8 + 1.2
    sfx_cues.append(("echo_ding", t_lib))
    t_vo9 = t_lib + 0.8
    d_vo9 = len(clips["vo_09"]) / SR
    events.append({"id": "vo_09", "start": t_vo9, "end": t_vo9 + d_vo9})
    t_ink = t_vo9 + d_vo9 * 0.45

    s03_end = t_vo9 + d_vo9 + 2.6
    timeline["s03"] = {
        "id": "s03-book-cat",
        "start": round(s03_start, 3),
        "duration": round(s03_end - s03_start, 3),
        "cues": {
            "suwan_challenge": 0.5,
            "claude_2305_lookup": round(t_vo7 + 2.5 - s03_start, 3),
            "countdown_2305": round(t_2305 - 1.8 - s03_start, 3),
            "suwan_voice_play": round(t_suwan - s03_start, 3),
            "claude_book_prop": round(t_vo8 + 1.6 - s03_start, 3),
            "library_photo": round(t_lib - s03_start, 3),
            "ink_materialize": round(t_ink - s03_start, 3),
        },
    }

    # ============ SCENE 4: s04_worldline_diff ============
    t = s03_end
    s04_start = t
    sfx_cues.append(("echo_ding", t + 0.6))  # "帮我查查三年后的我考上研了吗？"
    t_vo10 = t + 1.4
    d_vo10 = len(clips["vo_10"]) / SR
    events.append({"id": "vo_10", "start": t_vo10, "end": t_vo10 + d_vo10})
    sfx_cues.append(("key_burst_10", t_vo10 + 1.6))
    t_bulletin = t_vo10 + d_vo10 - 0.5
    sfx_cues.append(("sub_hit", t_bulletin))

    t_vo11 = t_vo10 + d_vo10 + 1.6
    d_vo11 = len(clips["vo_11"]) / SR
    events.append({"id": "vo_11", "start": t_vo11, "end": t_vo11 + d_vo11})
    sfx_cues.append(("key_burst_16", t_vo11 + 4.5))

    # Time fast-forward to 5.19 21:40 + dorm_desk_safe photo
    t_safe = t_vo11 + d_vo11 + 1.2
    sfx_cues.append(("echo_ding", t_safe))

    t_vo12 = t_safe + 1.0
    d_vo12 = len(clips["vo_12"]) / SR
    events.append({"id": "vo_12", "start": t_vo12, "end": t_vo12 + d_vo12})

    t_glitch = t_vo12 + d_vo12 - 0.8
    sfx_cues.append(("glitch_rip", t_glitch))

    t_vo13 = t_vo12 + d_vo12 + 1.5
    d_vo13 = len(clips["vo_13"]) / SR
    events.append({"id": "vo_13", "start": t_vo13, "end": t_vo13 + d_vo13})
    sfx_cues.append(("claude_ping", t_vo13 + 0.3))
    sfx_cues.append(("sub_hit", t_vo13 + d_vo13 - 0.4))

    t_vo14 = t_vo13 + d_vo13 + 1.5
    d_vo14 = len(clips["vo_14"]) / SR
    events.append({"id": "vo_14", "start": t_vo14, "end": t_vo14 + d_vo14})
    sfx_cues.append(("claude_ping", t_vo14 + 2.2))

    t_vo15 = t_vo14 + d_vo14 + 1.2
    d_vo15 = len(clips["vo_15"]) / SR
    events.append({"id": "vo_15", "start": t_vo15, "end": t_vo15 + d_vo15})
    sfx_cues.append(("sub_hit", t_vo15 + d_vo15 + 0.2))

    s04_end = t_vo15 + d_vo15 + 4.5
    timeline["s04"] = {
        "id": "s04-worldline-diff",
        "start": round(s04_start, 3),
        "duration": round(s04_end - s04_start, 3),
        "cues": {
            "suwan_ask_future": 0.6,
            "browser_search": round(t_vo10 + 1.6 - s04_start, 3),
            "death_bulletin": round(t_bulletin - s04_start, 3),
            "warn_suwan": round(t_vo11 + 4.5 - s04_start, 3),
            "safe_photo_519": round(t_safe - s04_start, 3),
            "glitch_rewrite": round(t_glitch - s04_start, 3),
            "diff_panel_open": round(t_vo13 + 0.3 - s04_start, 3),
            "control_var_open": round(t_vo14 + 2.2 - s04_start, 3),
            "if_code_punch": round(t_vo15 + 2.5 - s04_start, 3),
            "ep01_end_card": round(t_vo15 + d_vo15 + 0.3 - s04_start, 3),
        },
    }

    total_dur = round(s04_end, 3)

    # Build subtitles aligned with speech events
    line_map = {item["id"]: item["text"] for item in VO_LINES}
    for ev in events:
        prefix = "苏晚（语音）：" if ev["id"] == "suwan_voice" else ""
        subtitles.extend(split_subtitle_chunks(prefix + line_map[ev["id"]], ev["start"], ev["end"]))

    # Mixdown buffer
    total_samples = int(math.ceil(total_dur * SR))
    speech_mix = np.zeros((total_samples, 2), dtype=np.float32)
    for ev in events:
        mono = clips[ev["id"]]
        stereo = np.column_stack([mono, mono])
        place(speech_mix, stereo, ev["start"], gain=0.95)

    # Sidechain envelope from speech_mix
    speech_env = np.abs(speech_mix[:, 0])
    win = int(0.35 * SR)
    kernel = np.ones(win, dtype=np.float32) / win
    smooth_env = np.convolve(speech_env, kernel, mode="same")
    duck = np.clip(1.0 - smooth_env * 9.0, 0.24, 1.0)

    # Silent dramatic drops around death bulletin & final reveal
    mute_windows = [
        (t_bulletin - 0.1, t_bulletin + 1.8),
        (t_vo15 + d_vo15 - 0.2, total_dur),
    ]
    bgm = build_bgm_and_rain(total_dur, timeline, mute_windows)
    bgm *= duck[:, None]

    # SFX mix
    sfx_bank = {
        "mouse_click": make_mouse_click(),
        "key_burst_10": make_key_burst(10, 11.5, seed=10),
        "key_burst_14": make_key_burst(14, 12.0, seed=14),
        "key_burst_16": make_key_burst(16, 12.5, seed=16),
        "echo_ding": make_echo_ding(),
        "claude_ping": make_claude_ping(),
        "light_flicker": make_light_flicker(),
        "sub_hit": make_sub_hit(),
        "glitch_rip": make_glitch_rip(),
        "tick": make_tick(),
    }
    sfx_mix = np.zeros((total_samples, 2), dtype=np.float32)
    for kind, ts in sfx_cues:
        place(sfx_mix, sfx_bank[kind], ts, gain=0.68)

    master = speech_mix * 1.0 + bgm * 0.55 + sfx_mix * 0.80
    raw_wav = AUDIO_DIR / "ep01_raw.wav"
    final_wav = AUDIO_DIR / "ep01_master.wav"
    sf.write(raw_wav, master, SR, subtype="PCM_24")

    # Loudnorm to -16 LUFS cleanly via ffmpeg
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
            {"id": e["id"], "start": round(e["start"], 3), "end": round(e["end"], 3)} for e in events
        ],
    }
    (AUDIO_DIR / "timeline_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (AUDIO_DIR / "subtitles.json").write_text(json.dumps(subtitles, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Master audio ready: {final_wav} | total_duration={total_dur:.2f}s | {len(subtitles)} subtitles")


if __name__ == "__main__":
    main()
