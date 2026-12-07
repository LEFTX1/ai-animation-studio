import json
import subprocess
from pathlib import Path

out = Path(r"e:\temp\echo-1095\out")
mapping = [
    ("_new_ep01.mp4", "1095天的回声_第1集_第88页的蓝黑小猫.mp4"),
    ("_new_ep02.mp4", "1095天的回声_第2集_书脊里的三年物证.mp4"),
    ("_new_ep03.mp4", "1095天的回声_第3集_乱码里的最后一句话.mp4"),
    ("_new_ep04.mp4", "1095天的回声_第4集_6分钟60个字与+1095天.mp4"),
]
locked = []
final_eps = []

def replace_or_unlock(src: Path, dst: Path) -> bool:
    try:
        src.replace(dst)
        return True
    except PermissionError:
        r = subprocess.run(["fdel", "replace", str(src), str(dst), "--no-kill", "--json"], capture_output=True, text=True)
        if r.returncode == 0 and dst.exists() and not src.exists():
            print("UNLOCKED_AND_REPLACED (fdel):", dst.name)
            return True
        return False


for tmp_name, dst_name in mapping:
    src = out / tmp_name
    dst = out / dst_name
    alt_name = dst_name.replace(".mp4", "_精修版.mp4")
    alt = out / alt_name
    if src.exists():
        if replace_or_unlock(src, dst):
            print("REPLACED:", dst_name)
            if alt.exists():
                subprocess.run(["fdel", "delete", str(alt), "--no-kill", "--permanent", "--json"], capture_output=True)
            final_eps.append(dst_name)
        else:
            src.replace(alt)
            print("LOCKED_BY_PLAYER -> SAVED AS:", alt_name)
            locked.append((dst_name, alt_name))
            final_eps.append(alt_name)
    elif alt.exists():
        try:
            alt.replace(dst)
            print("PROMOTED_ALT -> REPLACED:", dst_name)
            final_eps.append(dst_name)
        except PermissionError:
            print("KEEPING_LATEST_ALT (DST LOCKED):", alt_name)
            locked.append((dst_name, alt_name))
            final_eps.append(alt_name)
    elif dst.exists():
        print("KEEPING_EXISTING:", dst_name)
        final_eps.append(dst_name)
    else:
        raise FileNotFoundError(f"Missing {src} and {dst}")

concat_txt = out / "_concat_tmp.txt"
lines = [f"file '{(out / name).as_posix()}'" for name in final_eps]
concat_txt.write_text("\n".join(lines), encoding="utf-8")

tmp_full = out / "_new_full.mp4"
cmd = [
    "ffmpeg", "-y", "-f", "concat", "-safe", "0",
    "-i", str(concat_txt), "-c", "copy", "-movflags", "+faststart", str(tmp_full),
]
res = subprocess.run(cmd, capture_output=True, text=True)
concat_txt.unlink(missing_ok=True)
if res.returncode != 0:
    print("FFMPEG_ERR:", res.stderr[-800:])
    raise SystemExit(1)

full_dst = out / "1095天的回声_第一季全4集合集.mp4"
alt_full = out / "1095天的回声_第一季全4集合集_精修版.mp4"
if replace_or_unlock(tmp_full, full_dst):
    print("REPLACED_FULL:", full_dst.name)
    if alt_full.exists():
        subprocess.run(["fdel", "delete", str(alt_full), "--no-kill", "--permanent", "--json"], capture_output=True)
else:
    tmp_full.replace(alt_full)
    print("LOCKED_FULL -> SAVED AS:", alt_full.name)
    locked.append((full_dst.name, alt_full.name))

print("=== FINAL OUT DIRECTORY VERIFICATION ===")
for p in sorted(out.glob("*.mp4")):
    pr = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration,size",
            "-show_entries", "stream=codec_type,codec_name,width,height",
            "-of", "json", str(p),
        ],
        capture_output=True,
        text=True,
    )
    d = json.loads(pr.stdout)
    dur = float(d["format"]["duration"])
    mb = int(d["format"]["size"]) / (1024 * 1024)
    m, s = divmod(dur, 60)
    print(f"{p.name} | {int(m)}m {s:04.1f}s | {mb:.1f} MB | streams={len(d['streams'])}")
print("LOCKED_LIST:", locked)
