import json
from pathlib import Path

root = Path(r"e:\temp\echo-1095")
manifest = json.loads((root / "assets/audio/timeline_manifest.json").read_text(encoding="utf-8"))
subs = json.loads((root / "assets/audio/subtitles.json").read_text(encoding="utf-8"))
total = manifest["total_duration"]
s = manifest["scenes"]

html = f"""<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>1095 天的回声 · 第一集</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <link rel="stylesheet" href="assets/shared/stage.css" />
    <style>
      html, body {{
        margin: 0;
        padding: 0;
        width: 1920px;
        height: 1080px;
        overflow: hidden;
        background: #04060a;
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
      #subtitle-layer {{
        position: absolute;
        left: 0;
        right: 0;
        bottom: 66px;
        display: flex;
        justify-content: center;
        align-items: center;
        pointer-events: none;
        z-index: 500;
      }}
      #subtitle-text {{
        max-width: 1380px;
        padding: 8px 22px;
        border-radius: 10px;
        background: rgba(5, 8, 14, 0.78);
        font-family: "NotoSansSC", sans-serif;
        font-size: 34px;
        font-weight: 600;
        line-height: 1.35;
        color: #ffffff;
        text-shadow: 0 2px 6px rgba(0, 0, 0, 0.95), 0 0 2px rgba(0, 0, 0, 0.95);
        letter-spacing: 0.02em;
        text-align: center;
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
        id="slot-s01"
        class="clip scene-slot"
        data-composition-id="{s['s01']['id']}"
        data-composition-src="compositions/s01_discovery.html"
        data-start="{s['s01']['start']}"
        data-duration="{s['s01']['duration']}"
        data-track-index="0"
        data-width="1920"
        data-height="1080"
      ></div>
      <div
        id="slot-s02"
        class="clip scene-slot"
        data-composition-id="{s['s02']['id']}"
        data-composition-src="compositions/s02_forensics.html"
        data-start="{s['s02']['start']}"
        data-duration="{s['s02']['duration']}"
        data-track-index="0"
        data-width="1920"
        data-height="1080"
      ></div>
      <div
        id="slot-s03"
        class="clip scene-slot"
        data-composition-id="{s['s03']['id']}"
        data-composition-src="compositions/s03_book_cat.html"
        data-start="{s['s03']['start']}"
        data-duration="{s['s03']['duration']}"
        data-track-index="0"
        data-width="1920"
        data-height="1080"
      ></div>
      <div
        id="slot-s04"
        class="clip scene-slot"
        data-composition-id="{s['s04']['id']}"
        data-composition-src="compositions/s04_worldline_diff.html"
        data-start="{s['s04']['start']}"
        data-duration="{s['s04']['duration']}"
        data-track-index="0"
        data-width="1920"
        data-height="1080"
      ></div>

      <div id="subtitle-layer" class="clip" data-start="0" data-duration="{total}" data-track-index="5">
        <div id="subtitle-text"></div>
      </div>

      <audio
        id="ep01-master"
        src="assets/audio/ep01_master.wav"
        data-start="0"
        data-duration="{total}"
        data-track-index="10"
        data-volume="1"
      ></audio>
    </div>

    <script>
      (function () {{
        const SUBS = {json.dumps(subs, ensure_ascii=False)};
        const TOTAL = {total};
        const subEl = document.getElementById("subtitle-text");
        gsap.set(subEl, {{ opacity: 0 }});

        const tl = gsap.timeline({{ paused: true }});
        tl.to({{ p: 0 }}, {{
          p: 1,
          duration: TOTAL,
          ease: "none",
          onUpdate: function () {{
            const t = this.progress() * TOTAL;
            let active = "";
            for (let i = 0; i < SUBS.length; i++) {{
              if (t >= SUBS[i].start && t < SUBS[i].end) {{
                active = SUBS[i].text;
                break;
              }}
            }}
            if (active) {{
              subEl.textContent = active;
              subEl.style.opacity = "1";
            }} else {{
              subEl.textContent = "";
              subEl.style.opacity = "0";
            }}
          }}
        }}, 0);

        window.__timelines["main"] = tl;
      }})();
    </script>
  </body>
</html>
"""

(root / "index.html").write_text(html, encoding="utf-8")
print(f"Wrote index.html cleanly, total_duration={total}")
