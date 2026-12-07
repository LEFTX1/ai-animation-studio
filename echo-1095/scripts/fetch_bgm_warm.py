import json
import re
import subprocess
import urllib.request
from pathlib import Path

OUT_DIR = Path(r"e:\temp\echo-1095\assets\audio\bgm")
OUT_DIR.mkdir(parents=True, exist_ok=True)

HDRS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,audio/mpeg,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


def fetch_sb_track(slug: str, out_name: str) -> bool:
    page_url = f"https://www.scottbuckley.com.au/library/{slug}/"
    req = urllib.request.Request(page_url, headers=HDRS)
    html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
    m = re.search(r"https://www\.scottbuckley\.com\.au/library/wp-content/uploads/[^\"'\s<>]+\.mp3", html)
    if not m:
        print("NO MP3 FOUND ON", page_url)
        return False
    mp3_url = m.group(0)
    req2 = urllib.request.Request(mp3_url, headers={**HDRS, "Referer": page_url})
    data = urllib.request.urlopen(req2, timeout=30).read()
    dst = OUT_DIR / out_name
    dst.write_bytes(data)
    pr = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-of", "json", str(dst)],
        capture_output=True, text=True,
    )
    dur = json.loads(pr.stdout)["format"].get("duration") if pr.returncode == 0 else "ERR"
    print(f"OK {out_name}: {len(data) // 1024} KB | dur={dur}s | url={mp3_url}")
    return True


def main() -> None:
    targets = [
        ("felicity", "ep01_felicity.mp3"),
        ("solace", "ep02_solace.mp3"),
        ("ephemera", "ep03_ephemera.mp3"),
        ("growing-up", "ep04_growing_up.mp3"),
        ("passage-of-time", "ep01_passage_of_time.mp3"),
    ]
    for slug, fname in targets:
        try:
            fetch_sb_track(slug, fname)
        except Exception as e:
            print(f"FAIL {slug}: {e}")


if __name__ == "__main__":
    main()
