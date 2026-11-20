"""THE WORLD front page, Friday 20 November 2026.

Entrypoint: place the pre-rendered front-page image (entry.png, drawn
by draw.py from the day's 50 stories) into the output directory as
entry.png. Standard library only, no network, no randomness: the same
input bytes always produce the same output bytes.
"""

import hashlib
import os
import shutil
import struct
from pathlib import Path

MAX_BYTES = 1048576
CHUNK = 65536


def jpeg_dimensions(path):
    """Read width/height from a JPEG's SOF marker; (None, None) if unreadable."""
    with open(path, "rb") as handle:
        head = handle.read(2)
        if head != b"\xff\xd8":
            return None, None
        while True:
            marker = handle.read(2)
            if len(marker) < 2 or marker[0] != 0xFF:
                return None, None
            code = marker[1]
            if code in (0xC0, 0xC1, 0xC2):
                handle.read(3)
                raw = handle.read(4)
                height, width = struct.unpack(">HH", raw)
                return width, height
            size_raw = handle.read(2)
            if len(size_raw) < 2:
                return None, None
            (size,) = struct.unpack(">H", size_raw)
            handle.seek(max(size - 2, 0), 1)


def sha256_file(path):
    """SHA-256 of a file, streamed in chunks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(CHUNK)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def checked_copy(source, destination):
    """Copy source to destination and prove the copy is byte-identical."""
    if not source.is_file():
        raise SystemExit("missing entry image: %s" % source)
    if source.stat().st_size > MAX_BYTES:
        raise SystemExit("entry image exceeds 1 MiB")
    width, height = jpeg_dimensions(source)
    if (width, height) != (1024, 1024):
        raise SystemExit("entry image is not 1024x1024")
    shutil.copyfile(source, destination)
    before = sha256_file(source)
    after = sha256_file(destination)
    if before != after:
        raise SystemExit("copy failed sha256 check")
    return after


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    here = Path(__file__).resolve().parent
    digest = checked_copy(here / "entry.png", out_dir / "entry.png")
    print("entry.png sha256 %s" % digest)


if __name__ == "__main__":
    main()
