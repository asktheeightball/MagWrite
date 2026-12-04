# MW-02 printing

> **Superseded.** This page describes the earlier design. The current build guide is `docs/BUILD_GUIDE.md`; where the two differ, the guide is right.

Status: nothing has been printed. Every part has been exported from the CAD, turned into its print orientation,
checked against the plate and sliced. A part that slices without a warning is not proof that it prints well: the
slicer drops a wall that is too thin without saying so, and it knows nothing about fit. Nobody has looked at the
layer previews. Open each plate and look before printing it, and expect the first prints to change things.

Print the three test pieces first (`docs/TESTS.md`), then the small mechanism parts, then the shells.

## Printer, material, settings

- Bambu Lab X1C, 0.4 mm nozzle, textured PEI plate. Every part fits the plate with a 5 mm brim allowance;
  `rear_bar` (284 mm) lies diagonally.
- PLA throughout (owner's decision, 2026-12-01; the design was drawn for PETG before that). Bambu PLA Basic, one
  maker for both colours so the colour changes inside the base bond.
- As sliced: 0.20 mm layers (first layer 0.20, no adaptive layers), 4 walls, 25 % gyroid infill, nozzle 220 degC,
  Bambu Studio profiles "0.20mm Standard @BBL X1C" and "Bambu PLA Basic @BBL X1C". Four walls put every pilot
  hole and nut pocket in solid wall. Leave elephant's-foot compensation on.
- Every part and test piece has been re-sliced for PLA: 47 print files, 1.22 kg of filament with supports, 37 h if
  each is printed alone; the 14 test pieces 215 g and about 8 h. No slicer warnings.
- `audio_door`: translucent amber PLA, 100 % infill, outer face down on a smooth plate. It is one part, frame
  and window together, and it will be translucent, not clear.
- `door_pin`: a length of 1.75 mm PETG filament if you have any. A PLA filament pin is the kind reported to go
  brittle.
- `foot_l`, `foot_r`: TPU if you have it, otherwise PLA. Hard feet slide more easily on a desk.
- `hinge_pawl_l`, `hinge_pawl_r`: wear parts. Print two spares.

## What PLA changes

- **Stiffer.** PLA is about 50 % stiffer than PETG (bending modulus 2700 MPa used, was 1800). The computed hinge
  holding torque is 0.85 N.m (was 0.57), and it takes about 10 N at the lid's front edge to open the lid from
  shut. Expect test T1 to ask for thinner pawls (`det_t` 2.8 instead of 3.2). The stabilizer click is computed at
  about 12 N to pull out and 25 N to push back.
- **More brittle.** The key strip's webs (1.4 % strain per press) are the part most likely to crack; if they do,
  the strip is split back into separate keys. The thin features in the table below need care: the 1.9 mm LCD pegs,
  the keyboard button boss with its 0.85 mm wall, the door latch arms, the insert and tray tabs. Drive every
  screw by hand.
- **Softens with heat.** PLA softens at about 55 to 60 degC. Do not leave the machine in a parked car or in direct
  sun. Normal Pi heat is not expected to reach that; the one-hour temperature check in `docs/TESTS.md` stays.
- **Heat-set inserts** go in at about 220 degC in PLA.

## Colours

| Colour | Parts |
|---|---|
| Ivory (shell, trim and mechanism) | everything not listed in another row, including the hinge barrels, the fascia, the key strip and the whole base except its stripe |
| Orange (accents) | the base from 6 to 8 mm (a 2 mm pinstripe), the power key `button4`, the two keyboard buttons `kb_latch_l` and `kb_latch_r`, `door_latch`, the tray pull `bank_pull`, the rear bar inlay `accent_bar` |
| Translucent amber | `audio_door` |
| Black | `foot_l`, `foot_r` (TPU) |

There is no graphite any more (owner's decision, 2026-12-01): shell and trim are one colour, ivory.

Each base half is one ivory part with a single orange stripe from 6 to 8 mm height: two colour changes by layer
height instead of three colours. With 0.20 mm layers those are whole layers: change to orange after layer 30 and
back to ivory after layer 40 (in Bambu Studio, drag the layer slider and "change filament"; without an AMS, two
pauses). Nothing structural depends on the stripe, so it can be left out.

The screws that show on the fascia are black-oxide by default. Zinc-plated or stainless screws will blend better
with ivory.

## Logo version (optional)

![The two logo parts, bed face as you will see it on the finished machine](renders/options/logo_first_layer.png)

Plain or with the logo is a choice between two files for two parts; nothing else changes and the parts are the same
shape. The all-plates project carries both as its plates "OPTION logo lid" and "OPTION logo name plate"; the same two
are also alone in `manufacturing/MW02_logo_parts.3mf`, which holds `lid_display_logo` (the heritage badge, 146 x 63 mm, on the lid's
back) and `name_plate_logo` (the wordmark, 86 mm wide). If you print these, skip `lid_display` and `name_plate` in the
all-plates project.

- The logo is inlaid 0.6 mm deep in the face that lies on the plate, so it is in the first three layers and comes out
  flush with the plate's texture. After layer three the print is plain ivory.
- Colours: black from the feet's spool (slot 4) for the badge's ground and the name plate's lettering, orange (slot 2)
  for the stripes, and the ivory of the part itself for the cream lettering. The badge was drawn for a dark ground;
  that is why its ground is black here.
- Left out because a 0.4 mm nozzle cannot draw them: the tagline, the registered mark, and anything under 0.45 mm
  wide. The counter of the 0 in "MW-02" closes up at this size.
- It is a true multi-colour print: prime tower on, six filament changes on the lid, three on the name plate, about
  25 minutes and a few grams more than the plain parts. Figures in `manufacturing/PLATES.md`.
- Sliced and checked by Bambu Studio's command line, including that each colour is in the first layer at the right
  size. Nobody has looked at the layer preview: look at layers one to three before you print.
- A dirty or cold plate shows most in a first-layer inlay. Clean the plate first.

To change the artwork, its size or its place: `logos.py` (`LID_W`, `LID_C`), then `python logos.py jobs`, run
`scripts/logo_export.json` in the CAD kernel, `python logos.py collect`, `python plates.py logo`.

## Acrylic door window (optional)

![The door frame, and the frame with its pane](renders/options/door_acrylic.png)

The audio door can be the one printed amber part, or a printed frame with a laser-cut acrylic window. The hinge, the
pin and the latch are the same either way, so this is a choice between two files for one part.

- Print the plate "OPTION acrylic door frame" of the all-plates project (ivory, 13 g), or
  `manufacturing/print_acrylic/audio_door_acrylic.3mf` (or the `.stl`), in place of `audio_door`: 14 g, about half
  an hour, outer face down, no supports. Any colour; the sliced file still carries the amber door's settings.
- Cut `manufacturing/laser/door_pane.svg` (or `.dxf`) from 3 mm (1/8 inch) acrylic: one rectangle, 80.6 x 124.6 mm.
  Cut on the line. Cast acrylic cuts cleanest. The pocket is 3.2 mm deep, so sheet from 2.7 to 3.2 mm fits.
- Lay the frame inside face up, run a thin line of clear glue on the 2 mm ledge, drop the pane in, weight it until set.
  Use clear epoxy, UV resin or canopy glue. Not superglue: its fumes fog acrylic.
- The printed door's four pads are gone with its window. If the player rattles behind the door, stick four 1 mm felt
  or silicone dots on the inside of the pane near its corners.

Not checked in the CAD kernel's interference run (the frame is the checked door with its middle removed, so it cannot
touch anything the door did not). Not printed or cut yet. To change the pane thickness: `PANE_T` in `doorpane.py`, then
`python doorpane.py jobs`, run `scripts/door_acrylic_export.json` in the kernel, `python doorpane.py collect`.

## Supports

Only these parts need supports, all "normal, from the build plate only"; none has to come out of a closed space.

| Part | Where |
|---|---|
| `base_l`, `base_r` | under the ceiling of the rear bar's seat; the bank bay doorway in the right half |
| `lid_display`, `lid_audio` | printed outer back down; inside the fascia recess edges and the skirt |
| `lid_spine` | printed mating face down |
| `sd_hatch` | 2 mm under its plate; the ear is on the bed |
| `ffc_cover` | under the curved nose. Smooth that face afterwards: the cable bears on it |
| `door_latch` | a little under the nose; the arms are on the plate |
| `insert_echo` | inside the hollow under the 2 mm front skin; they come out through the open back |

Orientation, colour, size on the plate, sliced weight and time for every part: `docs/tables/PRINT_TABLE.md`.

## Thin and delicate features to look at on the first print

| Feature | Part | Size | What to look for |
|---|---|---|---|
| LCD locating pegs | `lid_display` | four, 1.9 mm across, 2 mm tall, on 7 mm posts | all four present and round; they carry the panel's weight |
| Turn-button boss spigot | `base_l`, `base_r` | 4.4 mm across with a 2.7 mm pilot: 0.85 mm of wall | not split; the M3 x 16 screw goes in by hand |
| Pawl finger | `hinge_pawl_l`, `hinge_pawl_r` | 3.2 thick, 8 wide, 18 long | flat, clean tip, no stringing. Thickness sets the detent force; in PLA expect T1 to ask for 2.8 |
| Key strip webs | `key_strip` | two layers thick, between the three keys | not cracked after printing or after pressing each key. 1.4 % strain per press; the part most likely to crack in PLA |
| Insert and tray tabs | `insert_r4`, `insert_echo`, `bank_carrier` | sprung tabs | whole; flex them gently the first time |
| Door latch flexure arms | `door_latch` | two, 1.0 x 2.5 mm, 32 mm long | whole and straight after the support comes off |
| Cable guide blades | `base_rail` | 1.6 mm walls either side of a 1.6 mm slot | slot open full length, lips smooth; break the edges with a knife |
| Floor skin over the rail slots | `base_l`, `base_r` | 1.0 mm, bridged about 18 mm, 2 mm above the plate | no sag into the slot; the rail must slide |
| Rail guide detent finger | `rail_guide_l`, `rail_guide_r` | 2.0 mm thick, free at one end | free to flex; the 0.9 mm slot beside it is open |
| Door window | `audio_door` | 2.0 mm at 100 % infill | even, no gaps between lines |
| Lying M3 pilot holes | lid parts, barrels, spine, base walls | 2.7 mm drawn, print smaller | ease with a 2.5 mm drill if a screw binds (`docs/TESTS.md`, T2) |
| Heat-set insert holes (18) | lid parts, `base_rail`, both decks, base walls | 4.0 mm drawn; the four in the base walls print lying and may come out oval | an insert starts square by hand before the iron goes on; ream with a 4 mm drill if not |

## Files

| Folder | What |
|---|---|
| `manufacturing/print/` | print-oriented STL per part, lowest corner at the origin. Print these |
| `manufacturing/step/` | STEP per part, and the whole assembly |
| `manufacturing/sliced/` | Bambu Studio `.3mf` projects, one per part, with the settings above |
| `manufacturing/coupons/` | the three test pieces (T1, T2, T3) |
| `manufacturing/base_colour_layers/` | each base half split at the stripe heights (below, stripe, above), for a multi-part project. Below and above are both ivory now |

Assembly: `docs/ASSEMBLY.md`. Measurements to take before printing the parts that depend on them:
`docs/OWNER_MEASUREMENTS.md`.
