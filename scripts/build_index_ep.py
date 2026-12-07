import json
import sys
from pathlib import Path

ROOT = Path(r"e:\temp\echo-1095")
ep = sys.argv[1] if len(sys.argv) > 1 else "ep02"
manifest = json.loads((ROOT / f"assets/audio/{ep}_manifest.json").read_text(encoding="utf-8"))
total = manifest["total_duration"]

titles = {
    "ep02": "1095 天的回声 · 第二集《书脊里的三年物证》",
    "ep03": "1095 天的回声 · 第三集《乱码里的最后一句话》",
    "ep04": "1095 天的回声 · 最终章《6 分钟，60 个字，与 +1095 天》",
    "s2_ep01": "1095 天的回声 · S2第1集《138-0517-7942》",
    "s2_ep02": "1095 天的回声 · S2第2集《第一道锁》",
    "s2_ep03": "1095 天的回声 · S2第3集《提前一秒的答案》",
    "s2_ep04": "1095 天的回声 · S2第4集《B3-88 与小猫拐弯》",
    "s2_ep05": "1095 天的回声 · S2第5集《上游的锚点》",
}

is_s2 = ep.startswith("s2_")
extra_head = (
    '\n    <script src="assets/shared/s2_engine.js"></script>\n    <link rel="stylesheet" href="assets/shared/stage_s2.css" />'
    if is_s2
    else ""
)

html = f"""<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>{titles.get(ep, ep)}</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <script src="assets/shared/v7_engine.js"></script>
    <link rel="stylesheet" href="assets/shared/stage_v7.css" />{extra_head}
    <style>
      html, body {{
        margin: 0;
        padding: 0;
        width: 1920px;
        height: 1080px;
        overflow: hidden;
        background: #03050a;
      }}
      #root {{
        position: relative;
        width: 100%;
        height: 100%;
        overflow: hidden;
      }}
      .scene-slot {{
        position: absolute;
        inset: 0;
      }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-width="1920"
      data-height="1080"
      data-duration="{total}"
    >
      <div
        id="slot-full"
        class="clip scene-slot"
        data-composition-id="{manifest['id']}"
        data-composition-src="compositions/{manifest['file']}"
        data-start="0"
        data-duration="{total}"
        data-track-index="0"
        data-width="1920"
        data-height="1080"
      ></div>

      <audio
        id="{ep}-master"
        src="{manifest['audio']}"
        data-start="0"
        data-duration="{total}"
        data-track-index="10"
        data-volume="1"
      ></audio>
    </div>

    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        tl.to({{ p: 0 }}, {{ p: 1, duration: {total}, ease: "none" }}, 0);
        window.__timelines["main"] = tl;
      }})();
    </script>
  </body>
</html>
"""

(ROOT / "index.html").write_text(html, encoding="utf-8")
archive = ROOT / "scripts" / "index_archive"
archive.mkdir(parents=True, exist_ok=True)
(archive / f"index_{ep}_v2.html").write_text(html, encoding="utf-8")
print(f"Wrote index.html for {ep} | comp={manifest['id']} | total_duration={total}s")
