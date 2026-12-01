"""Turn boot clips into the pack the Pi plays at start-up.

    python tools/make_bootart.py [art-folder] [out.pack] [--fps 24] [--size 800x480]
                                 [--exact] [--dither]

``--exact`` is for clean, losslessly stored artwork: every change is kept,
however small, so the panel shows exactly the source. Without it, changes no
bigger than video noise are dropped, which is right for encoded video and
wrong for flat artwork, where it can leave a fade a shade short of finished.

``--dither`` lets ffmpeg dither down to the panel's 16-bit colour, which
hides banding in smooth glows but lays a fine pattern over flat colour. The
default rounds each pixel to the nearest colour and adds nothing.

Needs ffmpeg on the PATH and numpy. Reads ``intro``, ``loop`` and ``outro``
from the art folder, each in any format ffmpeg reads (.mp4, .mov, .webm,
.gif) and at any size and frame rate. Each is fitted to the panel (scaled,
with black bars if its shape differs) and brought to the output frame rate;
a slower clip gets blended in-between frames, which is what makes motion
smooth rather than steppy.

The Pi 2 cannot inflate and copy a whole frame 24 times a second, so the pack
does not hold whole frames. The picture is cut into strips of rows, and a
frame holds only the strips that changed since the frame before. A strip
counts as changed only when it differs by more than video noise, so the
shimmer an encoder leaves in flat areas is dropped and those areas stay
still. The first frame of each clip holds every strip, so a clip can be
started from cold.

The pack: ``MWART2\\n``, a 4-byte little-endian length, that many bytes of
JSON, then the frame data. The JSON gives the size, bytes a pixel, frame
rate, frames in each clip (stored intro, loop, outro) and, for every frame,
``[offset, length, [[first row, end row], ...]]``: where its deflated data
is, and which rows it carries, top to bottom.
"""

import hashlib
import json
import os
import struct
import subprocess
import sys
import zlib

import numpy

CLIPS = ("intro", "loop", "outro")
KINDS = (".mp4", ".mov", ".webm", ".mkv", ".gif")
MAGIC = b"MWART2\n"
STRIP = 16            # rows in a strip
LOUD = 2              # a channel step bigger than this is a real change
MURMUR = 0.2          # ...and so is this much average change across a strip


def find(art, name):
    for kind in KINDS:
        path = os.path.join(art, name + kind)
        if os.path.exists(path):
            return path
    raise SystemExit("no %s clip in %s (looked for %s)" % (name, art, ", ".join(KINDS)))


def frames(path, width, height, fps, dither=False):
    """Every frame of a clip as rows of 16-bit (5-6-5) pixels."""
    fit = ("scale={w}:{h}:force_original_aspect_ratio=decrease:flags=lanczos,"
           "pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black,framerate=fps={fps}").format(w=width, h=height, fps=fps)
    kind, deep = ("rgb565le", 2) if dither else ("rgb24", 3)
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-vf", fit, "-f", "rawvideo",
         "-pix_fmt", kind, "-"], check=True, capture_output=True).stdout
    size = width * height * deep
    if not raw or len(raw) % size:
        raise SystemExit("%s: %d bytes is not a whole number of frames" % (path, len(raw)))
    if dither:
        return numpy.frombuffer(raw, dtype="<u2").reshape(-1, height, width)
    # Each channel to its nearest step, and nothing added.
    rgb = numpy.frombuffer(raw, dtype=numpy.uint8).reshape(-1, height, width, 3).astype(numpy.uint16)
    red = (rgb[..., 0] * 31 + 127) // 255
    green = (rgb[..., 1] * 63 + 127) // 255
    blue = (rgb[..., 2] * 31 + 127) // 255
    return ((red << 11) | (green << 5) | blue).astype("<u2")


def channels(pixels):
    wide = pixels.astype(numpy.int16)
    return numpy.stack(((wide >> 11) & 31, ((wide >> 5) & 63) >> 1, wide & 31))


def changed(strip, held, exact=False):
    """Whether a strip differs from what the panel holds: at all, if
    ``exact``; otherwise by more than video noise."""
    if exact:
        return not numpy.array_equal(strip, held)
    gap = numpy.abs(channels(strip) - channels(held))
    return bool(gap.max() > LOUD or gap.mean() > MURMUR)


def build(art, out, width=800, height=480, fps=24, exact=False, dither=False):
    index = {"v": 2, "w": width, "h": height, "bpp": 2, "fps": fps,
             "clips": {}, "frames": []}
    blobs, offset, carried, whole = [], 0, 0, 0
    for name in CLIPS:
        clip = frames(find(art, name), width, height, fps, dither)
        index["clips"][name] = len(clip)
        held = None                       # what the panel shows, strip by strip
        for frame in clip:
            if held is None:
                runs, held = [[0, height]], frame.copy()
            else:
                runs = []
                for top in range(0, height, STRIP):
                    end = min(height, top + STRIP)
                    if changed(frame[top:end], held[top:end], exact):
                        held[top:end] = frame[top:end]
                        if runs and runs[-1][1] == top:
                            runs[-1][1] = end
                        else:
                            runs.append([top, end])
            data = b"".join(held[top:end].tobytes() for top, end in runs)
            blob = zlib.compress(data, 9)
            index["frames"].append([offset, len(blob), runs])
            blobs.append(blob)
            offset += len(blob)
            carried += sum(end - top for top, end in runs)
            whole += height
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
    return index, os.path.getsize(out), carried / float(whole)


def main(argv):
    names, fps, size, exact, dither = [], 24, (800, 480), False, False
    words = list(argv[1:])
    while words:
        word = words.pop(0)
        if word == "--fps":
            fps = int(words.pop(0))
        elif word == "--exact":
            exact = True
        elif word == "--dither":
            dither = True
        elif word == "--size":
            size = tuple(int(n) for n in words.pop(0).lower().split("x"))
        else:
            names.append(word)
    art = names[0] if names else "boot-art"
    out = names[1] if len(names) > 1 else os.path.join("pi-card", "magwrite", "bootart.pack")
    index, size_bytes, share = build(art, out, size[0], size[1], fps, exact, dither)
    print("%s: %dx%d at %d fps, %s, %.1f MB; an average frame carries %d%% of the picture" % (
        out, index["w"], index["h"], index["fps"],
        ", ".join("%s %d" % (name, index["clips"][name]) for name in CLIPS),
        size_bytes / 1e6, round(share * 100)))


if __name__ == "__main__":
    main(sys.argv)
