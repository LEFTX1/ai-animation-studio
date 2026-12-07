---
description: "《1095 天的回声》（echo-1095）系列级专属制作规范与剧情/资产红线。"
---

# 《1095 天的回声》（`echo-1095`）系列级 Rule

> **继承关系**：本文件为本系列专属规范，与全局通用规范 `C:\Users\Administrator\.gemini\config\rules\ai-animation-studio.md` 配套生效。开展复杂改版或制作第二季前，须先读取本目录 `docs/PRODUCTION_BIBLE.md`。

## 一、系列世界观、人物与剧情逻辑红线
1. **核心人物与跨时空机制**：
   - 主角 **周砚**（2026 年，计算机系毕业，搬家翻出三年前摔碎屏旧手机，拔卡连数据线导老照片时连上 Wi-Fi，已停服两年的匿名软件 `Echo` 亮起红点）× 2023 年建筑系大三女生 **苏晚**（时间偏移严格为 `-1095 天`；第一季季终彩蛋触发逆向握手 `+1095 天`，指向 2029 年）。
   - AI 搭档严格仅落款 **`Claude`**（禁写 `Opus`/版本号），性格严谨敏锐、绝不放过协议与事实细微矛盾，由数据矛盾自然驱动查证，绝不开天眼。
2. **第一季关键物理/刑侦闭环（第二季及后续返修不得破坏）**：
   - **Ep1 402 第二方案**：凶手精通水电、燃气与老旧建筑设施；原时间线 5.19 21:40 苏晚遇难，改写后 30 分钟内 3 号宿舍楼校外分支箱精准跳闸调离至无物业老周转楼 402，外墙燃气热水器排烟风帽被建筑防尘膜堵死致无色无味一氧化碳中毒（全程无需进楼道，零监控零闯入，警方按意外结案）。
   - **Ep2 书脊邮寄与 3.2GB 追凶**：必须按「2026 公开档案碰壁 → 真实询问苏晚由其亲口吐露 5.10 桥梁作业/测绘原图/私信 → 58% 丢包下 3.2GB 传输 1% 中断 → AI 从第 88 页小猫生发《城市管网图志》`TU99-041` 书脊封存 Micro-SD 卡」顺推，锁定真凶 **程峰**。
   - **Ep3 百万级仿真与 10kV 电路破局**：5.19 21:40 刷出 21:55 2023 周砚踏入酸蚀破损主缆漏电通道身亡；110/95598 因内涝延误 28 分钟；64% 丢包下以 `N = 1,000,000` 百万级蒙特卡洛并行仿真（Retina `<canvas>` 3,400 簇二维相空间云 + 48 柱连续 PDF 曲线 + 大数定律 95% 置信带收敛曲线）推演出重连存活仅 `4.70%`（47,012 次）vs `95.30%`（952,988 次）永久熔断；周砚放弃重连、查其 2026 考研上岸建筑老八校后强装轻松道别；苏晚察觉异常赶赴北口干地拦人，21:54 喊不住南口戴耳机的周砚，用湿伞柄强挑 2 号箱急停闸引发短路断电救下周砚，自己在**市一院老院区神经重症科昏迷三年**；后半集用 **3D 实景街区 GIS + 专业 10kV 单母线电路图**（`QF-104` 耦合市一院抢救室 vs `95598` 仅断 `0.4kV` 开关 `QF-02`）拦下黑电网并主动给出合法零伤亡双通道。
   - **Ep4 脉冲窗破局与 +1095 彩蛋**：67% 丢包下 6 分钟 4 次清澈脉冲窗发完短帧 + 第 88 页留联收尾，桌面末页手写蓝黑钢笔电话号 `138 - 0517 - 7942` 显现后，USB 数据线指示灯亮起捕获 `+1095 天`（2029.05.16）逆向握手。

## 二、系列专属界面、禁词与引擎约定
3. **本系列核心引擎与样式文件**：
   - 共享样式：`assets/shared/stage_v7.css`（继承 `stage_v6.css`）；共享引擎：`assets/shared/v7_engine.js`。
   - 统一 API：`V7.createCursor`、`V7.addAutoScroll`、`V7.addClaudeThinkPill`、`V7.addPhotoZoom`/`V7.addPhotoZoomOut`、`V7.addLedSuperResProcess`、`V7.addMonteCarloAnim`、`V7.addPulseWindowTimer`。
   - `.mono-overlay-v4` 独白锚定底部安全带（`bottom: 20px`、`42px`、`max-width: 1824px`、`text-wrap: balance`，严格 `y ≥ 915px`）。
4. **系列禁词与界面红线**：无 Echo 倒计时器；无 CLI 代码语法（`Bash(`/`WebSearch(`/`SnapshotDiff(`/`IF target_alive_at`）；无 Chrome 手动搜索窗；无虚假失物通告/馆员伏笔/毒药/危化仓横梁等狗血桥段。

## 三、系列专属配乐、审计与构建命令
5. **专属温情 BGM 资产（锚定 Scott Buckley `Felicity` 基调）**：
   - 本地素材：`assets/audio/bgm/` 下 `ep01_felicity.mp3` + `ep01_passage_of_time.mp3`、`ep02_solace.mp3`、`ep03_ephemera.mp3`。
   - 每集片头必须带「前情提要」（`.prologue-screen`）。
6. **常用校验、渲染与同步命令（目录 `e:\temp\echo-1095`）**：
   - 逐字与禁词审计：`python scripts/audit_ep01_v7_text.py` 与 `python scripts/audit_ep_text.py [ep02|ep03|ep04]`
   - 全量 GPU 极速渲染（整体/样式/时长改动必用）：`python scripts/render_turbo.py --ep <epXX> --output out/_new_<epXX>.mp4 --cache` 或 `python scripts/render_turbo.py --all --cache`
   - 孤立单镜头热替换（仅单镜头微调，自动拦截全局 CSS/字体/时长变动与 `>40%` 区间）：`python scripts/render_turbo.py --ep <epXX> --output out/_new_<epXX>.mp4 --patch START:END`
   - 原子替换与全季合集无损拼接：`python scripts/finalize_series.py`（遇占用自动调用 `fdel replace --no-kill`）
   - 同步至多作品云端合集仓库：`python e:\temp\ai-animation-studio\sync_project.py echo-1095 --source e:/temp/echo-1095 --push`
   - QQ 推送（仅用户明确要求时）：目标文件 `e:\temp\echo-1095\out\1095天的回声_第一季全4集合集.mp4`，严格核验聊天对象为「我的手机」。
