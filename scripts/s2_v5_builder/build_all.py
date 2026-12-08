import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_ep01 import build_ep01
from gen_ep02 import build_ep02
from gen_ep03 import build_ep03
from gen_ep04 import build_ep04
from gen_ep05 import build_ep05


def main() -> None:
    build_ep01()
    build_ep02()
    build_ep03()
    build_ep04()
    build_ep05()
    print("ALL 5 SEASON 2 v5.0 COMPOSITIONS BUILT!")


if __name__ == "__main__":
    main()
