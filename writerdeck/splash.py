"""The boot sequence: pixels on the panel while Linux finishes starting.

Run as root by ``magwrite-splash.service`` early in boot. It draws straight to
``/dev/fb0`` with nothing but the standard library, and it is an old machine
coming up:

  1. a tube warming up;
  2. power-on self test: the unit plate, the name, and four panels that light
     in turn (memory counts up, the way it used to);
  3. spin-up: a drive coming up to speed with its head hunting, mains hum on
     a scope, a bank of bus meters, and a load bar;
  4. READY.

Nothing here reads the writer's files. The four panels report the machine.

It holds on stage 3 until ``ready`` appears in ``/run/magwrite``. The writing
shell creates that file once it has drawn its first screen, underneath the
sequence, so when the sequence lets go of the panel the shell is already
there: no black gap. So the sequence is as long as the boot is, and no longer.

While it runs the console is in graphics mode, so boot text and the login
cannot draw over it. It always puts the console back to text on the way out.

``python -m writerdeck.splash --preview DIR`` renders stills as PNG on any
computer, for looking at without a Pi.
"""

import json
import math
import os
import random
import signal
import struct
import subprocess
import sys
import time
import zlib

FLAGS = "/run/magwrite"
READY = os.path.join(FLAGS, "ready")
DONE = os.path.join(FLAGS, "done")
LOG = os.path.join(FLAGS, "splash.log")
ART = "/opt/magwrite-bootart.pack"
FB = "/dev/fb0"
FB_SYS = "/sys/class/graphics/fb0"
TTY = "/dev/tty1"

KDSETMODE = 0x4B3A
KDGETMODE = 0x4B3B
FBIOGET_VSCREENINFO = 0x4600
FBIOPUT_VSCREENINFO = 0x4601
FBIOBLANK = 0x4611
FB_ACTIVATE_FORCE = 128
KD_TEXT = 0
KD_GRAPHICS = 1

WARM = 0.7          # seconds of tube warm-up
POST = 10.0         # the self test
SPIN_MIN = 5.0      # shortest time on the spin-up screen
FINALE = 1.4        # READY
GIVE_UP = 120.0     # never hold the console longer than this

# A 5x7 face: seven rows a letter, five bits a row.
_FONT = {
    "A": "0E11111F111111", "B": "1E11111E11111E", "C": "0E11101010110E",
    "D": "1E11111111111E", "E": "1F10101E10101F", "F": "1F10101E101010",
    "G": "0E11101711110F", "H": "1111111F111111", "I": "0E04040404040E",
    "J": "0702020202120C", "K": "11121418141211", "L": "1010101010101F",
    "M": "111B1515111111", "N": "11191513111111", "O": "0E11111111110E",
    "P": "1E11111E101010", "Q": "0E11111115120D", "R": "1E11111E141211",
    "S": "0F10100E01011E", "T": "1F040404040404", "U": "1111111111110E",
    "V": "11111111110A04", "W": "11111115151B11", "X": "11110A040A1111",
    "Y": "11110A04040404", "Z": "1F01020408101F",
    "0": "0E11131519110E", "1": "040C040404040E", "2": "0E11010204081F",
    "3": "1F02040201110E", "4": "02060A121F0202", "5": "1F101E0101110E",
    "6": "0608101E11110E", "7": "1F010204080808", "8": "0E11110E11110E",
    "9": "0E11110F01020C",
    ".": "00000000000C0C", ",": "000000000C0408", ":": "000C0C000C0C00",
    "-": "0000001F000000", "/": "00010204081000", "%": "18190204081303",
    "'": "0C040800000000", "!": "04040404040004", "?": "0E110102040004",
    " ": "00000000000000",
}
FONT = {ch: [int(rows[i:i + 2], 16) for i in range(0, 14, 2)] for ch, rows in _FONT.items()}
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def plain(text):
    """Text in the letters the face has."""
    return "".join(ch if ch in FONT else " " for ch in str(text).upper())


def commas(number):
    return "{:,}".format(int(number))


class Canvas:
    """A frame the size of the panel, in the panel's own pixel format."""

    def __init__(self, width, height, bpp):
        self.w, self.h, self.bpp = width, height, bpp
        self.buf = bytearray(width * height * bpp)
        self.lo, self.hi = 0, height      # rows changed since the last flush

    def color(self, r, g, b):
        if self.bpp == 2:
            return struct.pack("<H", ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3))
        if self.bpp == 3:
            return bytes((b, g, r))
        return bytes((b, g, r, 0))

    def _mark(self, y0, y1):
        self.lo = min(self.lo, max(0, y0))
        self.hi = max(self.hi, min(self.h, y1))

    def span(self, y, x0, x1, c):
        if y < 0 or y >= self.h:
            return
        x0, x1 = max(0, x0), min(self.w, x1)
        if x1 <= x0:
            return
        at = (y * self.w + x0) * self.bpp
        self.buf[at:at + (x1 - x0) * self.bpp] = c * (x1 - x0)

    def rect(self, x, y, w, h, c):
        for row in range(max(0, y), min(self.h, y + h)):
            self.span(row, x, x + w, c)
        self._mark(y, y + h)

    def frame(self, x, y, w, h, t, c):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.span(cy + dy, cx - dx, cx + dx + 1, c)
        self._mark(cy - r, cy + r + 1)

    def blit(self, x, y, rows):
        """Rows of ready-made pixels; drawn only if they fit whole."""
        if not rows:
            return
        wide = len(rows[0]) // self.bpp
        if x < 0 or y < 0 or x + wide > self.w or y + len(rows) > self.h:
            return
        at = (y * self.w + x) * self.bpp
        step = self.w * self.bpp
        for row in rows:
            self.buf[at:at + len(row)] = row
            at += step
        self._mark(y, y + len(rows))

    def clear(self, c):
        self.buf[:] = c * (self.w * self.h)
        self.lo, self.hi = 0, self.h

    def dirty(self):
        """The changed band as (first row, bytes), then forget it."""
        if self.hi <= self.lo:
            return None
        step = self.w * self.bpp
        band = (self.lo, memoryview(self.buf)[self.lo * step:self.hi * step])
        self.lo, self.hi = self.h, 0
        return band


class Sequence:
    """The whole sequence as a function of time. ``step`` draws one frame."""

    def __init__(self, canvas, rand=None):
        self.rand = rand or random.Random()
        self._paint(canvas)
        self.phase = None
        self.since = 0.0
        self.done = False
        self.facts = {"unit": "02", "memory": "920 MB", "storage": "53 GB", "display": "800X480"}
        self.load = 0.0          # 0..1, how far the machine has come up
        self.ready_drawn = False

    def _paint(self, canvas):
        self.c = canvas
        col = canvas.color
        self.bg = col(8, 5, 0)
        self.faint = col(70, 40, 0)
        self.dim = col(125, 74, 0)
        self.mid = col(196, 122, 0)
        self.lit = col(255, 176, 0)
        self.hot = col(255, 206, 72)
        self.orange = col(255, 112, 0)
        self.rust = col(196, 58, 12)
        self.glyphs = {}

    def retarget(self, canvas):
        """Carry on, at the same moment, on a different canvas.

        The panel's real driver replaces the firmware's framebuffer partway
        through boot, and may use a different pixel format. Everything drawn
        so far is drawn again; the clock and the drive keep their place.
        """
        self._paint(canvas)
        canvas.clear(self.bg)
        if self.phase == "post":
            self._draw_post()
        elif self.phase == "spin":
            keep = self.angle, self.last, self.load
            self._draw_spin()
            self.angle, self.last, self.load = keep
        elif self.phase == "ready":
            self.ready_drawn = False

    # ------------------------------------------------------------- text

    def glyph(self, ch, scale, fg, shade, bg=None):
        bg = bg or self.bg
        key = (ch, scale, fg, shade, bg)
        rows = self.glyphs.get(key)
        if rows is None:
            rows = []
            for bits in FONT.get(ch, FONT[" "]):
                top = b"".join((fg if bits & (16 >> i) else bg) * scale for i in range(5))
                low = b"".join((shade if bits & (16 >> i) else bg) * scale for i in range(5))
                # The last line of each fat pixel is darker: scan lines.
                rows.extend([top] * (scale - 1) + [low] if scale >= 3 else [top] * scale)
            self.glyphs[key] = rows
        return rows

    def width(self, text, scale):
        return len(text) * 6 * scale - scale if text else 0

    def text(self, x, y, text, scale, fg, shade=None):
        for ch in text:
            self.c.blit(x, y, self.glyph(ch, scale, fg, shade or fg))
            x += 6 * scale

    def centred(self, y, text, scale, fg, shade=None):
        self.text((self.c.w - self.width(text, scale)) // 2, y, text, scale, fg, shade)

    def _panel(self, x, y, w, h, colour):
        """A thick frame with its corners clipped."""
        c = self.c
        c.frame(x, y, w, h, 3, colour)
        for cx, cy in ((x, y), (x + w - 6, y), (x, y + h - 6), (x + w - 6, y + h - 6)):
            c.rect(cx, cy, 6, 6, self.bg)

    def _hazard(self, y, h, colour):
        """A strip of slanted warning bars across the panel."""
        for row in range(h):
            for x in range(-24 - row, self.c.w, 24):
                self.c.span(y + row, x, x + 12, colour)
        self.c._mark(y, y + h)

    def _stripes(self, x, y, wide):
        for i, colour in enumerate((self.rust, self.orange, self.lit, self.hot)):
            self.c.rect(x, y + i * 9, wide, 6, colour)

    # ------------------------------------------------------------ stages

    def step(self, t, ready):
        if self.phase is None:
            self._enter("warm", t)
        age = t - self.since
        if self.phase == "warm":
            self._warm(age)
            if age >= WARM:
                self._enter("post", t)
        elif self.phase == "post":
            self._post(age)
            if age >= POST:
                self._enter("spin", t)
        elif self.phase == "spin":
            self._spin(age, ready)
            if ready and age >= SPIN_MIN and self.load >= 1.0:
                self._enter("ready", t)
        elif self.phase == "ready":
            self._ready(age)
            if age >= FINALE:
                self.done = True

    def _enter(self, phase, t):
        self.phase, self.since = phase, t
        self.c.clear(self.bg)
        if phase == "post":
            self._draw_post()
        elif phase == "spin":
            self._draw_spin()

    # 1. warm-up: a line across the middle that opens into a screen.

    def _warm(self, age):
        c, mid = self.c, self.c.h // 2
        c.clear(self.bg)
        if age < 0.3:
            half = int(c.w / 2 * age / 0.3)
            c.rect(c.w // 2 - half, mid - 1, 2 * half, 3, self.hot)
        else:
            grow = min(1.0, (age - 0.3) / (WARM - 0.3))
            half = int(mid * grow)
            c.rect(0, mid - half, c.w, 2 * half, self.faint)
            c.rect(0, mid - 1, c.w, 3, self.lit)

    # 2. power-on self test: the plate, the name, four panels lighting in turn.

    PANELS = ("MEMORY", "STORAGE", "DISPLAY", "NETWORK")

    def _draw_post(self):
        c = self.c
        c.rect(40, 66, 150, 104, self.lit)
        for i, ch in enumerate(self.facts["unit"][:2]):
            c.blit(62 + i * 60, 83, self.glyph(ch, 10, self.bg, self.bg, self.lit))
        self.text(40, 180, "UNIT", 2, self.dim)
        self.text(214, 66, "MAGWRITE", 9, self.lit, self.mid)
        self.text(216, 144, "WRITING TERMINAL", 2, self.mid)
        for i in range(4):
            self._panel(24 + i * 192, 232, 176, 124, self.mid)
            self.text(38 + i * 192, 246, self.PANELS[i], 2, self.dim)
        self._hazard(398, 14, self.rust)
        self.centred(430, "POWER-ON SELF TEST", 2, self.dim)
        self.lights = [-1] * 4
        try:
            self.memory = int(self.facts["memory"].split()[0])
        except (ValueError, IndexError):
            self.memory = 0

    def _post(self, age):
        c = self.c
        self._stripes(214, 178, int(570 * min(1.0, age / 1.8)))
        values = (self.facts["memory"], self.facts["storage"], self.facts["display"], "OFFLINE")
        for i in range(4):
            px = 24 + i * 192
            begin = 1.6 + i * 1.9
            lit = max(0, min(10, int((age - begin) / 0.15)))
            if lit == self.lights[i]:
                continue
            self.lights[i] = lit
            for seg in range(10):
                c.rect(px + 14 + seg * 15, 322, 11, 16, self.lit if seg < lit else self.faint)
            if i == 0 and self.memory and 0 < lit < 10:
                # The memory count ticks up, the way old machines counted it.
                c.rect(px + 14, 276, 150, 24, self.bg)
                self.text(px + 14, 276, "%d MB" % (self.memory * lit // 10), 3, self.lit, self.mid)
            if lit == 10:
                c.rect(px + 14, 276, 150, 24, self.bg)
                self.text(px + 14, 276, values[i][:8], 3, self.hot, self.lit)
                c.rect(px + 148, 246, 14, 14, self.orange)

    # 3. spin-up: the drive comes up to speed while the system loads.

    DISK = 150, 212, 86          # centre x, centre y, radius of the platter
    PIVOT = 284, 300             # where the head arm turns
    WELL = 22, 104, 288, 226     # the part of the drive panel redrawn each frame
    WAVE = 346, 96, 424, 84      # x, y, width, height of the trace
    CORE = 36, 3                 # cells across and down in the memory map
    STATES = ((0.22, "SPINNING UP DRIVE 0"), (0.45, "SEEKING TRACK 00"),
              (0.70, "READING BOOT BLOCK"), (0.999, "LOADING WRITER"), (9.0, "SYSTEM READY"))
    LAMPS = ("PWR", "DRV", "MEM", "RDY")

    def _draw_spin(self):
        c = self.c
        self.text(12, 14, "MAGWRITE", 2, self.lit)
        unit = "UNIT " + self.facts["unit"]
        self.text(c.w - 12 - self.width(unit, 2), 14, unit, 2, self.mid)
        c.rect(0, 40, c.w, 2, self.mid)
        c.rect(0, 46, c.w, 2, self.dim)

        # The drive, seen from above: a platter with its tracks, and the
        # bearing the head arm swings on. Kept as a picture and put back
        # each frame, so only the moving parts are drawn again.
        self._panel(16, 66, 300, 270, self.mid)
        self.text(30, 80, "DRIVE 0", 2, self.dim)
        cx, cy, r = self.DISK
        c.disc(cx, cy, r + 8, self.mid)
        c.disc(cx, cy, r + 3, self.dim)
        c.disc(cx, cy, r, self.bg)
        for ring in range(30, r, 8):
            dots = max(12, ring * 2 // 3)
            for k in range(dots):
                a = k * 6.2832 / dots
                c.rect(cx + int(math.cos(a) * ring), cy + int(math.sin(a) * ring), 2, 2, self.faint)
        px, py = self.PIVOT
        c.disc(px, py, 12, self.mid)
        c.disc(px, py, 5, self.bg)
        x, y, w, h = self.WELL
        step = c.w * c.bpp
        self.well = [bytes(c.buf[(y + row) * step + x * c.bpp:(y + row) * step + (x + w) * c.bpp])
                     for row in range(h)]

        self._panel(332, 66, 452, 128, self.mid)
        self.text(346, 76, "LINE", 2, self.dim)

        # The front panel: address and data lamps, and the memory map.
        self._panel(332, 208, 452, 128, self.mid)
        self.text(346, 218, "CORE", 2, self.dim)
        self.text(346, 246, "ADR", 2, self.dim)
        self.text(346, 270, "DAT", 2, self.dim)

        self._hazard(424, 12, self.rust)
        for i, name in enumerate(self.LAMPS):
            self.text(40 + i * 110, 448, name, 2, self.dim)
        self.angle = 0.0
        self.last = 0.0
        self.load = 0.0
        self.gauge = -1
        self.state = None
        self.rpm = -1
        self.track = -1
        self.beat = 0
        self.drive_lamp = True
        self.address = 0
        self.data = 0
        self.lamps_shown = None
        self.cells = -1

    def _spin(self, age, ready):
        c, rand = self.c, self.rand
        # The load creeps while Linux starts, and completes once the deck is up.
        if ready and age >= SPIN_MIN - 2.0:
            self.load = 1.0 if self.load > 0.985 else self.load + (1.0 - self.load) / 8
        else:
            self.load = max(self.load, 0.9 * (1 - math.exp(-age / 4.0)))
        speed = 1 - math.exp(-age / 4.0)             # 0..1 of full speed
        self.angle += (age - self.last) * speed * 4.0
        self.last = age
        self.beat += 1
        tick = self.beat % 4 == 0                     # a few times a second

        # The platter. A written sector sweeps round; as the drive gathers
        # speed it leaves a longer trail, until it reads as a blur.
        x, y, w, h = self.WELL
        c.blit(x, y, self.well)
        cx, cy, r = self.DISK
        trail = 1 + int(speed * 3.2)
        for back in range(trail - 1, -1, -1):
            colour = (self.lit, self.mid, self.dim, self.faint)[back]
            start = self.angle - back * 0.42
            for line in range(6):
                a = start + line * 0.07
                ca, sa = math.cos(a), math.sin(a)
                for d in range(24, r - 3, 5):
                    c.rect(cx + int(ca * d) - 2, cy + int(sa * d) - 2, 5, 5, colour)
        c.disc(cx, cy, 16, self.mid)
        c.disc(cx, cy, 10, self.bg)
        c.disc(cx, cy, 4, self.lit)

        # The head arm, hunting hard while it seeks and settling afterwards.
        seeking = 0.22 < self.load < 0.7
        swing = 0.5 + 0.5 * math.sin(age * (1.8 if seeking else 0.5))
        reach = 30 + swing * (r - 38)                # how far out the head sits
        px, py = self.PIVOT
        hx = cx + int(0.82 * reach)
        hy = cy + int(0.573 * reach)
        steps = 22
        for i in range(steps + 1):
            ax = px + (hx - px) * i // steps
            ay = py + (hy - py) * i // steps
            c.rect(ax - 3, ay - 3, 7, 7, self.mid)
        c.rect(hx - 6, hy - 6, 13, 13, self.hot)
        c.rect(hx - 2, hy - 2, 5, 5, self.bg)
        track = int((1 - swing) * 79)
        if tick and track != self.track:
            self.track = track
        c.rect(30, 312, 110, 16, self.bg)
        self.text(30, 312, "TRK %02d" % max(0, self.track), 2, self.mid)
        rpm = int(5400 * speed) // 10 * 10
        if rpm != self.rpm:
            self.rpm = rpm
            label = "%4d RPM" % rpm
            self.text(302 - self.width(label, 2), 80, label, 2, self.lit)

        # The line: mains hum on a scope, steadier as the machine warms.
        x0, y0, wide, high = self.WAVE
        c.rect(x0, y0, wide, high, self.bg)
        c.rect(x0, y0 + high // 2, wide, 1, self.faint)
        noise = 6 * (1 - speed) + 1
        for i in range(0, wide, 4):
            wave = math.sin(i * 0.045 + age * 2.5) * 24 + math.sin(i * 0.21 + age * 6.0) * 5
            y = y0 + high // 2 + int(wave + rand.uniform(-noise, noise))
            c.rect(x0 + i, max(y0, min(y0 + high - 3, y)), 4, 3, self.lit)

        # The front panel. Sixteen address lamps and eight data lamps step
        # through memory as it is read; they rest once the load is done.
        if tick and self.load < 1.0:
            self.address = (self.address + rand.randint(1, 2048)) & 0xFFFF
            self.data = rand.randint(0, 255)
        shown = (self.address, self.data)
        if shown != self.lamps_shown:
            self.lamps_shown = shown
            for bit in range(16):
                on = self.address >> (15 - bit) & 1
                c.rect(398 + bit * 19 + (bit // 4) * 6, 246, 13, 13, self.lit if on else self.faint)
            for bit in range(8):
                on = self.data >> (7 - bit) & 1
                c.rect(398 + bit * 19 + (bit // 4) * 6, 270, 13, 13, self.orange if on else self.faint)
            c.rect(604, 268, 170, 18, self.bg)
            self.text(604, 270, "%04X %02X" % shown, 2, self.mid)
        # The memory map fills, cell by cell, as the system comes in.
        across, down = self.CORE
        cells = int(across * down * self.load)
        if cells != self.cells:
            self.cells = cells
            for i in range(across * down):
                colour = self.faint
                if i < cells:
                    colour = self.hot if i == cells - 1 and self.load < 1.0 else self.lit
                c.rect(346 + (i % across) * 12, 294 + (i // across) * 12, 9, 9, colour)

        # The load bar, the status line, the lamps.
        gauge = int(48 * self.load)
        if gauge != self.gauge:
            self.gauge = gauge
            for seg in range(48):
                c.rect(16 + seg * 16, 380, 12, 24, self.lit if seg < gauge else self.faint)
            head = "%d%%" % int(self.load * 100)
            c.rect(c.w - 120, 350, 120, 20, self.bg)
            self.text(c.w - 16 - self.width(head, 2), 352, head, 2, self.lit)
        state = next(name for limit, name in self.STATES if self.load <= limit)
        if state != self.state:
            self.state = state
            c.rect(16, 350, 500, 20, self.bg)
            self.text(16, 352, state, 2, self.lit if self.load >= 1.0 else self.mid)
        if tick:
            self.drive_lamp = rand.random() < 0.6
        lamps = (True, self.load >= 1.0 or self.drive_lamp, True, self.load >= 1.0)
        for i, on in enumerate(lamps):
            c.rect(20 + i * 110, 448, 14, 14, (self.lit if i == 3 else self.orange) if on else self.faint)

    # 4. ready: one word, in amber, and nothing else on the panel.

    def _ready(self, age):
        if not self.ready_drawn:
            self.ready_drawn = True
            self.text(215, 208, "READY.", 9, self.lit, self.mid)
        block = self.lit if int(age * 2.5) % 2 == 0 else self.bg
        self.c.rect(544, 208, 40, 63, block)


class Pack:
    """The boot clips, as made by ``tools/make_bootart.py``.

    One file: the intro, the loop and the outro, in the panel's pixel format.
    A frame does not hold the whole picture, only the rows that changed since
    the frame before, deflated; the first frame of each clip holds every row.
    So frames are applied in order, on top of one another.
    """

    MAGIC = b"MWART2\n"

    def __init__(self, path):
        self.file = open(path, "rb")
        try:
            if self.file.read(len(self.MAGIC)) != self.MAGIC:
                raise ValueError("not a boot art pack this player reads")
            size = struct.unpack("<I", self.file.read(4))[0]
            index = json.loads(self.file.read(size).decode("ascii"))
            self.start = len(self.MAGIC) + 4 + size
            self.w, self.h, self.bpp = int(index["w"]), int(index["h"]), int(index["bpp"])
            self.fps = float(index["fps"])
            self.clips = {name: int(index["clips"][name]) for name in ("intro", "loop", "outro")}
            self.frames = index["frames"]
            if self.fps <= 0 or min(self.clips.values()) <= 0 or len(self.frames) != sum(self.clips.values()):
                raise ValueError("boot art pack index is wrong")
        except Exception:
            self.file.close()
            raise

    def patch(self, number):
        """One frame: [(first row, end row, pixels), ...], or None if damaged."""
        offset, length, runs = self.frames[number]
        self.file.seek(self.start + offset)
        try:
            data = zlib.decompress(self.file.read(length))
        except zlib.error:
            return None
        row, at, parts = self.w * self.bpp, 0, []
        for top, end in runs:
            size = (end - top) * row
            parts.append((top, end, data[at:at + size]))
            at += size
        return parts if at == len(data) else None

    def close(self):
        self.file.close()


class Film:
    """The boot sequence as clips: intro once, the loop until the deck is
    up, then the outro. Stands in for ``Sequence``, with the same interface.

    The pack holds one pixel format, the real display driver's. For the first
    seconds of boot the panel is on the firmware's framebuffer, in another
    format; the film waits, on a black panel, for the real driver, and only
    then starts. If that never comes it says so (``failed``) and the drawn
    sequence is used instead.

    Which frame is due is a matter of the clock, not of how many have been
    shown: a slow moment drops frames, it does not slow the film down.
    """

    PATIENCE = 12.0     # seconds to wait for a screen the pack can play on

    def __init__(self, canvas, pack):
        self.pack = pack
        self.c = canvas
        self.phase = None
        self.since = 0.0
        self.done = False
        self.failed = False
        self.load = 0.0
        self.facts = {}
        self.interval = 0.5 / pack.fps      # look twice a frame, to catch each one
        self.shown = None       # the frame on the canvas, counted through the pack
        self.leave = None       # the loop frame count at which the outro starts
        self.played = 0         # frames put on the canvas
        self.dropped = 0        # frames that were due but never shown alone

    def fits(self):
        c = self.c
        return c.bpp == self.pack.bpp and c.w >= self.pack.w and c.h >= self.pack.h

    @property
    def wants_panel(self):
        """False while waiting for a screen the clips can play on. Until
        then the panel is left to Linux, whose start-up text is better to
        look at than a black screen."""
        return self.phase not in (None, "wait")

    def retarget(self, canvas):
        self.c = canvas
        self.shown = None

    def step(self, t, ready):
        pack = self.pack
        if self.phase is None:
            self.phase, self.since = "wait", t
        if self.phase == "wait":
            if not self.fits():
                if t - self.since > self.PATIENCE:
                    self.failed = True
                return
            self.phase, self.since = "intro", t
        if not self.fits():
            return                      # between screens: hold, draw nothing
        intro, loop, outro = pack.clips["intro"], pack.clips["loop"], pack.clips["outro"]
        frame = int((t - self.since) * pack.fps)
        if self.phase == "intro":
            if frame < intro:
                return self._show(0, frame)
            self.phase, self.since, frame = "loop", t, 0
        if self.phase == "loop":
            # The outro picks up from the loop's last frame, so the cut is
            # made where the loop comes round, not wherever ready happened.
            if ready and self.leave is None:
                self.leave = (frame + loop - 1) // loop * loop
            if self.leave is None or frame < self.leave:
                return self._show(intro, frame % loop)
            self.phase, self.since, frame = "outro", t, 0
            self.load = 1.0
        if self.phase == "outro":
            if frame >= outro:
                self.done = True
                frame = outro - 1
            self._show(intro + loop, frame)

    def _show(self, first, frame):
        """Bring the canvas to ``frame`` of the clip starting at ``first``."""
        want = first + frame
        if want == self.shown:
            return
        # Frames build on one another. Carry on from the one showing if it is
        # earlier in this same clip; otherwise start from the clip's first.
        if self.shown is not None and first <= self.shown < want:
            start = self.shown + 1
        else:
            start = first
        if self.shown is not None:
            self.dropped += want - start
        c, pack = self.c, self.pack
        row = pack.w * c.bpp
        same = (c.w, c.h) == (pack.w, pack.h)
        left = (c.w - pack.w) // 2 * c.bpp
        top_edge = (c.h - pack.h) // 2
        step = c.w * c.bpp
        for number in range(start, want + 1):
            parts = pack.patch(number)
            if parts is None:
                continue
            for top, end, data in parts:
                if same:
                    c.buf[top * row:end * row] = data
                else:                   # a larger panel: centred
                    for y in range(end - top):
                        at = (top_edge + top + y) * step + left
                        c.buf[at:at + row] = data[y * row:(y + 1) * row]
                c._mark(top_edge + top, top_edge + end)
        self.shown = want
        self.played += 1

    def summary(self):
        return "film: %d frames shown, %d dropped" % (self.played, self.dropped)


def film(canvas, path=None):
    """A Film on the installed boot art, or None if there is none to play."""
    path = ART if path is None else path
    if not os.path.exists(path):
        return None
    try:
        return Film(canvas, Pack(path))
    except (OSError, ValueError, KeyError, TypeError, struct.error) as error:
        note("boot art unusable:", error)
        return None


# ------------------------------------------------------------------ data

def facts(width, height):
    """What the identity card reports about the machine. All of it true."""
    found = {"unit": "02", "memory": "UNKNOWN", "storage": "UNKNOWN",
             "display": "%dX%d" % (width, height)}
    try:
        with open("/proc/meminfo") as handle:
            found["memory"] = "%d MB" % (int(handle.readline().split()[1]) // 1024)
    except (OSError, ValueError, IndexError):
        pass
    try:
        disk = os.statvfs("/")
        found["storage"] = "%d GB" % (disk.f_bavail * disk.f_frsize // 2 ** 30)
    except (OSError, AttributeError):
        pass
    try:
        with open("/proc/device-tree/model") as handle:
            model = handle.read()
        digit = [ch for ch in model.split("Pi", 1)[1] if ch.isdigit()][:1]
        found["unit"] = "0" + digit[0] if digit else "00"
    except (OSError, IndexError):
        pass
    return found


# ---------------------------------------------------------------- device

def _read(path):
    with open(path) as handle:
        return handle.read().strip()


def _touch(path):
    try:
        with open(path, "w"):
            pass
    except OSError:
        pass


FONTS = ("/usr/share/consolefonts/Lat15-TerminusBold24x12.psf.gz",
         "/usr/share/consolefonts/Lat15-TerminusBold24x12.psf")


def set_font():
    """Put the writing font on the panel's console.

    The system's own font service runs while the sequence holds the console
    in graphics mode, where a font cannot be set; left to it, the shell comes
    up in the small default font."""
    for path in FONTS:
        if os.path.exists(path):
            try:
                done = subprocess.run(["setfont", path, "-C", TTY], timeout=6,
                                      stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
                note("font", done.returncode, done.stderr.decode("ascii", "replace").strip()[:120])
            except (OSError, subprocess.SubprocessError) as error:
                note("font failed:", error)
            return
    note("font not found")


class Console:
    """The panel's console, held in graphics mode.

    In graphics mode the kernel draws no text on the panel. Two things work
    against holding it there. systemd puts the console back to text when it
    starts the login on it, so ``hold`` is called every frame and says when
    it had to take the screen back. And systemd hangs the console up at that
    same moment, which kills every handle already open on it: from then on
    each request fails with an input/output error. So a failed request opens
    the console afresh and asks once more. Without that, the sequence could
    never give the panel back, and the shell came up behind a black screen.
    """

    def __init__(self, path=TTY):
        self.path = path
        self.fd = None
        self.took = False
        self.ioctl = None
        try:
            import fcntl
            self.ioctl = fcntl.ioctl
        except ImportError:
            return
        self._open()

    def _open(self):
        if self.fd is not None:
            try:
                os.close(self.fd)
            except OSError:
                pass
        try:
            self.fd = os.open(self.path, os.O_RDWR | os.O_NOCTTY)
        except OSError:
            self.fd = None
        return self.fd is not None

    def _ask(self, request, arg):
        """One request of the console; on a dead handle, reopen and repeat."""
        try:
            return self.ioctl(self.fd, request, arg)
        except OSError:
            if not self._open():
                raise
            note("console reopened")
            return self.ioctl(self.fd, request, arg)

    def _mode(self):
        try:
            return struct.unpack("i", self._ask(KDGETMODE, b"\0\0\0\0"))[0]
        except (OSError, struct.error):
            return None

    def hold(self):
        """Make sure the console is in graphics mode. True if it was not."""
        if self.fd is None or self._mode() == KD_GRAPHICS:
            return False
        try:
            self._ask(KDSETMODE, KD_GRAPHICS)
            self.took = True
        except OSError:
            pass
        return True

    def clear(self):
        """Wipe the text off the console (it must be in text mode)."""
        if self.fd is None and not self._open():
            return
        try:
            os.write(self.fd, b"\x1b[2J\x1b[H")
        except OSError:
            if self._open():
                try:
                    os.write(self.fd, b"\x1b[2J\x1b[H")
                except OSError:
                    pass

    def bounce(self, meanwhile=None):
        """Through text mode and back. Leaving graphics mode is what makes
        the kernel put a newly arrived display driver's picture on the panel;
        while we hold graphics mode it never does, and the panel stays dark."""
        if self.fd is None:
            return
        try:
            self._ask(KDSETMODE, KD_TEXT)
            time.sleep(0.15)
            if meanwhile:
                meanwhile()      # text mode is the only time a font can be set
            self._ask(KDSETMODE, KD_GRAPHICS)
        except OSError as error:
            note("bounce failed:", error)

    def release(self):
        """Back to text. True if the console took it. The writing shell
        paints its whole screen again as soon as this has happened."""
        if self.ioctl is None:
            return False
        freed = False
        for attempt in range(3):
            # Always on a fresh handle: the old one may be long dead.
            if self._open():
                try:
                    self.ioctl(self.fd, KDSETMODE, KD_TEXT)
                    freed = True
                    break
                except OSError as error:
                    note("back to text failed:", error)
            else:
                note("console would not open")
            time.sleep(0.1)
        note("console back to text" if freed else "CONSOLE LEFT IN GRAPHICS MODE")
        if self.fd is not None:
            try:
                os.close(self.fd)
            except OSError:
                pass
        self.fd = None
        return freed


def _stop(signum, frame):
    raise SystemExit(0)


def hush():
    """Stop systemd printing its start-up lines on the console.

    Those lines are welcome before the sequence has the panel and unwelcome
    after: one printed later would land on top of the writing shell. systemd
    takes this signal to mean "no more status output".
    """
    try:
        os.kill(1, signal.SIGRTMIN + 21)
        note("systemd status off")
    except (AttributeError, OSError, ValueError) as error:
        note("could not quiet systemd:", error)


def note(*words):
    """A line in the sequence's own log, for the report the Pi writes back."""
    try:
        with open(LOG, "a") as handle:
            handle.write("%.2f %s\n" % (time.monotonic(), " ".join(str(w) for w in words)))
    except OSError:
        pass


class Screen:
    """The framebuffer, which is not the same device all the way through boot.

    The firmware hands Linux a simple framebuffer; some seconds later the real
    display driver takes its place, as a new ``fb0`` that may have another
    pixel format. A file opened on the old one is then dead. ``changed`` says
    when that has happened, and ``open`` attaches to whatever is there now.
    """

    def __init__(self, path=FB, sys_path=FB_SYS):
        self.path, self.sys = path, sys_path
        self.fd = None
        self.shape = None

    def look(self):
        """(name, width, height, bytes a pixel, bytes a row), or None."""
        try:
            width, height = (int(n) for n in _read(self.sys + "/virtual_size").split(","))
            bpp = int(_read(self.sys + "/bits_per_pixel")) // 8
            stride = int(_read(self.sys + "/stride"))
            name = _read(self.sys + "/name")
        except (OSError, ValueError):
            return None
        if bpp not in (2, 3, 4) or width < 320 or height < 200 or stride < width * bpp:
            return None
        return name, width, height, bpp, stride

    def changed(self):
        return self.fd is None or self.look() != self.shape

    def open(self):
        """Attach to the framebuffer as it is now. True if there is one."""
        self.close()
        shape = self.look()
        if shape is None:
            return False
        try:
            self.fd = os.open(self.path, os.O_RDWR)
        except OSError:
            return False
        self.shape = shape
        note("wake", self.wake())
        return True

    def wake(self):
        """Ask the driver to put this framebuffer on the panel, now.

        A display driver that arrives while the console is in graphics mode
        is never told to show anything. Setting its own mode back on it, with
        the force flag, is how the kernel's console does it."""
        try:
            import fcntl
            var = bytearray(160)
            fcntl.ioctl(self.fd, FBIOGET_VSCREENINFO, var)
            struct.pack_into("I", var, 84, FB_ACTIVATE_FORCE)
            fcntl.ioctl(self.fd, FBIOPUT_VSCREENINFO, var)
            fcntl.ioctl(self.fd, FBIOBLANK, 0)
            return "ok"
        except ImportError:
            return "no fcntl"
        except OSError as error:
            return "failed: %s" % error

    def close(self):
        if self.fd is not None:
            try:
                os.close(self.fd)
            except OSError:
                pass
        self.fd = None

    def write(self, first, data):
        """Rows of pixels, starting at row ``first``. False if the device died
        or is not there: between the firmware's framebuffer going and the
        real driver's arriving there is, for a moment, no screen at all."""
        if self.fd is None:
            return False
        _, width, _, bpp, stride = self.shape
        row_bytes = width * bpp
        try:
            if stride == row_bytes:
                os.lseek(self.fd, first * stride, os.SEEK_SET)
                os.write(self.fd, data)
            else:
                for i in range(len(data) // row_bytes):
                    os.lseek(self.fd, (first + i) * stride, os.SEEK_SET)
                    os.write(self.fd, data[i * row_bytes:(i + 1) * row_bytes])
        except OSError as error:
            note("write failed:", error)
            self.close()
            return False
        return True


def run():
    try:
        os.makedirs(FLAGS, exist_ok=True)
        os.chmod(FLAGS, 0o1777)
        for stale in (READY, DONE, LOG):
            if os.path.exists(stale):
                os.remove(stale)
    except OSError:
        pass
    signal.signal(signal.SIGTERM, _stop)
    note("started")
    console = None
    screen = Screen()
    try:
        # The first framebuffer appears a few seconds into boot.
        deadline = time.monotonic() + 30
        while not screen.open():
            if time.monotonic() > deadline:
                note("no framebuffer")
                return 1
            time.sleep(0.1)
        note("screen", *screen.shape)
        _, width, height, bpp, _ = screen.shape
        canvas = Canvas(width, height, bpp)
        drawn = Sequence(canvas)
        drawn.facts = facts(width, height)
        sequence = film(canvas) or drawn
        note("playing", type(sequence).__name__)
        console = Console()
        owned = False               # whether the sequence has taken the panel yet
        if getattr(sequence, "wants_panel", True):
            set_font()
        # Otherwise Linux's start-up text is on the panel, and it keeps the
        # size it started in: changing the font halfway through looks untidy.
        start = time.monotonic()
        repaint = checked = 0.0
        said = None
        while not sequence.done:
            now = time.monotonic() - start
            if now > GIVE_UP:
                note("gave up")
                break
            if now - checked > 0.25:
                checked = now
                if screen.changed():
                    # The display driver changed under us: follow it. Until
                    # the new one is there, keep looking and draw nothing.
                    if not screen.open():
                        checked = 0.0
                        time.sleep(0.1)
                        continue
                    note("screen", *screen.shape)
                    # A new driver's console starts in the small default
                    # font; the shell must find the writing font in place.
                    if owned:
                        console.bounce(set_font)
                    else:
                        # Still in text mode, and the film is about to start.
                        # Wipe the start-up text first, so the change of font
                        # happens on an empty screen and is not seen.
                        console.clear()
                        set_font()
                    _, width, height, bpp, _ = screen.shape
                    canvas = Canvas(width, height, bpp)
                    drawn.facts["display"] = "%dX%d" % (width, height)
                    sequence.retarget(canvas)
                    if sequence is not drawn:
                        drawn.retarget(canvas)
            sequence.step(now, os.path.exists(READY))
            if getattr(sequence, "failed", False):
                # No screen the clips can play on: draw the sequence instead.
                note("film gave up; drawing")
                drawn.retarget(canvas)
                sequence = drawn
                start = time.monotonic()
                repaint = checked = 0.0
                continue
            if not getattr(sequence, "wants_panel", True):
                # Not ours yet: Linux's start-up text stays on the panel.
                canvas.dirty()
            else:
                if not owned:
                    owned = True
                    hush()
                    note("panel taken")
                # Take the screen back the moment anything resets it, and
                # repaint all of it; once a second regardless.
                if console.hold() or now - repaint > 1.0:
                    repaint = now
                    canvas.lo, canvas.hi = 0, height
                band = canvas.dirty()
                if band and not screen.write(*band):
                    checked = 0.0
            if sequence.phase != said:
                said = sequence.phase
                note("stage", said, "ready" if os.path.exists(READY) else "waiting")
            spent = time.monotonic() - start - now
            time.sleep(max(0.004, getattr(sequence, "interval", 0.08) - spent))
        note("finished in", sequence.phase)
        if hasattr(sequence, "summary"):
            note(sequence.summary(), "in %.1f s" % (time.monotonic() - start))
    except SystemExit:
        note("stopped")
        raise
    except Exception:
        import traceback
        note("failed:", traceback.format_exc())
        raise
    finally:
        # Leave a black panel behind. The console does not repaint cells it
        # believes are already blank, so anything left here would show
        # through the writing shell.
        if screen.fd is not None:
            _, width, height, bpp, _ = screen.shape
            screen.write(0, bytes(width * bpp * height))
        screen.close()
        if console is not None:
            console.release()
            set_font()
        _touch(DONE)
    return 0


# --------------------------------------------------------------- preview

def png(canvas):
    """The canvas as PNG bytes (32-bit canvases only)."""
    buf, w, h = canvas.buf, canvas.w, canvas.h
    rgb = bytearray(w * h * 3)
    rgb[0::3], rgb[1::3], rgb[2::3] = buf[2::4], buf[1::4], buf[0::4]
    raw = b"".join(b"\0" + bytes(rgb[y * w * 3:(y + 1) * w * 3]) for y in range(h))

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def preview(folder, ready_at=18.5, seed=7):
    """Render the sequence at 12 frames a second; keep a few stills."""
    os.makedirs(folder, exist_ok=True)
    canvas = Canvas(800, 480, 4)
    sequence = Sequence(canvas, random.Random(seed))
    wanted = {0.6: "1-warm", 7.5: "2-self-test", 14.5: "3-spin-up-a", 18.0: "3-spin-up-b"}
    frame, saved, ended = 0, [], None
    while not sequence.done and frame < 12 * 60:
        t = frame / 12.0
        sequence.step(t, t >= ready_at)
        canvas.dirty()
        if sequence.phase == "ready" and ended is None:
            ended = t
            wanted[round(t + 0.5, 3)] = "4-ready"
        for at in sorted(wanted):
            if t >= at:
                path = os.path.join(folder, wanted.pop(at) + ".png")
                with open(path, "wb") as handle:
                    handle.write(png(canvas))
                saved.append(path)
        frame += 1
    return saved


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--preview"] and len(argv) == 2:
        for path in preview(argv[1]):
            print(path)
        return 0
    if argv[:1] == ["--restore"]:
        Console().release()
        _touch(DONE)
        return 0
    return run()


if __name__ == "__main__":
    sys.exit(main())
