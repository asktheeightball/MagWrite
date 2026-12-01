"""Smart typography: what a typed key becomes, given the text before it."""

import unittest

from writerdeck import typo

LQ, RQ, LS, RS = "“", "”", "‘", "’"
EM, ELLIPSIS = "—", "…"


def type_out(keys, before=""):
    """Type ``keys`` one at a time after ``before``, applying the rules."""
    text = before
    for key in keys:
        swap = typo.smart_key(key, text)
        if swap is None:
            text += key
        else:
            count, insert = swap
            text = text[:len(text) - count] + insert
    return text


class QuoteTests(unittest.TestCase):
    def test_double_quotes_open_and_close(self):
        self.assertEqual(type_out('"Hello," she said.'), LQ + "Hello," + RQ + " she said.")
        self.assertEqual(type_out('He said, "No."'), "He said, " + LQ + "No." + RQ)
        self.assertEqual(type_out('("quoted")'), "(" + LQ + "quoted" + RQ + ")")
        self.assertEqual(type_out('"Really?" "Yes!"'), LQ + "Really?" + RQ + " " + LQ + "Yes!" + RQ)

    def test_apostrophes(self):
        self.assertEqual(type_out("don't"), "don" + RS + "t")
        self.assertEqual(type_out("the dogs' bowls"), "the dogs" + RS + " bowls")
        self.assertEqual(type_out("James's"), "James" + RS + "s")
        self.assertEqual(type_out("rock 'n' roll"), "rock " + LS + "n" + RS + " roll")
        # At the start of a word NEO opens a quote; so does this ('tis is the
        # known casualty of that rule).
        self.assertEqual(type_out("'tis"), LS + "tis")

    def test_nested_quotes(self):
        self.assertEqual(
            type_out('"She said, \'no,\' and left."'),
            LQ + "She said, " + LS + "no," + RS + " and left." + RQ)
        self.assertEqual(
            type_out('"\'Never,\' he said."'),
            LQ + LS + "Never," + RS + " he said." + RQ)
        self.assertEqual(type_out('"It\'s \'fine.\'"'),
                         LQ + "It" + RS + "s " + LS + "fine." + RS + RQ)

    def test_a_quote_after_a_dash_closes_speech_that_was_cut_off(self):
        self.assertEqual(type_out('"I was just--"'), LQ + "I was just" + EM + RQ)
        # ... but opens one when no quotation is open in the paragraph
        self.assertEqual(type_out('He turned--"Now."'), "He turned" + EM + LQ + "Now." + RQ)
        self.assertEqual(type_out("'I only--'"), LS + "I only" + EM + RS)
        # an apostrophe earlier in the paragraph is not an open quotation
        self.assertEqual(type_out("It's over--'now'"), "It" + RS + "s over" + EM + LS + "now" + RS)

    def test_quote_open_in(self):
        self.assertTrue(typo.quote_open_in(LQ + "open", LQ, RQ))
        self.assertFalse(typo.quote_open_in(LQ + "closed" + RQ, LQ, RQ))
        self.assertTrue(typo.quote_open_in('a straight " one', LQ, RQ, '"'))
        self.assertFalse(typo.quote_open_in("don" + RS + "t", LS, RS))


class DashAndEllipsisTests(unittest.TestCase):
    def test_two_hyphens_make_an_em_dash(self):
        self.assertEqual(type_out("wait--what"), "wait" + EM + "what")
        self.assertEqual(type_out("a -- b"), "a " + EM + " b")
        self.assertEqual(type_out("---"), EM + "-")
        self.assertEqual(type_out("----"), EM + EM)

    def test_single_hyphens_are_left_alone(self):
        for text in ("well-known", "pages 10-12", "-5 degrees", "a - b", "3-2-1", "pre- and post-war"):
            self.assertEqual(type_out(text), text)

    def test_a_dash_between_numbers_follows_the_same_rule(self):
        self.assertEqual(type_out("1914--1918"), "1914" + EM + "1918")

    def test_three_dots_make_an_ellipsis(self):
        self.assertEqual(type_out("and then..."), "and then" + ELLIPSIS)
        self.assertEqual(type_out("end."), "end.")
        self.assertEqual(type_out("two.."), "two..")
        self.assertEqual(type_out("...."), ELLIPSIS + ".")
        self.assertEqual(type_out("3.14"), "3.14")
        self.assertEqual(type_out("e.g. this"), "e.g. this")

    def test_other_keys_are_not_touched(self):
        for key in "ab ,;:!?*_/\\":
            self.assertIsNone(typo.smart_key(key, "some text.."))

    def test_the_literal_is_what_backspace_puts_back(self):
        self.assertEqual(typo.literal_for("-", "-"), "--")
        self.assertEqual(typo.literal_for(".", ".."), "...")
        self.assertEqual(typo.literal_for('"', ""), '"')


if __name__ == "__main__":
    unittest.main()
