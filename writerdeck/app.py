"""The writing shell: every decision, and none of the terminal.

This is the whole application as a pure state machine. It takes key *names*
(``"a"``, ``"enter"``, ``"ctrl+s"``, ``"alt+j"``), a clock, and a directory, and
produces a :class:`Frame` -- rows of ``(text, style)`` segments plus a cursor
position. ``tui.py`` is the only module that touches curses and it does nothing
but translate keys in and frames out, so everything here runs under unit tests
on a machine with no curses and no Pi.

Shape borrowed from the retired prototype (``shell.py``, ``live_session.py``,
``persistence.py``):

* one owner of "where the writer is"; modes change what is drawn and where
  input goes and never touch the document behind them;
* input first: a key is applied to the document before anything is drawn, and
  nothing that draws (boot text, typed-out titles) can hold a key back;
* autosave is driven by the document revision and two timers -- a short idle
  pause, and a maximum age while typing continues. The constants are the old
  ``AUTOSAVE_IDLE_SECONDS`` / ``AUTOSAVE_MAX_AGE_SECONDS`` values;
* the loop must not die holding unsaved text: a fault in a handler becomes a
  message on screen, not an exit.

What was not ported is everything the e-paper link needed: viewports sent as
frames, acknowledgement tracking, pacing, the four-button panel.

Book mode (the bookshelf, chapters, the outline, Darlings, sprints) is the
``BookMode`` mixin in ``bookui.py``: the same state machine, split out for
size. While a book is open ``self.book`` is set and ``self.doc_id`` is
``None``; the handful of places below that say ``if self.book is not None``
are where a chapter differs from a Markdown document.
"""

import datetime
import os
import time
import traceback

from . import __version__, bookui, export, goals as goals_module, neohtml, storage, words
from .buffer import Editor
from .deckclock import DeckClock
from .neolib import NeoError
from .storage import Library, LibraryError
from .ui import (
    BOLD, BOLD_REVERSE, DIM, NORMAL, REVERSE, TRIM, TRIM_BOLD,
    TRIM_REVERSE, Choice, Confirm, Frame, Message, Prompt, display, fit,
    fit_status,
)
from .wrap import Layout

MIN_COLS = 40
MIN_ROWS = 12

MODE_BOOT = "boot"
MODE_EDIT = "edit"
MODE_HOME = "home"      # the main menu: where the deck starts, and ends
MODE_MENU = "menu"      # the page menu: tools for whatever is open
MODE_SETUP = "setup"
MENU_MODES = (MODE_HOME, MODE_MENU, MODE_SETUP)
MODE_DOCS = "docs"
MODE_HISTORY = "history"
MODE_HELP = "help"
MODE_INK = "ink"
MODE_OFF = "off"        # the picture collapsing, on the way to power off
STRIP_KEYS = ("f1", "f2", "f3", "f4", "dial+", "dial-")
MODE_SHELF = bookui.MODE_SHELF
MODE_OUTLINE = bookui.MODE_OUTLINE
MODE_DARLINGS = bookui.MODE_DARLINGS

SAVED = "SAVED"
EDITED = "EDITED"
SAVE_FAILED = "SAVE FAILED"

DEFAULT_CONFIG = {
    "goal_words": 500,
    "goal_mode": goals_module.MODE_DAILY,
    # Seconds without a keystroke before the draft is written.
    "autosave_idle_seconds": 1.0,
    # The longest typed text may exist only in memory while typing continues.
    "autosave_max_age_seconds": 2.0,
    "snapshot_minutes": 5,
    "history_keep": 200,
    "effects": True,
    # The cursor on the page: a solid block, or the console's underline.
    "block_cursor": True,
    "export_history": False,
    # Book mode: -- to a dash, ... to an ellipsis, straight quotes to curly.
    "smart_typography": True,
    # Set true if the console font lacks curly quotes, dashes or the ellipsis:
    # they are then drawn as plain ASCII (the files keep the real characters).
    "ascii_display": False,
    # Every start opens on HOME, the main menu, whether the last session
    # ended cleanly or the power went. ENTER there resumes the page that was
    # open. (False starts straight on that page; the tests use it.)
    "start_in_menu": True,
    # The line being written stays in the upper two thirds of the screen,
    # as the paper does in a typewriter, instead of riding the bottom row.
    "typewriter_scroll": True,
    # Book mode: cells the first line of a prose paragraph is set in by.
    "paragraph_indent": 2,
    # The colour of the text: one of the names in INKS.
    "ink": "AMBER",
}

# The inks: name, then normal, bold and dim text as RRGGBB. The first is the
# default. The console has one colour and two weights, so an ink is three
# tones of one hue; the panel's own rendering decides how each one reads,
# which is why there is a choice and not one correct value.
INKS = (
    ("AMBER", "ff8c00", "ffb028", "964e00"),
    ("AMBER, DEEPER", "ff7200", "ff9a20", "8a3e00"),
    ("AMBER, LIGHTER", "ffa000", "ffc040", "8f5600"),
    ("AMBER, CLASSIC", "ffb000", "ffd060", "805800"),
    ("PAPER WHITE", "e6e2d0", "ffffff", "8a877c"),
    ("PALE BLUE", "a8d4ff", "e2f1ff", "56708a"),
    ("PHOSPHOR GREEN", "38f068", "a8ffbc", "1c7a36"),
    ("NIGHT RED", "ff3a26", "ff7a66", "801c12"),
    # Two inks: the words in the first colour, the deck's own furniture
    # (frames, keys, the status bar, the selection) in the second.
    ("IVORY + ORANGE", "e6e2d0", "ffffff", "8a877c"),
    ("IVORY + AMBER", "e6e2d0", "ffffff", "8a877c"),
    ("AMBER + IVORY", "ff8c00", "ffb028", "964e00"),
    ("PALE BLUE + ORANGE", "a8d4ff", "e2f1ff", "56708a"),
    # Further apart in hue, for a panel that washes colours out off-angle.
    ("IVORY + RED", "e6e2d0", "ffffff", "8a877c"),
    ("IVORY + GREEN", "e6e2d0", "ffffff", "8a877c"),
    ("IVORY + CYAN", "e6e2d0", "ffffff", "8a877c"),
    ("AMBER + CYAN", "ff8c00", "ffb028", "964e00"),
    ("GREEN + AMBER", "38f068", "a8ffbc", "1c7a36"),
    ("PALE BLUE + RED", "a8d4ff", "e2f1ff", "56708a"),
)

# The second ink of each two-ink scheme: normal and bold. An ink that is not
# named here is one ink: its furniture is the colour of its text.
TRIMS = {
    "IVORY + ORANGE": ("ff8c00", "ffb028"),
    "IVORY + AMBER": ("ffb000", "ffd060"),
    "AMBER + IVORY": ("e6e2d0", "ffffff"),
    "PALE BLUE + ORANGE": ("ff8c00", "ffb028"),
    "IVORY + RED": ("ff3a26", "ff7a66"),
    "IVORY + GREEN": ("38f068", "a8ffbc"),
    "IVORY + CYAN": ("20c8ff", "90e4ff"),
    "AMBER + CYAN": ("20c8ff", "90e4ff"),
    "GREEN + AMBER": ("ff8c00", "ffb028"),
    "PALE BLUE + RED": ("ff3a26", "ff7a66"),
}

TYPE_CPS = 90.0         # typed-out titles and messages
BOOT_CPS = 260.0        # typed-out boot text
BOOT_HOLD = 0.35        # pause on the finished boot screen
MESSAGE_SECONDS = 4.0
OFF_SECONDS = 0.9       # the picture collapsing at power off
FLASH_SECONDS = 1.6     # the bottom row flashing when the goal is reached
FLASH_BEAT = 0.2
SAVE_RETRY_SECONDS = 2.0  # after a failed save, before trying again

HELP = (
    ("ESC", "out one level: page, page menu, HOME"),
    ("ENTER", "in a menu: back in (HOME: resume the page)"),
    ("CTRL+O", "page menu, and back to the page"),
    ("CTRL+S", "save now and keep a snapshot"),
    ("CTRL+Z / CTRL+Y", "undo / redo"),
    ("ALT+/", "find; then CTRL+G next, CTRL+R back"),
    ("ALT+M", "mark; move, then ALT+C cut or ALT+W copy"),
    ("ALT+C / ALT+W", "no mark: cut / copy this paragraph"),
    ("ALT+P", "paste (documents and the journal)"),
    ("", ""),
    ("ARROWS", "move"),
    ("CTRL+B / CTRL+F", "left / right"),
    ("CTRL+P / CTRL+N", "up / down"),
    ("ALT+B / ALT+F", "word left / word right"),
    ("CTRL+A / CTRL+E", "start / end of row"),
    ("ALT+V / CTRL+V", "page up / page down"),
    ("ALT+T / ALT+E", "top / end of document"),
    ("", ""),
    ("BACKSPACE", "delete left"),
    ("CTRL+D", "delete right"),
    ("CTRL+W", "delete word left"),
    ("CTRL+K", "delete to end of paragraph"),
    ("", ""),
    ("ALT+D", "documents"),
    ("ALT+N", "new document"),
    ("ALT+J", "journal entry for today"),
    ("ALT+R", "rename this document"),
    ("ALT+H", "history of this document"),
    ("ALT+G", "word goal"),
    ("ALT+X", "export everything to USB stick"),
    ("ALT+K", "this list"),
    ("ALT+Q", "end the deck program (HOME has TERMINAL)"),
) + bookui.BOOK_HELP + (
    ("", ""),
    ("IN LISTS", "arrows or J/K, ENTER, ESC"),
)


def status_line(cols, name, word_count, session, done, target, goal_mode,
                date_label, save_state, blocks=False):
    """The status line at a given width: richest variant that fits.

    It reads like the front of a tape deck: the name of what is loaded, a
    counter of its words, the session's words, a meter toward the goal, the
    date, and whether the words are on the card."""
    words = goals_module.counter(word_count) + " WORDS"
    count = "%dW" % word_count
    net = "%+d" % session
    variants = []
    if target > 0:
        mark = " *" if done >= target else ""
        ratio = "%d/%d%s" % (done, target, mark)
        variants.append([
            words, net + " SESSION",
            "%s %s %s" % (goal_mode.upper(), goals_module.meter(done, target, 10, blocks), ratio),
            date_label, save_state,
        ])
        variants.append([
            words, net, "%s %s" % (goals_module.meter(done, target, 10, blocks), ratio),
            date_label[5:], save_state,
        ])
        variants.append([
            words, net, "%s %s" % (goals_module.meter(done, target, 10, blocks), ratio), save_state,
        ])
        variants.append([
            words, net, "%s %s" % (goals_module.meter(done, target, 6, blocks), ratio), save_state,
        ])
        variants.append([count, net, ratio, save_state])
        variants.append([count, ratio, save_state])
    else:
        variants.append([words, net + " SESSION", date_label, save_state])
        variants.append([words, net, save_state])
    variants.append([count, save_state])
    variants.append([save_state])
    return fit_status(cols, name, variants, save_state, keep=10 if cols < 60 else 16)


class App(bookui.BookMode):
    def __init__(self, root, now=time.time, monotonic=time.monotonic,
                 usb_export=None, strict=False):
        self.lib = Library(root)
        self._now = now
        self.clock = None
        self._book_init(root)
        self._mono = monotonic
        self._usb_export = usb_export or export.export_to_usb
        self.strict = strict
        self.peek = 0           # rows the dial has rolled the page away from the cursor
        self.ink = INKS[0][1:]      # (normal, bold, dim); the display layer paints it
        self.trim = INKS[0][1:3]    # (normal, bold) of the second ink
        self.ink_name = INKS[0][0]
        self.ink_index = 0
        self.ink_before = INKS[0][0]
        self.config = dict(DEFAULT_CONFIG)
        self.state = {}
        self.clock = None
        self.goals = None
        self.layout = Layout(MIN_COLS - 2)
        self.editor = None
        self.doc_id = None
        self.saved_revision = 0
        self.snapshot_revision = 0
        self.last_snapshot_at = 0.0
        self.last_edit_at = 0.0
        self.first_dirty_at = None
        self.save_error = None
        self.retry_at = 0.0
        self.save_seconds = 0.0
        self.saves = 0
        self.top = 0
        self.mode = MODE_EDIT
        self.mode_since = 0.0
        self.prompt = None
        self.confirm = None
        self.message = None
        self.pending = None
        self._drawn_since_pending = False
        self.recovered = False
        self.recovery_notes = []
        self.boot_lines = []
        self.boot_until = 0.0
        self.menu_at = {mode: 0 for mode in MENU_MODES}
        self.trail = []         # the menus ESC walks back through, outermost first
        self.choice = None
        self.shell_request = False
        self.find_text = ""         # what was last looked for
        self.found = None           # (editor, revision, row, column, length) to light
        self.sel = None             # (row, column) the selection was marked at
        self._sel_at = None         # (editor, revision) it was marked in
        self.clip = ""              # what was last cut or copied
        self.off_request = None     # what to leave with once the picture is gone
        self.flash_until = 0.0
        self._goal_seen = None      # (day, mode, target) the goal was last looked at for
        self._goal_was = False      # whether it was met then
        self._goal_told = False     # whether reaching it has been said
        self.docs_section = storage.SECTION_DOCUMENTS
        self.docs = []
        self.docs_index = 0
        self.snaps = []
        self.snaps_index = 0
        self.help_top = 0
        self.exit_request = None
        self.faults = 0
        self._body_rows = MIN_ROWS - 1
        self._count_cache = (-1, 0)

    # ================================================================ start

    def start(self):
        """Load state, recover from an unclean end, and open the last draft."""
        self.lib.ensure()
        loaded, config_ok = self.lib.load_json("config.json")
        for key, default in DEFAULT_CONFIG.items():
            value = loaded.get(key, default)
            if isinstance(default, bool):
                value = bool(value)
            elif isinstance(default, (int, float)):
                if not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0:
                    value = default
            elif not isinstance(value, str):
                value = default
            self.config[key] = value
        if config_ok and not loaded:
            self._save_config()
        self._use_ink(self.config["ink"])

        state, state_ok = self.lib.load_json("state.json")
        self.recovered = (not state_ok) or state.get("clean") is False
        for key in ("clock", "days", "cursors", "opened"):
            if not isinstance(state.get(key), dict):
                state[key] = {}
        if not isinstance(state.get("ordinal"), int):
            state["ordinal"] = 0
        self.state = state
        self.clock = DeckClock(state["clock"], self._now, boot=self._boot_id(),
                               trusted=self._clock_trusted())
        self.goals = goals_module.Goals(
            state["days"], self.config["goal_mode"], self.config["goal_words"]
        )
        if self.recovered:
            self.recovery_notes = self.lib.recover(self.clock.stamp())
            if not state_ok:
                self.recovery_notes.insert(0, "SESSION STATE UNREADABLE - STARTED FRESH")
        state["clean"] = False

        # A session that ended inside a book starts inside it again.
        if not self._book_resume():
            doc_id = state.get("last_doc")
            if not isinstance(doc_id, str) or not self._openable(doc_id):
                doc_id = self._fallback_document()
            self._open(doc_id)
        self._save_state()

        now = self._mono()
        self.mode_since = now
        if self.config["effects"]:
            self.boot_lines = self._boot_text()
            typed = sum(len(text) for text, _ in self.boot_lines)
            self.boot_until = now + typed / BOOT_CPS + BOOT_HOLD
            self.mode = MODE_BOOT
        else:
            self.mode = MODE_EDIT
            self._after_boot()

    def _boot_id(self):
        # What tells one power-on from the next. Only on the real deck: the
        # tests and a PC have no say in whether the date was confirmed.
        if self.strict:
            return None
        try:
            with open("/proc/sys/kernel/random/boot_id") as handle:
                return handle.read().strip() or None
        except OSError:
            return None

    # Signs that the system clock was set by something that knows the time.
    CLOCK_SOURCES = (
        "/run/magwrite/clock-set",              # the PC, over the cable (tools/deploy.sh)
        "/run/systemd/timesync/synchronized",   # a network time server
        "/sys/class/rtc/rtc0",                  # a clock chip with a battery
    )

    def _clock_trusted(self):
        return (not self.strict) and any(os.path.exists(path) for path in self.CLOCK_SOURCES)

    def _openable(self, doc_id):
        try:
            return self.lib.exists(doc_id)
        except LibraryError:
            return False

    def _fallback_document(self, exclude=None):
        """The most recently opened document, else the first, else a new one."""
        opened = self.state["opened"]
        candidates = [
            info.doc_id
            for section in (storage.SECTION_DOCUMENTS, storage.SECTION_JOURNAL)
            for info in self.lib.list(section) if info.doc_id != exclude
        ]
        if candidates:
            ranked = [(opened.get(doc_id, 0), doc_id) for doc_id in candidates]
            best = max(rank for rank, _ in ranked)
            return sorted(doc_id for rank, doc_id in ranked if rank == best)[0]
        return self.lib.create(self.lib.unused_name("untitled"))

    def _boot_text(self):
        count = sum(len(self.lib.list(section)) for section in storage.SECTIONS[:2])
        lines = [
            ("MAGWRITE UNIFIED WRITING SYSTEM " + __version__, BOLD),
            ("", NORMAL),
            ("STORAGE ........ OK  %d DOCUMENT%s" % (count, "" if count == 1 else "S"), NORMAL),
        ]
        if self.recovered:
            lines.append(("LAST SESSION ... POWER LOST", BOLD))
            lines.append(("                DRAFT RECOVERED FROM LAST AUTOSAVE", BOLD))
            for note in self.recovery_notes:
                lines.append(("                " + note, BOLD))
        else:
            lines.append(("LAST SESSION ... CLOSED CLEANLY", NORMAL))
        date = "DATE ........... %s  UNCONFIRMED" % self.clock.iso()
        if self.clock.suspect:
            date += " (%s)" % self.clock.suspect
        lines.append((date, NORMAL))
        if self.goals.target:
            lines.append((
                "GOAL ........... %d WORDS %s"
                % (self.goals.target, self.goals.mode.upper()), NORMAL,
            ))
        lines.append(("", NORMAL))
        lines.append(("> " + self._current_title(), BOLD))
        return lines

    def _current_title(self):
        if self.book is not None:
            return "%s: %s" % (self.book.title, self._book_heading())
        return storage.title_of(self.doc_id)

    def _history_id(self):
        return self._book_history_id() if self.book is not None else self.doc_id

    def _after_boot(self):
        self.mode = MODE_EDIT
        self.mode_since = self._mono()
        if self.config["start_in_menu"]:
            self.cmd_home()
        # HOME says it in its report line; only a start on the page needs telling.
        if self.recovered and not self.message and self.mode != MODE_HOME:
            note = "POWER WAS LOST - RECOVERED TO LAST AUTOSAVE"
            if self.recovery_notes:
                note += " - " + self.recovery_notes[0]
            self._say(note, sticky=True)

    # ============================================================ documents

    @property
    def dirty(self):
        return self.editor is not None and self.editor.revision != self.saved_revision

    @property
    def save_state(self):
        if self.save_error:
            return SAVE_FAILED
        return EDITED if self.dirty else SAVED

    def word_count(self):
        revision = (id(self.editor), self.editor.revision)
        if self._count_cache[0] != revision:
            if self.book is not None:
                count = neohtml.count_lines(self.editor.lines, self.book.sigils)
            else:
                count = words.count_lines(self.editor.lines)
            self._count_cache = (revision, count)
        return self._count_cache[1]

    def _open(self, doc_id, at_end=False):
        """Make ``doc_id`` the document being edited. Raises on read failure."""
        text = self.lib.read(doc_id)
        self._leave_book()
        cursor = self.state["cursors"].get(doc_id)
        if at_end or not (isinstance(cursor, list) and len(cursor) == 2):
            cursor = (None, None)
        try:
            editor = Editor(self.layout, text, cursor[0], cursor[1])
        except (TypeError, ValueError):
            editor = Editor(self.layout, text)
        self.editor = editor
        self.doc_id = doc_id
        self.saved_revision = editor.revision
        self.snapshot_revision = editor.revision
        self.first_dirty_at = None
        self.save_error = None
        self.last_snapshot_at = self._mono()
        self.top = 0
        self.goals.open(doc_id, self.word_count())
        self.state["last_doc"] = doc_id
        self.state["ordinal"] += 1
        self.state["opened"][doc_id] = self.state["ordinal"]
        # History always holds the text as it stood when the document was
        # opened; a no-op when it already matches the newest snapshot.
        if text:
            self._snapshot()

    def _store_cursor(self):
        if self.editor is None:
            return
        if self.book is not None:
            self._book_store_cursor()
        else:
            self.state["cursors"][self.doc_id] = [self.editor.row, self.editor.column]

    def _save_state(self):
        self.clock.touch()
        try:
            self.lib.save_json("state.json", self.state)
            return True
        except OSError:
            return False

    def _save_config(self):
        try:
            self.lib.save_json("config.json", self.config)
        except OSError:
            pass

    def save(self):
        """Write the open document atomically. Returns False on failure."""
        if self.editor is None:
            return True
        started = self._mono()
        revision = self.editor.revision
        try:
            if self.book is not None:
                self._book_save()
            else:
                self.lib.write(self.doc_id, self.editor.text)
        except (OSError, LibraryError, NeoError) as error:
            self.save_error = self._reason(error)
            self.retry_at = started + SAVE_RETRY_SECONDS
            return False
        self.saved_revision = revision
        self.first_dirty_at = None
        self.save_error = None
        self.saves += 1
        self.save_seconds = self._mono() - started
        if self.book is None:
            self.goals.update(self.doc_id, self.word_count(), self.clock.iso())
            self._store_cursor()
        self._save_state()
        return True

    def _snapshot(self, label=""):
        try:
            # A chapter's history holds its HTML, so nothing NEO put in the
            # file is missing from a snapshot.
            text = self._book_text() if self.book is not None else self.editor.text
            made = self.lib.snapshot(
                self._history_id(), text, self.clock.stamp(), label,
                keep=int(self.config["history_keep"]),
            )
        except (OSError, LibraryError, NeoError):
            return None
        self.snapshot_revision = self.editor.revision
        self.last_snapshot_at = self._mono()
        return made

    def _close_current(self):
        """Save and snapshot the open document. Returns False if save failed."""
        if self.editor is None:
            return True
        if self.dirty or self.save_error or (self.book is not None and self.book.meta_dirty):
            if not self.save():
                return False
        else:
            self._store_cursor()
        self._snapshot()
        return True

    def _switch(self, doc_id, at_end=False):
        if doc_id == self.doc_id:
            self._enter(MODE_EDIT)
            return True
        if not self._close_current():
            self._say("SAVE FAILED (%s) - STAYING ON THIS DOCUMENT" % self.save_error, error=True)
            return False
        try:
            self._open(doc_id, at_end)
        except (OSError, LibraryError) as error:
            self._say("CANNOT OPEN: " + storage._reason(error), error=True)
            return False
        self._save_state()
        self._enter(MODE_EDIT)
        return True

    def emergency_save(self):
        """Last-ditch save for the crash path. Returns where the text went."""
        if self.editor is None or not self.dirty:
            return None
        if self.book is not None:
            saved = self._book_emergency_save()
            if saved:
                return saved
            try:
                path = os.path.join(self.lib.root, "RESCUED-CHAPTER.html")
                with open(path, "wb") as handle:
                    handle.write(self._book_text().encode("utf-8", "surrogateescape"))
                return path
            except Exception:
                return None
        try:
            self.lib.write(self.doc_id, self.editor.text)
            return self.lib.path(self.doc_id)
        except Exception:
            pass
        try:
            path = os.path.join(self.lib.root, "RESCUED-TEXT.md")
            with open(path, "wb") as handle:
                handle.write(storage.encode_text(self.editor.text))
            return path
        except Exception:
            return None

    def shutdown(self):
        """Clean end of session. Returns False if the draft could not be saved."""
        if not self._close_current():
            return False
        self.state["clean"] = True
        self._save_state()
        return True

    # ================================================================ input

    def key(self, name):
        """Apply one key. Never raises unless ``strict``."""
        try:
            self._key(name)
        except Exception:
            self._fault()

    def tick(self):
        """Run timers: boot, messages, pending work, autosave, snapshots."""
        try:
            self._tick()
        except Exception:
            self._fault()

    def _fault(self):
        if self.strict:
            raise
        self.faults += 1
        detail = traceback.format_exc()
        try:
            with open(os.path.join(self.lib.state_dir, "fault.log"), "a", encoding="utf-8") as log:
                log.write(detail + "\n")
        except Exception:
            pass
        self.prompt = None
        self.confirm = None
        self.choice = None
        self.pending = None
        self.trail = []
        self.mode = MODE_EDIT
        last = detail.strip().splitlines()[-1] if detail.strip() else "UNKNOWN"
        self.message = Message("INTERNAL FAULT: " + last, self._mono(), None, True)

    def _key(self, name):
        if name == "resize" or not name:
            return
        if self.mode == MODE_OFF:
            return                  # saved and going: nothing is listening
        if self.message and self.message.until is None:
            self.message = None
        if self.mode == MODE_BOOT:
            self._after_boot()
            if self.config["start_in_menu"]:
                # The key that cut the start-up short is not a menu choice:
                # the menu's letters act at once, and it was pressed blind.
                return
        if name in STRIP_KEYS:
            self._strip_key(name)
            return
        if self.peek:
            self.peek = 0       # any key on the keyboard returns to the cursor
        if self.confirm:
            self._confirm_key(name)
        elif self.choice:
            self._choice_key(name)
        elif self.prompt:
            self._prompt_key(name)
        elif self.mode == MODE_EDIT:
            self._edit_key(name)
        elif self.mode in MENU_MODES:
            self._menu_key(name)
        elif self.mode == MODE_DOCS:
            self._docs_key(name)
        elif self.mode == MODE_HISTORY:
            self._history_key(name)
        elif self.mode == MODE_HELP:
            self._help_key(name)
        elif self.mode == MODE_INK:
            self._ink_key(name)
        elif self.mode == MODE_SHELF:
            self._shelf_key(name)
        elif self.mode in (MODE_OUTLINE, MODE_DARLINGS):
            if self.book is None:
                self._enter(MODE_EDIT)
            elif self.mode == MODE_OUTLINE:
                self._outline_key(name)
            else:
                self._darlings_key(name)

    def _tick(self):
        now = self._mono()
        if self.mode == MODE_BOOT and now >= self.boot_until:
            self._after_boot()
        if self.mode == MODE_OFF:
            if now - self.mode_since >= OFF_SECONDS:
                self.exit_request = self.off_request
            return
        message = self.message
        if message and message.until is not None and now >= message.until:
            self.message = None
        if self.pending and self._drawn_since_pending:
            work, self.pending = self.pending, None
            work()
            return
        if self.editor is None:
            return
        self._sprint_tick()
        self._goal_tick(now)
        if self.dirty and now >= self.retry_at:
            idle = float(self.config["autosave_idle_seconds"])
            # A save that takes long (a big file on a slow card) must not come
            # round so often that it is all the deck does.
            age = max(float(self.config["autosave_max_age_seconds"]),
                      min(30.0, 25.0 * self.save_seconds))
            first = self.first_dirty_at if self.first_dirty_at is not None else now
            if now - self.last_edit_at >= idle or now - first >= age:
                self.save()
        elif self.editor.revision != self.snapshot_revision:
            interval = 60.0 * float(self.config["snapshot_minutes"])
            if interval > 0 and now - self.last_snapshot_at >= interval:
                self._snapshot()

    def _goal_tick(self, now):
        """Say so, once, when the writing crosses the word goal."""
        if self.mode != MODE_EDIT or self.prompt or self.confirm or self.choice:
            return
        if self.book is not None:
            key, count = self._goal_key(), self._book_words()
        else:
            key, count = self.doc_id, self.word_count()
        day = self.clock.iso()
        done, target = self.goals.progress(day, key, count)
        met = target > 0 and done >= target
        seen = (day, self.goals.mode, target)
        if seen != self._goal_seen:
            # A new day or a new goal: where it stands now is not news.
            self._goal_seen = seen
            self._goal_was = met
            self._goal_told = False
            return
        if met and not self._goal_was and not self._goal_told:
            self._goal_told = True      # once: not again for dipping under and back
            self._say("GOAL REACHED  %s WORDS %s" % (
                goals_module.counter(done), self.goals.mode.upper()))
            self.flash_until = now + FLASH_SECONDS
        self._goal_was = met

    @property
    def animating(self):
        """True while something is being typed out and needs fast redraws."""
        now = self._mono()
        if self.mode in (MODE_BOOT, MODE_OFF) or self.pending or now < self.flash_until:
            return True
        if self.mode != MODE_EDIT and now - self.mode_since < 0.6:
            return True
        return bool(self.message and now - self.message.since < 1.5)

    # ---------------------------------------------------------- editing keys

    def _edit_key(self, name):
        editor = self.editor
        before = editor.revision
        page = max(1, self._body_rows - 1)
        if self.book is not None and self._book_edit_key(name):
            # (a chapter change swaps the editor: that is not an edit)
            if self.editor is editor and editor.revision != before:
                self._edited()
            return
        self.found = None
        if self.sel is not None and (self._sel_at != (editor, editor.revision) or name == "esc"):
            self.sel = None             # a mark does not outlive an edit
            if name == "esc":
                return
        if len(name) == 1:
            if name.isprintable():
                editor.insert(name)
        elif name == "enter":
            editor.newline()
        elif name == "alt+/":
            self.cmd_find()
        elif name == "ctrl+g":
            self._find(1)
        elif name == "ctrl+r":
            self._find(-1)
        elif name == "alt+m":
            self.cmd_select()
        elif name == "alt+c":
            self.cmd_cut()
        elif name == "alt+w":
            self.cmd_copy()
        elif name == "alt+p":
            self.cmd_paste()
        elif name == "tab":
            editor.insert("    ")
        elif name == "backspace":
            editor.backspace()
        elif name in ("delete", "ctrl+d"):
            editor.delete()
        elif name in ("ctrl+w", "alt+backspace"):
            editor.delete_word_back()
        elif name == "ctrl+k":
            editor.kill_line()
        elif name == "ctrl+z":
            if not editor.undo():
                self._say("NOTHING TO UNDO")
        elif name in ("ctrl+y", "alt+z"):
            if not editor.redo():
                self._say("NOTHING TO REDO")
        elif name in ("left", "ctrl+b"):
            editor.move_left()
        elif name in ("right", "ctrl+f"):
            editor.move_right()
        elif name in ("up", "ctrl+p"):
            editor.move_rows(-1)
        elif name in ("down", "ctrl+n"):
            editor.move_rows(1)
        elif name in ("home", "ctrl+a"):
            editor.row_start()
        elif name in ("end", "ctrl+e"):
            editor.row_end()
        elif name in ("alt+b", "ctrl+left", "alt+left"):
            editor.word_left()
        elif name in ("alt+f", "ctrl+right", "alt+right"):
            editor.word_right()
        elif name in ("pageup", "alt+v"):
            editor.move_rows(-page)
        elif name in ("pagedown", "ctrl+v"):
            editor.move_rows(page)
        elif name in ("alt+t", "ctrl+home"):
            editor.doc_start()
        elif name in ("alt+e", "ctrl+end"):
            editor.doc_end()
        elif name == "ctrl+s":
            self.cmd_save()
        elif name in ("esc", "ctrl+o"):
            self.cmd_menu()
        elif name == "alt+d":
            self.cmd_documents()
        elif name == "alt+l":
            self.cmd_bookshelf()
        elif name == "alt+o":
            self.cmd_outline()
        elif name == "alt+n":
            self.cmd_new()
        elif name == "alt+j":
            self.cmd_journal()
        elif name == "alt+r":
            self.cmd_rename()
        elif name == "alt+h":
            self.cmd_history()
        elif name == "alt+g":
            self.cmd_goal()
        elif name == "alt+x":
            self.cmd_export()
        elif name == "alt+k":
            self.cmd_help()
        elif name == "alt+q":
            self.cmd_quit()
        if editor.revision != before:
            self._edited()

    # ======================================================= control strip
    #
    # The lid carries a jog dial and three keys. The keys arrive as F1, F2
    # and F3 and the dial's push as F4 (see CONTROLS.md); the dial's turning
    # arrives as "dial+" (clockwise) and "dial-".
    #
    #   F1      the page menu; from that menu, back to the page
    #   F2      the outline in a book, the document list otherwise; again to close
    #   F3      the next ink colour
    #   dial    on the page, rolls the text like a typewriter's platen, and
    #           the cursor stays where it was; in a menu or list, moves the
    #           selection
    #   push    on the page, returns to the cursor; in a menu or list, chooses

    DIAL_ROWS = 2       # rows of text for each click of the dial

    def _strip_key(self, name):
        if self.confirm or self.choice:
            return              # a yes or no is answered on the keyboard
        turn = {"dial+": 1, "dial-": -1}.get(name, 0)
        if self.prompt:
            if name == "f4":
                self._key("enter")
            elif name == "f1":
                self._key("esc")
            return
        if name == "f3":
            self.cmd_next_ink()
        elif self.mode == MODE_EDIT:
            if turn:
                if not self.peek:
                    self._say("READING BACK - PUSH THE DIAL TO RETURN")
                self.peek += turn * self.DIAL_ROWS
            elif name == "f4":
                self.peek = 0
            elif name == "f1":
                self.peek = 0
                self.cmd_menu()
            elif name == "f2":
                self.peek = 0
                self._strip_list()
        elif turn:
            self._key("down" if turn > 0 else "up")
        elif name == "f4":
            self._key("enter")
        elif name == "f1":
            if self.mode == MODE_MENU:
                self._enter(MODE_EDIT)
            else:
                self._enter(MODE_EDIT)
                self.cmd_menu()
        elif name == "f2":
            showing = MODE_OUTLINE if self.book is not None else MODE_DOCS
            if self.mode == showing:
                self._enter(MODE_EDIT)
            else:
                self._enter(MODE_EDIT)
                self._strip_list()

    def _strip_list(self):
        if self.book is not None:
            self.cmd_outline()
        else:
            self.cmd_documents()

    def cmd_next_ink(self):
        names = [ink[0] for ink in INKS]
        self._use_ink(names[(names.index(self.ink_name) + 1) % len(names)])
        self.config["ink"] = self.ink_name
        self._save_config()
        self._say("INK: " + self.ink_name)

    def _follow(self, index, rows):
        """Scroll so the cursor's row (``index``) is on the page."""
        if index < self.top:
            self.top = index
            return
        hold = rows
        if self.config["typewriter_scroll"] and rows >= 9:
            hold = rows - rows // 3
        if index >= self.top + hold:
            self.top = index - hold + 1

    def _view_top(self, lines, rows):
        """The first row to draw: where the cursor wants it, moved by however
        far the dial has rolled the page, and kept inside the text."""
        if not self.peek:
            return self.top
        last = max(0, self.layout.total_rows(lines) - rows)
        top = min(max(0, self.top + self.peek), max(last, self.top))
        self.peek = top - self.top
        return top

    def _edited(self):
        now = self._mono()
        self.last_edit_at = now
        if self.first_dirty_at is None:
            self.first_dirty_at = now

    # ------------------------------------------------------- prompt/confirm

    def _ask(self, label, text, hint, on_submit):
        self.prompt = Prompt(label, text, hint, on_submit)

    def _prompt_key(self, name):
        prompt = self.prompt
        if name == "esc":
            self.prompt = None
        elif name == "enter":
            try:
                prompt.on_submit(prompt.text)
            except (ValueError, LibraryError) as error:
                self._say(str(error).upper() or "NOT ACCEPTED", error=True)
                return
            except OSError as error:
                self._say(storage._reason(error), error=True)
                return
            if self.prompt is prompt:
                self.prompt = None
        elif name == "backspace":
            prompt.text = prompt.text[:-1]
        elif name in ("ctrl+u", "ctrl+w", "alt+backspace"):
            prompt.text = ""
        elif len(name) == 1 and name.isprintable() and len(prompt.text) < 80:
            prompt.text += name

    def _confirm_key(self, name):
        confirm = self.confirm
        self.confirm = None
        if name in ("y", "Y"):
            confirm.on_yes()

    def _choice_key(self, name):
        choice = self.choice
        self.choice = None
        action = choice.options.get(name.lower()) if len(name) == 1 else None
        if action:
            action()

    def _say(self, text, sticky=False, error=False):
        now = self._mono()
        sticky = sticky or error
        self.message = Message(text, now, None if sticky else now + MESSAGE_SECONDS, error)

    def _enter(self, mode):
        if mode == MODE_EDIT:
            self.trail = []
        self.mode = mode
        self.mode_since = self._mono()

    def _back(self):
        # ESC goes out one level: to the menu a screen was opened from (and
        # that menu is as it was left), or to the page if a key chord opened
        # it from there.
        if self.trail:
            self.mode = self.trail.pop()
            self.mode_since = self._mono()
        else:
            self._enter(MODE_EDIT)

    # ============================================================= commands

    def cmd_save(self):
        if not self.save():
            self._say("SAVE FAILED: " + str(self.save_error), error=True)
            return
        made = self._snapshot("manual")
        if made:
            self._say("SAVED - SNAPSHOT %d KEPT" % made.sequence)
        else:
            self._say("SAVED - NO CHANGE SINCE LAST SNAPSHOT")

    @property
    def menu_index(self):
        return self.menu_at[self.mode if self.mode in MENU_MODES else MODE_MENU]

    @menu_index.setter
    def menu_index(self, value):
        self.menu_at[self.mode if self.mode in MENU_MODES else MODE_MENU] = value

    def cmd_menu(self):
        """The page menu: the tools for whatever is open."""
        self.menu_at[MODE_MENU] = 0
        self.trail = []
        self._enter(MODE_MENU)

    def cmd_home(self):
        """HOME, the main menu. Going there puts the words on the card."""
        if self.editor is not None and self.dirty and not self.save():
            self._say("SAVE FAILED: " + str(self.save_error), error=True)
        self.menu_at[MODE_HOME] = 0
        self.trail = []
        self._enter(MODE_HOME)

    def cmd_resume(self):
        self._enter(MODE_EDIT)

    def cmd_setup(self):
        self.menu_at[MODE_SETUP] = 0
        self._enter(MODE_SETUP)

    def cmd_documents_list(self):
        self.cmd_documents(storage.SECTION_DOCUMENTS)

    def cmd_new_any(self):
        self.choice = Choice(
            "NEW:  D DOCUMENT   B BOOK   J JOURNAL ENTRY   (ESC)",
            {"d": self.cmd_new, "b": lambda: self._new_book(None), "j": self.cmd_journal},
        )

    def cmd_terminal(self):
        """The Linux prompt, as a visit: ``exit`` there comes back to HOME.
        The display layer runs it (``tui.terminal``)."""
        if self.editor is not None and (self.dirty or self.save_error) and not self.save():
            self._say("SAVE FAILED (%s) - NOT LEAVING THE PAGE" % self.save_error, error=True)
            return
        self._store_cursor()
        self._save_state()
        self.shell_request = True

    def _use_ink(self, name):
        """Make ``name`` the colour of the text (an unknown name: the default)."""
        names = [ink[0] for ink in INKS]
        index = names.index(name) if name in names else 0
        self.ink_name = names[index]
        self.ink = INKS[index][1:]
        self.trim = TRIMS.get(self.ink_name, self.ink[:2])
        return index

    def cmd_ink(self):
        self.ink_before = self.ink_name
        self.ink_index = self._use_ink(self.ink_name)
        self._enter(MODE_INK)

    def _ink_key(self, name):
        step = self._step(name)
        if step:
            # Moving tries the ink at once: the whole screen changes colour.
            self.ink_index = min(max(0, self.ink_index + step), len(INKS) - 1)
            self._use_ink(INKS[self.ink_index][0])
        elif name == "enter":
            self.config["ink"] = self.ink_name
            self._save_config()
            self._back()
            self._say("INK: " + self.ink_name)
        elif name in ("esc", "q", "ctrl+o"):
            self._use_ink(self.ink_before)
            self._back()

    def cmd_help(self):
        self.help_top = 0
        self._enter(MODE_HELP)

    def cmd_documents(self, section=None):
        if section is None:
            section = storage.section_of(self.doc_id) if self.doc_id else storage.SECTION_DOCUMENTS
        self.docs_section = section
        self._load_docs()
        self.docs_index = 0
        for index, info in enumerate(self.docs):
            if info.doc_id == self.doc_id:
                self.docs_index = index
        self._enter(MODE_DOCS)

    def _load_docs(self):
        items = self.lib.list(self.docs_section)
        opened = self.state["opened"]
        if self.docs_section == storage.SECTION_JOURNAL:
            items.sort(key=lambda info: info.doc_id, reverse=True)
        elif self.docs_section == storage.SECTION_DOCUMENTS:
            # Most recently opened first, by open ordinal rather than file
            # time: the deck has no clock worth sorting by.
            items.sort(key=lambda info: (-opened.get(info.doc_id, 0), info.doc_id.lower()))
        self.docs = items
        self.docs_index = min(self.docs_index, max(0, len(items) - 1))

    def cmd_new(self):
        self._ask("NEW DOCUMENT", "", "Type a name. ENTER creates it, ESC cancels.",
                  self._create_document)

    def _create_document(self, name):
        if not self._close_current():
            raise LibraryError("SAVE FAILED - NOT SWITCHING")
        doc_id = self.lib.create(name)
        self._switch(doc_id)

    def cmd_journal(self):
        """Open today's journal entry, confirming the date first if needed."""
        if self.clock.confirmed:
            self._open_journal()
        else:
            self.cmd_date(then=self._open_journal)

    def cmd_date(self, then=None):
        reason = self.clock.suspect or "THIS DECK HAS NO CLOCK BATTERY"
        hint = "ENTER if right, else YYYY-MM-DD. (%s)" % reason

        def submit(text):
            try:
                date = self.clock.parse(text)
            except ValueError:
                raise ValueError("NOT A DATE - USE YYYY-MM-DD")
            self.clock.confirm(date)
            self._save_state()
            if then:
                then()
            else:
                self._say("DATE SET: " + self.clock.iso())

        self._ask("TODAY IS", self.clock.iso(), hint, submit)

    def _open_journal(self):
        today = self.clock.today()
        doc_id = self.lib.journal_id(today.isoformat())
        if not self.lib.exists(doc_id):
            heading = "# %s %s\n\n" % (today.isoformat(), today.strftime("%A"))
            try:
                self.lib.write(doc_id, heading)
            except OSError as error:
                self._say("CANNOT CREATE ENTRY: " + storage._reason(error), error=True)
                return
        # Append-oriented: sitting down continues the entry where it stopped.
        self._switch(doc_id, at_end=True)

    def cmd_rename(self, doc_id=None):
        if doc_id is None and self.book is not None:
            self.cmd_chapter_title()
            return
        doc_id = doc_id or self.doc_id
        if storage.section_of(doc_id) == storage.SECTION_JOURNAL:
            self._say("JOURNAL ENTRIES ARE NAMED BY THEIR DATE", error=True)
            return
        self._ask("RENAME TO", storage.title_of(doc_id),
                  "ENTER renames, ESC cancels.",
                  lambda name: self._rename(doc_id, name))

    def _rename(self, doc_id, name):
        current = doc_id == self.doc_id
        if current and (self.dirty or self.save_error) and not self.save():
            raise LibraryError("SAVE FAILED - NOT RENAMED")
        new_id = self.lib.rename(doc_id, name)
        self._moved(doc_id, new_id)
        self._say("RENAMED TO " + storage.title_of(new_id))

    def _moved(self, old_id, new_id):
        for table in (self.state["cursors"], self.state["opened"]):
            if old_id in table:
                table[new_id] = table.pop(old_id)
        self.goals.rename(old_id, new_id)
        if old_id == self.doc_id:
            self.doc_id = new_id
            self.state["last_doc"] = new_id
        self._save_state()
        if self.mode == MODE_DOCS:
            self._load_docs()

    def cmd_archive(self, doc_id=None):
        if doc_id is None and self.book is not None:
            self._say("BOOKS STAY ON THEIR SHELF - THE DECK DOES NOT REMOVE THEM")
            return
        doc_id = doc_id or self.doc_id
        archived = storage.section_of(doc_id) == storage.SECTION_ARCHIVE
        verb = "RESTORE" if archived else "ARCHIVE"
        self.confirm = Confirm(
            "%s '%s'? (Y/N)" % (verb, storage.title_of(doc_id)),
            lambda: self._archive(doc_id),
        )

    def _archive(self, doc_id):
        archived = storage.section_of(doc_id) == storage.SECTION_ARCHIVE
        current = doc_id == self.doc_id
        try:
            if current and not self._close_current():
                raise LibraryError("SAVE FAILED - NOT MOVED")
            new_id = self.lib.unarchive(doc_id) if archived else self.lib.archive(doc_id)
        except LibraryError as error:
            self._say(str(error), error=True)
            return
        self._moved(doc_id, new_id)
        if current and not archived:
            # The writer should not be left editing a file in the archive.
            try:
                self._open(self._fallback_document(exclude=new_id))
            except (OSError, LibraryError) as error:
                self._say("CANNOT OPEN: " + storage._reason(error), error=True)
            self._save_state()
        if self.mode == MODE_DOCS:
            self._load_docs()
        self._say("%s: %s" % ("RESTORED" if archived else "ARCHIVED", storage.title_of(new_id)))

    def cmd_history(self):
        if self.dirty:
            self.save()
        try:
            self.snaps = list(reversed(self.lib.snapshots(self._history_id())))
        except LibraryError:
            self.snaps = []
        self.snaps_index = 0
        self._enter(MODE_HISTORY)

    def _restore(self, snapshot):
        try:
            text = self.lib.read_snapshot(snapshot)
        except OSError as error:
            self._say("CANNOT READ SNAPSHOT: " + storage._reason(error), error=True)
            return
        # Keep what is on screen now before replacing it, so a restore can
        # itself be undone from history (and with CTRL+Z in this session).
        self.save()
        self._snapshot("restore")
        if self.book is not None:
            changed = not self.read_only and self._book_restore(text)
        else:
            changed = self.editor.replace_all(text)
        if changed:
            self._edited()
        self._enter(MODE_EDIT)
        self._say("RESTORED SNAPSHOT %d - CTRL+Z UNDOES" % snapshot.sequence)

    def cmd_goal(self):
        current = "%d %s" % (self.goals.target, self.goals.mode[0])

        def submit(text):
            try:
                target, mode = goals_module.parse_goal(text)
            except ValueError:
                raise ValueError("TYPE WORDS THEN D OR S, e.g. 500 D")
            self.goals.set(target, mode)
            self.config["goal_words"] = self.goals.target
            self.config["goal_mode"] = self.goals.mode
            self._save_config()
            if target:
                self._say("GOAL: %d WORDS %s" % (target, self.goals.mode.upper()))
            else:
                self._say("GOAL OFF")

        self._ask("WORD GOAL", current,
                  "Words, then D for daily or S for session. 0 turns it off.", submit)

    def cmd_export(self):
        self._say("EXPORTING TO USB ...", sticky=True)
        self.pending = self._export
        self._drawn_since_pending = False

    def _export(self):
        if self.dirty and not self.save():
            self._say("SAVE FAILED - NOT EXPORTED: " + str(self.save_error), error=True)
            return
        try:
            result = self._usb_export(
                self.lib.root, self.clock.stamp(),
                include_history=bool(self.config["export_history"]),
            )
        except export.ExportError as error:
            self._say("EXPORT FAILED: " + str(error), error=True)
            return
        except Exception as error:  # the device half has never been run
            self._say("EXPORT FAILED: %s" % (str(error).upper() or error.__class__.__name__), error=True)
            return
        self._say(result, sticky=True)

    # ------------------------------------------------------------------ find

    def cmd_find(self):
        """Ask what to look for in this document or chapter, and go to it."""
        if self.editor is None:
            return

        def submit(text):
            if not text:
                raise ValueError("FIND WHAT?")
            self.find_text = text
            self._find(1)

        self._ask("FIND", self.find_text,
                  "ENTER finds it. Then CTRL+G is the next one, CTRL+R the one before.", submit)

    def _find(self, step):
        """Go to the next (or the previous) place the text is, either case."""
        wanted = self.find_text
        if not wanted:
            self.cmd_find()
            return
        editor = self.editor
        needle = wanted.lower()
        spots = []
        for row, line in enumerate(editor.lines):
            low = line.lower()
            if len(low) != len(line):
                low = line              # a letter whose small form is longer
            at = low.find(needle)
            while at >= 0:
                spots.append((row, at))
                at = low.find(needle, at + 1)
        if not spots:
            self._say("NOT FOUND: " + wanted)
            return
        here = (editor.row, editor.column)
        if step > 0:
            later = [spot for spot in spots if spot > here]
            spot, wrapped = (later[0], "") if later else (spots[0], " (BACK AT THE TOP)")
        else:
            earlier = [spot for spot in spots if spot < here]
            spot, wrapped = (earlier[-1], "") if earlier else (spots[-1], " (ROUND TO THE END)")
        editor.place(spot[0], spot[1])
        self.peek = 0
        self.found = (editor, editor.revision, spot[0], spot[1], len(needle))
        self._say("FOUND %d OF %d%s - CTRL+G NEXT, CTRL+R BACK" % (
            spots.index(spot) + 1, len(spots), wrapped))

    # -------------------------------------------------- cut, copy and paste

    def _documents_only(self):
        if self.book is None and self.editor is not None:
            return True
        self._say("THAT IS FOR DOCUMENTS - IN A BOOK, ALT+C CUTS TO DARLINGS")
        return False

    def cmd_select(self):
        """Start (or drop) a selection at the cursor."""
        if not self._documents_only():
            return
        if self.sel is not None:
            self.sel = None
            self._say("MARK DROPPED")
            return
        editor = self.editor
        self.sel = (editor.row, editor.column)
        self._sel_at = (editor, editor.revision)
        self._say("MARKED - MOVE, THEN ALT+C CUTS, ALT+W COPIES (ESC DROPS)")

    def _selection(self):
        """((row, column), (row, column)) in order, or None with no mark."""
        editor = self.editor
        if self.sel is None or self._sel_at != (editor, editor.revision):
            return None
        return tuple(sorted((self.sel, (editor.row, editor.column))))

    def _take(self, cut):
        if not self._documents_only():
            return
        editor = self.editor
        span = self._selection()
        self.sel = None
        if span is None:
            # No mark: the whole paragraph, which pastes back as a paragraph.
            text = editor.line + "\n"
            if cut and text.strip():
                row = editor.row
                editor.replace_lines(row, 1, [], (min(row, max(0, len(editor.lines) - 2)), 0))
        else:
            text = editor.text_between(*span)
            if cut:
                editor.cut_between(*span)
        if cut:
            self._edited()      # (said here too: the page menu also cuts)
        if not text.strip():
            self._say("NOTHING THERE TO " + ("CUT" if cut else "COPY"))
            return
        self.clip = text
        self._say("%s %d WORDS - ALT+P PASTES" % ("CUT" if cut else "COPIED", words.count_text(text)))

    def cmd_cut(self):
        self._take(True)

    def cmd_copy(self):
        self._take(False)

    def cmd_paste(self):
        if not self._documents_only():
            return
        if not self.clip:
            self._say("NOTHING TO PASTE")
            return
        editor = self.editor
        self.sel = None
        if self.clip.endswith("\n"):
            editor.place(editor.row, 0)     # whole paragraphs go in above this one
        editor.insert(self.clip)
        self._edited()
        self._say("PASTED %d WORDS" % words.count_text(self.clip))

    def cmd_quit(self):
        self._leave("shell")

    def cmd_poweroff(self):
        self.confirm = Confirm("POWER OFF THE DECK? (Y/N)", lambda: self._leave("poweroff"))

    def _leave(self, request):
        if self.shutdown():
            if request == "poweroff" and self.config["effects"]:
                self.off_request = request
                self.message = None
                self._enter(MODE_OFF)
            else:
                self.exit_request = request
        else:
            self._enter(MODE_EDIT)
            self._say(
                "SAVE FAILED (%s) - NOT LEAVING, TEXT IS STILL IN MEMORY" % self.save_error,
                error=True,
            )

    # ----------------------------------------------------------- list modes

    # Three menus, one tree. HOME is the root: places to go and the deck
    # itself. The page menu holds the tools for whatever is open, and is the
    # level between the page and HOME. SETUP hangs off HOME. In all of them
    # every item is one letter away, ENTER goes in and ESC goes out.
    HOME_WRITE = (
        ("enter", "RESUME", "cmd_resume"),
        ("b", "BOOKS", "cmd_bookshelf"),
        ("d", "DOCUMENTS", "cmd_documents_list"),
        ("j", "JOURNAL", "cmd_journal_list"),
        ("n", "NEW ...", "cmd_new_any"),
    )
    HOME_DECK = (
        ("x", "EXPORT TO USB STICK", "cmd_export"),
        ("s", "SETUP", "cmd_setup"),
        ("t", "TERMINAL", "cmd_terminal"),
        ("p", "POWER OFF", "cmd_poweroff"),
    )
    SETUP = (
        ("i", "INK COLOUR", "cmd_ink"),
        ("t", "TODAY'S DATE", "cmd_date"),
        ("g", "DAILY / SESSION WORD GOAL", "cmd_goal"),
        ("k", "KEYS", "cmd_help"),
    )
    BACK = (("enter", "BACK TO THE PAGE", "cmd_resume"),)
    MENU_DOC = (
        ("r", "RENAME", "cmd_rename"),
        ("a", "MOVE TO ARCHIVE", "cmd_archive"),
        ("h", "HISTORY", "cmd_history"),
        ("g", "WORD GOAL", "cmd_goal"),
        ("f", "FIND", "cmd_find"),
        ("m", "MARK TEXT", "cmd_select"),
        ("c", "CUT", "cmd_cut"),
        ("w", "COPY", "cmd_copy"),
        ("p", "PASTE", "cmd_paste"),
    )
    MENU_BOOK = (
        ("o", "OUTLINE", "cmd_outline"),
        (",", "PREVIOUS CHAPTER", "cmd_previous_chapter"),
        (".", "NEXT CHAPTER", "cmd_next_chapter"),
        ("n", "NEW CHAPTER", "cmd_new_chapter"),
        ("r", "CHAPTER TITLE", "cmd_chapter_title"),
        ("h", "CHAPTER HISTORY", "cmd_history"),
        ("f", "FIND", "cmd_find"),
    )
    MENU_TOOLS = (
        ("s", "WORD SPRINT", "cmd_sprint"),
        ("w", "WORD GOAL FOR THE BOOK", "cmd_book_goal"),
        ("g", "DAILY / SESSION WORD GOAL", "cmd_goal"),
        ("y", "POETRY PARAGRAPH ON / OFF", "cmd_poetry"),
        ("u", "FLUSH PARAGRAPH ON / OFF", "cmd_flush"),
        ("m", "MARK PARAGRAPHS TO CUT", "cmd_mark"),
        ("c", "CUT PARAGRAPH TO DARLINGS", "cmd_darling"),
        ("d", "DARLINGS", "cmd_darlings"),
    )
    # Flat, in the order the arrows walk: down the left column, then the right.
    HOME = HOME_WRITE + HOME_DECK
    MENU = BACK + MENU_DOC
    BOOK_MENU = BACK + MENU_BOOK + MENU_TOOLS

    def _menu_columns(self, mode=None):
        """[(heading, items)] for the left column and for the right."""
        mode = mode or self.mode
        if mode == MODE_HOME:
            return ([("WRITE", self.HOME_WRITE)], [("DECK", self.HOME_DECK)])
        if mode == MODE_SETUP:
            return ([("THE DECK", self.SETUP)], [])
        if self.book is not None:
            return ([("THIS BOOK", self.BACK + self.MENU_BOOK)], [("TOOLS", self.MENU_TOOLS)])
        return ([("THIS DOCUMENT", self.BACK + self.MENU_DOC)], [])

    def cmd_journal_list(self):
        self.cmd_documents(storage.SECTION_JOURNAL)

    def cmd_archive_list(self):
        self.cmd_documents(storage.SECTION_ARCHIVE)

    def _menu(self, mode=None):
        left, right = self._menu_columns(mode)
        return tuple(item for _, items in left + right for item in items)

    @staticmethod
    def _step(name):
        if name in ("up", "k", "ctrl+p"):
            return -1
        if name in ("down", "j", "ctrl+n"):
            return 1
        return 0

    def _menu_key(self, name):
        """HOME, the page menu and SETUP: one set of keys for all three."""
        origin = self.mode
        menu = self._menu()
        # J and K are menu letters, so only the arrows and chords move.
        step = -1 if name in ("up", "ctrl+p") else 1 if name in ("down", "ctrl+n") else 0
        if step:
            self.menu_index = (self.menu_index + step) % len(menu)
            return
        if name in ("left", "right", "tab"):
            # Across to the other column, staying near the same row.
            left = sum(len(items) for _, items in self._menu_columns()[0])
            if left < len(menu):
                if self.menu_index < left:
                    self.menu_index = left + min(self.menu_index, len(menu) - left - 1)
                else:
                    self.menu_index = min(left - 1, self.menu_index - left)
            return
        if name == "esc":
            # Out one level: the page menu to HOME, SETUP to HOME. HOME is
            # the top; there is nowhere further out.
            if origin == MODE_MENU:
                self.cmd_home()
            elif origin == MODE_SETUP:
                self._back()
                if self.mode == MODE_EDIT:
                    self.cmd_home()
            else:
                self._say("THIS IS HOME - ENTER RESUMES THE PAGE")
            return
        if name == "ctrl+o":
            # The page-menu key: from that menu back to the page, from the
            # others to that menu.
            if origin == MODE_MENU:
                self._enter(MODE_EDIT)
            else:
                self._enter(MODE_EDIT)
                self.cmd_menu()
            return
        chosen = None
        if name == "enter":
            chosen = menu[self.menu_index]
        elif len(name) == 1:
            for item in menu:
                if item[0] == name.lower():
                    chosen = item
        if not chosen:
            return
        trail = self.trail + [origin]
        getattr(self, chosen[2])()
        if self.mode == origin:
            # Nothing opened. A tool from the page menu did its work on the
            # page (or is asking about it): show the page. HOME and SETUP
            # stay up, under any question, so cancelling leaves you there.
            if origin == MODE_MENU:
                self._enter(MODE_EDIT)
        elif self.mode != MODE_EDIT:
            self.trail = trail      # a list or a menu: ESC comes back here

    def _docs_key(self, name):
        step = self._step(name)
        page = max(1, self._body_rows - 5)
        if name == "pageup":
            step = -page
        elif name == "pagedown":
            step = page
        if step and self.docs:
            self.docs_index = min(max(0, self.docs_index + step), len(self.docs) - 1)
            return
        selected = self.docs[self.docs_index] if self.docs else None
        if name in ("esc", "q", "ctrl+o"):
            self._back()
        elif name in ("tab", "right", "left", "s"):
            order = storage.SECTIONS
            move = -1 if name == "left" else 1
            self.docs_section = order[(order.index(self.docs_section) + move) % len(order)]
            self.docs_index = 0
            self._load_docs()
            self.mode_since = self._mono()
        elif name == "n":
            if self.docs_section == storage.SECTION_JOURNAL:
                self.cmd_journal()
            else:
                self.cmd_new()
        elif selected is None:
            return
        elif name in ("enter", "o"):
            self._switch(selected.doc_id)
        elif name == "r":
            self.cmd_rename(selected.doc_id)
        elif name == "a":
            self.cmd_archive(selected.doc_id)

    def _history_key(self, name):
        step = self._step(name)
        if step and self.snaps:
            self.snaps_index = min(max(0, self.snaps_index + step), len(self.snaps) - 1)
        elif name in ("esc", "q", "ctrl+o"):
            self._back()
        elif name == "enter" and self.snaps:
            snapshot = self.snaps[self.snaps_index]
            self.confirm = Confirm(
                "REPLACE TEXT WITH SNAPSHOT %d? (Y/N)" % snapshot.sequence,
                lambda: self._restore(snapshot),
            )

    def _help_key(self, name):
        step = self._step(name)
        if name == "pagedown" or name == " ":
            step = max(1, self._body_rows - 3)
        elif name == "pageup":
            step = -max(1, self._body_rows - 3)
        if step:
            limit = max(0, len(HELP) - max(1, self._body_rows - 3))
            self.help_top = min(max(0, self.help_top + step), limit)
        elif name in ("esc", "q", "enter", "ctrl+o"):
            self._back()

    # =============================================================== render

    def render(self, cols, rows):
        """Build the frame for a ``cols`` x ``rows`` terminal. Never raises
        unless ``strict``; a fault draws a plain frame instead."""
        try:
            return self._render(int(cols), int(rows))
        except Exception:
            self._fault()
            width = max(1, int(cols))
            blank = [[(fit("", width), NORMAL)] for _ in range(max(1, int(rows)))]
            blank[0] = [(fit("DISPLAY FAULT - KEEP TYPING, TEXT IS SAVED", width), BOLD)]
            return Frame(blank, None)

    def _render(self, cols, rows):
        self._drawn_since_pending = True
        if cols < 20 or rows < 4:
            body = [[(fit("SCREEN TOO SMALL", max(1, cols)), BOLD)]]
            body += [[(fit("", max(1, cols)), NORMAL)] for _ in range(max(0, rows - 1))]
            return Frame(body[:max(1, rows)], None)
        if self.mode == MODE_OFF:
            return Frame(self._render_off(cols, rows), None)
        body_rows = rows - 1
        self._body_rows = body_rows
        cursor = None
        if self.mode == MODE_BOOT:
            body, cursor = self._render_boot(cols, body_rows)
        elif self.mode in MENU_MODES:
            body = self._render_menu(cols, body_rows)
        elif self.mode == MODE_DOCS:
            body = self._render_docs(cols, body_rows)
        elif self.mode == MODE_HISTORY:
            body = self._render_history(cols, body_rows)
        elif self.mode == MODE_HELP:
            body = self._render_help(cols, body_rows)
        elif self.mode == MODE_INK:
            body = self._list(cols, body_rows, "INK COLOUR", [ink[0] for ink in INKS], self.ink_index,
                              "UP/DOWN to try one. ENTER keeps it. ESC puts it back.")
        elif self.mode == MODE_SHELF:
            body = self._render_shelf(cols, body_rows)
        elif self.mode == MODE_OUTLINE and self.book is not None:
            body = self._render_outline(cols, body_rows)
        elif self.mode == MODE_DARLINGS and self.book is not None:
            body = self._render_darlings(cols, body_rows)
        elif self.book is not None:
            body, cursor = self._render_book_text(cols, body_rows)
        else:
            body, cursor = self._render_text(cols, body_rows)

        now = self._mono()
        if self.confirm or self.choice:
            bottom = [(fit(" " + (self.confirm or self.choice).question, cols), BOLD_REVERSE)]
            cursor = None
        elif self.prompt:
            prompt = self.prompt
            body[-1] = [(fit(" " + prompt.hint, cols), DIM)]
            label = " %s: " % prompt.label
            room = max(1, cols - len(label) - 1)
            shown = display(prompt.text)[-room:]
            bottom = [(label, TRIM_BOLD), (fit(shown, cols - len(label)), NORMAL)]
            cursor = (rows - 1, min(cols - 1, len(label) + len(shown)))
            if self.message and self.message.error:
                body[-1] = [(fit(" " + self.message.text, cols), BOLD)]
        elif self.message:
            text = self.message.text
            if self.config["effects"]:
                text = text[:int((now - self.message.since) * TYPE_CPS) + 1]
            style = BOLD_REVERSE
            if now < self.flash_until and int((self.flash_until - now) / FLASH_BEAT) % 2:
                style = TRIM_BOLD
            bottom = [(fit(" " + text, cols), style)]
        else:
            bottom = [(self._status(cols), TRIM_REVERSE)]
        return Frame(body + [bottom], cursor)

    def _status(self, cols):
        if self.book is not None:
            return self._book_status(cols)
        count = self.word_count()
        day = self.clock.iso()
        done, target = self.goals.progress(day, self.doc_id, count)
        return fit(status_line(
            cols, storage.title_of(self.doc_id), count,
            self.goals.session_words(self.doc_id, count), done, target,
            self.goals.mode, self.clock.label(), self.save_state,
            blocks=not self.config["ascii_display"],
        ), cols)

    def _render_text(self, cols, body_rows):
        margin = 2 if cols >= 60 else 1
        width = cols - 2 * margin
        if width != self.layout.width:
            self.layout.set_width(width)
            self.editor.relayout()
        editor = self.editor
        lines = editor.lines
        index, column = editor.visual_position()
        self._follow(index, body_rows)
        pad = " " * margin
        body = []
        top = self._view_top(lines, body_rows)
        lit = self._selection()
        if lit is None and self.found and self.found[:2] == (editor, editor.revision):
            _, _, row, at, length = self.found
            lit = ((row, at), (row, at + length))
        for logical_row, start, end in self.layout.window(lines, top, body_rows):
            line = lines[logical_row]
            style = BOLD if line.startswith("#") else NORMAL
            shown = display(line[start:end])
            lo = hi = 0
            if lit and lit[0][0] <= logical_row <= lit[1][0]:
                lo = max(start, lit[0][1] if logical_row == lit[0][0] else 0)
                hi = min(end, lit[1][1] if logical_row == lit[1][0] else end)
            if lo < hi:
                lo, hi = lo - start, hi - start
                body.append([(pad + shown[:lo], style), (shown[lo:hi], REVERSE),
                             (fit(shown[hi:], cols - margin - hi), style)])
            else:
                body.append([(fit(pad + shown, cols), style)])
        while len(body) < body_rows:
            body.append([(fit("", cols), NORMAL)])
        if not top <= index < top + body_rows:
            return body, None       # rolled away: the cursor is off the page
        return body, (index - top, min(cols - 1, margin + column))

    def _render_off(self, cols, rows):
        """A tube switching off: the picture closes to a bright line across
        the middle, the line draws in to a dot, and the dot goes out."""
        part = (self._mono() - self.mode_since) / OFF_SECONDS
        blank = [(fit("", cols), NORMAL)]
        body = [blank for _ in range(rows)]
        middle = rows // 2
        if part < 0.4:
            half = int((rows / 2.0) * (1.0 - part / 0.4))
            for y in range(max(0, middle - half), min(rows, middle + half + 1)):
                body[y] = [(fit("", cols), REVERSE)]
        elif part < 0.8:
            width = max(1, int(cols * (1.0 - (part - 0.4) / 0.4)))
            left = (cols - width) // 2
            body[middle] = [(" " * left, NORMAL), (" " * width, REVERSE),
                            (" " * (cols - left - width), NORMAL)]
        return body

    def _render_boot(self, cols, body_rows):
        budget = int((self._mono() - self.mode_since) * BOOT_CPS)
        body = []
        cursor = (0, 1)
        for text, style in self.boot_lines[:body_rows]:
            if budget <= 0 and text:
                break
            shown = text[:budget] if text else ""
            budget -= len(text)
            body.append([(fit(" " + shown, cols), style)])
            cursor = (len(body) - 1, min(cols - 1, 1 + len(shown)))
        while len(body) < body_rows:
            body.append([(fit("", cols), NORMAL)])
        return body, cursor

    def _title(self, text, cols):
        if self.config["effects"]:
            text = text[:int((self._mono() - self.mode_since) * TYPE_CPS) + 1]
        return [(" > ", TRIM_BOLD), (fit(text, cols - 3), BOLD)]

    def _list(self, cols, body_rows, title, items, selected, hint):
        """A titled, scrolling, single-selection list filling the body."""
        body = [self._title(title, cols), [(fit("", cols), NORMAL)]]
        room = max(1, body_rows - 3)
        top = 0
        if selected is not None and selected >= room:
            top = selected - room + 1
        for index in range(top, min(len(items), top + room)):
            style = TRIM_REVERSE if index == selected else NORMAL
            body.append([(fit("  " + items[index], cols), style)])
        while len(body) < body_rows - 1:
            body.append([(fit("", cols), NORMAL)])
        body.append([(fit(" " + hint, cols), DIM)])
        return body[:body_rows]

    MENU_TITLES = {MODE_HOME: "MAGWRITE", MODE_MENU: "PAGE MENU", MODE_SETUP: "SETUP"}
    MENU_HINTS = {
        MODE_HOME: "Press a letter, or arrows and ENTER.",
        MODE_MENU: "A letter, or arrows and ENTER. ESC goes out to HOME.",
        MODE_SETUP: "A letter, or arrows and ENTER. ESC back to HOME.",
    }

    def _menu_label(self, item):
        key, label = item[0], item[1]
        if item[2] == "cmd_resume" and self.mode == MODE_HOME:
            title = self.book.title if self.book is not None else self._home_title()
            label = "RESUME: " + display(title).upper()
        return " %s  %s" % ("ENTER" if key == "enter" else key.upper() + "    ", label)

    def _render_menu(self, cols, body_rows):
        menu = self._menu()
        chosen = menu[self.menu_index] if menu else None
        left, right = self._menu_columns()
        wide = cols // 2 if right else cols
        framed = self._render_terminal(cols, body_rows, left, right, chosen)
        if framed:
            return framed
        columns = []
        for groups in (left, right):
            lines = []
            for heading, items in groups:
                if lines:
                    lines.append(("", NORMAL))
                lines.append((" " + heading, DIM))
                for item in items:
                    lines.append((self._menu_label(item), TRIM_REVERSE if item is chosen else NORMAL))
            columns.append(lines)
        body = [self._title(self.MENU_TITLES[self.mode], cols)]
        for row in range(max(len(lines) for lines in columns)):
            cells = []
            for index, lines in enumerate(columns):
                if index and not right:
                    continue
                text, style = lines[row] if row < len(lines) else ("", NORMAL)
                cells.append((fit(text, wide if index == 0 else cols - wide), style))
            body.append(cells)
        while len(body) < body_rows - 1:
            body.append([(fit("", cols), NORMAL)])
        body = body[:max(1, body_rows - 1)]
        body.append([(fit(" " + self.MENU_HINTS[self.mode], cols), DIM)])
        return body[:body_rows]

    SYSTEM_NAME = "MAGWRITE UNIFIED WRITING SYSTEM"     # MUWS, said "muse"
    DAYS = ("MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY")
    MONTHS = ("JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY",
              "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER")

    def _spoken(self, day):
        """A date as HOME says it: THURSDAY 3 DECEMBER 2026."""
        return "%s %d %s %d" % (
            self.DAYS[day.weekday()], day.day, self.MONTHS[day.month - 1], day.year)

    def _home_title(self):
        """What is open, as HOME names it. A journal entry is filed under
        its date as 2026-12-03; here it is said the way the greeting says
        today's, so the screen has one way of writing a date."""
        title = display(self._current_title()).upper()
        if self.book is None and storage.section_of(self.doc_id) == storage.SECTION_JOURNAL:
            try:
                day = datetime.date.fromisoformat(storage.title_of(self.doc_id))
            except ValueError:
                return title
            return "JOURNAL, " + self._spoken(day)
        return title

    def _render_terminal(self, cols, body_rows, left, right, chosen):
        """The menu as the deck's own terminal: a header strip, at HOME a
        short report and a question, then the items as a bracketed list.
        None where the screen is too small (the plain columns are drawn)."""
        if cols < 60:
            return None
        blank = [(fit("", cols), NORMAL)]
        first = [item for _, items in left for item in items]
        second = [item for _, items in right for item in items]
        body = self._menu_head(cols)
        if self.mode == MODE_HOME:
            body += self._report(cols)
            body.append([self._entry(first[0], cols, chosen, " ")])
            first = first[1:]
        wide = cols // 2 + 1
        if self.mode != MODE_HOME:
            heads = fit(" " + left[0][0], wide) + (right[0][0] if right else "")
            body += [blank, [(fit(heads, cols), DIM)]]
        for row in range(max(len(first), len(second))):
            cells = []
            for items, width, lead in ((first, wide, " "), (second, cols - wide, "")):
                if row < len(items):
                    cells.append(self._entry(items[row], width, chosen, lead))
                else:
                    cells.append((fit("", width), NORMAL))
            body.append(cells)
        if len(body) + 2 > body_rows:
            return None
        while len(body) < body_rows - 1:
            body.append(blank)
        body.append(self._key_strip(cols))
        return body

    def _menu_head(self, cols):
        """The strip across the top of a menu, and the rule under it."""
        tag, right = " MW-02 ", "MUWS %s " % __version__     # the machine, then its system
        name = self.SYSTEM_NAME if self.mode == MODE_HOME else self.MENU_TITLES[self.mode]
        if self.config["effects"]:
            name = name[:int((self._mono() - self.mode_since) * TYPE_CPS) + 1]
        rule = "-" if self.config["ascii_display"] else "─"
        return [
            [(tag, REVERSE), (fit("  " + name, cols - len(tag) - len(right)), TRIM), (right, DIM)],
            [(rule * cols, DIM)],
        ]

    def _entry(self, item, width, chosen, lead):
        """One menu item as ``> [KEY  LABEL]``, cut to ``width`` with the
        bracket kept."""
        key, _, label = self._menu_label(item).strip().partition("  ")
        head = "%s> [%s  " % (lead, key.strip())
        label = label.strip()[:max(1, width - len(head) - 1)]
        return (fit(head + label + "]", width), TRIM_REVERSE if item is chosen else NORMAL)

    def _report(self, cols):
        """HOME's ten rows above the list: what the deck knows, said plainly."""
        blank = [(fit("", cols), NORMAL)]
        clock = self.clock

        def line(label, cells):
            row = [(fit(" " + label, 14), DIM)] + cells
            used = sum(len(text) for text, _ in row)
            if used > cols:
                return [(fit("".join(text for text, _ in row), cols), NORMAL)]
            return row + [(" " * (cols - used), NORMAL)]

        ready = " SYSTEM READY    "
        date = "DATE %s    " % ("OK" if clock.confirmed else "UNCONFIRMED")
        session = "LAST SESSION %s" % ("RECOVERED" if self.recovered else "OK")
        room = cols - len(ready) - len(date)
        if clock.confirmed:
            day = clock.today()
            greeting = "WELCOME BACK. IT IS %s." % self._spoken(day)
        else:
            greeting = "WELCOME BACK. THE DATE IS NOT CONFIRMED."
        if self.config["effects"]:
            greeting = greeting[:int((self._mono() - self.mode_since) * TYPE_CPS) + 1]
        if self.book is not None:
            count, key = self._book_words(), self._goal_key()
        else:
            count, key = self.word_count(), self.doc_id
        done, target = self.goals.progress(clock.iso(), key, count)
        if target:
            meter = goals_module.meter(done, target, 18, not self.config["ascii_display"])
            progress = [("%d OF %d  " % (done, target), NORMAL), (meter, TRIM)]
        else:
            progress = [("%d WORDS" % done, NORMAL)]
        by_session = self.goals.mode == goals_module.MODE_SESSION
        title = self._home_title()
        return [
            [(ready, NORMAL), (date, DIM), (fit(session, room), BOLD if self.recovered else DIM)],
            blank,
            [(fit(" " + greeting, cols), NORMAL)],
            blank,
            line("LAST ENTRY", [(title[:cols - 15], TRIM)]),
            line("ON FILE", [("{:,} WORDS".format(count), NORMAL)]),
            line("SESSION" if by_session else "TODAY", progress),
            blank,
            [(fit(" WHERE WERE WE?", cols), NORMAL)],
            blank,
        ]

    def _key_strip(self, cols):
        """The last row of a menu: its keys, as keycaps."""
        keys = [("ENTER", "SELECT"), ("A-Z", "JUMP")]
        if self.mode != MODE_HOME:
            keys.append(("ESC", "BACK"))
        row = []
        for cap, does in keys:
            row += [(" %s " % cap, REVERSE), (" %s   " % does, DIM)]
        used = sum(len(text) for text, _ in row)
        return row + [(" " * max(0, cols - used), NORMAL)]

    def _render_docs(self, cols, body_rows):
        names = []
        for section in storage.SECTIONS:
            label = section.upper()
            names.append("[%s]" % label if section == self.docs_section else label)
        title = "  ".join(names)
        items = []
        room = max(1, body_rows - 3)
        first = max(0, self.docs_index - room + 1)
        for index, info in enumerate(self.docs):
            mark = "*" if info.doc_id == self.doc_id else " "
            name = info.title
            if self.docs_section == storage.SECTION_ARCHIVE and "/" in info.doc_id[8:]:
                name = info.doc_id[8:-3]
            if first <= index < first + room:
                if info.doc_id == self.doc_id:
                    count = self.word_count()
                else:
                    count = self.lib.word_count(info)
                tail = "%dw" % count
            else:
                tail = ""
            width = max(4, cols - 6 - len(tail))
            items.append("%s %s %s" % (mark, fit(display(name), width - 2), tail))
        if not items:
            body = self._list(cols, body_rows, title, ["(NOTHING HERE YET)"], None, "")
        else:
            body = self._list(cols, body_rows, title, items, self.docs_index, "")
        verb = "A restore" if self.docs_section == storage.SECTION_ARCHIVE else "A archive"
        hint = "ENTER open  N new  R rename  %s  TAB section  ESC back" % verb
        if len(hint) + 1 > cols:
            hint = "ENTER N R A TAB ESC"
        body[-1] = [(fit(" " + hint, cols), DIM)]
        return body

    def _render_history(self, cols, body_rows):
        items = []
        for snap in self.snaps:
            stamp = snap.stamp
            when = "%s-%s-%s %s:%s" % (stamp[0:4], stamp[4:6], stamp[6:8], stamp[9:11], stamp[11:13])
            items.append("#%-5d %s %7d bytes  %s" % (snap.sequence, when, snap.size, snap.label.upper()))
        title = "HISTORY: " + (self._book_heading() if self.book is not None else storage.title_of(self.doc_id))
        if not items:
            return self._list(cols, body_rows, title, ["(NO SNAPSHOTS YET)"], None, "ESC back")
        return self._list(cols, body_rows, title, items, self.snaps_index,
                          "ENTER restore (current text is kept first). ESC back.")

    def _render_help(self, cols, body_rows):
        room = max(1, body_rows - 3)
        items = []
        for keys, what in HELP[self.help_top:self.help_top + room]:
            items.append(("%-16s %s" % (keys, what)) if keys else "")
        more = self.help_top + room < len(HELP)
        hint = "DOWN / J for more. ESC back." if more else "UP / K scrolls back. ESC back."
        return self._list(cols, body_rows, "KEYS", items, None, hint)

