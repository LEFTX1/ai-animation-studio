import asyncio
from audio_common import SR, finalize_master, load_vo_clips, split_subtitle_chunks, synth_lines

VO_LINES = [
    # Scene 1: ep03_s01_farewell (场 3-1: 周砚的沉默赴死，与 Claude 的边界尊重)
    {
        "id": "ep03_vo_01",
        "scene": "s01",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+2%",
        "pitch": "-2Hz",
        "text": "桌面几乎已经灰掉一半。因为重症监护室里的我还在靠呼吸机撑着，二零二六年才暂时没有彻底消失。",
    },
    {
        "id": "ep03_vo_02",
        "scene": "s01",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+1%",
        "pitch": "-3Hz",
        "text": "我把光标悬在重新匹配按钮上。Claude 算出了冷静的数学现实：丢包率百分之四十一，再按一次，有近七成概率彻底断联，把程峰放回五月十六日。",
    },
    {
        "id": "ep03_vo_03",
        "scene": "s01",
        "voice": "zh-CN-YunxiNeural",
        "rate": "-2%",
        "pitch": "-3Hz",
        "text": "而只要我不按，苏晚就能百分百活下来。我移开鼠标，在输入框里轻声告别：程峰抓住了，以后没人能伤害你了，再见。",
    },
    {
        "id": "ep03_vo_04",
        "scene": "s01",
        "voice": "zh-CN-YunxiNeural",
        "rate": "-1%",
        "pitch": "-3Hz",
        "text": "换一条本来就是她替我挡出来的命，很划算。Claude 没有劝我，只是默默把我的笔记加密归档，然后轻声说：左边窗口，她回你了。",
    },
    # Scene 2: ep03_s02_typing_puddle (场 3-2: 零假接口洞察 typing 心跳与水洼蓝黑小猫)
    {
        "id": "ep03_vo_05",
        "scene": "s02",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+2%",
        "pitch": "-2Hz",
        "text": "五月十九日二十二点四十八分，她只回了一句很平淡的话：听说有个大三男生进重症了，好险，你也要好好生活。",
    },
    {
        "id": "ep03_vo_06",
        "scene": "s02",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+4%",
        "pitch": "-2Hz",
        "text": "我正要伸手拔掉数据线，Claude 却罕见地发出一声急促警告：周砚，停手！她在撒谎，她早就认出躺在病房里的人是你了！",
    },
    {
        "id": "ep03_vo_07",
        "scene": "s02",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+3%",
        "pitch": "-2Hz",
        "text": "它没有读取任何不存在的删改记录，只记录了聊天框顶部正在输入状态灯的四次亮灭，整整反复停顿了四十七秒。",
    },
    {
        "id": "ep03_vo_08",
        "scene": "s02",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+2%",
        "pitch": "-2Hz",
        "text": "同时它把当晚救援现场图放大四倍：雨水里摊开着我借走的城市管网图志，第八十八页那只蓝黑小猫旁，正压着写有我名字的校园卡。",
    },
    # Scene 3: ep03_s03_viterbi (场 3-3A: 双向赴死与 41% 残缺字节流维特比解码)
    {
        "id": "ep03_vo_09",
        "scene": "s03",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+3%",
        "pitch": "-2Hz",
        "text": "就在我愣住的五秒里，原本即将消失的二零二六年桌面，竟然在一瞬间全部亮回彩色。可紧接着弹出的两条历史新闻，却让空气跌进冰点。",
    },
    {
        "id": "ep03_vo_10",
        "scene": "s03",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+2%",
        "pitch": "-3Hz",
        "text": "一点十分，她深夜闯进程峰城郊仓库抢出腐蚀剂配方单，我被救活了；两点不到，仓库受潮二次闪爆，她折返帮消防确认漏点，再也没有出来。",
    },
    {
        "id": "ep03_vo_11",
        "scene": "s03",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+4%",
        "pitch": "-2Hz",
        "text": "我崩溃地扑向左边停在满屏方框乱码的手机窗。Claude 立刻启动维特比语义重构，把百分之四十一损坏的十六进制字节，逐字拼回原形。",
    },
    {
        "id": "ep03_vo_12",
        "scene": "s03",
        "voice": "zh-CN-YunxiNeural",
        "rate": "-2%",
        "pitch": "-3Hz",
        "text": "那五条遗言像钉子一样砸在屏幕中央：我看到八十八页的小猫了。配方交到护士手里了。这一次，换你活到二零二六年。",
    },
    # Scene 4: ep03_s04_grid_resolve (场 3-3B: Claude 医院电网底线原则与坚定按下重连)
    {
        "id": "ep03_vo_13",
        "scene": "s04",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+4%",
        "pitch": "-2Hz",
        "text": "我红着眼让 Claude 写脚本黑进二零二三年市政电网，哪怕强行断掉整个南区，管它违不违规，只要救下我们两个人！",
    },
    {
        "id": "ep03_vo_14",
        "scene": "s04",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+1%",
        "pitch": "-2Hz",
        "text": "Claude 第一次直接拒绝了我。不是在背诵安全条款，它弹出供电拓扑图：同一条十千伏支线末端连着妇幼保健院和市一院抢救室。",
    },
    {
        "id": "ep03_vo_15",
        "scene": "s04",
        "voice": "zh-CN-YunxiNeural",
        "rate": "+2%",
        "pitch": "-2Hz",
        "text": "但它已经在公开政务归档里，找到了完全合法且零伤亡的办法。如果准备好赌这最后三成概率，按下重新匹配吧。它说，我在。",
    },
]


def main() -> None:
    print("Synthesizing Ep3 Edge-TTS lines...")
    asyncio.run(synth_lines(VO_LINES, subdir="ep03"))
    clips = load_vo_clips(VO_LINES, subdir="ep03")

    timeline = {}
    events = []
    subtitles = []
    sfx_cues = []

    # ============ S1: ep03_s01_farewell ============
    t = 0.0
    s01_start = t
    t_vo1 = t + 0.8
    d1 = len(clips["ep03_vo_01"]) / SR
    events.append({"id": "ep03_vo_01", "start": t_vo1, "end": t_vo1 + d1})

    t_vo2 = t_vo1 + d1 + 0.8
    d2 = len(clips["ep03_vo_02"]) / SR
    events.append({"id": "ep03_vo_02", "start": t_vo2, "end": t_vo2 + d2})
    sfx_cues.append(("claude_ping", t_vo2 + 1.5))

    t_vo3 = t_vo2 + d2 + 1.0
    d3 = len(clips["ep03_vo_03"]) / SR
    events.append({"id": "ep03_vo_03", "start": t_vo3, "end": t_vo3 + d3})
    sfx_cues.append(("key_burst_14", t_vo3 + 3.0))
    sfx_cues.append(("tx_sent", t_vo3 + d3 - 0.5))

    t_vo4 = t_vo3 + d3 + 1.0
    d4 = len(clips["ep03_vo_04"]) / SR
    events.append({"id": "ep03_vo_04", "start": t_vo4, "end": t_vo4 + d4})
    sfx_cues.append(("claude_ping", t_vo4 + 2.4))
    sfx_cues.append(("echo_ding", t_vo4 + d4 - 0.6))

    s01_end = t_vo4 + d4 + 2.0
    timeline["s01"] = {
        "id": "ep03-s01-farewell",
        "start": round(s01_start, 3),
        "duration": round(s01_end - s01_start, 3),
        "cues": {
            "hover_rematch": round(t_vo2 - 0.2 - s01_start, 3),
            "claude_math": round(t_vo2 + 1.5 - s01_start, 3),
            "type_farewell": round(t_vo3 + 3.0 - s01_start, 3),
            "archive_pack": round(t_vo4 + 2.4 - s01_start, 3),
            "she_replied_cue": round(t_vo4 + d4 - 0.6 - s01_start, 3),
        },
    }

    # ============ S2: ep03_s02_typing_puddle ============
    t = s01_end
    s02_start = t
    sfx_cues.append(("echo_ding", t + 0.5))
    t_vo5 = t + 0.8
    d5 = len(clips["ep03_vo_05"]) / SR
    events.append({"id": "ep03_vo_05", "start": t_vo5, "end": t_vo5 + d5})

    t_alert = t_vo5 + d5 + 0.7
    sfx_cues.append(("claude_alert", t_alert))
    t_vo6 = t_alert + 0.5
    d6 = len(clips["ep03_vo_06"]) / SR
    events.append({"id": "ep03_vo_06", "start": t_vo6, "end": t_vo6 + d6})

    t_vo7 = t_vo6 + d6 + 0.9
    d7 = len(clips["ep03_vo_07"]) / SR
    events.append({"id": "ep03_vo_07", "start": t_vo7, "end": t_vo7 + d7})
    sfx_cues.extend([("tick", t_vo7 + 2.2), ("tick", t_vo7 + 2.8), ("tick", t_vo7 + 3.4), ("tick", t_vo7 + 4.0)])

    t_vo8 = t_vo7 + d7 + 0.9
    d8 = len(clips["ep03_vo_08"]) / SR
    events.append({"id": "ep03_vo_08", "start": t_vo8, "end": t_vo8 + d8})
    sfx_cues.append(("pulse_lock", t_vo8 + 1.5))

    s02_end = t_vo8 + d8 + 2.0
    timeline["s02"] = {
        "id": "ep03-s02-typing-puddle",
        "start": round(s02_start, 3),
        "duration": round(s02_end - s02_start, 3),
        "cues": {
            "casual_reply": 0.5,
            "stop_hand_alert": round(t_alert - s02_start, 3),
            "typing_card": round(t_vo7 + 0.4 - s02_start, 3),
            "puddle_zoom_card": round(t_vo8 + 1.0 - s02_start, 3),
        },
    }

    # ============ S3: ep03_s03_viterbi ============
    t = s02_end
    s03_start = t
    sfx_cues.append(("tx_sent", t + 0.8))
    t_vo9 = t + 0.9
    d9 = len(clips["ep03_vo_09"]) / SR
    events.append({"id": "ep03_vo_09", "start": t_vo9, "end": t_vo9 + d9})
    sfx_cues.append(("tinnitus_swell", t_vo9 + d9 - 1.2))

    t_vo10 = t_vo9 + d9 + 1.0
    d10 = len(clips["ep03_vo_10"]) / SR
    events.append({"id": "ep03_vo_10", "start": t_vo10, "end": t_vo10 + d10})
    sfx_cues.append(("sub_hit", t_vo10 + d10 - 1.4))

    t_vo11 = t_vo10 + d10 + 1.0
    d11 = len(clips["ep03_vo_11"]) / SR
    events.append({"id": "ep03_vo_11", "start": t_vo11, "end": t_vo11 + d11})
    sfx_cues.append(("key_burst_16", t_vo11 + 0.8))
    sfx_cues.append(("claude_ping", t_vo11 + 3.2))

    t_vo12 = t_vo11 + d11 + 1.0
    d12 = len(clips["ep03_vo_12"]) / SR
    events.append({"id": "ep03_vo_12", "start": t_vo12, "end": t_vo12 + d12})
    sfx_cues.extend([
        ("tick", t_vo12 + 1.4),
        ("tick", t_vo12 + 3.1),
        ("sub_hit", t_vo12 + d12 - 1.0),
    ])

    s03_end = t_vo12 + d12 + 2.4
    timeline["s03"] = {
        "id": "ep03-s03-viterbi",
        "start": round(s03_start, 3),
        "duration": round(s03_end - s03_start, 3),
        "cues": {
            "desktop_color_restore": 0.8,
            "diff3_double_news": round(t_vo9 + d9 - 1.0 - s03_start, 3),
            "corrupted_echo": round(t_vo11 + 0.6 - s03_start, 3),
            "viterbi_panel": round(t_vo11 + 3.2 - s03_start, 3),
            "decode_lines": round(t_vo12 + 0.8 - s03_start, 3),
        },
    }

    # ============ S4: ep03_s04_grid_resolve ============
    t = s03_end
    s04_start = t
    sfx_cues.append(("key_burst_16", t + 0.6))
    t_vo13 = t + 0.9
    d13 = len(clips["ep03_vo_13"]) / SR
    events.append({"id": "ep03_vo_13", "start": t_vo13, "end": t_vo13 + d13})

    t_vo14 = t_vo13 + d13 + 0.9
    d14 = len(clips["ep03_vo_14"]) / SR
    events.append({"id": "ep03_vo_14", "start": t_vo14, "end": t_vo14 + d14})
    sfx_cues.append(("claude_alert", t_vo14 + 0.2))

    t_vo15 = t_vo14 + d14 + 0.9
    d15 = len(clips["ep03_vo_15"]) / SR
    events.append({"id": "ep03_vo_15", "start": t_vo15, "end": t_vo15 + d15})
    sfx_cues.append(("claude_ping", t_vo15 + 0.6))

    t_click = t_vo15 + d15 + 0.7
    sfx_cues.append(("mouse_click", t_click))
    sfx_cues.append(("glitch_rip", t_click + 0.25))
    sfx_cues.append(("sub_hit", t_click + 0.55))

    s04_end = t_click + 4.2
    timeline["s04"] = {
        "id": "ep03-s04-grid-resolve",
        "start": round(s04_start, 3),
        "duration": round(s04_end - s04_start, 3),
        "cues": {
            "demand_hack": 0.6,
            "grid_topology_refuse": round(t_vo14 + 0.2 - s04_start, 3),
            "legal_plan_badge": round(t_vo15 + 0.6 - s04_start, 3),
            "decisive_click_rematch": round(t_click - s04_start, 3),
            "end_card": round(t_click + 1.1 - s04_start, 3),
        },
    }

    total_dur = round(s04_end, 3)
    line_map = {item["id"]: item["text"] for item in VO_LINES}
    for ev in events:
        subtitles.extend(split_subtitle_chunks(line_map[ev["id"]], ev["start"], ev["end"]))

    mute_windows = [
        (t_vo12 - 0.2, t_vo12 + d12 + 0.6),
        (t_click + 0.2, total_dur),
    ]
    finalize_master("ep03", total_dur, events, clips, sfx_cues, timeline, subtitles, mute_windows, mood="fragile_piano_minor")


if __name__ == "__main__":
    main()
