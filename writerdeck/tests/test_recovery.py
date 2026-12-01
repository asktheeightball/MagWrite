"""Power-loss tests: a session that ends without warning, then the next one."""

import os
import subprocess
import sys
import textwrap
import unittest

from writerdeck import storage
from writerdeck.tests.helpers import TempDirCase, keys, screen, type_text

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class CrashBetweenAutosavesTests(TempDirCase):
    def test_power_cut_between_autosaves_recovers_to_the_last_autosave(self):
        first = self.make_app()
        type_text(first, "The first sentence was saved. ")
        keys(first, "alt+b", "alt+b")                 # leave the cursor mid-line
        self.settle(first)                            # the autosave lands
        self.assertEqual(first.save_state, "SAVED")
        saved_cursor = (first.editor.row, first.editor.column)
        keys(first, "alt+e")
        type_text(first, "This one never reached the card")
        first.tick()                                  # too soon to save
        self.assertEqual(first.save_state, "EDITED")
        # Power is cut here: no shutdown(), no save, the object is just gone.
        del first

        second = self.make_app()
        self.assertTrue(second.recovered)
        self.assertEqual(second.doc_id, "untitled.md")
        self.assertEqual(second.editor.text, "The first sentence was saved. ")
        self.assertEqual((second.editor.row, second.editor.column), saved_cursor)
        self.assertIn("POWER WAS LOST", screen(second, 100, 20)[-1])
        # The writer carries straight on.
        keys(second, "alt+e")
        type_text(second, "And on.")
        self.settle(second)
        self.assertEqual(self.read("untitled.md"), "The first sentence was saved. And on.\n")
        self.assertTrue(second.shutdown())

        third = self.make_app()
        self.assertFalse(third.recovered)
        self.assertEqual(third.editor.text, "The first sentence was saved. And on.")

    def test_power_cut_in_the_middle_of_a_save(self):
        first = self.make_app()
        type_text(first, "Whole and saved.")
        self.settle(first)
        type_text(first, " Half-writ")
        # The cut lands after part of the temp file is written and before the
        # rename: the document is untouched and a stray temp file is left.
        path = first.lib.path("untitled.md")
        with open(storage.temp_path(path), "wb") as handle:
            handle.write(b"Whole and saved. Half-")
        del first

        second = self.make_app()
        self.assertTrue(second.recovered)
        self.assertEqual(second.editor.text, "Whole and saved.")
        self.assertFalse(os.path.exists(storage.temp_path(path)))
        # The fragment is not thrown away; it is in history, labelled.
        orphans = [s for s in second.lib.snapshots("untitled.md") if s.label == "orphan"]
        self.assertEqual(len(orphans), 1)
        self.assertEqual(second.lib.read_snapshot(orphans[0]), "Whole and saved. Half-")
        self.assertIn("PARTIAL SAVE KEPT IN HISTORY", screen(second, 120, 20)[-1])

    def test_boot_text_reports_the_recovery(self):
        first = self.make_app()
        type_text(first, "words")
        self.settle(first)
        del first
        with open(os.path.join(self.root, ".writerdeck", "config.json"), "w") as handle:
            handle.write('{"effects": true, "start_in_menu": false}')
        second = self.make_app(effects=True)
        self.clock.advance(10)
        text = "\n".join(screen(second))
        self.assertIn("LAST SESSION ... POWER LOST", text)
        self.assertIn("RECOVERED FROM LAST AUTOSAVE", text)

    def test_clean_exit_is_not_reported_as_a_recovery(self):
        first = self.make_app()
        type_text(first, "words")
        keys(first, "alt+q")
        self.assertEqual(first.exit_request, "shell")
        second = self.make_app()
        self.assertFalse(second.recovered)
        self.assertEqual(second.editor.text, "words")
        self.assertIsNone(second.message)

    def test_unreadable_state_file_still_reopens_the_draft(self):
        first = self.make_app()
        type_text(first, "words on the card")
        self.settle(first)
        del first
        with open(os.path.join(self.root, ".writerdeck", "state.json"), "wb") as handle:
            handle.write(b"\x00\x00\x00")
        second = self.make_app()
        self.assertTrue(second.recovered)
        self.assertEqual(second.editor.text, "words on the card")
        self.assertIn("STATE UNREADABLE", screen(second, 120, 20)[-1])

    def test_missing_last_document_falls_back_instead_of_failing(self):
        first = self.make_app()
        keys(first, "alt+n", "b", "enter")
        type_text(first, "in b")
        keys(first, "alt+q")
        os.remove(os.path.join(self.root, "b.md"))
        second = self.make_app()
        self.assertEqual(second.doc_id, "untitled.md")

    def test_emergency_save_writes_unsaved_text(self):
        app = self.make_app()
        type_text(app, "about to crash")
        self.assertEqual(app.emergency_save(), app.lib.path("untitled.md"))
        self.assertEqual(self.read("untitled.md"), "about to crash\n")


CHILD = textwrap.dedent("""
    import os, sys
    sys.path.insert(0, sys.argv[1])
    from writerdeck.app import App
    app = App(sys.argv[2], strict=True)
    app.start()
    app.config["start_in_menu"] = False   # these keys are for the page
    for char in "Saved before the cut. ":
        app.key(char)
    app.config["autosave_idle_seconds"] = 0.0
    app.tick()
    assert app.save_state == "SAVED", app.save_state
    app.config["autosave_idle_seconds"] = 3600.0
    app.config["autosave_max_age_seconds"] = 3600.0
    for char in "Lost with the power.":
        app.key(char)
    app.tick()
    sys.stdout.write(app.save_state)
    sys.stdout.flush()
    os._exit(9)  # no cleanup of any kind: no atexit, no finally, no flush
""")


class KilledProcessTests(TempDirCase):
    def test_a_process_killed_between_autosaves_is_recovered_by_the_next(self):
        """The same thing with a real process and the real clock."""
        done = subprocess.run(
            [sys.executable, "-c", CHILD, REPO, self.root],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
        )
        self.assertEqual(done.returncode, 9, done.stderr.decode("utf-8", "replace"))
        self.assertEqual(done.stdout, b"EDITED")
        self.assertEqual(self.read("untitled.md"), "Saved before the cut. \n")

        survivor = self.make_app(effects=True)
        self.assertTrue(survivor.recovered)
        self.assertEqual(survivor.editor.text, "Saved before the cut. ")
        self.assertEqual(survivor.editor.column, len("Saved before the cut. "))


if __name__ == "__main__":
    unittest.main()
