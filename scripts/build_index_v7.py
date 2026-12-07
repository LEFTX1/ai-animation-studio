import json
from pathlib import Path

ROOT = Path(r"e:\temp\echo-1095")
manifest = json.loads((ROOT / "assets/audio/ep01_v7_manifest.json").read_text(encoding="utf-8"))
total = manifest["total_duration"]

html = f"""<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>1095 天的回声 · 第一集 v7（单镜连贯版）</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <script src="assets/shared/v7_engine.js"></script>
    <link rel="stylesheet" href="assets/shared/stage_v7.css" />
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
        id="ep01-v7-master"
        src="assets/audio/ep01_v7_master.wav"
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
(archive / "index_ep01_v7.html").write_text(html, encoding="utf-8")
print(f"Wrote v7 index.html cleanly | total_duration={total}s")
