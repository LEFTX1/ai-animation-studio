import json
import subprocess
from pathlib import Path

out = Path(r"e:\temp\echo-1095\out")
mapping = [
    ("_new_s2_ep01.mp4", "1095天的回声_S2第1集_未署名的追责单.mp4"),
    ("_new_s2_ep02.mp4", "1095天的回声_S2第2集_互斥的死路.mp4"),
    ("_new_s2_ep03.mp4", "1095天的回声_S2第3集_第88页的小铃铛.mp4"),
    ("_new_s2_ep04.mp4", "1095天的回声_S2第4集_两个时代的我.mp4"),
    ("_new_s2_ep05.mp4", "1095天的回声_S2第5集_四千分之一.mp4"),
]
# Clean up superseded v1/v2.1/v5.0/v6.0 Season 2 episode filenames so only latest v7.0 MP4s stay in out/
obsolete_v1 = [
    "1095天的回声_S2第2集_过拟合的回声.mp4",
    "1095天的回声_S2第2集_第一道锁.mp4",
    "1095天的回声_S2第3集_降维碾压.mp4",
    "1095天的回声_S2第4集_离线盲区.mp4",
    "1095天的回声_S2第4集_B3-88与小猫拐弯.mp4",
    "1095天的回声_S2第1集_138-0517-7942.mp4",
    "1095天的回声_S2第2集_第二道门.mp4",
    "1095天的回声_S2第3集_提前一秒的答案.mp4",
    "1095天的回声_S2第4集_J-0516与折笔.mp4",
    "1095天的回声_S2第5集_上游的锚点.mp4",
    "1095天的回声_S2第1集_来自下游的救命包.mp4",
    "1095天的回声_S2第2集_一毫秒的裂纹.mp4",
    "1095天的回声_S2第3集_向日葵与小钥匙.mp4",
    "1095天的回声_S2第4集_第88页的回声.mp4",
    "1095天的回声_S2第5集_四十一秒与红铜锁.mp4",
]
locked = []
final_eps = []


def replace_or_unlock(src: Path, dst: Path) -> bool:
    try:
        src.replace(dst)
        return True
    except PermissionError:
        r = subprocess.run(
            ["fdel", "replace", str(src), str(dst), "--no-kill", "--json"],
            capture_output=True,
            text=True,
        )
        if r.returncode == 0 and dst.exists() and not src.exists():
            print("UNLOCKED_AND_REPLACED (fdel):", dst.name)
            return True
        return False


for old_name in obsolete_v1:
    old_p = out / old_name
    if old_p.exists():
        subprocess.run(["fdel", "delete", str(old_p), "--no-kill", "--permanent", "--json"], capture_output=True)
        print("REMOVED_OBSOLETE_V1:", old_name)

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
    elif dst.exists():
        print("KEEPING_EXISTING:", dst_name)
        final_eps.append(dst_name)
    else:
        raise FileNotFoundError(f"Missing {src} and {dst}")

concat_txt = out / "_concat_s2_tmp.txt"
lines = [f"file '{(out / name).as_posix()}'" for name in final_eps]
concat_txt.write_text("\n".join(lines), encoding="utf-8")

tmp_full = out / "_new_s2_full.mp4"
cmd = [
    "ffmpeg", "-y", "-f", "concat", "-safe", "0",
    "-i", str(concat_txt), "-c", "copy", "-movflags", "+faststart", str(tmp_full),
]
res = subprocess.run(cmd, capture_output=True, text=True)
concat_txt.unlink(missing_ok=True)
if res.returncode != 0:
    print("FFMPEG_ERR:", res.stderr[-800:])
    raise SystemExit(1)

full_dst = out / "1095天的回声_第二季全5集合集.mp4"
alt_full = out / "1095天的回声_第二季全5集合集_精修版.mp4"
if replace_or_unlock(tmp_full, full_dst):
    print("REPLACED_FULL:", full_dst.name)
    if alt_full.exists():
        subprocess.run(["fdel", "delete", str(alt_full), "--no-kill", "--permanent", "--json"], capture_output=True)
else:
    tmp_full.replace(alt_full)
    print("LOCKED_FULL -> SAVED AS:", alt_full.name)
    locked.append((full_dst.name, alt_full.name))

print("=== SEASON 2 v7.0 FINAL VERIFICATION ===")
verify_names = final_eps + [full_dst.name if full_dst.exists() else alt_full.name]
for name in verify_names:
    p = out / name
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
    print(f"  {p.name} | {int(m)}m {s:04.1f}s | {mb:.1f} MB | streams={len(d['streams'])}")
print("LOCKED_LIST:", locked)
