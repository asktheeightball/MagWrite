"""Build a boot film and boot still from a badge in the brand package.

    python tools/make_brand_boot.py [--mark 06-startup] [brand-package] [boot-art]

Needs ffmpeg, numpy and Pillow. Reads the layers of one mark from the brand
package: flat palette colours, hard edges, each layer on the same 3200x1920
canvas. Writes ``intro.mkv``, ``loop.mkv`` and ``outro.mkv`` (lossless, 24
frames a second) and ``poster.png`` into the art folder. Then:

    python tools/make_bootart.py boot-art --exact

turns the clips into the pack the Pi plays, and the poster goes into the
early boot image.

The layers are only ever shown, hidden, lit and revealed; nothing is redrawn.

Two marks are set up, and both begin and end the same way: the complete
badge (which is also the still), then a lamp test in which everything inside
the frame goes out and comes back in order, a loop that shows the machine is
alive, and an outro in which a band of light crosses the badge and it goes
to black.

    06-startup    the monogram is written in from the left, then the
                  wordmark, the strip, and the accents snap on; in the loop
                  the badge's own five-segment indicator counts up.
    05-heritage   the racing stripes are drawn in along their run, then the
                  monogram, the wordmark and the strip; in the loop a light
                  travels along the stripes.

On sharpness. Each layer is brought down to panel size once, by averaging
the source pixels each panel pixel covers. That is the exact answer for
hard-edged artwork: no filter overshoot, no halo. The averaging is done on
light, not on stored colour values, because the two differ: averaged the
naive way, pale lettering on a dark ground comes out thinner and greyer at
its edges than it should, which reads as soft. The badge is also made as
large as the panel allows, since more pixels a letter is the only real gain
left.
"""

import os
import subprocess
import sys

import numpy
from PIL import Image

W, H, FPS = 800, 480, 24
FIT = (764, 436)                  # the largest the badge may be on the panel
UNLIT = 0.035                     # light from an indicator segment not yet lit
SLANT = 0.36                      # the badges' lean: sideways shift per row down
MARKS = {
    "06-startup": dict(frame="01-frame.png", monogram="02-monogram.png", wordmark="03-wordmark.png",
                       strip="04-strip.png", accents="10-accents.png",
                       segments=["%02d-indicator-segment-%d.png" % (4 + n, n) for n in range(1, 6)]),
    "05-heritage": dict(frame="01-frame.png", monogram="02-monogram.png", wordmark="03-wordmark.png",
                        strip="04-strip.png", accents="05-accents.png", segments=[]),
}

# Stored colour values to light, and back.
TO_LIGHT = numpy.array([((v / 255.0 + 0.055) / 1.055) ** 2.4 if v > 10 else v / 255.0 / 12.92
                        for v in range(256)], numpy.float32)


def to_stored(light):
    light = numpy.clip(light, 0.0, 1.0)
    stored = numpy.where(light <= 0.0031308, light * 12.92, 1.055 * numpy.power(light, 1 / 2.4) - 0.055)
    return (stored * 255.0 + 0.5).astype(numpy.uint8)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


class Art:
    def __init__(self, package, mark):
        self.mark = mark
        self.folder = os.path.join(package, mark)
        names = MARKS[mark]
        # Size and place the badge by its frame: as large as fits, centred.
        frame = numpy.asarray(Image.open(os.path.join(self.folder, names["frame"])).convert("RGBA"))[..., 3]
        ys, xs = numpy.where(frame > 0)
        wide, tall = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
        scale = min(FIT[0] / float(wide), FIT[1] / float(tall))
        scale = max(scale, W / float(frame.shape[1]), H / float(frame.shape[0]))
        cx, cy = (xs.min() + xs.max() + 1) / 2.0, (ys.min() + ys.max() + 1) / 2.0
        half_w, half_h = W / scale / 2.0, H / scale / 2.0
        cx = min(max(cx, half_w), frame.shape[1] - half_w)
        cy = min(max(cy, half_h), frame.shape[0] - half_h)
        self.window = (cx - half_w, cy - half_h, cx + half_w, cy + half_h)
        self.scale = scale

        self.frame = self.layer(names["frame"])
        self.monogram = self.layer(names["monogram"])
        self.wordmark = self.layer(names["wordmark"])
        self.strip = self.layer(names["strip"])
        self.accents = self.layer(names["accents"])
        self.segments = [self.layer(name) for name in names["segments"]]
        self.x = numpy.arange(W, dtype=numpy.float32)[None, :, None]
        self.y = numpy.arange(H, dtype=numpy.float32)[:, None, None]
        columns = numpy.flatnonzero(self.frame[1][..., 0].max(axis=0) > 0)
        self.left, self.right = int(columns[0]), int(columns[-1])
        # How far along the heritage stripes each pixel is: they climb the
        # left side and then run across the top.
        along = self.x + (H - self.y) * 1.2
        cover = self.accents[1] > 0.5
        self.run = (along - along[cover].min()) / float(along[cover].max() - along[cover].min())

    def layer(self, name):
        """A layer at panel size, as light: (light times coverage, coverage)."""
        image = numpy.asarray(Image.open(os.path.join(self.folder, name)).convert("RGBA"))
        cover = image[..., 3].astype(numpy.float32) / 255.0
        planes = [TO_LIGHT[image[..., c]] * cover for c in range(3)] + [cover]
        small = [numpy.asarray(Image.fromarray(plane, "F").resize((W, H), Image.BOX, box=self.window))
                 for plane in planes]
        return numpy.stack(small[:3], axis=2), small[3][..., None]

    @staticmethod
    def put(picture, part, amount=1.0, light=1.0):
        """Lay a layer over the picture: ``amount`` of it (a number or a mask),
        at ``light`` brightness."""
        colour, cover = part
        return picture * (1 - cover * amount) + colour * amount * light

    def badge(self, inside=1.0, monogram=1.0, wordmark=1.0, strip=1.0, accents=1.0, lit=(1,) * 5,
              accent_light=1.0):
        picture = numpy.zeros((H, W, 3), numpy.float32)
        picture = self.put(picture, self.frame)
        picture = self.put(picture, self.accents, accents * inside, accent_light)
        picture = self.put(picture, self.monogram, monogram * inside)
        picture = self.put(picture, self.wordmark, wordmark * inside)
        picture = self.put(picture, self.strip, strip * inside)
        for part, level in zip(self.segments, lit):
            picture = self.put(picture, part, inside, UNLIT + (1 - UNLIT) * level)
        return picture

    def wipe(self, along, soft=26.0):
        """A mask that uncovers the badge from the left, leaning as it does."""
        edge = self.left - soft + along * (self.right - self.left + 2 * soft + H * SLANT)
        lean = (H / 2 - self.y) * SLANT
        return numpy.clip((edge - self.x + lean) / soft, 0, 1)

    def glint(self, picture, along):
        """A leaning band of light across the badge; black stays black."""
        head = self.left - 80 + along * (self.right - self.left + 160)
        lean = (H / 2 - self.y) * SLANT
        return picture * (1 + 1.1 * numpy.exp(-((self.x - head - lean) / 40.0) ** 2))

    # ---------------------------------------------------------------- clips

    def still(self):
        return self.badge()

    def intro(self, t):
        if t < 0.9:                                   # the lamps go out
            return self.badge(inside=1 - ease((t - 0.4) / 0.4))
        if self.segments:
            return self.badge(
                monogram=self.wipe(ease((t - 0.9) / 1.0)),
                wordmark=self.wipe(ease((t - 1.6) / 0.8)),
                strip=ease((t - 2.3) / 0.5),
                accents=1.0 if t >= 2.75 else 0.0,
                lit=(0,) * 5)
        drawn = ease((t - 0.9) / 1.0) * 1.08          # the stripes, along their run
        return self.badge(
            accents=numpy.clip((drawn - self.run) / 0.06, 0, 1),
            monogram=self.wipe(ease((t - 1.5) / 0.9)),
            wordmark=self.wipe(ease((t - 2.1) / 0.7)),
            strip=ease((t - 2.7) / 0.4))

    def loop(self, t):
        if self.segments:
            return self.badge(lit=[ease((t - number * 0.3) / 0.12) for number in range(5)])
        # A light runs the length of the stripes, then rests.
        head = -0.15 + (t / 1.5) * 1.3
        return self.badge(accent_light=1 + 2.2 * numpy.exp(-((self.run - head) / 0.07) ** 2))

    def outro(self, t):
        frame = self.badge()
        if 0.2 <= t <= 1.2:
            frame = self.glint(frame, (t - 0.2) / 1.0)
        return frame * (1 - ease((t - 1.6) / 0.7))


def write_clip(path, frames):
    encoder = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
         "-c:v", "ffv1", "-pix_fmt", "bgr0", path], stdin=subprocess.PIPE)
    count = 0
    for frame in frames:
        encoder.stdin.write(to_stored(frame).tobytes())
        count += 1
    encoder.stdin.close()
    if encoder.wait():
        raise SystemExit("ffmpeg failed writing " + path)
    return count


def main(argv):
    words, mark = [], "06-startup"
    rest = list(argv[1:])
    while rest:
        word = rest.pop(0)
        if word == "--mark":
            mark = rest.pop(0)
        else:
            words.append(word)
    if mark not in MARKS:
        raise SystemExit("no film is set up for %s (have: %s)" % (mark, ", ".join(sorted(MARKS))))
    package = words[0] if words else "brand-package"
    out = words[1] if len(words) > 1 else "boot-art"
    os.makedirs(out, exist_ok=True)
    art = Art(package, mark)
    print("%s at %.1f%% of the package's size" % (mark, art.scale * 100))
    for name, length in (("intro", 3.2), ("loop", 2.0), ("outro", 2.5)):
        clip = getattr(art, name)
        count = write_clip(os.path.join(out, name + ".mkv"),
                           (clip(number / float(FPS)) for number in range(int(round(length * FPS)))))
        print("%s: %d frames" % (name, count))
    Image.fromarray(to_stored(art.still())).save(os.path.join(out, "poster.png"))
    print("poster.png: the still")


if __name__ == "__main__":
    main(sys.argv)
