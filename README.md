# AI Animation Studio (`ai-animation-studio`)

存放一起制作的 AI 驱动 HTML / GSAP / HyperFrames 动画工程源码、剧本设定、视觉素材快照与极速 GPU 渲染管线（**只存剧本、代码与原始素材，不存成品视频文件**，随时可一键复现重渲或复用组件）。

---

## 作品目录

| 项目目录 | 作品名称 | 规格与时长 | 核心技术与亮点 | 状态 |
| :--- | :--- | :--- | :--- | :--- |
| [`echo-1095/`](./echo-1095/) | **《1095 天的回声》第一季（全 4 集）** | 1920×1080 · 30fps · 18m 24s | 单 DOM 零跳变桌面 POV、拟真贝塞尔手腕鼠标、搜狗拼音实时打字机、三段式全图去雾→大屏超分 OCR、10×10 蒙特卡洛仿真、3D GIS + 10kV 电路解析图、毫秒级脉冲窗倒计时 | ✅ 已发布 `v1.0-echo-1095-s1` |

---

## 可复用核心资产（位于 `echo-1095/`）

- **动画与交互引擎**：[`echo-1095/assets/shared/v7_engine.js`](./echo-1095/assets/shared/v7_engine.js) + [`stage_v7.css`](./echo-1095/assets/shared/stage_v7.css)
  - Fitts 非对称加减速贝塞尔弧线鼠标（`V7.createCursor`）
  - 搜狗拼音逐键拼写选词打字机（`V7.addPinyinTyping`）与跨窗口 `Ctrl+C / Ctrl+V` 模拟（`V7.addCopyPasteToPhone`）
  - 照片查看器平滑放大/退回（`V7.addPhotoZoom` / `V7.addPhotoZoomOut`）
  - 视觉取证动画模块：三段式超分、ELA/PRNU 波形锁定、Viterbi 乱码解码、10×10 蒙特卡洛方阵、实时脉冲窗扫描计时器
- **满载无降质 GPU 渲染管线**：[`echo-1095/scripts/render_turbo.py`](./echo-1095/scripts/render_turbo.py) + [`render_turbo.mjs`](./echo-1095/scripts/render_turbo.mjs)
  - `12× GPU Chrome` 暖舰队 + `8× 零拷贝 CUDA NVENC`（`mjpeg_cuvid → h264_nvenc`，`q=97`、`CQ=14`、`p4/HQ/High`）
  - 全 4 集 33,120 帧（18m 24s）在 9800X3D + RTX 5070 上实测约 **107 秒** 渲染完成（`~309 eff fps`）
- **制作圣经与质检脚本**：[`echo-1095/docs/PRODUCTION_BIBLE.md`](./echo-1095/docs/PRODUCTION_BIBLE.md)、逐字审计脚本 `audit_*.py`

---

## 快速复现与同步

### 1. 重建《1095 天的回声》全 4 集音频并满载重渲

```powershell
cd echo-1095
# 1) 文本逐字与逻辑审计
python scripts/audit_ep01_v7_text.py
python scripts/audit_ep_text.py ep02
python scripts/audit_ep_text.py ep03
python scripts/audit_ep_text.py ep04

# 2) 秒级重建 4 集混音母带 WAV
python scripts/build_audio_ep01_v7.py
python scripts/build_audio_ep.py ep02
python scripts/build_audio_ep.py ep03
python scripts/build_audio_ep.py ep04

# 3) 暖舰队满载渲染全 4 集并拼接合集
python scripts/render_turbo.py --all --cache
python scripts/finalize_series.py
```

### 2. 将本地独立工程快照同步到本云端仓库

```powershell
# 从本地独立工程仓库拉取最新提交到同名子目录，并可选推送到 GitHub
python sync_project.py echo-1095 --source e:\temp\echo-1095 --push
```

---

## 致谢与素材声明

- 字体：`Noto Sans SC`、`Noto Serif SC`（SIL Open Font License 1.1）、`Cascadia Mono`（SIL OFL）
- 配乐：含 Scott Buckley / Kevin MacLeod（CC-BY 4.0）等公开配乐及个人回顾参考音轨，仅供学习与个人创作存档使用。
