"""What the screen is made of: styles, a frame, and the three small dialogs.

Shared by ``app.py`` and ``bookui.py``. No curses: a :class:`Frame` is rows of
``(text, style)`` segments that ``tui.py`` draws with bold, dim and reverse.
"""

NORMAL = "normal"
BOLD = "bold"
DIM = "dim"
REVERSE = "reverse"
BOLD_REVERSE = "bold+reverse"
# The second ink: the deck's own furniture (frames, keys, the status bar, the
# selection), as against the writer's words. With a one-ink scheme it is the
# same colour as the text and these look like NORMAL, BOLD and REVERSE.
TRIM = "trim"
TRIM_BOLD = "trim+bold"
TRIM_REVERSE = "trim+reverse"

# What frames are drawn with: corners, the horizontal and the vertical.
BOX = ("\u250c", "\u2510", "\u2514", "\u2518", "\u2500", "\u2502")
BOX_ASCII = ("+", "+", "+", "+", "-", "|")


def panel(title, items, width, selected=None, ascii_only=False):
    """A framed panel ``width`` cells wide: rows of ``[(text, style)]``.

    ``items`` are ``(key, label)``; ``selected`` is the index of the one the
    selection is on. The frame and the keys are in the trim ink.
    """
    tl, tr, bl, br, across, down = BOX_ASCII if ascii_only else BOX
    inner = max(1, width - 2)
    head = (across + " " + title + " ")[:inner]
    rows = [[(tl + head + across * (inner - len(head)) + tr, TRIM)]]
    keys = max([len(key) for key, _ in items] or [1])
    for index, (key, label) in enumerate(items):
        text = fit(" %-*s  %s" % (keys, key, label), inner)
        if index == selected:
            rows.append([(down, TRIM), (text, TRIM_REVERSE), (down, TRIM)])
        else:
            cut = min(inner, 1 + keys)
            rows.append([(down, TRIM), (text[:cut], TRIM_BOLD), (text[cut:], NORMAL), (down, TRIM)])
    rows.append([(bl + across * inner + br, TRIM)])
    return rows


class Frame:
    """What to draw: ``rows`` of ``[(text, style), ...]`` and a cursor."""

    def __init__(self, rows, cursor=None):
        self.rows = rows
        self.cursor = cursor

    def lines(self):
        return ["".join(text for text, _style in row) for row in self.rows]


class Prompt:
    def __init__(self, label, text, hint, on_submit):
        self.label = label
        self.text = text
        self.hint = hint
        self.on_submit = on_submit


class Confirm:
    def __init__(self, question, on_yes):
        self.question = question
        self.on_yes = on_yes


class Choice:
    """A one-line question answered with one of a few letters."""

    def __init__(self, question, options):
        self.question = question
        self.options = options      # {letter: what to call}


# The name on the home screen: five rows, seven cells a letter.
_MARK = {
    "M": ("10001", "11011", "10101", "10001", "10001"),
    "A": ("01110", "10001", "11111", "10001", "10001"),
    "G": ("01111", "10000", "10111", "10001", "01110"),
    "W": ("10001", "10001", "10101", "11011", "10001"),
    "R": ("11110", "10001", "11110", "10010", "10001"),
    "I": ("11111", "00100", "00100", "00100", "11111"),
    "T": ("11111", "00100", "00100", "00100", "00100"),
    "E": ("11111", "10000", "11110", "10000", "11111"),
}
MARK_WIDTH = 8 * 7 + 7


def wordmark(ascii_only=False):
    """MAGWRITE in block letters: five rows of ``[(text, style)]``, MAG in
    the normal weight and WRITE in bold, as the badge splits it."""
    ink = "#" if ascii_only else "█"

    def word(letters, y):
        return " ".join(
            "".join(ink if _MARK[c][y][k] == "1" else " " for k in (0, 1, 1, 2, 3, 3, 4))
            for c in letters)

    return [[(word("MAG", y) + " ", NORMAL), (word("WRITE", y), TRIM_BOLD)] for y in range(5)]


class Message:
    def __init__(self, text, since, until, error=False):
        self.text = text
        self.since = since
        self.until = until  # None: stays until the next key
        self.error = error


def fit(text, width):
    """Exactly ``width`` cells: padded, or cut with a ``~`` marker."""
    if width <= 0:
        return ""
    if len(text) > width:
        return text[:width - 1] + "~"
    return text + " " * (width - len(text))


def display(text):
    """Make text safe to put in terminal cells, one cell per character."""
    if text.isprintable():
        return text
    return "".join(c if c.isprintable() else (" " if c == "\t" else "?") for c in text)


def fit_status(cols, name, variants, fallback, keep=8):
    """One status line of exactly ``cols`` cells: the name on the left and the
    richest of ``variants`` (lists of parts) that leaves ``keep`` cells of it."""
    for parts in variants:
        right = "  ".join(part for part in parts if part)
        room = cols - len(right) - 4
        if room >= 1 and room >= min(len(name), keep):
            left = name if len(name) <= room else name[:room - 1] + "~"
            gap = cols - len(left) - len(right) - 2
            return " " + left + " " * gap + right + " "
    return fit(" " + fallback, cols)


def segments(cells, styles):
    """Group ``[(char, look)]`` into ``[(text, style)]`` runs."""
    row = []
    run = []
    current = None
    for char, look in cells:
        style = styles.get(look, NORMAL)
        if style != current and run:
            row.append(("".join(run), current))
            run = []
        current = style
        run.append(char)
    if run:
        row.append(("".join(run), current))
    return row
