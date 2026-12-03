# MW-02 simple build (2026-12-02)

The case as a kit: printed parts, two sizes of countersunk screw, and electronics that are already in the parts
inventory (PartPicker). This page is the build guide for this revision. `ASSEMBLY.md` and `ELECTRICAL.md` were written
for the earlier design; where they mention the stabilizer bar, shutters, heat-set inserts, a perfboard, breakout boards
or a second flat cable, this page replaces them.

## What changed

| Gone | Instead |
|---|---|
| Sliding rear stabilizer (bar, two rails, two guides, 14 screws, nuts) | Four fixed feet |
| Two port shutters and their track plates (4 screws, 4 inserts) | Plain windows over the Pi's sockets |
| 18 heat-set inserts | Every screw cuts its own thread in the plastic |
| 13 loose nuts | 3 (two on the clasp, one for the microSD hatch) |
| Ten screw sizes | M3 x 10 and M3 x 16 countersunk, plus two black M3 x 16 button-head screws from the screw kit |
| Perfboard, two breakout boards, second flat cable | A printed switch tray and ten jumper wires |
| Orange PLA stripe in a PETG base | Orange PETG: the stripe now bonds to the base |

## Hardware, all from the inventory

| Qty | Part | PartPicker |
|---|---|---|
| 33 | M3 x 10 countersunk | HW-272 (6 packs: count them, 33 are needed) |
| 15 | M3 x 16 countersunk | HW-273 (20) |
| 2 | M3 x 16 button head, black | HW-164 kit (keyboard turn buttons) |
| 3 | M3 hex nut | HW-275 |
| 2 | M5 x 25 socket cap screw | HW-271 (hinge) |
| 2 | M5 flange nut | HW-274 (hinge) |
| 4 | 6 x 6 x 9 mm tact switch | HW-036 |
| 1 | 3 mm LED and a resistor of about 1 kOhm | HW-050, HW-188 |
| 1 | Rotary encoder | HW-269 (see "Not settled yet") |
| 1 | Display cable, 15-way flat, 60 cm | HW-270 |
| 10 | Jumper wires, one end a female header socket | HW-084 / HW-086, or hook-up wire HW-082 |

Tools: a 2 mm and a 4 mm hex key, a soldering iron for the switch tray.

Driving a screw into plain plastic: turn it in slowly and stop when the head is down. It only has to be snug; one
more turn strips the thread.

## Screws, by where they go

| Where | Screws |
|---|---|
| Keel under the base seam, from inside the base | 6 x M3 x 10 |
| Four feet, from below | 4 x M3 x 10 |
| Rear rail onto the rear wall, from above | 4 x M3 x 16 |
| Two hinge click fingers (pawls) on the rear rail | 2 x M3 x 10 |
| Cable guide cover on the rear rail | 2 x M3 x 10 |
| Keyboard turn buttons | 2 x M3 x 16 button head |
| microSD hatch | 1 x M3 x 10 and a nut |
| Name plate | 1 x M3 x 16 (left), 1 x M3 x 10 (right) |
| Lid halves together | 2 x M3 x 16 |
| Spine and barrels to the lid | 4 x M3 x 16 (display side, deep holes), 3 x M3 x 10 (audio side) |
| Hinge ears, through the lid's sides | 4 x M3 x 16 |
| Clasp on the lid's front | 2 x M3 x 10 and 2 nuts |
| Hinge pivots | 2 x M5 x 25 and 2 flange nuts |
| Dial carrier, switch tray | 2 + 2 x M3 x 10 |
| Fascia (screen bezel and control strip) | 6 x M3 x 10 |
| Audio door bezel | 2 x M3 x 10 |

## Order of assembly

1. **Base.** Lay `base_keel` pegs up, set the two base halves on it, and drive six M3 x 10 down through the floor into
   the keel. Turn it over: four feet, one M3 x 10 each (the two with the off-centre hole go at the rear, hole toward
   the rear edge).
2. **Keyboard turn buttons.** One orange button over each boss, one black M3 x 16 button-head screw each, tight. The
   button must still turn.
3. **Pi.** Slide a nut into the hatch boss. Pi onto its four posts, `io_rear` and `io_side` panels into their slots,
   bank lead through the partition.
4. **Decks.** Display cable and the ten wires up through the opening in `deck_pi`; decks tip in, front tongues first.
5. **Rear rail.** `base_rail` down onto the rear wall, four M3 x 16 from above. Pawls into their pockets, one
   M3 x 10 each.
6. **Lid shell.** Slide the lid halves together (2 x M3 x 16 under the door stile). Spine and barrels against the
   lid's rear (4 x M3 x 16 down the deep holes from the screen cavity, 3 x M3 x 10 from the plug well). Hinge ears
   into their pockets (2 x M3 x 16 each, from the lid's sides). Clasp on the front (2 x M3 x 10 through its thick bar, nuts inside the lid's front wall).
7. **Cable and wires through the hinge.** Lay the display cable in the guide on the rear rail with the wires side by
   side on top of it, close the cover (2 x M3 x 10). A flange nut into each tower, hex end first. Lid on, an
   M5 x 25 through each side; tighten until the lid moves with a light drag. Feed cable and wires through the window
   into the lid, and tape them to the lid's back wall just inside the screen cavity, with the lid fully open.
8. **Controls.** Wire the switch tray first (below). Encoder into `dial_carrier`, carrier onto its two posts
   (2 x M3 x 10). Tray onto its two posts (2 x M3 x 10). `key_strip` and the orange key lie in the fascia.
9. **Screen and fascia.** Plug the display cable into the screen, stand the screen on its posts, fascia over it
   (6 x M3 x 10), dial onto the encoder shaft.
10. **Name plate.** Fold the spare length of the display cable flat on the deck, plug it into the Pi, push the ten
    wires onto the header, name plate on (M3 x 16 on the left, M3 x 10 on the right).
11. **Audio side.** Door, latch and hinge pin as before; door bezel with 2 x M3 x 10; insert clicks in.
12. **Finish.** microSD and hatch (M3 x 10 into its nut), power bank cartridge, keyboard.

## Switch tray wiring

The tray is a flat plate with a tube on it. Push each switch's four legs through a pair of slots from the front and
bend them over behind. Push the LED into the tube from the front, legs out the back.

Behind the tray, link one leg of every switch and the LED's short leg together with a bare wire: that is ground.
Solder the resistor to the LED's long leg. Then one wire from each point to the Pi:

| Wire | From | Pi header pin |
|---|---|---|
| 1 | ground link (also to the encoder's GND) | 9 (GND) |
| 2 | encoder + | 1 (3.3 V) |
| 3 | encoder A (CLK) | 11 (GPIO17) |
| 4 | encoder B (DT) | 13 (GPIO27) |
| 5 | encoder push (SW) | 15 (GPIO22) |
| 6 | key 1 | 29 (GPIO5) |
| 7 | key 2 | 31 (GPIO6) |
| 8 | key 3 | 33 (GPIO13) |
| 9 | orange key | 5 (GPIO3) |
| 10 | LED, through its resistor | 37 (GPIO26) |

The LED pin is a suggestion; any free GPIO does. Each wire has to be about 320 mm long from the tray to the Pi
(`docs/tables/CABLE.md` has the figure for this revision), so short jumper wires need joining.

## Standing on a desk

There is no pull-out bar any more. With the lid on its stop the machine tips backward under a light push at the top of
the lid (`docs/tables/STABILITY.md`). Use a click-stop short of fully open, and hold the base when the keyboard is out.

## Option: the Kano keyboard

The Kano wireless keyboard with trackpad (PartPicker HW-003, 250 x 87 x 17.3 mm) is smaller and much thinner than the
TH40. `kano_tray` (plate 13, "OPTION Kano keyboard tray") is a riser that makes it fit: two identical halves, 168 g and
about 4 hours for the pair. Nothing in the case changes.

1. Lay the two halves side by side in the keyboard pocket, open ends together in the middle, and turn both turn buttons
   over their rims.
2. Lay the Kano in the recess. Nothing clamps it: the recess is 8 mm deep and the closed lid is 2.7 mm above it.
3. Plug the Kano's USB dongle into the Pi.

To dock the TH40 again, lift the halves out. The Kano's size is from its manual, not measured, and the base is about
180 g lighter with the Kano and tray than with the TH40, so it tips a little more easily.

## Not settled yet

- **Encoder.** The mount is drawn for a bare EC11 with a threaded bushing and a 15 mm D-shaft. The module bought
  (DFRobot SEN0235, HW-269) has not been measured: its board size, whether its bushing is threaded, and its shaft
  decide whether `dial_carrier` and `knob` fit. Measure it before printing those two parts.
- **M3 x 10 count.** 33 are needed; the six packs have not been counted.
- **Wire length.** The jumper wires in the inventory have not been measured against the 320 mm run.
- **Hinge nuts** do not lock. Check them after the first week of use.
- **Port windows.** The side window bridges 55 mm with no support (the rear one has a post in the middle). Expect some sag on its upper edge.
- Nothing here has been printed or assembled yet.
