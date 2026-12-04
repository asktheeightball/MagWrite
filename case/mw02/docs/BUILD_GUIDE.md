# MW-02 build guide

One page, start to finish: print the parts, screw the case together, wire the controls. This replaces `SIMPLE_BUILD.md`
and, for the current design, `ASSEMBLY.md`, `ELECTRICAL.md` and `PRINTING.md`.

![The finished machine, lid open](build/finished_open.png)

The picture above and every step picture below are drawn from the CAD model. The Pi, the screen and the keyboard appear
as plain blocks.

**Status, 2026-12-03.** The two base halves have been printed and the TH40 keyboard fits its pocket. Nothing else has been
printed, and nobody has assembled the machine from these steps yet. Expect to correct them the first time through.

## 1. What you need

### Printed parts

40 parts on 9 plates, 1147 g of filament and about 35 hours 40 minutes of printing. All of it is in one file,
`manufacturing/MW02_all_plates.3mf`.

| Filament | AMS slot | Amount |
|---|---|---|
| Ivory PETG (sliced for Bambu PETG Basic) | 1 | 1089 g |
| Orange PETG (sliced for Generic PETG) | 2 | 18 g |
| Translucent amber PLA | 3 | 40 g |
| Black PETG | 4 | only for the two logo options |

### Hardware, all from the parts inventory (PartPicker)

| Qty | Part | PartPicker |
|---|---|---|
| 33 | M3 x 10 countersunk | HW-272 (6 packs: count them, 33 are needed) |
| 15 | M3 x 16 countersunk | HW-273 (20) |
| 2 | M3 x 16 button head, black | HW-164 kit (keyboard turn buttons) |
| 3 | M3 hex nut | HW-275 |
| 6 | M3 brass heat-set insert, 6 mm long, 4.2 mm across | HW-162 kit: the shortest of its three M3 lengths (6, 8, 10) |
| 2 | M5 x 25 socket cap screw | HW-271 (hinge) |
| 2 | M5 flange nut | HW-274 (hinge) |
| 4 | 6 x 6 x 9 mm tact switch | HW-036 |
| 1 | 3 mm LED and a resistor of about 1 kOhm | HW-050, HW-188 |
| 1 | Rotary encoder | HW-269 (see "Not settled yet") |
| 1 | Display cable, 15-way flat, 60 cm | HW-270 |
| 10 | Jumper wires, one end a female header socket | HW-084 / HW-086, or hook-up wire HW-082 |
| 1 | 1.75 mm filament, a piece as long as the door is tall | the audio door's hinge pin |

### The electronics the case is built around

Raspberry Pi 2B, Waveshare 5 inch DSI screen, Epomaker TH40 keyboard, power bank, and a music player (HiBy R4 or Snowsky
Echo Mini) or another cartridge for the bay in the lid.

### Tools

A 2 mm and a 4 mm hex key, a soldering iron (for the switch tray, and with the M3 insert tip from the HW-162 kit for the six inserts), side cutters, a knife for supports.

## 2. Print

![The plates, as first arranged; the table below is current](build/plates.png)

| Plate | Parts | Filament | Time |
|---|---|---|---|
| 1 | base build: `base_keel`, `base_rail`, `bank_carrier`, `deck_pi`, `io_rear`, `io_side`, `sd_hatch`, `ffc_cover`, `hinge_pawl_l`, `hinge_pawl_r`, `foot_l`, `foot_r`, `foot_rl`, `foot_rr` | 126 g | 4h04m |
| 2 | `base_l` (ivory with the orange stripe) | 181 g | 5h58m |
| 3 | `base_r` (ivory with the orange stripe) | 165 g | 5h09m |
| 4 | `lid_display`, `hinge_barrel_r`, `hinge_barrel_l`, `switch_tray` | 258 g | 8h10m |
| 5 | `lid_audio`, `insert_echo`, `front_latch`, `hinge_ear_l`, `hinge_ear_r` | 220 g | 7h54m |
| 6 | `insert_r4`, `lid_spine`, `name_plate`, `key_strip`, `knob` | 84 g | 2h44m |
| 7 | `lcd_bezel` | 35 g | 1h15m |
| 8 | `door_bezel`, `deck_bank`, `dial_carrier` | 33 g | 1h10m |
| 9 | orange: `door_latch`, `button4`, `kb_latch_r`, `kb_latch_l`, `bank_pull` | 5 g | 21m |
| 10 | translucent amber: `audio_door` | 40 g | 1h04m |

Plates 1, 2, 3, 8 and 9 are everything for the base (assembly steps 1 to 5). Plates 11 to 19 are options (section 7). `manufacturing/PLATES.md` is the full, generated list.

How to print:

1. Open `MW02_all_plates.3mf` in Bambu Studio. It is already sliced, one plate per print job, each plate named. Open it
   again whenever this guide or the plate list says it was rebuilt: plate numbers have moved before.
2. Load the AMS as in the table in section 1. With another make of filament, pick its profile and slice again.
3. Print one plate at a time. Look at the layer preview of each plate first.

What to know:

- **Tree supports only.** The file is sliced with tree supports that stand on the plate. Normal supports fused to the
  PETG on the first print; do not switch back to them.
- **The base halves change colour twice.** Plates 2 and 3 go to orange at layer 31 and back to ivory at layer 41 (the
  stripe, 6 to 8 mm up), with a small prime tower. Both slots must be loaded. There is no other filament change in the
  file, so a purge anywhere else is the printer's own doing (a spool running out, a recovery).
- **A `base_r` printed before the evening of 2026-12-02 has a fault.** It has a 2 mm slot under its rear wall, from an
  export mistake that is now fixed. Print it again from the current file.
- **Slicer warnings.** Bambu Studio reports overhangs it could not support on `lid_display` (7 places) and `lid_audio`
  (3 places). Nobody has checked yet whether they bridge cleanly.
- **Thin parts.** Take care removing supports from the pawls, the door latch arms and the tabs of the inserts.

## 3. Before you start

- Remove all supports. An M3 screw must drop freely through every plain hole it passes through.
- Every screw but the fascia's six cuts its own thread in the plastic. Turn it in slowly and stop when the head is down.
  It only has to be snug; one more turn strips the thread.
- The six fascia screws run into brass heat-set inserts, because the fascia is the one cover that comes off again for
  service. They are set in step 6.
- Three screws use nuts: two on the clasp, one for the microSD hatch. The two M5 hinge screws use flange nuts.

### Screws, by where they go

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
| Fascia (screen bezel and control strip) | 6 x M3 x 10, into the six heat-set inserts |
| Audio door bezel | 2 x M3 x 10 |

## 4. Assembly

In every step picture the orange parts are the ones added in that step.

### Step 1: base

Lay `base_keel` on the bench, pegs up. Set the two base halves on it and drive six M3 x 10 down through the floor into the
keel. Turn the base over and fit the four feet, one M3 x 10 each. The two feet with the off-centre hole go at the rear,
hole toward the rear edge.

![Step 1](build/step01_base.png)

### Step 2: keyboard turn buttons

One orange button over each boss, one black M3 x 16 button-head screw each. Tighten until the button still turns but does
not flop.

![Step 2](build/step02_turn_buttons.png)

### Step 3: Pi and port panels

Slide a nut into the hatch boss in the floor first. Set the Pi onto its four posts. Drop the `io_rear` and `io_side` panels
into their slots, and pass the power bank's lead through the partition.

![Step 3](build/step03_pi.png)

### Step 4: decks

Bring the display cable and the ten wires up through the opening in `deck_pi`. Tip both decks in, front tongues first.

![Step 4](build/step04_decks.png)

### Step 5: rear rail

Lower `base_rail` onto the rear wall and drive four M3 x 16 from above. Put the two pawls in their pockets, one M3 x 10
each.

![Step 5](build/step05_rear_rail.png)

### Step 6: lid shell

Set the six inserts in `lid_display` first, while it is a loose part and easy to hold. Stand each insert in its 4.0 mm
hole (narrow end down, if yours has one) and press it in with the hot insert tip (about 245 degC for PETG) until it is nearly flush. Finish
by pressing it flush with something flat and cold, and let it cool before touching it. Keep it square to the ledge: a
tilted insert makes the screw bind.

![Step 6, the inserts](build/step06a_inserts.png)

Then work with the lid lying on its back, inside up.

1. Slide the two lid halves together: 2 x M3 x 16 under the door stile.
2. Spine and barrels against the lid's rear: 4 x M3 x 16 down the deep holes from the screen cavity, 3 x M3 x 10 from the
   plug well.
3. Hinge ears into their pockets: 2 x M3 x 16 each, through the lid's sides.
4. Clasp on the front: 2 x M3 x 10 through its thick bar, nuts inside the lid's front wall.

![Step 6](build/step06_lid_shell.png)

### Step 7: cable, wires and hinge

1. Lay the display cable in the guide on the rear rail with the ten wires side by side on top of it. Close `ffc_cover`
   over them: 2 x M3 x 10.
2. Push a flange nut into each hinge tower, hex end first.
3. Set the lid on and put an M5 x 25 through each side. Tighten until the lid moves with a light drag.
4. Feed the cable and wires through the window into the lid. With the lid fully open, tape them to the lid's back wall
   just inside the screen cavity.

![Step 7a](build/step07a_cable_guide.png)

![Step 7b](build/step07b_hinge.png)

### Step 8: controls

Wire the switch tray first (section 5). Fit the encoder into `dial_carrier` and screw the carrier to its two posts
(2 x M3 x 10). Screw the tray to its two posts (2 x M3 x 10). `key_strip` and the orange key `button4` lie loose in the
fascia, which goes on next.

![Step 8](build/step08_controls.png)

### Step 9: screen and fascia

Plug the display cable into the screen and stand the screen on its posts. Lay the fascia (`lcd_bezel`) over it with the key
strip and orange key in place: 6 x M3 x 10 into the inserts. Push the knob onto the encoder shaft.

![Step 9](build/step09_fascia.png)

### Step 10: name plate

Fold the spare length of the display cable flat on the deck and plug it into the Pi. Push the ten wires onto the header
(section 5). Fit the name plate: M3 x 16 on the left, M3 x 10 on the right.

![Step 10](build/step10_name_plate.png)

### Step 11: audio side

Hang the door on its hinge pin (a length of 1.75 mm filament pushed in from the lid's front edge), fit the latch, and screw
on the door bezel with 2 x M3 x 10. Click the insert for your player, or another cartridge, into the bay: lugs first into
the wall nearest the main hinge, then press the tab end down.

![Step 11](build/step11_audio.png)

### Step 12: finish

Put in the microSD card and close its hatch underneath (M3 x 10 into the nut from step 3). Slide the power bank cartridge
in from the right. Lower the keyboard into its pocket and turn both buttons over it.

![Step 12](build/step12_finish.png)

## 5. Wiring the controls

The switch tray is a flat plate with a tube on it. Push each switch's four legs through a pair of slots from the front and
bend them over behind. Push the LED into the tube from the front, legs out the back.

Behind the tray, link one leg of every switch and the LED's short leg together with a bare wire: that is ground. Solder the
resistor to the LED's long leg. Then run one wire from each point to the Pi:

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

![Where the ten wires go on the Pi header](build/wiring.png)

The LED pin is a suggestion; any free GPIO does. Each wire has to be about 320 mm long from the tray to the Pi
(`tables/CABLE.md`), so short jumper wires need joining.

## 6. Standing on a desk

There is no pull-out bar. With the lid on its stop the machine tips backward under a light push at the top of the lid
(`tables/STABILITY.md`). Use a click-stop short of fully open, and hold the base when the keyboard is out.

## 7. Options

Each option is its own plate in the master file. Plates 10 to 12 are printed instead of a plain part; leave that plain part
out of its plate (right-click it in Bambu Studio, untick Printable, slice the plate again). Plates 13 to 18 are extras.

| Plate | Option | Filament | Time |
|---|---|---|---|
| 10 | Logo lid, replaces `lid_display` (ivory, orange, black by AMS) | 239 g | 7h31m |
| 11 | Logo name plate, replaces `name_plate`. Do not print yet: its volume differs from the plain plate by 4 % and that is unexplained | 22 g | 50m |
| 12 | Acrylic door frame, replaces `audio_door`; takes the laser-cut pane `laser/door_pane.svg` | 12 g | 30m |
| 13 | Kano keyboard tray, both halves | 168 g | 3h52m |
| 14 | Blank cartridge, for an empty bay | 93 g | 2h57m |
| 15 | MagTag cartridge | 81 g | 2h27m |
| 16 | Playdate cartridge | 77 g | 2h21m |
| 17 | Xteink cartridge | 81 g | 2h28m |
| 18 | MacroPad cartridge | 67 g | 1h47m |

### The Kano keyboard

The Kano wireless keyboard with trackpad (PartPicker HW-003, 250 x 87 x 17.3 mm) is smaller and much thinner than the
TH40. `kano_tray` is a riser that makes it fit: two identical halves. Nothing in the case changes.

1. Lay the two halves side by side in the keyboard pocket, open ends together in the middle, and turn both turn buttons
   over their rims.
2. Lay the Kano in the recess. Nothing clamps it: the recess is 8 mm deep and the closed lid is 2.7 mm above it.
3. Plug the Kano's USB dongle into the Pi.

To dock the TH40 again, lift the halves out. The Kano's size is from its manual, not measured, and the base is about 180 g
lighter with the Kano and tray than with the TH40, so it tips a little more easily.

### Side-deck cartridges

The bay in the lid takes any cartridge in place of a player's insert. They all share one outline, two lugs and a sprung
tab, so they swap by hand: tab end up and out, lugs first going in.

![Cartridges in the bay](build/cartridges_in_bay.png)

| Cartridge | Device | Sizes from | Notes |
|---|---|---|---|
| `insert_blank` | none | - | Flat plate for an empty bay |
| `insert_magtag` | Adafruit MagTag (HW-013) | published figures | Battery only, LiPo in the cavity behind; comes out of the bay to charge |
| `insert_playdate` | Panic Playdate (HW-205) | published figures | The crank cannot be turned in the bay |
| `insert_xteink` | Xteink e-ink reader | the handoff note | Upright, channel for a USB-C lead |
| `insert_macropad` | Adafruit MacroPad RP2040 | Adafruit's CAD model of the kit | Keys stand about 11 mm above the cartridge and the encoder shaft 19 mm, so the door stays open and the pad comes out before the lid is shut |

![The MacroPad in its cartridge](build/macropad_in_cartridge.png)

Measure each device against its cartridge's numbers in `sidedeck.py` before printing: none of these has been checked
against the real thing. A powered cartridge runs its lead out through the slot behind the door; whether a lead clears with
the lid shut has not been checked.

## 8. Not settled yet

- **Encoder.** The mount is drawn for a bare EC11 with a threaded bushing and a 15 mm D-shaft. The module bought (DFRobot
  SEN0235, HW-269) has not been measured: its board size, whether its bushing is threaded, and its shaft decide whether
  `dial_carrier` and `knob` fit. Measure it before printing those two parts.
- **Inserts.** The holes are 4.0 mm across and 6.5 mm deep, and take the 6 x 4.2 mm M3 insert from the HW-162 kit (measured
  2026-12-04); do not use the 8 or 10 mm ones, the hole is too short for them. The two inserts at the control strip have
  1.2 mm of plastic beside them, against 2.5 mm at the other four and the 1.6 mm the insert makers ask for; set those two gently.
- **M3 x 10 count.** 33 are needed; the six packs have not been counted.
- **Wire length.** The jumper wires in the inventory have not been measured against the 320 mm run.
- **Hinge nuts** do not lock. Check them after the first week of use.
- **Port windows.** The side window bridges 55 mm with no support (the rear one has a post in the middle). Expect some sag
  on its upper edge.
- **Power switch.** A CanaKit Pi power switch is planned in the power lead; its size and place are not drawn.
- **Kano dongle.** Where the USB dongle sits has not been checked.
- **These steps.** Written from the CAD model; only the base halves and the keyboard fit have met real parts.

## Remaking the pictures

`python guide_images.py` redraws everything in `docs/build/` from the exported parts and the master plate file.
