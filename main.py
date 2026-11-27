"""Ship the news-image entry to the output directory.

The entry is one finished front-page picture, entry.png, that sums
up the world news of Friday 27 November 2026 in six panels. This
program draws nothing: it carries the finished image into the
output directory, after checking it fits the competition gates
(no more than 1 MiB, no side longer than 1024 pixels). The
dimensions come straight from the image's own header, read with
the standard library alone, so the program needs no network and
no third-party package.
"""

import os
import shutil
import struct

MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_size(path):
    """Return (width, height) of a PNG file, or None if it is not one."""
    with open(path, "rb") as handle:
        header = handle.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def jpeg_size(path):
    """Return (width, height) of a JPEG file, or None if it is not one."""
    with open(path, "rb") as handle:
        data = handle.read()
    if data[:2] != b"\xff\xd8":
        return None
    pos = 2
    while pos + 9 <= len(data):
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        size = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + size
    return None


def image_size(path):
    """Return (width, height) for a PNG or JPEG file, else raise."""
    size = png_size(path)
    if size is not None:
        return size
    size = jpeg_size(path)
    if size is not None:
        return size
    raise ValueError("entry.png is neither a PNG nor a JPEG file")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")

    n_bytes = os.path.getsize(source)
    if n_bytes > MAX_BYTES:
        raise SystemExit(f"entry.png is {n_bytes} bytes, over the 1 MiB limit")
    width, height = image_size(source)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(f"entry.png is {width}x{height}, over 1024x1024")

    shutil.copyfile(source, target)
    print(f"wrote {target} ({n_bytes} bytes, {width}x{height})")


if __name__ == "__main__":
    main()
