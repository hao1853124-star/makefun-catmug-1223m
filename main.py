"""Publish the catmug picture after checking the bounty gate.

entry.png beside this file is the square picture: a wide-eyed tabby
sitting primly beside a tipped coffee mug, with a trail of coffee
paw prints leading straight to it. This runner walks the PNG chunk
stream, verifies the IHDR frame (1024x1024), the 1 MiB cap and the
closing IEND chunk, copies the accepted picture into the output
folder, and reads the copy back byte for byte before reporting.
"""

import binascii
import hashlib
import os
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_FILE = HERE / "entry.png"
OUTPUT_FOLDER = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
OUTPUT_FILE = OUTPUT_FOLDER / "entry.png"
PNG_MAGIC = bytes((137, 80, 78, 71, 13, 10, 26, 10))
MAX_BYTES = 1_048_576
MIN_BYTES = 40_000
SIDE = 1024


def iter_chunks(blob):
    """Yield (kind, payload) for each PNG chunk, checking CRCs."""
    offset = len(PNG_MAGIC)
    while offset + 12 <= len(blob):
        (length,) = struct.unpack(">I", blob[offset:offset + 4])
        kind = blob[offset + 4:offset + 8]
        payload = blob[offset + 8:offset + 8 + length]
        if len(payload) != length:
            raise ValueError(f"chunk {kind!r} is truncated")
        (stored_crc,) = struct.unpack(
            ">I", blob[offset + 8 + length:offset + 12 + length])
        if binascii.crc32(kind + payload) & 0xFFFFFFFF != stored_crc:
            raise ValueError(f"chunk {kind!r} fails its CRC check")
        yield kind, payload
        offset += 12 + length
        if kind == b"IEND":
            if offset != len(blob):
                raise ValueError("entry.png has trailing bytes after IEND")
            return
    raise ValueError("the PNG stream ends before its IEND chunk")


def gate_problems(blob):
    found = []
    if not blob.startswith(PNG_MAGIC):
        return ["entry.png is not a PNG"]
    if len(blob) > MAX_BYTES:
        found.append(f"entry.png is {len(blob)} bytes, over 1 MiB")
    if len(blob) < MIN_BYTES:
        found.append("entry.png is suspiciously small for a real picture")
    try:
        chunks = list(iter_chunks(blob))
    except ValueError as error:
        return found + [str(error)]
    if not chunks or chunks[0][0] != b"IHDR":
        return found + ["entry.png does not open with an IHDR chunk"]
    width, height = struct.unpack(">II", chunks[0][1][:8])
    if (width, height) != (SIDE, SIDE):
        found.append(f"entry.png is {width}x{height}, want {SIDE}x{SIDE}")
    if chunks[-1][0] != b"IEND":
        found.append("entry.png lacks its closing IEND chunk")
    if not any(kind == b"IDAT" for kind, _ in chunks):
        found.append("entry.png carries no image data (IDAT) chunk")
    return found


def main():
    blob = SOURCE_FILE.read_bytes()
    problems = gate_problems(blob)
    if problems:
        raise SystemExit("entry rejected: " + "; ".join(problems))
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_bytes(blob)
    published = OUTPUT_FILE.read_bytes()
    if published != blob:
        raise SystemExit("the published copy differs from entry.png")
    digest = hashlib.sha256(blob).hexdigest()
    print(f"catmug picture accepted: {len(blob)} bytes, {SIDE}x{SIDE}, "
          f"sha256 {digest[:16]}... -> {OUTPUT_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
