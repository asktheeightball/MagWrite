"""Book mode: a NEO library on the bookshelf, a chapter in the editor.

A mixin for :class:`writerdeck.app.App`, kept apart only for size. It is the
same pure state machine: key names in, rows of styled text out, no curses. The
files are ``neolib``'s business and the chapter markup is ``neohtml``'s.

While a chapter is open ``App.book`` is the open :class:`neolib.Book`,
``App.editor`` holds the chapter as one line per paragraph (see ``neohtml``),
and ``App.doc_id`` is ``None``: the Markdown documents and the journal are not
touched by anything here.

NEO's Enter rule, as ``app/typing.js`` (``handleEnter``) has it: Enter is a new
paragraph; Enter on the empty paragraph that leaves is a scene break (``***``);
Enter on the empty paragraph under a scene break ends the chapter there and
starts the next. In the middle of text the same three presses split the
paragraph, set a break above the second half, and send the second half on into
a new chapter. Backspace walks it back: under a break it removes the break; at
the very start of a chapter it joins the chapter to the one before.
"""

import datetime
import re

from . import goals as goals_module, neohtml, neolib, storage, typo
from .buffer import Editor
from .neolib import NeoError
from .storage import LibraryError
from .ui import (
    BOLD, BOLD_REVERSE, DIM, NORMAL, REVERSE, TRIM_REVERSE, display, fit,
    fit_status, segments,
)

MODE_SHELF = "shelf"
MODE_OUTLINE = "outline"
MODE_DARLINGS = "darlings"
ANCHOR = 60     # characters of text NEO keeps on each side of a Darling's place

LOOKS = {"text": NORMAL, "strong": BOLD, "quiet": DIM}
MARKED = {"text": REVERSE, "strong": BOLD_REVERSE, "quiet": REVERSE}
EM_SPACE = "\u2003"

BOOK_HELP = (
    ("", ""),
    ("BOOKS", ""),
    ("ALT+L", "bookshelf"),
    ("ALT+O", "outline: chapters and scenes"),
    ("ALT+, / ALT+.", "previous / next chapter"),
    ("ALT+N", "new chapter after this one"),
    ("ALT+R", "chapter title"),
    ("ALT+W", "word goal for the book"),
    ("ALT+Y / ALT+U", "poetry / flush paragraph"),
    ("ALT+C", "cut this paragraph to Darlings"),
    ("ALT+M", "mark: ALT+C then cuts from here"),
    ("ALT+A", "Darlings: look, and put one back"),
    ("ALT+S", "timed word sprint (again stops it)"),
    ("ENTER x1 x2 x3", "paragraph / scene break / new chapter"),
    ("BKSP UNDER ***", "removes the scene break"),
    ("BKSP AT THE TOP", "joins the chapter to the one before"),
    ("*word*", "italic   **word** bold"),
    ("-- ... \" '", "dash, ellipsis, curly quotes"),
)


def book_status_line(cols, name, chapter_words, book_words, book_goal, session,
                     done, target, goal_mode, date_label, save_state, extra="",
                     blocks=False):
    """The status line while a chapter is open: richest variant that fits."""
    words = goals_module.counter(chapter_words) + " WORDS"
    count = "%dW" % chapter_words
    net = "%+d" % session
    if book_goal > 0:
        percent = "%d%%" % min(999, (book_words * 100) // book_goal)
        long_book = "BOOK %d/%d %s" % (book_words, book_goal, percent)
        mid_book = "BOOK %d/%d" % (book_words, book_goal)
        short_book = percent
    else:
        long_book = mid_book = "BOOK %dW" % book_words
        short_book = ""
    variants = []
    if extra:
        variants.append([words, mid_book, extra, save_state])
        variants.append([count, mid_book, extra, save_state])
        variants.append([count, extra, save_state])
        variants.append([extra, save_state])
    elif target > 0:
        mark = " *" if done >= target else ""
        ratio = "%d/%d%s" % (done, target, mark)
        meter = "%s %s" % (goals_module.meter(done, target, 6, blocks), ratio)
        variants.append([
            words, long_book, net + " SESSION", "%s %s" % (goal_mode.upper(), ratio),
            date_label, save_state,
        ])
        variants.append([words, long_book, net, meter, save_state])
        variants.append([words, mid_book, net, meter, save_state])
        variants.append([words, mid_book, meter, save_state])
        variants.append([count, long_book, net, ratio, save_state])
        variants.append([count, mid_book, net, ratio, save_state])
        variants.append([count, mid_book, ratio, save_state])
        variants.append([(count + " " + short_book).strip(), ratio, save_state])
        variants.append([count, ratio, save_state])
    else:
        variants.append([words, long_book, net + " SESSION", date_label, save_state])
        variants.append([words, mid_book, net, save_state])
        variants.append([count, mid_book, net, save_state])
        variants.append([(count + " " + short_book).strip(), save_state])
    variants.append([count, save_state])
    variants.append([save_state])
    return fit_status(cols, name, variants, save_state, keep=8 if cols < 60 else 16)


def goal_bar(done, goal, width, blocks=False):
    if goal <= 0 or width < 1:
        return ""
    return goals_module.meter(done, goal, width, blocks)


def _plain_before(text):
    """A line's text before the cursor as NEO's typing rules would read it."""
    return re.sub(r"\\?\*", "", neohtml.SIGIL_RE.sub("", text))


class BookMode:
    """Everything the shell does with a NEO library."""

    def _book_init(self, root):
        self.neo = neolib.NeoLibrary(root, now=self._deck_epoch)
        self.book = None
        self.chapter_id = None
        self.chapter = None
        self.read_only = ""          # why the open chapter cannot be edited
        self.enter_run = 0
        self._smart = None           # (row, column, length, literal) for Backspace
        self._goal_book = None
        self._twins_told = 0
        self.shelf_rows = []
        self.shelf_note = ""
        self.shelf_index = 0
        self.outline_rows = []
        self.outline_index = 0
        self.outline_undo = None
        self.mark = None             # row where a selection of paragraphs starts
        self._mark_revision = 0
        self.darling_rows = []
        self.darling_index = 0
        self.sprint = None

    def _deck_epoch(self):
        return self.clock.epoch() if self.clock is not None else self._now()

    # ============================================================ identity

    @property
    def in_book(self):
        return self.book is not None

    def _goal_key(self):
        return "neo:" + self.book.id

    def _place_key(self, chapter_id=None):
        return "neo:%s/%s" % (self.book.id, chapter_id or self.chapter_id)

    def _book_history_id(self):
        """Where this chapter's snapshots are kept under the history folder."""
        return "%s/%s/chapters/%s%s" % (
            neolib.LIBRARY_DIR, self.book.id, self.chapter_id, storage.EXTENSION,
        )

    def _book_heading(self):
        return self.book.heading(self.chapter_id)

    def _book_text(self):
        """The open chapter as it would be written to the card."""
        return neohtml.serialize(self.editor.lines, self.book.sigils, self.chapter)

    def _book_words(self):
        """Words in the story, counting the open chapter as it stands now."""
        return self.book.story_words({self.chapter_id: self.word_count()})

    def _writing_day(self):
        """NEO's writing day: the date, rolled back before ``dayEndsAt``."""
        moment = self.clock.now()
        ends = (self.neo.data or {}).get("dayEndsAt")
        if isinstance(ends, (int, float)) and not isinstance(ends, bool) and moment.hour < ends:
            return (moment.date() - datetime.timedelta(days=1)).isoformat()
        return moment.date().isoformat()

    # ============================================================ open/save

    def _book_resume(self):
        """At start: go back into the book the last session was in."""
        place = self.state.get("book")
        if not isinstance(place, dict) or not isinstance(place.get("id"), str):
            return False
        try:
            self.neo.load()
            book = self.neo.open_book(place["id"])
            if book.is_script or not book.order:
                return False
            chapter_id = place.get("chapter")
            if chapter_id not in book.order:
                chapter_id = self._first_chapter(book)
            self._show_chapter(book, chapter_id)
            return True
        except (NeoError, OSError, ValueError):
            self.book = None
            return False

    @staticmethod
    def _first_chapter(book):
        for chapter_id in book.order:
            if book.is_story(chapter_id):
                return chapter_id
        return book.order[0]

    def _open_book(self, book_id):
        """Close what is open and start editing a book. Returns True if it did."""
        if self.book is not None and self.book.id == book_id:
            self._enter("edit")
            return True
        try:
            book = self.neo.open_book(book_id)
        except (NeoError, OSError, ValueError) as error:
            self._say("CANNOT OPEN: " + self._reason(error), error=True)
            return False
        if book.is_script:
            self._say("THAT IS A SCREENPLAY - THE DECK ONLY EDITS BOOKS", error=True)
            return False
        if not self._close_current():
            self._say("SAVE FAILED (%s) - STAYING HERE" % self.save_error, error=True)
            return False
        try:
            if not book.order:
                book.create_chapter(0)
            places = self.state.get("book_places")
            wanted = places.get(book_id) if isinstance(places, dict) else None
            if wanted not in book.order:
                position = book.meta.get("lastPosition")
                wanted = position.get("chapterId") if isinstance(position, dict) else None
            if wanted not in book.order:
                wanted = self._first_chapter(book)
            self._show_chapter(book, wanted)
        except (NeoError, OSError) as error:
            self._say("CANNOT OPEN: " + self._reason(error), error=True)
            return False
        self._save_state()
        self._enter("edit")
        self._say(self._book_heading().upper())
        return True

    @staticmethod
    def _reason(error):
        if isinstance(error, (NeoError, LibraryError)):
            return str(error)
        return storage._reason(error)

    def _show_chapter(self, book, chapter_id, cursor=None):
        """Put a chapter in the editor. Raises on a read failure."""
        chapter = book.parsed(chapter_id, refresh=True)
        self.layout.set_indent(self._indent_for(book, chapter_id))
        key = "neo:%s/%s" % (book.id, chapter_id)
        if cursor is None:
            cursor = self.state["cursors"].get(key)
        if not (isinstance(cursor, (list, tuple)) and len(cursor) == 2):
            cursor = (0, 0)
        text = "\n".join(chapter.lines)
        try:
            editor = Editor(self.layout, text, cursor[0], cursor[1])
        except (TypeError, ValueError):
            editor = Editor(self.layout, text, 0, 0)
        self.book = book
        self.chapter_id = chapter_id
        self.chapter = chapter
        self.editor = editor
        self.doc_id = None
        self.read_only = ""
        if chapter.readonly:
            self.read_only = "READ ONLY: " + (chapter.problems[0] if chapter.problems else "UNSAFE MARKUP").upper()
        elif book.kind(chapter_id) == "contents":
            self.read_only = "READ ONLY: NEO BUILDS THE CONTENTS PAGE"
        self.saved_revision = editor.revision
        self.snapshot_revision = editor.revision
        self.first_dirty_at = None
        self.save_error = None
        self.last_snapshot_at = self._mono()
        self.top = 0
        self.enter_run = 0
        self._smart = None
        self.mark = None
        self.state["book"] = {"id": book.id, "chapter": chapter_id}
        if not isinstance(self.state.get("book_places"), dict):
            self.state["book_places"] = {}
        self.state["book_places"][book.id] = chapter_id
        if self._goal_book != book.id:
            # What the book holds is not today's writing: the tallies start
            # from here, as NEO's do when a book opens.
            total = self._book_words()
            self.goals.open(self._goal_key(), total)
            book.words_from_disk(total)
            self._goal_book = book.id
            self._twins_told = len(book.twins)
        if chapter.source:
            self._snapshot()

    def _leave_book(self):
        """Forget the open book (its text is already saved by the caller)."""
        self.layout.set_indent(None)
        self.book = None
        self.chapter_id = None
        self.chapter = None
        self.read_only = ""
        self._goal_book = None
        self.mark = None
        self.sprint = None
        self.state["book"] = None

    def _indent_for(self, book, chapter_id):
        """How far the first row of each paragraph of a chapter is set in:
        prose in the story is indented, as a printed book's is. Poetry, flush
        paragraphs, scene breaks and what NEO keeps as it is are not."""
        cells = int(self.config["paragraph_indent"])
        if cells <= 0 or not book.is_story(chapter_id):
            return None
        sigils = book.sigils

        def indent_of(line):
            if not line:
                return cells
            if neohtml.is_scene_break(line, sigils) or neohtml.block_info(line, sigils):
                return 0
            info = sigils.info(line[0])
            return 0 if info and info["kind"] == "para" else cells

        return indent_of

    def _book_store_cursor(self):
        self.state["cursors"][self._place_key()] = [self.editor.row, self.editor.column]

    def _book_save(self):
        """Write the open chapter if it changed, then ``book.json`` if the
        count or anything else in it moved. Raises ``OSError``/``NeoError``."""
        book = self.book
        if not self.read_only:
            book.write_chapter(self.chapter_id, self._book_text())
        total = self._book_words()
        book.note_words(total)
        if self.clock.confirmed:
            # NEO's daily tally is only touched on a date the writer has
            # confirmed: the deck has no clock battery to trust.
            book.track_day(self._writing_day(), total)
        book.save_meta()
        self.goals.update(self._goal_key(), total, self.clock.iso())
        self._book_store_cursor()
        if len(book.twins) > self._twins_told:
            self._twins_told = len(book.twins)
            self._say(
                "THIS CHAPTER ALSO CHANGED ON ANOTHER DEVICE - THAT VERSION IS "
                "NOW THE CHAPTER AFTER IT", sticky=True,
            )

    def _book_emergency_save(self):
        try:
            self.book.write_chapter(self.chapter_id, self._book_text())
            return self.book.chapter_path(self.chapter_id)
        except Exception:
            return None

    def _book_restore(self, text):
        """Replace the editor's text with a snapshot's chapter HTML."""
        chapter = neohtml.parse_chapter(text, self.book.sigils)
        return self.editor.replace_all("\n".join(chapter.lines))

    def _reload_chapter(self):
        """Read the open chapter again from the card, keeping the cursor."""
        cursor = (self.editor.row, self.editor.column)
        self._show_chapter(self.book, self.chapter_id, cursor)

    def _go_chapter(self, chapter_id, cursor=None, announce=True):
        """Save the open chapter and open another of the same book."""
        if chapter_id == self.chapter_id and cursor is None:
            self._enter("edit")
            return True
        if not self._close_current():
            self._say("SAVE FAILED (%s) - STAYING ON THIS CHAPTER" % self.save_error, error=True)
            return False
        try:
            self._show_chapter(self.book, chapter_id, cursor)
        except (OSError, NeoError) as error:
            self._say("CANNOT OPEN: " + self._reason(error), error=True)
            return False
        self._save_state()
        self._enter("edit")
        if announce:
            self._say(self._book_heading().upper())
        return True

    # ============================================================ commands

    def cmd_bookshelf(self):
        self._load_shelf()
        books = [i for i, row in enumerate(self.shelf_rows) if row["type"] == "book"]
        self.shelf_index = books[0] if books else 0
        if self.book is not None:
            self._shelf_select("book", self.book.id)
        self._enter(MODE_SHELF)

    def cmd_outline(self):
        if not self._need_book():
            return
        if (self.dirty or self.save_error) and not self.save():
            self._say("SAVE FAILED: " + str(self.save_error), error=True)
            return
        self._load_outline()
        self.outline_index = 0
        for index, row in enumerate(self.outline_rows):
            if row["type"] == "chapter" and row["id"] == self.chapter_id:
                self.outline_index = index
        self._enter(MODE_OUTLINE)

    def _need_book(self):
        if self.book is None:
            self._say("OPEN A BOOK FIRST (ALT+L)")
            return False
        return True

    def cmd_previous_chapter(self):
        self._step_chapter(-1)

    def cmd_next_chapter(self):
        self._step_chapter(1)

    def _step_chapter(self, step):
        if not self._need_book():
            return
        order = self.book.order
        index = order.index(self.chapter_id) + step
        if not 0 <= index < len(order):
            self._say("NO CHAPTER THAT WAY" if step > 0 else "THIS IS THE FIRST CHAPTER")
            return
        self._go_chapter(order[index])

    def cmd_new_chapter(self):
        if not self._need_book():
            return
        if not self._close_current():
            self._say("SAVE FAILED (%s) - NO NEW CHAPTER" % self.save_error, error=True)
            return
        try:
            index = self.book.order.index(self.chapter_id) + 1
            new_id = self.book.create_chapter(index)
            self._show_chapter(self.book, new_id, (0, 0))
        except (OSError, NeoError) as error:
            self._say("CANNOT ADD A CHAPTER: " + self._reason(error), error=True)
            return
        self._save_state()
        self._enter("edit")
        self._say(self._book_heading().upper())

    def cmd_chapter_title(self, chapter_id=None):
        if not self._need_book():
            return
        chapter_id = chapter_id or self.chapter_id
        book = self.book

        def submit(text):
            book.set_chapter_title(chapter_id, text)
            book.save_meta()
            if self.mode == MODE_OUTLINE:
                self._load_outline()
            self._say(book.heading(chapter_id).upper())

        self._ask("CHAPTER TITLE", book.chapter_title(chapter_id),
                  "ENTER sets the title of %s. Empty for none." % book.name(chapter_id),
                  submit)

    def cmd_book_goal(self, book_id=None):
        if book_id is None and not self._need_book():
            return
        book_id = book_id or self.book.id

        def submit(text):
            text = text.strip().replace(",", "")
            if not text.isdigit() or int(text) > 10000000:
                raise ValueError("TYPE A NUMBER OF WORDS, 0 FOR NO GOAL")
            book = self._book_for(book_id)
            book.set_word_goal(int(text))
            book.save_meta()
            if self.mode == MODE_SHELF:
                self._load_shelf()
            self._say("BOOK GOAL: %d WORDS" % int(text) if int(text) else "BOOK GOAL OFF")

        current = neolib.summary(self.neo, book_id)["goal"]
        self._ask("BOOK WORD GOAL", str(current),
                  "Words for the whole book, e.g. 80000. 0 turns it off.", submit)

    def _book_for(self, book_id):
        """The open book when it is that one, else a fresh look at the card."""
        if self.book is not None and self.book.id == book_id:
            return self.book
        return self.neo.open_book(book_id)

    def cmd_poetry(self):
        self._toggle_paragraph(neohtml.POETRY_TAG, neohtml.POETRY, "POETRY")

    def cmd_flush(self):
        self._toggle_paragraph(neohtml.FLUSH_TAG, neohtml.FLUSH, "FLUSH")

    def _toggle_paragraph(self, tag, sigil, name):
        if not self._need_book() or self._refuse_read_only():
            return
        editor = self.editor
        line = editor.line
        sigils = self.book.sigils
        if neohtml.is_scene_break(line, sigils) or neohtml.block_info(line, sigils):
            self._say("NOT ON THIS LINE")
            return
        current = neohtml.para_tag(line, sigils)
        if current == tag:
            new, shift, word = line[1:], -1, "PROSE"
        elif current == "<p>":
            new, shift, word = sigil + line, 1, name
        elif current in (neohtml.POETRY_TAG, neohtml.FLUSH_TAG):
            new, shift, word = sigil + line[1:], 0, name
        else:
            self._say("THIS PARAGRAPH CARRIES FORMATTING FROM NEO - CHANGE IT THERE")
            return
        column = max(1 if shift >= 0 else 0, editor.column + shift)
        if editor.replace_lines(editor.row, 1, [new], (editor.row, column)):
            self._edited()
        self._say(word + " PARAGRAPH")

    def _refuse_read_only(self):
        if self.read_only:
            self._say(self.read_only)
            return True
        return False

    # ============================================================ typing

    def _book_edit_key(self, name):
        """Keys that mean something else in a chapter. True if handled."""
        if name == "enter":
            self.enter_run += 1
        else:
            self.enter_run = 0
        smart, self._smart = self._smart, None
        editor = self.editor
        if self.mark is not None and (editor.revision != self._mark_revision or name == "esc"):
            self.mark = None         # the mark does not outlive an edit
            if name == "esc":
                return True
        changes = (
            len(name) == 1 or name in (
                "enter", "tab", "backspace", "delete", "ctrl+d", "ctrl+w",
                "alt+backspace", "ctrl+k", "ctrl+z", "ctrl+y", "alt+z",
            )
        )
        if changes and self.read_only:
            if len(name) != 1 or name.isprintable():
                self._say(self.read_only)
            return True
        if len(name) == 1:
            if name.isprintable():
                self._book_type(name)
            return True
        if name == "enter":
            self._book_enter()
        elif name == "tab":
            self._past_sigil()
            editor.insert(EM_SPACE + EM_SPACE)   # NEO's Tab: two em spaces
        elif name == "backspace":
            self._book_backspace(smart)
        elif name in ("delete", "ctrl+d"):
            self._book_delete()
        elif name in ("ctrl+w", "alt+backspace"):
            self._book_delete_word()
        elif name == "ctrl+k":
            self._book_kill()
        elif name == "alt+l":
            self.cmd_bookshelf()
        elif name == "alt+o":
            self.cmd_outline()
        elif name == "alt+,":
            self.cmd_previous_chapter()
        elif name == "alt+.":
            self.cmd_next_chapter()
        elif name == "alt+n":
            self.cmd_new_chapter()
        elif name == "alt+r":
            self.cmd_chapter_title()
        elif name == "alt+w":
            self.cmd_book_goal()
        elif name == "alt+y":
            self.cmd_poetry()
        elif name == "alt+u":
            self.cmd_flush()
        elif name == "alt+c":
            self.cmd_darling()
        elif name == "alt+m":
            self.cmd_mark()
        elif name == "alt+a":
            self.cmd_darlings()
        elif name == "alt+s":
            self.cmd_sprint()
        else:
            return False
        return True

    def _past_sigil(self):
        """Typing at the very start of a paragraph that carries a tag goes
        after the tag's sigil, so the tag stays the paragraph's."""
        editor = self.editor
        if editor.column == 0 and self._para_sigil(editor.line):
            editor.place(editor.row, 1)

    def _book_type(self, char):
        editor = self.editor
        self._past_sigil()
        if self.config["smart_typography"] and char in "-.\"'":
            raw = editor.line[:editor.column]
            if char in "\"'":
                swap = typo.smart_key(char, _plain_before(raw))
            else:
                swap = typo.smart_key(char, raw)
            if swap:
                count, text = swap
                literal = typo.literal_for(char, raw[len(raw) - count:] if count else "")
                editor.replace_before(count, text)
                self._smart = (editor.row, editor.column, len(text), literal)
                return
        editor.insert(char)

    def _protected(self, text):
        """Why ``text`` cannot be deleted from the page, or ''."""
        if not neohtml.SIGIL_RE.search(text):
            return ""
        for char in text:
            if not neohtml.is_sigil(char):
                continue
            info = self.book.sigils.info(char)
            if not info:
                continue
            if info["kind"] == "block":
                return "THAT IS KEPT AS IT IS - CHANGE IT IN NEO"
            if info["kind"] == "atom" and not info["html"].lower().startswith("<br"):
                return "THAT MARK IS A NOTE FROM NEO - REMOVE IT THERE"
        return ""

    def _is_block(self, row):
        return neohtml.block_info(self.editor.lines[row], self.book.sigils) is not None

    def _para_sigil(self, line):
        """The paragraph sigil a line starts with: '', 'kind' or 'other'."""
        if not line:
            return ""
        info = self.book.sigils.info(line[0])
        if not info or info["kind"] != "para":
            return ""
        return "kind" if line[0] in (neohtml.POETRY, neohtml.FLUSH) else "other"

    def _story(self):
        return self.book.is_story(self.chapter_id)

    def _book_enter(self):
        editor = self.editor
        row, column = editor.row, editor.column
        lines = editor.lines
        line = lines[row]
        sigils = self.book.sigils
        if not self._story():
            editor.newline()         # on a page, Enter is only a new line
            return
        if neohtml.is_scene_break(line, sigils):
            return                   # Enter on a *** line: nothing
        if self._is_block(row):
            editor.replace_lines(row + 1, 0, [""], (row + 1, 0))
            return
        kind = self._para_sigil(line)
        body = line[1:] if kind else line
        if kind == "kind":
            # Enter in poetry or a flush paragraph steps back into prose.
            if not body.strip():
                editor.replace_lines(row, 1, [body], (row, 0))
            else:
                editor.newline()
            return
        previous_break = row > 0 and neohtml.is_scene_break(lines[row - 1], sigils)
        if body.strip():
            if column <= (1 if kind else 0) and self.enter_run >= 2 and row > 0:
                if previous_break:
                    if lines[row - 1] != neohtml.SCENE_BREAK:
                        self._say("THAT BREAK BELONGS TO AN OUTLINE NOTE - SPLIT IN NEO")
                        return
                    self._split_chapter(row)
                elif not lines[row - 1].strip():
                    editor.replace_lines(row - 1, 1, [neohtml.SCENE_BREAK], (row, column))
                else:
                    editor.replace_lines(row, 0, [neohtml.SCENE_BREAK], (row + 1, column))
                return
            editor.newline()
            return
        if previous_break:
            if lines[row - 1] != neohtml.SCENE_BREAK:
                self._say("THAT BREAK BELONGS TO AN OUTLINE NOTE - SPLIT IN NEO")
                return
            self._split_chapter(row)
        elif row > 0:
            # (a line that carries alignment from NEO keeps it under the break)
            editor.replace_lines(row, 1, [neohtml.SCENE_BREAK, line], (row + 1, len(line)))
        else:
            editor.newline()

    def _split_chapter(self, row):
        """Third Enter: the break above ``row`` goes, and everything from
        ``row`` on becomes the next chapter."""
        lines = list(self.editor.lines)
        sigils = self.book.sigils
        head = lines[:row - 1]
        tail = lines[row:]
        # An empty line is no way to start a chapter, or end one.
        while len(tail) > 1 and not tail[0]:
            tail.pop(0)
        while len(head) > 1 and not head[-1]:
            head.pop()
        if not head:
            head = [""]
        book = self.book
        old_id = self.chapter_id
        try:
            tail_text = neohtml.serialize(tail, sigils, self.chapter)
            head_text = neohtml.serialize(head, sigils, self.chapter)
            new_id = book.split_chapter(old_id, head_text, tail_text)
        except (OSError, NeoError) as error:
            self._say("CANNOT SPLIT THE CHAPTER: " + self._reason(error), error=True)
            return
        self.state["cursors"][self._place_key(old_id)] = [len(head) - 1, len(head[-1])]
        try:
            self._show_chapter(book, new_id, (0, 0))
            self._book_save()
        except (OSError, NeoError) as error:
            self._say("CANNOT OPEN THE NEW CHAPTER: " + self._reason(error), error=True)
            return
        self._save_state()
        self._say(self._book_heading().upper() + " - BACKSPACE JOINS IT BACK")

    def _chapter_empty(self):
        return not any(self.editor.lines)

    def _book_backspace(self, smart=None):
        editor = self.editor
        row, column = editor.row, editor.column
        lines = editor.lines
        line = lines[row]
        if smart and smart[0] == row and smart[1] == column and column >= smart[2]:
            # Backspace straight after a smart swap gives the typed characters back.
            editor.replace_before(smart[2], smart[3])
            return
        if self._chapter_empty() and len(self.book.order) >= 2:
            self._remove_empty_chapter()
            return
        if line == neohtml.SCENE_BREAK:
            target = (row - 1, len(lines[row - 1])) if row else (0, 0)
            editor.replace_lines(row, 1, [], target)
            return
        kind = self._para_sigil(line)
        at_start = column == 0 or (kind and column == 1)
        if not at_start:
            reason = self._protected(line[column - 1])
            if reason:
                self._say(reason)
            else:
                editor.backspace()
            return
        if kind == "kind" and column == 1:
            editor.backspace()       # poetry or flush goes back to prose
            return
        if row == 0:
            self._join_previous_chapter()
            return
        above = lines[row - 1]
        if above == neohtml.SCENE_BREAK:
            editor.replace_lines(row - 1, 1, [], (row - 1, column))
            return
        if self._is_block(row - 1) or self._is_block(row):
            self._say("THAT IS KEPT AS IT IS - CHANGE IT IN NEO")
            return
        body = line[1:] if kind else line
        editor.replace_lines(row - 1, 2, [above + body], (row - 1, len(above)))

    def _book_delete(self):
        editor = self.editor
        row, column = editor.row, editor.column
        lines = editor.lines
        line = lines[row]
        if line == neohtml.SCENE_BREAK:
            if row + 1 < len(lines):
                editor.replace_lines(row, 1, [], (row, 0))
            else:
                editor.replace_lines(row, 1, [], (max(0, row - 1), len(lines[row - 1]) if row else 0))
            return
        if column < len(line):
            reason = self._protected(line[column])
            if reason:
                self._say(reason)
            elif column == 0 and self._para_sigil(line) == "other":
                editor.move_right()
            else:
                editor.delete()
            return
        if row + 1 >= len(lines):
            return
        below = lines[row + 1]
        if below == neohtml.SCENE_BREAK:
            editor.replace_lines(row + 1, 1, [], (row, column))
            return
        if self._is_block(row) or self._is_block(row + 1) or neohtml.is_scene_break(below, self.book.sigils):
            self._say("THAT IS KEPT AS IT IS - CHANGE IT IN NEO")
            return
        body = below[1:] if self._para_sigil(below) else below
        editor.replace_lines(row, 2, [line + body], (row, column))

    def _book_delete_word(self):
        editor = self.editor
        line = editor.line
        column = editor.column
        floor = 1 if self._para_sigil(line) else 0
        if column <= floor:
            self._book_backspace()
            return
        start = column
        while start > floor and line[start - 1].isspace():
            start -= 1
        while start > floor and not line[start - 1].isspace():
            start -= 1
        reason = self._protected(line[start:column])
        if reason or line == neohtml.SCENE_BREAK:
            self._say(reason or "BACKSPACE REMOVES A SCENE BREAK")
            return
        editor.replace_lines(editor.row, 1, [line[:start] + line[column:]], (editor.row, start))

    def _book_kill(self):
        editor = self.editor
        line = editor.line
        column = editor.column
        if column >= len(line):
            self._book_delete()
            return
        if line == neohtml.SCENE_BREAK:
            self._book_delete()
            return
        if column == 0 and self._para_sigil(line):
            column = 1
        reason = self._protected(line[column:])
        if reason:
            self._say(reason)
            return
        editor.replace_lines(editor.row, 1, [line[:column]], (editor.row, column))

    def _remove_empty_chapter(self):
        """Backspace in an empty chapter takes the chapter out of the book."""
        book = self.book
        chapter_id = self.chapter_id
        index = book.order.index(chapter_id)
        try:
            if self.dirty or self.save_error:
                self._book_save()
                self.saved_revision = self.editor.revision
            book.delete_empty_chapter(chapter_id)
            self.state["cursors"].pop(self._place_key(chapter_id), None)
            if index > 0:
                target = book.order[index - 1]
                lines = book.parsed(target, refresh=True).lines
                cursor = (len(lines) - 1, len(lines[-1]))
            else:
                target = book.order[0]
                cursor = (0, 0)
            self._show_chapter(book, target, cursor)
        except (OSError, NeoError) as error:
            self._say("CANNOT REMOVE THE CHAPTER: " + self._reason(error), error=True)
            return
        self._save_state()
        self._say("EMPTY CHAPTER REMOVED - " + self._book_heading().upper())

    def _join_previous_chapter(self):
        """Backspace at the very start of a chapter: the inverse of the split."""
        book = self.book
        chapter_id = self.chapter_id
        index = book.order.index(chapter_id)
        if index <= 0:
            return
        previous = book.order[index - 1]
        if book.kind(previous) == "contents":
            return
        try:
            above = book.parsed(previous, refresh=True)
            if above.readonly:
                self._say("THE CHAPTER ABOVE IS READ ONLY")
                return
            empty_above = not neolib.has_words(above.source)
            if not empty_above and not (book.is_story(chapter_id) and book.is_story(previous)):
                return
            if self.dirty or self.save_error:
                self._book_save()
                self.saved_revision = self.editor.revision
            if empty_above:
                book.delete_empty_chapter(previous)
                self._save_state()
                self._say("EMPTY CHAPTER ABOVE REMOVED - " + self._book_heading().upper())
                return
            rows = len(above.lines)
            target = book.merge_into_previous(chapter_id, book.known(chapter_id))
            self.state["cursors"].pop(self._place_key(chapter_id), None)
            self._show_chapter(book, target, (rows, 0))
            self._book_save()
        except (OSError, NeoError) as error:
            self._say("CANNOT JOIN THE CHAPTERS: " + self._reason(error), error=True)
            return
        self._save_state()
        self._say("JOINED TO " + self._book_heading().upper())

    # ============================================================ bookshelf

    def _load_shelf(self):
        rows = []
        self.shelf_note = ""
        try:
            self.neo.load()
        except (NeoError, OSError) as error:
            self.shelf_note = self._reason(error)
            self.shelf_rows = rows
            return
        if self.neo.rebuilt:
            self.shelf_note = "LIBRARY.JSON WAS LOST - EVERY BOOK IS SHOWN ON ONE SHELF"
        for shelf in self.neo.shelves():
            name = shelf.get("name")
            rows.append({
                "type": "shelf", "id": shelf.get("id"),
                "name": name if isinstance(name, str) and name else "(NO NAME)",
                "bound": bool(shelf.get("binding")),
            })
            for book_id in self.neo.shelf_books(shelf):
                rows.append(self._shelf_book(book_id, shelf.get("id")))
        loose = self.neo.unshelved()
        if loose:
            rows.append({"type": "shelf", "id": None, "name": "NOT ON ANY SHELF", "bound": False})
            for book_id in loose:
                rows.append(self._shelf_book(book_id, None))
        self.shelf_rows = rows
        self.shelf_index = min(self.shelf_index, max(0, len(rows) - 1))

    def _shelf_book(self, book_id, shelf_id):
        row = neolib.summary(self.neo, book_id)
        row.update(type="book", shelf=shelf_id)
        if self.book is not None and self.book.id == book_id:
            # the open book as it stands, not as its book.json last heard
            row.update(title=self.book.title, goal=self.book.word_goal,
                       words=self._book_words(), ok=True)
        return row

    def _shelf_select(self, kind, ident):
        for index, row in enumerate(self.shelf_rows):
            if row["type"] == kind and row["id"] == ident:
                self.shelf_index = index

    def _shelf_key(self, name):
        rows = self.shelf_rows
        step = self._step(name)
        page = max(1, self._body_rows - 5)
        if name == "pageup":
            step = -page
        elif name == "pagedown":
            step = page
        if step and rows:
            self.shelf_index = min(max(0, self.shelf_index + step), len(rows) - 1)
            return
        row = rows[self.shelf_index] if rows else None
        if name in ("esc", "q", "ctrl+o"):
            self._back()
        elif name == "n":
            self._new_book(row)
        elif name == "s":
            self._ask("NEW SHELF", "", "Type the shelf's name. ENTER makes it, ESC cancels.",
                      self._create_shelf)
        elif row is None:
            return
        elif name in ("enter", "o"):
            if row["type"] != "book":
                self._say("THAT IS A SHELF - MOVE DOWN TO A BOOK, OR N FOR A NEW ONE")
            elif not row["ok"]:
                self._say("THAT BOOK'S FOLDER CANNOT BE READ", error=True)
            else:
                self._open_book(row["id"])
        elif name == "r":
            self._rename_shelf_row(row)
        elif name == "g" and row["type"] == "book" and row["ok"]:
            self.cmd_book_goal(row["id"])
        elif name in ("m", "M") and row["type"] == "book" and row["ok"]:
            self._move_book(row, -1 if name == "M" else 1)

    def _new_book(self, row):
        shelf_id = None
        if row is not None:
            shelf_id = row["id"] if row["type"] == "shelf" else row["shelf"]

        def title_given(title):
            if not title.strip():
                raise ValueError("A BOOK NEEDS A TITLE")

            def author_given(author):
                book_id = self.neo.create_book(title, author, shelf_id)
                self._load_shelf()
                self._shelf_select("book", book_id)
                self._open_book(book_id)

            self._ask("AUTHOR", self.neo.author_default(),
                      "The name on the title page. ENTER creates the book.", author_given)

        try:
            self.neo.load()
        except (NeoError, OSError) as error:
            self._say(self._reason(error), error=True)
            return
        self._ask("NEW BOOK TITLE", "", "Type the title. ENTER goes on, ESC cancels.", title_given)

    def _create_shelf(self, name):
        shelf_id = self.neo.new_shelf(name)
        self._load_shelf()
        self._shelf_select("shelf", shelf_id)
        self._say("SHELF ADDED: " + name.strip().upper())

    def _rename_shelf_row(self, row):
        if row["type"] == "shelf":
            if row["id"] is None:
                self._say("THAT IS NOT A SHELF IN NEO - MOVE ITS BOOKS WITH M")
                return

            def rename(name):
                self.neo.rename_shelf(row["id"], name)
                self._load_shelf()
                self._say("SHELF RENAMED")

            self._ask("SHELF NAME", row["name"], "ENTER renames the shelf, ESC cancels.", rename)
            return
        if not row["ok"]:
            return

        def retitle(title):
            if not title.strip():
                raise ValueError("A BOOK NEEDS A TITLE")
            book = self._book_for(row["id"])
            book.set_title(title)
            book.save_meta()
            self._load_shelf()
            self._say("BOOK RENAMED")

        self._ask("BOOK TITLE", row["title"], "ENTER renames the book, ESC cancels.", retitle)

    def _move_book(self, row, step):
        shelves = [s for s in self.shelf_rows if s["type"] == "shelf" and s["id"] is not None
                   and not s["bound"]]
        if not shelves or (len(shelves) == 1 and shelves[0]["id"] == row["shelf"]):
            self._say("THERE IS NO OTHER SHELF - S MAKES ONE")
            return
        ids = [s["id"] for s in shelves]
        at = ids.index(row["shelf"]) if row["shelf"] in ids else (-1 if step > 0 else 0)
        target = shelves[(at + step) % len(shelves)]
        try:
            self.neo.move_book(row["id"], target["id"])
        except (NeoError, OSError) as error:
            self._say(self._reason(error), error=True)
            return
        self._load_shelf()
        self._shelf_select("book", row["id"])
        self._say("MOVED TO " + target["name"].upper())

    # ============================================================== outline

    def _load_outline(self):
        book = self.book
        rows = []
        for chapter_id in book.order:
            chapter = book.parsed(chapter_id)
            row = {
                "type": "chapter", "id": chapter_id,
                "words": neohtml.count_lines(chapter.lines, book.sigils),
            }
            rows.append(row)
            if not book.is_story(chapter_id) or chapter.readonly:
                continue
            claimed = set()
            notes = book.section_notes(chapter_id)
            for number, scene in enumerate(neohtml.scenes(chapter.lines, book.sigils)):
                note = None
                for entry in notes:
                    if entry["id"] in scene["sec_ids"] and entry["id"] not in claimed:
                        note = entry
                        claimed.add(entry["id"])
                        break
                if not scene["first"] and not note:
                    continue
                rows.append({
                    "type": "scene", "id": chapter_id, "scene": number,
                    "first": scene["first"], "note": note, "ghost": scene["ghost"],
                    "anchor": scene["anchor"],
                    "row": scene["anchor"] if scene["anchor"] is not None else scene["start"],
                    "claim": note["id"] if note else None,
                })
        self.outline_rows = rows
        self.outline_index = min(self.outline_index, max(0, len(rows) - 1))

    def _outline_select(self, chapter_id):
        for index, row in enumerate(self.outline_rows):
            if row["type"] == "chapter" and row["id"] == chapter_id:
                self.outline_index = index

    def _outline_key(self, name):
        rows = self.outline_rows
        step = self._step(name)
        page = max(1, self._body_rows - 5)
        if name == "pageup":
            step = -page
        elif name == "pagedown":
            step = page
        if step and rows:
            self.outline_index = min(max(0, self.outline_index + step), len(rows) - 1)
            return
        if name in ("esc", "q", "ctrl+o"):
            self._back()
            return
        if not rows:
            return
        row = rows[self.outline_index]
        book = self.book
        chapter_id = row["id"]
        if name in ("enter", "o"):
            if row["type"] == "scene":
                self._go_chapter(chapter_id, (row["row"], 0))
            else:
                self._go_chapter(chapter_id)
        elif name == "r":
            self.cmd_chapter_title(chapter_id)
        elif name in ("u", "d"):
            self._outline_move(chapter_id, -1 if name == "u" else 1)
        elif name == "z":
            self._outline_undo_move()
        elif name in ("p", "e"):
            self._outline_role(chapter_id, "prologue" if name == "p" else "epilogue")
        elif name == "c":
            self._outline_new_chapter(chapter_id)
        elif name == "n":
            if row["type"] == "scene":
                self._scene_note(row)
            else:
                self._chapter_note(chapter_id)

    def _outline_move(self, chapter_id, step, undoing=False):
        book = self.book
        index = book.order.index(chapter_id)
        target = index + step
        if not 0 <= target < len(book.order):
            self._say("IT IS ALREADY AT THE %s" % ("END" if step > 0 else "START"))
            return
        try:
            book.move_chapter(chapter_id, target)
            book.save_meta()
        except (OSError, NeoError) as error:
            self._say("CANNOT MOVE: " + self._reason(error), error=True)
            return
        self.outline_undo = None if undoing else (chapter_id, index)
        self._load_outline()
        self._outline_select(chapter_id)
        self._say("%s%s" % (
            "MOVE UNDONE - " if undoing else "", book.heading(chapter_id).upper(),
        ) + ("" if undoing else " - Z UNDOES THE MOVE"))

    def _outline_undo_move(self):
        if not self.outline_undo:
            self._say("NO MOVE TO UNDO")
            return
        chapter_id, index = self.outline_undo
        if chapter_id not in self.book.order:
            self.outline_undo = None
            return
        self._outline_move(chapter_id, index - self.book.order.index(chapter_id), undoing=True)

    def _outline_role(self, chapter_id, role):
        book = self.book
        kind = book.kind(chapter_id)
        if kind == role:
            new = "chapter"
        elif kind not in ("chapter", "unnumbered"):
            self._say("THAT PAGE IS A %s IN NEO" % neolib.KIND_NAMES.get(kind, kind).upper())
            return
        else:
            index = book.order.index(chapter_id)
            others = book.order[:index] if role == "prologue" else book.order[index + 1:]
            if any(book.is_story(c) for c in others):
                self._say("ONLY THE %s CHAPTER CAN BE THE %s" % (
                    "FIRST" if role == "prologue" else "LAST", role.upper()))
                return
            new = role
        try:
            book.set_kind(chapter_id, new)
            book.save_meta()
        except (OSError, NeoError) as error:
            self._say(self._reason(error), error=True)
            return
        self._load_outline()
        self._outline_select(chapter_id)
        self._say("NOW " + book.name(chapter_id).upper())

    def _outline_new_chapter(self, chapter_id):
        book = self.book
        try:
            new_id = book.create_chapter(book.order.index(chapter_id) + 1)
        except (OSError, NeoError) as error:
            self._say("CANNOT ADD A CHAPTER: " + self._reason(error), error=True)
            return
        self._load_outline()
        self._outline_select(new_id)
        self._say("ADDED " + book.name(new_id).upper() + " - ENTER OPENS IT")

    def _chapter_note(self, chapter_id):
        book = self.book

        def submit(text):
            book.set_chapter_note(chapter_id, text)
            book.save_meta()
            self._load_outline()
            self._say("NOTE SAVED")

        self._ask("CHAPTER NOTE", book.chapter_note(chapter_id),
                  "What happens in %s. ENTER saves it." % book.name(chapter_id), submit)

    def _scene_ids(self, chapter_id, lines):
        """The outline-note id each scene of a chapter carries, in page order."""
        known = [entry["id"] for entry in self.book.section_notes(chapter_id)]
        claimed = []
        for scene in neohtml.scenes(lines, self.book.sigils):
            for sec_id in scene["sec_ids"]:
                if sec_id in known and sec_id not in claimed:
                    claimed.append(sec_id)
                    break
        return claimed

    def _scene_note(self, row):
        book = self.book
        chapter_id = row["id"]
        if row["ghost"]:
            self._say("THAT SCENE IS ONLY AN OUTLINE NOTE SO FAR - EDIT IT IN NEO")
            return
        if row["anchor"] is None:
            self._say("WRITE THE SCENE FIRST - A NOTE HANGS ON ITS FIRST LINE")
            return
        note = row["note"]

        def submit(text):
            text = text.strip()
            chapter = book.parsed(chapter_id, refresh=True)
            lines = list(chapter.lines)
            if note is not None:
                book.set_section_note(chapter_id, note["id"], text, self._scene_ids(chapter_id, lines))
            elif text:
                scenes = neohtml.scenes(lines, book.sigils)
                if row["scene"] >= len(scenes) or scenes[row["scene"]]["anchor"] is None:
                    raise ValueError("THE CHAPTER CHANGED - TRY AGAIN")
                anchor = scenes[row["scene"]]["anchor"]
                tag = neohtml.para_tag(lines[anchor], book.sigils)
                sec_id = neohtml.get_attr(tag, "data-sec-id")
                if not sec_id:
                    # NEO: a section written without an outline gets its first
                    # note, and its first line of prose carries the note's id.
                    sec_id = book.new_section_id()
                    lines[anchor] = neohtml.with_para_tag(
                        lines[anchor], neohtml.add_attr(tag, "data-sec-id", sec_id), book.sigils)
                    book.write_chapter(chapter_id, neohtml.serialize(lines, book.sigils, chapter))
                book.set_section_note(chapter_id, sec_id, text)
                book.set_section_note(chapter_id, sec_id, text, self._scene_ids(chapter_id, lines))
            else:
                return
            book.save_meta()
            if chapter_id == self.chapter_id:
                self._reload_chapter()
            self._load_outline()
            self._say("NOTE SAVED")

        self._ask("SCENE NOTE", note["text"] if note and isinstance(note.get("text"), str) else "",
                  "What happens in this scene. ENTER saves it, ESC cancels.", submit)

    # ============================================================= darlings

    def cmd_mark(self):
        """Start (or drop) a selection of whole paragraphs at this one."""
        if not self._need_book():
            return
        if self.mark is not None:
            self.mark = None
            self._say("MARK DROPPED")
            return
        self.mark = self.editor.row
        self._mark_revision = self.editor.revision
        self._say("MARKED - MOVE, THEN ALT+C CUTS THESE PARAGRAPHS TO DARLINGS (ESC DROPS)")

    def _plain(self, line):
        return neohtml.plain_text(line, self.book.sigils)

    def cmd_darling(self):
        """Cut this paragraph (or the marked paragraphs) to ``darlings.json``,
        in NEO's shape: the words, and the text either side of where they were."""
        if not self._need_book() or self._refuse_read_only():
            return
        editor = self.editor
        book = self.book
        sigils = book.sigils
        lines = editor.lines
        first = last = editor.row
        if self.mark is not None and editor.revision == self._mark_revision:
            first, last = sorted((min(self.mark, len(lines) - 1), editor.row))
        chosen = lines[first:last + 1]
        if any(neohtml.block_info(line, sigils) for line in chosen):
            self._say("THAT IS KEPT AS IT IS - CHANGE IT IN NEO")
            return
        texts = [" ".join(neohtml.plain_text(line, sigils, marks=False).split()) for line in chosen]
        texts = [text for text, line in zip(texts, chosen) if text and line != neohtml.SCENE_BREAK]
        if not texts:
            self._say("NOTHING HERE TO CUT")
            return
        # (paragraphs that were not reworded go with the bytes they came in)
        html = neohtml.serialize(chosen, sigils, self.chapter).strip()
        before = "".join(self._plain(line) for line in lines[:first])
        after = "".join(self._plain(line) for line in lines[last + 1:])
        text = "\n\n".join(texts)
        try:
            darlings = book.read_list("darlings")
            taken = {d.get("id") for d in darlings if isinstance(d, dict)}
            ident = book.library.new_id("d-", "", 0)
            while ident in taken:
                ident = book.library.new_id("d-", "", 3)
            entry = {
                "id": ident,
                "html": html,
                "text": text,
                "chapterId": self.chapter_id,
                "chapterLabel": book.name(self.chapter_id),
                "anchorPrefix": before[-ANCHOR:],
                "anchorSuffix": after[:ANCHOR],
                "date": book.library.stamp(),
            }
            # Darlings first: the chapter without the passage is saved only
            # once the passage is safe there.
            book.write_list("darlings", [entry] + darlings)
        except (OSError, NeoError) as error:
            self._say("COULD NOT SAVE TO DARLINGS (%s) - THE PASSAGE STAYS WHERE IT WAS"
                      % self._reason(error), error=True)
            return
        count = last - first + 1
        row = min(first, len(lines) - count - 1) if len(lines) > count else 0
        editor.replace_lines(first, count, [], (max(0, row), 0))
        self.mark = None
        self._edited()
        self.save()
        words = sum(len(t.split()) for t in texts)
        self._say("CUT TO DARLINGS: %d WORD%s - ALT+A LISTS THEM" % (words, "" if words == 1 else "S"))

    def cmd_darlings(self):
        if not self._need_book():
            return
        if (self.dirty or self.save_error) and not self.save():
            self._say("SAVE FAILED: " + str(self.save_error), error=True)
            return
        self._load_darlings()
        self.darling_index = 0
        self._enter(MODE_DARLINGS)

    def _load_darlings(self):
        try:
            entries = self.book.read_list("darlings")
        except OSError:
            entries = []
        self.darling_rows = [
            e for e in entries if isinstance(e, dict)
            and (isinstance(e.get("html"), str) or isinstance(e.get("text"), str))
        ]
        self.darling_index = min(self.darling_index, max(0, len(self.darling_rows) - 1))

    def _darlings_key(self, name):
        rows = self.darling_rows
        step = self._step(name)
        if step and rows:
            self.darling_index = min(max(0, self.darling_index + step), len(rows) - 1)
        elif name in ("esc", "q", "ctrl+o"):
            self._back()
        elif name in ("enter", "r") and rows:
            self._restore_darling(rows[self.darling_index])

    @staticmethod
    def _darling_html(entry):
        html = entry.get("html")
        if isinstance(html, str) and html.strip():
            return html
        text = entry.get("text") if isinstance(entry.get("text"), str) else ""
        pieces = [p for p in re.split(r"\n+", text) if p.strip()]
        return "".join(
            "<p>%s</p>" % p.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            for p in pieces
        )

    def _darling_place(self, lines, entry):
        """Where a Darling came from in ``lines``, found by the text NEO kept
        from either side: ``(row, offset in that row's text)`` or ``None``."""
        prefix, suffix = entry.get("anchorPrefix"), entry.get("anchorSuffix")
        if prefix is None and suffix is None:
            return None
        prefix = prefix if isinstance(prefix, str) else ""
        suffix = suffix if isinstance(suffix, str) else ""
        plains = [self._plain(line) for line in lines]
        whole = "".join(plains)
        position = whole.find(prefix + suffix) if (prefix + suffix) else -1
        if position != -1:
            position += len(prefix)
        elif prefix and whole.find(prefix) != -1:
            position = whole.find(prefix) + len(prefix)
        elif suffix and whole.find(suffix) != -1:
            position = whole.find(suffix)
        else:
            return None
        start = 0
        for row, plain in enumerate(plains):
            if plain and start + len(plain) >= position:
                return row, position - start
            start += len(plain)
        return (len(lines) - 1, len(plains[-1])) if lines else None

    def _restore_darling(self, entry):
        """Put a Darling back where it was cut from; failing that, at the end
        of its chapter. The chapter is saved before Darlings lets go of it."""
        book = self.book
        sigils = book.sigils
        html = self._darling_html(entry)
        new_lines, block = neohtml.fragment_lines(html, sigils)
        if not new_lines or not any(new_lines):
            self._say("THAT DARLING HAS NOTHING THE DECK CAN PUT BACK - RESTORE IT IN NEO")
            return
        try:
            target = entry.get("chapterId")
            chapter = None
            if isinstance(target, str) and target in book.order:
                chapter = book.parsed(target, refresh=True)
            place = None
            if chapter is not None and not chapter.readonly:
                place = self._darling_place(chapter.lines, entry)
            if chapter is None or chapter.readonly:
                target = book.order[-1]
                chapter = book.parsed(target, refresh=True)
                if chapter.readonly:
                    self._say("ITS CHAPTER IS READ ONLY - RESTORE IT IN NEO")
                    return
            lines = list(chapter.lines)
            joined = None
            if place is None:
                # the spot no longer exists: the end of its chapter
                at = len(lines)
                told = "ORIGINAL SPOT IS GONE - RESTORED TO THE END OF " + book.name(target).upper()
            else:
                row, offset = place
                plain = self._plain(lines[row])
                if not block:
                    joined = neohtml.insert_inline(lines[row], offset, html, sigils)
                if joined is not None:
                    at = row
                elif offset <= 0:
                    at = row                          # it was the chapter's opening
                elif offset >= len(plain):
                    at = row + 1                      # between this paragraph and the next
                    while at < len(lines) and not lines[at]:
                        at += 1
                    if at >= len(lines):
                        at = row + 1
                else:
                    at = row + 1
                told = "DARLING RESTORED TO ITS ORIGINAL SPOT"
            if joined is not None:
                lines[at] = joined
                text = neohtml.serialize(lines, sigils, chapter)
            else:
                # Whole paragraphs go back with the bytes Darlings kept, between
                # the untouched bytes of the paragraphs either side.
                if not block:
                    html = "<p>" + html + "</p>"
                if lines == [""] and not neolib.has_words(chapter.source):
                    text, at = html, 0
                else:
                    text = "".join(chapter.chunks[:at]) + html + "".join(chapter.chunks[at:])
            book.write_chapter(target, text)
            book.write_list("darlings", [d for d in book.read_list("darlings") if d != entry])
            self._book_store_cursor()
            self._show_chapter(book, target, (at, 0))
            self._book_save()
        except (OSError, NeoError) as error:
            self._say("CANNOT RESTORE: " + self._reason(error), error=True)
            return
        self._save_state()
        self._enter("edit")
        self._say(told)

    def _render_darlings(self, cols, body_rows):
        rows = []
        for entry in self.darling_rows:
            text = entry.get("text") if isinstance(entry.get("text"), str) else ""
            if not text:
                text = neohtml.text_of(entry.get("html") or "")
            label = entry.get("chapterLabel") if isinstance(entry.get("chapterLabel"), str) else "?"
            tail = "%s %dw" % (display(label), len(text.split()))
            width = max(4, cols - 4 - len(tail))
            rows.append(("  %s %s" % (fit(display(" ".join(text.split())), width - 1), tail), NORMAL))
        if not rows:
            rows = [("  (NO DARLINGS - ALT+C CUTS A PARAGRAPH HERE INSTEAD OF DELETING IT)", DIM)]
            return self._rows_list(cols, body_rows, "DARLINGS: " + display(self.book.title),
                                   rows, None, "ESC back")
        return self._rows_list(cols, body_rows, "DARLINGS: " + display(self.book.title), rows,
                               self.darling_index, "ENTER puts it back where it came from. ESC back.")

    # =============================================================== sprint

    def cmd_sprint(self):
        if not self._need_book():
            return
        if self.sprint:
            self._end_sprint("SPRINT STOPPED")
            return

        def submit(text):
            text = text.strip()
            if not text.isdigit() or not 1 <= int(text) <= 600:
                raise ValueError("TYPE THE MINUTES, 1 TO 600")
            now = self._mono()
            self.sprint = {
                "book": self.book.id, "minutes": int(text), "since": now,
                "until": now + 60.0 * int(text), "start": self._book_words(),
            }
            self._say("SPRINT: %d MINUTES - GO" % int(text))

        self._ask("SPRINT MINUTES", "15", "How long to write for. ENTER starts the clock.", submit)

    def _sprint_words(self):
        total = self._book_words()
        if total < self.sprint["start"]:
            self.sprint["start"] = total      # cutting never puts a sprint below nought
        return total - self.sprint["start"]

    def _end_sprint(self, how):
        count = self._sprint_words()
        minutes = max(1, int(round((min(self._mono(), self.sprint["until"]) - self.sprint["since"]) / 60.0)))
        self.sprint = None
        self._say("%s - %d WORD%s IN %d MIN" % (how, count, "" if count == 1 else "S", minutes),
                  sticky=True)

    def _sprint_tick(self):
        sprint = self.sprint
        if not sprint:
            return
        if self.book is None or self.book.id != sprint["book"]:
            self.sprint = None                # a sprint belongs to the book it began in
        elif self._mono() >= sprint["until"]:
            self._end_sprint("SPRINT OVER")

    # =============================================================== render

    def _book_status(self, cols):
        count = self.word_count()
        total = self._book_words()
        key = self._goal_key()
        done, target = self.goals.progress(self.clock.iso(), key, total)
        return fit(book_status_line(
            cols, self._book_heading(), count, total, self.book.word_goal,
            self.goals.session_words(key, total), done, target, self.goals.mode,
            self.clock.label(), self.save_state, self._status_extra(),
            blocks=not self.config["ascii_display"],
        ), cols)

    def _status_extra(self):
        if not self.sprint:
            return ""
        left = max(0, int(self.sprint["until"] - self._mono() + 0.999))
        return "TAPE %d:%02d %+d" % (left // 60, left % 60, self._sprint_words())

    def _render_book_text(self, cols, body_rows):
        margin = 2 if cols >= 60 else 1
        width = cols - 2 * margin
        if width != self.layout.width:
            self.layout.set_width(width)
            self.editor.relayout()
        editor = self.editor
        lines = editor.lines
        sigils = self.book.sigils
        ascii_only = bool(self.config["ascii_display"])
        text_rows = max(1, body_rows - 1)
        index, column = editor.visual_position()
        self._follow(index, text_rows)
        heading = display(self._book_heading().upper())
        title = display(self.book.title)
        if self.read_only:
            title = "READ ONLY"
        left = " " + heading
        if len(left) + len(title) + 3 <= cols:
            head = [(left, BOLD), (fit("", cols - len(left) - len(title) - 1), NORMAL),
                    (title + " ", DIM)]
        else:
            head = [(fit(left, cols), BOLD)]
        body = [head]
        pad = " " * margin
        cursor_column = margin + column
        marked = ()
        if self.mark is not None and editor.revision == self._mark_revision:
            marked = range(min(self.mark, editor.row), max(self.mark, editor.row) + 1)
        shown = {}       # a long paragraph fills several rows: style it once
        top = self._view_top(lines, text_rows)
        for logical_row, start, end in self.layout.window(lines, top, text_rows):
            line = lines[logical_row]
            block = neohtml.block_info(line, sigils)
            if line == neohtml.SCENE_BREAK or (block and block["role"] == "scene"):
                offset = margin + max(0, (width - 5) // 2)
                body.append([(fit(" " * offset + "* * *", cols),
                              REVERSE if logical_row in marked else DIM)])
                if logical_row == editor.row:
                    cursor_column = offset + min(2 * editor.column, 5)
                continue
            if block:
                body.append([(fit(pad + neohtml.block_label(block, width), cols), DIM)])
                continue
            if logical_row not in shown:
                shown[logical_row] = neohtml.show(line, sigils, ascii_only)
            cells = shown[logical_row][start:end]
            inset = self.layout.indent(line) if start == 0 else 0
            row = [(pad + " " * inset, NORMAL)] + segments(cells, MARKED if logical_row in marked else LOOKS)
            used = margin + inset + (end - start)
            if used < cols:
                row.append((" " * (cols - used), NORMAL))
            body.append(row)
        while len(body) < body_rows:
            body.append([(fit("", cols), NORMAL)])
        if not top <= index < top + text_rows:
            return body[:body_rows], None   # rolled away: the cursor is off the page
        return body[:body_rows], (1 + index - top, min(cols - 1, cursor_column))

    def _rows_list(self, cols, body_rows, title, rows, selected, hint):
        """A titled scrolling list whose rows carry their own style."""
        body = [self._title(title, cols), [(fit("", cols), NORMAL)]]
        room = max(1, body_rows - 3)
        top = 0
        if selected is not None and selected >= room:
            top = selected - room + 1
        for index in range(top, min(len(rows), top + room)):
            text, style = rows[index]
            if index == selected:
                style = TRIM_REVERSE
            body.append([(fit(text, cols), style)])
        while len(body) < body_rows - 1:
            body.append([(fit("", cols), NORMAL)])
        body.append([(fit(" " + hint, cols), DIM)])
        return body[:body_rows]

    def _render_shelf(self, cols, body_rows):
        rows = []
        for row in self.shelf_rows:
            if row["type"] == "shelf":
                name = display(row["name"]).upper()
                rows.append((" " + name + (" (BOUND)" if row["bound"] else ""), BOLD))
                continue
            mark = "*" if self.book is not None and row["id"] == self.book.id else " "
            if not row["ok"]:
                tail = "CANNOT BE READ"
            elif row["script"]:
                tail = "SCREENPLAY"
            elif row["goal"]:
                percent = min(999, (row["words"] * 100) // row["goal"])
                if cols >= 60:
                    tail = "%dw %s %3d%%" % (row["words"], goal_bar(row["words"], row["goal"], 10, not self.config["ascii_display"]), percent)
                else:
                    tail = "%dw %d%%" % (row["words"], percent)
            else:
                tail = "%dw" % row["words"]
            width = max(4, cols - 6 - len(tail))
            rows.append(("  %s %s %s" % (mark, fit(display(row["title"]), width - 1), tail), NORMAL))
        hint = "ENTER open  N new  R rename  G goal  M move  S shelf  ESC"
        if len(hint) + 1 > cols:
            hint = "ENTER N R G M S ESC"
        if self.shelf_note:
            hint = self.shelf_note
        selected = self.shelf_index if rows else None
        if not any(row["type"] == "book" for row in self.shelf_rows):
            rows.append(("   (NO BOOKS YET - PRESS N TO START ONE)", DIM))
        return self._rows_list(cols, body_rows, "BOOKSHELF", rows, selected, hint)

    def _render_outline(self, cols, body_rows):
        book = self.book
        rows = []
        letter = 0
        for row in self.outline_rows:
            chapter_id = row["id"]
            if row["type"] == "chapter":
                letter = 0
                mark = "*" if chapter_id == self.chapter_id else " "
                tail = "%dw" % row["words"]
                label = display(book.heading(chapter_id))
                label = book.name(chapter_id).upper() + label[len(book.name(chapter_id)):]
                width = max(4, cols - 5 - len(tail))
                rows.append((" %s %s %s" % (mark, fit(label, width - 1), tail), BOLD))
                continue
            tag = chr(ord("a") + letter % 26)
            letter += 1
            note = row["note"]
            if note and isinstance(note.get("text"), str) and note["text"]:
                text = "[" + display(note["text"]) + "]"
                if row["first"] and not row["ghost"]:
                    text += " " + display(row["first"])
                style = NORMAL
            else:
                text = display(row["first"])
                style = DIM
            rows.append(("      %s  %s" % (tag, text), style))
        hint = "ENTER go  R title  U/D move  Z undo  P/E  C new  N note  ESC"
        if len(hint) + 1 > cols:
            hint = "ENTER R U D Z P E C N ESC"
        selected = self.outline_rows[self.outline_index] if self.outline_rows else None
        if selected and selected["type"] == "chapter" and book.chapter_note(selected["id"]):
            hint = "NOTE: " + display(book.chapter_note(selected["id"]))
        return self._rows_list(cols, body_rows, "OUTLINE: " + display(book.title),
                               rows, self.outline_index if rows else None, hint)
