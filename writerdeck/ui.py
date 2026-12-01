"""What the screen is made of: styles, a frame, and the three small dialogs.

Shared by ``app.py`` and ``bookui.py``. No curses: a :class:`Frame` is rows of
``(text, style)`` segments that ``tui.py`` draws with bold, dim and reverse.
"""

NORMAL = "normal"
BOLD = "bold"
DIM = "dim"
REVERSE = "reverse"
BOLD_REVERSE = "bold+reverse"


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
        right = " | ".join(parts)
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
