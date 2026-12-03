#!/usr/bin/env python3
"""Entrypoint for the news-image-20261203 entry.

The front page is rendered ahead of time into entry.png (see
build_page.py, which draws the whole page with Pillow). At grading time
this script only has to deliver those exact bytes: it reads entry.png
from beside itself, checks that it is a whole, in-limits PNG, copies
the bytes unchanged to $MAKEFUN_OUTPUT_DIR/entry.png (default
/output/entry.png), and then re-reads the copy and compares sha256
digests so a truncated or altered write is caught loudly.

Standard library only, no network, no clock, no randomness: two runs
produce byte-identical output.
"""

import hashlib
import os
import struct
import sys
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
IEND_BYTES = b"\x00\x00\x00\x00IEND\xaeB`\x82"
BYTE_LIMIT = 1_048_576
PIXEL_LIMIT = 1024
SOURCE_NAME = "entry.png"


def die(message):
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError as exc:
        die("cannot read %s: %s" % (path, exc))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def png_size(data):
    """Return (width, height) from the IHDR chunk of a PNG byte string."""
    if len(data) < 33:
        die("file too short for a PNG header")
    if data[12:16] != b"IHDR":
        die("first chunk is not IHDR")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def check_chunks(data):
    """Walk every PNG chunk, checking lengths and CRCs, and make sure
    the file ends exactly at the IEND chunk (no truncation, no trailing
    bytes)."""
    pos = 8
    while pos < len(data):
        if pos + 8 > len(data):
            die("truncated chunk header at offset %d" % pos)
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        if pos + 12 + length > len(data):
            die("truncated %s chunk" % ctype.decode("latin1"))
        stored = struct.unpack(
            ">I", data[pos + 8 + length:pos + 12 + length])[0]
        actual = zlib.crc32(ctype + data[pos + 8:pos + 8 + length]) \
            & 0xFFFFFFFF
        if stored != actual:
            die("bad CRC in %s chunk" % ctype.decode("latin1"))
        pos += 12 + length
        if ctype == b"IEND":
            if pos != len(data):
                die("trailing bytes after IEND")
            return
    die("no IEND chunk found")


def check_png(data):
    if not data.startswith(PNG_SIGNATURE):
        die("bad PNG signature")
    if not data.endswith(IEND_BYTES):
        die("PNG is truncated: no IEND trailer")
    if len(data) > BYTE_LIMIT:
        die("entry.png is %d bytes, over the %d limit"
            % (len(data), BYTE_LIMIT))
    width, height = png_size(data)
    if width > PIXEL_LIMIT or height > PIXEL_LIMIT:
        die("image is %dx%d, over the %d px limit"
            % (width, height, PIXEL_LIMIT))
    check_chunks(data)
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(here, SOURCE_NAME)
    data = read_bytes(source_path)
    width, height = check_png(data)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        die("cannot create %s: %s" % (out_dir, exc))

    out_path = os.path.join(out_dir, SOURCE_NAME)
    try:
        with open(out_path, "wb") as handle:
            handle.write(data)
    except OSError as exc:
        die("cannot write %s: %s" % (out_path, exc))

    written = read_bytes(out_path)
    if digest(written) != digest(data):
        die("sha256 mismatch after copy")

    print("wrote %s (%dx%d, %d bytes, sha256 %s)"
          % (out_path, width, height, len(data), digest(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
