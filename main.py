"""Burrito Kitten — Cutest Kitten Picture Showdown entry.

Copies the bundled AI-generated kitten picture (entry.png, shipped
alongside this script in the repository) to /output/entry.png, the
path the competition gate reads.

The program uses only the Python standard library, needs no network,
and writes exactly one file: the picture itself, byte for byte.
"""

import os
import struct
import sys
import tempfile

MAX_SIZE = 1_048_576  # 1 MiB gate limit
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def validate_png(path: str) -> int:
    """Check PNG signature, IHDR dimensions and size; return file size."""
    size = os.path.getsize(path)
    if size > MAX_SIZE:
        raise ValueError(
            f"entry.png is {size} bytes, over the {MAX_SIZE} byte limit"
        )
    with open(path, "rb") as f:
        header = f.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a valid PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("entry.png is missing its IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"entry.png is {width}x{height}, expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    return size


def copy_atomically(source: str, target: str) -> None:
    """Copy via a temp file in the target dir, then rename into place."""
    out_dir = os.path.dirname(target)
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as dst, open(source, "rb") as src:
            while True:
                chunk = src.read(65536)
                if not chunk:
                    break
                dst.write(chunk)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    target = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(source):
        print("error: entry.png not found next to main.py", file=sys.stderr)
        return 1

    try:
        size = validate_png(source)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    try:
        os.makedirs(out_dir, exist_ok=True)
        copy_atomically(source, target)
    except OSError as exc:
        print(f"error: could not write {target}: {exc}", file=sys.stderr)
        return 1

    print(f"wrote {target} ({size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
