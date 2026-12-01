"""Smart typography as it is typed: dashes, the ellipsis, curly quotes. Pure.

The rules are NEO's English rules (``app/typing-rules.js``: ``smartKeys``,
``typedQuote``, ``quoteOpensAfter``, ``quoteOpenIn``), restated here; see
``NEO-FORMAT.md``. What NEO also does and this does not: capital letters at
the start of a sentence, a lone hyphen between spaces becoming a dash, and the
quotation marks and dashes of other languages.

:func:`smart_key` looks at the key about to be typed and the paragraph's text
before the cursor and answers ``(delete, insert)``: remove that many characters
before the cursor, then insert the text. ``None`` means type the key as it is.
"""

import re

EM_DASH = "—"
EN_DASH = "–"
ELLIPSIS = "…"
OPEN_DOUBLE = "“"
CLOSE_DOUBLE = "”"
OPEN_SINGLE = "‘"
CLOSE_SINGLE = "’"   # also the apostrophe

_OPENERS_BEFORE = re.compile(r"[\s(\[{„‚>]")
_FACING_MARKS = "‘“«»›‹"
_WORD_END = re.compile(r"[^\W_]|[.,;:!?…)\]}’” ]")


def _letter(char):
    return bool(char) and char.isalpha()


def quote_open_in(text, opening, closing, straight=""):
    """Is a quotation in these marks still open at the end of ``text``?

    An apostrophe (a closing single mark between two letters) is no quote.
    Straight marks have no side of their own, so an odd one out is open.
    """
    depth = 0
    straights = 0
    for index, char in enumerate(text):
        if straight and char == straight:
            straights += 1
        elif char == opening:
            depth += 1
        elif char == closing:
            before = text[index - 1] if index else ""
            after = text[index + 1] if index + 1 < len(text) else ""
            if closing == CLOSE_SINGLE and _letter(before) and _letter(after):
                continue
            depth = max(0, depth - 1)
    return depth > 0 or straights % 2 == 1


def quote_opens_after(before):
    """Does a quote typed after ``before`` open one?"""
    index = len(before)
    while index > 0 and before[index - 1] in _FACING_MARKS:
        index -= 1
    if index == len(before):
        return before == "" or bool(_OPENERS_BEFORE.match(before[-1]))
    previous = before[index - 1] if index else ""
    return not (previous and _WORD_END.match(previous))


def typed_quote(key, before):
    """What a typed ``"`` or ``'`` becomes after ``before`` (the paragraph's
    text up to the cursor)."""
    opening = quote_opens_after(before[-8:])
    last = before[-1:]
    if last in (EM_DASH, EN_DASH):
        # After a dash a quote usually closes speech that was cut off; it
        # opens one only when none is open in the paragraph so far.
        if key == '"':
            opening = not quote_open_in(before, OPEN_DOUBLE, CLOSE_DOUBLE, '"')
        else:
            opening = not quote_open_in(before, OPEN_SINGLE, CLOSE_SINGLE)
    if key == '"':
        return OPEN_DOUBLE if opening else CLOSE_DOUBLE
    return OPEN_SINGLE if opening else CLOSE_SINGLE


def smart_key(key, before):
    """``(delete, insert)`` for a key typed after ``before``, or ``None``."""
    if key == "-" and before.endswith("-"):
        return 1, EM_DASH
    if key == "." and before.endswith(".."):
        return 2, ELLIPSIS
    if key in ('"', "'"):
        return 0, typed_quote(key, before)
    return None


def literal_for(key, deleted):
    """The plain characters a smart key stood for: what Backspace puts back."""
    return deleted + key
