# HyperFrames Composition Project

This folder is a [HyperFrames](https://hyperframes.heygen.com) video: HTML, CSS and seekable
animations (GSAP by default) that the `hyperframes` CLI previews in the browser and renders to
MP4.

## Skills — read these first

**Invoke the relevant skill before writing or modifying compositions.** Skills encode framework-specific patterns (e.g., `window.__timelines` registration, `data-*` attribute semantics, shader-compatible CSS rules) that generic web docs don't cover, so compositions written without them break.

**Doing anything with HyperFrames?** Start at `/hyperframes`. Make any video by asking for it; the `/hyperframes` skill carries the contract and the references (each kind of film, story, motion, look, sound, review, captions, overlays). Read it first, especially when there's no project context to orient you.

- `/hyperframes` — read first for any request to make, edit, animate or render a video, motion graphic, captions or overlays. Holds the render contract and the work loop.
- `/hyperframes-cli` — the CLI by job: scaffold, check, look at frames, edit the timeline, preview, render, publish, project history.
- `/hyperframes-registry` — ready-made blocks and components installed as editable source. Search it before hand-building any named visual.
- `/media-use` — get or make any media (music, sound effects, images, voiceover, avatar and generated video, transcripts, cutouts, colour grades) and mix placed audio.
- `/reverse-any-video` — rebuild any video file as an editable HyperFrames project and check it against the original frame by frame (HyperFrames Pro).
- `/style-sampling` — make a new episode on your topic in one of five proven styles (HyperFrames Pro).
- `/figma` — bring a Figma design, frame, logo or brand into a video.
- `/slideshow` — a presentation or pitch deck. Output is a navigable deck, not a rendered MP4.
- `/remotion-to-hyperframes` — bring existing video code or footage into HyperFrames (Remotion first; also Motion Canvas, Lottie, Three.js, canvas, or renders from other tools) and verify it frame by frame against the original.

**Changing how real footage or images look or reveal?** Load `/media-use` and read its `references/media-treatments.md` before editing, even when the request only says dark, flat, boring, retro, private, or “make the reveal cooler.” It governs how footage is treated, never whether media may be used. Use canonical media treatments and seek-safe motion; do not improvise equivalent CSS/SVG filters or overlays.

> **Tailwind v4 projects** (`hyperframes init --tailwind`): see `hyperframes-cli/references/init-and-scaffold.md` (Tailwind).

> Follow the loaded skill’s launcher instructions for every CLI command below.
>
> **Using a HyperFrames plugin?** Load skills from that installed bundle and follow
> its `hyperframes/references/plugin-installation.md` execution rules. The person updates
> the plugin through its plugin manager; the standalone commands below do not apply.
>
> **Standalone skill missing or stale?** Installing and updating skills is the person's step:
> tell them which skill is missing or stale, and do not run the install yourself. For the user:
> `npx hyperframes skills update <name>` installs/refreshes that skill, and bare
> `npx hyperframes skills update` refreshes the core set plus everything already installed —
> neither pulls the full set. Newly installed skills load in a new agent session.

## Commands

```bash
npm run dev          # human-operated foreground preview (blocks until stopped)
npx hyperframes preview --background  # agent-safe persistent Studio preview
npx hyperframes preview --status      # verify the persistent preview is listening
npx hyperframes preview --stop        # stop it when review is finished
npx hyperframes memory --json         # what the person asked agents to remember, on every project
npm run check        # lint + runtime + layout + motion + contrast (one command)
npx hyperframes snapshot --at 1,3,5  # PNG frames at those seconds, to look at before rendering
npm run render       # render to MP4
npm run share        # share a rendered video for review and get a link
npx hyperframes lint --verbose  # include info-level findings
npx hyperframes lint --json     # machine-readable output for CI
npx hyperframes docs <topic> # reference docs in terminal
```

> **Agents must use `npx hyperframes preview --background` for Studio handoff.** It opens
> Studio the first time for this folder; after that, give the person the link. Do not rely
> on a shell/tool `run_in_background` wrapper around `npm run dev`: that foreground process
> remains owned by the invoking session and can disappear while the browser stays open,
> leaving refreshes at `ERR_CONNECTION_TIMED_OUT`. Verify with `preview --status`. The desktop
> app can't edit the project while this preview runs, so `npx hyperframes open` stops it first.
> If you hand the project to the app another way, run `preview --stop` before you do. Otherwise keep it
> alive through review, and stop it explicitly with `preview --stop` afterward.

> **Back from the desktop app.** Once this project was opened in the HyperFrames desktop app, run `npx hyperframes catch-up` before your next change here: it lists what the person asked Framey in the app and which files changed since.

> **Pinned CLI version.** These scripts pin an exact `hyperframes@X.Y.Z` so this project re-renders identically over time. Weeks later that pin lags fixes shipped since. With standalone skills, run the installed launcher with `--cli-version latest upgrade --project . --check` to see the delta. Repeat without `--check` to rewrite the pins. Plugin workflows keep their bundled CLI.

## Documentation

**For quick reference**, use the local CLI docs command (no network required):

```bash
npx hyperframes docs <topic>
```

Topics: `data-attributes`, `gsap`, `compositions`, `rendering`, `examples`, `troubleshooting`

**For full documentation**, discover pages via the machine-readable index — do NOT guess URLs:

```
https://hyperframes.heygen.com/llms.txt
```

## Project Structure

- `index.html` — main composition (root timeline)
- `compositions/` — sub-compositions referenced via `data-composition-src`
- `meta.json` — project metadata (id, name)
- `transcript.json` — whisper word-level transcript (if generated)

## Linting — ALWAYS RUN AFTER CHANGES

After creating or editing any `.html` composition, **always** run the full check before considering the task complete:

```bash
npm run check
```

Fix all errors before presenting the result. Warnings should be reviewed before rendering.

Then look at what you changed: `npx hyperframes snapshot --at <seconds>` (or `--range START,END`, `--composition <id>`) at the moments you edited, and read the frames before you reply. A passing check does not show how it looks.

## Key Rules

1. Every timed element needs `data-start` and a duration. `data-start` is what marks it as timed; `data-track-index` is an optional Studio display lane the render never reads
2. Give timed visual elements `class="clip"`. The framework keys visibility off `data-start`, not the class, but the shared `.clip` CSS is what gives a scene its full-frame box, and `lint` warns without it
3. Register one paused root timeline per composition on `window.__timelines`:
   ```js
   window.__timelines = window.__timelines || {};
   window.__timelines["composition-id"] = gsap.timeline({ paused: true });
   ```
   Scene timelines manually added to this root must not be paused. A paused
   child does not advance when the root is seeked. The runtime activates
   registered composition siblings, not arbitrary nested scene timelines.
4. A video with sound keeps it on the `<video>` (`data-has-audio="true"`, no `muted`). Use a separate `<audio>` for music, voiceover, replacement audio, J/L cuts, or audio detached in Studio. Silent footage and b-roll: `muted`.
5. Sub-compositions use `data-composition-src="compositions/file.html"` to reference other HTML files
6. Only deterministic logic — no `Date.now()`, no `Math.random()`, no network fetches

---

## 《1095 天的回声》（echo-1095）核心创作与交付红线（最高优先级）

> 每次续写、改稿、修 Bug 或制作第 2–4 集前，**必须先读取** `docs/PRODUCTION_BIBLE.md`（完整四集设定、剧本与资产索引）。以下铁律严禁在任何情况下违背：

1. **单 DOM 零跳变连续会话**：一整集桌面 POV 必须在**单一不断裂 DOM**内完成（`overflow-y: auto` + `.echo-chat-scroll { margin-top: auto }` + 主轴 `V7.addAutoScroll`），严禁拆成多个子场景拼接导致切镜时清空消息、顶栏突变或双聊天框突兀回滑。
2. **拟真手腕弧线鼠标引擎**：全片共用唯一 `V7.createCursor` 确定性主调度（三次贝塞尔弧线 + $C^\infty$ 连续 Fitts 非对称加减速 + 微幅手部摆动与长距微过冲；滑块拖拽用 `easeMode: "power2.inOut"`），严禁直线机械移动或跨镜瞬移。
3. **输入框与发出气泡 100% 逐字完全一致**：镜头内发出的**每一条** Echo / Claude 消息都必须真实打字且与发出气泡逐字 100% 相同（零缩写、零吃字、零跳过打字直接弹窗）。改完必跑 `python scripts/audit_ep01_v7_text.py` 硬校验。
4. **视觉小说式真实对话节奏**：严禁一秒连弹多条对话赶剧情；必须走「来信 → 主角停顿阅读 → 移动鼠标真实输入 → 发送 → 对方正在输入… → 对方回复 → 留足阅读停顿」。
5. **参考视频（`BV1hMkWzVEXW`）式 AI 思考与说话**：
   - 思考栏**只显示状态与秒数**（`✳ 正在思考 · X.Xs` → `✳ 已思考 N 秒 ›`，使用 `V7.addClaudeThinkPill`），**禁止**在思考框内写思考链路段落文字。
   - 所有分析与反馈整理成**一句一句直接对用户说的话**，自然穿插在工具处理的前与后。
6. **必须演出 AI「怎么得出结论的处理过程」**：严禁只贴静态图 + 写死数字！图像放大必须演出「锁定 ROI → 放大模糊原图 → 扫描线渐进反卷积清晰到人眼直接认出字样 → OCR 框定」；取证/追踪必须演出真实的测量射线、OpenCV ELA 高通残差扫描、PRNU 波形相位对齐或路由数据包回滚动画。
7. **刑侦与物理逻辑严密**：402 第二方案统一为「3 号宿舍楼 30 分钟后精准故障调离 → 无外窗老旧公寓 402 隔断间燃气泄漏一氧化碳中毒 + 门从外面卡死」，严禁再出现「宿舍反锁窒息」等物理硬伤；凶手画像为「极懂水电、燃气与老旧建筑设施」。
8. **禁词与界面铁律**：底部模型名严格仅显示 `Claude`（零 `Opus`/`Sonnet`/版本号）；零 Echo 倒计时器（仅被动时间戳与 `对方正在输入…`）；零开发者命令行语法（`Bash(`/`WebSearch(`/`SnapshotDiff(`/`IF target_alive_at`）；零 Chrome 手动搜索窗（搜索由 AI 工具完成并内嵌卡片）。
9. **每集专属温情电影级 BGM（严禁阴间恐怖片风！）+ 片头前情提要**：
   - 音乐基调锚定 **Scott Buckley `Felicity` 式温情清澈钢琴弦乐**，**严禁**阴森恐怖片配乐；本地已持久化 `ep01_felicity.mp3` + `ep01_passage_of_time.mp3`、`ep02_solace.mp3`、`ep03_ephemera.mp3`，严禁廉价合成音效与 `loudnorm`，5.20 断联处抽空静默留白。
   - 每集开篇必须包含**前情提要 / 背景交代**（Ep1 开场交代搬家翻出三年前碎屏旧手机、拔卡插数据线导老照片、连上 Wi-Fi 后停服两年的 Echo 突然亮红点），自然淡入桌面 POV。
10. **RTX 5070 加速渲染规范**：默认使用 `python scripts/render_fast.py --output out/echo1095_epXX_vN.mp4`（已固化最优配置 `PRODUCER_WINDOWS_BEGINFRAME=true` + `--gpu` NVENC + `--workers 6`；迭代区间预览加 `--preview --start S --end E`）。**绝不覆盖旧版正在播放的 MP4**，版本号递增。
11. **交付前完整审片硬门槛**：必须全部跑通 ① 文本/逐字/禁词脚本审计；② `hyperframes check` 全部 7 项 `err=0`；③ 渲染后必须抽取全片等距总览图 + 工具处理过程连帧 + 发送前/发送后对照帧，逐张用 `read_file` 肉眼核验无误后方可交付。

