"""Publish the catmug picture after checking the bounty gate.

entry.png beside this file is the square picture: a wide-eyed tabby
sitting primly beside a tipped coffee mug, with a trail of coffee
paw prints leading straight to it. This runner verifies the PNG
header, the exact 1024x1024 frame and the 1 MiB cap, copies the
accepted picture into the output folder, and reads the copy back
before reporting.
"""

import os
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_FILE = HERE / "entry.png"
OUTPUT_FOLDER = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
OUTPUT_FILE = OUTPUT_FOLDER / "entry.png"
PNG_MAGIC = bytes((137, 80, 78, 71, 13, 10, 26, 10))
MAX_BYTES = 1_048_576
SIDE = 1024


def gate_problems(blob):
    found = []
    if not blob.startswith(PNG_MAGIC):
        return ["entry.png is not a PNG"]
    if len(blob) > MAX_BYTES:
        found.append(f"entry.png is {len(blob)} bytes, over 1 MiB")
    if len(blob) < 40_000:
        found.append("entry.png is suspiciously small for a real picture")
    width, height = struct.unpack(">II", blob[16:24])
    if (width, height) != (SIDE, SIDE):
        found.append(f"entry.png is {width}x{height}, want {SIDE}x{SIDE}")
    if b"IEND" not in blob[-32:]:
        found.append("entry.png lacks its closing IEND chunk")
    return found


def main():
    blob = SOURCE_FILE.read_bytes()
    problems = gate_problems(blob)
    if problems:
        raise SystemExit("entry rejected: " + "; ".join(problems))
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_bytes(blob)
    if OUTPUT_FILE.read_bytes() != blob:
        raise SystemExit("the published copy differs from entry.png")
    print(f"catmug picture accepted: {len(blob)} bytes, {SIDE}x{SIDE} -> {OUTPUT_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
