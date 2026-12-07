"""Sync a local animation project's Git snapshots into this multi-project studio repo via git subtree.

Examples:
  python sync_project.py echo-1095 --source e:/temp/echo-1095 --push
  python sync_project.py new-show --source e:/temp/new-show --add --push
"""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(cmd: list[str]) -> None:
    print(">>", " ".join(cmd))
    subprocess.run(cmd, cwd=str(ROOT), check=True)


def main() -> int:
    p = argparse.ArgumentParser(description="Sync local animation project Git snapshots into ai-animation-studio")
    p.add_argument("prefix", help="Subdirectory name inside ai-animation-studio (e.g. echo-1095)")
    p.add_argument("--source", required=True, help="Local Git repository path of the animation project")
    p.add_argument("--branch", default="main", help="Source branch to import (default: main)")
    p.add_argument("--add", action="store_true", help="First-time import via git subtree add")
    p.add_argument("--tag", default=None, help="Optional annotated tag to create and push")
    p.add_argument("--push", action="store_true", help="Push main (and tags if set) to origin after sync")
    args = p.parse_args()

    src = Path(args.source).resolve()
    if not (src / ".git").exists():
        print(f"ERROR: Source is not a Git repository: {src}", file=sys.stderr)
        return 1

    action = "add" if (args.add or not (ROOT / args.prefix).exists()) else "pull"
    run(["git", "subtree", action, f"--prefix={args.prefix}", src.as_posix(), args.branch, "-m", f"sync({args.prefix}): update snapshot from local {args.branch}"])

    if args.tag:
        run(["git", "tag", "-a", args.tag, "-m", f"Milestone snapshot {args.tag}"])

    if args.push:
        run(["git", "push", "origin", "main"])
        if args.tag:
            run(["git", "push", "origin", args.tag])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
