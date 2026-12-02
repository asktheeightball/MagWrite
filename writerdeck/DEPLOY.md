# Deploying writerdeck to the Pi

Nothing in this file has been run on the device. The program's logic is covered
by host tests; the install script, the launch lines below and the curses front
end have not been executed on a Pi. See "First boot checklist".

> **Book mode (added later).** The owner has since reported the shell working
> on the device: Esc opens the menu, Alt chords and Ctrl+S arrive, typing,
> wrapping, autosave and power-off work. **Book mode has not been run on the
> device and its screens have never been seen on any real display.** It needed
> no change to `tui.py`, `install.sh`, `apply.sh` or `bash_profile`: copying the
> new `writerdeck/` folder over the old one is the whole deployment. See
> "Book mode" below and the additions to the checklist.

## 1. Copy the program onto the card

Copy this whole `writerdeck/` folder to the boot partition so that it sits at:

    /boot/firmware/magwrite/writerdeck/

(On a PC the boot partition is the small FAT volume, so the folder is
`magwrite\writerdeck\` on it.) `tests/` may be left out; it is not needed to run.

`install.sh` must keep LF line endings. `writerdeck/.gitattributes` pins that for
git checkouts; if you copy with a tool that rewrites line endings, the script
will fail with `$'\r': command not found`.

## 2. Add to `/boot/firmware/magwrite/apply.sh`

`apply.sh` already runs as root at every boot. Add these lines:

    # writerdeck: install the writing shell to /opt and create ~/writing
    if [ -f /boot/firmware/magwrite/writerdeck/install.sh ]; then
        bash /boot/firmware/magwrite/writerdeck/install.sh \
            || echo "writerdeck install failed" >&2
    fi

Place them before the part of `apply.sh` that installs `bash_profile`, or
anywhere, as long as they run before the `writer` login on tty1 starts. (If
`apply.sh` uses `set -e`, the `|| echo` keeps a failed install from stopping the
rest of it.)

`install.sh` is idempotent: it copies the folder to `/opt/writerdeck` only when
it differs from what is installed, and creates `/home/writer/writing` owned by
`writer`. It does nothing else.

## 3. Add to `/boot/firmware/magwrite/bash_profile`

    # writerdeck: start the writing shell on the console.
    deck() {
        PYTHONPATH=/opt PYTHONPYCACHEPREFIX="$HOME/.cache/writerdeck" \
            python3 -m writerdeck "$@"
    }
    if [ "$(tty)" = "/dev/tty1" ] \
        && [ -d /opt/writerdeck ] \
        && [ ! -e /boot/firmware/magwrite/noshell ]; then
        deck
        echo "writerdeck exited (status $?). Type 'deck' to go back in."
    fi

Notes on these lines:

- `python3 -m writerdeck` with `PYTHONPATH=/opt` runs the package in
  `/opt/writerdeck`. Documents default to `~/writing`; `deck --root DIR` or
  `WRITERDECK_ROOT=DIR` points it elsewhere.
- `PYTHONPYCACHEPREFIX` puts compiled bytecode under the writer's home, because
  `/opt/writerdeck` is root-owned. Without it Python recompiles every start,
  which works but is slower on a Pi 2.
- The shell is run as a child, not with `exec`, on purpose: when it exits, or if
  it crashes, you land at a normal prompt instead of in a login loop.
- The `tty1` test keeps it off any other console and off a serial login.

## 4. Getting a normal shell prompt

Three ways, in order of convenience:

1. **From inside the shell:** HOME (`Esc`, `Esc` from the page), then `T`
   ("TERMINAL"). The draft is saved first, the deck keeps running underneath,
   and `exit` at the prompt returns to HOME. **Unverified on the device**
   (`tui.terminal`): check that Ctrl+C at the prompt does not end the deck and
   that the screen comes back whole. `Alt+Q` on the page still ends the deck
   program outright, as before; type `deck` to return from that.
2. **Before boot:** create an empty file named `noshell` in the `magwrite`
   folder on the boot partition. The login then goes straight to the prompt.
   Delete the file to restore normal behaviour.
3. **Another console:** `Alt+F2` cannot be typed on a keyboard with no function
   row, but on the Linux console `Alt+Right` / `Alt+Left` also switch virtual
   terminals. That gives a login prompt on tty2 while the shell keeps running on
   tty1. (This is also a hazard: see the checklist.)

## 5. Where things are on the card

    /home/writer/writing/                 documents, plain Markdown
    /home/writer/writing/journal/         YYYY-MM-DD.md
    /home/writer/writing/archive/         archived documents
    /home/writer/writing/.writerdeck/     state.json, config.json, history/
    /home/writer/writing/.writerdeck/history/<document>/NNNNNN-date-time.md
    /home/writer/writing/NEO Library/     books, in NEO's own format (book mode)
    /home/writer/writing/NEO Library/book-<title>-<id>/chapters/<id>.html
    /home/writer/writing/.writerdeck/history/NEO Library/<book>/chapters/<id>/
                                          chapter snapshots (each file holds the
                                          chapter's HTML, whatever its name ends in)

`config.json` is hand-editable (goal, autosave timing, snapshot interval,
`"effects": false` to turn off typed-out text, `"export_history": true` to copy
snapshots to the stick as well). Book mode adds two keys. An existing
`config.json` does not gain them by itself; add them by hand to change them:

    "smart_typography": true     -- to a dash, ... to an ellipsis, curly quotes
    "ascii_display": false       true: draw curly quotes, dashes and accents as
                                 plain ASCII (the files keep the real characters)

Three more keys, also hand-added to an existing `config.json`:

    "typewriter_scroll": true    the line being written stays in the upper two
                                 thirds of the screen; false lets it ride the
                                 bottom row, as it used to
    "paragraph_indent": 2        book mode: cells the first line of a prose
                                 paragraph is set in by, on the screen only
                                 (0 for none)
    "block_cursor": true         the cursor on the page is a solid block; false
                                 gives the console's underline
    "effects": true              also covers the picture collapsing to a line
                                 and a dot at power off (about a second, after
                                 the save), and the bottom row flashing once
                                 when the word goal is reached

`ascii_display` now also covers the status line's goal meter, the bookshelf's
goal bars and the name on HOME, which are drawn with the solid block and the
middle dot. If either shows as a box on the panel, set it true: they become
`[###...]` and `#`.

## 6. Book mode

Books live in `~/writing/NEO Library` in the format of NEO
(https://github.com/hughhowey/neo), so the same folder opens in the NEO desktop
app. `NEO-FORMAT.md` is the format as implemented and the list of what is
unverified; `NOTICE-NEO.md` is the credit. The journal and the Markdown
documents are untouched by it.

The menus are one tree: the page, then the page menu (`Esc` or `Ctrl+O`: the
tools for what is open), then HOME (`Esc` again: books, documents, journal,
new, export, setup, terminal, power off). `Esc` always goes out one level and
`Enter` goes back in. Every start lands on HOME.

Keys (every one is also in the page menu, which changes while a book is open):

    ALT+L            bookshelf            (from anywhere)
      in the list    ENTER open, N new book, R rename book or shelf, G word goal,
                     M / SHIFT+M move book to the next / previous shelf,
                     S new shelf, ESC back
    ALT+O            outline of the open book
      in the list    ENTER go to the chapter or scene, R chapter title,
                     U / D move chapter up / down, Z undo the last move,
                     P / E prologue / epilogue on or off (first / last chapter),
                     C new chapter after this one, N note on the chapter or scene
    ALT+,  ALT+.     previous / next chapter
    ALT+N            new chapter after this one     (ALT+N is "new document"
    ALT+R            chapter title                   and ALT+R "rename" outside
                                                     a book)
    ALT+W            word goal for the book
    ALT+Y  ALT+U     poetry / flush paragraph on or off
    ALT+C            cut this paragraph to Darlings
    ALT+M            mark this paragraph; move; ALT+C then cuts the run. ESC drops
    ALT+A            Darlings: ENTER puts one back where it came from
    ALT+S            timed word sprint; ALT+S again stops it
    ENTER            new paragraph; again on the empty line: scene break (***);
                     again: the chapter ends here and the next begins
    BACKSPACE        under a *** removes it; in an empty chapter removes the
                     chapter; at the very top of a chapter joins it to the one
                     before
    *word*           italic        **word**  bold        \*  a real asterisk
    --  ...  " '     em dash, ellipsis, curly quotes; BACKSPACE straight after
                     gives the typed characters back
    ALT+D, ALT+J     documents, journal: these leave the book (it is saved first)

On the page: `~` at the start of a line is a poetry paragraph, `|` a flush one,
`^` a paragraph carrying formatting from NEO; `!` is a NEO placeholder flag,
`+` a footnote; dim `[NOTE] …` and `[KEPT AS IS] …` lines are things from NEO
the deck shows and will not change.

Nothing in book mode deletes a book. A chapter file is removed only when the
chapter is empty, or when its whole text has just been written into the
chapter before it.

### Checking a library, and a sample for NEO

Both run on the deck at the prompt (Alt+Q) or on any computer with Python 3:

    PYTHONPATH=/opt python3 -m writerdeck.neocheck ~/writing
    PYTHONPATH=/opt python3 -m writerdeck.neosample /tmp/sample

`neocheck` reads a NEO library and reports, per book and chapter, what the deck
could not parse or would not write back byte for byte. It changes nothing. Run
it on a library the real NEO has written before trusting the deck with that
library. `neosample` writes a small library to open in NEO; it prints what to
look for. In NEO: File > Library Folder… > Choose Folder…, pick the sample's
`NEO Library` folder, and answer **Leave Them** if asked "Bring your books
along?" (Move Books would move your real library into the sample).

### Moving a library between the deck and a PC

Off the deck: Alt+X copies everything, `NEO Library` included, to the stick as
`magwrite-export/<date-time>/`. Point NEO at the `NEO Library` folder in that
export, or copy it to where NEO keeps its library.

Onto the deck (unverified; the deck's home is ext4, which Windows cannot write):
copy the `NEO Library` folder to the boot partition's `magwrite` folder, then at
the deck's prompt, with the shell not running:

    cp -r "/boot/firmware/magwrite/NEO Library" ~/writing/

Do not have the same library open in NEO and on the deck at once. The deck
copes with a card edited in NEO between sessions (tested); live two-way sync is
not what it was built for.

## First boot checklist

Things that could not be checked on the development host, most likely to bite
first:

1. **It starts at all.** If the login lands at a prompt with a Python
   traceback, that traceback is the bug report. `~/writing/.writerdeck/crash.log`
   and `fault.log` keep copies.
2. **Terminal size.** The status line and wrapping adapt to whatever curses
   reports; nothing assumes 66x20. Note the real size (`stty size` at the prompt).
3. **Ctrl chords.** `Ctrl+S` must save rather than freeze the screen, and
   `Ctrl+Z` must undo rather than suspend. Both depend on curses raw mode.
4. **Alt chords.** The shell expects Alt to arrive as an ESC prefix, the Linux
   console default. If `Alt+D` types a `d` or nothing, Alt is not arriving that
   way; everything is still reachable through `Esc` (or `Ctrl+O`) and a letter.
5. **Alt+Left / Alt+Right** are bound by the kernel to "previous/next console"
   and will jump to an empty login screen if hit by accident (`Alt+Left` or
   `Alt+Right` again returns). The shell uses `Alt+B` / `Alt+F` for word
   movement for this reason.
6. **Esc response.** A lone `Esc` waits about 40 ms to see whether it is an Alt
   prefix. If Alt chords are flaky, that window is `ALT_WAIT_MS` in `tui.py`.
7. **Bold / dim / reverse** on the amber console: headings are bold, hints are
   dim, the status line is reverse. If dim is invisible or bold changes the
   colour unpleasantly, the mapping is the table in `_attributes` in `tui.py`.
   **Two inks, never seen on the device.** SETUP, INK COLOUR, `IVORY + ORANGE`:
   the words should be ivory, and the frames, the menu letters, the selection
   bar and the status bar orange. It relies on colour pair 1 being console
   colour 3 (bold: 11), which the deck repaints to the scheme's second ink. If
   everything stays one colour, the pair was not made; if the frames are the
   wrong colour, look at `TRIM_COLOUR` and `ink_sequence`. Messages and
   questions on the bottom row are drawn in plain reverse now, not bold and
   reverse, because the console would otherwise put the dim tone on a lit
   bar: say if they were easier to read before.
   **Frames** are box-drawing characters; if they show as boxes or question
   marks, `"ascii_display": true` draws them with `+ - |`.
8. **USB export** (`Alt+X`). Never run against a real stick. It expects the
   stick to be `/dev/sd*` and `sudo -n mount` to work for `writer`. With no stick
   it should say `NO USB STICK FOUND`. If mounting fails it says so; the fix
   lives in `UsbStick` in `export.py`.
9. **Power off** (HOME, `P`). Runs `systemctl poweroff`, then `sudo -n poweroff`.
   Unverified.
10. **The pull-the-plug test.** Type a sentence, wait two seconds, pull power.
    On the next boot the boot text should say `LAST SESSION ... POWER LOST` and
    the sentence should be there.

Book mode, never seen on the device:

11. **The glyphs.** In a book, type `"quote" -- and...`. It should show curly
    quotes, one long dash and a one-cell ellipsis. If any shows as a box or a
    blank, the console font lacks it: set `"ascii_display": true` (and
    `"smart_typography": false` to stop typing them). Tab types two em spaces,
    drawn as two blanks.
12. **`Alt+,` and `Alt+.`** must change chapter rather than type a comma or a
    full stop. They rely on the same ESC-prefix Alt as the letter chords.
13. **Dim and bold in running text.** Asterisks and the `~ | ^ ! +` marks are
    dim; `*italic*` and `**bold**` words are bold (the console has no italic).
    If dim is unreadable on the amber screen the marks vanish; the table is in
    `tui.py`. Marked paragraphs (Alt+M) are reverse video.
14. **The header row.** The top row of the page names the chapter and the book;
    the status line names the chapter, its words, and the book's words against
    its goal. At 66 columns the chapter title is cut with a `~` when long.
15. **Speed.** Opening a book reads every chapter once to count its words.
    Unmeasured on the Pi 2: expect a pause that grows with the book. Typing in
    a long chapter is also unmeasured there.
16. **The pull-the-plug test, in a book.** As above; on the next boot the deck
    should come back up inside the same chapter with the sentence there.
