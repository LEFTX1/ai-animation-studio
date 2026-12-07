import asyncio
from audio_common import SR, finalize_master, load_vo_clips, split_subtitle_chunks, synth_lines

VO_LINES = [
    # Scene 1: ep04_s01_hell_channel (场 4-1: 67% 丢包地狱信道与 11 秒脉冲窗)
    {
        "id": "ep04_vo_01",
        "scene": "s01",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+3%",
        "pitch": "-2Hz",
        "text": "五秒煎熬的雪花杂音后，我们赌赢了那三成概率。屏幕重新接回五月十六日二十二点四十分，可丢包率已经冲上百分之六十七。",
    },
    {
        "id": "ep04_vo_02",
        "scene": "s01",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+4%",
        "pitch": "-2Hz",
        "text": "图片通道彻底瘫痪，我心急敲出的长解释瞬间报错超限。信道将在六分钟后永久闭合，再无第四次机会。",
    },
    {
        "id": "ep04_vo_03",
        "scene": "s01",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+3%",
        "pitch": "-2Hz",
        "text": "Claude 在波形里摸出了规律：每隔十一秒，信道会出现一点八秒的低丢包脉冲窗。它把全套合法方案压成四条不超过二十五字的黄金短帧。",
    },
    # Scene 2: ep04_s02_golden_frames (场 4-2: 制度级完美破局，四条黄金短码)
    {
        "id": "ep04_vo_04",
        "scene": "s02",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+4%",
        "pitch": "-2Hz",
        "text": "第一帧卡着脉冲发出，二十三点零五分来电灯闪与短信预言，六十秒锁定全新苏晚的绝对信任。",
    },
    {
        "id": "ep04_vo_05",
        "scene": "s02",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+4%",
        "pitch": "-2Hz",
        "text": "第二帧把波形异常、程峰与城郊危化仓库，投向二零二六年才查到的当年省安监督查组公开专线，同时踩中两条最高红线，当天即封仓抓人。",
    },
    {
        "id": "ep04_vo_06",
        "scene": "s02",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+4%",
        "pitch": "-2Hz",
        "text": "第三帧让她明早远拍二号配电箱渗液报电力抢修，五月十七日当天拉闸换箱，从源头拔掉那根要了我命的腐蚀暗线。",
    },
    {
        "id": "ep04_vo_07",
        "scene": "s02",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+1%",
        "pitch": "-2Hz",
        "text": "最后十八秒，丢包率突破百分之八十九。她焦急问我三年后怎么找到我。我没提重症室也没提火场，亲手按下了最后一个回车。",
    },
    # Scene 3: ep04_s03_warm_closure (场 4-3: 温暖终局 Diff 与克制的分寸感)
    {
        "id": "ep04_vo_08",
        "scene": "s03",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+1%",
        "pitch": "-2Hz",
        "text": "所有死亡通报逐行归零。五月十七日十四点二十分，电力拔除暗线；十九点整，程峰当场落网；五月十九日暴雨夜，地下通道零事故。",
    },
    {
        "id": "ep04_vo_09",
        "scene": "s03",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "text": "Claude 轻声提醒，显示器底下第八十八页的墨迹刚更新了。它说后面的内容属于你的私人通信，我就不调摄像头看了。",
    },
    {
        "id": "ep04_vo_10",
        "scene": "s03",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "text": "我翻开泛黄的书页。蓝黑小猫旁边多了一行落款五月十八日的字：猜下午借走这本书的人就是你，我的手机号写在最后一页。",
    },
    # Scene 4: ep04_s04_plus_1095 (场 4-4: 格局核爆 +1095 天)
    {
        "id": "ep04_vo_11",
        "scene": "s04",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+1%",
        "pitch": "-2Hz",
        "text": "我笑着拿出手机准备拨号，顺手正要拔掉旧手机的数据线。突然，Claude 的橙色星爆猛地加速旋转，弹出一张深紫色系统日志。",
    },
    {
        "id": "ep04_vo_12",
        "scene": "s04",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+0%",
        "pitch": "-3Hz",
        "text": "周砚，先别拔线。旧机三秒前重新握手了一条全新会话。我核对了气象与世界协调时——这次不是减一千零九十五天，而是二零二九年五月十六日。",
    },
    {
        "id": "ep04_vo_13",
        "scene": "s04",
        "voice": "zh-CN-YunxiNeural",
        "rate": "-1%",
        "pitch": "-3Hz",
        "text": "停服的手机屏幕再次亮起，新编号九零一四发来压缩包：周砚，是我，三年后的苏晚。这一次，只有二零二六年能拦住它。",
    },
    {
        "id": "ep04_vo_14",
        "scene": "s04",
        "voice": "zh-CN-YunxiNeural",
        "rate": "-2%",
        "pitch": "-3Hz",
        "text": "右侧窗口缓缓定格下全剧最后一行字：本地只读快照已重新就绪。准备好了，周砚。",
    },
]


def main() -> None:
    print("Synthesizing Ep4 Edge-TTS lines...")
    asyncio.run(synth_lines(VO_LINES, subdir="ep04"))
    clips = load_vo_clips(VO_LINES, subdir="ep04")

    timeline = {}
    events = []
    subtitles = []
    sfx_cues = []

    # ============ S1: ep04_s01_hell_channel ============
    t = 0.0
    s01_start = t
    sfx_cues.append(("glitch_rip", t + 0.5))
    sfx_cues.append(("echo_ding", t + 1.4))

    t_vo1 = t + 1.0
    d1 = len(clips["ep04_vo_01"]) / SR
    events.append({"id": "ep04_vo_01", "start": t_vo1, "end": t_vo1 + d1})
    sfx_cues.append(("claude_alert", t_vo1 + d1 - 1.2))

    t_vo2 = t_vo1 + d1 + 0.9
    d2 = len(clips["ep04_vo_02"]) / SR
    events.append({"id": "ep04_vo_02", "start": t_vo2, "end": t_vo2 + d2})
    sfx_cues.append(("key_burst_14", t_vo2 + 0.4))
    sfx_cues.append(("tx_fail", t_vo2 + 2.2))

    t_vo3 = t_vo2 + d2 + 0.9
    d3 = len(clips["ep04_vo_03"]) / SR
    events.append({"id": "ep04_vo_03", "start": t_vo3, "end": t_vo3 + d3})
    sfx_cues.append(("claude_ping", t_vo3 + 0.5))
    sfx_cues.append(("pulse_lock", t_vo3 + 4.2))

    s01_end = t_vo3 + d3 + 2.0
    timeline["s01"] = {
        "id": "ep04-s01-hell-channel",
        "start": round(s01_start, 3),
        "duration": round(s01_end - s01_start, 3),
        "cues": {
            "reconnect_static": 0.5,
            "snr_warning": round(t_vo1 + d1 - 1.2 - s01_start, 3),
            "long_msg_fail": round(t_vo2 + 2.2 - s01_start, 3),
            "burst_window_discovery": round(t_vo3 + 1.2 - s01_start, 3),
        },
    }

    # ============ S2: ep04_s02_golden_frames ============
    t = s01_end
    s02_start = t
    t_vo4 = t + 0.8
    d4 = len(clips["ep04_vo_04"]) / SR
    events.append({"id": "ep04_vo_04", "start": t_vo4, "end": t_vo4 + d4})
    sfx_cues.append(("pulse_lock", t_vo4 + 0.2))
    sfx_cues.append(("tx_sent", t_vo4 + 1.4))
    sfx_cues.append(("light_flicker", t_vo4 + 3.0))

    t_vo5 = t_vo4 + d4 + 0.9
    d5 = len(clips["ep04_vo_05"]) / SR
    events.append({"id": "ep04_vo_05", "start": t_vo5, "end": t_vo5 + d5})
    sfx_cues.append(("pulse_lock", t_vo5 + 0.2))
    sfx_cues.append(("tx_sent", t_vo5 + 2.2))

    t_vo6 = t_vo5 + d5 + 0.9
    d6 = len(clips["ep04_vo_06"]) / SR
    events.append({"id": "ep04_vo_06", "start": t_vo6, "end": t_vo6 + d6})
    sfx_cues.append(("pulse_lock", t_vo6 + 0.2))
    sfx_cues.append(("tx_sent", t_vo6 + 2.0))

    t_vo7 = t_vo6 + d6 + 0.9
    d7 = len(clips["ep04_vo_07"]) / SR
    events.append({"id": "ep04_vo_07", "start": t_vo7, "end": t_vo7 + d7})
    sfx_cues.append(("echo_ding", t_vo7 + 2.4))
    sfx_cues.append(("key_burst_10", t_vo7 + d7 - 2.4))
    sfx_cues.append(("tx_sent", t_vo7 + d7 - 0.6))
    sfx_cues.append(("error_buzz", t_vo7 + d7 + 0.4))

    s02_end = t_vo7 + d7 + 2.4
    timeline["s02"] = {
        "id": "ep04-s02-golden-frames",
        "start": round(s02_start, 3),
        "duration": round(s02_end - s02_start, 3),
        "cues": {
            "frame1_fire": round(t_vo4 + 0.4 - s02_start, 3),
            "flash_2305": round(t_vo4 + 3.0 - s02_start, 3),
            "frame2_fire": round(t_vo5 + 0.4 - s02_start, 3),
            "frame3_fire": round(t_vo6 + 0.4 - s02_start, 3),
            "loss_89_ask": round(t_vo7 + 2.4 - s02_start, 3),
            "frame4_enter": round(t_vo7 + d7 - 0.6 - s02_start, 3),
            "permanent_close": round(t_vo7 + d7 + 0.4 - s02_start, 3),
        },
    }

    # ============ S3: ep04_s03_warm_closure ============
    t = s02_end
    s03_start = t
    sfx_cues.append(("warm_chord", t + 0.4))
    t_vo8 = t + 0.9
    d8 = len(clips["ep04_vo_08"]) / SR
    events.append({"id": "ep04_vo_08", "start": t_vo8, "end": t_vo8 + d8})

    t_vo9 = t_vo8 + d8 + 1.0
    d9 = len(clips["ep04_vo_09"]) / SR
    events.append({"id": "ep04_vo_09", "start": t_vo9, "end": t_vo9 + d9})
    sfx_cues.append(("claude_ping", t_vo9 + 0.4))

    t_vo10 = t_vo9 + d9 + 1.0
    d10 = len(clips["ep04_vo_10"]) / SR
    events.append({"id": "ep04_vo_10", "start": t_vo10, "end": t_vo10 + d10})
    sfx_cues.append(("tick", t_vo10 + d10 - 1.5))

    s03_end = t_vo10 + d10 + 2.2
    timeline["s03"] = {
        "id": "ep04-s03-warm-closure",
        "start": round(s03_start, 3),
        "duration": round(s03_end - s03_start, 3),
        "cues": {
            "final_diff_green": 0.5,
            "claude_privacy_note": round(t_vo9 + 0.4 - s03_start, 3),
            "book_p88_warm": round(t_vo10 - 0.2 - s03_start, 3),
            "book_endpage_flip": round(t_vo10 + d10 - 1.6 - s03_start, 3),
        },
    }

    # ============ S4: ep04_s04_plus_1095 ============
    t = s03_end
    s04_start = t
    t_purple = t + 2.0
    sfx_cues.append(("purple_handshake", t_purple))
    t_vo11 = t + 0.9
    d11 = len(clips["ep04_vo_11"]) / SR
    events.append({"id": "ep04_vo_11", "start": t_vo11, "end": t_vo11 + d11})

    t_vo12 = t_vo11 + d11 + 1.0
    d12 = len(clips["ep04_vo_12"]) / SR
    events.append({"id": "ep04_vo_12", "start": t_vo12, "end": t_vo12 + d12})
    sfx_cues.append(("sub_hit", t_vo12 + d12 - 1.4))

    t_vo13 = t_vo12 + d12 + 1.1
    d13 = len(clips["ep04_vo_13"]) / SR
    events.append({"id": "ep04_vo_13", "start": t_vo13, "end": t_vo13 + d13})
    sfx_cues.append(("echo_ding", t_vo13 + 0.4))
    sfx_cues.append(("tx_sent", t_vo13 + d13 - 2.2))

    t_vo14 = t_vo13 + d13 + 1.1
    d14 = len(clips["ep04_vo_14"]) / SR
    events.append({"id": "ep04_vo_14", "start": t_vo14, "end": t_vo14 + d14})
    sfx_cues.append(("sub_hit", t_vo14 + d14 + 0.2))

    s04_end = t_vo14 + d14 + 5.2
    timeline["s04"] = {
        "id": "ep04-s04-plus-1095",
        "start": round(s04_start, 3),
        "duration": round(s04_end - s04_start, 3),
        "cues": {
            "purple_log_card": round(t_purple - s04_start, 3),
            "plus_1095_reveal": round(t_vo12 + d12 - 2.2 - s04_start, 3),
            "echo_9014_wake": round(t_vo13 + 0.4 - s04_start, 3),
            "archive_2029_card": round(t_vo13 + d13 - 2.2 - s04_start, 3),
            "claude_final_line": round(t_vo14 + 1.2 - s04_start, 3),
            "series_title_card": round(t_vo14 + d14 + 0.3 - s04_start, 3),
        },
    }

    total_dur = round(s04_end, 3)
    line_map = {item["id"]: item["text"] for item in VO_LINES}
    for ev in events:
        subtitles.extend(split_subtitle_chunks(line_map[ev["id"]], ev["start"], ev["end"]))

    mute_windows = [
        (t_vo14 + d14 - 0.1, total_dur),
    ]
    finalize_master("ep04", total_dur, events, clips, sfx_cues, timeline, subtitles, mute_windows, mood="urgent_to_luminous_to_scifi")


if __name__ == "__main__":
    main()
