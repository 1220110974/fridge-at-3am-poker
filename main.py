#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

Entry for the make.fun bounty of the same name. The program writes one
image to /output/entry.png: the inside of a fridge at 3 a.m., where
the food is living its secret night life.

The picture tells one joke that reads at thumbnail size. On a cracker
used as a poker table, with peas for chips, a wedge of cheese is
caught cheating -- an extra card hidden behind its back, guilt all
over its face -- while the egg, the pickle and the strawberry stare
at their hands. A milk carton stands guard at the open door, scanning
the dark kitchen, and a slice of cake pretends it was never touched.
The fridge bulb is the only light, so the whole secret game glows
against the night.

The image itself ships in this repository as fridge.jpg (1024 by
1024, well under the 1 MiB gate). When make.fun grades the entry it
runs this file once in a sandbox; the file's job is to place a copy
of that image at /output/entry.png -- the gate decides the format
from the file's bytes, not its name -- and to refuse anything that
would fail the gate before copying it.

Run locally:

    python3 main.py

Writes the image to /output/entry.png (or ./output/entry.png when
/output is not writable), and prints where it put it.
"""
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576  # the gate's 1 MiB ceiling
MAX_SIDE = 1024        # the gate's per-side pixel ceiling
SOURCE_NAME = "fridge.jpg"


def jpeg_size(data: bytes) -> tuple:
    """Read (width, height) from a JPEG's start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("source image is not a JPEG")
    pos = 2
    while pos + 9 < len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG segment marker")
        marker = data[pos + 1]
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        # SOF0/SOF1/SOF2 carry the frame dimensions.
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        pos += 2 + length
    raise ValueError("no start-of-frame segment in JPEG")


def check_image(path: str) -> None:
    """Refuse anything the gate would refuse: oversize or over-wide."""
    with open(path, "rb") as f:
        data = f.read()
    if len(data) > MAX_BYTES:
        raise ValueError(
            f"image is {len(data)} bytes, over the {MAX_BYTES} limit"
        )
    width, height = jpeg_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(
            f"image is {width}x{height}, over the {MAX_SIDE} side limit"
        )


def write_entry(out_dir: str, source: str) -> str:
    """Copy the image to entry.png under out_dir; return the full path."""
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, out_path)
    # The grader reads the output as another user: keep it world-readable.
    os.chmod(out_path, 0o644)
    return out_path


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)
    check_image(source)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        out_path = write_entry(out_dir, source)
    except OSError:
        # Local fallback: /output is not writable outside the sandbox.
        out_path = write_entry(os.path.join(here, "output"), source)
    size = os.path.getsize(out_path)
    print(f"Wrote {size} byte image to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
