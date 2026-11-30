# MW-02 Option 3: print plan for the Bambu Lab X1C

Status, 2026-11-30: **printability audit, not a print release.** Every part below was measured from
the rebuilt assembly (`out/mw02_option3_board.sc`, SolidCraft `measure`), and the base was actually
cut on its seam to measure the halves. Nothing has been sliced and nothing has been printed. The
release is still blocked by the unmeasured hardware dimensions in `REVIEW.md`.

Plate assumed: 256 x 256 x 256 mm nominal. Working limit used here: 250 mm on any axis, to leave
room for a brim and for the corner the X1C keeps clear when the whole plate is in use.

## Result

- Every printed part fits the plate. Three need care: the base is printed as two halves, and
  `base_rail` (251.4 mm) and `rear_bar` (284 mm) go on the plate diagonally.
- The tallest print is 56 mm (the base halves). Nothing comes near the 256 mm height.
- Two places need support. Everything else is flat-bottomed with bridges of 21 mm or less, apart
  from one 57 mm bridge over the bank door.
- Three colours, but no part needs the AMS: every colour change is at a layer height or is a
  separate part.

## What the audit changed in the model

| Problem found | Why it would not print | Change |
|---|---|---|
| Shutter track lips were 1.2 mm skins on the base, with a 120 mm thumb slot and a 60 mm window through them | A 1.2 mm wall bridging 60 to 120 mm in mid-air, printed upright | They are now `track_rear` and `track_side`: flat graphite plates that screw on. Printed lying down they are trivial. This is also the brief's "replaceable tracks" |
| Rear window top frame was 1.3 mm | Too thin to survive as a strip | Rear window lowered to 21 mm (the rear ports top out at 17), leaving 6.8 mm above it |
| Grille on the lid sat in a panel sunk 1 mm | The lid prints back-down, so a 94 x 136 mm sunk panel starts in mid-air | Replaced with a 1.2 mm wide, 0.6 mm deep outline groove, which bridges |
| Label seats 0.3 mm deep | Not a whole number of 0.2 mm layers | 0.4 mm |
| Orange index marks beside the shutters | 0.6 mm pockets for 0.6 mm inlays: not worth a filament change | Removed. Use labels, as for the lettering |

Re-checked after these changes, full rebuild: closed 0 interferences (58 bodies); both shutters open
with the lid closed 0; both shutters open with the lid at 115 degrees 0. The hinge sweep and the
door, keyboard and battery states were last run before these changes; the changes do not touch the
parts they involve, but they were not repeated.

## Parts

Size is the bounding box in the assembly, mm. "Flat" means the largest face on the bed.

| Part | Size | Fits | How to print it | Support | Colour |
|---|---|---|---|---|---|
| Base, left half | 148 x 183 x 56 | yes | Floor down. Swap filament at 6 mm and at 8 mm | Yes: under the rear bar seat, an 8 mm ledge 2 mm above the bed along the rear edge | graphite / orange / ivory by layer |
| Base, right half | 148 x 183 x 56 | yes | Same | Same ledge. The bank door is a 57 mm bridge in a 3 mm wall | same |
| `lid_display` | 180.6 x 165 x 52.5 | yes | Back (outside) face down: the bed gives the visible surface | None. Bridges: ribbon channel 18 mm, hinge ear pocket 6 mm | ivory |
| `lid_audio` | 115.4 x 165 x 52.5 | yes | Back face down | None. The chin bridges 18 mm over the plug well | ivory, PETG (R4 heat) |
| `lid_spine` | 155.6 x 18 x 16 | yes | Flat face down | None | ivory |
| `hinge_barrel_l`, `_r` | 47.5 x 18 x 16 | yes | Web face down | None (the ribs step 0.8 mm) | warm grey, PETG |
| `hinge_ear_l`, `_r` | 5.6 x 32.5 x 15.8 | yes | On its side, so the layers wrap the screw | None | graphite, PETG |
| `base_rail` | 251.4 x 16.8 x 11 | diagonal | Flat, corner to corner | None | graphite |
| `rear_bar` | 284 x 8 x 5.8 | diagonal | Flat, corner to corner (needs 207 mm each way) | None | graphite |
| `rail_l`, `_r` | 18 x 105 x 3.6 | yes | Flange down | None | graphite |
| `guide_la` to `_rb` | 7.7 x 46.5 x 3.6 | yes | Lip down | None | graphite |
| `track_rear` | 125.6 x 25 x 1.2 | yes | Flat | None | graphite |
| `track_side` | 116.1 x 28 x 1.2 | yes | Flat | None | graphite |
| `shutter_rear`, `_side` | 62 x 23.4 x 3.8 | yes | Flat, ribs up | None | graphite |
| `io_rear`, `io_side` | 66.4 x 24.1 x 2 | yes | Flat | None | graphite |
| `deck_pi`, `deck_bank` | up to 170.4 x 60.4 x 2.5 | yes | Flat | None | graphite |
| `name_plate` | 112 x 48 x 8 | yes | Underside down. The ribbon tunnel is a 21 mm bridge | None | ivory |
| `bank_carrier` | 173.5 x 69.5 x 24 | yes | Open side up | None | ivory |
| `lcd_bezel` | 141.9 x 142.4 x 2.5 | yes | Front face down | None | graphite |
| `strip_plate` | 35.1 x 142.4 x 2.5 | yes | Front face down | None | graphite |
| `door_bezel` | 106.6 x 142.4 x 4.5 | yes | Front face down | Yes: under the sunk hinge floor, a 2.9 mm strip 3.1 mm above the bed | graphite |
| `audio_door` | 94.5 x 137 x 4.5 | yes | Outer face down, in translucent amber PETG. (3 mm acrylic is the brief's other option; the hinge knuckles would then be a separate strip) | None | amber, translucent |
| `insert_r4`, `insert_echo` | 85.4 x 134.4 x 20.8 | yes | Back down | None | graphite, PETG for the R4 one |
| `dial_carrier`, `knob`, buttons, latches, `sd_hatch`, `bank_pull`, `accent_bar` | all under 35 mm | yes | Flat | None | graphite or orange |
| `foot_l`, `foot_r` | 12 x 12 x 4 | yes | TPU, or buy stick-on feet | None | graphite |

The base seam is at X = 148. Cutting the three colour layers there in the model gave two halves,
each 148 x 183 mm, with volumes that add back to the whole (ivory 87.3 + 92.5, graphite 88.4 + 86.3,
orange 7.2 + 5.8 + 1.4 cm3). The joint between the halves (tongue, screws) is not modelled.

## Colour without the AMS

- **Base:** one print per half. Pause at 6.0 mm (layer 30 at 0.2 mm) for orange, pause at 8.0 mm
  (layer 40) for ivory. The orange layer is the pinstripe; it is 2 mm tall all the way round.
- **Everything else** is one colour per part.
- **Lettering** is labels, by the owner's decision. Seats: 92 x 18 mm on the name plate, 80 x 13 mm
  on the lid top, both 0.4 mm deep.

Filament in stock (PartPicker, 2026-11-30): beige PLA+ and black PETG. Ivory PETG, orange and
translucent amber are not in stock. `lid_audio` and the R4 insert should not be PLA: the R4 is
reported to run hot.

## What this audit does not show

- **Nothing was sliced.** Print times, filament weights and whether Bambu Studio agrees about the
  two support zones are unknown. Slice the left base half first; it is the hardest part.
- **Clearances are designed, not proven.** Plates sit in their recesses with 0.3 mm all round; the
  shutters have 0.2 mm each side in a 2.4 mm groove; the rear bar's slides have 0.3 mm. These are
  the fits the brief wants coupons for before a full print.
- **The shutter grooves** are slots 2.4 mm wide and 24 mm deep inside the base wall. They print
  without support but will need cleaning out, and they are where stringing would jam a shutter.
- **Thin walls were checked where I knew to look** (track plates, window frames, lips, label seats),
  not exhaustively. The slicer's thin-wall warning on each part is the real check.
- **Fasteners are not modelled:** heat-set insert bosses, the base seam joint, the track plate
  screws, the rear bar's detent and end stop.
- **Warping** on the two lid shells and the base halves (165 to 183 mm long in PETG) is a risk this
  model cannot assess.
