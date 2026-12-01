"""The two commands: the read-only checker and the sample library."""

import io
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import unittest

from writerdeck import neocheck, neohtml, neolib, neosample

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class ToolCase(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="writerdeck-tools-")
        self.addCleanup(shutil.rmtree, self.root, True)

    def tree(self):
        found = {}
        for directory, _subdirs, names in os.walk(self.root):
            for name in names:
                path = os.path.join(directory, name)
                with open(path, "rb") as handle:
                    found[os.path.relpath(path, self.root)] = (handle.read(), os.stat(path).st_mtime_ns)
        return found

    def check(self, folder=None):
        out = io.StringIO()
        status = neocheck.run(folder or os.path.join(self.root, "NEO Library"), out)
        return status, out.getvalue()

    def sample(self):
        return neosample.build(self.root, now=lambda: 1796133600.0, rand=random.Random(5))

    def book_dir(self, library):
        return os.path.join(library, [n for n in os.listdir(library) if n.startswith("book-")][0])


class SampleTests(ToolCase):
    def test_the_sample_is_what_the_task_asked_for(self):
        library = self.sample()
        self.assertEqual(os.path.basename(library), "NEO Library")
        with open(os.path.join(library, "library.json"), "rb") as handle:
            data = json.loads(handle.read().decode("utf-8"))
        self.assertEqual([s["name"] for s in data["shelves"]], ["Works in Progress", "Finished"])
        self.assertEqual([len(s["bookIds"]) for s in data["shelves"]], [1, 0])
        book_dir = self.book_dir(library)
        with open(os.path.join(book_dir, "book.json"), "rb") as handle:
            meta = json.loads(handle.read().decode("utf-8"))
        order = meta["chapterOrder"]
        self.assertEqual(len(order), 4)
        self.assertEqual(meta["chapterKinds"], {order[0]: "prologue"})
        self.assertEqual([neolib.chapter_name(meta, c) for c in order],
                         ["Prologue", "Chapter 1", "Chapter 2", "Chapter 3"])
        self.assertEqual(meta["chapterTitles"], {order[1]: "The Stair", order[2]: "Salt"})
        self.assertEqual(meta["wordGoal"], 2000)
        text = {}
        for chapter_id in order:
            with open(os.path.join(book_dir, "chapters", chapter_id + ".html"), "rb") as handle:
                text[chapter_id] = handle.read().decode("utf-8")
        self.assertEqual(text[order[1]].count('<p class="scene-break">***</p>'), 2)
        self.assertIn("<i>hers</i>", text[order[1]])
        self.assertIn("<b>exactly</b>", text[order[1]])
        self.assertIn('<p class="poetry"><i>and keeps the interest.</i></p>', text[order[2]])
        self.assertIn('<p class="flush">NOTICE.', text[order[2]])
        (note,) = meta["sectionNotes"][order[1]]
        self.assertIn('<p data-sec-id="%s">By midnight' % note["id"], text[order[1]])
        self.assertTrue(meta["chapterNotes"][order[1]])
        sigils = neohtml.Sigils()
        counted = sum(neohtml.count_lines(neohtml.parse_chapter(text[c], sigils).lines, sigils) for c in order)
        self.assertEqual(meta["wordCount"], counted)
        with open(os.path.join(book_dir, "darlings.json"), "rb") as handle:
            (darling,) = json.loads(handle.read().decode("utf-8"))
        self.assertEqual(sorted(darling), ["anchorPrefix", "anchorSuffix", "chapterId", "chapterLabel",
                                           "date", "html", "id", "text"])
        self.assertEqual(darling["chapterId"], order[3])
        self.assertEqual(darling["chapterLabel"], "Chapter 3")
        self.assertRegex(darling["id"], r"^d-[0-9a-z]+$")
        self.assertLessEqual(len(darling["anchorPrefix"]), 60)
        plain = neohtml.plain_text("".join(neohtml.parse_chapter(text[order[3]], sigils).lines), sigils)
        self.assertIn(darling["anchorPrefix"] + darling["anchorSuffix"], plain)
        for name in ("notes.html", "outline.html", "stickies.json"):
            self.assertTrue(os.path.isfile(os.path.join(book_dir, name)), name)

    def test_the_sample_passes_the_checker_and_the_checker_changes_nothing(self):
        library = self.sample()
        before = self.tree()
        status, report = self.check(library)
        self.assertEqual(status, 0, report)
        self.assertIn("1 book(s), 4 chapter file(s) read, 0 problem(s). Nothing was changed.", report)
        self.assertIn("The Lamplighter", report)
        self.assertIn("data-sec-id", report)          # carried through, and said so
        self.assertEqual(self.tree(), before)
        status, _report = self.check(self.root)      # the folder that holds it works too
        self.assertEqual(status, 0)

    def test_it_will_not_write_into_an_existing_library(self):
        self.sample()
        before = self.tree()
        with self.assertRaises(neolib.NeoError):
            self.sample()
        self.assertEqual(self.tree(), before)

    def test_both_commands_run_from_the_command_line(self):
        env = dict(os.environ, PYTHONPATH=REPO, PYTHONIOENCODING="utf-8")
        made = subprocess.run([sys.executable, "-m", "writerdeck.neosample", self.root],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=REPO, env=env, timeout=60)
        self.assertEqual(made.returncode, 0, made.stderr.decode("utf-8", "replace"))
        self.assertIn(b"LEAVE THEM", made.stdout)
        again = subprocess.run([sys.executable, "-m", "writerdeck.neosample", self.root],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=REPO, env=env, timeout=60)
        self.assertEqual(again.returncode, 2)
        checked = subprocess.run([sys.executable, "-m", "writerdeck.neocheck", os.path.join(self.root, "NEO Library")],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=REPO, env=env, timeout=60)
        self.assertEqual(checked.returncode, 0, checked.stdout.decode("utf-8", "replace"))
        self.assertIn(b"0 problem(s)", checked.stdout)
        missing = subprocess.run([sys.executable, "-m", "writerdeck.neocheck", os.path.join(self.root, "nope")],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=REPO, env=env, timeout=60)
        self.assertEqual(missing.returncode, 2)


class CheckTests(ToolCase):
    def library(self, chapters, meta_extra=None, shelf=True):
        library = os.path.join(self.root, "NEO Library")
        book_id = "book-checked-abc-12345"
        os.makedirs(os.path.join(library, book_id, "chapters"))
        for chapter_id, html in chapters:
            if html is None:
                continue
            data = html if isinstance(html, bytes) else html.encode("utf-8")
            with open(os.path.join(library, book_id, "chapters", chapter_id + ".html"), "wb") as handle:
                handle.write(data)
        meta = {"id": book_id, "title": "Checked", "author": "X", "chapterOrder": [c for c, _ in chapters]}
        meta.update(meta_extra or {})
        with open(os.path.join(library, book_id, "book.json"), "wb") as handle:
            handle.write(json.dumps(meta, indent=2).encode("utf-8"))
        with open(os.path.join(library, "library.json"), "wb") as handle:
            handle.write(json.dumps({"shelves": [{"id": "shelf-1", "name": "Shelf",
                                                  "bookIds": [book_id] if shelf else []}],
                                     "features": {"poetry": True, "cards": False},
                                     "markdownOff": True}).encode("utf-8"))
        return os.path.join(library, book_id)

    def test_clean_markup_passes_and_what_is_carried_through_is_listed(self):
        self.library([
            ("ch-1", '<p>Plain <i>prose</i>.</p><p class="scene-break">***</p><p class="poetry"><i>Verse</i></p>'),
            ("ch-2", '<p style="text-align: center;">Centered</p><p>A <u>line</u> '
                     '<span class="fn" data-note="n" contenteditable="false">​</span></p>'
                     '<p class="ghost" data-sec-id="s1">note</p><div>block</div>'),
            ("ch-3", "<p><em>Respelled</em> if edited.</p>\n"),
        ], {"wordCount": 99, "futureKey": 1, "chapterKinds": {"ch-1": "prologue", "ch-3": "appendix"}})
        before = self.tree()
        status, report = self.check()
        self.assertEqual(status, 0, report)
        self.assertEqual(self.tree(), before)
        for expected in (
            "ch-1 (Prologue)", "features on: poetry", "Markdown emphasis typing in NEO: off",
            'paragraph tag <p style="text-align: center;">', "inline tag <u>", "inline mark <span class=\"fn\"",
            "outline note not yet written", "block the deck cannot edit: <div>block</div>",
            "respell", "<p><em>Respelled</em> if edited.</p>  ->  <p><i>Respelled</i> if edited.</p>",
            "keys the deck does not use and writes back as found: futureKey",
            "ok       ch-1 (Prologue): 3 paragraph(s) and blocks, 3 words",
            "wordCount says 99, the deck counts 10 story words",
            "ch-3 has kind 'appendix', which the deck treats as a chapter",
            "0 problem(s). Nothing was changed.",
        ):
            self.assertIn(expected, report)

    def test_problems_are_reported_and_set_the_exit_status(self):
        book_dir = self.library([
            ("ch-1", "<p>fine</p>"),
            ("ch-2", "<p>private  use</p>"),
            ("ch-3", "<p>never <b>closed</p>"),
            ("ch-4", None),
            ("ch-5", b"<p>caf\xe9 in latin-1</p>"),
        ])
        with open(os.path.join(book_dir, "chapters", "ch-orphan.html"), "wb") as handle:
            handle.write(b"<p>nobody names me</p>")
        with open(os.path.join(book_dir, "darlings.json"), "wb") as handle:
            handle.write(b'{"not": "a list"}')
        with open(os.path.join(book_dir, "stickies.json"), "wb") as handle:
            handle.write(b'[{"id": "s-1"}, {"id": "s-2", "chapterId": "ch-1", "text": ""}]')
        before = self.tree()
        status, report = self.check()
        self.assertEqual(status, 1, report)
        self.assertEqual(self.tree(), before)
        for expected in (
            "PROBLEM  ch-2 (Chapter 2): the deck opens this READ ONLY (private-use characters in the text)",
            "PROBLEM  ch-3 (Chapter 3): malformed markup, kept verbatim from there on",
            "ch-4 (Chapter 4): no file",
            "ch-5 (Chapter 5): not valid UTF-8",
            "chapters/ch-orphan.html: a file no chapter list names",
            "PROBLEM  darlings.json: is not a list",
            "stickies.json: 1 of 2 entries lack id/chapterId/text",
            "3 problem(s). Nothing was changed.",
        ):
            self.assertIn(expected, report)

    def test_broken_json_and_strays(self):
        book_dir = self.library([("ch-1", "<p>fine</p>")], shelf=False)
        library = os.path.dirname(book_dir)
        with open(os.path.join(book_dir, "book.json"), "rb") as handle:
            whole = handle.read()
        with open(os.path.join(book_dir, "book.json.bak"), "wb") as handle:
            handle.write(whole)
        with open(os.path.join(book_dir, "book.json"), "wb") as handle:
            handle.write(whole[:20])
        os.makedirs(os.path.join(library, "book-empty-1-abcde"))
        with open(os.path.join(library, "book-empty-1-abcde", "book.json"), "wb") as handle:
            handle.write(b'{"id": "x", "title": "No order"}')
        with open(os.path.join(library, "library.json"), "wb") as handle:
            handle.write(json.dumps({"shelves": [{"id": "s", "name": "S", "bookIds": ["book-gone-1-aaaaa"]}]}).encode())
        before = self.tree()
        status, report = self.check()
        self.assertEqual(status, 1)
        self.assertEqual(self.tree(), before)
        self.assertIn("the shelf names a book whose folder is not here", report)
        self.assertIn("does not read; the deck would use book.json.bak", report)
        self.assertIn("shelf: none - not on any shelf", report)
        self.assertIn("the deck will not open this book: BOOK.JSON HAS NO CHAPTER LIST", report)

    def test_a_lost_library_json_is_a_problem_not_a_crash(self):
        book_dir = self.library([("ch-1", "<p>fine</p>")])
        os.remove(os.path.join(os.path.dirname(book_dir), "library.json"))
        status, report = self.check()
        self.assertEqual(status, 1)
        self.assertIn("lost or unreadable; the deck would show every book on one shelf", report)
        empty = os.path.join(self.root, "empty")
        os.makedirs(empty)
        status, report = self.check(empty)
        self.assertEqual(status, 0)
        self.assertIn("0 book(s)", report)


if __name__ == "__main__":
    unittest.main()
