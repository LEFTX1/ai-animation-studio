import asyncio
from audio_common import SR, finalize_master, load_vo_clips, split_subtitle_chunks, synth_lines

VO_LINES = [
    # Scene 1: ep02_s01_reconnect (场 2-1: 绝望重连与 34% 客观丢包)
    {
        "id": "ep02_vo_01",
        "scene": "s01",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+3%",
        "pitch": "-2Hz",
        "text": "屏幕停在对方已离线。可那个房间门怎么从外面卡死了，像一根针扎在我心口。",
    },
    {
        "id": "ep02_vo_02",
        "scene": "s01",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+4%",
        "pitch": "-2Hz",
        "text": "我像溺水一样连续点向底部灰色的重新匹配。转了整整六秒，聊天窗居然真的重新亮了。",
    },
    {
        "id": "ep02_vo_03",
        "scene": "s01",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+2%",
        "pitch": "-2Hz",
        "text": "时间又回到了五月十六日暴雨夜。可第一句话里多出的那个缺损乱码框，让我心里猛地一沉。",
    },
    {
        "id": "ep02_vo_04",
        "scene": "s01",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+1%",
        "pitch": "-3Hz",
        "text": "Claude 很诚实，它说不清楚重连的原理，只给出冰冷的信道遥测：丢包率已飙升到百分之三十四，再断一次，重连概率将跌破三成。",
    },
    # Scene 2: ep02_s02_sdcard (场 2-2: 跨时空书脊寄物)
    {
        "id": "ep02_vo_05",
        "scene": "s02",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+4%",
        "pitch": "-2Hz",
        "text": "把这一轮当成最后一次机会。用二十三点零五分的停电预言和第八十八页小猫火速建好信任后，我立刻让 Claude 交叉比对两条世界线。",
    },
    {
        "id": "ep02_vo_06",
        "scene": "s02",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+3%",
        "pitch": "-2Hz",
        "text": "地下通道和校外公寓在五月都由同一批外包机电队巡检。想揪出真凶，必须看她电脑里的原始资料，可眼下的丢包率根本传不了几个 G 的文件。",
    },
    {
        "id": "ep02_vo_07",
        "scene": "s02",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+2%",
        "pitch": "-2Hz",
        "text": "Claude 说，除非把实物顺着那本旧书寄过来。五月十七日，苏晚把装满资料的储存卡封进了图书馆的书脊夹层。",
    },
    {
        "id": "ep02_vo_08",
        "scene": "s02",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+0%",
        "pitch": "-3Hz",
        "text": "我屏住呼吸划开手里发脆的书脊，三年前的白乳胶碎屑落了下来，紧接着，一枚黑色的存储卡重重掉在我的键盘上。",
    },
    # Scene 3: ep02_s03_forensics (场 2-3: 三轨并发 140 万人唯一交集)
    {
        "id": "ep02_vo_09",
        "scene": "s03",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+4%",
        "pitch": "-2Hz",
        "text": "三点二 G 原始文件挂进读卡器，Claude 四秒内并发拆解了三条证据链。",
    },
    {
        "id": "ep02_vo_10",
        "scene": "s03",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+4%",
        "pitch": "-2Hz",
        "text": "配电箱暗影提亮八倍，底角吸附着一只非法改装的无线延时继电器；而她专业课作业里的公开桥梁坍塌样本，竟被人恶意注入了平滑滤波抹平预警峰值。",
    },
    {
        "id": "ep02_vo_11",
        "scene": "s03",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+2%",
        "pitch": "-2Hz",
        "text": "两年前脱罪的检测签字人，加上五月持有南区智慧市政通行证的工程师，两个集合在城市里一收口，交集只亮起唯一一个名字：程峰。",
    },
    # Scene 4: ep02_s04_backlash (场 2-4: 大团圆错觉与致命反噬)
    {
        "id": "ep02_vo_12",
        "scene": "s04",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+4%",
        "pitch": "-2Hz",
        "text": "我立刻把整套铁证传回过去。五月十八日上午，苏晚顺利实名报案。",
    },
    {
        "id": "ep02_vo_13",
        "scene": "s04",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+3%",
        "pitch": "-2Hz",
        "text": "屏幕刷出一片狂喜的绿色差分：警方当场起获触发器并控制程峰，五月十九日晚苏晚平安无事！",
    },
    {
        "id": "ep02_vo_14",
        "scene": "s04",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+1%",
        "pitch": "-3Hz",
        "text": "可我刚敲出太好了，桌面的文件夹竟一个接一个变灰消失！新闻底部顶出一行冷冰冰的记录：触电进重症监护室的人，变成了大三的我。",
    },
    {
        "id": "ep02_vo_15",
        "scene": "s04",
        "voice": "zh-CN-YunxiNeural",
        "rate": "-2%",
        "pitch": "-3Hz",
        "text": "警方拆了外挂触发器，却没发现主缆绝缘层早在五月十五日就被强蚀刻液破坏。原来在最初的世界线里，是早四分钟走进去的苏晚，用命把我挡在了外面。",
    },
]


def main() -> None:
    print("Synthesizing Ep2 Edge-TTS lines...")
    asyncio.run(synth_lines(VO_LINES, subdir="ep02"))
    clips = load_vo_clips(VO_LINES, subdir="ep02")

    timeline = {}
    events = []
    subtitles = []
    sfx_cues = []

    # ============ S1: ep02_s01_reconnect ============
    t = 0.0
    s01_start = t
    t_vo1 = t + 0.8
    d1 = len(clips["ep02_vo_01"]) / SR
    events.append({"id": "ep02_vo_01", "start": t_vo1, "end": t_vo1 + d1})

    t_clicks = t_vo1 + d1 + 0.4
    sfx_cues.extend([("mouse_click", t_clicks), ("mouse_click", t_clicks + 0.35), ("mouse_click", t_clicks + 0.7)])
    t_vo2 = t_clicks + 1.0
    d2 = len(clips["ep02_vo_02"]) / SR
    events.append({"id": "ep02_vo_02", "start": t_vo2, "end": t_vo2 + d2})
    sfx_cues.append(("echo_ding", t_vo2 + d2 - 0.8))

    t_vo3 = t_vo2 + d2 + 0.9
    d3 = len(clips["ep02_vo_03"]) / SR
    events.append({"id": "ep02_vo_03", "start": t_vo3, "end": t_vo3 + d3})
    sfx_cues.append(("glitch_rip", t_vo3 + 1.8))

    t_vo4 = t_vo3 + d3 + 0.9
    d4 = len(clips["ep02_vo_04"]) / SR
    events.append({"id": "ep02_vo_04", "start": t_vo4, "end": t_vo4 + d4})
    sfx_cues.append(("claude_ping", t_vo4 + 0.3))
    sfx_cues.append(("sub_hit", t_vo4 + d4 - 1.2))

    s01_end = t_vo4 + d4 + 2.2
    timeline["s01"] = {
        "id": "ep02-s01-reconnect",
        "start": round(s01_start, 3),
        "duration": round(s01_end - s01_start, 3),
        "cues": {
            "click_rematch": round(t_clicks - s01_start, 3),
            "reconnected_7942": round(t_vo2 + d2 - 0.8 - s01_start, 3),
            "glitch_msg": round(t_vo3 + 1.8 - s01_start, 3),
            "claude_telemetry": round(t_vo4 + 0.3 - s01_start, 3),
        },
    }

    # ============ S2: ep02_s02_sdcard ============
    t = s01_end
    s02_start = t
    sfx_cues.append(("tick", t + 0.4))
    sfx_cues.append(("claude_ping", t + 1.8))

    t_vo5 = t + 0.7
    d5 = len(clips["ep02_vo_05"]) / SR
    events.append({"id": "ep02_vo_05", "start": t_vo5, "end": t_vo5 + d5})

    t_vo6 = t_vo5 + d5 + 0.8
    d6 = len(clips["ep02_vo_06"]) / SR
    events.append({"id": "ep02_vo_06", "start": t_vo6, "end": t_vo6 + d6})
    sfx_cues.append(("claude_ping", t_vo6 + 0.5))

    t_vo7 = t_vo6 + d6 + 0.9
    d7 = len(clips["ep02_vo_07"]) / SR
    events.append({"id": "ep02_vo_07", "start": t_vo7, "end": t_vo7 + d7})
    sfx_cues.append(("echo_ding", t_vo7 + 2.2))

    t_vo8 = t_vo7 + d7 + 1.2
    d8 = len(clips["ep02_vo_08"]) / SR
    events.append({"id": "ep02_vo_08", "start": t_vo8, "end": t_vo8 + d8})
    t_sddrop = t_vo8 + d8 * 0.58
    sfx_cues.append(("sd_drop", t_sddrop))
    sfx_cues.append(("sub_hit", t_sddrop + 0.42))

    s02_end = t_vo8 + d8 + 2.4
    timeline["s02"] = {
        "id": "ep02-s02-sdcard",
        "start": round(s02_start, 3),
        "duration": round(s02_end - s02_start, 3),
        "cues": {
            "fast_trust_montage": 0.4,
            "claude_intersection": round(t_vo6 + 0.5 - s02_start, 3),
            "suwan_glued_sd": round(t_vo7 + 2.2 - s02_start, 3),
            "desk_spine_photo": round(t_vo8 - 0.3 - s02_start, 3),
            "sd_clatter": round(t_sddrop - s02_start, 3),
        },
    }

    # ============ S3: ep02_s03_forensics ============
    t = s02_end
    s03_start = t
    sfx_cues.append(("mouse_click", t + 0.5))
    sfx_cues.append(("claude_ping", t + 1.2))

    t_vo9 = t + 0.8
    d9 = len(clips["ep02_vo_09"]) / SR
    events.append({"id": "ep02_vo_09", "start": t_vo9, "end": t_vo9 + d9})

    t_vo10 = t_vo9 + d9 + 1.0
    d10 = len(clips["ep02_vo_10"]) / SR
    events.append({"id": "ep02_vo_10", "start": t_vo10, "end": t_vo10 + d10})
    sfx_cues.append(("pulse_lock", t_vo10 + 1.5))
    sfx_cues.append(("pulse_lock", t_vo10 + 4.8))

    t_vo11 = t_vo10 + d10 + 1.1
    d11 = len(clips["ep02_vo_11"]) / SR
    events.append({"id": "ep02_vo_11", "start": t_vo11, "end": t_vo11 + d11})
    sfx_cues.append(("sub_hit", t_vo11 + d11 - 1.1))

    s03_end = t_vo11 + d11 + 2.5
    timeline["s03"] = {
        "id": "ep02-s03-forensics",
        "start": round(s03_start, 3),
        "duration": round(s03_end - s03_start, 3),
        "cues": {
            "mount_sd_3gb": 0.5,
            "split_3track_open": round(t_vo9 + 1.6 - s03_start, 3),
            "mod1_relay_zoom": round(t_vo10 + 0.8 - s03_start, 3),
            "mod2_waveform_zoom": round(t_vo10 + 4.8 - s03_start, 3),
            "mod3_venn_lock": round(t_vo11 + 1.0 - s03_start, 3),
            "chengfeng_reveal": round(t_vo11 + d11 - 1.1 - s03_start, 3),
        },
    }

    # ============ S4: ep02_s04_backlash ============
    t = s03_end
    s04_start = t
    sfx_cues.append(("key_burst_14", t + 0.6))
    t_vo12 = t + 0.9
    d12 = len(clips["ep02_vo_12"]) / SR
    events.append({"id": "ep02_vo_12", "start": t_vo12, "end": t_vo12 + d12})

    t_vo13 = t_vo12 + d12 + 0.9
    d13 = len(clips["ep02_vo_13"]) / SR
    events.append({"id": "ep02_vo_13", "start": t_vo13, "end": t_vo13 + d13})
    sfx_cues.append(("glitch_rip", t_vo13 + 0.1))
    sfx_cues.append(("tx_sent", t_vo13 + 2.2))

    t_buzz = t_vo13 + d13 + 0.9
    sfx_cues.append(("key_burst_10", t_buzz - 0.7))
    sfx_cues.append(("error_buzz", t_buzz))
    t_vo14 = t_buzz + 0.5
    d14 = len(clips["ep02_vo_14"]) / SR
    events.append({"id": "ep02_vo_14", "start": t_vo14, "end": t_vo14 + d14})
    sfx_cues.append(("sub_hit", t_vo14 + d14 - 1.5))

    t_vo15 = t_vo14 + d14 + 1.0
    d15 = len(clips["ep02_vo_15"]) / SR
    events.append({"id": "ep02_vo_15", "start": t_vo15, "end": t_vo15 + d15})
    sfx_cues.append(("claude_alert", t_vo15 + d15 + 0.3))

    s04_end = t_vo15 + d15 + 4.2
    timeline["s04"] = {
        "id": "ep02-s04-backlash",
        "start": round(s04_start, 3),
        "duration": round(s04_end - s04_start, 3),
        "cues": {
            "send_evidence_518": 0.6,
            "diff2_green_joy": round(t_vo13 + 0.2 - s04_start, 3),
            "error_cascade_begin": round(t_buzz - s04_start, 3),
            "icu_bulletin": round(t_vo14 + 3.2 - s04_start, 3),
            "timeline_collapse_red": round(t_vo15 + d15 + 0.3 - s04_start, 3),
            "end_card": round(t_vo15 + d15 + 1.8 - s04_start, 3),
        },
    }

    total_dur = round(s04_end, 3)
    line_map = {item["id"]: item["text"] for item in VO_LINES}
    for ev in events:
        subtitles.extend(split_subtitle_chunks(line_map[ev["id"]], ev["start"], ev["end"]))

    mute_windows = [
        (t_buzz - 0.1, t_buzz + 1.6),
        (t_vo15 + d15 - 0.1, total_dur),
    ]
    finalize_master("ep02", total_dur, events, clips, sfx_cues, timeline, subtitles, mute_windows, mood="tense_investigation")


if __name__ == "__main__":
    main()
