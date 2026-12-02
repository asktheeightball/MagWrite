"""Book mode through the app: keys in, frames and files out.

Nothing here has been seen on a real screen. These tests drive the pure state
machine; ``tui.py`` (unchanged by book mode) is what puts frames on the console.
"""

import json
import os
import subprocess
import sys
import textwrap
import unittest
from unittest import mock

from writerdeck import app as app_module
from writerdeck import export, neohtml, neolib
from writerdeck.bookui import book_status_line
from writerdeck.tests.helpers import TempDirCase, keys, screen, type_text
from writerdeck.tests.helpers import to_page

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SIZES = ((40, 12), (66, 20), (100, 30))
LQ, RQ, RS, EM, ELLIPSIS = "“", "”", "’", "—", "…"
FLAG = '<span class="ph-mark" data-sid="s-abc" contenteditable="false">⚑</span>'


class BookCase(TempDirCase):
    def start_book(self, title="The Long Night", author=None, app=None):
        """A fresh app with a new book open on its first, empty chapter."""
        app = app or self.make_app()
        keys(app, "alt+l", "n")
        type_text(app, title)
        keys(app, "enter")
        if author is not None:
            keys(app, "ctrl+u")
            type_text(app, author)
        keys(app, "enter")
        self.assertIsNotNone(app.book)
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        return app

    def lib_path(self, *parts):
        return os.path.join(self.root, "NEO Library", *parts)

    def chapter_html(self, app, chapter_id=None):
        with open(app.book.chapter_path(chapter_id or app.chapter_id), "rb") as handle:
            return handle.read().decode("utf-8")

    def meta(self, app):
        with open(os.path.join(app.book.dir, "book.json"), "rb") as handle:
            return json.loads(handle.read().decode("utf-8"))

    def library_json(self):
        with open(self.lib_path("library.json"), "rb") as handle:
            return json.loads(handle.read().decode("utf-8"))

    def make_library(self, chapters, title="Made Elsewhere", extra=None):
        """A library on disk as another program left it. ``chapters`` is a
        list of ``(id, html)``. Returns the book id."""
        book_id = "book-made-elsewhere-abc123-xyz12"
        os.makedirs(self.lib_path(book_id, "chapters"))
        for chapter_id, html in chapters:
            with open(self.lib_path(book_id, "chapters", chapter_id + ".html"), "wb") as handle:
                handle.write(html.encode("utf-8"))
        meta = {"id": book_id, "title": title, "subtitle": "", "series": "", "author": "Someone",
                "wordGoal": 0, "created": "2026-11-01T10:00:00.000Z",
                "modified": "2026-11-02T10:00:00.000Z",
                "chapterOrder": [c for c, _ in chapters],
                "tabNames": {"notes": "Notes", "outline": "Outline"}}
        meta.update(extra or {})
        with open(self.lib_path(book_id, "book.json"), "wb") as handle:
            handle.write(json.dumps(meta, indent=2).encode("utf-8"))
        with open(self.lib_path("library.json"), "wb") as handle:
            handle.write(json.dumps({
                "authorName": "Someone", "penNames": [], "firstRunDone": True, "pageTheme": "night",
                "features": {"cards": True}, "shelves": [
                    {"id": "shelf-1", "name": "Works in Progress", "bookIds": [book_id]}],
            }, indent=2).encode("utf-8"))
        return book_id

    def open_made_book(self, app):
        keys(app, "alt+l", "enter")
        self.assertIsNotNone(app.book)

    def snapshot_tree(self, top):
        found = {}
        for directory, _subdirs, names in os.walk(top):
            for name in names:
                path = os.path.join(directory, name)
                with open(path, "rb") as handle:
                    found[os.path.relpath(path, top)] = (handle.read(), os.stat(path).st_mtime_ns)
        return found


class StatusLineTests(unittest.TestCase):
    def line(self, cols, **kw):
        values = dict(name="Chapter 3 - The Arrival", chapter_words=1204, book_words=45210,
                      book_goal=80000, session=210, done=210, target=500, goal_mode="daily",
                      date_label="2026-12-01?", save_state="SAVED")
        values.update(kw)
        return book_status_line(cols, **values)

    def test_always_exactly_the_width(self):
        for cols in range(20, 140):
            for goal in (0, 80000):
                for target in (0, 500):
                    self.assertEqual(len(self.line(cols, book_goal=goal, target=target)), cols)

    def test_book_goal_sits_beside_the_session_and_daily_goals(self):
        line = self.line(110)
        for part in ("Chapter 3 - The Arrival", "1204 WORDS", "BOOK 45210/80000 56%", "+210 SESSION",
                     "DAILY 210/500", "2026-12-01?", "SAVED"):
            self.assertIn(part, line)
        line = self.line(66)
        for part in ("Chapter 3", "1204W", "BOOK 45210/80000", "210/500", "SAVED"):
            self.assertIn(part, line)
        line = self.line(40)
        for part in ("Chapter", "1204W", "56%", "210/500", "SAVED"):
            self.assertIn(part, line)
        self.assertIn("BOOK 45210W", self.line(100, book_goal=0))
        self.assertIn("SAVE FAILED", self.line(24, save_state="SAVE FAILED"))


class BookshelfTests(BookCase):
    def test_first_visit_shows_an_empty_shelf_and_creates_nothing(self):
        app = self.make_app()
        keys(app, "alt+l")
        text = "\n".join(screen(app))
        self.assertIn("BOOKSHELF", text)
        self.assertIn("NO BOOKS YET", text)
        self.assertFalse(os.path.exists(self.lib_path()))
        keys(app, "esc")
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        self.assertEqual(app.doc_id, "untitled.md")

    def test_new_book_with_the_author_defaulting_to_the_librarys(self):
        app = self.start_book("The Long Night", author="Jesse Writer")
        self.assertEqual(self.meta(app)["title"], "The Long Night")
        self.assertEqual(self.meta(app)["author"], "Jesse Writer")
        self.assertEqual(self.library_json()["authorName"], "Jesse Writer")
        self.assertEqual(self.library_json()["shelves"][0]["bookIds"], [app.book.id])
        self.assertIn("CHAPTER 1", screen(app)[0])
        self.assertIn("The Long Night", screen(app)[0])
        type_text(app, "It begins.")
        keys(app, "alt+l", "n")
        type_text(app, "Second Book")
        keys(app, "enter")
        self.assertEqual(app.prompt.label, "AUTHOR")
        self.assertEqual(app.prompt.text, "Jesse Writer")
        keys(app, "enter")
        self.assertEqual(self.meta(app)["author"], "Jesse Writer")
        self.assertEqual(len(self.library_json()["shelves"][0]["bookIds"]), 2)
        # the first book's words went to the card before the second was opened
        first = self.library_json()["shelves"][0]["bookIds"][0]
        with open(self.lib_path(first, "book.json"), "rb") as handle:
            self.assertEqual(json.loads(handle.read().decode("utf-8"))["wordCount"], 2)

    def test_a_book_needs_a_title_and_escape_cancels(self):
        app = self.make_app()
        keys(app, "alt+l", "n", "enter")
        self.assertIsNotNone(app.prompt)
        self.assertIn("NEEDS A TITLE", "".join(screen(app)))
        keys(app, "esc")
        self.assertEqual(app.mode, app_module.MODE_SHELF)
        keys(app, "n")
        type_text(app, "Abandoned")
        keys(app, "enter", "esc")
        self.assertIsNone(app.book)
        self.assertFalse(os.path.exists(self.lib_path()))

    def test_list_shows_shelves_books_counts_and_goal_progress(self):
        app = self.start_book("The Long Night")
        type_text(app, "one two three four five")
        keys(app, "alt+l")
        lines = screen(app)
        self.assertIn("WORKS IN PROGRESS", lines[2])
        self.assertIn("* The Long Night", lines[3])
        self.assertIn("5w", lines[3])
        keys(app, "g", "ctrl+u")
        type_text(app, "20")
        keys(app, "enter")
        self.assertEqual(self.meta(app)["wordGoal"], 20)
        line = screen(app)[3]
        self.assertIn("5w ██" + "·" * 8 + "  25%", line)
        app.config["ascii_display"] = True
        self.assertIn("5w [##........]  25%", screen(app)[3])
        app.config["ascii_display"] = False
        self.assertIn("5w 25%", screen(app, 40, 12)[3])
        keys(app, "g", "ctrl+u", "x", "enter")
        self.assertIsNotNone(app.prompt)
        keys(app, "esc")

    def test_rename_book_and_shelf_new_shelf_and_move_between_shelves(self):
        app = self.start_book("Working Title")
        keys(app, "alt+l", "r", "ctrl+u")
        type_text(app, "The Real Title")
        keys(app, "enter")
        self.assertEqual(self.meta(app)["title"], "The Real Title")
        self.assertIn("The Real Title", screen(app)[3])
        self.assertTrue(os.path.isdir(app.book.dir))           # the folder keeps its name
        keys(app, "up", "r", "ctrl+u")
        type_text(app, "Drafts")
        keys(app, "enter")
        self.assertEqual(self.library_json()["shelves"][0]["name"], "Drafts")
        keys(app, "s")
        type_text(app, "Finished")
        keys(app, "enter")
        shelves = self.library_json()["shelves"]
        self.assertEqual([s["name"] for s in shelves], ["Drafts", "Finished"])
        self.assertIn("FINISHED", "\n".join(screen(app)))
        keys(app, "up", "m")
        shelves = self.library_json()["shelves"]
        self.assertEqual([s["bookIds"] for s in shelves], [[], [app.book.id]])
        self.assertIn("MOVED TO FINISHED", screen(app)[-1])
        self.assertEqual(app.shelf_rows[app.shelf_index]["id"], app.book.id)
        keys(app, "M")
        self.assertEqual([s["bookIds"] for s in self.library_json()["shelves"]], [[app.book.id], []])

    def test_a_new_book_goes_on_the_shelf_under_the_cursor(self):
        app = self.start_book("First")
        keys(app, "alt+l", "s")
        type_text(app, "Second Shelf")
        keys(app, "enter", "n")
        type_text(app, "On The Second")
        keys(app, "enter", "enter")
        shelves = self.library_json()["shelves"]
        self.assertEqual(len(shelves[0]["bookIds"]), 1)
        self.assertEqual(shelves[1]["bookIds"], [app.book.id])

    def test_no_key_on_the_shelf_removes_a_book(self):
        app = self.start_book("Keep Me")
        type_text(app, "words")
        keys(app, "alt+l")
        before = sorted(os.listdir(self.lib_path()))
        for name in ("a", "d", "x", "delete", "backspace", "ctrl+d", "ctrl+k", "ctrl+w", "y", "Y", "z"):
            keys(app, name)
            if app.prompt or app.confirm:
                keys(app, "esc")
        self.assertEqual(sorted(os.listdir(self.lib_path())), before)
        self.assertEqual(len(self.library_json()["shelves"][0]["bookIds"]), 1)

    def test_books_written_elsewhere_scripts_and_strays_are_listed(self):
        book_id = self.make_library([("ch-1", "<p>Words here.</p>")], extra={"wordCount": 2})
        os.makedirs(self.lib_path("book-stray-1-abcde", "chapters"))
        os.makedirs(self.lib_path("book-script-2-abcde", "chapters"))
        with open(self.lib_path("book-script-2-abcde", "book.json"), "w") as handle:
            json.dump({"id": "book-script-2-abcde", "title": "A Script", "format": "screenplay",
                       "chapterOrder": []}, handle)
        app = self.make_app()
        keys(app, "alt+l")
        text = "\n".join(screen(app))
        self.assertIn("Made Elsewhere", text)
        self.assertIn("NOT ON ANY SHELF", text)
        self.assertIn("SCREENPLAY", text)
        keys(app, "down", "down", "enter")          # the screenplay
        self.assertIsNone(app.book)
        self.assertIn("SCREENPLAY", screen(app, 100, 20)[-1])
        keys(app, "down", "m")                      # the stray goes onto the shelf
        self.assertEqual(self.library_json()["shelves"][0]["bookIds"],
                         [book_id, "book-stray-1-abcde"])


class EnterRuleTests(BookCase):
    def lines(self, app):
        return list(app.editor.lines)

    def cursor(self, app):
        return (app.editor.row, app.editor.column)

    def test_one_enter_is_a_paragraph_two_a_scene_break_three_a_chapter(self):
        app = self.start_book()
        type_text(app, "The end of a scene.")
        keys(app, "enter")
        self.assertEqual(self.lines(app), ["The end of a scene.", ""])
        keys(app, "enter")
        self.assertEqual(self.lines(app), ["The end of a scene.", "***", ""])
        self.assertEqual(self.cursor(app), (2, 0))
        first = app.chapter_id
        keys(app, "enter")
        self.assertEqual(len(app.book.order), 2)
        self.assertEqual(app.chapter_id, app.book.order[1])
        self.assertEqual(self.lines(app), [""])
        self.assertIn("CHAPTER 2", screen(app)[0])
        self.assertEqual(self.chapter_html(app, first), "<p>The end of a scene.</p>")
        self.assertEqual(self.chapter_html(app), "<p><br></p>")
        self.assertEqual(self.meta(app)["chapterOrder"], app.book.order)
        type_text(app, "A new chapter.")
        self.settle(app)
        self.assertEqual(self.chapter_html(app), "<p>A new chapter.</p>")
        self.assertEqual(self.meta(app)["wordCount"], 8)

    def test_backspace_walks_back_out_of_each_step(self):
        app = self.start_book()
        type_text(app, "Kept.")
        keys(app, "enter", "enter", "enter")
        self.assertEqual(len(app.book.order), 2)
        keys(app, "backspace")                       # the empty new chapter goes
        self.assertEqual(len(app.book.order), 1)
        self.assertEqual(self.lines(app), ["Kept."])
        self.assertEqual(self.cursor(app), (0, 5))
        self.assertEqual(len(os.listdir(os.path.join(app.book.dir, "chapters"))), 1)
        keys(app, "enter", "enter")
        self.assertEqual(self.lines(app), ["Kept.", "***", ""])
        keys(app, "backspace")                       # under a break: the break goes
        self.assertEqual(self.lines(app), ["Kept.", ""])
        self.assertEqual(self.cursor(app), (1, 0))
        keys(app, "backspace")
        self.assertEqual(self.lines(app), ["Kept."])
        self.assertEqual(self.cursor(app), (0, 5))

    def test_the_same_three_presses_work_in_the_middle_of_text(self):
        app = self.start_book()
        type_text(app, "Before the cut. After the cut.")
        app.editor.place(0, 16)
        keys(app, "enter")
        self.assertEqual(self.lines(app), ["Before the cut. ", "After the cut."])
        self.assertEqual(self.cursor(app), (1, 0))
        keys(app, "enter")
        self.assertEqual(self.lines(app), ["Before the cut. ", "***", "After the cut."])
        self.assertEqual(self.cursor(app), (2, 0))
        first = app.chapter_id
        keys(app, "enter")
        self.assertEqual(len(app.book.order), 2)
        self.assertEqual(self.lines(app), ["After the cut."])
        self.assertEqual(self.cursor(app), (0, 0))
        self.assertEqual(self.chapter_html(app, first), "<p>Before the cut. </p>")
        self.assertEqual(self.chapter_html(app), "<p>After the cut.</p>")
        # Backspace at the very start of the chapter joins it back ...
        keys(app, "backspace")
        self.assertEqual(app.book.order, [first])
        self.assertEqual(self.lines(app), ["Before the cut. ", "After the cut."])
        self.assertEqual(self.cursor(app), (1, 0))
        self.assertEqual(self.chapter_html(app), "<p>Before the cut. </p><p>After the cut.</p>")
        self.assertEqual(os.listdir(os.path.join(app.book.dir, "chapters")), [first + ".html"])
        # ... and once more joins the paragraph.
        keys(app, "backspace")
        self.assertEqual(self.lines(app), ["Before the cut. After the cut."])
        self.assertEqual(self.cursor(app), (0, 16))

    def test_backspace_after_the_second_press_mid_text(self):
        app = self.start_book()
        type_text(app, "One two")
        app.editor.place(0, 4)
        keys(app, "enter", "enter")
        self.assertEqual(self.lines(app), ["One ", "***", "two"])
        keys(app, "backspace")
        self.assertEqual(self.lines(app), ["One ", "two"])
        self.assertEqual(self.cursor(app), (1, 0))
        keys(app, "ctrl+z")                          # and undo brings the break back
        self.assertEqual(self.lines(app), ["One ", "***", "two"])

    def test_a_key_between_presses_starts_the_count_again(self):
        app = self.start_book()
        type_text(app, "One two")
        app.editor.place(0, 4)
        keys(app, "enter", "right", "left", "enter")
        self.assertEqual(self.lines(app), ["One ", "", "two"])
        self.assertEqual(self.cursor(app), (2, 0))
        keys(app, "enter")                           # now it is the second in a row
        self.assertEqual(self.lines(app), ["One ", "***", "two"])

    def test_enter_at_the_start_of_a_paragraph(self):
        app = self.start_book()
        type_text(app, "First.\nSecond.")
        app.editor.place(1, 0)
        keys(app, "enter")
        self.assertEqual(self.lines(app), ["First.", "", "Second."])
        keys(app, "enter")
        self.assertEqual(self.lines(app), ["First.", "***", "Second."])
        keys(app, "enter")
        self.assertEqual(self.lines(app), ["Second."])
        self.assertEqual(self.chapter_html(app, app.book.order[0]), "<p>First.</p>")

    def test_enter_on_a_break_line_does_nothing_and_backspace_removes_it_whole(self):
        app = self.start_book()
        type_text(app, "One.")
        keys(app, "enter", "enter")
        type_text(app, "Two.")
        app.editor.place(1, 2)
        keys(app, "enter", "enter", "enter")
        self.assertEqual(self.lines(app), ["One.", "***", "Two."])
        keys(app, "backspace")
        self.assertEqual(self.lines(app), ["One.", "Two."])
        self.assertEqual(self.cursor(app), (0, 4))
        keys(app, "ctrl+z")
        app.editor.place(1, 0)
        keys(app, "delete")
        self.assertEqual(self.lines(app), ["One.", "Two."])
        self.assertEqual(self.cursor(app), (1, 0))
        keys(app, "ctrl+z")
        app.editor.place(0, 4)
        keys(app, "delete")                          # Delete just above a break
        self.assertEqual(self.lines(app), ["One.", "Two."])
        self.assertEqual(self.cursor(app), (0, 4))

    def test_a_first_empty_line_just_takes_a_new_line(self):
        app = self.start_book()
        keys(app, "enter")
        self.assertEqual(self.lines(app), ["", ""])
        self.assertEqual(len(app.book.order), 1)

    def test_blank_lines_at_the_seam_stay_behind(self):
        app = self.start_book()
        type_text(app, "Head.\n")
        self.assertEqual(self.lines(app), ["Head.", ""])
        keys(app, "enter")
        type_text(app, "x")
        keys(app, "backspace")
        self.assertEqual(self.lines(app), ["Head.", "***", ""])
        first = app.chapter_id
        keys(app, "enter")
        self.assertEqual(self.chapter_html(app, first), "<p>Head.</p>")
        self.assertEqual(self.lines(app), [""])

    def test_on_a_page_that_is_not_story_enter_is_only_a_new_line(self):
        app = self.start_book()
        app.book.set_kind(app.chapter_id, "dedication")
        type_text(app, "For K.")
        keys(app, "enter", "enter", "enter")
        self.assertEqual(self.lines(app), ["For K.", "", "", ""])
        self.assertEqual(len(app.book.order), 1)

    def test_the_split_chapter_keeps_its_untouched_bytes(self):
        odd = '<p>Head stays.</p>\n<p>Tail <em>one</em>.</p>\n<p style="text-align: center;">Tail&nbsp;two ' + FLAG + '</p>\n'
        self.make_library([("ch-1", odd)])
        app = self.make_app()
        self.open_made_book(app)
        app.editor.place(1, 0)
        keys(app, "enter", "enter", "enter")
        self.assertEqual(len(app.book.order), 2)
        self.assertEqual(self.chapter_html(app, "ch-1"), "<p>Head stays.</p>\n")
        self.assertEqual(self.chapter_html(app),
                         '<p>Tail <em>one</em>.</p>\n<p style="text-align: center;">Tail&nbsp;two ' + FLAG + '</p>\n')
        keys(app, "backspace")
        self.assertEqual(self.chapter_html(app, "ch-1"), odd)

    def test_poetry_and_flush_paragraphs(self):
        app = self.start_book()
        type_text(app, "Roses are red")
        keys(app, "alt+y")
        self.assertEqual(self.lines(app), [neohtml.POETRY + "Roses are red"])
        self.assertEqual(self.cursor(app), (0, 14))
        keys(app, "enter")                           # Enter steps back into prose
        type_text(app, "Plain again.")
        keys(app, "enter")
        type_text(app, "NOTICE")
        keys(app, "esc", "u")
        self.assertEqual(self.lines(app), [neohtml.POETRY + "Roses are red", "Plain again.", neohtml.FLUSH + "NOTICE"])
        self.settle(app)
        self.assertEqual(self.chapter_html(app),
                         '<p class="poetry"><i>Roses are red</i></p><p>Plain again.</p><p class="flush">NOTICE</p>')
        keys(app, "alt+u")                           # and off again
        self.assertEqual(self.lines(app)[2], "NOTICE")
        keys(app, "alt+t", "right", "backspace")     # Backspace at its start: prose
        self.assertEqual(self.lines(app)[0], "Roses are red")
        keys(app, "alt+y", "alt+e", "enter", "alt+y", "enter")
        self.assertEqual(self.lines(app)[-1], "")    # an empty poetry line turns to prose in place
        row = screen(app)[1]
        self.assertTrue(row.strip().startswith("~Roses"))


class TypographyTests(BookCase):
    def test_dashes_ellipses_and_quotes_as_they_are_typed(self):
        app = self.start_book()
        type_text(app, '"Don\'t," she said--"not yet..."')
        expected = LQ + "Don" + RS + "t," + RQ + " she said" + EM + LQ + "not yet" + ELLIPSIS + RQ
        self.assertEqual(app.editor.text, expected)
        self.settle(app)
        self.assertEqual(self.chapter_html(app), "<p>" + expected + "</p>")
        self.assertIn(expected, screen(app)[1])

    def test_quotes_see_through_emphasis_marks(self):
        app = self.start_book()
        type_text(app, '*"Run,"* he said. **"Now."**')
        self.assertEqual(app.editor.text,
                         "*" + LQ + "Run," + RQ + "* he said. **" + LQ + "Now." + RQ + "**")
        self.settle(app)
        self.assertEqual(self.chapter_html(app),
                         "<p><i>" + LQ + "Run," + RQ + "</i> he said. <b>" + LQ + "Now." + RQ + "</b></p>")

    def test_backspace_gives_the_typed_characters_back(self):
        app = self.start_book()
        type_text(app, "wait--")
        self.assertEqual(app.editor.text, "wait" + EM)
        keys(app, "backspace")
        self.assertEqual(app.editor.text, "wait--")
        keys(app, "backspace")
        self.assertEqual(app.editor.text, "wait-")
        type_text(app, 'x "')
        self.assertEqual(app.editor.text, "wait-x " + LQ)
        keys(app, "backspace")
        self.assertEqual(app.editor.text, 'wait-x "')
        type_text(app, "a...")
        keys(app, "left", "right", "backspace")      # not straight after: a plain delete
        self.assertEqual(app.editor.text, 'wait-x "a')

    def test_numbers_and_hyphenated_words_are_left_alone(self):
        app = self.start_book()
        type_text(app, "pages 10-12, a well-known 3.14, e.g. -5")
        self.assertEqual(app.editor.text, "pages 10-12, a well-known 3.14, e.g. -5")

    def test_the_switch_turns_it_off(self):
        os.makedirs(os.path.join(self.root, ".writerdeck"))
        with open(os.path.join(self.root, ".writerdeck", "config.json"), "w") as handle:
            handle.write('{"effects": false, "smart_typography": false, "start_in_menu": false}')
        app = self.start_book()
        type_text(app, '"plain"--and...')
        self.assertEqual(app.editor.text, '"plain"--and...')

    def test_ascii_fallback_changes_the_screen_and_not_the_file(self):
        os.makedirs(os.path.join(self.root, ".writerdeck"))
        with open(os.path.join(self.root, ".writerdeck", "config.json"), "w") as handle:
            handle.write('{"effects": false, "ascii_display": true, "start_in_menu": false}')
        app = self.start_book()
        type_text(app, '"Café," she said--so...')
        frame = app.render(66, 20)
        row = frame.lines()[1]
        self.assertIn('"Cafe," she said-so.', row)
        self.assertTrue(all(ord(c) < 127 for line in frame.lines() for c in line))
        self.assertEqual(frame.cursor, (1, 4 + len(app.editor.text)))
        self.settle(app)
        self.assertEqual(self.chapter_html(app),
                         "<p>" + LQ + "Café," + RQ + " she said" + EM + "so" + ELLIPSIS + "</p>")

    def test_italic_and_bold_are_stored_as_neo_stores_them_and_shown_distinctly(self):
        app = self.start_book()
        type_text(app, "A *quiet* and **loud** word.")
        self.settle(app)
        self.assertEqual(self.chapter_html(app), "<p>A <i>quiet</i> and <b>loud</b> word.</p>")
        row = app.render(66, 20).rows[1]
        styles = dict((text, style) for text, style in row)
        self.assertEqual(styles["quiet"], app_module.BOLD)
        self.assertEqual(styles["loud"], app_module.BOLD)
        self.assertEqual(styles["*"], app_module.DIM)
        self.assertEqual(styles["**"], app_module.DIM)
        self.assertEqual(styles[" and "], app_module.NORMAL)
        self.assertEqual("".join(text for text, _ in row), screen(app)[1])
        used = {style for r in app.render(66, 20).rows for _t, style in r}
        self.assertTrue(used <= {"normal", "bold", "dim", "reverse", "bold+reverse"})
        self.assertEqual(app.word_count(), 5)

    def test_tab_is_neos_two_em_spaces(self):
        app = self.start_book()
        keys(app, "tab")
        type_text(app, "x")
        self.assertEqual(app.editor.text, "  x")
        self.assertEqual(screen(app)[1][:7], "      x")      # margin, indent, the two spaces


class ChapterTests(BookCase):
    def three_chapters(self):
        app = self.start_book()
        type_text(app, "First chapter words.")
        keys(app, "alt+n")
        type_text(app, "Second chapter words here.")
        keys(app, "alt+n")
        type_text(app, "Third.")
        return app

    def test_new_previous_next_and_the_place_in_each_is_remembered(self):
        app = self.three_chapters()
        self.assertEqual(len(app.book.order), 3)
        self.assertIn("CHAPTER 3", screen(app)[0])
        self.assertEqual(self.chapter_html(app, app.book.order[0]), "<p>First chapter words.</p>")
        keys(app, "alt+,")
        self.assertIn("CHAPTER 2", screen(app)[0])
        self.assertEqual(app.editor.text, "Second chapter words here.")
        self.assertEqual(app.editor.column, 26)
        keys(app, "alt+b", "alt+,")
        self.assertIn("CHAPTER 1", screen(app)[0])
        keys(app, "alt+,")
        self.assertIn("FIRST CHAPTER", screen(app)[-1])
        keys(app, "esc", ".")
        self.assertIn("CHAPTER 2", screen(app)[0])
        self.assertEqual(app.editor.column, 21)
        keys(app, "alt+.", "alt+.")
        self.assertIn("NO CHAPTER THAT WAY", screen(app)[-1])
        self.assertEqual(self.chapter_html(app), "<p>Third.</p>")

    def test_chapter_title_shows_in_the_header_and_status_line(self):
        app = self.three_chapters()
        keys(app, "alt+r")
        self.assertEqual(app.prompt.label, "CHAPTER TITLE")
        type_text(app, "The Arrival")
        keys(app, "enter")
        self.assertEqual(self.meta(app)["chapterTitles"], {app.chapter_id: "The Arrival"})
        self.clock.advance(5)
        app.tick()
        lines = screen(app, 100, 30)
        self.assertIn("CHAPTER 3 - THE ARRIVAL", lines[0])
        self.assertIn("Chapter 3 - The Arrival", lines[-1])
        self.assertIn("0001 WORDS", lines[-1])
        self.assertIn("BOOK 8W", lines[-1])
        self.assertNotIn("The Arrival", self.chapter_html(app))    # the title is not in the chapter file

    def test_book_goal_in_the_status_line_beside_the_others(self):
        app = self.three_chapters()
        keys(app, "alt+w", "ctrl+u")
        type_text(app, "40")
        keys(app, "enter")
        self.clock.advance(5)
        app.tick()
        line = screen(app, 110, 30)[-1]
        self.assertIn("BOOK 8/40 20%", line)
        self.assertIn("+8 SESSION", line)
        self.assertIn("DAILY 8/500", line)
        type_text(app, " And two")
        self.assertIn("BOOK 10/40 25%", screen(app, 110, 30)[-1])
        self.assertIn("EDITED", screen(app, 110, 30)[-1])
        self.assertIn("25%", screen(app, 40, 12)[-1])
        self.assertEqual(self.meta(app)["wordGoal"], 40)

    def test_moving_words_between_chapters_is_not_writing(self):
        app = self.start_book()
        type_text(app, "one two three four")
        app.editor.place(0, 8)
        keys(app, "enter", "enter", "enter")
        self.clock.advance(5)
        app.tick()
        line = screen(app, 110, 30)[-1]
        self.assertIn("+4 SESSION", line)
        self.assertIn("BOOK 4W", line)
        keys(app, "backspace")
        self.clock.advance(5)
        app.tick()
        self.assertEqual(len(app.book.order), 1)
        self.assertIn("+4 SESSION", screen(app, 110, 30)[-1])

    def test_neos_daily_tally_moves_only_on_a_confirmed_date(self):
        app = self.start_book()
        type_text(app, "one two three")
        self.settle(app)
        self.assertNotIn("dailyCounts", self.meta(app))
        keys(app, "esc", "esc", "s", "t", "enter")   # the writer confirms today's date
        to_page(app)
        type_text(app, " four five")
        self.settle(app)
        # every word of the session counts once the date is trusted
        self.assertEqual(self.meta(app)["dailyCounts"], {"2026-12-01": {"start": 0, "end": 5}})
        self.assertEqual(self.meta(app)["wordCount"], 5)

    def test_leaving_for_a_document_and_coming_back(self):
        app = self.three_chapters()
        book_id = app.book.id
        keys(app, "alt+d", "enter")
        self.assertIsNone(app.book)
        self.assertEqual(app.doc_id, "untitled.md")
        self.assertIsNone(app.state["book"])
        type_text(app, "a plain markdown note")
        self.clock.advance(5)
        app.tick()
        self.assertIn("untitled", screen(app)[-1])
        keys(app, "alt+j", "enter")
        self.assertEqual(app.doc_id, "journal/2026-12-01.md")
        keys(app, "alt+l", "enter")
        self.assertEqual(app.book.id, book_id)
        self.assertEqual(self.read("untitled.md"), "a plain markdown note\n")
        self.assertEqual(app.editor.text, "Third.")
        self.assertEqual(self.chapter_html(app), "<p>Third.</p>")

    def test_the_document_menu_and_the_book_menu(self):
        app = self.start_book()
        keys(app, "esc")
        lines = screen(app, 66, 30)
        self.assertIn("MENU", lines[0])
        for key, label, method in app.BOOK_MENU:
            self.assertTrue(callable(getattr(app, method)), method)
            self.assertTrue(any(label in line for line in lines), label)
        letters = [item[0] for item in app.BOOK_MENU]
        self.assertEqual(len(letters), len(set(letters)))
        keys(app, "o")
        self.assertEqual(app.mode, app_module.MODE_OUTLINE)
        keys(app, "esc")
        self.assertEqual(app.mode, app_module.MODE_MENU)       # back to the page menu
        keys(app, "esc", "b")                                  # out to HOME, and BOOKS
        self.assertEqual(app.mode, app_module.MODE_SHELF)
        to_page(app)
        keys(app, "alt+d", "enter")
        letters = [item[0] for item in app.MENU]
        self.assertEqual(len(letters), len(set(letters)))

    def test_history_holds_the_chapter_and_restores_it(self):
        app = self.start_book()
        type_text(app, "Version *one*.")
        keys(app, "ctrl+s")
        self.assertIn("SNAPSHOT", screen(app)[-1])
        type_text(app, " And a mistake.")
        keys(app, "alt+h")
        self.assertIn("HISTORY: Chapter 1", screen(app)[0])
        keys(app, "enter", "y")
        self.assertEqual(app.editor.text, "Version *one*.")
        self.settle(app)
        self.assertEqual(self.chapter_html(app), "<p>Version <i>one</i>.</p>")
        keys(app, "ctrl+z")
        self.assertEqual(app.editor.text, "Version *one*. And a mistake.")
        history = os.path.join(self.root, ".writerdeck", "history", "NEO Library", app.book.id, "chapters", app.chapter_id)
        self.assertTrue(len(os.listdir(history)) >= 2)

    def test_a_failed_save_is_shown_and_retried(self):
        app = self.start_book()
        type_text(app, "precious")
        with mock.patch("writerdeck.storage.os.replace", side_effect=OSError(28, "No space left on device")):
            self.settle(app)
            self.assertEqual(app.save_state, "SAVE FAILED")
            keys(app, "alt+.")
            keys(app, "alt+l", "esc", "alt+q")
            self.assertIsNone(app.exit_request)
        self.assertEqual(app.editor.text, "precious")
        self.settle(app, 2.5)
        self.assertEqual(app.save_state, "SAVED")
        self.assertEqual(self.chapter_html(app), "<p>precious</p>")

    def test_export_carries_the_neo_library(self):
        app = self.three_chapters()
        self.settle(app)
        destination = os.path.join(self.root + "-stick", "magwrite-export", "one")
        self.addCleanup(__import__("shutil").rmtree, self.root + "-stick", True)
        copied = export.copy_library(self.root, destination)
        book = os.path.join(destination, "NEO Library", app.book.id)
        self.assertTrue(os.path.isfile(os.path.join(destination, "NEO Library", "library.json")))
        self.assertTrue(os.path.isfile(os.path.join(book, "book.json")))
        self.assertEqual(sorted(os.listdir(os.path.join(book, "chapters"))),
                         sorted(c + ".html" for c in app.book.order))
        self.assertTrue(os.path.isfile(os.path.join(destination, "untitled.md")))
        self.assertGreaterEqual(copied, 9)
        for _d, _s, names in os.walk(destination):
            for name in names:
                self.assertFalse(name.endswith(".wdtmp"), name)


class OutlineTests(BookCase):
    def book(self):
        app = self.start_book()
        type_text(app, "Alpha opens here.")
        keys(app, "enter", "enter")
        type_text(app, "Alpha second scene.")
        keys(app, "alt+n")
        type_text(app, "Beta is short.")
        keys(app, "alt+n")
        type_text(app, "Gamma.")
        ids = list(app.book.order)
        for chapter_id, title in zip(ids, ("Alpha", "Beta", "Gamma")):
            app.book.set_chapter_title(chapter_id, title)
        app.book.save_meta()
        return app, ids

    def test_lists_chapters_numbers_titles_counts_and_scenes(self):
        app, ids = self.book()
        keys(app, "alt+o")
        lines = screen(app, 66, 20)
        self.assertIn("OUTLINE: The Long Night", lines[0])
        self.assertIn("CHAPTER 1 - Alpha", lines[2])
        self.assertIn("6w", lines[2])
        self.assertIn("a  Alpha opens here.", lines[3])
        self.assertIn("b  Alpha second scene.", lines[4])
        self.assertIn("CHAPTER 2 - Beta", lines[5])
        self.assertIn("* CHAPTER 3 - Gamma", lines[7])
        self.assertEqual(app.outline_rows[app.outline_index]["id"], ids[2])

    def test_jump_to_a_chapter_and_to_a_scene(self):
        app, ids = self.book()
        keys(app, "alt+o", "k", "k", "enter")
        self.assertEqual(app.chapter_id, ids[1])
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        keys(app, "alt+o", "k", "enter")             # scene b of chapter 1
        self.assertEqual(app.chapter_id, ids[0])
        self.assertEqual((app.editor.row, app.editor.column), (2, 0))
        self.assertEqual(self.chapter_html(app, ids[2]), "<p>Gamma.</p>")

    def test_rename_a_chapter_title_from_the_list(self):
        app, ids = self.book()
        keys(app, "alt+o", "r", "ctrl+u")
        type_text(app, "Omega")
        keys(app, "enter")
        self.assertEqual(self.meta(app)["chapterTitles"][ids[2]], "Omega")
        self.assertIn("CHAPTER 3 - Omega", "\n".join(screen(app)))

    def test_reorder_renumbers_and_the_last_move_can_be_undone(self):
        app, ids = self.book()
        keys(app, "alt+o", "u")
        self.assertEqual(self.meta(app)["chapterOrder"], [ids[0], ids[2], ids[1]])
        text = "\n".join(screen(app))
        self.assertIn("CHAPTER 2 - Gamma", text)
        self.assertIn("CHAPTER 3 - Beta", text)
        self.assertEqual(app.outline_rows[app.outline_index]["id"], ids[2])
        keys(app, "u")
        self.assertEqual(self.meta(app)["chapterOrder"], [ids[2], ids[0], ids[1]])
        keys(app, "u")
        self.assertIn("ALREADY AT THE START", screen(app)[-1])
        keys(app, "z")
        self.assertEqual(self.meta(app)["chapterOrder"], [ids[0], ids[2], ids[1]])
        keys(app, "z")
        self.assertIn("NO MOVE TO UNDO", screen(app)[-1])
        keys(app, "d")
        self.assertEqual(self.meta(app)["chapterOrder"], ids)
        # nothing but book.json changed
        for chapter_id, text in zip(ids, ("Alpha second scene.", "Beta is short.", "Gamma.")):
            self.assertIn(text, self.chapter_html(app, chapter_id))
        keys(app, "esc")
        self.assertIn("CHAPTER 3 - GAMMA", screen(app)[0])

    def test_new_chapter_in_the_middle_renumbers_the_rest(self):
        app, ids = self.book()
        keys(app, "alt+o", "g", "k", "k", "k", "k", "k", "k", "c")
        order = self.meta(app)["chapterOrder"]
        self.assertEqual(len(order), 4)
        self.assertEqual(order[0], ids[0])
        self.assertEqual(order[2:], ids[1:])
        text = "\n".join(screen(app))
        self.assertIn("CHAPTER 3 - Beta", text)
        self.assertIn("CHAPTER 4 - Gamma", text)
        keys(app, "enter")
        self.assertEqual(app.chapter_id, order[1])
        self.assertIn("CHAPTER 2", screen(app)[0])

    def test_prologue_and_epilogue_only_at_the_ends(self):
        app, ids = self.book()
        keys(app, "alt+o", "p")
        self.assertIn("ONLY THE FIRST", screen(app)[-1])
        keys(app, "e")
        self.assertEqual(self.meta(app)["chapterKinds"], {ids[2]: "epilogue"})
        self.assertIn("EPILOGUE - Gamma", "\n".join(screen(app)))
        keys(app, "g")
        while app.outline_index:
            keys(app, "k")
        keys(app, "p")
        self.assertEqual(self.meta(app)["chapterKinds"], {ids[2]: "epilogue", ids[0]: "prologue"})
        text = "\n".join(screen(app))
        self.assertIn("PROLOGUE - Alpha", text)
        self.assertIn("CHAPTER 1 - Beta", text)
        keys(app, "p")                               # and off again
        self.assertEqual(self.meta(app)["chapterKinds"], {ids[2]: "epilogue"})
        self.assertIn("CHAPTER 1 - Alpha", "\n".join(screen(app)))

    def test_a_scene_note_is_stored_where_neos_outline_keeps_it(self):
        app, ids = self.book()
        keys(app, "alt+o")
        while app.outline_rows[app.outline_index].get("scene") != 1:
            keys(app, "k")
        keys(app, "n")
        self.assertEqual(app.prompt.label, "SCENE NOTE")
        type_text(app, "The storm arrives")
        keys(app, "enter")
        notes = self.meta(app)["sectionNotes"][ids[0]]
        self.assertEqual(len(notes), 1)
        self.assertEqual(notes[0]["text"], "The storm arrives")
        self.assertRegex(notes[0]["id"], r"^sec-[0-9a-z]+$")
        self.assertEqual(
            self.chapter_html(app, ids[0]),
            '<p>Alpha opens here.</p><p class="scene-break">***</p>'
            '<p data-sec-id="%s">Alpha second scene.</p>' % notes[0]["id"])
        self.assertIn("[The storm arrives] Alpha second scene.", "\n".join(screen(app, 100, 20)))
        # a note on the scene before it lands first, in page order
        keys(app, "k", "n")
        type_text(app, "Quiet opening")
        keys(app, "enter")
        notes = self.meta(app)["sectionNotes"][ids[0]]
        self.assertEqual([n["text"] for n in notes], ["Quiet opening", "The storm arrives"])
        # editing a note changes book.json only
        before = self.chapter_html(app, ids[0])
        keys(app, "n", "ctrl+u")
        type_text(app, "Quieter opening")
        keys(app, "enter")
        self.assertEqual(self.meta(app)["sectionNotes"][ids[0]][0]["text"], "Quieter opening")
        self.assertEqual(self.chapter_html(app, ids[0]), before)
        # and the paragraph still edits normally, keeping its id
        keys(app, "enter")
        type_text(app, "New first words. ")
        self.settle(app)
        self.assertIn('data-sec-id="%s">New first words. Alpha opens here.</p>' % notes[0]["id"],
                      self.chapter_html(app, ids[0]))

    def test_a_chapter_note(self):
        app, ids = self.book()
        keys(app, "alt+o", "n")
        self.assertEqual(app.prompt.label, "CHAPTER NOTE")
        type_text(app, "Everything ends")
        keys(app, "enter")
        self.assertEqual(self.meta(app)["chapterNotes"], {ids[2]: "Everything ends"})
        self.assertIn("NOTE: Everything ends", "\n".join(screen(app)))

    def test_notes_made_in_neo_are_shown_and_unwritten_ones_left_alone(self):
        html = ('<p class="ghost" data-sec-id="sec-1">Plan: they meet</p>'
                '<p class="scene-break" data-sec-brk="sec-1">***</p>'
                '<p data-sec-id="sec-2">They argued.</p>')
        self.make_library([("ch-1", html)], extra={"sectionNotes": {"ch-1": [
            {"id": "sec-1", "text": "Plan: they meet"}, {"id": "sec-2", "text": "The argument"}]}})
        app = self.make_app()
        self.open_made_book(app)
        text = "\n".join(screen(app))
        self.assertIn("[NOTE] Plan: they meet", text)
        self.assertIn("* * *", text)
        self.assertEqual(app.word_count(), 2)
        keys(app, "alt+o")
        text = "\n".join(screen(app))
        self.assertIn("a  [Plan: they meet]", text)
        self.assertIn("b  [The argument] They argued.", text)
        keys(app, "j", "n")
        self.assertIsNone(app.prompt)
        self.assertIn("EDIT IT IN NEO", screen(app, 100, 20)[-1])
        keys(app, "esc")
        # the ghost and its break cannot be typed away
        keys(app, "alt+t", "delete", "right", "backspace", "ctrl+k", "down", "backspace", "delete")
        keys(app, "alt+e")
        type_text(app, " Loudly.")
        self.settle(app)
        self.assertEqual(self.chapter_html(app), html.replace("argued.", "argued. Loudly."))


class DarlingTests(BookCase):
    KEYS = ["anchorPrefix", "anchorSuffix", "chapterId", "chapterLabel", "date", "html", "id", "text"]

    def darlings(self, app):
        with open(os.path.join(app.book.dir, "darlings.json"), "rb") as handle:
            return json.loads(handle.read().decode("utf-8"))

    def three(self):
        app = self.start_book()
        type_text(app, "First paragraph stays.\nA *beautiful* paragraph that must go.\nLast paragraph stays.")
        self.settle(app)
        return app

    def test_cutting_a_paragraph_keeps_it_in_darlings_in_neos_shape(self):
        app = self.three()
        whole = self.chapter_html(app)
        app.editor.place(1, 5)
        keys(app, "alt+c")
        self.assertEqual(list(app.editor.lines), ["First paragraph stays.", "Last paragraph stays."])
        self.assertEqual((app.editor.row, app.editor.column), (1, 0))
        self.assertEqual(self.chapter_html(app), "<p>First paragraph stays.</p><p>Last paragraph stays.</p>")
        (darling,) = self.darlings(app)
        self.assertEqual(sorted(darling), self.KEYS)
        self.assertRegex(darling["id"], r"^d-[0-9a-z]+$")
        self.assertEqual(darling["html"], "<p>A <i>beautiful</i> paragraph that must go.</p>")
        self.assertEqual(darling["text"], "A beautiful paragraph that must go.")
        self.assertEqual(darling["chapterId"], app.chapter_id)
        self.assertEqual(darling["chapterLabel"], "Chapter 1")
        self.assertEqual(darling["anchorPrefix"], "First paragraph stays.")
        self.assertEqual(darling["anchorSuffix"], "Last paragraph stays.")
        self.assertRegex(darling["date"], r"^2026-12-01T\d\d:\d\d:\d\d\.\d{3}Z$")
        self.assertIn("CUT TO DARLINGS: 6 WORDS", screen(app, 100, 20)[-1])
        self.assertEqual(self.meta(app)["wordCount"], 6)
        # ... and Restore puts it back exactly where it was
        keys(app, "alt+a")
        lines = screen(app, 100, 20)
        self.assertIn("DARLINGS: The Long Night", lines[0])
        self.assertIn("A beautiful paragraph that must go.", lines[2])
        self.assertIn("Chapter 1 6w", lines[2])
        keys(app, "enter")
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        self.assertEqual(self.chapter_html(app), whole)
        self.assertEqual(self.darlings(app), [])
        self.assertEqual((app.editor.row, app.editor.column), (1, 0))
        self.assertIn("ORIGINAL SPOT", screen(app, 100, 20)[-1])
        self.assertEqual(self.meta(app)["wordCount"], 12)

    def test_first_and_last_paragraphs_go_back_to_the_ends(self):
        app = self.three()
        whole = self.chapter_html(app)
        keys(app, "alt+t", "alt+c", "alt+e", "alt+c")
        self.assertEqual(list(app.editor.lines), ["A *beautiful* paragraph that must go."])
        darlings = self.darlings(app)
        self.assertEqual([d["text"] for d in darlings], ["Last paragraph stays.", "First paragraph stays."])  # newest first
        self.assertEqual((darlings[1]["anchorPrefix"], darlings[0]["anchorSuffix"]), ("", ""))
        keys(app, "alt+a", "enter", "alt+a", "enter")
        self.assertEqual(self.chapter_html(app), whole)
        self.assertEqual(self.darlings(app), [])

    def test_marked_paragraphs_are_cut_together(self):
        app = self.start_book()
        type_text(app, "Keep.")
        keys(app, "enter", "enter")
        type_text(app, "Scene two, first.\nScene two, second.\nKeep too.")
        self.settle(app)
        whole = self.chapter_html(app)
        app.editor.place(1, 0)
        keys(app, "alt+m", "down", "down")
        frame = app.render(66, 20)
        reversed_rows = [i for i, row in enumerate(frame.rows[:-1]) if any(s == app_module.REVERSE for _t, s in row)]
        self.assertEqual(reversed_rows, [2, 3, 4])
        keys(app, "alt+c")
        self.assertEqual(list(app.editor.lines), ["Keep.", "Keep too."])
        (darling,) = self.darlings(app)
        self.assertEqual(darling["html"], '<p class="scene-break">***</p><p>Scene two, first.</p><p>Scene two, second.</p>')
        self.assertEqual(darling["text"], "Scene two, first.\n\nScene two, second.")
        keys(app, "alt+a", "enter")
        self.assertEqual(self.chapter_html(app), whole)

    def test_the_mark_is_dropped_by_escape_and_by_an_edit(self):
        app = self.three()
        keys(app, "alt+t", "alt+m", "down", "esc")
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        keys(app, "alt+c")
        self.assertEqual(len(app.editor.lines), 2)       # only the paragraph under the cursor
        keys(app, "alt+t", "alt+m", "down")
        type_text(app, "x")
        keys(app, "alt+c")
        self.assertEqual(len(app.editor.lines), 1)
        self.assertEqual(len(self.darlings(app)), 2)

    def test_untouched_bytes_travel_with_the_darling_and_come_back(self):
        html = ('<p>Keep.</p>\n<p style="text-align: center;">Odd &amp; <em>kept</em> ' + FLAG + '</p>\n<p>Tail.</p>\n')
        self.make_library([("ch-1", html)])
        app = self.make_app()
        self.open_made_book(app)
        app.editor.place(1, 3)
        keys(app, "alt+c")
        (darling,) = self.darlings(app)
        self.assertEqual(darling["html"], '<p style="text-align: center;">Odd &amp; <em>kept</em> ' + FLAG + '</p>')
        self.assertEqual(darling["text"], "Odd & kept")
        self.assertEqual(self.chapter_html(app), "<p>Keep.</p>\n<p>Tail.</p>\n")
        keys(app, "alt+a", "enter")
        self.assertEqual(self.chapter_html(app),
                         '<p>Keep.</p>\n<p style="text-align: center;">Odd &amp; <em>kept</em> ' + FLAG + '</p><p>Tail.</p>\n')

    def test_a_darling_cut_in_neo_mid_sentence_goes_back_mid_sentence(self):
        self.make_library([("ch-1", "<p>One.</p><p>Start of it, and the end.</p>"), ("ch-2", "<p>Other.</p>")])
        book = self.lib_path("book-made-elsewhere-abc123-xyz12")
        theirs = [
            {"id": "d-neo1", "html": "<i>right in the middle</i> ", "text": "right in the middle ",
             "chapterId": "ch-1", "chapterLabel": "Chapter 1", "anchorPrefix": "One.Start of it, ",
             "anchorSuffix": "and the end.", "date": "2026-11-20T10:00:00.000Z", "futureKey": 7},
            {"id": "d-neo2", "html": None, "text": "Text only.\n\nTwo paragraphs of it.",
             "chapterId": "ch-gone", "chapterLabel": "deleted Chapter 9", "date": "2026-11-21T10:00:00.000Z"},
            "not an entry at all",
            {"id": "d-neo3", "html": "<p>Its spot is gone.</p>", "text": "Its spot is gone.", "chapterId": "ch-1",
             "chapterLabel": "Chapter 1", "anchorPrefix": "words that are not there", "anchorSuffix": "nor these",
             "date": "2026-11-22T10:00:00.000Z"},
        ]
        with open(os.path.join(book, "darlings.json"), "wb") as handle:
            handle.write(json.dumps(theirs, indent=2).encode("utf-8"))
        app = self.make_app()
        self.open_made_book(app)
        keys(app, "alt+.", "alt+a")
        self.assertEqual(len(app.darling_rows), 3)
        keys(app, "enter")
        self.assertEqual(app.chapter_id, "ch-1")
        self.assertEqual(self.chapter_html(app),
                         "<p>One.</p><p>Start of it, <i>right in the middle</i> and the end.</p>")
        self.assertEqual(self.darlings(app), theirs[1:])
        keys(app, "alt+a", "enter")                   # its chapter is gone: the end of the last one
        self.assertEqual(app.chapter_id, "ch-2")
        self.assertEqual(self.chapter_html(app), "<p>Other.</p><p>Text only.</p><p>Two paragraphs of it.</p>")
        self.assertIn("ORIGINAL SPOT IS GONE", screen(app, 100, 20)[-1])
        keys(app, "alt+a", "enter")                   # its place is gone: the end of its chapter
        self.assertEqual(app.chapter_id, "ch-1")
        self.assertTrue(self.chapter_html(app).endswith("and the end.</p><p>Its spot is gone.</p>"))
        self.assertEqual(self.darlings(app), ["not an entry at all"])

    def test_if_darlings_cannot_be_written_the_passage_stays(self):
        app = self.three()
        whole = self.chapter_html(app)
        app.editor.place(1, 0)
        with mock.patch("writerdeck.storage.os.replace", side_effect=OSError(28, "No space left on device")):
            keys(app, "alt+c")
        self.assertEqual(len(app.editor.lines), 3)
        self.assertIn("STAYS WHERE IT WAS", screen(app, 120, 20)[-1])
        self.assertEqual(self.chapter_html(app), whole)
        self.assertEqual(self.darlings(app), [])

    def test_nothing_to_cut_and_nothing_to_list(self):
        app = self.start_book()
        keys(app, "alt+c")
        self.assertIn("NOTHING HERE TO CUT", screen(app)[-1])
        keys(app, "alt+a")
        self.assertIn("NO DARLINGS", "\n".join(screen(app, 100, 20)))
        keys(app, "enter", "esc")
        self.assertEqual(app.mode, app_module.MODE_EDIT)

    def test_blocks_kept_as_they_are_cannot_be_cut(self):
        html = '<p class="ghost" data-sec-id="sec-1">Plan</p><p>Words.</p>'
        self.make_library([("ch-1", html)])
        app = self.make_app()
        self.open_made_book(app)
        keys(app, "alt+t", "alt+c")
        self.assertIn("KEPT AS IT IS", screen(app, 100, 20)[-1])
        self.assertEqual(self.chapter_html(app), html)
        self.assertFalse(os.path.exists(os.path.join(app.book.dir, "darlings.json")))


class SprintTests(BookCase):
    def test_a_timed_sprint_counts_words_and_ends_on_time(self):
        app = self.start_book()
        type_text(app, "before the sprint")
        keys(app, "alt+s")
        self.assertEqual((app.prompt.label, app.prompt.text), ("SPRINT MINUTES", "15"))
        keys(app, "ctrl+u", "2", "enter")
        self.clock.advance(5)
        app.tick()
        self.assertIn("TAPE 1:55 +0", screen(app)[-1])
        type_text(app, " and three more")
        self.assertIn("TAPE 1:55 +3", screen(app)[-1])
        self.assertIn("TAPE 1:55 +3", screen(app, 40, 12)[-1])
        keys(app, "alt+n")                           # the sprint is the book's, not the chapter's
        type_text(app, "next chapter words")
        self.clock.advance(60)
        app.tick()
        self.assertIn("TAPE 0:55 +6", screen(app)[-1])
        keys(app, "ctrl+w", "ctrl+w", "ctrl+w")
        self.assertIn("TAPE 0:55 +3", screen(app)[-1])
        self.clock.advance(56)
        app.tick()
        self.assertIsNone(app.sprint)
        self.assertIn("SPRINT OVER - 3 WORDS IN 2 MIN", screen(app)[-1])
        keys(app, "x")
        self.assertNotIn("SPRINT", screen(app, 100, 20)[-1])

    def test_a_sprint_can_be_stopped_and_bad_minutes_are_refused(self):
        app = self.start_book()
        keys(app, "alt+s", "ctrl+u", "x", "enter")
        self.assertIsNotNone(app.prompt)
        keys(app, "ctrl+u", "0", "enter")
        self.assertIsNotNone(app.prompt)
        self.assertIsNone(app.sprint)
        keys(app, "ctrl+u")
        type_text(app, "10")
        keys(app, "enter")
        type_text(app, "one two")
        self.clock.advance(200)
        app.tick()
        keys(app, "esc", "s")
        self.assertIsNone(app.sprint)
        self.assertIn("SPRINT STOPPED - 2 WORDS IN 3 MIN", screen(app)[-1])

    def test_leaving_the_book_ends_the_sprint_quietly(self):
        app = self.start_book()
        keys(app, "alt+s", "enter")
        self.assertIsNotNone(app.sprint)
        keys(app, "alt+d", "enter")
        self.assertIsNone(app.book)
        self.assertIsNone(app.sprint)
        self.clock.advance(5)
        app.tick()
        self.assertIn("untitled", screen(app)[-1])


class RoundTripTests(BookCase):
    EXOTIC = (
        ("ch-a", '<p>One <em>two</em> three.</p>\n<p class="scene-break">***</p>\n'
                 '<p style="text-align: center;">Centered &amp; kept</p>\n<div class="x">a block</div>\n'
                 '<p>Flag ' + FLAG + ' and <u>under</u>.</p>\n'),
        ("ch-b", ""),
        ("ch-c", '<p class="poetry"><i>Verse</i></p><p class="flush">Flush</p><p><br></p>'
                 '<p class="ghost" data-sec-id="sec-1">Later</p><h2>Odd heading</h2>'),
        ("ch-d", "<p>broken <b>markup</p>"),
    )

    def test_opening_reading_and_closing_a_book_rewrites_no_chapter(self):
        self.make_library(self.EXOTIC, extra={"wordCount": 16, "futureKey": {"kept": True}})
        before = self.snapshot_tree(self.lib_path())
        app = self.make_app()
        self.open_made_book(app)
        for _ in range(4):
            for name in ("alt+e", "alt+t", "down", "right", "alt+o", "j", "esc", "esc", "esc", "enter", "alt+."):
                keys(app, name)
            self.settle(app)
        keys(app, "alt+,", "alt+,", "alt+,", "alt+l", "esc", "alt+d", "esc", "ctrl+s", "alt+h", "esc")
        self.settle(app, 400)
        keys(app, "alt+q")
        self.assertEqual(app.exit_request, "shell")
        after = self.snapshot_tree(self.lib_path())
        for name, (data, mtime) in before.items():
            if os.sep + "chapters" + os.sep in name:
                self.assertEqual(after[name], (data, mtime), name)
        self.assertEqual(sorted(after), sorted(before))        # no new files in the library
        book_json = [n for n in before if n.endswith("book.json")][0]
        self.assertEqual(after[book_json], before[book_json])  # nothing changed, so nothing written
        self.assertEqual(after["library.json"], before["library.json"])

    def test_typing_in_one_chapter_touches_only_that_file_and_only_that_paragraph(self):
        self.make_library(self.EXOTIC, extra={"futureKey": {"kept": True}})
        before = self.snapshot_tree(self.lib_path())
        app = self.make_app()
        self.open_made_book(app)
        keys(app, "alt+e")
        type_text(app, "x")                          # after the last paragraph's text
        keys(app, "backspace", "alt+t", "alt+f")
        type_text(app, ",")
        self.settle(app)
        keys(app, "alt+q")
        after = self.snapshot_tree(self.lib_path())
        changed = sorted(n for n in before if after[n][0] != before[n][0])
        self.assertEqual(len(changed), 2, changed)
        self.assertTrue(changed[0].endswith("book.json"))
        self.assertTrue(changed[1].endswith("ch-a.html"))
        self.assertEqual(after[changed[1]][0].decode("utf-8"),
                         self.EXOTIC[0][1].replace("<p>One <em>two</em> three.</p>", "<p>One, <i>two</i> three.</p>"))
        with open(self.lib_path("book-made-elsewhere-abc123-xyz12", "book.json"), "rb") as handle:
            meta = json.loads(handle.read().decode("utf-8"))
        self.assertEqual(meta["futureKey"], {"kept": True})
        self.assertEqual(meta["wordCount"], 16)

    def test_a_chapter_the_deck_cannot_carry_opens_read_only(self):
        html = "<p>Private  use.</p><p>More.</p>"
        self.make_library([("ch-1", html), ("ch-2", "<p>Fine.</p>")])
        app = self.make_app()
        self.open_made_book(app)
        self.assertIn("READ ONLY", screen(app)[0])
        for name in ("x", "enter", "backspace", "delete", "ctrl+k", "ctrl+w", "tab", "alt+y", "ctrl+z"):
            keys(app, name)
        self.assertIn("READ ONLY", screen(app, 100, 20)[-1])
        self.settle(app)
        keys(app, "ctrl+s", "alt+.")
        self.assertEqual(app.chapter_id, "ch-2")
        type_text(app, "x")
        self.settle(app)
        keys(app, "alt+q")
        with open(self.lib_path("book-made-elsewhere-abc123-xyz12", "chapters", "ch-1.html"), "rb") as handle:
            self.assertEqual(handle.read().decode("utf-8"), html)

    def test_marks_from_neo_cannot_be_deleted_by_accident(self):
        html = "<p>Flag " + FLAG + " here and <u>this</u> too.</p>"
        self.make_library([("ch-1", html)])
        app = self.make_app()
        self.open_made_book(app)
        app.editor.place(0, 6)
        keys(app, "backspace")
        self.assertIn("NOTE FROM NEO", screen(app, 100, 20)[-1])
        app.editor.place(0, 5)
        keys(app, "delete", "alt+e", "alt+t", "ctrl+k")
        self.assertEqual(len(app.editor.line), len(neohtml.parse_chapter(html, app.book.sigils).lines[0]))
        keys(app, "alt+e")
        type_text(app, " Yes.")
        self.settle(app)
        self.assertEqual(self.chapter_html(app), html.replace("too.", "too. Yes."))


class RecoveryTests(BookCase):
    def test_power_cut_between_autosaves_recovers_to_the_last_autosave(self):
        first = self.start_book()
        type_text(first, "The first sentence was saved. ")
        keys(first, "alt+b", "alt+b")
        self.settle(first)
        self.assertEqual(first.save_state, "SAVED")
        saved_cursor = (first.editor.row, first.editor.column)
        book_id, chapter_id = first.book.id, first.chapter_id
        keys(first, "alt+e")
        type_text(first, "This one never reached the card")
        first.tick()
        self.assertEqual(first.save_state, "EDITED")
        del first                                    # power is cut here

        second = self.make_app()
        self.assertTrue(second.recovered)
        self.assertEqual((second.book.id, second.chapter_id), (book_id, chapter_id))
        self.assertEqual(second.editor.text, "The first sentence was saved. ")
        self.assertEqual((second.editor.row, second.editor.column), saved_cursor)
        self.assertIn("POWER WAS LOST", screen(second, 100, 20)[-1])
        keys(second, "alt+e")
        type_text(second, "And on.")
        self.settle(second)
        self.assertEqual(self.chapter_html(second), "<p>The first sentence was saved. And on.</p>")
        self.assertEqual(self.meta(second)["wordCount"], 7)
        keys(second, "alt+q")

        third = self.make_app()
        self.assertFalse(third.recovered)
        self.assertEqual(third.editor.text, "The first sentence was saved. And on.")
        self.assertIn("CHAPTER 1", screen(third)[0])

    def test_power_cut_in_the_middle_of_a_chapter_save(self):
        first = self.start_book()
        type_text(first, "Whole and saved.")
        self.settle(first)
        path = first.book.chapter_path(first.chapter_id)
        from writerdeck import storage
        with open(storage.temp_path(path), "wb") as handle:
            handle.write(b"<p>Whole and saved. Half-")
        with open(os.path.join(first.book.dir, ".book.json.wdtmp"), "wb") as handle:
            handle.write(b'{"id": "trunc')
        del first
        second = self.make_app()
        self.assertTrue(second.recovered)
        self.assertEqual(second.editor.text, "Whole and saved.")
        self.assertFalse(os.path.exists(storage.temp_path(path)))
        self.assertFalse(os.path.exists(os.path.join(second.book.dir, ".book.json.wdtmp")))
        self.assertEqual(self.chapter_html(second), "<p>Whole and saved.</p>")

    def test_power_cut_right_after_a_chapter_split(self):
        first = self.start_book()
        type_text(first, "Head.")
        keys(first, "enter", "enter", "enter")
        type_text(first, "Lost tail")
        del first
        second = self.make_app()
        self.assertEqual(len(second.book.order), 2)
        self.assertEqual(second.chapter_id, second.book.order[1])
        self.assertEqual(second.editor.text, "")
        self.assertEqual(self.chapter_html(second, second.book.order[0]), "<p>Head.</p>")

    def test_boot_text_names_the_book(self):
        first = self.start_book("The Long Night")
        type_text(first, "words")
        keys(first, "alt+q")
        with open(os.path.join(self.root, ".writerdeck", "config.json"), "w") as handle:
            handle.write('{"effects": true, "start_in_menu": false}')
        second = self.make_app(effects=True)
        self.clock.advance(10)
        self.assertIn("> The Long Night: Chapter 1", "\n".join(screen(second)))

    def test_emergency_save_writes_the_chapter(self):
        app = self.start_book()
        type_text(app, "about to *crash*")
        self.assertEqual(app.emergency_save(), app.book.chapter_path(app.chapter_id))
        self.assertEqual(self.chapter_html(app), "<p>about to <i>crash</i></p>")

    def test_a_missing_book_falls_back_to_the_documents(self):
        first = self.start_book()
        type_text(first, "words")
        keys(first, "alt+q")
        __import__("shutil").rmtree(first.book.dir)
        second = self.make_app()
        self.assertIsNone(second.book)
        self.assertEqual(second.doc_id, "untitled.md")
        keys(second, "alt+l")
        self.assertIn("CANNOT BE READ", "\n".join(screen(second)))


CHILD = textwrap.dedent("""
    import os, sys
    sys.path.insert(0, sys.argv[1])
    from writerdeck.app import App
    app = App(sys.argv[2], strict=True)
    app.start()
    app.config["start_in_menu"] = False   # these keys are for the page
    for name in ["alt+l", "n"] + list("Killed") + ["enter", "enter"]:
        app.key(name)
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
    os._exit(9)
""")


class KilledProcessTests(BookCase):
    def test_a_process_killed_between_autosaves_in_a_book_is_recovered(self):
        done = subprocess.run(
            [sys.executable, "-c", CHILD, REPO, self.root],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
        )
        self.assertEqual(done.returncode, 9, done.stderr.decode("utf-8", "replace"))
        self.assertEqual(done.stdout, b"EDITED")
        survivor = self.make_app(effects=True)
        self.assertTrue(survivor.recovered)
        self.assertIsNotNone(survivor.book)
        self.assertEqual(survivor.book.title, "Killed")
        self.assertEqual(survivor.editor.text, "Saved before the cut. ")
        self.assertEqual(self.chapter_html(survivor), "<p>Saved before the cut. </p>")


class OtherDeviceTests(BookCase):
    def test_a_library_edited_elsewhere_between_sessions_is_taken_as_it_is(self):
        first = self.start_book("Shared Book")
        type_text(first, "Written on the deck.\nSecond paragraph.")
        keys(first, "alt+n")
        type_text(first, "Deck chapter two.")
        keys(first, "alt+q")
        book_dir, ids = first.book.dir, list(first.book.order)

        # On the laptop, in NEO: chapter 1 gains a paragraph and loses one,
        # a chapter is added, the title changes and NEO adds keys of its own.
        with open(os.path.join(book_dir, "chapters", ids[0] + ".html"), "wb") as handle:
            handle.write("<p>Written on the deck, <i>revised</i> on the laptop.</p>".encode("utf-8"))
        with open(os.path.join(book_dir, "chapters", "ch-laptop-0001.html"), "wb") as handle:
            handle.write(b"<p>Laptop chapter.</p>")
        with open(os.path.join(book_dir, "book.json"), "rb") as handle:
            meta = json.loads(handle.read().decode("utf-8"))
        meta["chapterOrder"] = [ids[0], "ch-laptop-0001", ids[1]]
        meta["title"] = "Shared Book, Retitled"
        meta["chapterTitles"] = {"ch-laptop-0001": "Laptop"}
        meta["lastPosition"] = {"chapterId": "ch-laptop-0001", "pIdx": 0, "off": 3, "scroll": 0, "at": 1796200000000, "tab": "manuscript"}
        meta["wordCount"] = 13
        meta["features2"] = {"future": True}
        with open(os.path.join(book_dir, "book.json"), "wb") as handle:
            handle.write(json.dumps(meta, indent=2).encode("utf-8"))

        second = self.make_app()
        self.assertFalse(second.recovered)
        self.assertEqual(second.book.title, "Shared Book, Retitled")
        self.assertEqual(second.chapter_id, ids[1])
        self.assertIn("CHAPTER 3", screen(second)[0])        # renumbered by the new chapter
        self.assertEqual(second.editor.text, "Deck chapter two.")
        keys(second, "alt+,")
        self.assertEqual(second.editor.text, "Laptop chapter.")
        self.assertIn("CHAPTER 2 - LAPTOP", screen(second)[0])
        keys(second, "alt+,")
        self.assertEqual(second.editor.text, "Written on the deck, *revised* on the laptop.")
        # the cursor the deck remembered pointed past the end of what is there now
        self.assertEqual((second.editor.row, second.editor.column), (0, 17))
        type_text(second, "!")
        self.settle(second)
        keys(second, "alt+q")
        with open(os.path.join(book_dir, "book.json"), "rb") as handle:
            after = json.loads(handle.read().decode("utf-8"))
        self.assertEqual(after["features2"], {"future": True})
        self.assertEqual(after["lastPosition"], meta["lastPosition"])
        self.assertEqual(after["chapterOrder"], meta["chapterOrder"])
        self.assertEqual(after["title"], "Shared Book, Retitled")
        with open(os.path.join(book_dir, "chapters", "ch-laptop-0001.html"), "rb") as handle:
            self.assertEqual(handle.read(), b"<p>Laptop chapter.</p>")

    def test_the_chapter_the_deck_was_in_is_gone(self):
        first = self.start_book()
        type_text(first, "One.")
        keys(first, "alt+n")
        type_text(first, "Two.")
        keys(first, "alt+q")
        book_dir, ids = first.book.dir, list(first.book.order)
        with open(os.path.join(book_dir, "book.json"), "rb") as handle:
            meta = json.loads(handle.read().decode("utf-8"))
        meta["chapterOrder"] = [ids[0]]
        with open(os.path.join(book_dir, "book.json"), "wb") as handle:
            handle.write(json.dumps(meta, indent=2).encode("utf-8"))
        os.remove(os.path.join(book_dir, "chapters", ids[1] + ".html"))
        second = self.make_app()
        self.assertEqual(second.chapter_id, ids[0])
        self.assertEqual(second.editor.text, "One.")

    def test_a_chapter_changed_under_the_running_deck_is_kept_beside_ours(self):
        app = self.start_book()
        type_text(app, "Shared line.")
        self.settle(app)
        path = app.book.chapter_path(app.chapter_id)
        with open(path, "wb") as handle:
            handle.write(b"<p>Shared line.</p><p>From the laptop.</p>")
        keys(app, "enter")
        type_text(app, "From the deck.")
        self.settle(app)
        self.assertEqual(len(app.book.order), 2)
        self.assertEqual(self.chapter_html(app), "<p>Shared line.</p><p>From the deck.</p>")
        self.assertEqual(self.chapter_html(app, app.book.order[1]),
                         "<p>Shared line.</p><p>From the laptop.</p>")
        self.assertIn("ANOTHER DEVICE", screen(app, 120, 20)[-1])
        self.assertIn("from other device", self.meta(app)["chapterTitles"][app.book.order[1]])


class FrameTests(BookCase):
    def test_frames_exactly_fill_the_terminal_in_every_book_mode(self):
        app = self.start_book("A Book With A Long Title To Squeeze Into The Header")
        type_text(app, "A *long* paragraph " + "word " * 200)
        keys(app, "enter", "enter")
        type_text(app, "Second scene with “quotes”—and more.")
        keys(app, "alt+y", "alt+n")
        type_text(app, "Chapter two.")
        keys(app, "alt+r")
        type_text(app, "A Chapter Title That Is Rather Long For A Small Screen")
        keys(app, "enter", "alt+l", "s")
        type_text(app, "Another Shelf")
        keys(app, "enter", "esc")
        openers = (
            (), ("esc",), ("alt+l",), ("alt+l", "n"), ("alt+l", "r"), ("alt+l", "g"),
            ("alt+l", "s"), ("alt+l", "up", "r"), ("alt+o",), ("alt+o", "r"), ("alt+o", "n"),
            ("alt+o", "k", "n"), ("alt+o", "u"), ("alt+r",), ("alt+w",), ("alt+h",),
            ("alt+k",), ("alt+g",), ("alt+d",), ("esc", "esc", "p"), ("esc", "esc"), ("alt+,",), ("alt+.",),
            ("alt+y",), ("ctrl+s",), ("alt+m",), ("alt+m", "up"), ("alt+a",), ("alt+s",),
            ("alt+s", "enter"), ("alt+c",), ("alt+a",), ("alt+a", "enter"),
        )
        for opener in openers:
            keys(app, *opener)
            for cols, rows in SIZES + ((53, 15),):
                frame = app.render(cols, rows)
                self.assertEqual(len(frame.rows), rows, opener)
                for line in frame.lines():
                    self.assertEqual(len(line), cols, (opener, cols, rows, line))
                    self.assertTrue(line.isprintable(), (opener, line))
                if frame.cursor is not None:
                    self.assertTrue(0 <= frame.cursor[0] < rows, opener)
                    self.assertTrue(0 <= frame.cursor[1] < cols, opener)
            to_page(app)
            self.assertEqual(app.mode, app_module.MODE_EDIT, opener)
            self.assertIsNone(app.prompt)
            self.assertIsNone(app.confirm)
            self.assertIsNotNone(app.book, opener)

    def test_exotic_markup_and_tiny_terminals_do_not_fault(self):
        self.make_library(RoundTripTests.EXOTIC)
        app = self.make_app()
        self.open_made_book(app)
        for _ in range(4):
            for cols, rows in ((1, 1), (5, 2), (19, 3), (20, 4), (25, 5), (40, 12), (300, 90)):
                frame = app.render(cols, rows)
                self.assertEqual(len(frame.rows), rows)
                for line in frame.lines():
                    self.assertEqual(len(line), cols)
            keys(app, "alt+e", "alt+o")
            self.assertEqual(len(app.render(40, 12).rows), 12)
            keys(app, "esc", "alt+.")

    def test_prose_is_indented_on_the_screen_and_nowhere_else(self):
        app = self.start_book()
        words = "word " * 30
        type_text(app, words.strip())
        keys(app, "enter")
        type_text(app, "Second.")
        lines = screen(app)
        self.assertTrue(lines[1].startswith("    word"))     # first row of a paragraph: set in
        self.assertTrue(lines[2].startswith("  word"))       # the rows after it: not
        self.assertTrue(all(len(line) == 66 for line in lines))
        self.assertTrue(lines[1].rstrip().endswith("word") and len(lines[1].rstrip()) <= 64)
        self.assertTrue(lines[4].startswith("    Second."))
        self.assertEqual(app.render(66, 20).cursor, (4, 4 + len("Second.")))
        self.assertEqual(app.editor.text, words.strip() + chr(10) + "Second.")   # the text has no indent in it
        keys(app, "up", "up", "up")                          # up the wrapped rows, column kept
        self.assertEqual(app.render(66, 20).cursor, (1, 11))
        keys(app, "alt+y")                                   # poetry is not prose
        self.assertFalse(screen(app)[1].startswith("    "))
        keys(app, "alt+y")
        app.config["paragraph_indent"] = 0
        self.settle(app)
        app._reload_chapter()                                # (the setting is read as a chapter opens)
        self.assertTrue(screen(app)[1].startswith("  word"))

    def test_the_cursor_follows_the_text_and_the_view_scrolls(self):
        app = self.start_book()
        for number in range(40):
            type_text(app, "paragraph %d" % number)
            app.editor.newline()
        frame = app.render(66, 20)
        self.assertEqual(frame.cursor[0], 12)                # held off the bottom of the page
        self.assertIn("paragraph 39", frame.lines()[11])
        self.assertIn("CHAPTER 1", frame.lines()[0])
        keys(app, "alt+t")
        frame = app.render(66, 20)
        self.assertEqual(frame.cursor, (1, 4))               # margin, and the paragraph's indent
        self.assertTrue(frame.lines()[1].startswith("    paragraph 0"))
        keys(app, "alt+e")
        keys(app, "backspace")
        type_text(app, "x")
        app.editor.replace_lines(40, 1, ["***"], (40, 1))
        frame = app.render(66, 20)
        self.assertIn("* * *", frame.lines()[frame.cursor[0]])
        self.assertEqual(frame.lines()[frame.cursor[0]][frame.cursor[1] - 2:frame.cursor[1] + 1], "* *")

    def test_book_mode_through_the_curses_loop_with_a_fake_curses(self):
        """``tui.py`` was not changed for book mode. This drives its real loop
        with the stand-in curses from ``test_tui`` (which rejects any write
        outside the window): rows made of several styled pieces are drawn in
        bounds, and ESC-prefixed chords reach the book commands. It says
        nothing about what a real console shows."""
        from writerdeck import tui
        from writerdeck.tests.test_tui import FakeCurses
        for rows, cols in ((20, 66), (12, 40), (30, 100)):
            root = os.path.join(self.root, "loop-%d" % cols)
            app = self.make_app(root=root)
            app.strict = False
            script = (
                ["\x1b", "l", None, None, "n"] + list("Loop Book") + ["\r", "\r", None]
                + list('A *styled* line--with "quotes"...') + ["\r", "\r", None]
                + list("Second scene.") + ["\x1b", "y", None, "\x1b", "m", None]
                + ["\x1b", "n", None] + list("Chapter two.") + [None] * 12
                + ["\x1b", ",", None, "\x1b", ".", None, "\x1b", "o", None, "\x1b", None, None]
                + ["\x1b", "a", None, "\x1b", None, None, "\x1b", "s", "\r", None, None]
                + ["\x1b", None, None, "\x1b", None, None, "\r", None, "\x1b", "q"]
            )
            curses = FakeCurses(self.clock, script, rows, cols)
            tui.run(app, curses)
            self.assertEqual(app.exit_request, "shell")
            self.assertEqual(app.faults, 0)
            screens = curses.window.screens
            self.assertTrue(all(len(s) == rows and all(len(line) == cols for line in s) for s in screens))
            self.assertTrue(any("BOOKSHELF" in s[0] for s in screens))
            self.assertTrue(any("OUTLINE: Loop Book" in s[0] for s in screens))
            self.assertTrue(any("DARLINGS: Loop Book" in s[0] for s in screens))
            self.assertTrue(any("CHAPTER 2" in s[0] for s in screens))
            self.assertTrue(any("SPRINT" in s[-1] for s in screens))
            self.assertTrue(any("* * *" in line for s in screens for line in s))
            book_dir = app.book.dir
            first, second = app.book.order
            with open(os.path.join(book_dir, "chapters", first + ".html"), "rb") as handle:
                self.assertEqual(
                    handle.read().decode("utf-8"),
                    "<p>A <i>styled</i> line\u2014with \u201cquotes\u201d\u2026</p>"
                    '<p class="scene-break">***</p><p class="poetry"><i>Second scene.</i></p>')
            with open(os.path.join(book_dir, "chapters", second + ".html"), "rb") as handle:
                self.assertEqual(handle.read(), b"<p>Chapter two.</p>")

    def test_typed_out_titles_never_gate_input_in_book_mode(self):
        app = self.start_book()
        app.config["effects"] = True
        keys(app, "alt+l")
        self.assertEqual(screen(app)[0].strip(), "> B")
        keys(app, "esc", "alt+o")
        self.assertEqual(screen(app)[0].strip(), "> O")
        keys(app, "enter")                           # before the title finished appearing
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        type_text(app, "typed at once")
        self.assertEqual(app.editor.text, "typed at once")


if __name__ == "__main__":
    unittest.main()
