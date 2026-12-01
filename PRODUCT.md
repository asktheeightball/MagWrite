# MagWrite Product Specification

> **Direction change, 2026-11-30.** This spec replaces the Fruit Jam + MagTag
> e-paper appliance. That prototype was physically verified through V1.7 and has
> since been taken apart. `ARCHITECTURE.md`, `PROTOCOL.md`, `HARDWARE.md`,
> `ROADMAP.md`, `PRIORITY.md`, `docs/` and the `fruitjam/`, `magtag/` and
> `host-tests/` trees describe that retired prototype and are kept as a record.
> Only the display bring-up below has been tested; nothing else is built yet.

## Vision

MagWrite is a cassette-futurism writerdeck: a desk terminal that boots straight
into a writing environment and does nothing else. It is for drafting books and
journals on a real keyboard, in front of a small phosphor-style screen, without
a phone, browser or desktop in reach.

It is a desk object first and a travel device second. How it looks and feels
matters more than how well it fits in a bag.

## Primary user

A writer or journaler who wants to:

- sit down and be writing within about half a minute of switching on;
- type on a mechanical keyboard;
- structure long work as chapters and dated journal entries;
- see progress against a word goal;
- trust that text is saved, versioned and easy to get off the device.

## Requirements

### Must have

- **Distraction-free.** Boots directly into the writing shell. No desktop, no
  browser, no notifications.
- **Never loses text.** Continuous autosave. A draft survives a power cut.
- **Formatting for books and journals.** Chapters, headings and emphasis in
  Markdown, with export to a printable manuscript and EPUB.
- **Multiple documents and a journal.** A document list, dated journal entries,
  and switching between drafts.
- **Word count and goals.** Live count, plus a session or daily target.
- **Export.** Plain files on a removable SD card, and copy-to-USB-stick on a
  key press, which stands in for a USB cable to a PC (see Constraints). Wi-Fi
  sync is deferred (decided 2026-11-30): the device is offline for now.
- **Screen under 7 inches.**
- **Retro-future terminal look.** A typed terminal in the vein of The Matrix or
  Severance, but not green: amber or pale blue-white phosphor on black, a chunky
  bitmap font, a typed-out boot sequence and a status line.

### Accepted trade-offs

- A Linux boot of about 30 seconds and a proper shutdown are acceptable.
  Instant-on and pull-the-plug power-off are no longer requirements, though
  autosave must still protect the draft if power is lost.
- Mains power over USB first. The case leaves room to add a power bank later.
- The touch layer of the screen is ignored.
- Sound (key clicks, a bell) is welcome but optional.
- As little hardware as possible, drawn from the PartPicker inventory, in a
  3D-printed case.

### Not wanted

- A general-purpose computer, desktop or app platform.
- E-paper. It is no longer required.
- A custom PCB or a hand-wired keyboard.

## Hardware

HW numbers are PartPicker IDs.

| Role | Part | Notes |
|---|---|---|
| Computer | Raspberry Pi 2 Model B V1.1 (HW-265) | Quad-core, 1 GB, four USB ports, DSI connector. No Wi-Fi. |
| Screen | Waveshare 5inch DSI LCD, 800x480, Rev2.2 (HW-266) | One ribbon carries video, touch and power. The Pi bolts to its back. |
| Keyboard | 40% mechanical, black/cream/red caps (HW-004) | USB, plugs into the Pi. HW-221 (full-size, beige/grey/red) is the alternative for a larger desk terminal. |
| Wi-Fi | USB Wi-Fi dongle | Deferred. Not in inventory; buy only when sync is wanted. |
| Power switch | Covered missile toggle, red (HW-032) | Check its LED wiring before use. |
| Sound, optional | PAM8302 amp (HW-020) and 40 mm speaker (HW-022) | Driven from the Pi's 3.5 mm jack. |
| Case | Beige PLA+ (HW-140) body, black PETG (HW-142) trim | Printed on the X1-Carbon (256 mm bed). Heat-set inserts and M3 screws from stock. |

**Why this pairing.** The 5 inch panel is the only small screen in inventory
that needs no driver work, and DSI exists only on full-size Raspberry Pi boards.
The Pi Zero and Zero W have no display connector; the Fruit Jam cannot drive DSI
and its header is not Raspberry Pi compatible. Waveshare list the Pi 2B as
supported.

**Upgrade path.** A Raspberry Pi 4 takes the same panel and ribbon and has
Wi-Fi on board. One is owned but in use. The case's port openings should suit
both boards.

**Parked.** The RasPad 3 (HW-187) is a 10.1 inch tablet built for a Pi 4, so it
is too large for this build. The Fruit Jam (HW-012) and MagTag (HW-013) are
released back to inventory.

## Software

- **Base:** Raspberry Pi OS Lite, no desktop, starting the writing shell on boot.
- **Display setup:** `dtoverlay=vc4-kms-v3d` and `dtoverlay=vc4-kms-dsi-7inch`
  in `config.txt`, per Waveshare. The Pi 2 cannot use Waveshare's pre-built
  image.
- **Shell:** a full-screen terminal front end for the document list, journal
  entries, word goals and export, with an editor behind it.
- **Text:** Markdown files, one per chapter or entry. 800x480 gives about 66
  columns by 20 rows at a 12x24 font.
- **Book export:** Pandoc to a printable manuscript and EPUB.
- **History:** local version history of every save. Sync over Wi-Fi (git or
  Syncthing) is deferred.
- **Offline setup:** with no network, software reaches the device on the SD
  card. Anything beyond the base image has to be copied onto the card from a PC.
- **Look:** amber or pale blue-white on black, a bitmap terminal font, typed
  boot text, a status line with document, word count, goal and save state.

## Case

Cassette-futurism: a chunky beige body with black trim, chamfered edges and
vent slats. The screen sits in a hooded housing behind the keyboard, which also
hides the Pi and panel stack (roughly 30 to 35 mm deep, to be measured). Real
toggles and a status light on the front. How the keyboard mounts (built in or
docked) is decided once the keyboard is chosen.

## Constraints and open questions

- **Verified on the bench, 2026-11-30:** the Pi 2 boots Raspberry Pi OS Lite
  (Trixie, 32-bit, 2026-11-30 image) and the 5 inch DSI panel shows a picture
  with the two overlay lines above. Nothing else here is verified.
- **The Pi 2's microSD latch is worn.** The card backs out of contact and the
  board shows only its red light. The case needs a clip that holds the card in.
- **Offline by choice for now.** The Pi 2 has no Wi-Fi and has not been on
  Ethernet, so no software beyond the base image is installed. Pandoc for book
  export is not in the base image and would have to be side-loaded.
- **No USB cable to a PC.** A Pi 2 cannot act as a USB device. A Pi 4 could.
- **Dimensions are unmeasured.** Waveshare do not publish the panel's board
  size as text, and the 40% keyboard's width decides whether the case prints in
  one piece on a 256 mm bed.
- **Power draw is unmeasured.** Neither vendor publishes a usable figure;
  measure it before sizing any battery.
- **The Pi 2 V1.1 is end-of-life.** Fine for a one-off, but there will be no
  spares.
- **Keyboard choice** between HW-004 and HW-221 is open.
- **Phosphor colour** (amber or blue-white) is open.

## Success criteria

1. Switch on and reach a writing cursor without touching anything else.
2. A draft survives the power being cut mid-sentence.
3. A chaptered manuscript exports to a printable file and an EPUB.
4. Documents, journal entries and a word goal are all reachable from the
   keyboard alone.
5. Writing is readable straight off the SD card and copies to a USB stick
   from the keyboard. (Wi-Fi sync is deferred.)
6. A 30-minute writing session is comfortable to read and type.
7. It looks like it belongs on the desk of a 1980s vision of the future.
