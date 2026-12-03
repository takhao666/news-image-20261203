#!/usr/bin/env python3
"""Standalone verifier for the news-image-20261203 entry.

Checks entry.png the way the gate does: PNG signature, whole-file chunk
walk with CRCs, IEND trailer, 1024x1024 and <= 1 MiB. Exits 0 only when
every check passes.
"""

import hashlib
import struct
import sys
import zlib

PATH = "entry.png"


def main():
    data = open(PATH, "rb").read()
    problems = []

    if data[:8] != b"\x89PNG\r\n\x1a\n":
        problems.append("bad PNG signature")
    if len(data) > 1_048_576:
        problems.append("file is %d bytes, over 1048576" % len(data))
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        problems.append("dimensions are %dx%d, expected 1024x1024"
                        % (width, height))

    pos, seen_iend = 8, False
    while pos < len(data):
        if pos + 8 > len(data):
            problems.append("truncated chunk header at %d" % pos)
            break
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        if pos + 12 + length > len(data):
            problems.append("truncated %s chunk" % ctype.decode("latin1"))
            break
        stored = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])[0]
        actual = zlib.crc32(ctype + data[pos + 8:pos + 8 + length]) & 0xFFFFFFFF
        if stored != actual:
            problems.append("bad CRC in %s chunk" % ctype.decode("latin1"))
        pos += 12 + length
        if ctype == b"IEND":
            seen_iend = True
            break
    if not seen_iend:
        problems.append("no IEND chunk")
    elif pos != len(data):
        problems.append("trailing bytes after IEND")

    print("bytes: %d" % len(data))
    print("dimensions: %dx%d" % (width, height))
    print("sha256: %s" % hashlib.sha256(data).hexdigest())
    if problems:
        print("FAIL:")
        for p in problems:
            print(" - " + p)
        return 1
    print("OK: whole PNG, all CRCs valid, within limits")
    return 0


if __name__ == "__main__":
    sys.exit(main())
