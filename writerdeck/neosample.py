"""Write a small sample NEO library, to see whether the real NEO accepts it.

    python3 -m writerdeck.neosample <folder>

creates ``<folder>/NEO Library`` (it refuses to write into one that already
exists) holding two shelves and one book: a prologue, three chapters, scene
breaks, italic and bold, a poetry paragraph, a flush paragraph, a chapter
note, a scene note, a word goal and one Darling. It is written with the same
code the writing shell uses, so what NEO makes of it is what NEO will make of a
book written on the deck.

Then, on a computer with NEO: File > Library Folder... > Choose Folder..., and
pick the new ``NEO Library`` folder itself. If NEO asks "Bring your books
along?", answer **Leave Them**: "Move Books" would move your real books into
the sample. (File > Library Folder... > Use Default Folder goes back.) What to
look at is printed when the command finishes and listed in ``NEO-FORMAT.md``.
"""

import argparse
import os
import random
import sys
import time

from . import neohtml, neolib

CHECKLIST = (
    "Two shelves: 'Works in Progress' (one book) and 'Finished' (empty).",
    "The book 'The Lamplighter' by A. Sample, with a progress bar toward 2,000 words.",
    "Chapters pane: Prologue, Chapter 1 - The Stair, Chapter 2 - Salt, Chapter 3.",
    "Chapter 1 has two scene breaks (***) and words in italic and bold.",
    "Chapter 2 opens with a poetry paragraph (indented, italic, one word upright)",
    "  and has a flush paragraph (no first-line indent): the notice on the door.",
    "Curly quotes, an em dash and an ellipsis read correctly.",
    "Outline tab: a note on Chapter 1 and a note on its second scene.",
    "Darlings tab: one passage 'from Chapter 3'; Restore puts it back as the",
    "  second paragraph of Chapter 3.",
    "Type in any chapter, quit NEO, then run:  python3 -m writerdeck.neocheck <library>",
)

PROLOGUE = (
    "Before the lamps there was only the tide, and the tide kept no hours.",
    "They built the first light on the rock in a single summer, and it burned whale oil and worry.",
)
CHAPTER_ONE = (
    "The stair had one hundred and eleven steps, and Ines counted them every night because the counting was the only part of the work that was *hers*.",
    "“You’re late,” said the keeper, without turning from the glass.",
    "“The ferry was late. I was **exactly** on time for the ferry.”",
    "***",
    "By midnight the wind had come round to the north—it always did—and the lamp wanted trimming twice an hour.",
    "She wrote the log in a small, square hand: *wind N, sea heavy, nothing sighted…*",
    "***",
    "In the morning there was a boat on the rocks, and nobody in it.",
)
CHAPTER_TWO = (
    neohtml.POETRY + "The sea gives back what it is *lent*",
    neohtml.POETRY + "and keeps the interest.",
    "That was the rhyme the children had, and Ines had always thought it unkind until she saw the boat.",
    neohtml.FLUSH + "NOTICE. The light will not be shown on the night of the 14th. By order.",
    "Somebody had nailed it to the door while she slept.",
)
CHAPTER_THREE = (
    "She took the notice down and read the back of it, which was blank, and then the front again.",
    "“By order of whom?” she asked the empty room.",
)
DARLING = "It was, she thought, the sort of morning that novelists describe at length and sailors do not describe at all."


def build(folder, now=time.time, rand=None):
    """Write the sample under ``folder``. Returns the library folder's path."""
    library = neolib.NeoLibrary(folder, now=now, rand=rand or random.Random())
    if os.path.exists(library.dir):
        raise neolib.NeoError("%s already exists - choose an empty folder" % library.dir)
    library.load(create=True)
    library.new_shelf("Finished")
    book_id = library.create_book("The Lamplighter", "A. Sample", "shelf-1")
    book = library.open_book(book_id)
    sigils = book.sigils

    first = book.order[0]
    book.write_chapter(first, neohtml.serialize(list(PROLOGUE), sigils))
    book.set_kind(first, "prologue")

    lines = list(CHAPTER_ONE)
    scene_id = book.new_section_id()
    anchor = 4   # the first paragraph of the second scene
    lines[anchor] = neohtml.with_para_tag(
        lines[anchor], neohtml.add_attr("<p>", "data-sec-id", scene_id), sigils)
    one = book.create_chapter(1, neohtml.serialize(lines, sigils))
    book.set_chapter_title(one, "The Stair")
    book.set_chapter_note(one, "Ines arrives late; the keeper is already watching the weather.")
    book.set_section_note(one, scene_id, "The long night watch. Plant the wind coming north.", [scene_id])

    two = book.create_chapter(2, neohtml.serialize(list(CHAPTER_TWO), sigils))
    book.set_chapter_title(two, "Salt")
    three = book.create_chapter(3, neohtml.serialize(list(CHAPTER_THREE), sigils))

    book.set_word_goal(2000)
    book.note_words(book.story_words())
    book.save_meta()

    # One Darling, cut from between the two paragraphs of Chapter 3, in the
    # shape NEO's own cut leaves: where it came from is remembered by the text
    # on either side.
    before = neohtml.plain_text(CHAPTER_THREE[0], sigils)
    after = neohtml.plain_text(CHAPTER_THREE[1], sigils)
    book.write_list("darlings", [{
        "id": library.new_id("d-", "", 0),
        "html": "<p>" + DARLING + "</p>",
        "text": DARLING,
        "chapterId": three,
        "chapterLabel": book.name(three),
        "anchorPrefix": before[-60:],
        "anchorSuffix": after[:60],
        "date": library.stamp(),
    }])
    return library.dir


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="writerdeck.neosample",
        description="Write a small sample NEO library to open in the real NEO app.",
    )
    parser.add_argument("folder", help="where to create the 'NEO Library' folder")
    arguments = parser.parse_args(argv)
    try:
        path = build(arguments.folder)
    except (neolib.NeoError, OSError) as error:
        sys.stderr.write("neosample: %s\n" % error)
        return 2
    out = sys.stdout
    if hasattr(out, "reconfigure"):
        try:
            out.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass
    out.write(
        "Sample library written to:\n  %s\n\n"
        "Open it in NEO with File > Library Folder... > Choose Folder... and pick\n"
        "that folder. If NEO asks \"Bring your books along?\" answer LEAVE THEM.\n\n"
        "In NEO, look for:\n" % path)
    for line in CHECKLIST:
        out.write("  - %s\n" % line if not line.startswith("  ") else "  %s\n" % line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
