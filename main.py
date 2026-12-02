"""Burrito Kitten — Cutest Kitten Picture Showdown entry.

Copies the bundled AI-generated kitten picture (entry.png, shipped
alongside this script in the repository) to /output/entry.png, the
path the competition gate reads.

The program uses only the Python standard library, needs no network,
and writes exactly one file: the picture itself, byte for byte.
"""

import os
import shutil
import sys


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    target = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(source):
        print("error: entry.png not found next to main.py", file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(source, target)

    size = os.path.getsize(target)
    print(f"wrote {target} ({size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
