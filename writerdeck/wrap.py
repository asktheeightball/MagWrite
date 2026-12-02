"""Soft word wrap: the map between logical lines and visual rows.

Adapted from the retired ``fruitjam/magwrite_transport/editor_layout.py``. The
wrapping rule and the cursor rule are taken from that module unchanged:

* a paragraph is one logical line; a *visual row* is ``(logical_row, start,
  end)`` and its text is ``lines[logical_row][start:end]``;
* a row broken at a space consumes that space (next row starts at ``end + 1``);
* a word longer than the width is hard wrapped (next row starts at ``end``);
* where a hard wrap makes a column belong to two rows, the later row wins.

What changed: the old layout was sized for a fixed 48x6 e-paper viewport and a
document bounded at 8192 characters, so it re-wrapped the whole document on every
call and derived the scroll position from the cursor alone. This one is for a
terminal whose size is only known at runtime and for chapter-length files, so the
width is mutable, each line's spans are cached, and it can answer for a window of
rows without materialising every row. Scrolling moved out to the caller.

Every character is assumed to occupy one cell. That is true for the Linux
console, which cannot draw double-width glyphs anyway.
"""

SPACE = " "
_CACHE_LIMIT = 20000


class Layout:
    def __init__(self, width):
        self._cache = {}
        self.width = 2
        self._indent_of = None
        self.set_width(width)

    def set_indent(self, indent_of):
        """Indent the first row of some paragraphs: ``indent_of(line)`` is
        the number of cells (0 for none), or ``None`` to indent nothing. The
        indent is on the screen only; columns in the text do not move."""
        self._indent_of = indent_of
        self._cache = {}

    def indent(self, line):
        """Cells the first row of ``line`` is set in by."""
        if self._indent_of is None:
            return 0
        return max(0, min(int(self._indent_of(line)), self.width - 2))

    def set_width(self, width):
        width = max(2, int(width))
        if width != self.width:
            self.width = width
            self._cache = {}

    # ------------------------------------------------------------------ wrap

    def wrap_line(self, line):
        """Return the ``(start, end)`` spans one logical line occupies."""
        spans = self._cache.get(line)
        if spans is None:
            spans = self._wrap(line)
            if len(self._cache) >= _CACHE_LIMIT:
                self._cache = {}
            self._cache[line] = spans
        return spans

    def _wrap(self, line):
        width = self.width
        length = len(line)
        first = width - self.indent(line)
        if length <= first:
            return ((0, length),)
        spans = []
        start = 0
        while length - start > (width if start else first):
            limit = start + (width if start else first)
            # Prefer the last space that still fits. Searching one past the
            # limit lets a space land exactly on the boundary.
            brk = line.rfind(SPACE, start + 1, limit + 1)
            if brk <= start:
                spans.append((start, limit))  # hard wrap a long word
                start = limit
            else:
                spans.append((start, brk))
                start = brk + 1
        spans.append((start, length))
        return tuple(spans)

    def total_rows(self, lines):
        wrap = self.wrap_line
        return sum(len(wrap(line)) for line in lines)

    def rows(self, lines):
        """Every visual row of the document. Linear; meant for tests."""
        result = []
        for logical_row, line in enumerate(lines):
            for start, end in self.wrap_line(line):
                result.append((logical_row, start, end))
        return result

    # ---------------------------------------------------------------- cursor

    def locate(self, lines, row, column):
        """Return ``(visual_row_index, visual_column)`` for a cursor position."""
        if not 0 <= row < len(lines) or not 0 <= column <= len(lines[row]):
            raise ValueError("cursor is outside the document")
        wrap = self.wrap_line
        index = 0
        for logical_row in range(row):
            index += len(wrap(lines[logical_row]))
        spans = wrap(lines[row])
        found = 0
        for offset, (start, end) in enumerate(spans):
            if start <= column <= end:
                found = offset  # keep going: the later row wins
        shift = self.indent(lines[row]) if found == 0 else 0
        return index + found, column - spans[found][0] + shift

    def row_at(self, lines, index):
        """Return ``(logical_row, start, end, hard)`` for a visual row index.

        ``hard`` is true when the row ends in a hard wrap, which means column
        ``end`` belongs to the next row rather than this one. The index is
        clamped into the document.
        """
        wrap = self.wrap_line
        if index < 0:
            index = 0
        seen = 0
        last = len(lines) - 1
        for logical_row, line in enumerate(lines):
            spans = wrap(line)
            count = len(spans)
            if index < seen + count or logical_row == last:
                offset = min(index - seen, count - 1)
                start, end = spans[offset]
                hard = offset + 1 < count and spans[offset + 1][0] == end
                return logical_row, start, end, hard
            seen += count
        raise ValueError("empty document")  # lines is never empty

    def window(self, lines, top, height):
        """Return up to ``height`` visual rows starting at row index ``top``."""
        wrap = self.wrap_line
        result = []
        seen = 0
        for logical_row, line in enumerate(lines):
            spans = wrap(line)
            count = len(spans)
            if seen + count > top:
                for offset in range(max(0, top - seen), count):
                    start, end = spans[offset]
                    result.append((logical_row, start, end))
                    if len(result) == height:
                        return result
            seen += count
        return result
