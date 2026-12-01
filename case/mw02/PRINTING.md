# MW-02 printing

Status: nothing has been printed. Every part has been exported from the CAD, turned into its print orientation,
checked against the plate and sliced. A part that slices without a warning is not proof that it prints well: the
slicer drops a wall that is too thin without saying so, and it knows nothing about fit. Nobody has looked at the
layer previews. Open each plate and look before printing it, and expect the first prints to change things.

Print the three test pieces first (`docs/TESTS.md`), then the small mechanism parts, then the shells.

## Printer, material, settings

- Bambu Lab X1C, 0.4 mm nozzle, textured PEI plate. Every part fits the plate with a 5 mm brim allowance;
  `rear_bar` (284 mm) lies diagonally.
- PETG throughout, one maker for all colours so the colour changes inside the base bond. Not PLA: the pawls, the
  rails and the latch arms are loaded and PLA creeps. Dry the filament; wet PETG strings and weakens thin parts.
- As sliced: 0.20 mm layers (first layer 0.20, no adaptive layers), 4 walls, 25 % gyroid infill, Bambu Studio
  profiles "0.20mm Standard @BBL X1C" and "Bambu PETG Basic @BBL X1C". Four walls put every pilot hole and nut
  pocket in solid wall. Leave elephant's-foot compensation on.
- `audio_door`: translucent amber PETG, 100 % infill, outer face down on a smooth plate. It is one part, frame
  and window together, and it will be translucent, not clear.
- `foot_l`, `foot_r`: TPU 95A if you have it, otherwise PETG. PETG feet slide more easily on a desk.
- `hinge_pawl_l`, `hinge_pawl_r`: wear parts. Print two spares.

## Colours

| Colour | Parts |
|---|---|
| Ivory (shell) | `lid_display`, `lid_audio`, `lid_spine`, `name_plate`, `bank_carrier`, the base above 8 mm |
| Graphite (trim and mechanism) | the base below 6 mm and everything not listed in another row |
| Orange (accents) | the base from 6 to 8 mm, `kb_latch_l`, `kb_latch_r`, `button4`, `door_latch`, `bank_pull`, `accent_bar` |
| Translucent amber | `audio_door` |
| Black | `foot_l`, `foot_r` |

Each base half is one part in three colours by height: graphite from 0 to 6 mm, orange from 6 to 8 mm, ivory
above. With 0.20 mm layers those are whole layers: change filament after layer 30 and after layer 40 (in Bambu
Studio, drag the layer slider and "change filament"; without an AMS, two pauses). Nothing structural depends on
the stripe, so it can be left out.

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
| Pawl finger | `hinge_pawl_l`, `hinge_pawl_r` | 3.2 thick, 8 wide, 18 long | flat, clean tip, no stringing. Thickness sets the detent force |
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
| `manufacturing/base_colour_layers/` | each base half as three separate colour layers, for a multi-part project |

Assembly: `docs/ASSEMBLY.md`. Measurements to take before printing the parts that depend on them:
`docs/OWNER_MEASUREMENTS.md`.
