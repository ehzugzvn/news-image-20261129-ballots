#!/usr/bin/env python3
"""Copy-image entry for make.fun news-image-20261129 (variant E, ballots).

The image is pre-rendered in entry.png (see render.py); this program only
copies it to MAKEFUN_OUTPUT_DIR/entry.png. Standard library only.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    # Gate limits for the record: at most 1 MiB, at most 1024x1024.
    size = os.path.getsize(dst)
    if size > 1048576:
        print(f"warning: entry.png is {size} bytes, over the 1 MiB cap",
              file=sys.stderr)
    with open(dst, "rb") as fh:
        magic = fh.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        print("warning: entry.png is not a PNG", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
