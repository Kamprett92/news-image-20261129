#!/usr/bin/env python3
"""Copy the rendered front page into the make.fun output directory.

Standard library only. Reads entry.png next to this file, verifies its
SHA-256, byte size and pixel dimensions, then writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output). Exits 0 on success.

Determinism contract: draw.py is deterministic (fixed fonts, no timestamps,
no randomness), so the file copied here is byte-identical on every run and
the two grading runs produce the same bytes. The copy is verified twice —
size and SHA-256 must match the source exactly — so a truncated or
corrupted copy can never pass silently.
"""
import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1_048_576


def png_dimensions(path):
    """Read width/height from a PNG IHDR chunk (no image library needed)."""
    with open(path, "rb") as fh:
        header = fh.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: %s" % path)
    if header[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk: %s" % path)
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    if not os.path.isfile(SRC):
        print("error: entry.png not found next to main.py", file=sys.stderr)
        return 1
    size = os.path.getsize(SRC)
    if size > MAX_BYTES:
        print("error: entry.png is %d bytes, over the 1,048,576 limit"
              % size, file=sys.stderr)
        return 1
    width, height = png_dimensions(SRC)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print("error: entry.png is %dx%d, expected 1024x1024"
              % (width, height), file=sys.stderr)
        return 1
    digest = sha256_of(SRC)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    # the copy must be byte-identical to the source, size and hash alike
    if os.path.getsize(dst) != size:
        print("error: copied file size mismatch", file=sys.stderr)
        return 1
    if sha256_of(dst) != digest:
        print("error: copied file hash mismatch", file=sys.stderr)
        return 1
    dst_w, dst_h = png_dimensions(dst)
    if (dst_w, dst_h) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print("error: copied file is %dx%d, expected 1024x1024"
              % (dst_w, dst_h), file=sys.stderr)
        return 1
    print("entry.png: %dx%d, %d bytes, sha256 %s"
          % (width, height, size, digest))
    print("wrote %s" % dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
