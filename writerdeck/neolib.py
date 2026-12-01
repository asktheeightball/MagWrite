"""A NEO library on the card. Pure: files in, files out, no curses.

NEO (https://github.com/hughhowey/neo, MIT) keeps books as plain files::

    <root>/NEO Library/
      library.json                 shelves, author, settings
      book-<slug>-<id>/
        book.json                  metadata, chapterOrder, titles, kinds, notes
        chapters/<chapter id>.html one chapter each
        notes.html  outline.html  darlings.json  stickies.json

``NEO-FORMAT.md`` ties every rule here to the NEO source it was read from.

The promises this module keeps:

* A JSON file is loaded whole and written whole. Only the keys the deck
  changes are touched, so anything NEO adds later, or keeps for features the
  deck has not heard of, survives a round trip.
* A chapter file is written only when its text differs from what is on the
  card, and through :func:`storage.atomic_write`, so a power cut leaves the old
  file or the new one.
* When a file on the card is not what the deck last saw there, another device
  wrote it. Its chapter text is kept as a chapter of its own (as NEO does) and
  its ``book.json`` is taken as the base that the deck's own changes go onto.
* Nothing here deletes words. The only files ever removed are a chapter that
  is empty, and a chapter whose whole text has just been written into the
  chapter before it.
"""

import copy
import datetime
import json
import os
import random
import re
import time
import unicodedata

from . import neohtml, storage

LIBRARY_DIR = "NEO Library"
LIBRARY_FILE = "library.json"
BOOK_FILE = "book.json"
CHAPTERS_DIR = "chapters"
EMPTY_CHAPTER = neohtml.EMPTY_PARAGRAPH

CHAPTER_KINDS = (
    "copyright", "dedication", "epigraph", "contents", "prologue", "part",
    "chapter", "unnumbered", "epilogue", "acknowledgments", "about",
)
STORY_KINDS = ("chapter", "unnumbered", "prologue", "epilogue")
BACK_KINDS = ("epilogue", "acknowledgments", "about")
KIND_NAMES = {
    "copyright": "Copyright", "dedication": "Dedication", "epigraph": "Epigraph",
    "contents": "Contents", "prologue": "Prologue", "part": "Part",
    "chapter": "Chapter", "unnumbered": "Unnumbered Chapter",
    "epilogue": "Epilogue", "acknowledgments": "Acknowledgments",
    "about": "About the Author",
}
REMOVED_LIMIT = 400
_ALNUM = "0123456789abcdefghijklmnopqrstuvwxyz"


class NeoError(Exception):
    """A library operation was refused; the message is shown to the writer."""


# ------------------------------------------------------------------ helpers


def base36(number):
    number = int(number)
    if number <= 0:
        return "0"
    digits = []
    while number:
        number, digit = divmod(number, 36)
        digits.append(_ALNUM[digit])
    return "".join(reversed(digits))


def slug(title):
    """The readable part of a book folder's name, as NEO makes it."""
    flat = unicodedata.normalize("NFD", str(title or ""))
    flat = "".join(c for c in flat if not unicodedata.category(c).startswith("M"))
    flat = re.sub(r"[^a-z0-9]+", "-", flat.lower()).strip("-")
    return flat[:30]


def iso(epoch):
    """A JavaScript ``Date.toISOString()`` for an epoch time in seconds."""
    moment = datetime.datetime.fromtimestamp(float(epoch), datetime.timezone.utc)
    return moment.strftime("%Y-%m-%dT%H:%M:%S.") + "%03dZ" % (moment.microsecond // 1000)


def roman(number):
    out = ""
    for value, letters in (
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"),
        (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"),
        (4, "IV"), (1, "I"),
    ):
        while number >= value:
            out += letters
            number -= value
    return out


def valid_name(name):
    """NEO's ``libName`` rule: one plain path segment."""
    return (
        isinstance(name, str) and bool(name) and name not in (".", "..")
        and not re.search(r"[\\/\0]", name)
    )


def json_bytes(value):
    """``JSON.stringify(value, null, 2)`` as NEO writes it."""
    return json.dumps(value, indent=2, ensure_ascii=False).encode("utf-8", "surrogatepass")


def _parse_json_file(path):
    try:
        with open(path, "rb") as handle:
            return json.loads(handle.read().decode("utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return None


def read_json(path):
    """Return ``(value, where)``.

    ``where`` is ``"file"``; or ``"tmp"`` / ``"bak"`` when the file itself did
    not read and one of the copies NEO leaves beside it did; ``"missing"`` when
    there is nothing at all; ``"unreadable"`` when something is there and none
    of it parses. Nothing is written.
    """
    value = _parse_json_file(path)
    if value is not None:
        return value, "file"
    spares = (("tmp", path + ".tmp"), ("bak", path + ".bak"))
    if not os.path.exists(path) and not any(os.path.exists(p) for _, p in spares):
        return None, "missing"
    for where, spare in spares:
        value = _parse_json_file(spare)
        if value is not None:
            return value, where
    return None, "unreadable"


def write_json(path, value):
    """Write a JSON file the way NEO does: the version on the card, while it
    still reads whole, is kept as ``.bak`` first."""
    data = json_bytes(value)
    try:
        with open(path, "rb") as handle:
            current = handle.read()
    except OSError:
        current = None
    if current is not None:
        if current == data:
            return False
        try:
            json.loads(current.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            pass
        else:
            try:
                storage.atomic_write(path + ".bak", current)
            except OSError:
                pass  # the write still goes ahead, as in NEO
    storage.atomic_write(path, data)
    return True


def _read_text(path):
    """A file's text, or ``None`` when it is not there."""
    try:
        with open(path, "rb") as handle:
            return handle.read().decode("utf-8", "surrogateescape")
    except FileNotFoundError:
        return None


def _write_text(path, text):
    storage.atomic_write(path, text.encode("utf-8", "surrogateescape"))


def _bare_words(html):
    return re.sub(r"<[^>]*>", " ", str(html or "")).replace("&nbsp;", " ").split()


def has_words(html):
    return bool(_bare_words(html))


def words_beyond(theirs, ours):
    """Does ``theirs`` hold a word ``ours`` does not? (NEO: is the copy on the
    card worth keeping as a chapter of its own.)"""
    have = {}
    for word in _bare_words(ours):
        have[word] = have.get(word, 0) + 1
    for word in _bare_words(theirs):
        if not have.get(word):
            return True
        have[word] -= 1
    return False


def day_words(entry):
    if not isinstance(entry, dict):
        return 0
    start, end = entry.get("start"), entry.get("end")
    if not _is_number(start) or not _is_number(end):
        return 0
    return max(0, end - start)


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def next_day_count(entry, total, seen):
    """NEO's ``nextDayCount``: the day's ``{start, end}`` once the story's
    count is ``total``. ``seen`` is the count this entry last saw here, or
    ``None`` when the change did not come from typing."""
    if not isinstance(entry, dict) or not _is_number(entry.get("start")) \
            or not _is_number(entry.get("end")):
        return {"start": total, "end": total}
    written = day_words(entry)
    if seen is not None:
        written = max(0, written + total - seen)
    return {"start": total - written, "end": total}


# ------------------------------------------------------------------ library


class NeoLibrary:
    def __init__(self, root, now=time.time, rand=None, folder=None):
        self.root = os.path.abspath(root)
        # ``folder`` points straight at a library folder of any name (the
        # checking tool reads a library wherever it is).
        self.dir = os.path.abspath(folder) if folder else os.path.join(self.root, LIBRARY_DIR)
        self.file = os.path.join(self.dir, LIBRARY_FILE)
        self._now = now
        self._rand = rand or random.Random()
        self.data = None
        self.rebuilt = False   # library.json was lost; shelves are a stand-in
        self.source = "missing"

    # ----------------------------------------------------------------- ids

    def new_id(self, prefix, separator, count):
        stamp = base36(int(self._now() * 1000))
        tail = "".join(self._rand.choice(_ALNUM) for _ in range(count))
        return prefix + stamp + (separator if count else "") + tail

    def stamp(self):
        return iso(self._now())

    # ---------------------------------------------------------------- read

    def present(self):
        return os.path.isdir(self.dir)

    def book_folders(self):
        """Every book folder on the card, shelved or not."""
        try:
            names = sorted(os.listdir(self.dir))
        except OSError:
            return []
        return [
            name for name in names
            if name.startswith("book-") and os.path.isdir(os.path.join(self.dir, name))
            and (os.path.isdir(os.path.join(self.dir, name, CHAPTERS_DIR))
                 or os.path.exists(os.path.join(self.dir, name, BOOK_FILE)))
        ]

    def load(self, create=False):
        """Read ``library.json``. With ``create``, start a library like NEO's."""
        value, where = read_json(self.file)
        self.source = where
        self.rebuilt = False
        if isinstance(value, dict):
            if not isinstance(value.get("shelves"), list):
                if "shelves" in value:
                    raise NeoError("LIBRARY.JSON: SHELVES ARE NOT A LIST")
                value["shelves"] = []
            self.data = value
            return self.data
        if value is not None:
            where = "unreadable"      # JSON, but not a library
        folders = self.book_folders()
        if where == "unreadable" and not folders:
            raise NeoError("LIBRARY.JSON CANNOT BE READ")
        seed = {
            "authorName": "", "penNames": [], "firstRunDone": bool(folders),
            "pageTheme": "night",
            "shelves": [{"id": "shelf-1", "name": "Works in Progress", "bookIds": folders}],
        }
        self.data = seed
        # A library.json lost with books still in the folder: every book goes
        # on one shelf, as NEO does, and is written only when the writer
        # changes something.
        self.rebuilt = bool(folders) or where == "unreadable"
        if create and not folders and where == "missing":
            os.makedirs(self.dir, exist_ok=True)
            write_json(self.file, seed)
            self.source = "file"
        return self.data

    def shelves(self):
        return [s for s in self.data.get("shelves", []) if isinstance(s, dict)]

    @staticmethod
    def shelf_books(shelf):
        ids = shelf.get("bookIds")
        return [b for b in ids if isinstance(b, str)] if isinstance(ids, list) else []

    def unshelved(self):
        """Book folders no shelf names (NEO's File > Reshelve lists them)."""
        shelved = set()
        for shelf in self.shelves():
            shelved.update(self.shelf_books(shelf))
            binding = shelf.get("binding")
            if isinstance(binding, dict) and isinstance(binding.get("parked"), list):
                shelved.update(p.get("id") for p in binding["parked"] if isinstance(p, dict))
        return [name for name in self.book_folders() if name not in shelved]

    def author_default(self):
        data = self.data or {}
        authors = data.get("authors")
        if isinstance(authors, list) and authors:
            chosen = None
            for author in authors:
                if isinstance(author, dict) and author.get("id") == data.get("currentAuthorId"):
                    chosen = author
            chosen = chosen or (authors[0] if isinstance(authors[0], dict) else None)
            if chosen and isinstance(chosen.get("name"), str) and chosen["name"]:
                return chosen["name"]
        if isinstance(data.get("authorName"), str) and data["authorName"]:
            return data["authorName"]
        pens = data.get("penNames")
        if isinstance(pens, list) and pens and isinstance(pens[0], str):
            return pens[0]
        return ""

    def book_dir(self, book_id):
        if not valid_name(book_id):
            raise NeoError("BAD BOOK NAME")
        return os.path.join(self.dir, book_id)

    def read_meta(self, book_id):
        """Return ``(meta, where)`` for a book; ``meta`` is ``None`` when the
        folder holds nothing to open. A ``book.json`` lost for good is rebuilt
        in memory from the chapter files, in name order, as NEO rebuilds it."""
        folder = self.book_dir(book_id)
        value, where = read_json(os.path.join(folder, BOOK_FILE))
        if isinstance(value, dict):
            if value.get("id") != book_id:
                value["id"] = book_id   # a copied folder answers to its own name
            return value, where
        chapters = os.path.join(folder, CHAPTERS_DIR)
        if not os.path.isdir(chapters):
            return None, where
        order = sorted(
            name[:-5] for name in os.listdir(chapters)
            if name.endswith(".html") and not name.startswith(".")
        )
        stamp = self.stamp()
        return {
            "id": book_id, "title": "Untitled", "subtitle": "", "series": "",
            "author": "Anonymous", "wordGoal": 0, "created": stamp,
            "modified": stamp, "chapterOrder": order,
            "tabNames": {"notes": "Notes", "outline": "Outline"},
        }, "rebuilt"

    # --------------------------------------------------------------- write

    def _change(self, action):
        """Read the library fresh, apply one change, write it."""
        self.load()
        result = action(self.data)
        os.makedirs(self.dir, exist_ok=True)
        write_json(self.file, self.data)
        self.rebuilt = False
        return result

    def _shelf(self, data, shelf_id):
        for shelf in data.get("shelves", []):
            if isinstance(shelf, dict) and shelf.get("id") == shelf_id:
                return shelf
        raise NeoError("THAT SHELF IS GONE")

    def new_shelf(self, name):
        name = name.strip()
        if not name:
            raise NeoError("A SHELF NEEDS A NAME")

        def add(data):
            taken = {s.get("id") for s in data["shelves"] if isinstance(s, dict)}
            shelf_id = self.new_id("shelf-", "", 0)
            while shelf_id in taken:
                shelf_id = self.new_id("shelf-", "", 2)
            shelf = {"id": shelf_id, "name": name, "bookIds": []}
            authors = data.get("authors")
            if isinstance(authors, list) and authors and isinstance(authors[0], dict):
                current = data.get("currentAuthorId")
                ids = [a.get("id") for a in authors if isinstance(a, dict)]
                shelf["authorId"] = current if current in ids else ids[0]
            data["shelves"].append(shelf)
            return shelf_id

        return self._change(add)

    def rename_shelf(self, shelf_id, name):
        name = name.strip()
        if not name:
            raise NeoError("A SHELF NEEDS A NAME")
        self._change(lambda data: self._shelf(data, shelf_id).__setitem__("name", name))

    def move_book(self, book_id, shelf_id):
        def move(data):
            target = self._shelf(data, shelf_id)
            if target.get("binding"):
                raise NeoError("THAT SHELF IS BOUND INTO ONE BOOK - MOVE IT IN NEO")
            for shelf in data["shelves"]:
                if isinstance(shelf, dict) and isinstance(shelf.get("bookIds"), list):
                    shelf["bookIds"] = [b for b in shelf["bookIds"] if b != book_id]
            if not isinstance(target.get("bookIds"), list):
                target["bookIds"] = []
            target["bookIds"].append(book_id)

        self._change(move)

    def create_book(self, title, author, shelf_id=None):
        """Make a book as NEO's ``book:create`` does, with one empty chapter,
        and put it on a shelf. Returns the book id."""
        title = " ".join(title.split())
        author = " ".join(author.split())
        self.load(create=True)
        os.makedirs(self.dir, exist_ok=True)
        readable = slug(title)
        while True:
            book_id = "book-" + (readable + "-" if readable else "") + \
                self.new_id("", "-", 5)
            folder = os.path.join(self.dir, book_id)
            if not os.path.exists(folder):
                break
        os.makedirs(os.path.join(folder, CHAPTERS_DIR))
        stamp = self.stamp()
        defaults = self.data.get("tabDefaults")
        defaults = defaults if isinstance(defaults, dict) else {}
        chapter_id = self.new_id("ch-", "-", 4)
        meta = {
            "id": book_id,
            "title": title or "Untitled",
            "subtitle": "",
            "series": "",
            "author": author or "Anonymous",
            "wordGoal": 0,
            "created": stamp,
            "modified": stamp,
            "chapterOrder": [chapter_id],
            "tabNames": {
                "notes": defaults.get("notes") or "Notes",
                "outline": defaults.get("outline") or "Outline",
            },
        }
        _write_text(os.path.join(folder, CHAPTERS_DIR, chapter_id + ".html"), EMPTY_CHAPTER)
        _write_text(os.path.join(folder, "notes.html"), "")
        _write_text(os.path.join(folder, "outline.html"), "")
        write_json(os.path.join(folder, "darlings.json"), [])
        write_json(os.path.join(folder, "stickies.json"), [])
        write_json(os.path.join(folder, BOOK_FILE), meta)

        def shelve(data):
            shelf = None
            if shelf_id is not None:
                shelf = self._shelf(data, shelf_id)
            else:
                for candidate in data["shelves"]:
                    if isinstance(candidate, dict) and not candidate.get("binding"):
                        shelf = candidate
                        break
            if shelf is None:
                shelf = {"id": "shelf-1", "name": "Works in Progress", "bookIds": []}
                data["shelves"].append(shelf)
            if not isinstance(shelf.get("bookIds"), list):
                shelf["bookIds"] = []
            shelf["bookIds"].append(book_id)
            if author and not self.author_default():
                data["authorName"] = author

        self._change(shelve)
        return book_id

    def open_book(self, book_id):
        return Book(self, book_id)


# --------------------------------------------------------------------- book


def kind_of(meta, chapter_id):
    kinds = meta.get("chapterKinds")
    kind = kinds.get(chapter_id) if isinstance(kinds, dict) else None
    if kind in CHAPTER_KINDS:
        return kind
    # NEO 1.0 kept a prologue and an epilogue as roles of the first and last
    # chapters; a book not opened in NEO since still reads that way.
    order = meta.get("chapterOrder") or []
    if len(order) >= 2:
        if meta.get("prologue") == chapter_id and order[0] == chapter_id:
            return "prologue"
        if meta.get("epilogue") == chapter_id and order[-1] == chapter_id:
            return "epilogue"
    return "chapter"


def kind_count(meta, chapter_id, kind):
    count = 0
    for other in meta.get("chapterOrder") or []:
        other_kind = kind_of(meta, other)
        if other_kind == kind:
            count += 1
        elif kind == "chapter" and other_kind == "part" and meta.get("restartNumbering"):
            count = 0
        if other == chapter_id:
            break
    return count


def chapter_name(meta, chapter_id):
    """What NEO calls an entry: Chapter 3, Part II, Prologue, or its title."""
    kind = kind_of(meta, chapter_id)
    if kind == "chapter":
        return "Chapter %d" % kind_count(meta, chapter_id, "chapter")
    if kind == "part":
        return "Part %s" % roman(kind_count(meta, chapter_id, "part"))
    if kind == "unnumbered":
        return chapter_title(meta, chapter_id) or "Untitled"
    return KIND_NAMES.get(kind, kind)


def chapter_title(meta, chapter_id):
    titles = meta.get("chapterTitles")
    title = titles.get(chapter_id) if isinstance(titles, dict) else ""
    return title.strip() if isinstance(title, str) else ""


def chapter_mark(meta, chapter_id):
    kind = kind_of(meta, chapter_id)
    if kind == "chapter":
        return str(kind_count(meta, chapter_id, "chapter"))
    if kind == "part":
        return roman(kind_count(meta, chapter_id, "part"))
    return "*"


class Book:
    """One open book: its ``book.json`` and what the deck knows of its files."""

    def __init__(self, library, book_id):
        self.library = library
        self.id = book_id
        self.dir = library.book_dir(book_id)
        meta, where = library.read_meta(book_id)
        if meta is None:
            raise NeoError("THAT BOOK CANNOT BE READ")
        order = meta.get("chapterOrder")
        if not isinstance(order, list) or not all(isinstance(c, str) for c in order):
            raise NeoError("BOOK.JSON HAS NO CHAPTER LIST")
        if not all(valid_name(c) for c in order):
            raise NeoError("BOOK.JSON NAMES A CHAPTER THAT IS NOT A FILE NAME")
        self.meta = meta
        self.source = where
        self._disk_meta = copy.deepcopy(meta) if where == "file" else None
        self._dirty = set(meta) if where != "file" else set()
        self._seen = set(order)
        self._known = {}        # chapter id -> text last read from / written to the card
        self._parsed = {}       # chapter id -> (text, neohtml.Chapter)
        self._day_seen = None
        self.sigils = neohtml.Sigils()
        self.twins = []         # chapters made from another device's versions

    # ---------------------------------------------------------- inspection

    @property
    def order(self):
        return self.meta["chapterOrder"]

    @property
    def title(self):
        title = self.meta.get("title")
        return title if isinstance(title, str) and title else "Untitled"

    @property
    def is_script(self):
        return self.meta.get("format") == "screenplay"

    @property
    def word_goal(self):
        goal = self.meta.get("wordGoal")
        return int(goal) if _is_number(goal) and goal > 0 else 0

    def kind(self, chapter_id):
        return kind_of(self.meta, chapter_id)

    def is_story(self, chapter_id):
        return self.kind(chapter_id) in STORY_KINDS

    def name(self, chapter_id):
        return chapter_name(self.meta, chapter_id)

    def chapter_title(self, chapter_id):
        return chapter_title(self.meta, chapter_id)

    def mark(self, chapter_id):
        return chapter_mark(self.meta, chapter_id)

    def heading(self, chapter_id):
        """Name and title together: ``Chapter 3 - The Arrival``."""
        name = self.name(chapter_id)
        title = self.chapter_title(chapter_id)
        if self.kind(chapter_id) == "unnumbered" or not title:
            return name
        return "%s - %s" % (name, title)

    # ------------------------------------------------------------ chapters

    def chapter_path(self, chapter_id):
        if not valid_name(chapter_id):
            raise NeoError("BAD CHAPTER NAME")
        return os.path.join(self.dir, CHAPTERS_DIR, chapter_id + ".html")

    def read_chapter(self, chapter_id):
        """The chapter file's text ('' when there is no file, as in NEO)."""
        text = _read_text(self.chapter_path(chapter_id))
        self._known[chapter_id] = text
        return text or ""

    def known(self, chapter_id):
        if chapter_id not in self._known:
            self.read_chapter(chapter_id)
        return self._known[chapter_id] or ""

    def parsed(self, chapter_id, refresh=False):
        """The chapter as lines (cached on its text)."""
        if refresh or chapter_id not in self._known:
            self.read_chapter(chapter_id)
        text = self._known[chapter_id] or ""
        cached = self._parsed.get(chapter_id)
        if cached is None or cached[0] != text:
            cached = (text, neohtml.parse_chapter(text, self.sigils))
            self._parsed[chapter_id] = cached
        return cached[1]

    def chapter_words(self, chapter_id):
        chapter = self.parsed(chapter_id)
        cached = getattr(chapter, "word_count", None)
        if cached is None:
            cached = neohtml.count_lines(chapter.lines, self.sigils)
            chapter.word_count = cached
        return cached

    def story_words(self, live=None):
        """Words in the story (the pages a book carries do not count).
        ``live`` maps a chapter id to a count that overrides the card's."""
        total = 0
        for chapter_id in self.order:
            if not self.is_story(chapter_id):
                continue
            if live and chapter_id in live:
                total += live[chapter_id]
            else:
                total += self.chapter_words(chapter_id)
        return total

    def write_chapter(self, chapter_id, text):
        """Write a chapter if its text changed. Returns True when it wrote.

        If the card holds a version the deck has never seen, with words the
        new text lacks, that version is kept as the chapter after this one.
        """
        path = self.chapter_path(chapter_id)
        current = _read_text(path)
        if current == text:
            self._known[chapter_id] = text
            return False
        known = self._known.get(chapter_id, current)
        if current is not None and current != known and has_words(current) \
                and words_beyond(current, text) \
                and not any(self._known.get(c) == current for c in self.order if c != chapter_id):
            self._keep_twin(chapter_id, current)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        _write_text(path, text)
        self._known[chapter_id] = text
        return True

    def _keep_twin(self, chapter_id, text):
        twin = self._new_chapter_id()
        _write_text(self.chapter_path(twin), text)
        self._known[twin] = text
        order = self.order
        at = order.index(chapter_id) + 1 if chapter_id in order else len(order)
        order.insert(at, twin)
        self._seen.add(twin)
        titles = self._dict("chapterTitles")
        titles[twin] = (self.chapter_title(chapter_id) + " from other device").strip()
        self._dirty.update(("chapterOrder", "chapterTitles"))
        self.twins.append(twin)

    def _new_chapter_id(self):
        while True:
            chapter_id = self.library.new_id("ch-", "-", 4)
            if chapter_id not in self._seen and not os.path.exists(self.chapter_path(chapter_id)):
                return chapter_id

    def create_chapter(self, at, text=EMPTY_CHAPTER, kind=None):
        """A new chapter at index ``at``. The file is on the card before
        ``book.json`` names it."""
        chapter_id = self._new_chapter_id()
        os.makedirs(os.path.join(self.dir, CHAPTERS_DIR), exist_ok=True)
        _write_text(self.chapter_path(chapter_id), text)
        self._known[chapter_id] = text
        self.order.insert(max(0, min(at, len(self.order))), chapter_id)
        self._seen.add(chapter_id)
        self._dirty.add("chapterOrder")
        if kind and kind != "chapter":
            self.set_kind(chapter_id, kind)
        self.save_meta()
        return chapter_id

    def story_end(self):
        """Where a new chapter goes: after the last chapter, before an
        epilogue and the pages at the back."""
        kinds = [self.kind(c) for c in self.order]
        for index in range(len(kinds) - 1, -1, -1):
            if kinds[index] == "chapter":
                return index + 1
        at = len(kinds)
        while at > 0 and kinds[at - 1] in BACK_KINDS:
            at -= 1
        return at

    def split_chapter(self, chapter_id, head, tail):
        """Everything in ``tail`` becomes the next chapter. Written so that a
        power cut can duplicate text between the two chapters but never lose
        any: the new file, then ``book.json``, then the shortened chapter."""
        new_id = self.create_chapter(self.order.index(chapter_id) + 1, tail or EMPTY_CHAPTER)
        self.write_chapter(chapter_id, head or EMPTY_CHAPTER)
        return new_id

    def _forget(self, chapter_id, keep_title=False):
        for key in ("sectionNotes", "chapterNotes", "chapterKinds") + \
                (() if keep_title else ("chapterTitles",)):
            table = self.meta.get(key)
            if isinstance(table, dict) and chapter_id in table:
                del table[chapter_id]
                self._dirty.add(key)
        self.meta["chapterOrder"] = [c for c in self.order if c != chapter_id]
        removed = self.meta.get("removedChapters")
        removed = [c for c in removed if isinstance(c, str)] if isinstance(removed, list) else []
        here = set(self.order)
        removed = [c for c in removed if c not in here]
        if chapter_id not in removed:
            removed.append(chapter_id)
        self.meta["removedChapters"] = removed[-REMOVED_LIMIT:]
        self._dirty.update(("chapterOrder", "removedChapters"))

    def _remove_file(self, chapter_id):
        try:
            os.remove(self.chapter_path(chapter_id))
        except OSError:
            pass
        self._known.pop(chapter_id, None)
        self._parsed.pop(chapter_id, None)

    def delete_empty_chapter(self, chapter_id):
        """Take an empty chapter out of the book (NEO: Backspace in an empty
        chapter). Refuses a chapter with anything in it."""
        if len(self.order) < 2:
            raise NeoError("A BOOK KEEPS AT LEAST ONE CHAPTER")
        if has_words(self.known(chapter_id)) or has_words(_read_text(self.chapter_path(chapter_id))):
            raise NeoError("THAT CHAPTER IS NOT EMPTY")
        self._forget(chapter_id, keep_title=True)
        stickies = self.read_list("stickies")
        kept = [s for s in stickies if not (isinstance(s, dict) and s.get("chapterId") == chapter_id)]
        if len(kept) != len(stickies):
            self.write_list("stickies", kept)
        self.save_meta()   # book.json lets go of the chapter before its file goes
        self._remove_file(chapter_id)

    def merge_into_previous(self, chapter_id, text):
        """Join a chapter onto the end of the one before it (NEO: Backspace at
        the very start of a chapter). ``text`` is the chapter's current text.
        Returns the id of the chapter that now holds both."""
        index = self.order.index(chapter_id)
        if index <= 0:
            raise NeoError("THERE IS NO CHAPTER BEFORE THIS ONE")
        previous = self.order[index - 1]
        if not (self.is_story(chapter_id) and self.is_story(previous)):
            raise NeoError("ONLY STORY RUNS INTO STORY")
        joined = self.read_chapter(previous) + text
        # In the order that cannot lose a word: the chapter above with both
        # texts, then book.json without this chapter, and only then its file.
        self.write_chapter(previous, joined)
        for name in ("stickies", "darlings"):
            entries = self.read_list(name)
            changed = False
            for entry in entries:
                if isinstance(entry, dict) and entry.get("chapterId") == chapter_id:
                    entry["chapterId"] = previous
                    changed = True
            if changed:
                self.write_list(name, entries)
        theirs = _read_text(os.path.join(self.dir, "notes-%s.html" % chapter_id))
        if theirs and has_words(theirs):
            notes_path = os.path.join(self.dir, "notes-%s.html" % previous)
            _write_text(notes_path, (_read_text(notes_path) or "") + theirs)
        notes = self.meta.get("sectionNotes")
        if isinstance(notes, dict) and isinstance(notes.get(chapter_id), list):
            mine = notes.get(previous) if isinstance(notes.get(previous), list) else []
            notes[previous] = list(mine) + list(notes[chapter_id])
            self._dirty.add("sectionNotes")
        self._forget(chapter_id)
        self.save_meta()
        self._remove_file(chapter_id)
        return previous

    def move_chapter(self, chapter_id, to_index):
        order = self.order
        order.remove(chapter_id)
        order.insert(max(0, min(to_index, len(order))), chapter_id)
        self._dirty.add("chapterOrder")

    # ------------------------------------------------------------ metadata

    def _dict(self, key):
        table = self.meta.get(key)
        if not isinstance(table, dict):
            table = {}
            self.meta[key] = table
        return table

    def set_title(self, title):
        self.meta["title"] = " ".join(title.split()) or "Untitled"
        self._dirty.add("title")

    def set_word_goal(self, goal):
        self.meta["wordGoal"] = max(0, int(goal))
        self._dirty.add("wordGoal")

    def set_chapter_title(self, chapter_id, title):
        self._dict("chapterTitles")[chapter_id] = " ".join(title.split())
        self._dirty.add("chapterTitles")

    def set_kind(self, chapter_id, kind):
        if kind not in CHAPTER_KINDS:
            raise NeoError("NOT A KIND OF PAGE")
        kinds = self._dict("chapterKinds")
        if kind == "chapter":
            kinds.pop(chapter_id, None)
        else:
            kinds[chapter_id] = kind
        self._dirty.add("chapterKinds")

    def chapter_note(self, chapter_id):
        notes = self.meta.get("chapterNotes")
        note = notes.get(chapter_id) if isinstance(notes, dict) else ""
        return note if isinstance(note, str) else ""

    def set_chapter_note(self, chapter_id, text):
        self._dict("chapterNotes")[chapter_id] = text.strip()
        self._dirty.add("chapterNotes")

    def section_notes(self, chapter_id):
        notes = self.meta.get("sectionNotes")
        entries = notes.get(chapter_id) if isinstance(notes, dict) else None
        if not isinstance(entries, list):
            return []
        return [e for e in entries if isinstance(e, dict) and isinstance(e.get("id"), str)]

    def section_note(self, chapter_id, sec_ids):
        """The first outline note among ``sec_ids`` that this chapter has."""
        for entry in self.section_notes(chapter_id):
            if entry["id"] in sec_ids:
                return entry
        return None

    def set_section_note(self, chapter_id, sec_id, text, scene_ids=None):
        """Store a scene's note in ``book.json`` the way NEO's outline does.
        ``scene_ids`` is the order the chapter's scenes stand in, so the notes
        keep that order (NEO's ``orderSectionNotes``)."""
        table = self._dict("sectionNotes")
        entries = table.get(chapter_id)
        if not isinstance(entries, list):
            entries = []
        for entry in entries:
            if isinstance(entry, dict) and entry.get("id") == sec_id:
                entry["text"] = text
                break
        else:
            entries.append({"id": sec_id, "text": text})
        if scene_ids:
            placed = []
            for scene_id in scene_ids:
                for entry in entries:
                    if isinstance(entry, dict) and entry.get("id") == scene_id and entry not in placed:
                        placed.append(entry)
            entries = placed + [e for e in entries if e not in placed]
        table[chapter_id] = entries
        self._dirty.add("sectionNotes")

    def new_section_id(self):
        return self.library.new_id("sec-", "", 3)

    def note_words(self, total):
        """Remember the story's word count for the shelf's progress bar."""
        if self.meta.get("wordCount") != total:
            self.meta["wordCount"] = total
            self._dirty.add("wordCount")

    def words_from_disk(self, total):
        """The count just read from the card is not today's writing."""
        self._day_seen = total

    def track_day(self, day, total):
        """Move ``dailyCounts[day]`` by what was typed since the last call,
        with NEO's own arithmetic. Call only with a date the writer trusts."""
        counts = self._dict("dailyCounts")
        before = counts.get(day)
        if not isinstance(before, dict) and self._day_seen is not None:
            # NEO starts the day's entry when the book opens; the deck starts
            # it at the first save, from the count it opened with.
            before = {"start": self._day_seen, "end": self._day_seen}
        after = next_day_count(before, total, self._day_seen)
        self._day_seen = total
        if after != counts.get(day):
            counts[day] = after
            self._dirty.add("dailyCounts")

    @property
    def meta_dirty(self):
        return bool(self._dirty)

    def save_meta(self):
        """Write ``book.json`` if the deck changed anything in it.

        When the file on the card is not the one the deck last read or wrote,
        another device saved it: that version is the base, the keys the deck
        changed go onto it, and a chapter it added is kept in the order.
        """
        if not self._dirty:
            return False
        path = os.path.join(self.dir, BOOK_FILE)
        disk, where = read_json(path)
        if isinstance(disk, dict) and where == "file" and disk != self._disk_meta:
            ours = self.meta
            merged = disk
            theirs = disk.get("chapterOrder")
            theirs = list(theirs) if isinstance(theirs, list) else []
            for key in self._dirty:
                if key == "modified":
                    continue
                if key in ours:
                    merged[key] = ours[key]
                else:
                    merged.pop(key, None)
            if "chapterOrder" in self._dirty:
                # A chapter the other device added, which the deck never held
                # and did not remove, stays in the book after its neighbour.
                order = list(ours["chapterOrder"])
                removed = ours.get("removedChapters")
                removed = set(c for c in removed if isinstance(c, str)) if isinstance(removed, list) else set()
                for position, chapter_id in enumerate(theirs):
                    if not isinstance(chapter_id, str) or chapter_id in self._seen                             or chapter_id in removed or not valid_name(chapter_id):
                        continue
                    before = theirs[position - 1] if position else None
                    at = order.index(before) + 1 if before in order else len(order)
                    order.insert(at, chapter_id)
                merged["chapterOrder"] = order
            if not isinstance(merged.get("chapterOrder"), list):
                merged["chapterOrder"] = list(ours["chapterOrder"])
            merged["id"] = self.id
            self.meta = merged
            self._seen.update(c for c in merged["chapterOrder"] if isinstance(c, str))
        self.meta["modified"] = self.library.stamp()
        os.makedirs(self.dir, exist_ok=True)
        write_json(path, self.meta)
        self._disk_meta = copy.deepcopy(self.meta)
        self._dirty = set()
        return True

    # ------------------------------------------------------------ sidecars

    def read_list(self, name):
        """``darlings`` or ``stickies``: the list in ``<name>.json``."""
        value, _where = read_json(os.path.join(self.dir, name + ".json"))
        return value if isinstance(value, list) else []

    def write_list(self, name, entries):
        write_json(os.path.join(self.dir, name + ".json"), entries)


def summary(library, book_id):
    """What the shelf shows for a book, from ``book.json`` alone."""
    try:
        meta, where = library.read_meta(book_id)
    except NeoError:
        meta, where = None, "unreadable"
    if not isinstance(meta, dict):
        return {"id": book_id, "title": book_id, "author": "", "words": 0,
                "goal": 0, "ok": False, "script": False, "chapters": 0}
    title = meta.get("title")
    count = meta.get("wordCount")
    goal = meta.get("wordGoal")
    order = meta.get("chapterOrder")
    return {
        "id": book_id,
        "title": title if isinstance(title, str) and title else "Untitled",
        "author": meta.get("author") if isinstance(meta.get("author"), str) else "",
        "words": int(count) if _is_number(count) and count > 0 else 0,
        "goal": int(goal) if _is_number(goal) and goal > 0 else 0,
        "ok": isinstance(order, list),
        "script": meta.get("format") == "screenplay",
        "chapters": len(order) if isinstance(order, list) else 0,
    }

