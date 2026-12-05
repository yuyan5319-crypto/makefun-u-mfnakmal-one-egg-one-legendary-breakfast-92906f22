#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast -- make.fun entry.

Writes the finished breakfast photograph to $MAKEFUN_OUTPUT_DIR/entry.png.

The image is a photograph-style plate built for this bounty: one perfect
sunny-side-up egg on golden sourdough, stretched into a full legendary
breakfast with bacon, avocado, cherry tomatoes and fresh herbs -- everything
a kitchen already holds. The picture ships in this repository as
breakfast.png (a real PNG, 1024x1024, under the 1 MiB gate); this program
only copies it to the output directory, using the standard library alone,
so it runs identically in the grading sandbox with no network and no
third-party packages.
"""

import hashlib
import os
import shutil
import struct
import sys

ASSET = "breakfast.png"
# SHA-256 of breakfast.png as shipped; the program refuses to serve a
# different (e.g. accidentally replaced) asset, so a grading run can never
# silently judge the wrong picture.
ASSET_SHA256 = "46bc4e4abc4f1a989c90e8198ac5ae459c175c9e6301cdab2f0d1cf50a226614"
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def read_png_size(path):
    """Return (width, height) of a PNG by parsing its IHDR chunk."""
    with open(path, "rb") as fh:
        header = fh.read(33)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("asset is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("asset has no PNG IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def verify_asset(path):
    """Check the shipped asset is the exact picture this entry stands for."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    if digest.hexdigest() != ASSET_SHA256:
        raise ValueError("asset checksum mismatch: breakfast.png was modified")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, ASSET)
    if not os.path.isfile(src):
        print(f"missing asset: {ASSET}", file=sys.stderr)
        return 1

    try:
        verify_asset(src)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    width, height = read_png_size(src)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print(f"asset too large: {width}x{height}", file=sys.stderr)
        return 1
    if os.path.getsize(src) > MAX_BYTES:
        print("asset exceeds the 1 MiB gate", file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(f"wrote {dst} ({width}x{height}, {os.path.getsize(dst)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
