"""Files on the card: atomic saves, the document library, snapshot history.

No curses. Everything here is ordinary files under one root (``~/writing``) so
the card can be read on any computer:

    <root>/<name>.md                      documents
    <root>/journal/YYYY-MM-DD.md          journal entries
    <root>/archive/...                    archived documents (same shapes)
    <root>/.writerdeck/state.json         session state (last document, cursors,
                                          deck clock, daily word tallies)
    <root>/.writerdeck/config.json        settings, hand-editable
    <root>/.writerdeck/history/<doc>/     snapshots: NNNNNN-YYYYMMDD-HHMMSS.md

What carried over from the retired ``document_store.py`` / ``journal.py`` /
``document_index.py``, and what did not
--------------------------------------------------------------------------

Those modules made an append-only CRC'd recovery log authoritative and treated
the ``.md`` file as a mirror, because the card was FAT, written through
CircuitPython, with no atomic replace and no fsync worth the name. On ext4 under
Linux, write-temp + fsync + rename *is* atomic, so the ``.md`` file itself is the
durable copy and the journal, the checkpoint log, the escaping and the catalogue
log are not needed. They were not ported.

Ideas that did carry over:

* "the plain file must stay readable on any computer" (documents are bare
  Markdown with no header or sidecar inside them);
* recency is an *open ordinal* written when a document is opened, not a
  timestamp, because the device has no trustworthy clock (``document_index``);
* snapshots are ordered by a sequence number for the same reason, with the
  date in the name only as a label;
* a storage failure is reported, never raised into the writing loop.
"""

import json
import os
import re
from collections import namedtuple

from . import words

STATE_DIR = ".writerdeck"
HISTORY_DIR = "history"
JOURNAL_DIR = "journal"
ARCHIVE_DIR = "archive"
EXTENSION = ".md"
TMP_SUFFIX = ".wdtmp"

SECTION_DOCUMENTS = "documents"
SECTION_JOURNAL = "journal"
SECTION_ARCHIVE = "archive"
SECTIONS = (SECTION_DOCUMENTS, SECTION_JOURNAL, SECTION_ARCHIVE)

MAX_NAME = 60

DocInfo = namedtuple("DocInfo", "doc_id title section size mtime")
Snapshot = namedtuple("Snapshot", "sequence stamp label path size")


class LibraryError(Exception):
    """A library operation was refused; the message is shown to the writer."""


# ------------------------------------------------------------- atomic write


def _fsync_directory(path):
    if os.name != "posix":
        return
    try:
        handle = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(handle)
    except OSError:
        pass
    finally:
        os.close(handle)


def temp_path(path):
    directory, name = os.path.split(path)
    return os.path.join(directory, "." + name + TMP_SUFFIX)


def atomic_write(path, data):
    """Replace ``path`` with ``data`` so a power cut leaves old or new, whole.

    Temp file in the same directory, flush, fsync, rename over the target, then
    fsync the directory so the rename itself is on the card.
    """
    directory = os.path.dirname(path) or "."
    os.makedirs(directory, exist_ok=True)
    tmp = temp_path(path)
    with open(tmp, "wb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, path)
    _fsync_directory(directory)


def encode_text(text):
    """One trailing newline on disk; ``decode_text`` strips exactly one."""
    if text:
        text += "\n"
    return text.encode("utf-8", "surrogateescape")


def decode_text(data):
    text = data.decode("utf-8", "surrogateescape")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if text.endswith("\n"):
        text = text[:-1]
    return text


def clean_name(name):
    """Turn what the writer typed into a safe file stem, or raise."""
    name = name.strip()
    if name.lower().endswith(EXTENSION):
        name = name[:-len(EXTENSION)]
    name = "".join(c for c in name if c.isalnum() or c in " _-.")
    name = re.sub(r"\s+", " ", name).strip(" .")
    name = name[:MAX_NAME].strip(" .")
    if not name:
        raise LibraryError("NAME NEEDS LETTERS OR DIGITS")
    return name


def title_of(doc_id):
    name = doc_id.rsplit("/", 1)[-1]
    return name[:-len(EXTENSION)] if name.endswith(EXTENSION) else name


def section_of(doc_id):
    if doc_id.startswith(ARCHIVE_DIR + "/"):
        return SECTION_ARCHIVE
    if doc_id.startswith(JOURNAL_DIR + "/"):
        return SECTION_JOURNAL
    return SECTION_DOCUMENTS


class Library:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.state_dir = os.path.join(self.root, STATE_DIR)
        self.history_root = os.path.join(self.state_dir, HISTORY_DIR)
        self._word_cache = {}

    def ensure(self):
        for path in (
            self.root, os.path.join(self.root, JOURNAL_DIR),
            os.path.join(self.root, ARCHIVE_DIR), self.state_dir,
            self.history_root,
        ):
            os.makedirs(path, exist_ok=True)

    # ---------------------------------------------------------------- paths

    def path(self, doc_id):
        parts = doc_id.split("/")
        if (
            not doc_id.endswith(EXTENSION)
            or any(p in ("", ".", "..") or p.startswith(".") for p in parts)
        ):
            raise LibraryError("BAD DOCUMENT NAME")
        return os.path.join(self.root, *parts)

    def exists(self, doc_id):
        return os.path.isfile(self.path(doc_id))

    def _history_dir(self, doc_id):
        self.path(doc_id)  # validates
        return os.path.join(
            self.history_root, *doc_id[:-len(EXTENSION)].split("/")
        )

    # ------------------------------------------------------------- documents

    def read(self, doc_id):
        with open(self.path(doc_id), "rb") as handle:
            return decode_text(handle.read())

    def write(self, doc_id, text):
        atomic_write(self.path(doc_id), encode_text(text))

    def list(self, section):
        if section == SECTION_DOCUMENTS:
            found = self._scan("", False)
        elif section == SECTION_JOURNAL:
            found = self._scan(JOURNAL_DIR, False)
        else:
            found = self._scan(ARCHIVE_DIR, True)
        return sorted(found, key=lambda info: info.doc_id.lower())

    def _scan(self, relative, recursive):
        result = []
        directory = os.path.join(self.root, relative) if relative else self.root
        try:
            names = sorted(os.listdir(directory))
        except OSError:
            return result
        for name in names:
            if name.startswith("."):
                continue
            full = os.path.join(directory, name)
            doc_id = relative + "/" + name if relative else name
            if os.path.isdir(full):
                if recursive:
                    result.extend(self._scan(doc_id, True))
                continue
            if not name.endswith(EXTENSION):
                continue
            try:
                info = os.stat(full)
            except OSError:
                continue
            result.append(DocInfo(
                doc_id, title_of(doc_id), section_of(doc_id),
                info.st_size, info.st_mtime_ns,
            ))
        return result

    def word_count(self, info):
        """Word count of a listed document, cached on size and mtime."""
        key = (info.doc_id, info.size, info.mtime)
        cached = self._word_cache.get(info.doc_id)
        if cached and cached[0] == key:
            return cached[1]
        try:
            count = words.count_text(self.read(info.doc_id))
        except (OSError, LibraryError):
            count = 0
        self._word_cache[info.doc_id] = (key, count)
        return count

    def create(self, name, text=""):
        doc_id = clean_name(name) + EXTENSION
        if self._taken(doc_id):
            raise LibraryError("NAME ALREADY IN USE")
        self.write(doc_id, text)
        return doc_id

    def _taken(self, doc_id):
        """Case-insensitive, so the card stays copyable to FAT and Windows."""
        directory, _, name = doc_id.rpartition("/")
        full = os.path.join(self.root, *directory.split("/")) if directory else self.root
        try:
            existing = os.listdir(full)
        except OSError:
            return False
        return name.lower() in (item.lower() for item in existing)

    def unused_name(self, base):
        candidate = base
        number = 1
        while self._taken(candidate + EXTENSION):
            number += 1
            candidate = "%s-%d" % (base, number)
        return candidate

    def journal_id(self, date_iso):
        return "%s/%s%s" % (JOURNAL_DIR, date_iso, EXTENSION)

    def rename(self, doc_id, new_name):
        directory, _, _name = doc_id.rpartition("/")
        new_id = clean_name(new_name) + EXTENSION
        if directory:
            new_id = directory + "/" + new_id
        if new_id == doc_id:
            return doc_id
        if self._taken(new_id) and new_id.lower() != doc_id.lower():
            raise LibraryError("NAME ALREADY IN USE")
        self._move(doc_id, new_id)
        return new_id

    def archive(self, doc_id):
        if section_of(doc_id) == SECTION_ARCHIVE:
            raise LibraryError("ALREADY ARCHIVED")
        directory, _, name = doc_id.rpartition("/")
        prefix = ARCHIVE_DIR + "/" + (directory + "/" if directory else "")
        stem = title_of(doc_id)
        candidate = prefix + name
        number = 1
        while self._taken(candidate):
            number += 1
            candidate = "%s%s-%d%s" % (prefix, stem, number, EXTENSION)
        self._move(doc_id, candidate)
        return candidate

    def unarchive(self, doc_id):
        if section_of(doc_id) != SECTION_ARCHIVE:
            raise LibraryError("NOT ARCHIVED")
        new_id = doc_id[len(ARCHIVE_DIR) + 1:]
        if self._taken(new_id):
            raise LibraryError("A DOCUMENT WITH THAT NAME EXISTS")
        self._move(doc_id, new_id)
        return new_id

    def _move(self, doc_id, new_id):
        source = self.path(doc_id)
        target = self.path(new_id)
        try:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            os.rename(source, target)
            _fsync_directory(os.path.dirname(target))
            _fsync_directory(os.path.dirname(source))
        except OSError as error:
            raise LibraryError("MOVE FAILED: " + _reason(error))
        # History follows the document. Best effort: a failure here leaves the
        # snapshots where they were, still on the card, and loses nothing.
        old_history = self._history_dir(doc_id)
        if os.path.isdir(old_history):
            new_history = self._history_dir(new_id)
            try:
                os.makedirs(os.path.dirname(new_history), exist_ok=True)
                if not os.path.exists(new_history):
                    os.rename(old_history, new_history)
            except OSError:
                pass
        self._word_cache.pop(doc_id, None)

    # --------------------------------------------------------------- history

    def snapshots(self, doc_id):
        """Snapshots of a document, oldest first."""
        directory = self._history_dir(doc_id)
        result = []
        try:
            names = os.listdir(directory)
        except OSError:
            return result
        for name in names:
            match = re.match(r"^(\d{6,})-(\d{8}-\d{6})(?:-([a-z]+))?\.md$", name)
            if not match:
                continue
            full = os.path.join(directory, name)
            try:
                size = os.path.getsize(full)
            except OSError:
                continue
            result.append(Snapshot(
                int(match.group(1)), match.group(2), match.group(3) or "",
                full, size,
            ))
        result.sort()
        return result

    def read_snapshot(self, snapshot):
        with open(snapshot.path, "rb") as handle:
            return decode_text(handle.read())

    def snapshot(self, doc_id, text, stamp, label="", keep=0):
        """Store ``text`` as a new snapshot unless it equals the newest one.

        Returns the new :class:`Snapshot`, or ``None`` when nothing was written.
        ``keep`` > 0 prunes the oldest snapshots beyond that many.
        """
        existing = self.snapshots(doc_id)
        data = encode_text(text)
        if existing:
            newest = existing[-1]
            try:
                with open(newest.path, "rb") as handle:
                    if handle.read() == data:
                        return None
            except OSError:
                pass
        sequence = existing[-1].sequence + 1 if existing else 1
        name = "%06d-%s%s%s" % (
            sequence, stamp, "-" + label if label else "", EXTENSION
        )
        path = os.path.join(self._history_dir(doc_id), name)
        atomic_write(path, data)
        if keep > 0:
            for old in existing[:max(0, len(existing) + 1 - keep)]:
                try:
                    os.remove(old.path)
                except OSError:
                    pass
        return Snapshot(sequence, stamp, label, path, len(data))

    # -------------------------------------------------------------- recovery

    def recover(self, stamp):
        """Tidy up after a session that did not end cleanly.

        Returns a list of human-readable notes. Two things are handled:

        * a leftover temp file from a save the power cut interrupted. It may be
          complete or truncated and there is no way to tell, so it is never
          promoted over the document; if it differs from the document it is kept
          as an ``orphan`` snapshot, then removed.
        * a document that is zero bytes while its history is not. That is what a
          damaged write looks like, so the newest snapshot is put back.
        """
        notes = []
        for directory, subdirs, names in os.walk(self.root):
            relative = os.path.relpath(directory, self.root).replace(os.sep, "/")
            in_state = relative == STATE_DIR or relative.startswith(STATE_DIR + "/")
            if not in_state:
                subdirs[:] = [d for d in subdirs if d == STATE_DIR or not d.startswith(".")]
            for name in names:
                if not name.endswith(TMP_SUFFIX):
                    continue
                full = os.path.join(directory, name)
                target = name[1:-len(TMP_SUFFIX)]
                if not in_state and target.endswith(EXTENSION):
                    doc_id = target if relative == "." else relative + "/" + target
                    if self._keep_orphan(full, doc_id, stamp):
                        notes.append("PARTIAL SAVE KEPT IN HISTORY: " + title_of(doc_id))
                try:
                    os.remove(full)
                except OSError:
                    pass
        for section in SECTIONS:
            for info in self.list(section):
                if info.size:
                    continue
                snaps = [s for s in self.snapshots(info.doc_id) if s.label != "orphan"]
                if snaps and snaps[-1].size:
                    try:
                        self.write(info.doc_id, self.read_snapshot(snaps[-1]))
                        notes.append("EMPTY FILE RESTORED FROM HISTORY: " + info.title)
                    except OSError:
                        pass
        return notes

    def _keep_orphan(self, tmp, doc_id, stamp):
        try:
            with open(tmp, "rb") as handle:
                data = handle.read()
            if not data:
                return False
            try:
                with open(self.path(doc_id), "rb") as handle:
                    if handle.read() == data:
                        return False
            except OSError:
                pass
            return self.snapshot(doc_id, decode_text(data), stamp, "orphan") is not None
        except (OSError, LibraryError):
            return False

    # ------------------------------------------------------------ state files

    def load_json(self, name):
        """Return ``(object, ok)``. A missing file is ``({}, True)``."""
        path = os.path.join(self.state_dir, name)
        try:
            with open(path, "rb") as handle:
                data = handle.read()
        except FileNotFoundError:
            return {}, True
        except OSError:
            return {}, False
        try:
            value = json.loads(data.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return {}, False
        if not isinstance(value, dict):
            return {}, False
        return value, True

    def save_json(self, name, value):
        data = json.dumps(value, indent=1, sort_keys=True).encode("utf-8")
        atomic_write(os.path.join(self.state_dir, name), data + b"\n")


def _reason(error):
    text = getattr(error, "strerror", None) or str(error) or error.__class__.__name__
    return text.upper()
