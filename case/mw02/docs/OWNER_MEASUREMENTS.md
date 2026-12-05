# MW-02 owner measurement sheet

## Checklist and answers so far

One numbered list of every question, so answers can be given as "7: 34.6". The lettered tables further down say exactly
where to measure, with diagrams. Updated 2026-12-01.

| # | Item | Question | Answer so far |
|---|---|---|---|
| 1 | K | TH40 strap loop: how far it sticks out | 5 mm |
| 2 | K | TH40 strap loop: where on the left edge | starts about 11 mm from the rear-left (Escape key) corner, runs about 30 mm, low on the side |
| 3 | I | TH40 width at the widest point, without the loop, by caliper | about 260 (owner; no caliper figure). Model will use 260.0 |
| 4 | I | TH40 depth, front edge to rear edge, by caliper | about 100 to 101 (owner; no caliper figure). Model will use 101.0, the loose side |
| 5 | H | TH40: desk to the top of the tallest keycap, feet folded | 41 mm (owner, 2026-12-01, corrected from 38; published 35). Closed height grows by 6 mm |
| 6 | G | TH40: desk to the top of the case edge, left side and right side | 31 mm, both sides (owner; was assumed 20) |
| 7 | I | TH40 corner radius, roughly | not known; pocket corners stay square, which clears any radius |
| 8 | J | TH40 USB-C socket: distance from the rear-left corner to its centre, and its height above the desk | USB-C and mode switch share a zone about 40 wide by 12 high, starting about 31 mm from the rear-left corner, centred about 14 mm below the top of the case edge, so about 17 mm above the desk (owner). The Pi bay is directly behind that part of the pocket wall, so no cable can be plugged in while the keyboard is docked: charge it out of the case |
| 9 | J | TH40 mode switch: same two numbers | see 8 |
| 10 | L | TH40 mass | open (published 500 g) |
| 11 | A | Pi 2B board thickness | owner: use the published figure. None is published; 1.4 kept (affects only the two small I/O panels) |
| 12 | B | Pi 2B: tallest thing under the board, solder joints included | 19.12 mm from the lowest solder tip to the top of the USB ports, bare board (owner, caliper, 2026-12-01). The USB stack is 16.0 above the board (official drawing) and the board is 1.4 to 1.6 thick, so about 1.5 to 1.7 mm hangs below the board. The 5 mm printed standoffs clear that with over 3 mm to spare |
| 13 | D | Pi DISPLAY socket: which way the contacts face (look) | toward the USB end (owner, by looking); matches the documentation |
| 14 | D | LCD DSI socket: which way the contacts face (look) | away from the board (owner, by looking) |
| 15 | E | LCD corner pillars: hollow and threaded? bore diameter and depth | yes, hollow and threaded; the panel also carries standoffs on the Pi mounting pattern (owner). Bore size not measured |
| 16 | C | LCD panel mass | owner: use the published figure. None is published; 150 g estimate kept |
| 17 | F | Display cable you will use: length, thickness, stiffener length at each end | owner has a 150 mm cable, too short and poor. A 300 mm cable must be bought (route is 281 mm) |
| 18 | - | Which player goes in first: HiBy R4 or Echo Mini | both, swapping: both inserts are needed |
| 19 | M | R4, right edge: power, previous, play, next, each from the nearest corner | right edge: 4 buttons (owner). Now taken from a clip-on reference case: one slot 17 to 71 mm below the top of the handle. Check on the reprint |
| 20 | M | R4, left edge: microSD slot, volume up, volume down, each from the nearest corner | left edge: 2 buttons (owner). From the reference case: openings 5 to 15 and 37 to 63 mm below the top of the handle, made one slot. Check on the reprint |
| 21 | M | R4, top edge: the lever, from the nearest corner | power is at the top left (owner). The reference case's top opening is on the lower shelf right of the handle, 48 to 62 mm from the left edge; the insert opens both. Say which is right |
| 22 | M | R4, bottom edge: 4.4 mm, 3.5 mm and USB-C sockets, each from the nearest corner | bottom: two headphone jacks and USB-C (owner). From the reference case: jacks 3 to 30 mm and USB-C 36 to 51 mm from the left edge; one notch covers both |
| 23 | N | Your headphone plug: body length, diameter, straight or right-angle | owner: use typical sizes; right-angle plugs still assumed |
| 24 | N | Your USB-C plug for the player: body length, width, straight or right-angle | see 23 |
| 25 | O | Echo Mini: check the scaled positions in the table below (only if you will use it) | owner, with the first printed insert: width and length fit; buttons are on the top edge, headphones on the right; the button cut-out was too shallow (now down to the pocket floor, over all five buttons). Button positions from a reference case: 8-16.5, 20.5-37, 40-48, 52-60, 64-72 mm from one end |
| 26 | P | Power bank: which one; length, width, thickness, mass | to be decided |
| 27 | P | Power bank: where the output port sits on its end face, and its type | to be decided |
| 28 | Q | Plugs you will really use, each as width x thickness x length: USB-A, Ethernet with boot, HDMI, micro-USB power, 3.5 mm A/V | only USB-A, Ethernet and micro-USB power will be used (owner). Sizes not measured; typical sizes kept. HDMI and A/V unused |
| 29 | Q | Keyboard receiver (and any Wi-Fi dongle): how far it stands out of the USB socket | open (assumed 6.5) |

Questions 3 to 6, 8, 9, 12, 15, 17 and 23, 24 hold up the four big shells. The rest only move small reprintable parts
or the weight figures.

Measure the items below on your own hardware; each letter is marked in red on the diagram above its table, at the place the measurement is taken.
You need a caliper, a kitchen scale and a phone camera (photograph anything that is hard to describe).
Write each number in the "Measured" column, then either tell Claude or edit the row in `registry.py` / `reg_eng.py` and change its class from `EST` to `MEAS`.

All sizes are in mm and masses in g. Nothing on this sheet has been measured on real hardware yet: every "Assumed now" value comes from a drawing, a web page or an estimate.
"Print before measuring?" says whether the printed part that depends on the number may be printed first and corrected later.
Print properties (friction, stiffness, density) are not on this sheet; they come from the test coupons in `TESTS.md`.

## Already settled, do not measure

These were read from the makers' own CAD files and drawings (details in `research/HARDWARE_RESOLVED_RAW.md`). Confirm them at first fit only.

- Pi A/V jack stands 2.50 past the board edge (`pi_jack_over`). Raspberry Pi B+ DXF.
- Pi HDMI shell stands 1.50 past the board edge (`pi_hdmi_over`, was 1.2). Raspberry Pi B+ DXF.
- Pi microSD: a seated card ends 2.33 past the board edge, centreline 28.0 from the power-side edge (`pi_sd_over`, `pi_sd_y`). Raspberry Pi B+ DXF.
- Pi USB and Ethernet shells stand 2.00 past the board edge; micro-USB body 0.60, its flange 1.22. Raspberry Pi B+ DXF.
- Pi tallest part above the board: the USB sockets, 16.0. Raspberry Pi B+ drawing.
- Pi DISPLAY socket position: 1.50 to 5.45 from the microSD-end edge, centred 28.0 across the board. Raspberry Pi B+ DXF.
- LCD board 121.00 x 76.00 x 1.60; glass front to board rear 9.00 (`lcd_stack`). Waveshare STEP model and PDF.
- LCD pillars: 4.00 tall, 5.5 outside diameter, part name `SMTSO-M2_5-4ET`; the corner four are 113 x 68 apart (`lcd_pillar`). Waveshare STEP model and PDF.
- LCD tallest part behind the board: the DSI socket, 5.68 (`lcd_rear_clr`, was 5). Waveshare STEP model.
- LCD DSI socket centre: 106.6 from the left edge and 38.0 from the top edge in the back view (`lcd_dsi_from_left`, `lcd_dsi_from_top`). Waveshare STEP model.
- Echo Mini: which control and socket is on which edge. FiiO Quick Start Guide. (Positions along the edges are item O.)

## Raspberry Pi 2B

![Raspberry Pi 2B: where to measure A and B, and where to look for D](measure/pi2b.svg)

| # | Measure | Where exactly | Assumed now | Accuracy needed | Printed part that depends on it | Print before measuring? | Measured |
|---|---|---|---|---|---|---|---|
| A | PCB thickness | A: caliper jaws on a bare stretch of the board edge, clear of any connector | `pi_pcb_t` 1.4 (1.4 and 1.6 are both quoted) | 0.05 | both I/O panels (`io_rear`, `io_side`) | Yes. The panels are a 15 minute reprint | |
| B | Tallest thing under the board, solder joints included | B: from the board's underside to the tip of the tallest joint or part. Check the whole underside, not only the USB end | under 4.5 (the standoffs are 5.0; one unofficial guide says 2.5 to 3.0) | 0.2 | standoffs in the base halves (`base_l`, `base_r`) | No | |

## Waveshare 5inch DSI LCD

![Waveshare LCD seen from behind: C weigh, D look at the DSI socket, E corner pillar bore](measure/lcd.svg)

| # | Measure | Where exactly | Assumed now | Accuracy needed | Printed part that depends on it | Print before measuring? | Measured |
|---|---|---|---|---|---|---|---|
| C | Panel mass | C: the bare panel on the kitchen scale, no cable, no screws | `lcd_mass` 150 g (208 g on the product page is the shipping weight) | 1 g | nothing printed; only the stability figures | Yes | |
| D | Which side of the ribbon its metal contacts face, at the LCD socket and at the Pi socket | D on this diagram and D on the Pi diagram: look into each socket, or at the supplied ribbon while it is fitted. Photograph both ends | LCD: towards the board centre (inferred from a photo). Pi: towards the USB / Ethernet end (official documentation) | by looking | nothing printed. It decides whether to buy a same-side or an opposite-side cable | Yes | |
| E | Corner pillar bore | E: confirm the four corner pillars are hollow and threaded M2.5. Measure the bore with the caliper's inside jaws, or try a 2 mm drill shank in it. Note how deep it goes | bore takes a 1.9 peg, 2.0 long | 0.1 | `lid_display` (its posts carry the 1.9 pegs) | No | |

## Display cable

![Display ribbon: stiffened length at each end and the two thicknesses](measure/cable.svg)

| # | Measure | Where exactly | Assumed now | Accuracy needed | Printed part that depends on it | Print before measuring? | Measured |
|---|---|---|---|---|---|---|---|
| F | Thickness, and stiffened length at each end, of the ribbon you will fit | F: thickness of the plain ribbon and at a stiffened end; length from the cable end to the end of the stiff tape, both ends | `ffc_t` 0.3; `ffc_stiff` 15 (10 of tape plus 5 of bare contacts) | 0.02 thickness, 0.5 length | `base_rail` guide slot (1.6 wide for two cables) and its cover | No | |

## Epomaker TH40

![Epomaker TH40 from above and from the front: G, H, I, J, K, L](measure/th40.svg)

| # | Measure | Where exactly | Assumed now | Accuracy needed | Printed part that depends on it | Print before measuring? | Measured |
|---|---|---|---|---|---|---|---|
| G | Desk to the top of the case border, feet folded | G: at the left end and at the right end; two numbers | `kb_case_h` 20 | 0.2 | the two turn buttons `kb_latch_l`, `kb_latch_r` | Yes. They are a 30 minute reprint | |
| H | Desk to the top of the tallest keycap, feet folded | H: lay a ruler across the keys and measure up to it | `kb_h` 35.0; up to 36.0 fits | 0.2 | closed gap between lid and base | No | |
| I | Case length and width at the border, and corner radius | I: length along the front edge, width across one end, and the radius of one corner | 258 x 97 (`kb_w`, `kb_d`); radius unknown | 0.2 | keyboard pocket in the base halves | No | About 260 wide (not counting the strap loop) and about 100 to 101 deep (owner, 2026-12-01, approximate; published 258 x 97). The model still uses 258 x 97 until caliper figures are in. The extra depth makes the case about 4 mm deeper |
| J | USB-C socket and mode switch | J: centre of each from the left end of the rear edge, and the height of each above the desk | unknown. Placeholder notch runs 12 to 52 from the left; a review puts both at the left end, low on the wall | 0.5 | `base_l` | No | |
| K | The moulded strap loop on the left edge | K: distance from the front edge to the loop, the loop's width along the edge, and how far it sticks out. Photograph it | unknown. The loop is NOT removable and no relief is modelled yet | 0.5 | pocket wall of `base_l` | No. This one blocks `base_l` | Sticks out 5 mm; starts about 11 mm from the top-left (rear-left) corner and runs about 30 mm along the left edge (owner, 2026-12-01, approximate). Planned relief: a slot in the left pocket wall open to the top, so the loop's height is not needed |
| L | Mass | L: the keyboard on the kitchen scale | 500 g (`kb_mass`); one reviewer measured 445 | 1 g | nothing printed | Yes | |

## HiBy R4

![HiBy R4 front view with its controls, and the plugs used with it: M and N](measure/r4.svg)

| # | Measure | Where exactly | Assumed now | Accuracy needed | Printed part that depends on it | Print before measuring? | Measured |
|---|---|---|---|---|---|---|---|
| M | Position along its edge of every control and socket | M: start and end of each, from the nearest corner. Right edge: power, previous, play, next. Left edge: microSD slot, volume up, volume down. Top: the lever. Bottom: 4.4 mm, 3.5 mm, USB-C | edges known from the manual, positions not; the insert's notches are generous placeholders | 0.5 | `insert_r4` only | Yes. The insert is a reprint | |
| N | Your headphone plug and your USB-C plug | N: body length (how far it stands out of the player) and body diameter or width. Say whether each is straight or right-angle | plug well 18 deep; right-angle plugs assumed | 0.5 | plug well in `lid_audio` | No | |

## Snowsky Echo Mini

![Snowsky Echo Mini with the scaled positions to check: O](measure/echo.svg)

| # | Measure | Where exactly | Assumed now | Accuracy needed | Printed part that depends on it | Print before measuring? | Measured |
|---|---|---|---|---|---|---|---|
| O | Check every position along the edges | O, top edge from the left corner | power 8 to 16; volume rocker 20 to 37; play 40.5 to 48.5; menu 52 to 60; return 64 to 72 | 0.5 | `insert_echo` only | Yes. The insert is a reprint | |
| O | (continued) | O, left edge down from the top corner | microSD slot 11.5 to 24.5; USB-C 26 to 35.5 (centre 30.5); lanyard hole 50.5 | 0.5 | `insert_echo` only | Yes | |
| O | (continued) | O, right edge down from the top corner | reset hole 10.5; 3.5 mm centre 18; 4.4 mm centre 29 | 0.5 | `insert_echo` only | Yes | |

The assumed positions were scaled from FiiO's line drawing and are good to about 2 mm, on a body of 80 x 54.5 x 14.5.

## Power bank

![Power bank from above and its port end: P](measure/bank.svg)

| # | Measure | Where exactly | Assumed now | Accuracy needed | Printed part that depends on it | Print before measuring? | Measured |
|---|---|---|---|---|---|---|---|
| P | Choose the bank first. Then its length, width, thickness and mass, and where the output port sits on its end face | P: port position is from one edge of the end face to the port's centre | placeholder 122 x 59 x 10.6, 150 g (`bank_l`, `bank_w`, `bank_t`, `bank_mass`). The tray takes up to 140 x 60.5 x 21.4 with the cable beside it | 0.5, and 1 g | tray ribs of `bank_carrier` only | Yes for everything except the tray | |

No maker publishes the current at which a bank switches itself off, so bench-test the bank you buy with the Pi before relying on it.

## Your cables

![A plug seated in its socket, end on, and a receiver in a USB socket: Q](measure/plugs.svg)

| # | Measure | Where exactly | Assumed now | Accuracy needed | Printed part that depends on it | Print before measuring? | Measured |
|---|---|---|---|---|---|---|---|
| Q | Overmould width, thickness and length of each plug you will actually use; how far the keyboard receiver and any Wi-Fi dongle stand out of a USB socket | Q: length is from the socket face to the end of the stiff part of the plug | allowances below | 0.5 | `io_rear`, `io_side` and the track plates: all small reprints | Yes | |

| Plug (Q) | Allowed now: width x thickness x length | Limit that still fits | Measured |
|---|---|---|---|
| USB-A | 16 x 7.6 x 32 (`plug_usb_*`) | 17.5 wide, 7.8 thick each (two are stacked) | |
| RJ45 with boot | 14 x 13 x 40 (`plug_rj45_*`) | 17 wide, 16.5 high | |
| HDMI | 21 x 11 x 42 (`plug_hdmi_*`) | 22 wide, 14 thick | |
| micro-USB | 11 x 7.5 x 28 (`plug_musb_*`) | 12 wide, 9 thick | |
| 3.5 mm A/V | 9 diameter x 30 (`plug_jack_*`) | 12 diameter | |
| Keyboard receiver, Wi-Fi dongle | 6.5 out of the socket, 14 x 5 | 7.0 out; the shutter recess is 7.6 (`garage_side`) | |

## What can be printed before any of this

- Everything except `base_l`, `base_r`, `lid_display` and `lid_audio` may be printed now.
- That includes both I/O panels, the track plates, the turn buttons, both audio inserts and the bank tray. Each is a small reprint if A, G, M, O, P or Q comes out different.
- The four large shells wait for B, E, F, H, I, J, K and N. K blocks `base_l` outright, because the strap loop has no relief in the model yet.
- C, D and L change nothing printed. D decides which display cable to buy; C and L only refine the stability figures.
- Nothing has been measured on real hardware yet. Until a row says `MEAS`, treat every dependent fit as unproven.
