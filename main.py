#!/usr/bin/env python3
"""news-20261128-star-chart: copy the pre-rendered star-chart image to the
output directory. Pure standard library; no network, no third-party imports.
Deterministic: the same bytes are copied on every run.
"""
import os
import struct
import sys

MAX_BYTES = 1048576
MAX_DIM = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
IEND = b"\x00\x00\x00\x00IEND\xaeB`\x82"


def validate_png(data):
    """Check the bytes are a whole PNG within the competition limits."""
    if len(data) > MAX_BYTES:
        sys.exit("entry.png exceeds 1 MiB: %d bytes" % len(data))
    if not data.startswith(PNG_MAGIC):
        sys.exit("entry.png is not a PNG")
    if len(data) < 33 or data[12:16] != b"IHDR":
        sys.exit("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIM or height > MAX_DIM:
        sys.exit("entry.png is %dx%d, over the 1024x1024 limit"
                 % (width, height))
    if not data.endswith(IEND):
        sys.exit("entry.png is truncated (no IEND trailer)")
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(src, "rb") as f:
        data = f.read()
    width, height = validate_png(data)
    dst = os.path.join(out_dir, "entry.png")
    with open(dst, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (dst, len(data), width, height))


if __name__ == "__main__":
    main()
