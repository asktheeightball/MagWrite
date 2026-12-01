"""Turn the boot clips into the pack the Pi plays at start-up.

    python tools/make_bootart.py [boot-art] [pi-card/magwrite/bootart.pack]

Needs ffmpeg on the PATH. Reads ``intro.mp4``, ``loop.mp4`` and ``outro.mp4``
from the art folder (each 800x480) and writes one file holding every frame,
already in the two pixel formats the panel uses during boot, so the Pi has
nothing to do but inflate a frame and copy it to the screen.

The pack: ``MWART1\\n``, a 4-byte little-endian length, that many bytes of
JSON, then the frames, each one zlib-deflated. The JSON gives the size, the
frame rate, how many frames each clip has (they are stored intro, loop,
outro), and for each pixel size in bytes a list of [offset, length] into the
frame data.
"""

import json
import hashlib
import os
import struct
import subprocess
import sys
import zlib

CLIPS = ("intro", "loop", "outro")
# Bytes a pixel -> ffmpeg's name. Only the real display driver's format:
# the firmware's 32-bit framebuffer is on for five seconds, and frames
# for it would triple the pack. The player waits those seconds out.
FORMATS = {"2": "rgb565le"}
MAGIC = b"MWART1\n"


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,r_frame_rate", "-of", "json", path],
        check=True, capture_output=True, text=True).stdout
    stream = json.loads(out)["streams"][0]
    rate, _, per = stream["r_frame_rate"].partition("/")
    return stream["width"], stream["height"], float(rate) / float(per or 1)


def frames(path, pix_fmt, size):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", pix_fmt, "-"],
        check=True, capture_output=True).stdout
    if len(raw) % size:
        raise SystemExit("%s: %d bytes is not a whole number of frames" % (path, len(raw)))
    return [raw[i:i + size] for i in range(0, len(raw), size)]


def build(art, out):
    shapes = {name: probe(os.path.join(art, name + ".mp4")) for name in CLIPS}
    width, height, fps = shapes["intro"]
    for name, shape in shapes.items():
        if shape != (width, height, fps):
            raise SystemExit("%s is %r, intro is %r" % (name, shape, (width, height, fps)))
    index = {"w": width, "h": height, "fps": fps, "clips": {}, "frames": {}}
    blobs, offset = [], 0
    for bpp, pix_fmt in FORMATS.items():
        table = index["frames"][bpp] = []
        for name in CLIPS:
            clip = frames(os.path.join(art, name + ".mp4"), pix_fmt, width * height * int(bpp))
            index["clips"][name] = len(clip)
            for frame in clip:
                blob = zlib.compress(frame, 9)
                table.append([offset, len(blob)])
                blobs.append(blob)
                offset += len(blob)
    head = json.dumps(index, separators=(",", ":")).encode("ascii")
    with open(out, "wb") as handle:
        handle.write(MAGIC + struct.pack("<I", len(head)) + head)
        for blob in blobs:
            handle.write(blob)
    digest = hashlib.sha256()
    with open(out, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    stem = out[:-5] if out.endswith(".pack") else out
    with open(stem + ".id", "w", newline="\n") as handle:
        handle.write(digest.hexdigest() + "\n")
    return index, os.path.getsize(out)


def main(argv):
    art = argv[1] if len(argv) > 1 else "boot-art"
    out = argv[2] if len(argv) > 2 else os.path.join("pi-card", "magwrite", "bootart.pack")
    index, size = build(art, out)
    print("%s: %dx%d at %g fps, %s, %.1f MB" % (
        out, index["w"], index["h"], index["fps"],
        ", ".join("%s %d" % (name, index["clips"][name]) for name in CLIPS), size / 1e6))


if __name__ == "__main__":
    main(sys.argv)
