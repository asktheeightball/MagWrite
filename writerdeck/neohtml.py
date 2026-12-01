"""NEO chapter HTML <-> the deck's editable lines. Pure: no files, no curses.

A NEO chapter file is the ``innerHTML`` of one contenteditable ``div``: a run of
``<p>`` elements (see ``NEO-FORMAT.md`` for where each fact comes from). The
deck's editor is a list of plain-text lines, one per paragraph. This module maps
between the two so that **nothing the deck does not understand is lost**:

* Every top-level node of the file becomes exactly one line, and the file is
  cut into one source *chunk* per line (``"".join(chunks) == source``).
* Saving reuses the original chunk, byte for byte, for every line whose text
  did not change. Only edited or new lines are written in canonical markup. A
  chapter that was not edited serializes to its exact original bytes.
* Markup the deck cannot edit is carried inside the line as a *sigil*: one
  private-use character that stands for an exact piece of HTML held in a
  :class:`Sigils` table. Sigils never reach the disk.
* Each paragraph is checked when it is loaded: the line derived from it is
  serialized again and compared, in meaning, with the original. A paragraph
  that fails the check becomes an opaque block (shown, kept, not editable)
  instead of being trusted.

What a line looks like::

    plain prose, with *italic*, **bold** and ***both***   <p>..<i>..</i>..</p>
    ***                                                    <p class="scene-break">***</p>
    <POETRY>lines of verse                                 <p class="poetry"><i>..</i></p>
    <FLUSH>no first-line indent                            <p class="flush">..</p>
    <para sigil>text                                       <p any other attributes>..</p>
    <block sigil>                                          anything else, verbatim

Inside a line a backslash keeps the next ``*`` or ``\\`` as itself.

Sigil kinds: ``para`` (a paragraph's exact opening tag, first character of the
line only), ``atom`` (a whole inline element kept verbatim: a placeholder flag,
a footnote, a ``<br>``), ``open`` / ``close`` (an inline tag the deck does not
style, around text that stays editable) and ``block`` (a whole top-level node).
"""

import html as _html
import re
import unicodedata
from difflib import SequenceMatcher

from . import words

POETRY = ""
FLUSH = ""
POETRY_TAG = '<p class="poetry">'
FLUSH_TAG = '<p class="flush">'
SCENE_BREAK = "***"
SCENE_BREAK_HTML = '<p class="scene-break">***</p>'
EMPTY_PARAGRAPH = "<p><br></p>"

_DYNAMIC_BASE = 0xF0000
SIGIL_RE = re.compile("[-\U000f0000-\U0010fffd]")

# What a sigil looks like on screen: always ASCII, always one cell.
SHOW_POETRY = "~"
SHOW_FLUSH = "|"
SHOW_PARA = "^"
SHOW_FLAG = "!"
SHOW_FOOTNOTE = "+"
SHOW_BREAK = "/"
SHOW_ATOM = "@"
SHOW_OPEN = "{"
SHOW_CLOSE = "}"
SHOW_BLOCK = "#"

_VOID = frozenset((
    "br", "hr", "img", "input", "meta", "link", "wbr", "col", "area", "base",
    "embed", "source", "track", "param",
))
_TAG_RE = re.compile(
    r"<!--.*?-->|<(/?)([a-zA-Z][a-zA-Z0-9:-]*)((?:[^>\"']|\"[^\"]*\"|'[^']*')*)>",
    re.S,
)
_ATTR_RE = re.compile(r"([^\s=/\"'<>]+)(?:\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s\"'>]+))?")
_ATOM_CLASSES = frozenset(("ph-mark", "fn", "darling-anchor"))
_BAD_CONTROL = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f]")
_SOFT_SPACE = re.compile("[\t\n\r\f]")

# Stand-ins used only while a line is being scanned for emphasis.
_LIT_STAR = "\x01"
_LIT_SLASH = "\x02"
_PAT3 = re.compile(r"(?<![\w*\\\x01\x02])\*\*\*(?!\s)(.+?)(?<![\s\\])\*\*\*(?![^\W_])")
_PAT2 = re.compile(r"(?<![\w*\\\x01\x02])\*\*(?!\s)(.+?)(?<![\s\\])\*\*(?![^\W_])")
_PAT1 = re.compile(r"(?<![\w*\\\x01\x02])\*(?![\s*])(.+?)(?<![\s\\*])\*(?![^\W_])")


class Unsafe(Exception):
    """The chapter holds something that cannot be carried safely at all."""


def is_sigil(char):
    code = ord(char)
    return 0xE000 <= code <= 0xF8FF or code >= _DYNAMIC_BASE


class Sigils:
    """The table behind the private-use characters, shared by one open book."""

    def __init__(self):
        self._by_key = {}
        self._info = {}
        self._next = _DYNAMIC_BASE
        for char, tag in ((POETRY, POETRY_TAG), (FLUSH, FLUSH_TAG)):
            self._info[char] = _para_info(tag)
            self._by_key[("para", tag)] = char

    def _make(self, key, info):
        char = self._by_key.get(key)
        if char is None:
            char = chr(self._next)
            self._next += 1
            self._by_key[key] = char
            self._info[char] = info
        return char

    def info(self, char):
        return self._info.get(char)

    def kind(self, char):
        info = self._info.get(char)
        return info["kind"] if info else None

    def para(self, tag):
        return self._make(("para", tag), _para_info(tag))

    def atom(self, raw):
        return self._make(("atom", raw), {
            "kind": "atom", "html": raw, "text": _text_of(raw),
            "show": _atom_show(raw),
        })

    def open(self, raw, name):
        return self._make(("open", raw), {
            "kind": "open", "html": raw, "name": name, "show": SHOW_OPEN,
        })

    def close(self, name):
        return self._make(("close", name), {
            "kind": "close", "html": "</%s>" % name, "name": name,
            "show": SHOW_CLOSE,
        })

    def block(self, raw, role="other", label=""):
        text = _text_of(raw)
        return self._make(("block", raw), {
            "kind": "block", "html": raw, "role": role, "text": text,
            "words": 0 if role != "other" else _uncounted_free_words(raw),
            "label": label, "show": SHOW_BLOCK,
            "attrs": _attributes(_first_tag(raw)),
        })


def _para_info(tag):
    attrs = _attributes(tag)
    classes = attrs.get("class", "").split()
    if tag == POETRY_TAG:
        show = SHOW_POETRY
    elif tag == FLUSH_TAG:
        show = SHOW_FLUSH
    else:
        show = SHOW_PARA
    return {
        "kind": "para", "html": tag, "poetry": "poetry" in classes,
        "attrs": attrs, "show": show,
    }


def _atom_show(raw):
    lowered = raw.lower()
    if lowered.startswith("<br"):
        return SHOW_BREAK
    classes = _attributes(_first_tag(raw)).get("class", "").split()
    if "ph-mark" in classes:
        return SHOW_FLAG
    if "fn" in classes:
        return SHOW_FOOTNOTE
    return SHOW_ATOM


def _first_tag(raw):
    match = _TAG_RE.match(raw.lstrip())
    return match.group(0) if match and match.group(2) else ""


def _attributes(tag):
    """``{name: value}`` of an opening tag's attributes (names lower-cased)."""
    match = _TAG_RE.match(tag) if tag else None
    if not match or not match.group(2):
        return {}
    result = {}
    for name, value in _ATTR_RE.findall(match.group(3)):
        if value[:1] in ("'", '"'):
            value = value[1:-1]
        result[name.lower()] = _html.unescape(value)
    return result


def get_attr(tag, name):
    return _attributes(tag).get(name)


def add_attr(tag, name, value):
    """``tag`` with ``name="value"`` appended, as the DOM would write it."""
    if not tag.endswith(">") or get_attr(tag, name) is not None:
        raise ValueError("cannot add the attribute")
    escaped = value.replace("&", "&amp;").replace('"', "&quot;")
    return '%s %s="%s">' % (tag[:-1], name, escaped)


def _strip_uncounted(raw):
    """Drop NEO's marks that are not words: flags, footnotes, old anchors."""
    return re.sub(
        r"<span\b[^>]*\bclass=\"[^\"]*\b(?:ph-mark|fn|darling-anchor)\b[^\"]*\"[^>]*>.*?</span>",
        "", raw, flags=re.S,
    )


def _text_of(raw):
    """The text content of a piece of HTML, the way ``textContent`` reads it."""
    return _html.unescape(_TAG_RE.sub("", raw))


text_of = _text_of


def _uncounted_free_words(raw):
    spaced = re.sub(r"</?(?:p|div|br)\b[^>]*>", "\n", _strip_uncounted(raw))
    return words.count_text(_text_of(spaced))


# ------------------------------------------------------------------ tokens


def _tokens(source, start=0, end=None):
    """Yield ``(kind, start, end, name)``: text, open, close, void, comment."""
    end = len(source) if end is None else end
    position = start
    for match in _TAG_RE.finditer(source, start, end):
        if match.start() > position:
            yield ("text", position, match.start(), "")
        name = (match.group(2) or "").lower()
        if not name:
            kind = "comment"
        elif match.group(1):
            kind = "close"
        elif name in _VOID or match.group(3).rstrip().endswith("/"):
            kind = "void"
        else:
            kind = "open"
        yield (kind, match.start(), match.end(), name)
        position = match.end()
    if position < end:
        yield ("text", position, end, "")


def _top_level(source):
    """Cut the file into top-level nodes.

    Returns ``(nodes, problems)`` where each node is ``(start, end, tokens)``;
    ``tokens`` is the node's own token list for a balanced element and ``None``
    for anything that must be kept as it is.
    """
    nodes = []
    problems = []
    stack = []
    node_start = None
    node_tokens = []
    tokens = list(_tokens(source))
    index = 0
    while index < len(tokens):
        token = tokens[index]
        kind, start, end, name = token
        index += 1
        if not stack:
            if kind == "text":
                if source[start:end].strip():
                    nodes.append((start, end, None))
                else:
                    nodes.append((start, end, "space"))
            elif kind in ("void", "comment"):
                nodes.append((start, end, None))
            elif kind == "open":
                stack.append(name)
                node_start = start
                node_tokens = [token]
            else:
                problems.append("closing </%s> with nothing open" % name)
                nodes.append((start, len(source), None))
                return nodes, problems
            continue
        node_tokens.append(token)
        if kind == "open":
            if name == "p" and "p" in stack:
                problems.append("a <p> inside a <p>")
                nodes.append((node_start, len(source), None))
                return nodes, problems
            stack.append(name)
        elif kind == "close":
            if stack[-1] != name:
                problems.append("</%s> closes <%s>" % (name, stack[-1]))
                nodes.append((node_start, len(source), None))
                return nodes, problems
            stack.pop()
            if not stack:
                nodes.append((node_start, end, node_tokens))
    if stack:
        problems.append("<%s> is never closed" % stack[0])
        nodes.append((node_start, len(source), None))
    return nodes, problems


# ------------------------------------------------------- paragraph content


def _items(source, tokens, sigils):
    """Inline items of a paragraph from its inner tokens, or ``None``.

    Items: ``("t", text, bold, italic)``, ``("a", raw)``, ``("o", raw, name)``,
    ``("c", name)``.
    """
    items = []
    stack = []
    bold = 0
    italic = 0
    index = 0
    while index < len(tokens):
        kind, start, end, name = tokens[index]
        index += 1
        raw = source[start:end]
        if kind == "text":
            text = _html.unescape(raw)
            if SIGIL_RE.search(text):
                raise Unsafe("private-use characters in the text")
            if _BAD_CONTROL.search(text):
                return None
            items.append(("t", _SOFT_SPACE.sub(" ", text), bold > 0, italic > 0))
        elif kind in ("void", "comment"):
            items.append(("a", raw))
        elif kind == "open":
            lowered = raw.lower()
            if lowered in ("<i>", "<em>"):
                stack.append(("style", "i"))
                italic += 1
            elif lowered in ("<b>", "<strong>"):
                stack.append(("style", "b"))
                bold += 1
            elif name == "span" and _is_atom(raw):
                depth = 1
                stop = index
                while stop < len(tokens) and depth:
                    if tokens[stop][0] == "open":
                        depth += 1
                    elif tokens[stop][0] == "close":
                        depth -= 1
                    stop += 1
                if depth:
                    return None
                whole = source[start:tokens[stop - 1][2]]
                if SIGIL_RE.search(_html.unescape(whole)):
                    raise Unsafe("private-use characters in a mark")
                items.append(("a", whole))
                index = stop
            else:
                if SIGIL_RE.search(_html.unescape(raw)):
                    raise Unsafe("private-use characters in a tag")
                stack.append(("tag", name))
                items.append(("o", raw, name))
        else:  # close
            if not stack:
                return None
            top = stack.pop()
            if top == ("style", "i"):
                if name not in ("i", "em"):
                    return None
                italic -= 1
            elif top == ("style", "b"):
                if name not in ("b", "strong"):
                    return None
                bold -= 1
            else:
                if top[1] != name:
                    return None
                items.append(("c", name))
    if stack:
        return None
    return items


def _is_atom(tag):
    attrs = _attributes(tag)
    if attrs.get("contenteditable", "").lower() == "false":
        return True
    return bool(_ATOM_CLASSES.intersection(attrs.get("class", "").split()))


def _normal(items):
    """The meaning of a paragraph's content, for comparing two spellings."""
    result = []
    for item in items:
        if item[0] != "t":
            result.append(item if item[0] != "a" else ("a", item[1]))
            continue
        text, bold, italic = item[1], item[2], item[3]
        if not text:
            continue
        pieces = [(text, bold, italic)]
        if bold or italic:
            core = text.strip(" \xa0")
            if not core:
                pieces = [(text, False, False)]
            else:
                head = text[:len(text) - len(text.lstrip(" \xa0"))]
                tail = text[len(head) + len(core):]
                pieces = [(head, False, False), (core, bold, italic), (tail, False, False)]
        for piece in pieces:
            if not piece[0]:
                continue
            last = result[-1] if result else None
            if last and last[0] == "t" and last[2] == piece[1] and last[3] == piece[2]:
                result[-1] = ("t", last[1] + piece[0], last[2], last[3])
            else:
                result.append(("t", piece[0], piece[1], piece[2]))
    if len(result) == 1 and result[0][0] == "a" and result[0][1].lower().startswith("<br"):
        return []
    return result


def _flip(items):
    return [
        ("t", item[1], item[2], not item[3]) if item[0] == "t" else item
        for item in items
    ]


# ------------------------------------------------------------ line scanning


def scan(content):
    """Classify every character of a line's content.

    Returns a list, one entry per character, of ``(kind, bold, italic)`` where
    kind is ``"text"``, ``"mark"`` (an emphasis asterisk), ``"esc"`` (the
    backslash of an escape) or ``"sigil"``. The list has the line's length, so
    the screen can style a line without moving its characters.
    """
    cached = _SCAN_CACHE.get(content)
    if cached is not None:
        return cached
    length = len(content)
    if "*" not in content and "\\" not in content:
        result = [("sigil" if is_sigil(c) else "text", False, False) for c in content]
    else:
        shadow = list(content)
        kinds = ["text"] * length
        index = 0
        while index < length:
            char = content[index]
            if char == "\\" and index + 1 < length and content[index + 1] in "*\\":
                kinds[index] = "esc"
                shadow[index] = _LIT_SLASH
                shadow[index + 1] = _LIT_STAR if content[index + 1] == "*" else _LIT_SLASH
                index += 2
                continue
            if is_sigil(char):
                kinds[index] = "sigil"
            index += 1
        shadow = "".join(shadow)
        bold = [0] * (length + 1)
        italic = [0] * (length + 1)
        for pattern, width, is_bold, is_italic in (
            (_PAT3, 3, True, True), (_PAT2, 2, True, False), (_PAT1, 1, False, True),
        ):
            taken = []
            for match in pattern.finditer(shadow):
                first, last = match.start(), match.end()
                taken.append((first, last))
                for at in list(range(first, first + width)) + list(range(last - width, last)):
                    kinds[at] = "mark"
                if is_bold:
                    bold[first + width] += 1
                    bold[last - width] -= 1
                if is_italic:
                    italic[first + width] += 1
                    italic[last - width] -= 1
            if taken:
                pieces = list(shadow)
                for first, last in taken:
                    for at in range(first, first + width):
                        pieces[at] = "\x03"
                    for at in range(last - width, last):
                        pieces[at] = "\x04"
                shadow = "".join(pieces)
        result = []
        depth_bold = depth_italic = 0
        for index in range(length):
            depth_bold += bold[index]
            depth_italic += italic[index]
            kind = kinds[index]
            styled = kind == "text"
            result.append((kind, styled and depth_bold > 0, styled and depth_italic > 0))
    if len(_SCAN_CACHE) > 4000:
        _SCAN_CACHE.clear()
    _SCAN_CACHE[content] = result
    return result


_SCAN_CACHE = {}


def _line_items(content, sigils):
    """Inline items for a line's content (the inverse of :func:`_markdown`)."""
    items = []
    run = []
    style = (False, False)

    def flush():
        if run:
            items.append(("t", "".join(run), style[0], style[1]))
            del run[:]

    for char, (kind, bold, italic) in zip(content, scan(content)):
        if kind == "text":
            if (bold, italic) != style:
                flush()
                style = (bold, italic)
            run.append(char)
        elif kind == "sigil":
            flush()
            info = sigils.info(char)
            if not info:
                continue
            if info["kind"] == "atom":
                items.append(("a", info["html"]))
            elif info["kind"] == "open":
                items.append(("o", info["html"], info["name"]))
            elif info["kind"] == "close":
                items.append(("c", info["name"]))
    flush()
    return items


def _escape(text):
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace("\xa0", "&nbsp;"))


def _render(items):
    """Canonical NEO markup for inline items, with stray tags put right."""
    out = []
    stack = []
    for item in items:
        if item[0] == "t":
            text = _escape(item[1])
            if not text:
                continue
            if item[3]:
                text = "<i>" + text + "</i>"
            if item[2]:
                text = "<b>" + text + "</b>"
            out.append(text)
        elif item[0] == "a":
            out.append(item[1])
        elif item[0] == "o":
            stack.append(item[2])
            out.append(item[1])
        elif item[0] == "c":
            # A close with no partner (its opening tag was deleted, or it sits
            # in the other half of a split paragraph) is dropped.
            if stack and stack[-1] == item[1]:
                stack.pop()
                out.append("</%s>" % item[1])
    while stack:
        out.append("</%s>" % stack.pop())
    return "".join(out)


def _markdown(items, sigils, mode):
    """A line's content for inline items. ``mode`` 0: bare asterisks; 1:
    literal ``*`` and ``\\`` escaped; 2: emphasis carried as tag sigils."""
    out = []
    for item in items:
        if item[0] == "a":
            out.append(sigils.atom(item[1]))
        elif item[0] == "o":
            out.append(sigils.open(item[1], item[2]))
        elif item[0] == "c":
            out.append(sigils.close(item[1]))
        else:
            text, bold, italic = item[1], item[2], item[3]
            if mode:
                text = text.replace("\\", "\\\\").replace("*", "\\*")
            if not (bold or italic):
                out.append(text)
            elif mode == 2:
                opened = ""
                closed = ""
                if bold:
                    opened += sigils.open("<b>", "b")
                    closed = sigils.close("b") + closed
                if italic:
                    opened += sigils.open("<i>", "i")
                    closed = sigils.close("i") + closed
                out.append(opened + text + closed)
            else:
                mark = "***" if bold and italic else "**" if bold else "*"
                out.append(mark + text + mark)
    return "".join(out)


def _paragraph_html(tag, poetry, content, sigils):
    items = _line_items(content, sigils)
    if poetry:
        items = _flip(items)
    inner = _render(items)
    if not inner:
        inner = "<i><br></i>" if poetry else "<br>"
    return tag + inner + "</p>"


def line_html(line, sigils):
    """Canonical HTML for one line (one or more top-level nodes)."""
    if not SIGIL_RE.search(line):
        if line == SCENE_BREAK:
            return SCENE_BREAK_HTML
        return _paragraph_html("<p>", False, line, sigils)
    out = []
    piece = []

    def paragraph(text, force):
        tag = "<p>"
        poetry = False
        if text:
            info = sigils.info(text[0])
            if info and info["kind"] == "para":
                tag = info["html"]
                poetry = info["poetry"]
                text = text[1:]
        # A paragraph sigil anywhere but the front is a leftover of a join.
        text = "".join(c for c in text if not is_sigil(c) or sigils.kind(c) != "para")
        if not text and tag == "<p>" and not force:
            return
        if tag == "<p>" and text == SCENE_BREAK:
            out.append(SCENE_BREAK_HTML)
        else:
            out.append(_paragraph_html(tag, poetry, text, sigils))

    blocks = 0
    for char in line:
        if is_sigil(char) and sigils.kind(char) == "block":
            paragraph("".join(piece), False)
            piece = []
            out.append(sigils.info(char)["html"])
            blocks += 1
        else:
            piece.append(char)
    paragraph("".join(piece), not blocks)
    return "".join(out)


# ---------------------------------------------------------------- chapters


class Chapter:
    """A parsed chapter: editable lines plus the bytes they came from."""

    def __init__(self, source, lines, chunks, problems, readonly=False, notes=None,
                 pads=None):
        self.source = source
        self.lines = lines
        self.chunks = chunks
        # the white space around each line's node, kept when the node is rewritten
        self.pads = pads or [("", "")] * len(lines)
        self.problems = problems      # things that would be lost or are odd
        self.readonly = readonly
        self.notes = notes or []      # things kept as they are, for neocheck


def _derive(source, start, end, tokens, sigils):
    """Return the line for a balanced top-level element, or ``None`` to keep
    it as an opaque block. ``tokens`` includes its own open and close tag."""
    if tokens[0][3] != "p":
        return None
    tag = source[tokens[0][1]:tokens[0][2]]
    inner_start, inner_end = tokens[0][2], tokens[-1][1]
    if source[tokens[-1][1]:tokens[-1][2]] != "</p>":
        return None
    attrs = _attributes(tag)
    classes = attrs.get("class", "").split()
    if "ghost" in classes:
        return None
    inner = source[inner_start:inner_end]
    if "scene-break" in classes:
        if tag == '<p class="scene-break">' and inner == SCENE_BREAK:
            return SCENE_BREAK
        return None
    if SIGIL_RE.search(_html.unescape(tag)):
        raise Unsafe("private-use characters in a tag")
    items = _items(source, tokens[1:-1], sigils)
    if items is None:
        return None
    return _compose(tag, _normal(items), "poetry" in classes, sigils)


def _compose(tag, meaning, poetry, sigils):
    """The line for a paragraph with this opening tag and this content, or
    ``None`` when no line can be shown to mean exactly that."""
    if tag == "<p>":
        prefix = ""
    else:
        prefix = sigils.para(tag)
    wanted = _normal(_flip(meaning)) if poetry else meaning
    for mode in (0, 1, 2):
        content = _markdown(wanted, sigils, mode)
        line = prefix + content
        if not prefix and content == SCENE_BREAK:
            continue
        if mode < 2:
            again = _line_items(content, sigils)
            if poetry:
                again = _flip(again)
            if _normal(again) != meaning:
                continue
        # The whole way round, through the same code a save uses.
        html = line_html(line, sigils)
        if not html.startswith(tag) or not html.endswith("</p>"):
            continue
        check = list(_tokens(html))
        if not check or check[0][0] != "open" or check[-1][0] != "close":
            continue
        back = _items(html, check[1:-1], sigils)
        if back is not None and _normal(back) == meaning:
            return line
    return None


def _item_length(item, sigils):
    if item[0] == "t":
        return len(item[1])
    if item[0] == "a":
        return len(_text_of(item[1]))
    return 0


def insert_inline(line, offset, html, sigils):
    """``line`` with a piece of inline HTML put in after ``offset`` characters
    of its text (as ``textContent`` counts them), or ``None`` if it cannot be
    done exactly. This is how a Darling cut from the middle of a sentence goes
    back."""
    if block_info(line, sigils) or line == SCENE_BREAK:
        return None
    tag = para_tag(line, sigils)
    info = sigils.info(line[0]) if line else None
    content = line[1:] if info and info["kind"] == "para" else line
    poetry = bool(info and info["kind"] == "para" and info["poetry"])
    try:
        tokens = list(_tokens("<p>" + html + "</p>"))
        added = _items("<p>" + html + "</p>", tokens[1:-1], sigils)
    except Unsafe:
        return None
    if added is None:
        return None
    items = _line_items(content, sigils)
    if poetry:
        items = _flip(items)
    out = []
    left = offset
    placed = False
    for item in items:
        length = _item_length(item, sigils)
        if placed or left > length or (left == length and item[0] != "t" and length):
            out.append(item)
            left -= length
            continue
        if item[0] == "t":
            out.append(("t", item[1][:left], item[2], item[3]))
            out.extend(added)
            out.append(("t", item[1][left:], item[2], item[3]))
        elif left == 0:
            out.extend(added)
            out.append(item)
        else:
            out.append(item)
            out.extend(added)
        placed = True
        left = 0
    if not placed:
        out.extend(added)
    return _compose(tag, _normal(out), poetry, sigils)


def _block_role(source, start, end):
    tag = _first_tag(source[start:end])
    if not tag.lower().startswith("<p"):
        return "other", ""
    attrs = _attributes(tag)
    classes = attrs.get("class", "").split()
    text = _text_of(source[start:end]).strip()
    if "ghost" in classes:
        return "ghost", "OUTLINE NOTE"
    if "scene-break" in classes and text == SCENE_BREAK:
        return "scene", ""
    return "other", ""


def parse_chapter(source, sigils):
    """Parse a chapter file's text. Never raises; see :class:`Chapter`."""
    try:
        return _parse(source, sigils)
    except Unsafe as error:
        return _readonly(source, str(error))
    except RecursionError:
        return _readonly(source, "markup nested too deeply")


def _readonly(source, reason):
    texts = re.findall(r"<p\b[^>]*>(.*?)</p>", source, flags=re.S)
    lines = [SIGIL_RE.sub("?", _SOFT_SPACE.sub(" ", _text_of(text))) for text in texts]
    return Chapter(source, lines or [""], [source], [reason], readonly=True)


def _parse(source, sigils):
    nodes, problems = _top_level(source)
    lines = []
    chunks = []
    pads = []
    notes = []
    pending = ""
    for start, end, tokens in nodes:
        chunk = source[start:end]
        if tokens == "space":
            if chunks:
                chunks[-1] += chunk
                pads[-1] = (pads[-1][0], pads[-1][1] + chunk)
            else:
                pending += chunk
            continue
        line = None
        if tokens is not None:
            line = _derive(source, start, end, tokens, sigils)
        if line is None:
            role, label = _block_role(source, start, end)
            if SIGIL_RE.search(_html.unescape(chunk)):
                raise Unsafe("private-use characters in the file")
            line = sigils.block(chunk, role, label)
            if role == "other":
                notes.append("kept as it is: " + _summary(chunk))
        lines.append(line)
        chunks.append(pending + chunk)
        pads.append((pending, ""))
        pending = ""
    if not lines:
        return Chapter(source, [""], [source], problems, notes=notes)
    return Chapter(source, lines, chunks, problems, notes=notes, pads=pads)


def _summary(raw, limit=60):
    flat = " ".join(raw.split())
    return flat if len(flat) <= limit else flat[:limit - 3] + "..."


def serialize(lines, sigils, chapter=None):
    """The chapter file text for ``lines``.

    With the :class:`Chapter` the lines were loaded from, every line that still
    reads as it did keeps its original bytes; an untouched chapter comes back
    exactly as it was read.
    """
    if chapter is None:
        return "".join(line_html(line, sigils) for line in lines)
    if chapter.readonly:
        return chapter.source
    old = chapter.lines
    if lines == old:
        return chapter.source
    head = 0
    limit = min(len(old), len(lines))
    while head < limit and old[head] == lines[head]:
        head += 1
    tail = 0
    while tail < limit - head and old[len(old) - 1 - tail] == lines[len(lines) - 1 - tail]:
        tail += 1
    out = list(chapter.chunks[:head])
    old_middle = old[head:len(old) - tail]
    new_middle = lines[head:len(lines) - tail]
    if old_middle and new_middle:
        matcher = SequenceMatcher(None, old_middle, new_middle, autojunk=False)
        for code, old_from, old_to, new_from, new_to in matcher.get_opcodes():
            if code == "equal":
                out.extend(chapter.chunks[head + old_from:head + old_to])
            elif code == "replace" and old_to - old_from == new_to - new_from:
                # the same paragraphs, reworded: the spacing between them stays
                for offset, line in enumerate(new_middle[new_from:new_to]):
                    lead, trail = chapter.pads[head + old_from + offset]
                    out.append(lead + line_html(line, sigils) + trail)
            else:
                out.extend(line_html(line, sigils) for line in new_middle[new_from:new_to])
    else:
        out.extend(line_html(line, sigils) for line in new_middle)
    if tail:
        out.extend(chapter.chunks[len(old) - tail:])
    return "".join(out)


# ------------------------------------------------------------ line helpers


def para_tag(line, sigils):
    """The opening tag a line's paragraph will be written with."""
    if line:
        info = sigils.info(line[0])
        if info and info["kind"] == "para":
            return info["html"]
    return "<p>"


def with_para_tag(line, tag, sigils):
    """``line`` with its paragraph's opening tag replaced by ``tag``."""
    if line:
        info = sigils.info(line[0])
        if info and info["kind"] == "para":
            line = line[1:]
    return line if tag == "<p>" else sigils.para(tag) + line


def block_info(line, sigils):
    """The block a line stands for, when the line is one block and no more."""
    if len(line) == 1:
        info = sigils.info(line)
        if info and info["kind"] == "block":
            return info
    return None


def is_scene_break(line, sigils):
    if line == SCENE_BREAK:
        return True
    info = block_info(line, sigils) if len(line) == 1 else None
    return bool(info and info["role"] == "scene")


def is_prose(line, sigils):
    """True for a line that is a paragraph of the writer's own words."""
    if not line or line == SCENE_BREAK:
        return False
    if SIGIL_RE.search(line):
        for char in line:
            if is_sigil(char) and sigils.kind(char) == "block":
                return False
    return bool(plain_text(line, sigils).strip())


def plain_text(line, sigils, marks=True):
    """A line as ``textContent`` reads it: no asterisks, marks as their text.

    ``marks=False`` leaves out the text of placeholder flags and footnotes, the
    way NEO's word count and first-line peeks do.
    """
    out = []
    for char, (kind, _bold, _italic) in zip(line, scan(line)):
        if kind == "text":
            out.append(char)
        elif kind == "sigil":
            info = sigils.info(char)
            if info and info["kind"] in ("atom", "block"):
                if marks or (info["kind"] == "block" and info["role"] == "other"):
                    out.append(info["text"])
                elif info["kind"] == "atom" and info["html"].lower().startswith("<br"):
                    out.append(" ")
    return "".join(out)


def count_line(line, sigils):
    """Words in one line, the way NEO counts a chapter."""
    if not SIGIL_RE.search(line):
        return words.count_line(line)
    total = words.count_line(SIGIL_RE.sub(
        lambda m: " " if sigils.kind(m.group(0)) in ("atom", "block") else "", line
    ))
    for char in line:
        if is_sigil(char):
            info = sigils.info(char)
            if info and info["kind"] == "block":
                total += info["words"]
    return total


def count_lines(lines, sigils):
    return sum(count_line(line, sigils) for line in lines)


def scenes(lines, sigils):
    """The chapter cut at its scene breaks, as NEO's outline cuts it.

    Returns a list of dicts: ``start`` / ``end`` (line range, break excluded),
    ``first`` (first words of the scene), ``words``, ``sec_id`` (the id of the
    outline note it carries, if any), ``anchor`` (row of its first paragraph of
    prose, or ``None``) and ``ghost`` (True when the scene is only an outline
    note not yet written).
    """
    result = []
    start = 0
    bounds = []
    for row, line in enumerate(lines):
        if is_scene_break(line, sigils):
            bounds.append((start, row))
            start = row + 1
    bounds.append((start, len(lines)))
    for first_row, last_row in bounds:
        scene = {
            "start": first_row, "end": last_row, "first": "", "words": 0,
            "sec_ids": [], "anchor": None, "ghost": False,
        }
        for row in range(first_row, last_row):
            line = lines[row]
            block = block_info(line, sigils)
            if block:
                if block["role"] == "ghost":
                    sec_id = block["attrs"].get("data-sec-id")
                    if sec_id:
                        scene["sec_ids"].append(sec_id)
                    scene["ghost"] = True
                continue
            sec_id = get_attr(para_tag(line, sigils), "data-sec-id")
            if sec_id:
                scene["sec_ids"].append(sec_id)
            scene["words"] += count_line(line, sigils)
            if is_prose(line, sigils):
                if scene["anchor"] is None:
                    scene["anchor"] = row
                    scene["first"] = " ".join(plain_text(line, sigils, marks=False).split())
        if scene["anchor"] is not None:
            scene["ghost"] = False
        result.append(scene)
    return result


def fragment_lines(html, sigils):
    """Lines for a piece of HTML that may be inline (a Darling cut from the
    middle of a paragraph) or a run of paragraphs. Returns ``(lines, block)``;
    ``lines`` is ``None`` for markup that is malformed or cannot be carried.
    """
    block = bool(re.search(r"<p[\s>]", html, flags=re.I))
    chapter = parse_chapter(html if block else "<p>" + html + "</p>", sigils)
    if chapter.readonly or chapter.problems:
        return None, block
    return list(chapter.lines), block


# ---------------------------------------------------------------- display

ASCII_FALLBACK = {
    "‘": "'", "’": "'", "‚": ",", "‛": "'",
    "“": '"', "”": '"', "„": '"', "‟": '"',
    "–": "-", "—": "-", "―": "-", "‒": "-",
    "‐": "-", "‑": "-", "…": ".", "«": "<",
    "»": ">", "‹": "<", "›": ">", "•": "*",
}


def show_char(char, ascii_only=False):
    """One screen cell for one character of prose."""
    if ascii_only:
        swap = ASCII_FALLBACK.get(char)
        if swap:
            return swap
        if ord(char) > 126:
            flat = unicodedata.normalize("NFKD", char)[:1]
            return flat if flat and 32 <= ord(flat) <= 126 else "?"
    if char.isprintable():
        return char
    if unicodedata.category(char) == "Zs" or char == "\t":
        return " "
    return "?"


def show(line, sigils, ascii_only=False):
    """``[(cell, look)]`` for a line, one per character. ``look`` is
    ``"text"``, ``"strong"`` (bold or italic words) or ``"quiet"`` (asterisks,
    escapes and sigils)."""
    cells = []
    for char, (kind, bold, italic) in zip(line, scan(line)):
        if kind == "text":
            cells.append((show_char(char, ascii_only), "strong" if bold or italic else "text"))
        elif kind == "sigil":
            info = sigils.info(char)
            cells.append((info["show"] if info else "?", "quiet"))
        else:
            cells.append((char, "quiet"))
    return cells


def block_label(info, width):
    """One row of text standing for an opaque block."""
    if info["role"] == "scene":
        return "* * *"
    text = " ".join(info["text"].split())
    if info["role"] == "ghost":
        label = "[NOTE] " + text
    else:
        label = "[KEPT AS IS] " + (text or _summary(info["html"], 40))
    label = "".join(show_char(c) for c in label)
    return label if len(label) <= width else label[:max(0, width - 1)] + "~"
