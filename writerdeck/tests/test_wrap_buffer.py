import random
import unittest

from writerdeck import words
from writerdeck.buffer import Editor
from writerdeck.wrap import Layout


class WrapTests(unittest.TestCase):
    def test_short_line_is_one_row(self):
        self.assertEqual(Layout(10).wrap_line("hello"), ((0, 5),))
        self.assertEqual(Layout(10).wrap_line(""), ((0, 0),))

    def test_breaks_at_space_and_consumes_it(self):
        layout = Layout(10)
        line = "the quick brown fox"
        spans = layout.wrap_line(line)
        self.assertEqual([line[s:e] for s, e in spans], ["the quick", "brown fox"])

    def test_space_exactly_on_the_boundary(self):
        layout = Layout(5)
        line = "abcde fghij"
        self.assertEqual([line[s:e] for s, e in layout.wrap_line(line)], ["abcde", "fghij"])

    def test_long_word_is_hard_wrapped(self):
        layout = Layout(4)
        line = "abcdefghij"
        self.assertEqual([line[s:e] for s, e in layout.wrap_line(line)], ["abcd", "efgh", "ij"])

    def test_locate_later_row_wins_on_hard_wrap(self):
        layout = Layout(4)
        self.assertEqual(layout.locate(["abcdefgh"], 0, 4), (1, 0))
        self.assertEqual(layout.locate(["abcdefgh"], 0, 8), (1, 4))

    def test_locate_rejects_outside(self):
        with self.assertRaises(ValueError):
            Layout(10).locate(["abc"], 0, 4)
        with self.assertRaises(ValueError):
            Layout(10).locate(["abc"], 1, 0)

    def test_width_change_rewraps(self):
        layout = Layout(10)
        self.assertEqual(len(layout.wrap_line("aaaa bbbb cccc")), 2)
        layout.set_width(4)
        self.assertEqual(len(layout.wrap_line("aaaa bbbb cccc")), 3)

    def test_random_documents_hold_the_invariants(self):
        rng = random.Random(1234)
        alphabet = "ab cd  efg hijklmnop "
        for _ in range(300):
            width = rng.randint(2, 30)
            layout = Layout(width)
            lines = [
                "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 90)))
                for _ in range(rng.randint(1, 6))
            ]
            rows = layout.rows(lines)
            self.assertEqual(layout.total_rows(lines), len(rows))
            # No row is wider than the screen, and nothing but single break
            # spaces is ever left out.
            for logical_row, line in enumerate(lines):
                spans = [(s, e) for r, s, e in rows if r == logical_row]
                self.assertEqual(spans[0][0], 0)
                self.assertEqual(spans[-1][1], len(line))
                for (s, e), following in zip(spans, spans[1:] + [None]):
                    self.assertLessEqual(e - s, width)
                    if following is not None:
                        gap = line[e:following[0]]
                        self.assertIn(gap, ("", " "))
            # row_at and window agree with the full list.
            for index, row in enumerate(rows):
                self.assertEqual(layout.row_at(lines, index)[:3], row)
            top = rng.randint(0, len(rows) - 1)
            height = rng.randint(1, 8)
            self.assertEqual(layout.window(lines, top, height), rows[top:top + height])
            # Every cursor position lands on a row that contains it.
            for logical_row, line in enumerate(lines):
                for column in range(len(line) + 1):
                    index, visual = layout.locate(lines, logical_row, column)
                    r, s, e = rows[index]
                    self.assertEqual(r, logical_row)
                    self.assertTrue(s <= column <= e)
                    self.assertEqual(visual, column - s)
                    self.assertLessEqual(visual, width)


class EditorTests(unittest.TestCase):
    def editor(self, text="", width=20, **kw):
        return Editor(Layout(width), text, **kw)

    def test_starts_at_end_by_default(self):
        editor = self.editor("one\ntwo")
        self.assertEqual((editor.row, editor.column), (1, 3))

    def test_cursor_is_clamped(self):
        editor = self.editor("one\ntwo", row=9, column=99)
        self.assertEqual((editor.row, editor.column), (1, 3))

    def test_insert_split_join(self):
        editor = self.editor()
        for char in "hello":
            editor.insert(char)
        editor.place(0, 2)
        editor.newline()
        self.assertEqual(editor.lines, ["he", "llo"])
        editor.backspace()
        self.assertEqual(editor.lines, ["hello"])
        self.assertEqual((editor.row, editor.column), (0, 2))
        editor.place(0, 5)
        self.assertFalse(editor.delete())
        editor.insert("\nx")
        editor.place(0, 5)
        editor.delete()
        self.assertEqual(editor.text, "hellox")

    def test_revision_only_moves_on_text_change(self):
        editor = self.editor("abc")
        before = editor.revision
        editor.move_left()
        editor.move_rows(-1)
        editor.row_start()
        self.assertEqual(editor.revision, before)
        editor.place(0, 0)
        self.assertFalse(editor.backspace())
        self.assertEqual(editor.revision, before)
        editor.insert("x")
        self.assertEqual(editor.revision, before + 1)

    def test_unicode_is_accepted(self):
        editor = self.editor()
        editor.insert("café — naïve")
        self.assertEqual(editor.text, "café — naïve")

    def test_vertical_movement_follows_visual_rows(self):
        editor = self.editor("aaaa bbbb cccc dddd", width=9)
        # rows: "aaaa bbbb" / "cccc dddd"
        editor.place(0, 7)
        editor.move_rows(1)
        self.assertEqual(editor.column, 17)
        editor.move_rows(-1)
        self.assertEqual(editor.column, 7)

    def test_preferred_column_survives_a_short_row(self):
        editor = self.editor("abcdefgh\nab\nabcdefgh", width=20)
        editor.place(0, 6)
        editor.move_rows(1)
        self.assertEqual((editor.row, editor.column), (1, 2))
        editor.move_rows(1)
        self.assertEqual((editor.row, editor.column), (2, 6))

    def test_row_start_and_end(self):
        editor = self.editor("aaaa bbbb cccc dddd", width=9)
        editor.place(0, 12)
        editor.row_start()
        self.assertEqual(editor.column, 10)
        editor.row_end()
        self.assertEqual(editor.column, 19)
        editor.place(0, 3)
        editor.row_end()
        self.assertEqual(editor.column, 9)
        self.assertEqual(editor.visual_position(), (0, 9))

    def test_row_end_on_hard_wrap_stays_on_the_row(self):
        editor = self.editor("abcdefghij", width=4)
        editor.place(0, 1)
        editor.row_end()
        self.assertEqual(editor.visual_position()[0], 0)

    def test_words(self):
        editor = self.editor("one two  three")
        editor.word_left()
        self.assertEqual(editor.column, 9)
        editor.word_left()
        self.assertEqual(editor.column, 4)
        editor.word_right()
        self.assertEqual(editor.column, 7)
        editor.place(0, 14)
        editor.delete_word_back()
        self.assertEqual(editor.text, "one two  ")
        editor.delete_word_back()
        self.assertEqual(editor.text, "one ")

    def test_kill_line(self):
        editor = self.editor("one two\nthree")
        editor.place(0, 3)
        editor.kill_line()
        self.assertEqual(editor.text, "one\nthree")
        editor.kill_line()
        self.assertEqual(editor.text, "onethree")

    def test_undo_groups_typing_by_word(self):
        editor = self.editor()
        for char in "one two three":
            editor.insert(char)
        editor.undo()
        self.assertEqual(editor.text, "one two ")
        editor.undo()
        self.assertEqual(editor.text, "one ")
        editor.redo()
        self.assertEqual(editor.text, "one two ")
        editor.insert("x")
        self.assertFalse(editor.redo())

    def test_replace_all_is_one_undo_step(self):
        editor = self.editor("old text\nhere")
        self.assertTrue(editor.replace_all("new\nbody\ntext"))
        self.assertEqual(editor.text, "new\nbody\ntext")
        editor.undo()
        self.assertEqual(editor.text, "old text\nhere")
        self.assertFalse(editor.replace_all("old text\nhere"))

    def test_random_edits_undo_back_to_the_start_and_redo_forward(self):
        rng = random.Random(99)
        for _ in range(60):
            start = "alpha beta\ngamma delta epsilon\n\nzeta"
            editor = self.editor(start, width=rng.randint(3, 15))
            actions = [
                lambda: editor.insert(rng.choice("ab c")),
                lambda: editor.insert("\n"),
                editor.backspace, editor.delete, editor.delete_word_back,
                editor.kill_line, editor.move_left, editor.move_right,
                lambda: editor.move_rows(-1), lambda: editor.move_rows(1),
                editor.word_left, editor.word_right, editor.row_start,
                editor.row_end, editor.doc_start, editor.doc_end,
                lambda: editor.move_rows(5), lambda: editor.move_rows(-5),
            ]
            for _ in range(120):
                rng.choice(actions)()
                # The cursor is always a legal position.
                self.assertTrue(0 <= editor.row < len(editor.lines))
                self.assertTrue(0 <= editor.column <= len(editor.line))
                editor.visual_position()
            final = editor.text
            steps = 0
            while editor.undo():
                steps += 1
            self.assertEqual(editor.text, start)
            for _ in range(steps):
                self.assertTrue(editor.redo())
            self.assertEqual(editor.text, final)


class WordCountTests(unittest.TestCase):
    def test_counts_words_not_markdown_furniture(self):
        self.assertEqual(words.count_text(""), 0)
        self.assertEqual(words.count_text("one two\nthree"), 3)
        self.assertEqual(words.count_text("# Chapter One\n\n---\n\n* item"), 3)
        self.assertEqual(words.count_text("don't stop-start **bold** 42"), 4)
        self.assertEqual(words.count_text("  spaced    out  "), 2)


if __name__ == "__main__":
    unittest.main()
