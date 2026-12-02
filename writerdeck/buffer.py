"""The document in memory: text, cursor, undo. No curses, no files.

Adapted from the retired ``fruitjam/magwrite_transport/editor.py``
(``MultilineEditor``). Carried over: the model (a list of logical lines where a
paragraph is one line, a ``(row, column)`` cursor), the insert / split / join /
backspace / delete algorithms, movement by *visual* row with a remembered
preferred visual column, and a revision counter that advances only when the text
changes (autosave keys off it, as the old persistence layer did).

Dropped, because they were CircuitPython and transport constraints rather than
editing ones: the 8192-character / 512-line / 1024-per-line bounds and the
``EditRejected`` refusals, the printable-ASCII restriction, the normalized
``InputEvent`` with sequence numbers, the bounded event queue, and
``viewport_revision`` (curses repaints by diffing).

New: undo/redo, word movement and deletion, kill-to-end, paging, document
start/end, and Home/End by visual row. Book mode added ``replace_lines`` and
``replace_before`` (whole-line and before-the-cursor swaps as single undo steps).
"""

UNDO_LIMIT = 1000


class Editor:
    def __init__(self, layout, text="", row=None, column=None):
        self.layout = layout
        self.lines = text.split("\n")
        self.revision = 0
        self._undo = []
        self._redo = []
        if row is None:
            row = len(self.lines) - 1
            column = len(self.lines[row])
        self.row = 0
        self.column = 0
        self.preferred = 0
        self.place(row, column)

    # ------------------------------------------------------------ inspection

    @property
    def text(self):
        return "\n".join(self.lines)

    @property
    def line(self):
        return self.lines[self.row]

    def visual_position(self):
        return self.layout.locate(self.lines, self.row, self.column)

    def place(self, row, column=0):
        """Put the cursor at a position, clamped into the document."""
        row = min(max(0, int(row)), len(self.lines) - 1)
        column = min(max(0, int(column or 0)), len(self.lines[row]))
        self.row = row
        self.column = column
        self._anchor()

    def _anchor(self):
        self.preferred = self.visual_position()[1]

    def relayout(self):
        """Call after the layout width changed."""
        self._anchor()

    # --------------------------------------------------------------- editing

    def _replace(self, start, old_count, new_lines, cursor, kind, merge=False):
        old = self.lines[start:start + old_count]
        before = (self.row, self.column)
        self.lines[start:start + old_count] = new_lines
        self.row, self.column = cursor
        self.revision += 1
        self._redo = []
        last = self._undo[-1] if self._undo else None
        if (
            merge and last is not None and last[5] == kind and last[0] == start
            and len(last[2]) == 1 and old_count == 1 and len(new_lines) == 1
            and last[4] == before
        ):
            last[2] = list(new_lines)
            last[4] = cursor
        else:
            self._undo.append([start, old, list(new_lines), before, cursor, kind])
            if len(self._undo) > UNDO_LIMIT:
                del self._undo[0]
        self._anchor()
        return True

    def replace_all(self, text):
        """Swap in a whole new text as one undoable step (history restore)."""
        new_lines = text.split("\n")
        if new_lines == self.lines:
            return False
        row = len(new_lines) - 1
        return self._replace(
            0, len(self.lines), new_lines, (row, len(new_lines[row])), "all"
        )

    def replace_lines(self, start, count, new_lines, cursor):
        """Swap ``count`` whole lines for ``new_lines`` as one undoable step.

        For edits that are not typing: a scene break made or removed, a
        paragraph changing kind. ``cursor`` is where the cursor goes, as
        ``(row, column)`` in the result. The document keeps at least one line.
        """
        new_lines = list(new_lines)
        if len(self.lines) - count + len(new_lines) == 0:
            new_lines = [""]
        if self.lines[start:start + count] == new_lines:
            self.place(cursor[0], cursor[1])
            return False
        self._replace(start, count, new_lines, (0, 0), "lines")
        self.place(cursor[0], cursor[1])
        self._undo[-1][4] = (self.row, self.column)
        return True

    def replace_before(self, count, text):
        """Replace the ``count`` characters before the cursor with ``text``."""
        line = self.line
        start = max(0, self.column - count)
        return self._replace(
            self.row, 1, [line[:start] + text + line[self.column:]],
            (self.row, start + len(text)), "smart",
        )

    def insert(self, text):
        if not text:
            return False
        line = self.line
        left, right = line[:self.column], line[self.column:]
        parts = text.split("\n")
        if len(parts) == 1:
            # Typing coalesces into one undo step per word.
            starts_word = (
                len(text) == 1 and not text.isspace()
                and (not left or left[-1].isspace())
            )
            return self._replace(
                self.row, 1, [left + text + right],
                (self.row, self.column + len(text)), "type",
                merge=len(text) == 1 and not starts_word,
            )
        new_lines = [left + parts[0]] + parts[1:-1] + [parts[-1] + right]
        return self._replace(
            self.row, 1, new_lines,
            (self.row + len(parts) - 1, len(parts[-1])), "insert",
        )

    def newline(self):
        return self.insert("\n")

    def backspace(self):
        if self.column:
            line = self.line
            return self._replace(
                self.row, 1, [line[:self.column - 1] + line[self.column:]],
                (self.row, self.column - 1), "erase", merge=True,
            )
        if self.row:
            target = self.row - 1
            joined = self.lines[target] + self.line
            return self._replace(
                target, 2, [joined], (target, len(self.lines[target])), "join"
            )
        return False

    def delete(self):
        line = self.line
        if self.column < len(line):
            return self._replace(
                self.row, 1, [line[:self.column] + line[self.column + 1:]],
                (self.row, self.column), "delete", merge=True,
            )
        if self.row + 1 < len(self.lines):
            return self._replace(
                self.row, 2, [line + self.lines[self.row + 1]],
                (self.row, self.column), "join",
            )
        return False

    def _word_start(self):
        line = self.line
        column = self.column
        while column and line[column - 1].isspace():
            column -= 1
        while column and not line[column - 1].isspace():
            column -= 1
        return column

    def _word_end(self):
        line = self.line
        column = self.column
        while column < len(line) and line[column].isspace():
            column += 1
        while column < len(line) and not line[column].isspace():
            column += 1
        return column

    def delete_word_back(self):
        if not self.column:
            return self.backspace()
        start = self._word_start()
        line = self.line
        return self._replace(
            self.row, 1, [line[:start] + line[self.column:]],
            (self.row, start), "cut",
        )

    def text_between(self, a, b):
        """The text from one ``(row, column)`` to another, either way round."""
        (r1, c1), (r2, c2) = sorted((tuple(a), tuple(b)))
        if r1 == r2:
            return self.lines[r1][c1:c2]
        return "\n".join([self.lines[r1][c1:]] + self.lines[r1 + 1:r2] + [self.lines[r2][:c2]])

    def cut_between(self, a, b):
        """Take that text out, as one undoable step."""
        (r1, c1), (r2, c2) = sorted((tuple(a), tuple(b)))
        if (r1, c1) == (r2, c2):
            return False
        joined = self.lines[r1][:c1] + self.lines[r2][c2:]
        return self._replace(r1, r2 - r1 + 1, [joined], (r1, c1), "cut")

    def kill_line(self):
        """Delete to the end of the paragraph, or join if already there."""
        line = self.line
        if self.column < len(line):
            return self._replace(
                self.row, 1, [line[:self.column]], (self.row, self.column), "cut"
            )
        return self.delete()

    # ------------------------------------------------------------- undo/redo

    def undo(self):
        if not self._undo:
            return False
        entry = self._undo.pop()
        start, old, new, before, _after, _kind = entry
        self.lines[start:start + len(new)] = old
        self.row, self.column = before
        self.revision += 1
        self._redo.append(entry)
        self._anchor()
        return True

    def redo(self):
        if not self._redo:
            return False
        entry = self._redo.pop()
        start, old, new, _before, after, _kind = entry
        self.lines[start:start + len(old)] = new
        self.row, self.column = after
        self.revision += 1
        self._undo.append(entry)
        self._anchor()
        return True

    # ---------------------------------------------------------------- motion

    def move_left(self):
        if self.column:
            self.column -= 1
        elif self.row:
            self.row -= 1
            self.column = len(self.line)
        self._anchor()

    def move_right(self):
        if self.column < len(self.line):
            self.column += 1
        elif self.row + 1 < len(self.lines):
            self.row += 1
            self.column = 0
        self._anchor()

    def word_left(self):
        if not self.column and self.row:
            self.row -= 1
            self.column = len(self.line)
        else:
            self.column = self._word_start()
        self._anchor()

    def word_right(self):
        if self.column >= len(self.line) and self.row + 1 < len(self.lines):
            self.row += 1
            self.column = 0
        else:
            self.column = self._word_end()
        self._anchor()

    def move_rows(self, delta):
        """Move by visual rows, keeping the preferred visual column."""
        index, _ = self.visual_position()
        total = self.layout.total_rows(self.lines)
        target = min(max(0, index + delta), total - 1)
        if target == index:
            return
        logical_row, start, end, hard = self.layout.row_at(self.lines, target)
        shift = self.layout.indent(self.lines[logical_row]) if start == 0 else 0
        column = min(start + max(0, self.preferred - shift), end)
        if hard and column == end and end > start:
            column = end - 1
        self.row = logical_row
        self.column = column

    def row_start(self):
        index, _ = self.visual_position()
        _row, start, _end, _hard = self.layout.row_at(self.lines, index)
        self.column = start
        self._anchor()

    def row_end(self):
        index, _ = self.visual_position()
        _row, start, end, hard = self.layout.row_at(self.lines, index)
        self.column = end - 1 if hard and end > start else end
        self._anchor()

    def doc_start(self):
        self.row = 0
        self.column = 0
        self._anchor()

    def doc_end(self):
        self.row = len(self.lines) - 1
        self.column = len(self.line)
        self._anchor()
