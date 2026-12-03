"""The curses front end against a FAKE curses.

Read this before trusting it. The development host has no ``curses`` module, so
``tui.py`` cannot be run for real here. These tests drive it with a stand-in
object that records what was drawn and plays back scripted input. They prove the
control flow: keys are decoded, applied before drawing, frames reach the window
inside its bounds, and the terminal is restored on the way out. They do not
prove that the Linux console sends these codes or renders these attributes.
"""

import unittest

from writerdeck import tui
from writerdeck.tests.helpers import TempDirCase

KEY_CODES = {
    "KEY_UP": 259, "KEY_DOWN": 258, "KEY_LEFT": 260, "KEY_RIGHT": 261,
    "KEY_HOME": 262, "KEY_END": 360, "KEY_PPAGE": 339, "KEY_NPAGE": 338,
    "KEY_DC": 330, "KEY_BACKSPACE": 263, "KEY_ENTER": 343, "KEY_RESIZE": 410,
}


class FakeWindow:
    def __init__(self, curses, clock, script, rows=20, cols=66):
        self.curses = curses
        self.clock = clock
        self.script = list(script)
        self.rows = rows
        self.cols = cols
        self.wait = 0
        self.cells = []
        self.attrs = {}
        self.screens = []
        self.cursor = None
        self.idle_reads = 0
        self.keypad_on = None
        self.erase()

    def keypad(self, flag):
        self.keypad_on = flag

    def timeout(self, milliseconds):
        self.wait = milliseconds

    def get_wch(self):
        if self.script:
            item = self.script.pop(0)
            if callable(item):
                item = item(self)
        else:
            item = None
            self.idle_reads += 1
            if self.idle_reads > 5000:
                raise AssertionError("the loop never exited")
        if item is None:
            self.clock.advance(max(self.wait, 0) / 1000.0)
            raise self.curses.error("no input")
        return item

    def getmaxyx(self):
        return self.rows, self.cols

    def erase(self):
        self.cells = [[" "] * self.cols for _ in range(self.rows)]
        self.attrs = {}

    def addstr(self, y, x, text, attr=0):
        if not (0 <= y < self.rows and 0 <= x < self.cols):
            raise AssertionError("addstr outside the window: %r" % ((y, x),))
        if x + len(text) > self.cols:
            raise AssertionError("addstr runs past the right edge at row %d" % y)
        for offset, char in enumerate(text):
            self.cells[y][x + offset] = char
        self.attrs[y] = attr
        if y == self.rows - 1 and x + len(text) == self.cols:
            raise self.curses.error("bottom-right cell")  # as real curses does

    def move(self, y, x):
        if not (0 <= y < self.rows and 0 <= x < self.cols):
            raise AssertionError("cursor outside the window: %r" % ((y, x),))
        self.cursor = (y, x)

    def refresh(self):
        self.screens.append(["".join(row) for row in self.cells])


class FakeCurses:
    A_NORMAL, A_BOLD, A_DIM, A_REVERSE = 0, 1, 2, 4

    class error(Exception):
        pass

    def __init__(self, clock, script, rows=20, cols=66):
        for name, code in KEY_CODES.items():
            setattr(self, name, code)
        self.log = []
        self.window = FakeWindow(self, clock, script, rows, cols)

    def initscr(self):
        self.log.append("initscr")
        return self.window

    def __getattr__(self, name):
        if name in ("noecho", "echo", "raw", "noraw", "start_color",
                    "use_default_colors", "curs_set", "set_escdelay", "endwin"):
            return lambda *args: self.log.append(name)
        raise AttributeError(name)


class DecodeTests(TempDirCase):
    def read_all(self, script):
        curses = FakeCurses(self.clock, script)
        reader = tui.Keys(curses, curses.window)
        names = []
        while curses.window.script:
            name = reader.read(100)
            if name is not None:
                names.append(name)
        return names

    def test_plain_keys(self):
        self.assertEqual(self.read_all(["a", "Z", " ", "é", "\r", "\n", "\t", "\x7f", "\x08"]),
                         ["a", "Z", " ", "é", "enter", "enter", "tab", "backspace", "backspace"])

    def test_control_chords(self):
        self.assertEqual(self.read_all(["\x13", "\x1a", "\x0f", "\x17", "\x04", "\x16"]),
                         ["ctrl+s", "ctrl+z", "ctrl+o", "ctrl+w", "ctrl+d", "ctrl+v"])

    def test_special_keys(self):
        codes = [KEY_CODES[n] for n in ("KEY_UP", "KEY_NPAGE", "KEY_DC", "KEY_BACKSPACE", "KEY_RESIZE")]
        self.assertEqual(self.read_all(codes + [9999]),
                         ["up", "pagedown", "delete", "backspace", "resize", ""])

    def test_escape_alone_and_alt_prefix(self):
        self.assertEqual(self.read_all(["\x1b", None, "x"]), ["esc", "x"])
        self.assertEqual(self.read_all(["\x1b", "q"]), ["alt+q"])
        self.assertEqual(self.read_all(["\x1b", "Q"]), ["alt+q"])
        self.assertEqual(self.read_all(["\x1b", "\x7f"]), ["alt+backspace"])
        self.assertEqual(self.read_all(["\x1b", KEY_CODES["KEY_LEFT"]]), ["alt+left"])
        self.assertEqual(self.read_all(["\x1b", "\x1b", None]), ["esc"])

    def test_unknown_escape_sequences_are_swallowed_not_typed(self):
        self.assertEqual(self.read_all(["\x1b", "[", "1", ";", "5", "C", "a"]), ["", "a"])
        self.assertEqual(self.read_all(["\x1b", "O", "P", "b"]), ["", "b"])


class LoopTests(TempDirCase):
    def run_script(self, script, rows=20, cols=66, effects=False):
        app = self.make_app(effects=effects)
        app.strict = False
        curses = FakeCurses(self.clock, script, rows, cols)
        tui.run(app, curses)
        return app, curses

    def test_type_autosave_and_quit(self):
        script = list("Hello deck") + [None] * 12 + ["\x1b", "q"]
        app, curses = self.run_script(script)
        self.assertEqual(app.exit_request, "shell")
        self.assertEqual(self.read("untitled.md"), "Hello deck\n")
        window = curses.window
        self.assertTrue(any("Hello deck" in screen[0] for screen in window.screens))
        saved = [s for s in window.screens if "SAVED" in s[-1] and "Hello deck" in s[0]]
        self.assertTrue(saved)
        self.assertIn("untitled", saved[-1][-1])
        self.assertLess(curses.log.index("initscr"), curses.log.index("raw"))
        self.assertEqual(curses.log[-1], "endwin")
        self.assertTrue(window.keypad_on is False)

    def test_a_burst_of_keys_is_applied_before_the_next_redraw(self):
        script = list("abcdefghij" * 5) + ["\x1b", "q"]
        app, curses = self.run_script(script)
        self.assertEqual(self.read("untitled.md"), "abcdefghij" * 5 + "\n")
        # One draw before the burst, at most a couple after: not one per key.
        self.assertLess(len(curses.window.screens), 6)

    def test_menu_navigation_and_small_terminal(self):
        # The second None ends the burst, so the menu is drawn before the next key.
        script = (["\x1b", None, None, "\x1b", None, None] + [KEY_CODES["KEY_DOWN"]] * 4 + ["\r", "d"]
                  + list("Notes") + ["\r"] + list("x") + ["\x1b", "q"])
        app, curses = self.run_script(script, rows=12, cols=40)
        self.assertEqual(app.exit_request, "shell")
        self.assertEqual(self.read("Notes.md"), "x\n")
        self.assertTrue(any("PAGE MENU" in screen[0] for screen in curses.window.screens))
        self.assertTrue(any("MAGWRITE" in screen[0] for screen in curses.window.screens))

    def test_terminal_steps_aside_runs_a_shell_and_comes_back(self):
        import signal
        ran, said = [], []
        curses = FakeCurses(self.clock, [], 20, 66)
        window = curses.initscr()
        window.clearok = lambda flag: said.append(("clearok", flag))
        before = signal.getsignal(signal.SIGINT)
        tui.terminal(curses, window, run=lambda argv, env: ran.append((argv, env)), write=said.append)
        self.assertEqual(len(ran), 1)
        self.assertEqual(ran[0][1]["MAGWRITE_DECK"], "1")
        self.assertNotIn("WRITERDECK_READY_FLAG", ran[0][1])
        self.assertIn("exit", said[0])
        self.assertEqual(said[-1], ("clearok", True))
        self.assertIs(signal.getsignal(signal.SIGINT), before)   # Ctrl+C handed back

    def test_the_first_screen_is_announced(self):
        import os
        import tempfile
        flag = os.path.join(tempfile.mkdtemp(), "ready")
        tui.announce({})                                  # nothing asked for
        tui.announce({"WRITERDECK_READY_FLAG": flag})
        self.assertTrue(os.path.exists(flag))
        tui.announce({"WRITERDECK_READY_FLAG": "/no/such/folder/ready"})   # never raises

    def test_the_panel_is_repainted_when_the_boot_sequence_leaves(self):
        import os
        import tempfile
        flag = os.path.join(tempfile.mkdtemp(), "done")

        class Window:
            cleared = 0

            def clearok(self, yes):
                self.cleared += 1

        window = Window()
        idle = tui.Unveiling({})
        self.assertFalse(idle.waiting)
        self.assertFalse(idle.check(window))
        now = [0.0]
        unveiling = tui.Unveiling({"WRITERDECK_SHOWN_FLAG": flag}, clock=lambda: now[0])
        self.assertTrue(unveiling.waiting)
        self.assertFalse(unveiling.check(window))         # sequence still up
        with open(flag, "w"):
            pass
        self.assertTrue(unveiling.check(window))          # gone: repaint once
        self.assertFalse(unveiling.check(window))
        self.assertEqual(window.cleared, 1)
        self.assertFalse(unveiling.waiting)
        patient = tui.Unveiling({"WRITERDECK_SHOWN_FLAG": flag + "-never"}, clock=lambda: now[0])
        now[0] = 1000.0
        self.assertFalse(patient.check(window))           # gives up looking
        self.assertFalse(patient.waiting)

    def test_ink_is_painted_only_on_the_linux_console(self):
        ink = ("ff8c00", "ffb028", "964e00")
        written = []
        self.assertFalse(tui.paint_ink(ink, {"TERM": "xterm-256color"}, written.append))
        self.assertFalse(tui.paint_ink(ink, {}, written.append))
        self.assertEqual(written, [])
        self.assertTrue(tui.paint_ink(ink, {"TERM": "linux"}, written.append))
        self.assertEqual(written, [b"\x1b]P7ff8c00\x1b]Paff8c00\x1b]Pfffb028\x1b]Pbffb028\x1b]P8964e00"])

    def test_a_second_ink_is_colour_3_and_its_bold_is_11(self):
        esc = chr(27)
        self.assertEqual(
            tui.ink_sequence(("e6e2d0", "ffffff", "8a877c"), ("ff8c00", "ffb028")),
            esc + "]P7e6e2d0" + esc + "]Pae6e2d0" + esc + "]Pfffffff" + esc + "]Pbffb028"
            + esc + "]P88a877c" + esc + "]P3ff8c00")

    def test_the_second_ink_is_a_colour_pair_and_its_absence_is_survived(self):
        class Colours(FakeCurses):
            def init_pair(self, pair, fg, bg):
                self.log.append(("init_pair", pair, fg, bg))

            def color_pair(self, pair):
                return 256 * pair

        curses = Colours(self.clock, [])
        styles = tui._attributes(curses)
        self.assertIn(("init_pair", 1, 3, -1), curses.log)
        self.assertEqual(styles["trim"], 256)
        self.assertEqual(styles["trim+bold"], 256 | curses.A_BOLD)
        self.assertEqual(styles["trim+reverse"], 256 | curses.A_REVERSE)
        self.assertEqual(styles["bold+reverse"], curses.A_REVERSE)   # see _attributes
        plain = tui._attributes(FakeCurses(self.clock, []))          # no colours to be had
        self.assertEqual(plain["trim+reverse"], curses.A_REVERSE)
        self.assertEqual(plain["trim+bold"], curses.A_BOLD)

    def test_dial_clicks_become_key_names(self):
        import struct
        dial = tui.Dial(root="/no/such/place")
        self.assertIsNone(dial.fd)
        self.assertEqual(dial.read(), [])
        def event(kind, value):
            return struct.pack(tui.Dial.EVENT, 0, 0, kind, 0, value)
        data = event(2, 1) + event(0, 0) + event(2, -1) + event(2, -1) + event(1, 1) + event(2, 3)
        self.assertEqual(dial.names(data), ["dial+", "dial-", "dial-", "dial+", "dial+", "dial+"])

    def test_dial_is_found_by_name_and_read(self):
        import os
        import struct
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            sysfs, dev = os.path.join(folder, "sys"), os.path.join(folder, "dev")
            for entry, name in (("event0", "USB Keyboard"), ("event1", "rotary@11")):
                os.makedirs(os.path.join(sysfs, entry, "device"))
                with open(os.path.join(sysfs, entry, "device", "name"), "w") as handle:
                    handle.write(name + "\n")
            os.makedirs(dev)
            with open(os.path.join(dev, "event1"), "wb") as handle:
                handle.write(struct.pack(tui.Dial.EVENT, 0, 0, 2, 0, -1) * 2)
            if not hasattr(os, "O_NONBLOCK"):
                self.skipTest("no non-blocking files here")
            dial = tui.Dial(root=sysfs, dev=dev)
            self.assertIsNotNone(dial.fd)
            self.assertEqual(dial.read(), ["dial-", "dial-"])
            os.close(dial.fd)

    def test_function_keys_have_names(self):
        class Curses:
            KEY_F1, KEY_F4, KEY_UP = 265, 268, 259
        table = tui._special_keys(Curses)
        self.assertEqual((table[265], table[268], table[259]), ("f1", "f4", "up"))

    def test_the_lamp_follows_the_save_state(self):
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "brightness")
            self.assertFalse(tui.SaveLamp(path).there)       # not wired: nothing happens
            tui.SaveLamp(path).show("SAVED")
            self.assertFalse(os.path.exists(path))
            with open(path, "w") as handle:
                handle.write("0")
            lamp = tui.SaveLamp(path)
            def lit():
                with open(path) as handle:
                    return handle.read()
            lamp.show("SAVED"); self.assertEqual(lit(), "1")
            lamp.show("EDITED"); self.assertEqual(lit(), "0")
            lamp.show("SAVE FAILED", beat=2); self.assertEqual(lit(), "1")
            lamp.show("SAVE FAILED", beat=3); self.assertEqual(lit(), "0")

    def test_resize_between_frames(self):
        def shrink(window):
            window.rows, window.cols = 12, 40
            window.erase()
            return KEY_CODES["KEY_RESIZE"]

        script = list("some words here to wrap around the narrow screen ok") + [shrink, None, "\x1b", "q"]
        app, curses = self.run_script(script)
        self.assertEqual(len(curses.window.screens[-1]), 12)
        self.assertEqual(len(curses.window.screens[-1][0]), 40)
        self.assertEqual(app.layout.width, 38)

    def test_boot_animation_runs_and_ends_on_its_own(self):
        app, curses = self.run_script([None] * 80 + ["\x1b", "q"], effects=True)
        firsts = [screen[0].strip() for screen in curses.window.screens]
        self.assertIn("MAGWRITE UNIFIED WRITING SYSTEM 0.1", firsts)
        self.assertTrue(any(f and f != "MAGWRITE UNIFIED WRITING SYSTEM 0.1" and "MAGWRITE".startswith(f[:8]) for f in firsts))
        self.assertEqual(app.exit_request, "shell")

    def test_terminal_is_restored_when_the_loop_raises(self):
        app = self.make_app()
        curses = FakeCurses(self.clock, [])
        curses.window.getmaxyx = lambda: (_ for _ in ()).throw(RuntimeError("boom"))
        with self.assertRaises(RuntimeError):
            tui.run(app, curses)
        self.assertEqual(curses.log[-1], "endwin")


class CursorShapeTests(unittest.TestCase):
    class Curses:
        error = Exception

        def __init__(self, refuse=()):
            self.asked = []
            self.refuse = refuse

        def curs_set(self, shape):
            self.asked.append(shape)
            if shape in self.refuse:
                raise self.error("no such cursor")

    class Window:
        def erase(self): pass
        def addstr(self, *args): pass
        def move(self, *args): pass
        def refresh(self): pass

    def frame(self):
        from writerdeck.ui import Frame
        return Frame([[("x", "normal")]], (0, 0))

    def test_the_page_cursor_is_a_block_when_asked(self):
        curses = self.Curses()
        tui.draw(curses, self.Window(), self.frame(), {}, 2)
        self.assertEqual(curses.asked, [2])

    def test_a_terminal_with_no_block_cursor_gets_the_plain_one(self):
        curses = self.Curses(refuse=(2,))
        tui.draw(curses, self.Window(), self.frame(), {}, 2)
        self.assertEqual(curses.asked, [2, 1])


if __name__ == "__main__":
    unittest.main()
