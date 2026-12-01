"""The boot sequence draws every stage, in each pixel format, and ends."""

import random
import unittest

from writerdeck import splash


def play(bpp, ready_at=12.0, facts=None):
    canvas = splash.Canvas(800, 480, bpp)
    sequence = splash.Sequence(canvas, random.Random(3))
    if facts:
        sequence.facts = facts
    seen, frame = [], 0
    while not sequence.done and frame < 12 * 60:
        t = frame / 12.0
        sequence.step(t, t >= ready_at)
        canvas.dirty()
        if sequence.phase not in seen:
            seen.append(sequence.phase)
        frame += 1
    return sequence, seen, frame / 12.0


class SplashTest(unittest.TestCase):
    def test_runs_every_stage_in_each_format(self):
        for bpp in (2, 3, 4):
            sequence, seen, _ = play(bpp)
            self.assertTrue(sequence.done)
            self.assertEqual(seen, ["warm", "post", "spin", "ready"])
            self.assertEqual(len(sequence.c.buf), 800 * 480 * bpp)

    def test_holds_until_the_deck_is_ready(self):
        _, _, quick = play(4, ready_at=0.0)
        _, _, slow = play(4, ready_at=30.0)
        self.assertLess(quick, 20.0)
        self.assertGreater(slow, 30.0)

    def test_load_only_completes_when_ready(self):
        canvas = splash.Canvas(800, 480, 4)
        sequence = splash.Sequence(canvas, random.Random(1))
        for frame in range(12 * 40):
            sequence.step(frame / 12.0, False)
        self.assertEqual(sequence.phase, "spin")
        self.assertLess(sequence.load, 1.0)

    def test_unknown_machine_facts(self):
        sequence, _, _ = play(4, facts=splash.facts(800, 480))
        self.assertTrue(sequence.done)
        odd = {"unit": "", "memory": "UNKNOWN", "storage": "UNKNOWN", "display": "?"}
        sequence, _, _ = play(4, facts=odd)
        self.assertTrue(sequence.done)

    def test_it_never_reads_the_writing(self):
        with open(splash.__file__, encoding="utf-8") as handle:
            source = handle.read()
        self.assertNotIn("neolib", source)
        self.assertNotIn("/home/", source)

    def test_console_takes_the_screen_back_when_reset(self):
        console = splash.Console(path="/no/such/tty")
        self.assertFalse(console.hold())          # no console: nothing to do
        console.release()

        class Fake(splash.Console):
            def __init__(self):
                self.fd, self.took, self.mode, self.calls = 9, False, splash.KD_TEXT, []

            def ioctl(self, fd, request, arg):
                self.calls.append(request)
                if request == splash.KDGETMODE:
                    return self.mode.to_bytes(4, "little")
                self.mode = arg
                return 0

        fake = Fake()
        self.assertTrue(fake.hold())              # was text: taken, repaint
        self.assertFalse(fake.hold())             # still graphics: leave it
        fake.mode = splash.KD_TEXT                # systemd resets the console
        self.assertTrue(fake.hold())
        self.assertEqual(fake.mode, splash.KD_GRAPHICS)

    def test_console_survives_being_hung_up(self):
        # systemd hangs the console up when it starts the login: every
        # handle already open on it then fails. This left the panel black.
        class Hung(splash.Console):
            def __init__(self):
                self.fd, self.took, self.path = 9, False, "tty"
                self.mode, self.dead, self.opened = splash.KD_GRAPHICS, set(), 0

            def _open(self):
                self.opened += 1
                self.fd = 100 + self.opened
                return True

            def ioctl(self, fd, request, arg):
                if fd in self.dead:
                    raise OSError(5, "Input/output error")
                if request == splash.KDGETMODE:
                    return self.mode.to_bytes(4, "little")
                self.mode = arg
                return 0

        console = Hung()
        self.assertFalse(console.hold())
        console.dead.add(console.fd)              # the hang-up
        console.mode = splash.KD_TEXT             # and the reset that comes with it
        self.assertTrue(console.hold())           # reopened, and taken back
        self.assertEqual(console.mode, splash.KD_GRAPHICS)
        console.dead.add(console.fd)              # hung up again before the end
        self.assertTrue(console.release())
        self.assertEqual(console.mode, splash.KD_TEXT)
        self.assertIsNone(console.fd)

    def test_carries_on_when_the_screen_changes_format(self):
        # The firmware's framebuffer is replaced by the real driver's, in
        # another pixel format, at any moment in the sequence.
        for swap_at in (0.3, 2.0, 7.0, 11.5, 14.0, 17.2):
            canvas = splash.Canvas(800, 480, 4)
            sequence = splash.Sequence(canvas, random.Random(2))
            seen, swapped = [], False
            for frame in range(12 * 60):
                t = frame / 12.0
                if t >= swap_at and not swapped:
                    swapped = True
                    canvas = splash.Canvas(800, 480, 2)
                    load, phase, since = sequence.load, sequence.phase, sequence.since
                    sequence.retarget(canvas)
                    self.assertEqual((sequence.load, sequence.phase, sequence.since), (load, phase, since))
                sequence.step(t, t >= 12.0)
                canvas.dirty()
                if sequence.phase not in seen:
                    seen.append(sequence.phase)
                if sequence.done:
                    break
            self.assertTrue(sequence.done, swap_at)
            self.assertEqual(seen, ["warm", "post", "spin", "ready"])
            self.assertIs(sequence.c, canvas)
            self.assertTrue(any(canvas.buf))

    def test_screen_follows_a_replaced_framebuffer(self):
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            device = os.path.join(folder, "fb0")

            def driver(name, size, bits, stride):
                for key, value in (("name", name), ("virtual_size", size),
                                   ("bits_per_pixel", bits), ("stride", stride)):
                    with open(os.path.join(folder, key), "w") as handle:
                        handle.write(str(value) + "\n")
                with open(device, "wb") as handle:
                    handle.write(bytes(int(stride) * 480))

            screen = splash.Screen(device, folder)
            self.assertFalse(screen.open())               # nothing there yet
            driver("simple", "800,480", 32, 3200)
            self.assertTrue(screen.open())
            self.assertFalse(screen.changed())
            self.assertTrue(screen.write(1, b"\x01" * 3200))
            # The old device goes before the new one comes: writes fail
            # quietly, a failed open leaves it closed, and nothing raises.
            os.remove(os.path.join(folder, "stride"))
            self.assertTrue(screen.changed())
            self.assertFalse(screen.open())
            self.assertFalse(screen.write(1, b"\x01" * 3200))
            self.assertTrue(screen.changed())
            driver("vc4drmfb", "800,480", 16, 1600)
            self.assertTrue(screen.changed())
            self.assertTrue(screen.open())
            self.assertEqual(screen.shape, ("vc4drmfb", 800, 480, 2, 1600))
            self.assertTrue(screen.write(479, b"\x02" * 1600))
            screen.close()
            with open(device, "rb") as handle:
                self.assertEqual(handle.read()[-1], 2)

    def make_pack(self, folder, bpp=2, size=(800, 480), clips=(3, 4, 2), fps=12):
        # Frame n paints one 16-row strip with the value n + 1; the first
        # frame of each clip paints everything.
        import json
        import os
        import struct
        import zlib
        width, height = size
        index = {"v": 2, "w": width, "h": height, "bpp": bpp, "fps": fps, "frames": [],
                 "clips": dict(zip(("intro", "loop", "outro"), clips))}
        blobs, offset, number = [], 0, 0
        for count in clips:
            for position in range(count):
                if position == 0:
                    runs = [[0, height]]
                else:
                    top = (position * 16) % (height - 16)
                    runs = [[top, top + 16]]
                rows = sum(end - top for top, end in runs)
                blob = zlib.compress(bytes([number + 1]) * (width * rows * bpp))
                index["frames"].append([offset, len(blob), runs])
                blobs.append(blob)
                offset += len(blob)
                number += 1
        head = json.dumps(index).encode("ascii")
        path = os.path.join(folder, "art.pack")
        with open(path, "wb") as handle:
            handle.write(b"MWART2\n" + struct.pack("<I", len(head)) + head + b"".join(blobs))
        return path

    def test_film_plays_intro_then_loops_then_outro(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            canvas = splash.Canvas(800, 480, 2)
            film = splash.film(canvas, self.make_pack(folder))
            seen = []
            for tick in range(48 * 20):                               # looked at four times a frame
                t = tick / 48.0 + 0.001
                film.step(t, t >= 2.0)
                if film.shown is not None and (not seen or seen[-1] != film.shown):
                    seen.append(film.shown)
                if film.done:
                    break
            film.pack.close()
            self.assertTrue(film.done)
            self.assertEqual(seen[:3], [0, 1, 2])                     # the intro, once
            middle = seen[3:-2]
            self.assertTrue(middle and set(middle) <= {3, 4, 5, 6})   # the loop, round and round
            self.assertGreater(len(middle), 4)
            self.assertEqual(seen[-2:], [7, 8])                       # the outro, to its last frame
            self.assertEqual(seen[-3], 6)                             # cut where the loop came round
            self.assertEqual(film.dropped, 0)
            self.assertIn("0 dropped", film.summary())

    def test_frames_build_on_one_another(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            canvas = splash.Canvas(800, 480, 2)
            film = splash.film(canvas, self.make_pack(folder, clips=(6, 4, 2)))
            row = 800 * 2
            film.step(0.0, False)
            self.assertEqual(set(canvas.buf), {1})                    # the first frame is whole
            film.step(2.01 / 12, False)                               # frame 2, skipping frame 1
            self.assertEqual(film.shown, 2)
            self.assertEqual(canvas.buf[16 * row], 2)                 # frame 1's strip was still applied
            self.assertEqual(canvas.buf[32 * row], 3)                 # and frame 2's on top
            self.assertEqual(canvas.buf[0], 1)                        # the rest is untouched
            self.assertEqual(film.dropped, 1)
            # The loop coming round starts again from its own whole frame.
            for frame in range(6 * 12 // 12, 40):
                film.step(frame / 12.0 + 0.001, False)
            self.assertEqual(film.phase, "loop")
            film.pack.close()

    def test_a_new_canvas_is_filled_from_the_clip_start(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            canvas = splash.Canvas(800, 480, 2)
            film = splash.film(canvas, self.make_pack(folder, clips=(6, 4, 2)))
            for frame in range(4):
                film.step(frame / 12.0 + 0.001, False)
            before = bytes(canvas.buf)
            fresh = splash.Canvas(800, 480, 2)                        # the screen was replaced
            film.retarget(fresh)
            film.step(3 / 12.0 + 0.002, False)
            self.assertEqual(bytes(fresh.buf), before)                # the same picture, rebuilt
            film.pack.close()

    def test_film_waits_for_a_screen_it_can_play_on(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            first = splash.Canvas(800, 480, 4)                        # the firmware's screen
            film = splash.film(first, self.make_pack(folder))
            for frame in range(12 * 5):
                film.step(frame / 12.0, False)
            self.assertEqual((film.phase, film.shown, film.failed), ("wait", None, False))
            self.assertFalse(any(first.buf))                          # black meanwhile
            real = splash.Canvas(800, 480, 2)                         # the display driver arrives
            film.retarget(real)
            film.step(5.0, False)
            film.step(5.1, False)
            self.assertEqual((film.phase, film.shown), ("intro", 1))  # and it starts from the top
            film.pack.close()

    def test_the_panel_is_left_to_linux_until_the_film_can_start(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            film = splash.film(splash.Canvas(800, 480, 4), self.make_pack(folder))
            self.assertFalse(film.wants_panel)                        # not yet started
            film.step(0.0, False)
            film.step(3.0, False)
            self.assertFalse(film.wants_panel)                        # wrong screen: Linux's text shows
            film.retarget(splash.Canvas(800, 480, 2))
            film.step(3.1, False)
            self.assertTrue(film.wants_panel)                         # the real screen: ours from now on
            film.pack.close()
        drawn = splash.Sequence(splash.Canvas(800, 480, 4))
        self.assertTrue(getattr(drawn, "wants_panel", True))          # the drawn sequence always does

    def test_film_gives_up_when_no_screen_ever_fits(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            film = splash.film(splash.Canvas(800, 480, 4), self.make_pack(folder))
            for frame in range(12 * 14):
                film.step(frame / 12.0, False)
            self.assertTrue(film.failed)
            film.pack.close()
            small = splash.film(splash.Canvas(640, 400, 2), self.make_pack(folder))
            small.step(0.0, False)
            self.assertEqual(small.phase, "wait")
            small.pack.close()

    def test_film_is_centred_on_a_larger_panel(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            canvas = splash.Canvas(60, 80, 2)
            film = splash.film(canvas, self.make_pack(folder, size=(20, 40)))
            self.addCleanup(film.pack.close)
            canvas.dirty()                                            # a new canvas starts all dirty
            film.step(0.0, False)
            self.assertEqual(canvas.buf[0], 0)                        # the border stays black
            centre = (40 * 60 + 30) * 2
            self.assertEqual(canvas.buf[centre], 1)
            self.assertEqual((canvas.lo, canvas.hi), (20, 60))        # only the film's rows changed
            film.pack.close()

    def test_missing_or_broken_art_means_the_drawn_sequence(self):
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            canvas = splash.Canvas(800, 480, 2)
            self.assertIsNone(splash.film(canvas, os.path.join(folder, "none.pack")))
            bad = os.path.join(folder, "bad.pack")
            with open(bad, "wb") as handle:
                handle.write(b"not a pack at all")
            self.assertIsNone(splash.film(canvas, bad))

    def test_png(self):
        canvas = splash.Canvas(8, 4, 4)
        self.assertTrue(splash.png(canvas).startswith(b"\x89PNG"))


if __name__ == "__main__":
    unittest.main()
