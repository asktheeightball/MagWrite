"""Chapter HTML <-> lines: every construct, and nothing lost on the way."""

import random
import unittest

from writerdeck import neohtml
from writerdeck.neohtml import FLUSH, POETRY, Sigils, parse_chapter, serialize

FLAG = '<span class="ph-mark" data-sid="s-abc" contenteditable="false">⚑</span>'
FOOTNOTE = '<span class="fn" data-note="See the appendix." contenteditable="false">​</span>'

# source, the lines the deck shows (None: do not check), and the canonical
# rewrite of every paragraph (None: same as the source)
CONSTRUCTS = (
    ("<p>Plain prose.</p>", ["Plain prose."], None),
    ("<p><br></p>", [""], None),
    ("", [""], "<p><br></p>"),
    ("<p>He <i>ran</i>, then <b>ran</b>, then <b><i>ran</i></b>.</p>",
     ["He *ran*, then **ran**, then ***ran***."], None),
    ("<p><em>em</em> and <strong>strong</strong></p>", ["*em* and **strong**"],
     "<p><i>em</i> and <b>strong</b></p>"),
    ('<p class="scene-break">***</p>', ["***"], None),
    ('<p class="poetry"><i>Roses are red</i></p>', [POETRY + "Roses are red"], None),
    ('<p class="poetry"><i><br></i></p>', [POETRY], None),
    ('<p class="poetry"><i>a </i>b<i> c</i></p>', [POETRY + "a *b* c"], None),
    ('<p class="flush">No indent.</p>', [FLUSH + "No indent."], None),
    ('<p class="flush"><br></p>', [FLUSH], None),
    ("<p>a &amp; b &lt; c &gt; d&nbsp;e</p>", ["a & b < c > d\xa0e"], None),
    ("<p>caf&eacute; &#8212; &#x2026;</p>", ["caf\xe9 — …"], "<p>caf\xe9 — …</p>"),
    ("<p>“Quote,” she said—‘yes’…</p>",
     ["“Quote,” she said—‘yes’…"], None),
    ("<p>2 * 3 * 4 = 24, and f*** it</p>", ["2 * 3 * 4 = 24, and f*** it"], None),
    ("<p>*not italic* in the file</p>", ["\\*not italic\\* in the file"], None),
    ("<p>***</p>", ["\\*\\*\\*"], None),
    ("<p>a back\\slash and \\* both</p>", None, None),
    ("<p>Flag " + FLAG + " here</p>", None, None),
    ("<p>Noted" + FOOTNOTE + " twice.</p>", None, None),
    ("<p>line one<br>line two</p>", None, None),
    ("<p>trailing break<br></p>", None, None),
    ('<p style="text-align: center;">Centered</p>', None, None),
    ('<p data-sec-id="sec-1">Outlined scene.</p>', None, None),
    ('<p class="litrpg">[ HP  10 / 10 ]</p>', None, None),
    ("<p>with <u>under <i>lined</i></u> and <s>struck</s> and x<sup>2</sup></p>", None, None),
    ('<p><b style="font-style: italic;">engine bold italic</b></p>', None, None),
    ("<p>un<i>believ</i>able</p>", None, None),
    ("<p><i>one</i><b>two</b></p>", None, None),
    ("<p><b>bold <i>both</i> bold</b></p>", ["**bold** ***both*** **bold**"],
     "<p><b>bold</b> <b><i>both</i></b> <b>bold</b></p>"),
    ("<p><i> spaced </i>out</p>", [" *spaced* out"], "<p> <i>spaced</i> out</p>"),
    ("<p>a<!-- comment -->b</p>", None, None),
    ('<p class="ghost" data-sec-id="sec-9">What happens here</p>', None, None),
    ('<p class="scene-break" data-sec-brk="sec-9">***</p>', None, None),
    ('<p class="scene-break">* * *</p>', None, None),
    ("<div>a stray block</div>", None, None),
    ("<h2>A heading</h2>", None, None),
    ("<ul><li>one</li><li>two</li></ul>", None, None),
    ("loose text with no paragraph", None, None),
    ("<br>", None, None),
)


class RoundTripTests(unittest.TestCase):
    def test_every_construct_keeps_its_bytes_when_untouched(self):
        for source, lines, _canonical in CONSTRUCTS:
            sigils = Sigils()
            chapter = parse_chapter(source, sigils)
            self.assertFalse(chapter.readonly, source)
            if lines is not None:
                self.assertEqual(chapter.lines, lines, source)
            self.assertEqual("".join(chapter.chunks), source, source)
            self.assertEqual(serialize(list(chapter.lines), sigils, chapter), source, source)

    def test_every_construct_survives_being_rewritten_whole(self):
        """Serialising from the lines alone (no original bytes to lean on)
        gives markup that means the same and reads back to the same lines."""
        for source, _lines, canonical in CONSTRUCTS:
            sigils = Sigils()
            chapter = parse_chapter(source, sigils)
            rewritten = serialize(chapter.lines, sigils)
            if canonical is None:
                canonical = source
            self.assertEqual(rewritten, canonical, source)
            again = parse_chapter(rewritten, sigils)
            self.assertEqual(again.lines, chapter.lines, source)
            self.assertEqual(serialize(again.lines, sigils), rewritten, source)

    def test_all_constructs_together_with_whitespace_between(self):
        source = "\n".join(c[0] for c in CONSTRUCTS if c[0]) + "\n"
        sigils = Sigils()
        chapter = parse_chapter(source, sigils)
        self.assertEqual(chapter.problems, [])
        self.assertEqual(len(chapter.lines), len([c for c in CONSTRUCTS if c[0]]))
        self.assertEqual(serialize(list(chapter.lines), sigils, chapter), source)

    def test_editing_one_paragraph_leaves_every_other_byte_alone(self):
        pieces = [c[0] for c in CONSTRUCTS if c[0]]
        source = "\r\n".join(pieces)
        sigils = Sigils()
        chapter = parse_chapter(source, sigils)
        lines = list(chapter.lines)
        lines[0] = "Plain prose, changed."
        out = serialize(lines, sigils, chapter)
        self.assertEqual(out, "<p>Plain prose, changed.</p>" + source[len(pieces[0]):])
        # ... and in the middle, with a paragraph added and one removed
        lines = list(chapter.lines)
        lines.insert(5, "A new paragraph with *emphasis*.")
        del lines[9]
        out = serialize(lines, sigils, chapter)
        self.assertIn("<p>A new paragraph with <i>emphasis</i>.</p>", out)
        for index, piece in enumerate(pieces):
            if index != 8:
                self.assertIn(piece, out, piece)
        self.assertNotIn(pieces[8], out)

    def test_duplicate_paragraphs_do_not_confuse_the_mapping(self):
        source = "<p>Yes.</p>\n<p>Yes.</p>\n<p><em>Yes.</em></p>\n<p>Yes.</p>"
        sigils = Sigils()
        chapter = parse_chapter(source, sigils)
        lines = list(chapter.lines)
        lines.insert(2, "No.")
        self.assertEqual(serialize(lines, sigils, chapter),
                         "<p>Yes.</p>\n<p>Yes.</p>\n<p>No.</p><p><em>Yes.</em></p>\n<p>Yes.</p>")

    def test_unknown_markup_is_kept_when_its_own_paragraph_is_edited(self):
        source = ("<p>Flag " + FLAG + " and a note" + FOOTNOTE + " and <u>under</u> and "
                  '<span style="color: red;">red</span>.</p>')
        sigils = Sigils()
        chapter = parse_chapter(source, sigils)
        line = chapter.lines[0]
        edited = line.replace("Flag", "A flag").replace(".", "!")
        out = serialize([edited], sigils, chapter)
        self.assertEqual(out, source.replace("Flag", "A flag").replace("red</span>.", "red</span>!"))

    def test_paragraph_attributes_are_kept_when_the_paragraph_is_edited(self):
        source = '<p style="text-align: center;" data-sec-id="sec-7" class="flush">Old words</p>'
        sigils = Sigils()
        chapter = parse_chapter(source, sigils)
        self.assertEqual(len(chapter.lines[0]), 1 + len("Old words"))
        out = serialize([chapter.lines[0].replace("Old", "New *italic*")], sigils, chapter)
        self.assertEqual(out, source.replace("Old", "New <i>italic</i>"))

    def test_malformed_markup_is_kept_verbatim_from_where_it_breaks(self):
        for source, problem in (
            ("<p>fine</p><p>never closed <i>oops", "never closed"),
            ("<p>fine</p></div><p>after</p>", "nothing open"),
            ("<p>fine</p><p>a <b>crossed <i>pair</b></i></p><p>x</p>", "closes"),
            ("<p>one<p>two</p></p>", "inside"),
        ):
            sigils = Sigils()
            chapter = parse_chapter(source, sigils)
            self.assertTrue(any(problem in p for p in chapter.problems), (source, chapter.problems))
            self.assertEqual(chapter.lines[0], "fine" if source.startswith("<p>fine") else chapter.lines[0])
            self.assertEqual(serialize(list(chapter.lines), sigils, chapter), source)
            lines = list(chapter.lines)
            if lines[0] == "fine":
                lines[0] = "still fine"
                self.assertEqual(serialize(lines, sigils, chapter),
                                 "<p>still fine</p>" + source[len("<p>fine</p>"):])

    def test_private_use_characters_make_the_chapter_read_only(self):
        for source in ("<p>odd  char</p>", "<p>odd &#xE000; entity</p>",
                       '<p data-x="\U000f0001">attr</p>', "<p>x</p><div></div>"):
            chapter = parse_chapter(source, Sigils())
            self.assertTrue(chapter.readonly, source)
            self.assertTrue(chapter.problems)
            self.assertEqual(serialize(["anything at all"], Sigils(), chapter), source)

    def test_soft_whitespace_inside_a_paragraph_reads_as_a_space(self):
        source = "<p>one\ntwo\tthree</p>"
        sigils = Sigils()
        chapter = parse_chapter(source, sigils)
        self.assertEqual(chapter.lines, ["one two three"])
        self.assertEqual(serialize(list(chapter.lines), sigils, chapter), source)

    def test_control_characters_keep_their_paragraph_opaque(self):
        source = "<p>bell\x07</p><p>fine</p>"
        sigils = Sigils()
        chapter = parse_chapter(source, sigils)
        self.assertIsNotNone(neohtml.block_info(chapter.lines[0], sigils))
        self.assertEqual(chapter.lines[1], "fine")
        self.assertEqual(serialize(list(chapter.lines), sigils, chapter), source)

    def test_bytes_that_are_not_utf8_survive(self):
        data = b"<p>caf\xe9 latin-1</p><p>fine</p>"
        source = data.decode("utf-8", "surrogateescape")
        sigils = Sigils()
        chapter = parse_chapter(source, sigils)
        out = serialize([chapter.lines[0], "fine, edited"], sigils, chapter)
        self.assertEqual(out.encode("utf-8", "surrogateescape"),
                         b"<p>caf\xe9 latin-1</p><p>fine, edited</p>")


class LineTests(unittest.TestCase):
    def html(self, line, sigils=None):
        return neohtml.line_html(line, sigils or Sigils())

    def test_typed_emphasis(self):
        for line, html in (
            ("an *italic* word", "<p>an <i>italic</i> word</p>"),
            ("a **bold** word", "<p>a <b>bold</b> word</p>"),
            ("***both***", "<p><b><i>both</i></b></p>"),
            ("**a *nested* one**", "<p><b>a </b><b><i>nested</i></b><b> one</b></p>"),
            ("*a **nested** one*", "<p><i>a </i><b><i>nested</i></b><i> one</i></p>"),
            ("*two words* and *two more*", "<p><i>two words</i> and <i>two more</i></p>"),
            ("“*Titanic*’s wake,” *she* said.",
             "<p>“<i>Titanic</i>’s wake,” <i>she</i> said.</p>"),
            ("5 * 3 * 2 is thirty", "<p>5 * 3 * 2 is thirty</p>"),
            ("an *unclosed star", "<p>an *unclosed star</p>"),
            ("a * spaced * pair", "<p>a * spaced * pair</p>"),
            ("mid*word*stars", "<p>mid*word*stars</p>"),
            ("\\*escaped\\* stars", "<p>*escaped* stars</p>"),
            ("a < b & c > d", "<p>a &lt; b &amp; c &gt; d</p>"),
            ("", "<p><br></p>"),
            ("***", '<p class="scene-break">***</p>'),
            (POETRY + "verse with a *roman* word",
             '<p class="poetry"><i>verse with a </i>roman<i> word</i></p>'),
            (POETRY, '<p class="poetry"><i><br></i></p>'),
            (FLUSH + "*flush* italic", '<p class="flush"><i>flush</i> italic</p>'),
        ):
            self.assertEqual(self.html(line), html, line)

    def test_what_is_typed_reads_back_as_typed(self):
        sigils = Sigils()
        for line in ("an *italic* word", "a **bold** one", "***both***", "5 * 3", "",
                     "***", POETRY + "verse *roman* verse", FLUSH + "flush", "a\xa0b",
                     "“Hi,” *she* said—…"):
            html = neohtml.line_html(line, sigils)
            self.assertEqual(parse_chapter(html, sigils).lines, [line], line)

    def test_stray_and_unbalanced_sigils_cannot_break_the_markup(self):
        sigils = Sigils()
        chapter = parse_chapter("<p>a <u>b</u> c</p>" + '<p class="ghost" data-sec-id="s">note</p>', sigils)
        line, block = chapter.lines
        open_tag, close_tag = line[2], line[4]
        self.assertEqual(neohtml.line_html("x" + close_tag + "y", sigils), "<p>xy</p>")
        self.assertEqual(neohtml.line_html("x" + open_tag + "y", sigils), "<p>x<u>y</u></p>")
        self.assertEqual(neohtml.line_html("mid" + POETRY + "dle", sigils), "<p>middle</p>")
        self.assertEqual(neohtml.line_html("before" + block + "after", sigils),
                         '<p>before</p><p class="ghost" data-sec-id="s">note</p><p>after</p>')
        self.assertEqual(neohtml.line_html("x\U000f4321y", sigils), "<p>xy</p>")

    def test_random_typing_always_serialises_to_something_stable(self):
        rng = random.Random(7)
        alphabet = ["a", "b", " ", "*", "*", "\\", "<", "&", "“", ".", "-", POETRY, FLUSH]
        sigils = Sigils()
        for _ in range(400):
            lines = ["".join(rng.choice(alphabet) for _ in range(rng.randint(0, 12)))
                     for _ in range(rng.randint(1, 4))]
            html = serialize(lines, sigils)
            chapter = parse_chapter(html, sigils)
            self.assertEqual(chapter.problems, [], (lines, html))
            self.assertFalse(chapter.readonly)
            self.assertEqual(serialize(list(chapter.lines), sigils, chapter), html)
            self.assertEqual(serialize(chapter.lines, sigils), html, (lines, html))

    def test_display_keeps_one_cell_per_character(self):
        sigils = Sigils()
        chapter = parse_chapter("<p>An <i>italic</i> " + FLAG + " and\xa0<u>x</u> \\ “q”—…</p>", sigils)
        line = chapter.lines[0]
        cells = neohtml.show(line, sigils)
        self.assertEqual(len(cells), len(line))
        text = "".join(c for c, _look in cells)
        self.assertTrue(text.isprintable())
        self.assertIn("*italic*", text)
        looks = dict((c, look) for c, look in cells)
        self.assertEqual(looks["*"], "quiet")
        self.assertEqual(looks["!"], "quiet")      # the placeholder flag
        self.assertEqual(cells[text.index("italic")][1], "strong")
        plain = "".join(c for c, _ in neohtml.show(line, sigils, ascii_only=True))
        self.assertTrue(all(ord(c) < 127 for c in plain), plain)
        self.assertEqual(len(plain), len(line))
        self.assertIn('"q"-.', plain)


class CountingAndScenesTests(unittest.TestCase):
    def test_words_are_counted_as_neo_counts_them(self):
        sigils = Sigils()
        source = (
            "<p>One two <i>three</i>.</p>"
            '<p class="scene-break">***</p>'
            "<p>Four" + FLAG + " five" + FOOTNOTE + " — six</p>"
            '<p class="ghost" data-sec-id="s1">ghost words do not count</p>'
            "<p>seven<br>eight</p>"
            "<div>nine ten</div>"
            '<p class="poetry"><i>eleven</i></p>'
        )
        chapter = parse_chapter(source, sigils)
        self.assertEqual(neohtml.count_lines(chapter.lines, sigils), 11)

    def test_scenes_follow_the_breaks_and_carry_their_notes(self):
        sigils = Sigils()
        source = (
            "<p><br></p><p>The <i>first</i> scene opens.</p><p>More.</p>"
            '<p class="scene-break">***</p>'
            '<p data-sec-id="sec-2">Second scene.</p>'
            '<p class="scene-break" data-sec-brk="sec-3">***</p>'
            '<p class="ghost" data-sec-id="sec-3">Not written yet</p>'
            '<p class="scene-break">***</p>'
            "<p><br></p>"
        )
        chapter = parse_chapter(source, sigils)
        scenes = neohtml.scenes(chapter.lines, sigils)
        self.assertEqual([s["first"] for s in scenes],
                         ["The first scene opens.", "Second scene.", "", ""])
        self.assertEqual([s["sec_ids"] for s in scenes], [[], ["sec-2"], ["sec-3"], []])
        self.assertEqual([s["ghost"] for s in scenes], [False, False, True, False])
        self.assertEqual([s["anchor"] for s in scenes], [1, 4, None, None])
        self.assertEqual(scenes[0]["words"], 5)

    def test_tag_helpers(self):
        sigils = Sigils()
        self.assertEqual(neohtml.add_attr("<p>", "data-sec-id", "sec-1"), '<p data-sec-id="sec-1">')
        self.assertEqual(neohtml.add_attr('<p class="flush">', "data-sec-id", "a\"b"),
                         '<p class="flush" data-sec-id="a&quot;b">')
        with self.assertRaises(ValueError):
            neohtml.add_attr('<p data-sec-id="x">', "data-sec-id", "y")
        line = neohtml.with_para_tag("words", '<p data-sec-id="sec-1">', sigils)
        self.assertEqual(neohtml.para_tag(line, sigils), '<p data-sec-id="sec-1">')
        self.assertEqual(neohtml.line_html(line, sigils), '<p data-sec-id="sec-1">words</p>')
        self.assertEqual(neohtml.with_para_tag(line, "<p>", sigils), "words")
        poem = neohtml.with_para_tag(POETRY + "verse", '<p class="poetry" data-sec-id="s">', sigils)
        self.assertEqual(neohtml.line_html(poem, sigils), '<p class="poetry" data-sec-id="s"><i>verse</i></p>')

    def test_inline_html_goes_back_into_the_middle_of_a_line(self):
        sigils = Sigils()

        def put(line, offset, html):
            new = neohtml.insert_inline(line, offset, html, sigils)
            return None if new is None else neohtml.line_html(new, sigils)

        self.assertEqual(put("Start, and end.", 7, "<i>mid</i> "), "<p>Start, <i>mid</i> and end.</p>")
        self.assertEqual(put("Start, and end.", 0, "Well. "), "<p>Well. Start, and end.</p>")
        self.assertEqual(put("Start, and end.", 15, " More."), "<p>Start, and end. More.</p>")
        self.assertEqual(put("Start, and end.", 99, " More."), "<p>Start, and end. More.</p>")
        self.assertEqual(put("", 0, "words"), "<p>words</p>")
        self.assertEqual(put("an *italic phrase* here", 9, "X"),
                         "<p>an <i>italic</i>X <i>phrase</i> here</p>")
        self.assertEqual(put(POETRY + "verse here", 6, "<b>new</b> "),
                         '<p class="poetry"><i>verse </i><b>new</b><i> here</i></p>')
        flagged = parse_chapter("<p>a " + FLAG + " b</p>", sigils).lines[0]
        self.assertEqual(put(flagged, 3, "X"), "<p>a " + FLAG + "X b</p>")
        self.assertIsNone(neohtml.insert_inline("***", 1, "x", sigils))
        self.assertIsNone(neohtml.insert_inline("fine", 1, "<b>never closed", sigils))
        self.assertIsNone(neohtml.insert_inline("fine", 1, "odd \ue000 char", sigils))

    def test_fragments(self):
        sigils = Sigils()
        lines, block = neohtml.fragment_lines("cut <i>mid</i> sentence", sigils)
        self.assertEqual((lines, block), (["cut *mid* sentence"], False))
        lines, block = neohtml.fragment_lines("<p>one</p><p class=\"flush\">two</p>", sigils)
        self.assertEqual((lines, block), (["one", FLUSH + "two"], True))
        self.assertEqual(neohtml.fragment_lines("<p>bad \uf000</p>", sigils), (None, True))
        self.assertEqual(neohtml.fragment_lines("<p>never <b>closed</p>", sigils), (None, True))


if __name__ == "__main__":
    unittest.main()
