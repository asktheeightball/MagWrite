"""Check a NEO library against what the deck understands. Reads only.

    python3 -m writerdeck.neocheck "<path to>/NEO Library"

Point it at a library folder (or at the folder that holds one). It opens every
book and every chapter the way the writing shell would, and prints, per book
and chapter:

* ``PROBLEM``  something the deck could not read, or would not write back
  byte for byte. The deck refuses to edit such a chapter, or the report says
  exactly what is at risk. These are the lines that matter.
* ``kept``     markup the deck does not edit and carries through untouched.
* ``respell``  paragraphs the deck reads correctly but would write with
  different bytes *if that paragraph were edited* (for example ``<em>`` coming
  back as ``<i>``). Unedited paragraphs always keep their bytes.
* ``note``     things worth knowing that put nothing at risk.
* ``ok``       a chapter that was read; an unedited save would write the very
  same bytes.

Nothing is created, changed or deleted: no ``.bak``, no repaired file, no
temp file. Exit status: 0 no problems, 1 problems found, 2 could not start.
"""

import argparse
import os
import sys

from . import neohtml, neolib

KNOWN_BOOK_KEYS = frozenset((
    "id", "title", "subtitle", "series", "author", "wordGoal", "created",
    "modified", "chapterOrder", "chapterTitles", "chapterKinds", "chapterNotes",
    "sectionNotes", "dailyCounts", "lastPosition", "tabNames", "wordCount",
    "removedChapters", "restartNumbering", "prologue", "epilogue",
))
SIDECAR_KEYS = {
    "darlings": ("id", "text", "date"),
    "stickies": ("id", "chapterId", "text"),
}


class Report:
    def __init__(self, out):
        self.out = out
        self.problems = 0
        self.books = 0
        self.chapters = 0

    def line(self, text=""):
        self.out.write(text + "\n")

    def problem(self, where, text):
        self.problems += 1
        self.line("  PROBLEM  %s: %s" % (where, text))

    def note(self, kind, where, text):
        self.line("  %-8s %s: %s" % (kind, where, text))


def _short(text, limit=70):
    flat = " ".join(str(text).split())
    return flat if len(flat) <= limit else flat[:limit - 3] + "..."


def check_chapter(report, book, chapter_id, where):
    """Report on one chapter. Returns its word count as the deck counts it."""
    path = book.chapter_path(chapter_id)
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except FileNotFoundError:
        report.note("note", where, "no file (NEO reads a missing chapter as empty)")
        return 0
    except OSError as error:
        report.problem(where, "cannot be read: %s" % error)
        return 0
    report.chapters += 1
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        report.note("note", where, "not valid UTF-8; the odd bytes are carried through as they are")
    source = data.decode("utf-8", "surrogateescape")
    sigils = book.sigils
    chapter = neohtml.parse_chapter(source, sigils)
    if chapter.readonly:
        report.problem(where, "the deck opens this READ ONLY (%s)" % "; ".join(chapter.problems))
        return 0
    for problem in chapter.problems:
        report.problem(where, "malformed markup, kept verbatim from there on: " + problem)
    back = neohtml.serialize(list(chapter.lines), sigils, chapter)
    if back.encode("utf-8", "surrogateescape") != data:
        report.problem(where, "WOULD NOT ROUND-TRIP: an unedited save differs from the file")
    again = neohtml.parse_chapter(neohtml.serialize(chapter.lines, sigils), sigils)
    if again.lines != chapter.lines:
        report.problem(where, "a rewrite of every paragraph would not read back the same")
    counts = {}
    for line in chapter.lines:
        for char in line:
            if not neohtml.is_sigil(char) or char in (neohtml.POETRY, neohtml.FLUSH):
                continue
            info = sigils.info(char)
            if not info:
                continue
            if info["kind"] == "block":
                label = {"ghost": "outline note not yet written",
                         "scene": "scene break made for an outline note"}.get(info["role"])
                if label is None:
                    label = "block the deck cannot edit: " + _short(info["html"], 50)
            elif info["kind"] == "para":
                label = "paragraph tag " + info["html"]
            elif info["kind"] == "atom":
                label = "inline mark " + _short(info["html"], 50)
            elif info["kind"] == "open":
                label = "inline tag " + info["html"]
            else:
                continue
            counts[label] = counts.get(label, 0) + 1
    for label in sorted(counts):
        report.note("kept", where, "%d x %s" % (counts[label], label))
    respelled = []
    for line, chunk in zip(chapter.lines, chapter.chunks):
        canonical = neohtml.line_html(line, sigils)
        if canonical != chunk and canonical != chunk.strip():
            respelled.append((chunk, canonical))
    if respelled:
        first = respelled[0]
        report.note("respell", where, "%d paragraph(s), e.g. %s  ->  %s" % (
            len(respelled), _short(first[0], 60), _short(first[1], 60)))
    count = neohtml.count_lines(chapter.lines, sigils)
    report.note("ok" if not chapter.problems else "read", where, "%d paragraph(s) and blocks, %d words" % (
        len(chapter.lines), count))
    return count


def check_book(report, library, book_id, shelf_name):
    report.books += 1
    report.line()
    try:
        meta, where = library.read_meta(book_id)
    except neolib.NeoError as error:
        report.line("BOOK %s" % book_id)
        report.problem("book.json", str(error))
        return
    if meta is None:
        report.line("BOOK %s  (shelf: %s)" % (book_id, shelf_name))
        report.problem("folder", "nothing to open: no book.json that reads and no chapters folder")
        return
    report.line("BOOK %s  \"%s\"  (shelf: %s)" % (book_id, _short(meta.get("title"), 40), shelf_name))
    if where in ("tmp", "bak"):
        report.problem("book.json", "does not read; the deck would use book.json.%s" % where)
    elif where == "rebuilt":
        report.problem("book.json", "lost; the deck would rebuild it from the chapter files, as NEO does")
    try:
        book = neolib.Book(library, book_id)
    except neolib.NeoError as error:
        report.problem("book.json", "the deck will not open this book: %s" % error)
        return
    if book.is_script:
        report.note("note", "book.json", "a screenplay: the deck lists it and does not open it")
    extra = sorted(key for key in meta if key not in KNOWN_BOOK_KEYS)
    if extra:
        report.note("kept", "book.json", "keys the deck does not use and writes back as found: " + ", ".join(extra))
    kinds = meta.get("chapterKinds")
    if isinstance(kinds, dict):
        for chapter_id, kind in sorted(kinds.items()):
            if kind not in neolib.CHAPTER_KINDS:
                report.note("note", "chapterKinds", "%s has kind %r, which the deck treats as a chapter" % (chapter_id, kind))
    folder = os.path.join(book.dir, neolib.CHAPTERS_DIR)
    try:
        on_disk = sorted(n[:-5] for n in os.listdir(folder) if n.endswith(".html") and not n.startswith("."))
    except OSError:
        on_disk = []
    for orphan in sorted(set(on_disk) - set(book.order)):
        report.note("note", "chapters/%s.html" % orphan, "a file no chapter list names (left as it is)")
    total = 0
    for chapter_id in book.order:
        where_chapter = "%s (%s)" % (chapter_id, book.name(chapter_id))
        count = check_chapter(report, book, chapter_id, where_chapter)
        if book.is_story(chapter_id):
            total += count
    stored = meta.get("wordCount")
    if isinstance(stored, (int, float)) and not isinstance(stored, bool) and stored != total and not book.is_script:
        report.note("note", "book.json", "wordCount says %d, the deck counts %d story words" % (stored, total))
    for name, wanted in sorted(SIDECAR_KEYS.items()):
        path = os.path.join(book.dir, name + ".json")
        value, where = neolib.read_json(path)
        if where == "missing":
            continue
        if not isinstance(value, list):
            report.problem(name + ".json", "is not a list the deck can read (%s)" % where)
            continue
        if where != "file":
            report.problem(name + ".json", "does not read; the deck would use the .%s copy" % where)
        odd = [e for e in value if not isinstance(e, dict) or any(k not in e for k in wanted)]
        if odd:
            report.note("note", name + ".json", "%d of %d entries lack %s" % (
                len(odd), len(value), "/".join(wanted)))


def run(folder, out):
    folder = os.path.abspath(folder)
    if not os.path.isdir(folder):
        out.write("neocheck: not a folder: %s\n" % folder)
        return 2
    inner = os.path.join(folder, neolib.LIBRARY_DIR)
    if not os.path.exists(os.path.join(folder, neolib.LIBRARY_FILE)) and os.path.isdir(inner):
        folder = inner
    report = Report(out)
    library = neolib.NeoLibrary(os.path.dirname(folder), folder=folder)
    report.line("NEO LIBRARY %s" % folder)
    try:
        data = library.load()
    except neolib.NeoError as error:
        report.problem("library.json", str(error))
        report.line()
        report.line("1 problem. Nothing was changed.")
        return 1
    if library.source in ("tmp", "bak"):
        report.problem("library.json", "does not read; the deck would use library.json.%s" % library.source)
    elif library.rebuilt:
        report.problem("library.json", "lost or unreadable; the deck would show every book on one shelf")
    features = data.get("features")
    if isinstance(features, dict):
        on = sorted(k for k, v in features.items() if v)
        report.note("note", "library.json", "features on: " + (", ".join(on) or "none"))
    else:
        report.note("note", "library.json", "no features set yet (NEO sets them on first launch)")
    report.note("note", "library.json", "Markdown emphasis typing in NEO: %s" % (
        "off" if data.get("markdownOff") else "on"))
    folders = library.book_folders()
    seen = set()
    for shelf in library.shelves():
        name = shelf.get("name") if isinstance(shelf.get("name"), str) else "(no name)"
        for book_id in library.shelf_books(shelf):
            if book_id in seen:
                continue
            seen.add(book_id)
            if book_id not in folders:
                report.line()
                report.line("BOOK %s  (shelf: %s)" % (book_id, name))
                report.problem("folder", "the shelf names a book whose folder is not here")
                continue
            check_book(report, library, book_id, name)
    for book_id in folders:
        if book_id not in seen:
            check_book(report, library, book_id, "none - not on any shelf")
    report.line()
    report.line("%d book(s), %d chapter file(s) read, %d problem(s). Nothing was changed." % (
        report.books, report.chapters, report.problems))
    return 1 if report.problems else 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="writerdeck.neocheck",
        description="Report what the deck could not parse or would not round-trip in a NEO library. Reads only.",
    )
    parser.add_argument("folder", help="the NEO Library folder, or the folder that holds it")
    arguments = parser.parse_args(argv)
    out = sys.stdout
    if hasattr(out, "reconfigure"):
        try:
            out.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass
    return run(arguments.folder, out)


if __name__ == "__main__":
    sys.exit(main())
