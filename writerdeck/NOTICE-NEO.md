# Credit: NEO

The writerdeck's book mode exists because of **NEO**, a word processor for
books by Hugh Howey: https://github.com/hughhowey/neo

NEO is released under the MIT License, Copyright (c) 2026 Hugh Howey. The
licence text is reproduced at the end of this file.

## What comes from NEO

**The file format.** Book mode stores books in NEO's own library layout
(`library.json`, `book-…/book.json`, `chapters/<id>.html`, `darlings.json`,
`stickies.json`) so that the same books open in NEO. The format was learned by
reading NEO's source at commit `7366b41f5a21d90b049e0408f250a42da056c900`;
`NEO-FORMAT.md` records what was read where.

**The ideas.** The bookshelf with shelves and word-goal progress; chapters
that number themselves; one Enter for a paragraph, two for a scene break,
three for a new chapter, and Backspace to walk it back; poetry and flush
paragraphs; smart quotes, dashes and the ellipsis as they are typed; Markdown
asterisks for emphasis; the outline of chapters and scenes with a note on
each; Darlings ("kill your darlings" without losing them, restored to where
they came from); word sprints; a prologue and an epilogue as kinds of
chapter; "words are never discarded" and "do not rewrite a chapter that has
not changed". All of these are NEO's.

## What code was taken

No NEO file is included in this repository, and nothing was copied and pasted
from it. The writerdeck is Python for a text console; NEO is JavaScript for a
browser engine. But several small pieces of logic were **translated from
NEO's JavaScript into Python, closely enough to count as derived from it**,
because behaving exactly as NEO does was the point:

| Deck code | Translated from (NEO) |
|---|---|
| `typo.py`: `quote_open_in`, `quote_opens_after`, `typed_quote`, `smart_key` | `app/typing-rules.js`: `quoteOpenIn`, `quoteOpensAfter`, `typedQuote`, and the dash and ellipsis lines of `smartKeys` (English rules only) |
| `neohtml.py`: the three emphasis patterns (`_PAT1`–`_PAT3`) | `app/typing-rules.js`: `markdownInline`, `mdEmphasisMatch` (asterisks only) |
| `neolib.py`: `kind_of`, `kind_count`, `chapter_name`, `chapter_mark`, `roman`, `Book.story_end`, the kind lists | `app/core.js`: `chapterKind`, `kindCount`, `chapterName`, `chapterMark`, `CHAPTER_KINDS`, `STORY_KINDS`, `BACK_KINDS`; `app/shelf.js`: `roman`, `pageKindName`; `app/nav.js`: `storyEnd` |
| `neolib.py`: `next_day_count`, `day_words` | `app/saving.js`: `nextDayCount`, `dayWords` |
| `neolib.py`: `slug`, the id shapes in `new_id`, the new-library and new-book objects in `load` and `create_book` | `main.js`: `book:create`, `ensureLibrary`; id expressions in `app/vim.js`, `app/cards.js`, `app/tabs.js`, `app/shelf.js` |
| `neolib.py`: `write_json` / `read_json` (keep a `.bak`, fall back on `.tmp` then `.bak`), the lost-`book.json` and lost-`library.json` rebuilds | `main.js`: `writeJSON`, `readJSON`, `rebuildBookMeta`, `readLibraryFile` |
| `bookui.py`: `_book_enter`, `_split_chapter`, the Backspace and Delete rules, `_scene_note`, `_darling_place`, `_restore_darling`, `cmd_darling` | the behaviour of `app/typing.js` (`handleEnter`, `splitChapterAt`, `chapterStartBackspace`, `emptyChapterBackspace`), `app/typing-rules.js` (`sceneBreakDelete`), `app/paragraphs.js`, `app/cards.js` (`saveCard`, `restoreDarling`), `app/tabs.js` (`findDarlingPosition`, `moveSelectionToDarlings`), re-implemented over a line editor rather than the DOM |

Everything else (the chapter parser and its round-trip guarantees, the sigil
scheme, the screens, the checker and the sample generator) was written for
the writerdeck.

A few sentences of on-screen wording echo NEO's ("ORIGINAL SPOT IS GONE -
RESTORED TO THE END OF …").

## NEO's licence

    MIT License

    Copyright (c) 2026 Hugh Howey

    Permission is hereby granted, free of charge, to any person obtaining a copy
    of this software and associated documentation files (the "Software"), to deal
    in the Software without restriction, including without limitation the rights
    to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
    copies of the Software, and to permit persons to whom the Software is
    furnished to do so, subject to the following conditions:

    The above copyright notice and this permission notice shall be included in all
    copies or substantial portions of the Software.

    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
    FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
    AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
    OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
    SOFTWARE.
