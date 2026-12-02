"""Find, and cut, copy and paste, on the page."""

import unittest

from writerdeck import app as app_module
from writerdeck.tests.helpers import TempDirCase, keys, to_page, type_text


def page(app, *paragraphs):
    for index, text in enumerate(paragraphs):
        if index:
            keys(app, "enter")
        type_text(app, text)
    keys(app, "alt+t")
    return app


def at(app):
    return (app.editor.row, app.editor.column)


class FindTests(TempDirCase):
    def find(self, app, text):
        keys(app, "alt+/")
        type_text(app, text)
        keys(app, "enter")

    def test_find_goes_to_the_next_one_either_case_and_comes_round(self):
        app = page(self.make_app(), "The tape runs.", "A second TAPE, and more tape.")
        self.find(app, "tape")
        self.assertEqual(at(app), (0, 4))
        self.assertIn("FOUND 1 OF 3", app.message.text)
        keys(app, "ctrl+g")
        self.assertEqual(at(app), (1, 9))
        keys(app, "ctrl+g", "ctrl+g")
        self.assertEqual(at(app), (0, 4))
        self.assertIn("BACK AT THE TOP", app.message.text)
        keys(app, "ctrl+r")
        self.assertEqual(at(app), (1, 24))
        self.assertIn("FOUND 3 OF 3", app.message.text)
        self.assertEqual(app.editor.lines, ["The tape runs.", "A second TAPE, and more tape."])

    def test_the_found_text_is_lit_until_the_next_key(self):
        app = page(self.make_app(), "The tape runs.")
        self.find(app, "tape")
        row = app.render(66, 20).rows[0]
        self.assertIn(("tape", "reverse"), row)
        self.assertEqual(sum(len(text) for text, _ in row), 66)
        keys(app, "right")
        self.assertEqual(len(app.render(66, 20).rows[0]), 1)

    def test_what_is_not_there_says_so_and_the_cursor_stays(self):
        app = page(self.make_app(), "The tape runs.")
        self.find(app, "reel")
        self.assertEqual(app.message.text, "NOT FOUND: reel")
        self.assertEqual(at(app), (0, 0))

    def test_find_again_with_nothing_looked_for_asks(self):
        app = page(self.make_app(), "The tape runs.")
        keys(app, "ctrl+g")
        self.assertEqual(app.prompt.label, "FIND")

    def test_find_is_on_the_page_menu(self):
        app = page(self.make_app(), "The tape runs.")
        keys(app, "esc", "f")
        self.assertEqual(app.prompt.label, "FIND")
        type_text(app, "runs")
        keys(app, "enter")
        self.assertEqual(app.mode, app_module.MODE_EDIT)
        self.assertEqual(at(app), (0, 9))


class CutCopyPasteTests(TempDirCase):
    def test_marked_text_is_lit_cut_and_pasted_elsewhere(self):
        app = page(self.make_app(), "one two three", "four")
        keys(app, "alt+f", "alt+m", "alt+f")
        row = app.render(66, 20).rows[0]
        self.assertIn((" two", "reverse"), row)
        self.assertEqual(sum(len(text) for text, _ in row), 66)
        keys(app, "alt+c")
        self.assertEqual(app.editor.lines, ["one three", "four"])
        self.assertIn("CUT 1 WORDS", app.message.text)
        keys(app, "alt+e", "alt+p")
        self.assertEqual(app.editor.lines, ["one three", "four two"])
        keys(app, "ctrl+z", "ctrl+z")
        self.assertEqual(app.editor.lines, ["one two three", "four"])

    def test_a_selection_can_run_over_paragraphs_and_backwards(self):
        app = page(self.make_app(), "one two", "three four")
        keys(app, "alt+e", "alt+b", "alt+m", "alt+t", "alt+f")
        rows = app.render(66, 20).rows
        self.assertIn((" two", "reverse"), rows[0])
        self.assertIn(("three ", "reverse"), rows[1])
        keys(app, "alt+w")
        self.assertEqual(app.clip.split("\n"), [" two", "three "])
        self.assertEqual(app.editor.lines, ["one two", "three four"])
        self.assertIsNone(app.sel)

    def test_with_no_mark_the_paragraph_is_taken_and_pastes_as_one(self):
        app = page(self.make_app(), "first", "second", "third")
        keys(app, "alt+c")
        self.assertEqual(app.editor.lines, ["second", "third"])
        keys(app, "down", "end", "alt+p")
        self.assertEqual(app.editor.lines, ["second", "first", "third"])
        self.settle(app, 5)
        self.assertEqual(self.read("untitled.md").split(), ["second", "first", "third"])

    def test_the_mark_goes_with_an_edit_or_esc(self):
        app = page(self.make_app(), "one two")
        keys(app, "alt+m", "alt+f")
        type_text(app, "x")
        self.assertIsNone(app._selection())
        self.assertEqual(len(app.render(66, 20).rows[0]), 1)
        keys(app, "alt+m", "esc")
        self.assertIsNone(app.sel)
        self.assertEqual(app.mode, app_module.MODE_EDIT)

    def test_what_was_copied_can_be_pasted_into_another_document(self):
        app = page(self.make_app(), "one two")
        keys(app, "alt+m", "alt+f", "alt+w")
        self.assertEqual(app.clip, "one")
        keys(app, "alt+n")
        type_text(app, "other")
        keys(app, "enter")
        to_page(app)
        self.assertNotEqual(app.doc_id, "untitled.md")
        keys(app, "alt+p")
        self.assertEqual(app.editor.lines, ["one"])

    def test_nothing_to_paste_and_nothing_to_cut_say_so(self):
        app = self.make_app()
        keys(app, "alt+p")
        self.assertEqual(app.message.text, "NOTHING TO PASTE")
        keys(app, "alt+c")
        self.assertEqual(app.message.text, "NOTHING THERE TO CUT")
        self.assertEqual(app.clip, "")


if __name__ == "__main__":
    unittest.main()
