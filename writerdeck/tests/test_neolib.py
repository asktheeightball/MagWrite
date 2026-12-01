"""The NEO library on disk: shapes, ids, and what must never be lost."""

import json
import os
import random
import re
import shutil
import tempfile
import unittest
from unittest import mock

from writerdeck import neohtml, neolib, storage
from writerdeck.neolib import NeoError, NeoLibrary


class LibraryCase(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="writerdeck-neo-")
        self.addCleanup(shutil.rmtree, self.root, True)
        self.time = 1796133600.0   # 2026-12-01T14:00:00Z
        self.dir = os.path.join(self.root, "NEO Library")

    def now(self):
        self.time += 0.25
        return self.time

    def library(self):
        return NeoLibrary(self.root, now=self.now, rand=random.Random(3))

    def path(self, *parts):
        return os.path.join(self.dir, *parts)

    def read(self, *parts):
        with open(self.path(*parts), "rb") as handle:
            return handle.read().decode("utf-8")

    def read_json(self, *parts):
        return json.loads(self.read(*parts))

    def write(self, text, *parts):
        os.makedirs(os.path.dirname(self.path(*parts)), exist_ok=True)
        with open(self.path(*parts), "wb") as handle:
            handle.write(text.encode("utf-8"))

    def new_book(self, title="The Long Night", author="A. Writer"):
        library = self.library()
        book_id = library.create_book(title, author)
        return library, library.open_book(book_id)


class HelperTests(unittest.TestCase):
    def test_base36_matches_javascript(self):
        self.assertEqual(neolib.base36(0), "0")
        self.assertEqual(neolib.base36(35), "z")
        self.assertEqual(neolib.base36(36), "10")
        self.assertEqual(neolib.base36(1796133600000), "mx4rkjk0")

    def test_slug_is_neos(self):
        self.assertEqual(neolib.slug("The Long Night"), "the-long-night")
        self.assertEqual(neolib.slug("  Capítulo Uno!  "), "capitulo-uno")
        self.assertEqual(neolib.slug("Война"), "")
        self.assertEqual(neolib.slug("a" * 40), "a" * 30)
        self.assertEqual(neolib.slug("x" * 29 + " yz"), "x" * 29 + "-")

    def test_iso_is_a_javascript_date(self):
        self.assertEqual(neolib.iso(1796133600.0), "2026-12-01T14:00:00.000Z")
        self.assertEqual(neolib.iso(1796133600.7891), "2026-12-01T14:00:00.789Z")

    def test_json_is_written_as_javascript_writes_it(self):
        value = {"title": "Café “x”", "list": [], "nested": {"a": 1, "b": [1, 2]}, "empty": {}}
        expected = (
            '{\n  "title": "Café “x”",\n  "list": [],\n  "nested": {\n'
            '    "a": 1,\n    "b": [\n      1,\n      2\n    ]\n  },\n  "empty": {}\n}'
        )
        self.assertEqual(neolib.json_bytes(value).decode("utf-8"), expected)

    def test_names_that_are_not_one_plain_segment_are_refused(self):
        for name in ("", ".", "..", "a/b", "a\\b", "a\0b", None, 3):
            self.assertFalse(neolib.valid_name(name), name)
        self.assertTrue(neolib.valid_name("ch-abc-1234"))

    def test_daily_count_arithmetic_is_neos(self):
        nxt = neolib.next_day_count
        self.assertEqual(nxt(None, 1000, None), {"start": 1000, "end": 1000})
        self.assertEqual(nxt({"start": 1000, "end": 1000}, 1100, 1000), {"start": 1000, "end": 1100})
        # text read from disk moves the start with the count: today keeps its tally
        self.assertEqual(nxt({"start": 1000, "end": 1100}, 5000, None), {"start": 4900, "end": 5000})
        # cutting takes words off today, never below zero ...
        self.assertEqual(nxt({"start": 1000, "end": 1100}, 900, 1100), {"start": 900, "end": 900})
        # ... and what is written after the cut counts in full
        self.assertEqual(nxt({"start": 900, "end": 900}, 950, 900), {"start": 900, "end": 950})
        self.assertEqual(neolib.day_words({"start": 5, "end": 3}), 0)
        self.assertEqual(neolib.day_words({"start": "x", "end": 3}), 0)

    def test_words_beyond(self):
        self.assertFalse(neolib.words_beyond("<p>red blue</p>", "<p>red blue green</p>"))
        self.assertTrue(neolib.words_beyond("<p>red blue</p>", "<p>red green</p>"))
        self.assertTrue(neolib.words_beyond("<p>red red</p>", "<p>red</p>"))
        self.assertFalse(neolib.has_words("<p><br></p><p>&nbsp;</p>"))


class CreateTests(LibraryCase):
    def test_a_new_library_and_book_have_neos_shape(self):
        library, book = self.new_book()
        self.assertEqual(self.read_json("library.json"), {
            "authorName": "A. Writer", "penNames": [], "firstRunDone": False,
            "pageTheme": "night",
            "shelves": [{"id": "shelf-1", "name": "Works in Progress", "bookIds": [book.id]}],
        })
        self.assertRegex(book.id, r"^book-the-long-night-[0-9a-z]+-[0-9a-z]{5}$")
        meta = self.read_json(book.id, "book.json")
        self.assertEqual(list(meta), [
            "id", "title", "subtitle", "series", "author", "wordGoal", "created",
            "modified", "chapterOrder", "tabNames",
        ])
        self.assertEqual(meta["title"], "The Long Night")
        self.assertEqual(meta["author"], "A. Writer")
        self.assertEqual(meta["wordGoal"], 0)
        self.assertEqual(meta["tabNames"], {"notes": "Notes", "outline": "Outline"})
        self.assertRegex(meta["created"], r"^2026-12-01T14:00:0\d\.\d{3}Z$")
        (chapter_id,) = meta["chapterOrder"]
        self.assertRegex(chapter_id, r"^ch-[0-9a-z]+-[0-9a-z]{4}$")
        self.assertEqual(self.read(book.id, "chapters", chapter_id + ".html"), "<p><br></p>")
        self.assertEqual(self.read(book.id, "notes.html"), "")
        self.assertEqual(self.read(book.id, "outline.html"), "")
        self.assertEqual(self.read(book.id, "darlings.json"), "[]")
        self.assertEqual(self.read(book.id, "stickies.json"), "[]")
        leftovers = [n for _d, _s, names in os.walk(self.dir) for n in names if n.endswith(storage.TMP_SUFFIX)]
        self.assertEqual(leftovers, [])

    def test_untitled_and_anonymous_defaults(self):
        library = self.library()
        book = library.open_book(library.create_book("", ""))
        self.assertRegex(book.id, r"^book-[0-9a-z]+-[0-9a-z]{5}$")
        self.assertEqual((book.meta["title"], book.meta["author"]), ("Untitled", "Anonymous"))
        self.assertEqual(self.read_json("library.json")["authorName"], "")

    def test_author_default_follows_neos_pen_names(self):
        library = self.library()
        library.load(create=True)
        self.assertEqual(library.author_default(), "")
        data = self.read_json("library.json")
        data["authorName"] = "Legacy Name"
        self.write(json.dumps(data), "library.json")
        library.load()
        self.assertEqual(library.author_default(), "Legacy Name")
        data["authors"] = [{"id": "a1", "name": "First"}, {"id": "a-2", "name": "Pen Name"}]
        data["currentAuthorId"] = "a-2"
        self.write(json.dumps(data), "library.json")
        library.load()
        self.assertEqual(library.author_default(), "Pen Name")
        # a new shelf belongs to the pen name in use, as NEO's does
        shelf_id = library.new_shelf("Thrillers")
        shelf = [s for s in self.read_json("library.json")["shelves"] if s["id"] == shelf_id][0]
        self.assertEqual(shelf, {"id": shelf_id, "name": "Thrillers", "bookIds": [], "authorId": "a-2"})
        self.assertRegex(shelf_id, r"^shelf-[0-9a-z]+$")

    def test_shelves_rename_and_move(self):
        library, book = self.new_book()
        second = library.new_shelf("Finished")
        library.rename_shelf("shelf-1", "Drafts")
        library.move_book(book.id, second)
        shelves = self.read_json("library.json")["shelves"]
        self.assertEqual([(s["name"], s["bookIds"]) for s in shelves],
                         [("Drafts", []), ("Finished", [book.id])])
        with self.assertRaises(NeoError):
            library.move_book(book.id, "shelf-nope")
        with self.assertRaises(NeoError):
            library.new_shelf("   ")
        data = self.read_json("library.json")
        data["shelves"][0]["binding"] = {"parked": []}
        self.write(json.dumps(data), "library.json")
        with self.assertRaises(NeoError):
            library.move_book(book.id, "shelf-1")


class UnknownKeyTests(LibraryCase):
    def test_library_json_keeps_everything_it_was_given(self):
        library, book = self.new_book()
        data = self.read_json("library.json")
        data.update({
            "features": {"cards": True, "poetry": False, "someFutureFeature": True},
            "markdownOff": True, "dailyGoal": 750, "fonts": {"body": "Lora", "dropcap": "Forum"},
            "futureSetting": {"deep": [1, {"x": None}], "pi": 3.25},
            "customWords": ["Ines"],
        })
        data["shelves"][0]["binding"] = None
        data["shelves"][0]["futureShelfKey"] = "kept"
        data["shelves"].append("not a shelf at all")
        self.write(json.dumps(data, indent=2), "library.json")
        library.new_shelf("Another")
        library.rename_shelf("shelf-1", "Renamed")
        other = library.create_book("Second", "A. Writer", "shelf-1")
        after = self.read_json("library.json")
        expected = json.loads(json.dumps(data))
        expected["shelves"][0]["name"] = "Renamed"
        expected["shelves"][0]["bookIds"].append(other)
        self.assertEqual(after["shelves"][-1]["name"], "Another")
        del after["shelves"][-1]
        self.assertEqual(after, expected)
        self.assertEqual(list(after)[:5], list(data)[:5])   # key order too

    def test_book_json_keeps_everything_it_was_given(self):
        library, book = self.new_book()
        meta = self.read_json(book.id, "book.json")
        chapter_id = meta["chapterOrder"][0]
        meta.update({
            "lastPosition": {"chapterId": chapter_id, "pIdx": 3, "off": 12, "scroll": 418.5, "at": 1796130000000, "tab": "manuscript"},
            "dailyCounts": {"2026-11-29": {"start": 0, "end": 512}},
            "looseCards": [{"id": "lc-1", "text": "an idea", "html": "<p>held words</p>"}],
            "coverArt": {"status": "done", "file": "art-1.png"}, "uuid": "abc-123",
            "print": {"trim": "5x8"}, "manuscript": {"byline": "A. W."}, "futureKey": [1, 2, {"three": 3}],
            "sceneNotes": {}, "chapterNotes": {chapter_id: "kept note"},
        })
        self.write(json.dumps(meta, indent=2), book.id, "book.json")
        book = library.open_book(book.id)
        book.set_chapter_title(chapter_id, "A Title")
        book.set_word_goal(90000)
        second = book.create_chapter(1, "<p>Second.</p>")
        book.set_kind(chapter_id, "prologue")
        book.note_words(book.story_words())
        book.save_meta()
        after = self.read_json(book.id, "book.json")
        for key in ("lastPosition", "dailyCounts", "looseCards", "coverArt", "uuid", "print",
                    "manuscript", "futureKey", "sceneNotes", "chapterNotes", "created", "author"):
            self.assertEqual(after[key], meta[key], key)
        self.assertEqual(after["chapterOrder"], [chapter_id, second])
        self.assertEqual(after["chapterTitles"], {chapter_id: "A Title"})
        self.assertEqual(after["chapterKinds"], {chapter_id: "prologue"})
        self.assertEqual(after["wordGoal"], 90000)
        self.assertEqual(after["wordCount"], 1)
        self.assertEqual(list(after)[:len(meta)], list(meta))

    def test_sidecars_keep_entries_and_keys_the_deck_does_not_know(self):
        library, book = self.new_book()
        first = book.order[0]
        second = book.create_chapter(1, "<p>Second chapter text.</p>")
        darlings = [{"id": "d-1", "html": "<p>x</p>", "text": "x", "chapterId": second,
                     "chapterLabel": "Chapter 2", "date": "2026-11-30T00:00:00.000Z", "futureKey": 1}]
        stickies = [{"id": "s-1", "chapterId": second, "text": "fix this", "resolved": False, "colour": "red"},
                    {"id": "s-2", "chapterId": first, "text": "", "resolved": True}]
        book.write_list("darlings", darlings)
        book.write_list("stickies", stickies)
        book.write_chapter(first, "<p>First chapter text.</p>")
        book.merge_into_previous(second, book.read_chapter(second))
        darlings[0]["chapterId"] = first
        stickies[0]["chapterId"] = first
        self.assertEqual(self.read_json(book.id, "darlings.json"), darlings)
        self.assertEqual(self.read_json(book.id, "stickies.json"), stickies)


class ChapterWriteTests(LibraryCase):
    def test_an_unchanged_chapter_is_never_rewritten(self):
        library, book = self.new_book()
        chapter_id = book.order[0]
        source = '<p>One.</p>\n<p class="scene-break">***</p>\n<div>odd</div>\n<p>Two <em>three</em>.</p>\n'
        self.write(source, book.id, "chapters", chapter_id + ".html")
        before = os.stat(self.path(book.id, "chapters", chapter_id + ".html"))
        book = library.open_book(book.id)
        chapter = book.parsed(chapter_id)
        with mock.patch("writerdeck.neolib.storage.atomic_write") as write:
            text = neohtml.serialize(list(chapter.lines), book.sigils, chapter)
            self.assertFalse(book.write_chapter(chapter_id, text))
            self.assertFalse(book.save_meta())
            write.assert_not_called()
        after = os.stat(self.path(book.id, "chapters", chapter_id + ".html"))
        self.assertEqual((before.st_mtime_ns, before.st_size), (after.st_mtime_ns, after.st_size))
        self.assertEqual(self.read(book.id, "chapters", chapter_id + ".html"), source)

    def test_a_write_is_atomic_and_leaves_no_temp_file(self):
        library, book = self.new_book()
        chapter_id = book.order[0]
        self.assertTrue(book.write_chapter(chapter_id, "<p>Words.</p>"))
        with mock.patch("writerdeck.storage.os.replace", side_effect=OSError(28, "No space left on device")):
            with self.assertRaises(OSError):
                book.write_chapter(chapter_id, "<p>Words that never land.</p>")
        self.assertEqual(self.read(book.id, "chapters", chapter_id + ".html"), "<p>Words.</p>")
        self.assertTrue(book.write_chapter(chapter_id, "<p>Words that do.</p>"))
        self.assertEqual(self.read(book.id, "chapters", chapter_id + ".html"), "<p>Words that do.</p>")

    def test_json_writes_keep_a_bak_and_reads_fall_back_on_it(self):
        library, book = self.new_book()
        path = self.path(book.id, "book.json")
        first = self.read(book.id, "book.json")
        book.set_word_goal(5)
        book.save_meta()
        self.assertEqual(self.read(book.id, "book.json.bak"), first)
        whole = self.read(book.id, "book.json")
        self.write(whole[:25], book.id, "book.json")          # a write cut short
        meta, where = library.read_meta(book.id)
        self.assertEqual((where, meta["wordGoal"]), ("bak", 0))
        self.write(whole, book.id, "book.json.tmp")           # NEO's own half-swapped save
        meta, where = library.read_meta(book.id)
        self.assertEqual((where, meta["wordGoal"]), ("tmp", 5))
        self.assertEqual(self.read(book.id, "book.json"), whole[:25])   # reading repairs nothing
        self.assertEqual(neolib.read_json(path + ".nope"), (None, "missing"))

    def test_a_lost_book_json_is_rebuilt_from_the_chapter_files(self):
        library, book = self.new_book()
        first = book.order[0]
        book.write_chapter(first, "<p>First.</p>")
        second = book.create_chapter(1, "<p>Second.</p>")
        for name in ("book.json", "book.json.bak"):
            os.remove(self.path(book.id, name))
        meta, where = library.read_meta(book.id)
        self.assertEqual(where, "rebuilt")
        self.assertEqual(meta["chapterOrder"], sorted([first, second]))
        self.assertFalse(os.path.exists(self.path(book.id, "book.json")))
        again = library.open_book(book.id)
        again.set_title("Recovered")
        again.save_meta()
        self.assertEqual(self.read_json(book.id, "book.json")["title"], "Recovered")

    def test_a_lost_library_json_puts_every_book_on_one_shelf(self):
        library, book = self.new_book()
        other = library.create_book("Other", "A. Writer")
        for name in ("library.json", "library.json.bak"):
            os.remove(self.path(name))
        fresh = self.library()
        fresh.load()
        self.assertTrue(fresh.rebuilt)
        self.assertEqual(fresh.shelf_books(fresh.shelves()[0]), sorted([book.id, other]))
        self.assertFalse(os.path.exists(self.path("library.json")))
        self.write("{ not json", "library.json")
        fresh.load()
        self.assertTrue(fresh.rebuilt)

    def test_books_not_on_a_shelf_are_still_found(self):
        library, book = self.new_book()
        data = self.read_json("library.json")
        data["shelves"][0]["bookIds"] = ["book-gone-1-abcde"]
        self.write(json.dumps(data), "library.json")
        library.load()
        self.assertEqual(library.unshelved(), [book.id])
        self.assertFalse(neolib.summary(library, "book-gone-1-abcde")["ok"])

    def test_a_book_with_no_usable_chapter_list_is_refused(self):
        library, book = self.new_book()
        for bad in ('{"id": "x", "title": "T"}', '{"chapterOrder": "ch-1"}', '{"chapterOrder": ["../x"]}'):
            self.write(bad, book.id, "book.json")
            if os.path.exists(self.path(book.id, "book.json.bak")):
                os.remove(self.path(book.id, "book.json.bak"))
            with self.assertRaises(NeoError):
                library.open_book(book.id)


class StructureTests(LibraryCase):
    def build(self, kinds):
        library, book = self.new_book()
        ids = [book.order[0]]
        for index in range(1, len(kinds)):
            ids.append(book.create_chapter(index, "<p>Words here.</p>"))
        for chapter_id, kind in zip(ids, kinds):
            if kind != "chapter":
                book.set_kind(chapter_id, kind)
        book.save_meta()
        return book, ids

    def names(self, book):
        return [book.name(c) for c in book.order]

    def test_chapters_number_themselves(self):
        book, ids = self.build(["dedication", "prologue", "chapter", "chapter", "unnumbered", "chapter", "epilogue", "about"])
        book.set_chapter_title(ids[4], "Interlude")
        self.assertEqual(self.names(book), [
            "Dedication", "Prologue", "Chapter 1", "Chapter 2", "Interlude", "Chapter 3",
            "Epilogue", "About the Author",
        ])
        self.assertEqual([book.mark(c) for c in book.order], ["*", "*", "1", "2", "*", "3", "*", "*"])
        self.assertEqual([book.is_story(c) for c in book.order],
                         [False, True, True, True, True, True, True, False])
        book.set_chapter_title(ids[2], "The Stair")
        self.assertEqual(book.heading(ids[2]), "Chapter 1 - The Stair")
        self.assertEqual(book.heading(ids[4]), "Interlude")

    def test_renumbering_after_reorder_insert_and_removal(self):
        book, ids = self.build(["chapter", "chapter", "chapter"])
        for chapter_id, title in zip(ids, ("Alpha", "Beta", "Gamma")):
            book.set_chapter_title(chapter_id, title)
        book.move_chapter(ids[2], 0)
        self.assertEqual([book.heading(c) for c in book.order],
                         ["Chapter 1 - Gamma", "Chapter 2 - Alpha", "Chapter 3 - Beta"])
        new_id = book.create_chapter(1)
        self.assertEqual([book.heading(c) for c in book.order],
                         ["Chapter 1 - Gamma", "Chapter 2", "Chapter 3 - Alpha", "Chapter 4 - Beta"])
        book.delete_empty_chapter(new_id)
        self.assertEqual([book.name(c) for c in book.order], ["Chapter 1", "Chapter 2", "Chapter 3"])
        self.assertEqual(self.read_json(book.id, "book.json")["chapterOrder"], [ids[2], ids[0], ids[1]])
        self.assertEqual(self.read_json(book.id, "book.json")["removedChapters"], [new_id])
        self.assertFalse(os.path.exists(book.chapter_path(new_id)))

    def test_parts_and_restarted_numbering(self):
        book, ids = self.build(["part", "chapter", "chapter", "part", "chapter"])
        self.assertEqual(self.names(book), ["Part I", "Chapter 1", "Chapter 2", "Part II", "Chapter 3"])
        book.meta["restartNumbering"] = True
        self.assertEqual(self.names(book), ["Part I", "Chapter 1", "Chapter 2", "Part II", "Chapter 1"])
        self.assertEqual(book.story_words(), 6)   # a part's page is not the story

    def test_neo_1_0_roles_are_still_read(self):
        book, ids = self.build(["chapter", "chapter", "chapter"])
        book.meta["prologue"] = ids[0]
        book.meta["epilogue"] = ids[2]
        self.assertEqual(self.names(book), ["Prologue", "Chapter 1", "Epilogue"])
        book.meta["prologue"] = ids[1]        # a role only counts in its place
        self.assertEqual(self.names(book), ["Chapter 1", "Chapter 2", "Epilogue"])

    def test_story_end_is_before_the_back_of_the_book(self):
        book, ids = self.build(["copyright", "chapter", "chapter", "epilogue", "acknowledgments"])
        self.assertEqual(book.story_end(), 3)
        book, ids = self.build(["dedication", "epilogue", "about"])
        self.assertEqual(book.story_end(), 1)

    def test_an_empty_chapter_can_go_and_a_written_one_cannot(self):
        book, ids = self.build(["chapter", "chapter"])
        with self.assertRaises(NeoError):
            book.delete_empty_chapter(ids[1])
        self.assertTrue(os.path.exists(book.chapter_path(ids[1])))
        book.write_chapter(ids[1], "<p><br></p>")
        book.delete_empty_chapter(ids[1])
        with self.assertRaises(NeoError):
            book.delete_empty_chapter(ids[0])     # a book keeps one chapter

    def test_split_and_merge_are_inverses_and_lose_nothing(self):
        book, ids = self.build(["chapter"])
        first = ids[0]
        book.write_chapter(first, "<p>Head.</p><p>Tail one.</p><p>Tail two.</p>")
        book.set_chapter_title(first, "Whole")
        book.meta["sectionNotes"] = {first: [{"id": "sec-a", "text": "a"}]}
        new_id = book.split_chapter(first, "<p>Head.</p>", "<p>Tail one.</p><p>Tail two.</p>")
        self.assertEqual(book.order, [first, new_id])
        self.assertEqual(self.read(book.id, "chapters", first + ".html"), "<p>Head.</p>")
        self.assertEqual(self.read(book.id, "chapters", new_id + ".html"), "<p>Tail one.</p><p>Tail two.</p>")
        self.assertEqual(self.read_json(book.id, "book.json")["chapterOrder"], [first, new_id])
        book.meta["sectionNotes"][new_id] = [{"id": "sec-b", "text": "b"}]
        book.set_chapter_title(new_id, "Second Half")
        self.write("<p>chapter two notes</p>", book.id, "notes-%s.html" % new_id)
        book.merge_into_previous(new_id, book.read_chapter(new_id))
        self.assertEqual(book.order, [first])
        self.assertEqual(self.read(book.id, "chapters", first + ".html"),
                         "<p>Head.</p><p>Tail one.</p><p>Tail two.</p>")
        self.assertFalse(os.path.exists(book.chapter_path(new_id)))
        meta = self.read_json(book.id, "book.json")
        self.assertEqual(meta["sectionNotes"], {first: [{"id": "sec-a", "text": "a"}, {"id": "sec-b", "text": "b"}]})
        self.assertEqual(meta["chapterTitles"], {first: "Whole"})
        self.assertEqual(meta["removedChapters"], [new_id])
        self.assertEqual(self.read(book.id, "notes-%s.html" % first), "<p>chapter two notes</p>")

    def test_a_split_interrupted_at_any_step_loses_no_words(self):
        whole = "<p>Head.</p><p>Tail.</p>"
        for failing_call in range(1, 6):
            shutil.rmtree(self.dir, True)
            book, ids = self.build(["chapter"])
            first = ids[0]
            book.write_chapter(first, whole)
            real = storage.atomic_write
            calls = []

            def flaky(path, data, real=real, calls=calls, failing_call=failing_call):
                calls.append(path)
                if len(calls) >= failing_call:
                    raise OSError("power cut")
                real(path, data)

            with mock.patch("writerdeck.neolib.storage.atomic_write", side_effect=flaky):
                try:
                    book.split_chapter(first, "<p>Head.</p>", "<p>Tail.</p>")
                except OSError:
                    pass
            on_card = ""
            fresh = self.library().open_book(book.id)
            for chapter_id in fresh.order:
                on_card += fresh.read_chapter(chapter_id)
            self.assertIn("Head.", on_card, failing_call)
            self.assertIn("Tail.", on_card, failing_call)

    def test_section_notes_keep_page_order(self):
        book, ids = self.build(["chapter"])
        first = ids[0]
        book.set_section_note(first, "sec-b", "second scene")
        book.set_section_note(first, "sec-a", "first scene", ["sec-a", "sec-b"])
        book.set_section_note(first, "sec-z", "nowhere yet", ["sec-a", "sec-b"])
        book.set_section_note(first, "sec-b", "second scene, again", ["sec-a", "sec-b"])
        book.set_chapter_note(first, "  the whole chapter  ")
        book.save_meta()
        meta = self.read_json(book.id, "book.json")
        self.assertEqual(meta["sectionNotes"][first], [
            {"id": "sec-a", "text": "first scene"},
            {"id": "sec-b", "text": "second scene, again"},
            {"id": "sec-z", "text": "nowhere yet"},
        ])
        self.assertEqual(meta["chapterNotes"], {first: "the whole chapter"})
        self.assertRegex(book.new_section_id(), r"^sec-[0-9a-z]+[0-9a-z]{3}$")

    def test_daily_counts_and_word_count_are_kept_as_neo_keeps_them(self):
        book, ids = self.build(["chapter", "part"])
        first = ids[0]
        book.write_chapter(first, "<p>Words here.</p>")
        book.meta["dailyCounts"] = {"2026-11-30": {"start": 10, "end": 14}}
        book.words_from_disk(book.story_words())
        book.track_day("2026-12-01", book.story_words())
        book.write_chapter(first, "<p>Words here and three more.</p>")
        total = book.story_words()
        self.assertEqual(total, 5)
        book.note_words(total)
        book.track_day("2026-12-01", total)
        book.save_meta()
        meta = self.read_json(book.id, "book.json")
        self.assertEqual(meta["wordCount"], 5)
        self.assertEqual(meta["dailyCounts"], {
            "2026-11-30": {"start": 10, "end": 14}, "2026-12-01": {"start": 2, "end": 5},
        })


class OtherDeviceTests(LibraryCase):
    def test_a_chapter_changed_on_the_card_is_kept_as_its_own_chapter(self):
        library, book = self.new_book()
        chapter_id = book.order[0]
        book.write_chapter(chapter_id, "<p>Shared.</p>")
        book.set_chapter_title(chapter_id, "Arrival")
        book.save_meta()
        self.write("<p>Shared.</p><p>Written on the laptop.</p>", book.id, "chapters", chapter_id + ".html")
        book.write_chapter(chapter_id, "<p>Shared.</p><p>Written on the deck.</p>")
        book.save_meta()
        self.assertEqual(len(book.order), 2)
        twin = book.order[1]
        self.assertEqual(self.read(book.id, "chapters", chapter_id + ".html"),
                         "<p>Shared.</p><p>Written on the deck.</p>")
        self.assertEqual(self.read(book.id, "chapters", twin + ".html"),
                         "<p>Shared.</p><p>Written on the laptop.</p>")
        meta = self.read_json(book.id, "book.json")
        self.assertEqual(meta["chapterOrder"], [chapter_id, twin])
        self.assertEqual(meta["chapterTitles"][twin], "Arrival from other device")

    def test_an_older_copy_with_nothing_new_is_not_kept_twice(self):
        library, book = self.new_book()
        chapter_id = book.order[0]
        book.write_chapter(chapter_id, "<p>red blue</p>")
        self.write("<p>red</p>", book.id, "chapters", chapter_id + ".html")
        book.write_chapter(chapter_id, "<p>red blue green</p>")
        self.assertEqual(len(book.order), 1)

    def test_book_json_changed_on_the_card_is_merged_not_overwritten(self):
        library, book = self.new_book()
        first = book.order[0]
        book.write_chapter(first, "<p>One two.</p>")
        book.note_words(2)
        book.save_meta()
        # The laptop adds a chapter, retitles the book and sets a key of its own.
        theirs = self.read_json(book.id, "book.json")
        theirs["chapterOrder"].append("ch-laptop-0001")
        theirs["title"] = "A Better Title"
        theirs["coverSeed"] = "xyz"
        theirs["chapterTitles"] = {"ch-laptop-0001": "From the laptop"}
        self.write("<p>Laptop chapter.</p>", book.id, "chapters", "ch-laptop-0001.html")
        self.write(json.dumps(theirs, indent=2), book.id, "book.json")
        # Meanwhile the deck counts words and adds a chapter of its own.
        book.note_words(7)
        mine = book.create_chapter(1, "<p>Deck chapter.</p>")
        after = self.read_json(book.id, "book.json")
        self.assertEqual(after["title"], "A Better Title")
        self.assertEqual(after["coverSeed"], "xyz")
        self.assertEqual(after["wordCount"], 7)
        self.assertEqual(after["chapterTitles"], {"ch-laptop-0001": "From the laptop"})
        self.assertEqual(sorted(after["chapterOrder"]), sorted([first, mine, "ch-laptop-0001"]))
        self.assertEqual(book.order, after["chapterOrder"])
        self.assertEqual(book.title, "A Better Title")

    def test_a_chapter_the_deck_removed_does_not_come_back_from_a_stale_list(self):
        library, book = self.new_book()
        first = book.order[0]
        second = book.create_chapter(1, "<p><br></p>")
        stale = self.read(book.id, "book.json")
        book.delete_empty_chapter(second)
        # a sync puts an older book.json back, still naming the chapter
        self.write(stale.replace('"wordGoal": 0', '"wordGoal": 1'), book.id, "book.json")
        third = book.create_chapter(1, "<p>New.</p>")
        self.assertEqual(self.read_json(book.id, "book.json")["chapterOrder"], [first, third])
        self.assertEqual(self.read_json(book.id, "book.json")["wordGoal"], 1)


if __name__ == "__main__":
    unittest.main()
