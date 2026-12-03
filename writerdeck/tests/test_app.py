import os
import unittest
from unittest import mock

from writerdeck import app as app_module
from writerdeck import export
from writerdeck.app import status_line
from writerdeck.tests.helpers import TempDirCase, keys, screen, type_text
from writerdeck.tests.helpers import to_page

SIZES = ((40, 12), (66, 20), (100, 30), (53, 15))


class StatusLineTests(unittest.TestCase):
    def line(self, cols, **kw):
        values = dict(name="chapter-01", word_count=1234, session=210, done=210,
                      target=500, goal_mode="daily", date_label="2026-12-01?",
                      save_state="SAVED")
        values.update(kw)
        return status_line(cols, **values)

    def test_always_exactly_the_width(self):
        for cols in range(20, 140):
            for name in ("a", "chapter-01", "a very long document name indeed, far too long"):
                for target in (0, 500):
                    self.assertEqual(len(self.line(cols, name=name, target=target)), cols)

    def test_everything_shows_when_there_is_room(self):
        line = self.line(100)
        for part in ("chapter-01", "1234 WORDS", "+210 SESSION", "DAILY", "210/500",
                     "[####......]", "2026-12-01?", "SAVED"):
            self.assertIn(part, line)
        self.assertNotIn("|", line)
        self.assertIn("████······ 210/500",
                      self.line(100, blocks=True))          # the meter, where the font has blocks
        self.assertIn("0007 WORDS", self.line(100, word_count=7))   # a tape counter

    def test_expected_66_column_console(self):
        line = self.line(66)
        for part in ("chapter-01", "1234 WORDS", "+210", "[####......] 210/500", "SAVED"):
            self.assertIn(part, line)
        self.assertIn("12-01?", self.line(66, name="notes"))   # the date, when the name leaves room

    def test_narrowest_supported_keeps_name_count_goal_and_save_state(self):
        line = self.line(40)
        for part in ("chapter-01", "1234W", "210/500", "SAVED"):
            self.assertIn(part, line)

    def test_save_state_survives_any_width(self):
        for cols in range(20, 40):
            self.assertIn("SAVE FAILED", self.line(cols, save_state="SAVE FAILED"))

    def test_goal_met_is_marked(self):
        self.assertIn("500/500 *", self.line(80, done=500))


class EditingTests(TempDirCase):
    def test_first_run_opens_a_blank_document_ready_to_type(self):
        app = self.make_app()
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        self.assertEqual(app.doc_id, "untitled.md")
        type_text(app, "Hello deck.")
        frame = app.render(66, 20)
        self.assertEqual(frame.lines()[0].strip(), "Hello deck.")
        self.assertEqual(frame.cursor, (0, 2 + len("Hello deck.")))
        self.assertIn("untitled", frame.lines()[-1])
        self.assertIn("0002 WORDS", frame.lines()[-1])
        self.assertIn("EDITED", frame.lines()[-1])

    def test_frames_fit_every_size_in_every_mode(self):
        app = self.make_app()
        type_text(app, "# Title\n\n" + "word " * 400 + "\nlast paragraph")
        openers = (
            (), ("esc",), ("alt+d",), ("alt+d", "tab"), ("alt+h",), ("alt+k",),
            ("alt+n",), ("alt+g",), ("alt+j",), ("esc", "esc", "p"), ("esc", "a"),
            ("esc", "esc"), ("esc", "esc", "s"), ("esc", "esc", "n"), ("esc", "esc", "j"),
        )
        for opener in openers:
            keys(app, *opener)
            for cols, rows in SIZES:
                frame = app.render(cols, rows)
                self.assertEqual(len(frame.rows), rows, opener)
                for line in frame.lines():
                    self.assertEqual(len(line), cols, (opener, cols, rows, line))
                if frame.cursor is not None:
                    self.assertTrue(0 <= frame.cursor[0] < rows, opener)
                    self.assertTrue(0 <= frame.cursor[1] < cols, opener)
            to_page(app)
            self.assertEqual(app.mode, app_module.MODE_EDIT)
            self.assertIsNone(app.prompt)
            self.assertIsNone(app.confirm)

    def test_tiny_and_absurd_terminals_do_not_fault(self):
        app = self.make_app()
        type_text(app, "some words to draw")
        for cols, rows in ((1, 1), (5, 2), (19, 3), (20, 4), (25, 5), (300, 90)):
            frame = app.render(cols, rows)
            self.assertEqual(len(frame.rows), rows)
            for line in frame.lines():
                self.assertEqual(len(line), cols)

    def test_soft_wrap_follows_the_terminal_width(self):
        app = self.make_app()
        type_text(app, "aaaa bbbb cccc dddd eeee ffff gggg hhhh iiii jjjj kkkk")
        wide = [l.strip() for l in screen(app, 66, 20)[:-1] if l.strip()]
        self.assertEqual(len(wide), 1)
        narrow = [l.strip() for l in screen(app, 40, 12)[:-1] if l.strip()]
        self.assertEqual(narrow, ["aaaa bbbb cccc dddd eeee ffff gggg", "hhhh iiii jjjj kkkk"])
        self.assertEqual(app.editor.text.count("\n"), 0)

    def test_view_scrolls_to_keep_the_cursor_visible(self):
        app = self.make_app()
        for number in range(60):
            type_text(app, "line %d\n" % number)
        frame = app.render(66, 20)
        # The line being written is held in the upper two thirds of the page.
        self.assertEqual(frame.cursor[0], 12)
        self.assertIn("line 59", frame.lines()[11])
        self.assertEqual(frame.lines()[13].strip(), "")
        app.config["typewriter_scroll"] = False             # the old way: the bottom row
        keys(app, "alt+t")
        app.render(66, 20)
        keys(app, "alt+e")
        frame = app.render(66, 20)
        self.assertEqual(frame.cursor[0], 18)
        self.assertIn("line 59", frame.lines()[17])
        keys(app, "alt+t")
        frame = app.render(66, 20)
        self.assertEqual(frame.cursor, (0, 2))
        self.assertIn("line 0", frame.lines()[0])
        keys(app, "ctrl+v")
        self.assertEqual(app.editor.row, 18)
        keys(app, "alt+v", "alt+e")
        self.assertEqual(app.editor.row, 60)

    def test_chords_and_arrows_do_the_same_things(self):
        app = self.make_app()
        type_text(app, "one two three\nfour five\nsix seven eight")
        for chord, arrow in (("ctrl+b", "left"), ("ctrl+f", "right"), ("ctrl+p", "up"),
                             ("ctrl+n", "down"), ("ctrl+a", "home"), ("ctrl+e", "end")):
            app.editor.place(1, 4)
            app.key(chord)
            by_chord = (app.editor.row, app.editor.column)
            app.editor.place(1, 4)
            app.key(arrow)
            self.assertEqual(by_chord, (app.editor.row, app.editor.column), chord)
            self.assertNotEqual(by_chord, (1, 4), chord)

    def test_editing_chords(self):
        app = self.make_app()
        type_text(app, "one two three")
        keys(app, "ctrl+w")
        self.assertEqual(app.editor.text, "one two ")
        keys(app, "ctrl+z")
        self.assertEqual(app.editor.text, "one two three")
        keys(app, "ctrl+z", "ctrl+y")
        self.assertEqual(app.editor.text, "one two three")
        keys(app, "alt+b", "ctrl+k")
        self.assertEqual(app.editor.text, "one two ")
        keys(app, "ctrl+a", "ctrl+d", "backspace", "tab")
        self.assertEqual(app.editor.text, "    ne two ")

    def test_headings_are_bold_and_styles_are_names_not_colours(self):
        app = self.make_app()
        type_text(app, "# Chapter\nbody")
        frame = app.render(66, 20)
        self.assertEqual(frame.rows[0][0][1], app_module.BOLD)
        self.assertEqual(frame.rows[1][0][1], app_module.NORMAL)
        self.assertEqual(frame.rows[-1][0][1], "trim+reverse")   # the status bar: the second ink
        known = {"normal", "bold", "dim", "reverse", "bold+reverse",
                 "trim", "trim+bold", "trim+reverse"}
        for opener in ((), ("esc",), ("esc",), ("s",), ("i",), ("esc", "esc", "d")):
            keys(app, *opener)
            for size in ((66, 20), (40, 12)):
                styles = {style for row in app.render(*size).rows for _text, style in row}
                self.assertTrue(styles <= known, styles - known)

    def test_two_ink_schemes_carry_a_second_colour_and_one_ink_schemes_do_not(self):
        app = self.make_app()
        self.assertEqual(app.trim, app.ink[:2])              # AMBER: furniture in the text's colour
        names = [ink[0] for ink in app_module.INKS]
        self.assertEqual(len(names), len(set(names)))
        for name, pair in app_module.TRIMS.items():
            self.assertIn(name, names)
            for tone in pair:
                self.assertRegex(tone, "^[0-9a-f]{6}$", name)
        app._use_ink("IVORY + ORANGE")
        self.assertEqual(app.ink, ("e6e2d0", "ffffff", "8a877c"))
        self.assertEqual(app.trim, ("ff8c00", "ffb028"))
        app._use_ink("PALE BLUE")                            # back to one ink
        self.assertEqual(app.trim, app.ink[:2])

    def test_menus_are_a_bracketed_list_where_there_is_room(self):
        app = self.make_app()
        keys(app, "esc", "esc")
        lines = screen(app, 66, 20)
        self.assertTrue(any(line.startswith(" > [ENTER  RESUME: UNTITLED]") for line in lines))
        self.assertTrue(any(" > [B  BOOKS]" in line and "> [X  EXPORT TO USB STICK]" in line
                            for line in lines))
        self.assertTrue(all(len(line) == 66 for line in lines))
        frame = app.render(66, 20)
        chosen = [row for row in frame.rows if any(style == "trim+reverse" and "RESUME" in text
                                                   for text, style in row)]
        self.assertEqual(len(chosen), 1)                     # the selection, in the second ink
        self.assertFalse(any("[" in line for line in screen(app, 40, 12)[:-1]))   # too small: plain
        keys(app, "enter", "esc")                            # the page menu, under its headings
        lines = screen(app, 66, 20)
        self.assertIn("PAGE MENU", lines[0])
        self.assertTrue(any("THIS DOCUMENT" in line for line in lines))
        self.assertTrue(any(" > [ENTER  BACK TO THE PAGE]" in line for line in lines))
        self.assertIn(" ESC  BACK", lines[-2])

    def test_control_characters_in_a_file_cannot_reach_the_terminal(self):
        with open(os.path.join(self.root, "odd.md"), "wb") as handle:
            handle.write(b"tab\there \x1b[2J bell\x07\n")
        app = self.make_app()
        keys(app, "alt+d", "enter")
        self.assertEqual(app.doc_id, "odd.md")
        for line in screen(app):
            self.assertTrue(line.isprintable())
        app.save()
        with open(os.path.join(self.root, "odd.md"), "rb") as handle:
            self.assertEqual(handle.read(), b"tab\there \x1b[2J bell\x07\n")


class AutosaveTests(TempDirCase):
    def test_saves_after_a_pause(self):
        app = self.make_app()
        type_text(app, "A sentence.")
        app.tick()
        self.assertEqual(self.read("untitled.md"), "")
        self.assertEqual(app.save_state, "EDITED")
        self.clock.advance(0.5)
        app.tick()
        self.assertEqual(self.read("untitled.md"), "")
        self.clock.advance(0.6)
        app.tick()
        self.assertEqual(self.read("untitled.md"), "A sentence.\n")
        self.assertEqual(app.save_state, "SAVED")
        self.assertIn("SAVED", screen(app)[-1])

    def test_saves_during_unbroken_typing(self):
        app = self.make_app()
        typed = ""
        worst = 0
        for number in range(300):  # 30 seconds at ten characters a second
            char = "abcdefghi "[number % 10]
            app.key(char)
            typed += char
            self.clock.advance(0.1)
            app.tick()
            on_disk = self.read("untitled.md").rstrip("\n")
            self.assertTrue(typed.startswith(on_disk))
            worst = max(worst, len(typed) - len(on_disk))
        # Never more than the max-age interval of typing exists only in memory.
        self.assertLessEqual(worst, 21)
        self.assertGreaterEqual(app.saves, 14)

    def test_moving_the_cursor_does_not_write(self):
        app = self.make_app()
        type_text(app, "words")
        self.settle(app)
        saves = app.saves
        keys(app, "left", "left", "up", "ctrl+a")
        self.settle(app)
        self.assertEqual(app.saves, saves)

    def test_failed_save_is_shown_retried_and_never_fatal(self):
        app = self.make_app()
        type_text(app, "precious")
        with mock.patch("writerdeck.storage.os.replace", side_effect=OSError(28, "No space left on device")):
            self.settle(app)
            self.assertEqual(app.save_state, "SAVE FAILED")
            self.assertIn("SAVE FAILED", screen(app)[-1])
            type_text(app, " words")
            app.tick()  # not hammering the card: waits for the retry interval
            self.assertEqual(app.save_state, "SAVE FAILED")
        self.assertEqual(app.editor.text, "precious words")
        self.settle(app, 2.5)
        self.assertEqual(app.save_state, "SAVED")
        self.assertEqual(self.read("untitled.md"), "precious words\n")

    def test_cannot_quit_past_a_failed_save(self):
        app = self.make_app()
        type_text(app, "precious")
        with mock.patch("writerdeck.storage.os.replace", side_effect=OSError("card gone")):
            keys(app, "alt+q")
            self.assertIsNone(app.exit_request)
            self.assertIn("NOT LEAVING", screen(app, 100, 20)[-1])
        keys(app, "alt+q")
        self.assertEqual(app.exit_request, "shell")

    def test_ctrl_s_saves_and_snapshots(self):
        app = self.make_app()
        type_text(app, "draft one")
        keys(app, "ctrl+s")
        self.assertEqual(self.read("untitled.md"), "draft one\n")
        self.assertEqual([s.label for s in app.lib.snapshots("untitled.md")], ["manual"])
        self.assertIn("SNAPSHOT 1", screen(app)[-1])
        keys(app, "ctrl+s")
        self.assertEqual(len(app.lib.snapshots("untitled.md")), 1)

    def test_timed_snapshots_build_history(self):
        app = self.make_app()
        for number in range(3):
            type_text(app, "part %d " % number)
            self.settle(app)
            self.settle(app, 301)
        texts = [app.lib.read_snapshot(s) for s in app.lib.snapshots("untitled.md")]
        self.assertEqual(texts, ["part 0 ", "part 0 part 1 ", "part 0 part 1 part 2 "])

    def test_a_handler_fault_does_not_end_the_session(self):
        app = self.make_app()
        app.strict = False
        type_text(app, "kept")
        with mock.patch.object(app.editor, "insert", side_effect=RuntimeError("bug")):
            app.key("x")
        self.assertEqual(app.faults, 1)
        self.assertIn("INTERNAL FAULT", screen(app, 100, 20)[-1])
        type_text(app, " going")
        self.settle(app)
        self.assertEqual(self.read("untitled.md"), "kept going\n")


class DocumentTests(TempDirCase):
    def test_new_switch_and_return_keep_every_word(self):
        app = self.make_app()
        type_text(app, "first document")
        keys(app, "alt+n")
        type_text(app, "Second One")
        keys(app, "enter")
        self.assertEqual(app.doc_id, "Second One.md")
        self.assertEqual(self.read("untitled.md"), "first document\n")
        type_text(app, "second text")
        keys(app, "alt+d")
        lines = screen(app)
        self.assertIn("[DOCUMENTS]", lines[0])
        self.assertIn("* Second One", lines[2])
        self.assertIn("2w", lines[2])
        self.assertIn("untitled", lines[3])
        keys(app, "down", "enter")
        self.assertEqual(app.doc_id, "untitled.md")
        self.assertEqual(app.editor.text, "first document")
        self.assertEqual(self.read("Second One.md"), "second text\n")

    def test_cursor_position_is_remembered_per_document(self):
        app = self.make_app()
        type_text(app, "one two three")
        keys(app, "alt+b", "alt+b")
        keys(app, "alt+n", "b", "enter")
        keys(app, "alt+d", "j", "enter")
        self.assertEqual(app.doc_id, "untitled.md")
        self.assertEqual(app.editor.column, 4)

    def test_duplicate_name_is_refused_with_the_prompt_kept_open(self):
        app = self.make_app()
        keys(app, "alt+n")
        type_text(app, "untitled")
        keys(app, "enter")
        self.assertIsNotNone(app.prompt)
        self.assertIn("ALREADY IN USE", "".join(screen(app)))
        keys(app, "esc")
        self.assertEqual(app.doc_id, "untitled.md")

    def test_rename_from_the_editor(self):
        app = self.make_app()
        type_text(app, "body")
        keys(app, "alt+r", "ctrl+u")
        type_text(app, "Chapter 1")
        keys(app, "enter")
        self.assertEqual(app.doc_id, "Chapter 1.md")
        self.assertFalse(os.path.exists(os.path.join(self.root, "untitled.md")))
        self.assertEqual(self.read("Chapter 1.md"), "body\n")
        type_text(app, " more")
        self.settle(app)
        self.assertEqual(self.read("Chapter 1.md"), "body more\n")

    def test_archive_and_restore_from_the_list(self):
        app = self.make_app()
        type_text(app, "keep me")
        keys(app, "alt+n", "b", "enter")
        keys(app, "alt+d", "j", "a")
        self.assertIn("ARCHIVE 'untitled'", screen(app)[-1])
        keys(app, "y")
        self.assertTrue(os.path.exists(os.path.join(self.root, "archive", "untitled.md")))
        self.assertEqual([i.doc_id for i in app.docs], ["b.md"])
        keys(app, "tab", "tab")
        self.assertIn("[ARCHIVE]", screen(app)[0])
        keys(app, "a", "y")
        self.assertEqual(self.read("untitled.md"), "keep me\n")

    def test_archiving_the_open_document_moves_on_to_another(self):
        app = self.make_app()
        type_text(app, "old work")
        keys(app, "esc", "a", "y")
        self.assertEqual(self.read("archive", "untitled.md"), "old work\n")
        self.assertNotEqual(app.doc_id, "archive/untitled.md")
        self.assertEqual(app.editor.text, "")
        self.assertEqual(app.mode, app_module.MODE_EDIT)

    def test_archive_needs_a_yes(self):
        app = self.make_app()
        keys(app, "esc", "a", "enter")
        self.assertTrue(os.path.exists(os.path.join(self.root, "untitled.md")))

    def test_menu_letters_reach_every_command(self):
        app = self.make_app()
        keys(app, "esc")                                   # the page menu
        lines = screen(app)
        self.assertIn("PAGE MENU", lines[0])
        for key, label, method in app.MENU:
            self.assertTrue(hasattr(app, method))
            self.assertTrue(any(label in line for line in lines), label)
        keys(app, "esc")                                   # out again: HOME
        self.assertEqual(app.mode, app_module.MODE_HOME)
        lines = screen(app)
        self.assertTrue(any("RESUME: UNTITLED" in line for line in lines))
        for key, label, method in app.HOME[1:] + app.SETUP:
            self.assertTrue(hasattr(app, method))
        for key, label, method in app.HOME[1:]:
            self.assertTrue(any(label in line for line in lines), label)
        for menu in (app.HOME, app.SETUP, app.MENU, app.BOOK_MENU):
            letters = [item[0] for item in menu]
            self.assertEqual(len(letters), len(set(letters)))
        keys(app, *(["down"] * 5 + ["up", "enter"]))       # NEW ...
        self.assertIn("NEW:", screen(app)[-1])
        keys(app, "d")
        self.assertEqual(app.prompt.label, "NEW DOCUMENT")
        keys(app, "esc")
        self.assertEqual(app.mode, app_module.MODE_HOME)   # cancelled: still HOME
        keys(app, "s")
        self.assertIn("SETUP", screen(app)[0])
        keys(app, "k")
        self.assertEqual(app.mode, app_module.MODE_HELP)
        keys(app, "j", "j", "esc")
        self.assertEqual(app.mode, app_module.MODE_SETUP)  # back one screen
        keys(app, "esc")
        self.assertEqual(app.mode, app_module.MODE_HOME)   # and one more
        keys(app, "esc")
        self.assertEqual(app.mode, app_module.MODE_HOME)   # HOME is the top
        self.assertEqual(app.menu_index, 4)                # and as it was left
        keys(app, "down", "down", "down", "down", "down", "enter")   # round to RESUME
        self.assertEqual(app.mode, app_module.MODE_EDIT)

    def test_home_at_the_panels_size_carries_the_name(self):
        app = self.make_app()
        keys(app, "esc", "esc")
        lines = screen(app, 66, 20)
        self.assertIn("MW-02   MAGWRITE UNIFIED WRITING SYSTEM", lines[0])
        self.assertTrue(lines[0].rstrip().endswith("MUWS " + app_module.__version__))
        self.assertIn("SYSTEM READY    DATE UNCONFIRMED    LAST SESSION OK", lines[2])
        self.assertIn("WELCOME BACK. THE DATE IS NOT CONFIRMED.", lines[4])
        self.assertIn("LAST ENTRY   UNTITLED", lines[6])
        self.assertIn("ON FILE      0 WORDS", lines[7])
        self.assertIn("WHERE WERE WE?", lines[10])
        self.assertNotIn("ESC", lines[-2])                    # HOME is the top: nowhere to go back to
        app.recovered = True                                  # said here, in bold, not on the bottom row
        row = app.render(66, 20).rows[2]
        self.assertIn(("LAST SESSION RECOVERED", "bold"), [(text.strip(), style) for text, style in row])
        app.recovered = False
        app.clock.confirm()
        self.assertRegex(screen(app, 66, 20)[4], r"IT IS [A-Z]+DAY \d+ [A-Z]+ \d{4}\.")
        app.goals.target = 500
        self.assertIn("0 OF 500  ", screen(app, 66, 20)[8])

    def test_home_writes_a_journal_entrys_date_as_it_writes_todays(self):
        app = self.make_app()
        app.lib.write(app.lib.journal_id("2026-12-02"), "dear diary")
        app._open(app.lib.journal_id("2026-12-02"))
        keys(app, "esc", "esc")
        lines = screen(app, 66, 20)
        self.assertIn("LAST ENTRY   JOURNAL, WEDNESDAY 2 DECEMBER 2026", lines[6])
        self.assertTrue(lines[12].startswith(" > [ENTER  RESUME: JOURNAL, WEDNESDAY 2 DECEMBER 2026]"))
        app.lib.write("journal/notes.md", "not a date")
        app._open("journal/notes.md")
        keys(app, "esc", "esc")
        self.assertIn("LAST ENTRY   NOTES", screen(app, 66, 20)[6])
        app.config["ascii_display"] = True
        self.assertTrue(all(line.isascii() for line in screen(app, 66, 20)))
        self.assertIn("> MAGWRITE", screen(app, 40, 12)[0])   # no room: a plain title

    def test_the_page_menu_key_toggles_and_esc_steps_out(self):
        app = self.make_app()
        keys(app, "ctrl+o")
        self.assertEqual(app.mode, app_module.MODE_MENU)
        keys(app, "ctrl+o")
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        keys(app, "esc", "enter")                          # BACK TO THE PAGE is first
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        type_text(app, "words")
        keys(app, "esc", "esc")                            # going HOME saves
        self.assertEqual(app.save_state, "SAVED")
        keys(app, "ctrl+o")
        self.assertEqual(app.mode, app_module.MODE_MENU)

    def test_terminal_is_a_visit_asked_for_from_home(self):
        app = self.make_app()
        type_text(app, "kept")
        keys(app, "esc", "esc", "t")
        self.assertTrue(app.shell_request)
        self.assertIsNone(app.exit_request)                # the deck goes on running
        self.assertEqual(app.mode, app_module.MODE_HOME)
        self.assertEqual(self.read("untitled.md"), "kept\n")

    def test_ink_is_tried_kept_and_put_back(self):
        app = self.make_app()
        first = app_module.INKS[0]
        self.assertEqual((app.ink_name, app.ink), (first[0], first[1:]))
        keys(app, "esc", "esc", "s", "i")
        self.assertEqual(app.mode, app_module.MODE_INK)
        self.assertIn("INK COLOUR", screen(app)[0])
        keys(app, "down", "down")                          # tried at once
        self.assertEqual(app.ink, app_module.INKS[2][1:])
        keys(app, "esc")                                   # ESC puts the old one back
        self.assertEqual(app.ink, first[1:])
        self.assertEqual(app.mode, app_module.MODE_SETUP)
        keys(app, "i", "down", "enter")                    # ENTER keeps it
        self.assertEqual(app.ink_name, app_module.INKS[1][0])
        self.assertEqual(app.mode, app_module.MODE_SETUP)
        keys(app, "esc", "enter", "ctrl+s")
        again = self.make_app()                            # and it is still there next start
        self.assertEqual(again.ink, app_module.INKS[1][1:])
        again.config["ink"] = "NO SUCH INK"
        self.assertEqual(again._use_ink("NO SUCH INK"), 0)
        for name, normal, bold, dim in app_module.INKS:
            for tone in (normal, bold, dim):
                self.assertRegex(tone, "^[0-9a-f]{6}$", name)
        self.assertEqual([item[0] for item in app.SETUP].count("i"), 1)

    def long_document(self):
        app = self.make_app()
        for number in range(60):
            type_text(app, "line %d" % number)
            keys(app, "enter")
        return app

    def test_the_dial_rolls_the_page_and_leaves_the_cursor(self):
        app = self.long_document()
        text, cursor = app.editor.text, app.editor.visual_position()
        bottom = screen(app)
        self.assertIsNotNone(app.render(66, 20).cursor)
        keys(app, *["dial-"] * 5)                           # roll back
        rolled = screen(app)
        self.assertNotEqual(rolled[:10], bottom[:10])
        self.assertIsNone(app.render(66, 20).cursor)         # the cursor is off the page
        self.assertEqual((app.editor.text, app.editor.visual_position()), (text, cursor))
        keys(app, "dial+")                                   # and forward again
        self.assertNotEqual(screen(app)[:10], rolled[:10])
        keys(app, "f4")                                      # the push returns to the cursor
        self.assertEqual(screen(app)[:10], bottom[:10])
        self.assertIsNotNone(app.render(66, 20).cursor)

    def test_typing_always_happens_in_sight(self):
        app = self.long_document()
        keys(app, *["dial-"] * 8)
        self.assertIsNone(app.render(66, 20).cursor)
        type_text(app, "x")                                  # any key comes back first
        self.assertEqual(app.peek, 0)
        self.assertIsNotNone(app.render(66, 20).cursor)
        self.assertTrue(app.editor.text.endswith("x"))

    def test_the_dial_cannot_roll_past_either_end(self):
        app = self.long_document()
        keys(app, *["dial-"] * 200)
        self.assertIn("line 0", screen(app)[0])
        keys(app, *["dial+"] * 400)                          # not past the cursor's page
        screen(app)                                          # (the page is what holds it in)
        self.assertEqual(app.peek, 0)
        short = self.make_app(root=os.path.join(self.root, "other"))
        type_text(short, "one line")
        keys(short, "dial-", "dial-", "dial+")
        screen(short)
        self.assertEqual(short.peek, 0)                      # nothing to roll

    def test_the_strip_keys(self):
        app = self.make_app()
        keys(app, "f1")
        self.assertEqual(app.mode, app_module.MODE_MENU)
        first = app.menu_index
        keys(app, "dial+", "dial+", "dial-")                 # the dial moves the selection
        self.assertEqual(app.menu_index, first + 1)
        keys(app, "f1")                                      # the menu key again: the page
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        keys(app, "f2")
        self.assertEqual(app.mode, app_module.MODE_DOCS)
        keys(app, "f2")                                      # again closes it
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        keys(app, "f2", "f1")                                # from a list, the menu
        self.assertEqual(app.mode, app_module.MODE_MENU)
        keys(app, "f4")                                      # the push chooses: BACK TO THE PAGE
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        keys(app, "esc", "esc", "dial+", "f4")               # HOME, one click down: BOOKS
        self.assertEqual(app.mode, app_module.MODE_SHELF)
        keys(app, "f1", "f1")
        self.assertEqual(app.mode, app_module.MODE_EDIT)

    def test_the_ink_key_steps_through_the_inks_and_keeps_the_choice(self):
        app = self.make_app()
        names = [ink[0] for ink in app_module.INKS]
        for expected in names[1:] + names[:2]:
            keys(app, "f3")
            self.assertEqual(app.ink_name, expected)
        keys(app, "f1", "f3")                                # it works from anywhere
        self.assertEqual(app.ink_name, names[2])
        self.assertEqual(app.mode, app_module.MODE_MENU)
        keys(app, "f1", "ctrl+s")
        self.assertEqual(self.make_app().ink_name, names[2])

    def test_the_strip_leaves_questions_to_the_keyboard(self):
        app = self.make_app()
        keys(app, "esc", "esc", "p")                         # POWER OFF? (Y/N)
        self.assertIsNotNone(app.confirm)
        keys(app, "f4", "dial+", "f1", "f2")
        self.assertIsNotNone(app.confirm)                    # still asking
        self.assertIsNone(app.exit_request)
        keys(app, "n")
        keys(app, "n")
        self.assertIsNotNone(app.choice)                     # NEW: document, book, entry?
        keys(app, "f4", "dial+", "f1")
        self.assertIsNotNone(app.choice)                     # that too is the keyboard's
        keys(app, "d")                                       # a prompt: NEW DOCUMENT
        type_text(app, "Made by dial")
        keys(app, "f4")                                      # the push is Enter there
        self.assertTrue(os.path.exists(os.path.join(self.root, "Made by dial.md")))

    def test_esc_goes_back_one_screen(self):
        app = self.make_app()
        # From the page menu: back to the page menu, as it was left.
        keys(app, "esc", "down", "down", "h")
        self.assertEqual(app.mode, app_module.MODE_HISTORY)
        keys(app, "esc")
        self.assertEqual(app.mode, app_module.MODE_MENU)
        self.assertEqual(app.menu_index, 2)
        keys(app, "ctrl+o")
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        # From HOME: back to HOME, as it was left.
        for letter, mode in (("d", app_module.MODE_DOCS), ("j", app_module.MODE_DOCS),
                             ("b", app_module.MODE_SHELF), ("s", app_module.MODE_SETUP)):
            keys(app, "esc", "esc", "down", "down", letter)
            self.assertEqual(app.mode, mode, letter)
            keys(app, "esc")
            self.assertEqual(app.mode, app_module.MODE_HOME, letter)   # the menu it came from
            self.assertEqual(app.menu_index, 2)                        # and where it was left
            keys(app, "up", "up", "enter")
            self.assertEqual(app.mode, app_module.MODE_EDIT, letter)
        # Opened from the page with a chord, a list goes back to the page.
        for chord in ("alt+d", "alt+h", "alt+k", "alt+l"):
            keys(app, chord, "esc")
            self.assertEqual(app.mode, app_module.MODE_EDIT, chord)
        # Opening something from a list is not going back: the next list
        # opened from the page still returns to the page.
        keys(app, "esc", "esc", "d", "enter")
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        keys(app, "alt+d", "esc")
        self.assertEqual(app.mode, app_module.MODE_EDIT)

    def test_history_restore_keeps_the_text_it_replaces(self):
        app = self.make_app()
        type_text(app, "version one")
        keys(app, "ctrl+s")
        type_text(app, " and then a mistake")
        keys(app, "alt+h")
        self.assertIn("HISTORY: untitled", screen(app)[0])
        self.assertIn("#1", screen(app)[2])
        keys(app, "enter", "y")
        self.assertEqual(app.editor.text, "version one")
        labels = [s.label for s in app.lib.snapshots("untitled.md")]
        self.assertEqual(labels, ["manual", "restore"])
        self.assertEqual(app.lib.read_snapshot(app.lib.snapshots("untitled.md")[1]),
                         "version one and then a mistake")
        keys(app, "ctrl+z")
        self.assertEqual(app.editor.text, "version one and then a mistake")


class JournalAndDateTests(TempDirCase):
    def test_journal_asks_for_the_date_before_creating_an_entry(self):
        app = self.make_app()
        keys(app, "alt+j")
        self.assertEqual(app.prompt.label, "TODAY IS")
        self.assertEqual(app.prompt.text, "2026-12-01")
        self.assertEqual(os.listdir(os.path.join(self.root, "journal")), [])
        keys(app, "enter")
        self.assertEqual(app.doc_id, "journal/2026-12-01.md")
        self.assertEqual(self.read("journal", "2026-12-01.md"), "# 2026-12-01 Tuesday\n\n\n")
        self.assertEqual((app.editor.row, app.editor.column), (2, 0))

    def test_a_wrong_system_date_is_corrected_not_trusted(self):
        app = self.make_app()
        self.assertIn("12-01?", screen(app)[-1])
        keys(app, "alt+j", "ctrl+u")
        type_text(app, "2026-12-14")
        keys(app, "enter")
        self.assertEqual(app.doc_id, "journal/2026-12-14.md")
        self.assertIn("12-14 ", screen(app)[-1])
        self.assertNotIn("12-14?", screen(app)[-1])
        type_text(app, "Dear diary.")
        keys(app, "alt+q")
        # Next session the system clock is still two weeks behind, but the
        # deck carries the correction, and still asks.
        self.clock.advance(86400)
        again = self.make_app()
        self.assertEqual(again.clock.iso(), "2026-12-15")
        self.assertFalse(again.clock.confirmed)
        keys(again, "alt+j")
        self.assertEqual(again.prompt.text, "2026-12-15")

    def test_rubbish_date_is_refused(self):
        app = self.make_app()
        keys(app, "alt+j", "ctrl+u")
        type_text(app, "tuesday")
        keys(app, "enter")
        self.assertIsNotNone(app.prompt)
        self.assertIn("NOT A DATE", "".join(screen(app)))
        self.assertEqual(os.listdir(os.path.join(self.root, "journal")), [])

    def test_same_day_reopens_the_entry_at_its_end_without_asking_again(self):
        app = self.make_app()
        keys(app, "alt+j", "enter")
        type_text(app, "Morning.")
        keys(app, "alt+t")
        keys(app, "alt+d", "tab", "tab", "enter")
        self.assertEqual(app.doc_id, "untitled.md")
        keys(app, "alt+j")
        self.assertIsNone(app.prompt)
        self.assertEqual(app.editor.text, "# 2026-12-01 Tuesday\n\nMorning.")
        self.assertEqual((app.editor.row, app.editor.column), (2, 8))

    def test_journal_entries_cannot_be_renamed(self):
        app = self.make_app()
        keys(app, "alt+j", "enter", "alt+r")
        self.assertIsNone(app.prompt)
        self.assertIn("NAMED BY THEIR DATE", screen(app)[-1])

    def test_set_date_from_the_menu(self):
        app = self.make_app()
        keys(app, "esc", "esc", "s", "t", "ctrl+u", "9", "enter")
        self.assertEqual(app.clock.iso(), "2026-12-09")
        self.assertTrue(app.clock.confirmed)


class GoalTests(TempDirCase):
    def test_live_count_and_progress_in_the_status_line(self):
        app = self.make_app()
        type_text(app, "one two three four five")
        line = screen(app, 100, 20)[-1]
        self.assertIn("0005 WORDS", line)
        self.assertIn("+5 SESSION", line)
        self.assertIn("DAILY", line)
        self.assertIn("5/500", line)

    def test_goal_is_configurable_and_persists(self):
        app = self.make_app()
        keys(app, "alt+g", "ctrl+u")
        type_text(app, "10 s")
        keys(app, "enter")
        type_text(app, "a b c d e f g h i j")
        self.clock.advance(5)
        app.tick()  # the "GOAL: ..." notice gives the line back
        line = screen(app, 100, 20)[-1]
        self.assertIn("SESSION " + "█" * 10 + " 10/10 *", line)
        keys(app, "alt+q")
        again = self.make_app()
        self.assertEqual((again.goals.target, again.goals.mode), (10, "session"))
        self.assertIn("0/10", screen(again, 100, 20)[-1])  # a new session starts at nought

    def test_daily_total_carries_across_sessions_and_documents(self):
        app = self.make_app()
        type_text(app, "one two three")
        keys(app, "alt+n", "b", "enter")
        type_text(app, "four five")
        keys(app, "alt+q")
        again = self.make_app()
        self.assertIn("5/500", screen(again, 100, 20)[-1])
        self.assertIn("+0 SESSION", screen(again, 100, 20)[-1])
        self.clock.advance(86400)
        self.assertIn("0/500", screen(again, 100, 20)[-1])

    def test_goal_off(self):
        app = self.make_app()
        keys(app, "alt+g", "ctrl+u", "0", "enter")
        self.assertNotIn("/", screen(app, 100, 20)[-1].replace("12-01", ""))

    def test_bad_goal_is_refused(self):
        app = self.make_app()
        keys(app, "alt+g", "ctrl+u", "x", "enter")
        self.assertIsNotNone(app.prompt)
        self.assertEqual(app.goals.target, 500)


class ExportCommandTests(TempDirCase):
    def test_export_reports_success_after_showing_progress(self):
        calls = []

        def fake(root, stamp, include_history=False):
            calls.append((root, stamp, include_history))
            return "EXPORTED 2 FILES TO USB - SAFE TO REMOVE"

        app = self.make_app(usb_export=fake)
        type_text(app, "unsaved words")
        keys(app, "alt+x")
        app.tick()
        self.assertEqual(calls, [])  # nothing blocks before the notice is drawn
        self.assertIn("EXPORTING", screen(app)[-1])
        app.tick()
        self.assertEqual(calls, [(app.lib.root, "20261201-090000", False)])
        self.assertEqual(self.read("untitled.md"), "unsaved words\n")
        self.assertIn("SAFE TO REMOVE", screen(app)[-1])

    def test_no_stick_is_a_clear_message_and_writing_continues(self):
        def fake(root, stamp, include_history=False):
            raise export.ExportError("NO USB STICK FOUND - PLUG ONE IN AND TRY AGAIN")

        app = self.make_app(usb_export=fake)
        keys(app, "alt+x")
        screen(app)
        app.tick()
        self.assertIn("EXPORT FAILED: NO USB STICK FOUND", screen(app, 100, 20)[-1])
        type_text(app, "still writing")
        self.assertEqual(app.editor.text, "still writing")

    def test_default_exporter_on_a_machine_with_no_stick(self):
        # The real UsbStick against this host: no /proc/mounts, no /sys/block.
        app = self.make_app()
        with mock.patch("writerdeck.export.mounted_usb", return_value=[]), \
             mock.patch("writerdeck.export.usb_partitions", return_value=[]):
            keys(app, "alt+x")
            screen(app)
            app.tick()
        self.assertIn("NO USB STICK FOUND", screen(app, 100, 20)[-1])


class EffectsTests(TempDirCase):
    def test_boot_text_types_out_then_yields_to_the_editor(self):
        app = self.make_app(effects=True)
        self.assertEqual(app.mode, app_module.MODE_BOOT)
        self.assertTrue(app.animating)
        first = screen(app)
        self.assertEqual(first[0].strip(), "")
        self.clock.advance(0.05)
        partial = screen(app)[0].strip()
        self.assertTrue("MAGWRITE UNIFIED WRITING SYSTEM".startswith(partial) and partial)
        self.clock.advance(5)
        full = screen(app)
        self.assertIn("MAGWRITE UNIFIED WRITING SYSTEM", full[0])
        self.assertTrue(any("UNCONFIRMED" in line for line in full))
        self.assertTrue(any("> untitled" in line for line in full))
        app.tick()
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        self.assertLess(app.boot_until - app.mode_since, 2.0)

    def start_default(self, **config):
        import json
        state = os.path.join(self.root, ".writerdeck")
        os.makedirs(state, exist_ok=True)
        with open(os.path.join(state, "config.json"), "w", encoding="utf-8") as handle:
            json.dump(config, handle)
        return self.make_app()

    def test_every_start_opens_on_the_main_menu(self):
        app = self.start_default(effects=False, start_in_menu=True)
        self.assertEqual(app.mode, app_module.MODE_HOME)
        self.assertTrue(any("RESUME: UNTITLED" in line for line in screen(app)))
        keys(app, "esc")                                  # HOME is the top: ESC stays
        self.assertEqual(app.mode, app_module.MODE_HOME)
        keys(app, "enter")                                # ENTER resumes the page
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        type_text(app, "still here")
        keys(app, "ctrl+s")
        again = self.make_app()                           # a clean start: HOME
        self.assertEqual(again.mode, app_module.MODE_HOME)
        keys(again, "enter")
        self.assertEqual(again.editor.text, "still here")

    def test_the_menu_start_survives_a_power_cut(self):
        app = self.start_default(effects=False, start_in_menu=True)
        keys(app, "enter")
        type_text(app, "unsaved words")
        app.tick_until_saved() if hasattr(app, "tick_until_saved") else keys(app, "ctrl+s")
        cut = self.make_app()                             # no shutdown: power lost
        self.assertEqual(cut.mode, app_module.MODE_HOME)
        self.assertTrue(cut.recovered)
        keys(cut, "enter")
        self.assertEqual(cut.editor.text, "unsaved words")

    def test_a_key_during_the_start_up_text_is_not_a_menu_choice(self):
        app = self.start_default(effects=True, start_in_menu=True)
        self.assertEqual(app.mode, app_module.MODE_BOOT)
        keys(app, "p")                                    # P is POWER OFF at HOME
        self.assertEqual(app.mode, app_module.MODE_HOME)
        self.assertIsNone(app.confirm)
        self.assertIsNone(app.exit_request)

    def test_a_key_during_boot_is_typed_not_swallowed(self):
        app = self.make_app(effects=True)
        type_text(app, "Go")
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        self.assertEqual(app.editor.text, "Go")

    def test_typed_out_titles_never_gate_input(self):
        app = self.make_app(effects=True)
        keys(app, "x", "esc")
        self.assertEqual(screen(app)[0].split(), ["MW-02", "P", "MUWS", "0.1"])  # "PAGE MENU", one cell in
        keys(app, "r")  # pressed before the title has finished appearing
        self.assertEqual(app.prompt.label, "RENAME TO")
        keys(app, "esc")
        self.assertFalse(app.animating)



class ExtrasTests(TempDirCase):
    def goal_app(self, effects=False):
        app = self.make_app(effects=effects)
        self.settle(app)
        keys(app, "alt+g", "ctrl+u")
        type_text(app, "5 s")
        keys(app, "enter")
        self.settle(app, 5)
        return app

    def test_reaching_the_goal_is_said_once_and_flashes(self):
        app = self.goal_app()
        type_text(app, "a b c d ")
        app.tick()
        self.assertIsNone(app.message)
        type_text(app, "e ")
        app.tick()
        self.assertIn("GOAL REACHED  0005 WORDS SESSION", screen(app, 66, 20)[-1])
        self.assertTrue(app.animating)
        styles = set()
        for _ in range(6):
            styles.add(app.render(66, 20).rows[-1][0][1])
            self.clock.advance(0.2)
        self.assertEqual(len(styles), 2)
        self.settle(app, 6)
        self.assertIsNone(app.message)
        # Dipping under the goal and back is not news a second time.
        keys(app, "backspace", "backspace")
        app.tick()
        type_text(app, "e ")
        app.tick()
        self.assertIsNone(app.message)

    def test_a_goal_already_met_when_it_is_set_says_nothing(self):
        app = self.make_app()
        type_text(app, "a b c d e f g ")
        app.tick()
        keys(app, "alt+g", "ctrl+u")
        type_text(app, "5 s")
        keys(app, "enter")
        self.settle(app, 5)
        type_text(app, "h ")
        app.tick()
        self.assertIsNone(app.message)

    def test_power_off_collapses_the_picture_then_leaves(self):
        app = self.make_app(effects=True)
        self.settle(app, 3)
        type_text(app, "kept")
        app.cmd_poweroff()
        keys(app, "y")
        self.assertEqual(app.mode, app_module.MODE_OFF)
        self.assertIsNone(app.exit_request)
        self.assertEqual(self.read("untitled.md"), "kept\n")
        def lit(frame):
            return sum(len(text) for row in frame.rows for text, style in row
                       if style == "reverse")
        first = app.render(66, 20)
        self.assertIsNone(first.cursor)
        self.assertEqual(len(first.rows), 20)
        seen = [lit(first)]
        for _ in range(8):
            self.clock.advance(0.1)
            keys(app, "x")          # nothing is listening
            app.tick()
            seen.append(lit(app.render(66, 20)))
        self.assertEqual(seen, sorted(seen, reverse=True))
        self.assertGreater(seen[0], 66 * 10)
        self.assertEqual(seen[-1], 0)
        self.clock.advance(0.2)
        app.tick()
        self.assertEqual(app.exit_request, "poweroff")
        self.assertEqual(self.read("untitled.md"), "kept\n")

    def test_power_off_without_effects_leaves_at_once(self):
        app = self.make_app()
        app.cmd_poweroff()
        keys(app, "y")
        self.assertEqual(app.exit_request, "poweroff")


if __name__ == "__main__":
    unittest.main()
