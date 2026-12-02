"""Shared test fixtures: a controllable clock and an App in a temp directory."""

import datetime
import os
import shutil
import tempfile
import unittest

from writerdeck.app import App

START = datetime.datetime(2026, 12, 1, 9, 0, 0).timestamp()


class FakeClock:
    """Wall time and monotonic time that only move when told to."""

    def __init__(self, wall=START):
        self.wall = wall
        self.mono = 1000.0

    def now(self):
        return self.wall

    def monotonic(self):
        return self.mono

    def advance(self, seconds):
        self.wall += seconds
        self.mono += seconds


class TempDirCase(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="writerdeck-test-")
        self.addCleanup(shutil.rmtree, self.root, True)
        self.clock = FakeClock()

    def make_app(self, start=True, usb_export=None, effects=False, root=None):
        """A strict App (faults raise) on the shared clock and directory."""
        root = root or self.root
        # The tests start on the page, as the deck did before it had a main
        # menu to start on; the menu start has tests of its own.
        state = os.path.join(root, ".writerdeck")
        os.makedirs(state, exist_ok=True)
        config = os.path.join(state, "config.json")
        if not os.path.exists(config):
            with open(config, "w", encoding="utf-8") as handle:
                handle.write('{"start_in_menu": false}' if effects
                             else '{"effects": false, "start_in_menu": false}')
        app = App(root, now=self.clock.now, monotonic=self.clock.monotonic,
                  usb_export=usb_export, strict=True)
        if start:
            app.start()
        return app

    def read(self, *parts):
        with open(os.path.join(self.root, *parts), "rb") as handle:
            return handle.read().decode("utf-8")

    def settle(self, app, seconds=1.5):
        """Let time pass with the loop ticking, as the real loop would."""
        self.clock.advance(seconds)
        app.tick()


def type_text(app, text):
    for char in text:
        app.key("enter" if char == "\n" else char)


def keys(app, *names):
    for name in names:
        app.key(name)


def to_page(app):
    """Leave whatever is showing and stand on the page: ESC out of questions
    and lists, ENTER at HOME (where ESC goes no further)."""
    for _ in range(8):
        if app.confirm or app.choice or app.prompt:
            app.key("esc")
        elif app.mode == "home":
            app.cmd_resume()        # (ENTER, with RESUME selected)
        elif app.mode != "edit":
            app.key("esc")


def screen(app, cols=66, rows=20):
    return app.render(cols, rows).lines()
