"""The curses front end: keys in, frames out, and nothing else.

STATUS: this module has never run against a real terminal. It was written on a
Windows host, which has no ``curses`` module. Its control flow is exercised by
``tests/test_tui.py`` against a fake ``curses`` object, which catches typos and
wrong call shapes but proves nothing about what the Linux console actually
sends or draws. Things to check on the device are listed in ``DEPLOY.md``.

``curses`` is passed in rather than imported at the top so the fake can be
substituted and so importing this module never fails on the host.

Key names produced (see :func:`decode`):

* a single printable character is itself;
* ``enter tab backspace delete esc up down left right home end pageup
  pagedown resize``;
* ``ctrl+a`` .. ``ctrl+z`` (except the ones a terminal cannot tell apart from
  Enter, Tab and Backspace: Ctrl+M, Ctrl+J, Ctrl+I, Ctrl+H);
* ``alt+<key>``: the Linux console sends Alt as an ESC prefix, so ESC followed
  quickly by a key is that key with Alt. A lone ESC is ``esc``.
"""

import locale
import os
import select
import struct

ESC = "\x1b"
ALT_WAIT_MS = 40      # how long a lone ESC waits to see if it is an Alt prefix
IDLE_WAIT_MS = 200    # redraw/autosave tick while nothing is animating
FAST_WAIT_MS = 30     # tick while text is being typed out
DRAIN_LIMIT = 256     # keys applied between two redraws, at most


def _special_keys(curses):
    names = {
        "KEY_UP": "up", "KEY_DOWN": "down", "KEY_LEFT": "left",
        "KEY_RIGHT": "right", "KEY_HOME": "home", "KEY_END": "end",
        "KEY_PPAGE": "pageup", "KEY_NPAGE": "pagedown", "KEY_DC": "delete",
        "KEY_BACKSPACE": "backspace", "KEY_ENTER": "enter",
        "KEY_RESIZE": "resize", "KEY_FIND": "home", "KEY_SELECT": "end",
        "KEY_A1": "home", "KEY_C1": "end",
    }
    table = {}
    for attribute, name in names.items():
        code = getattr(curses, attribute, None)
        if code is not None:
            table[code] = name
    for number in range(1, 13):                 # the control strip's keys are F1 to F4
        code = getattr(curses, "KEY_F%d" % number, None)
        if code is not None:
            table[code] = "f%d" % number
    return table


class Dial:
    """The jog dial on the lid: a rotary encoder Linux presents as an input
    device that reports +1 or -1 for each click. It is not a keyboard, so the
    terminal never hears it; it is read here and turned into the key names
    "dial+" (clockwise) and "dial-".

    Absent (no dial fitted, or not Linux), ``fd`` is None and nothing changes.
    """

    EVENT = "llHHi"         # struct input_event: time (two longs), type, code, value
    EV_REL = 2

    def __init__(self, root="/sys/class/input", dev="/dev/input"):
        self.fd = None
        self.size = struct.calcsize(self.EVENT)
        self.rest = b""
        try:
            for entry in sorted(os.listdir(root)):
                if not entry.startswith("event"):
                    continue
                try:
                    with open(os.path.join(root, entry, "device", "name")) as handle:
                        name = handle.read().strip().lower()
                except OSError:
                    continue
                if "rotary" in name:
                    self.fd = os.open(os.path.join(dev, entry), os.O_RDONLY | os.O_NONBLOCK)
                    break
        except OSError:
            self.fd = None

    def read(self):
        """The clicks waiting, as key names, oldest first."""
        if self.fd is None:
            return []
        try:
            data = self.rest + os.read(self.fd, self.size * 64)
        except BlockingIOError:
            return []
        except OSError:
            self.fd = None      # the device went away
            return []
        whole = len(data) // self.size * self.size
        self.rest = data[whole:]
        return self.names(data[:whole])

    def names(self, data):
        found = []
        for at in range(0, len(data), self.size):
            _, _, kind, _, value = struct.unpack(self.EVENT, data[at:at + self.size])
            if kind == self.EV_REL and value:
                found.extend(["dial+" if value > 0 else "dial-"] * min(8, abs(value)))
        return found


class SaveLamp:
    """The LED on the lid, if it has been wired to a pin the Pi drives
    (CONTROLS.md): lit while every word is on the card, dark while there is
    typing not yet written, flashing if a save has failed."""

    PATH = "/sys/class/leds/magwrite-save/brightness"

    def __init__(self, path=None):
        self.path = self.PATH if path is None else path
        self.shown = None
        self.there = os.path.exists(self.path)

    def show(self, state, beat=0):
        if not self.there:
            return
        if state == "SAVED":
            lit = True
        elif state == "EDITED":
            lit = False
        else:
            lit = beat % 2 == 0     # a failed save
        if lit != self.shown:
            self.shown = lit
            try:
                with open(self.path, "w") as handle:
                    handle.write("1" if lit else "0")
            except OSError:
                self.there = False


def decode_char(char):
    """Name for one character read from the terminal (not ESC)."""
    if char in ("\r", "\n"):
        return "enter"
    if char == "\t":
        return "tab"
    if char in ("\x7f", "\x08"):
        return "backspace"
    code = ord(char)
    if 1 <= code <= 26:
        return "ctrl+" + chr(code + 96)
    if code < 32:
        return ""
    return char if char.isprintable() else ""


class Keys:
    """Reads key names from a curses window."""

    def __init__(self, curses, window, dial=None):
        self.curses = curses
        self.window = window
        self.special = _special_keys(curses)
        self.dial = dial
        self.waiting = []       # dial clicks read but not yet handed out

    def _get(self, wait_ms):
        self.window.timeout(wait_ms)
        try:
            return self.window.get_wch()
        except self.curses.error:
            return None

    def read(self, wait_ms):
        """Return the next key name, or ``None`` if none came in time."""
        if self.waiting:
            return self.waiting.pop(0)
        if self.dial is not None and self.dial.fd is not None:
            # Wait on the keyboard and the dial together, so a turn of the
            # dial is acted on at once and not at the end of the wait.
            try:
                ready, _, _ = select.select([0, self.dial.fd], [], [], wait_ms / 1000.0)
            except (OSError, ValueError):
                ready = [0]
            if self.dial.fd in ready:
                self.waiting.extend(self.dial.read())
                if self.waiting:
                    return self.waiting.pop(0)
            wait_ms = 0 if 0 not in ready else ALT_WAIT_MS
        raw = self._get(wait_ms)
        if raw is None:
            return None
        if isinstance(raw, int):
            return self.special.get(raw, "")
        if raw != ESC:
            return decode_char(raw)
        follow = self._get(ALT_WAIT_MS)
        if follow is None:
            return "esc"
        if isinstance(follow, int):
            name = self.special.get(follow, "")
            return "alt+" + name if name else ""
        if follow == ESC:
            return "esc"
        if follow in ("[", "O"):
            # An escape sequence curses did not recognise. Swallow it whole so
            # its bytes are never typed into the document.
            for _ in range(16):
                tail = self._get(ALT_WAIT_MS)
                if tail is None or isinstance(tail, int) or "@" <= tail <= "~":
                    break
            return ""
        name = decode_char(follow)
        if len(name) == 1:
            name = name.lower()
        return "alt+" + name if name else ""


def _attributes(curses):
    return {
        "normal": curses.A_NORMAL,
        "bold": curses.A_BOLD,
        "dim": curses.A_DIM,
        "reverse": curses.A_REVERSE,
        "bold+reverse": curses.A_BOLD | curses.A_REVERSE,
    }


def draw(curses, window, frame, attributes):
    window.erase()
    for y, row in enumerate(frame.rows):
        x = 0
        for text, style in row:
            try:
                window.addstr(y, x, text, attributes.get(style, 0))
            except curses.error:
                # Writing the bottom-right cell raises after drawing it.
                pass
            x += len(text)
    try:
        if frame.cursor is None:
            curses.curs_set(0)
        else:
            curses.curs_set(1)
            window.move(frame.cursor[0], frame.cursor[1])
    except curses.error:
        pass
    window.refresh()


def announce(environ=None):
    """Tell whoever is waiting that the first screen is drawn.

    At boot the panel still shows the boot sequence while the shell loads
    underneath it. The login script names a file in WRITERDECK_READY_FLAG;
    creating it is the signal to lift the sequence and show the shell.
    """
    import os
    flag = (os.environ if environ is None else environ).get("WRITERDECK_READY_FLAG")
    if flag:
        try:
            with open(flag, "w"):
                pass
        except OSError:
            pass


def diary(*words):
    """A line in the boot log, when the login script asked for one."""
    import os
    import time
    path = os.environ.get("WRITERDECK_BOOT_LOG")
    if path:
        try:
            with open(path, "a") as handle:
                handle.write("%.2f %s\n" % (time.monotonic(), " ".join(str(w) for w in words)))
        except OSError:
            pass


def ink_sequence(ink):
    """What sets the Linux console's colours to an ink: (normal, bold, dim).

    The console draws normal text in colour 7, bold in 15 and dim in 8;
    10 and 11 are the same two again, for programs that ask for "bright".
    Changing a colour recolours everything already on the screen.
    """
    normal, bold, dim = ink
    pairs = (("7", normal), ("a", normal), ("f", bold), ("b", bold), ("8", dim))
    return "".join("\033]P%s%s" % pair for pair in pairs)


def paint_ink(ink, environ=None, write=None):
    """Put an ink on the panel. Only the Linux console understands this;
    anywhere else (a terminal window on a PC) nothing is written."""
    import os
    if (os.environ if environ is None else environ).get("TERM") != "linux":
        return False
    try:
        (write or (lambda data: os.write(1, data)))(ink_sequence(ink).encode("ascii"))
    except OSError:
        return False
    return True


class Unveiling:
    """Watches for the boot sequence letting go of the panel.

    The first screen was drawn underneath the sequence. When the sequence
    leaves (the login script names the file that says so in
    WRITERDECK_SHOWN_FLAG), every cell is painted again from scratch, so
    nothing of the sequence is left showing through.
    """

    PATIENCE = 60.0     # seconds to keep looking before giving up

    def __init__(self, environ=None, clock=None):
        import os
        import time
        self._exists = os.path.exists
        self._clock = clock or time.monotonic
        self.flag = (os.environ if environ is None else environ).get("WRITERDECK_SHOWN_FLAG")
        self.until = self._clock() + self.PATIENCE

    @property
    def waiting(self):
        return bool(self.flag)

    def check(self, window):
        """True once, when the panel has just become ours."""
        if not self.flag:
            return False
        if self._exists(self.flag):
            self.flag = None
            diary("panel is ours: repainting")
            try:
                window.clearok(True)      # the next refresh repaints everything
            except Exception:
                pass
            return True
        if self._clock() > self.until:
            self.flag = None
            diary("gave up waiting for the panel")
        return False


def loop(curses, window, app):
    """Run until the app asks to exit. Input is always applied before drawing."""
    keys = Keys(curses, window, Dial())
    lamp = SaveLamp()
    beat = 0
    attributes = _attributes(curses)
    unveiling = Unveiling()
    first = True
    ink = None
    while not app.exit_request:
        rows, cols = window.getmaxyx()
        wanted = getattr(app, "ink", None)
        if wanted and wanted != ink:
            ink = wanted
            paint_ink(ink)
        unveiling.check(window)
        draw(curses, window, app.render(cols, rows), attributes)
        if first:
            first = False
            announce()
            diary("first screen drawn", cols, "x", rows)
        wait = FAST_WAIT_MS if app.animating or unveiling.waiting else IDLE_WAIT_MS
        name = keys.read(wait)
        drained = 0
        while name is not None and not app.exit_request:
            if name:
                app.key(name)
            drained += 1
            if drained >= DRAIN_LIMIT:
                break
            name = keys.read(0)
        app.tick()
        beat += 1
        lamp.show(getattr(app, "save_state", "SAVED"), beat)


def run(app, curses=None):
    """Set the terminal up, run the loop, and always put the terminal back."""
    if curses is None:
        import curses
    try:
        locale.setlocale(locale.LC_ALL, "")
    except locale.Error:
        pass
    if hasattr(curses, "set_escdelay"):
        try:
            curses.set_escdelay(ALT_WAIT_MS)
        except curses.error:
            pass
    window = curses.initscr()
    try:
        curses.noecho()
        curses.raw()  # Ctrl+S, Ctrl+Q, Ctrl+Z and Ctrl+C arrive as keys
        window.keypad(True)
        try:
            # Keep the console's own colours (amber on black). No colour pairs
            # are defined anywhere; styles are bold, dim and reverse only.
            curses.start_color()
            curses.use_default_colors()
        except curses.error:
            pass
        loop(curses, window, app)
    finally:
        try:
            window.keypad(False)
            curses.noraw()
            curses.echo()
            curses.curs_set(1)
        except curses.error:
            pass
        curses.endwin()
