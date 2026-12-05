# MW-02 side deck: reply from case design

2026-12-02, answering `SIDE-DECK-HANDOFF.md`. Case revision a026d34ef2, branch `mw02-wp002-simplification`.
Nothing here has been printed. No change was made to `lid_audio`, `audio_door`, `door_bezel` or `door_latch`.

## Interface: confirmed

Your table is current. Insert envelope 85.4 x 137.3 x 19.8 mm (the 137.3 includes the lugs and the tab's bump; the
body is 134.4), two lugs into the hinge-end wall, sprung tab into the opposite wall. One correction: a device sits
0.3 mm behind the insert's front face, and the insert's face is 1 mm behind the door.

## Done now

| Part | What | Print |
|---|---|---|
| `sidedeck.py` | General pocket insert: device length, width, thickness, clearance, wall notches, a cavity behind the device. One dictionary entry per cartridge. | - |
| `insert_blank` | Blanking cartridge, flat face behind the door | plate 14, 93 g, 2h57m |
| `insert_magtag` | MagTag, landscape, screen to the door, open front (screen and four buttons reachable with the door open), 62 x 38 x 8 mm cavity behind the board for the LiPo | plate 15, 81 g, 2h27m |

Both use the blank, lugs and tab of the two player inserts unchanged, so the fit and tip-out checks made for those
cover them. No separate interference check was run with a MagTag in place.

`insert_magtag` is drawn from the published 80 x 53 x 9.3 mm. Measure the board (outline, tallest part front to back)
before printing; the numbers are one line in `sidedeck.py`.

MagTag and USB-C: an 80 mm board across an 86 mm bay leaves no room for a plug on a short edge. As drawn it runs on
its battery and comes out of the bay to charge. If it must stay plugged in, turn it to portrait (USB-C toward the
hinge end, lead into the plug well); say so and I will add that variant.

## Cable path

1. **Is there an opening?** Yes. Behind the bay's hinge-end wall is the plug well: 69.5 mm wide, 18 mm long, open to
   the bay over that width. From the well a 66 x 11 mm slot opens through the lid's inside face, just behind the
   door. That is how a headphone lead leaves today. An insert reaches it through a notch in its hinge end
   (`("+Y", from, to)` in `sidedeck.py`).
2. **From there to the Pi?** Nothing is designed. With the lid open a lead drops from the slot onto the rear deck,
   and the only way into a Pi USB socket is round the outside to the side or rear window, because the sockets face
   outward. Not checked: whether a lead can stay in the slot with the lid shut.
3. **Recommendation.** MagTag: battery, no lead. Deck face and keys: hold until the parts are measured. Then the
   least intrusive route is power only, 5 V and ground from the Pi's GPIO header, with data (if any) over the same
   header's serial pins and not USB. That needs a route inside the lid from the display half to the bay, which I
   have not looked for yet.

## Yes or no

| Question | Answer |
|---|---|
| Wired panel (option A, 26-way ribbon) | No. The hinge guide is a 2.4 mm slot already holding the display cable and ten wires, and it enters the other half of the lid. |
| Panel on the R4 (option B), venting | Yes as it is. The lid's back has open grille slots over the bay and `insert_r4` has a back window, so the bay is not sealed. Not measured: try an hour with the door shut and feel it. |
| `insert_keys`, door open in use | Yes, door open. MX switches with caps will not fit in 19.8 mm any other way. Waiting on HW-005's measurements. |
| `insert_deckface` | Waiting on HW-053 and HW-051 measurements and the power route. |
| Playdate, iPod, Xteink pockets | Yes, each is one entry in `sidedeck.py` once measured. An iPod's lead goes out a `+Y` notch into the plug well. |
| Master switch HW-032 | Not yet. It needs about 12 mm of hole and 35 to 40 mm behind it; the only walls with that depth behind them are the rear and right walls of the base at the power bank, and the guard would stand proud of the case. Measure it first, and decide what it switches (the bank's lead to the Pi is the obvious one). |
| reMarkable ledge on the lid's back | No. With the lid open the machine already tips backward under a 0.18 N push at the top of the lid; weight on the lid's back makes that worse. |
| Door-shut sensing (magnet and reed switch) | Not now. It needs a pocket in `lid_audio` and two more wires through the hinge. |
| Which-insert sensing | No. |

## Still needed from the owner

The measurements in your list. For this reply the MagTag's is the one that unblocks a print.
