# MW-02 manufacturing: Bambu Lab X1C

Status: every printed part has been exported from the final CAD revision, turned into its print orientation,
checked against the plate and sliced with Bambu Studio. Nothing has been printed. The slicer's layer previews
were not looked at by a person: open each plate and look before printing it.

Files (`manufacturing/`):

| Folder or file | What |
|---|---|
| `print/<part>.stl` | each part in print orientation, minimum corner at the origin. Print these |
| `step/<part>.step`, `step/MW02_assembly.step` | exact geometry, assembly frame |
| `MW02_printed_parts.3mf` | every printed part at once, in the assembly frame, for looking at |
| `MW02_assembly.glb` | the whole assembly for a 3D viewer. Kept locally, not in the repository (12 MB): the export script writes it again |
| `base_colour_layers/` | each base half split into its three colour layers, for a multi-colour project |
| `coupons/` | the test coupons (`docs/COUPONS.md`); print these first |
| `plate_fit.json` | size of every part on the plate, from the mesh |
| `slicer_results.json`, `slicer_weights.json` | what Bambu Studio made of each part |
| `sliced/` | the sliced projects, kept locally (not in the repository: large). Regenerate with `python slice.py` |

The per-part table (orientation, colour, supports, size on the plate, sliced weight and time) is generated:
`docs/tables/PRINT_TABLE.md`.

## 1. Machine and plate
- Bambu Lab X1 Carbon, 0.4 mm nozzle, textured PEI plate.
- Usable volume taken as 256 x 256 x 250 mm with the slicer's 18 x 28 mm front-left corner kept clear
  (`docs/research/HARDWARE_LOOKUP.md` section 9). Every part is checked with a 5 mm brim allowance all round.
- The largest parts: `lid_display` 193.6 x 165, each base half 148 x 183, `base_rail` 244.4 x 16.8 (straight),
  `rear_bar` 284 long, which lies at 45 degrees. All fit; none needs the excluded corner.

## 2. Materials
One family throughout: **PETG**, same maker for all colours, so that colour changes inside a part bond.

| Use | Parts | Material | Why |
|---|---|---|---|
| Shell, ivory | lid halves, spine, name plate, cartridge, base above 8 mm | PETG | tougher than PLA and holds its shape about 12 degC higher (lookup section 10) |
| Structure and mechanism, graphite | base below 6 mm, `base_rail`, decks, rails, gibs, bar, keel, barrels, ears, pawls, tracks, shutters, bezels, door, inserts, strip | PETG | same; the pawls, rails and latch arms bend in service and PETG is forgiving |
| Accents, orange | base 6 to 8 mm, keyboard latches, door latch, fourth key, bar accent, cartridge pull | PETG | |
| Window, translucent amber | `door_window` | PETG, translucent, 100 % infill, on a smooth plate if there is one | it will be translucent, not clear |
| Feet, black | `foot_l`, `foot_r` | TPU 95A if the owner has it; otherwise PETG | grip on the desk. PETG feet slide at about a quarter of the machine's weight |
| Wear parts | `hinge_pawl_l`, `hinge_pawl_r`, `hinge_ear_l`, `hinge_ear_r` | PETG; print two spare pawls | detent force is tuned by pawl thickness |

Not PLA or PLA+ for anything loaded or left in a car: it softens near 55 degC and creeps under the pawls'
and rails' loads. Do not mix PLA and PETG in one part. Dry the filament; wet PETG strings and weakens the
thin flexures.

Print properties used by the analysis are estimates until coupons A and C are measured: modulus 1800 MPa,
yield 34 MPa along the layers (the lower of two makers' sheets). Masses are no longer a density estimate: the
analysis takes each part's filament weight from the slicer (section 5). The first estimate, 0.70 g/cm3 of
enclosed volume, was about 11 % light for this design at 4 walls and 25 % infill (0.92 kg estimated, 1.03 kg
sliced).

## 3. Settings
Profile: Bambu Studio "0.20mm Standard @BBL X1C", "Bambu PETG Basic @BBL X1C", with these changes:

| Setting | Value | Why |
|---|---|---|
| Wall loops | 4 | every pilot hole and nut pocket is then in solid wall (least wall round a hole 1.6 mm) |
| Sparse infill | 25 % gyroid | |
| Window | 100 % infill | translucency |
| Supports | per part: none, or "normal, on build plate only" | no support ever has to come out of an enclosed space |
| Layer height | 0.20 mm, first layer 0.20 mm, no adaptive layers | the base's colour changes sit exactly on layers 30/31 and 40/41 |
| Brim | the profile's automatic brim, which is what the slicing run used. Add a 5 mm brim by hand to `rear_bar`, the two rails, the two barrels and `lid_spine` if their first prints lift | long thin parts and tall narrow ones; the plate check allows for 5 mm all round on every part |
| Seam | aligned, on a rear or hidden edge | |

Elephant's-foot compensation stays on (the profile's default): the rail slots, nut pockets and the gibs'
sliding faces are all on the plate.

### Three colours in the base
Each base half is one part printed in three colours by height: graphite to Z 6.0, orange to 8.0, ivory above.
With 0.20 mm layers and a 0.20 mm first layer those are whole layers: change after layer 30 and after layer 40
(checked against the flattened slicer profile: `slicer_results.json` "colour_change"). In Bambu Studio: slice,
drag the layer slider to 31 and 41, right-click, "change filament". Two filament changes per half.
`manufacturing/base_colour_layers/` has the three layers of each half as separate meshes for anyone who would
rather build a multi-part project. Without an AMS: two pauses and manual swaps do the same thing.
If the orange layer is not wanted as a printed stripe, print the half in two colours and leave it out; nothing
structural depends on the colour.

## 4. Printability audit
Orientation and supports for each part are in the print table. What was looked at, and what was found:

| Check | Finding |
|---|---|
| Plate fit after the joints were added | from the exported meshes, not from old boxes: `plate_fit.json`. All fit |
| Overhangs needing support | base halves: the ceiling of the rear bar's seat (an 8 mm ledge 2 mm above the plate, full width) and the cartridge doorway's lintel (a 70 mm bridge in the right half). Lid halves: as Option 3, printed on their backs. `sd_hatch`: 2 mm under its plate. `ffc_cover`: under its curved nose. `door_latch`: under its nose. All from the plate; none trapped |
| Long bridges | rail slot roofs, 18 mm, 2 mm above the plate; POWER / AUX garage roof, 13 mm; side garage roof, 7.6 mm; cable chamber roof in the lid heel, 21 mm; door corner straps, about 12 mm diagonals. The 70 mm doorway is supported instead |
| Horizontal holes | hinge bores 5.3 and counterbores 10.6 in the towers; spine and ear screw holes 2.7 to 3.4. Small enough to print round; ream the M5 bores if tight |
| Unsupported islands | none on the plate side of any part in its chosen orientation. Revision B had four (the detent strip of each shutter, the arm of each keyboard blocker): Bambu Studio reported them as floating cantilevers, and they were designed out or turned over (DECISIONS E14) |
| Echo Mini insert | its hollow is roofed by a 2 mm skin (the face seen through the window), and the tip relief cuts the end wall away under that skin's hinge-end edge. Bambu Studio flagged the edge as a floating cantilever; the insert therefore prints with supports from the plate, which stand inside the hollow and come out through its open back. The skin is unsupported along that edge in use too: it carries nothing, but it will flex under a finger |
| Bridged ceilings with a hole in them | keyboard blockers: printed top face down, so the 7.2 mm shaft socket is roofed by a bridge with the screw hole in its middle. Expect a ragged hole: clear it with a 3.2 mm bit. Same for the bolt hole above the SD hatch's nut slot |
| Knife edges | the top 0.2 mm of the cable shield on `base_rail` and of the lip on `ffc_cover` come to a point too thin to print; the slicer leaves that last layer out and says nothing. The edges come out blunt, which is wanted there |
| Small bosses | name plate bosses 8 x 8; deck posts 5 mm round x 18 long (they carry the Pi's weight only); SD hatch boss 10 x 9 with its nut slot |
| Layer direction against load | rails: along the rail. Pawls: flat, the finger bends in the plane of the layers. Hinge ears: flat on their side, layers wrap the pivot bore. Barrels: axis vertical, so the detent ring is cut in the plane of the layers. Keyboard latches: the M3 x 35 screw through the shaft carries the tension the layers cannot. Door latch arms and gib fingers: bend in the plane of the layers. Stop rib on the spine: loaded in compression |
| Warping | the two lid halves and the base halves are large flat PETG parts: enclosure closed, plate at the PETG setting, brim if the corners lift |
| Long sliding surfaces | rails in gibs (0.3 mm a side, 0.2 above and below); shutters (coupon D chooses 0.2 to 0.4); cartridge in its bay (0.5) |
| Dimensional tolerance | fits are drawn at 0.15 to 0.3 mm a side; coupons D, E and G measure what this printer does |
| Surface finish | visible faces are on the plate where the part allows: bezels, strip, door, name plate top, deck tops, lid backs |
| Fastener installation | every pilot hole is vertical or horizontal in print, never at an angle; pilots are 2.7 as drawn and print nearer 2.5 |
| Post-processing | remove support; break the edges of the cable guide's slot with a knife; clear the door pin bores with a 2.0 mm bit; run each self-tapping screw in once |

Attention points named in the work package:

| Item | Assessment |
|---|---|
| Battery-bay openings | the doorway lintel is supported from the plate; the bay itself is open upward (the deck is a separate part) |
| Hinge barrels | printed axis-up; their ribs are 0.8 mm ledges; the detent notches are in-plane features 0.6 mm deep |
| Stabilizer rails | T section printed flange-down, no support, full-length layers |
| Keeper lips | gone: replaced by screwed gib strips 4.6 mm thick |
| Shutter-track plates | 2.0 mm, printed flat on their inner face |
| Audio-insert back webs | gone: open cradles; two 0.8 mm straps on the plate carry only the player's weight |
| Control buttons | caps print flange-down, no overhang |
| Large shell sections | lid halves on their backs, as Option 3; support only inside the fascia recess edges and the skirt |
| Structural seams | base seam: keel and ten screws; lid seam: two tabs that print flat with the lid's back |

### Sections at or under 1.2 mm
| Where | Thickness | Why it is acceptable |
|---|---|---|
| Floor skin over each rail slot | 1.0 | a bridge 18 mm wide; the rail's flange is 0.2 under it and takes any load on it |
| Roof between the POWER / AUX garage and `base_rail`'s seat | 1.0 | 13 mm bridge; `base_rail` rests on the walls either side |
| Door front lip | 1.2 | six layers; carries the window's edge only |
| Door corner straps | 0.8 | four layers, bridged; hold a 27 g window |
| R4 insert back straps | 0.8 | on the plate; carry the player's weight in the closed lid only |
| Door latch flexure arms | 1.0 x 2.5, 32 long | flexures by design: 0.73 % strain at full travel |
| Shutter detent strips | 1.2 x 2.6, about 10 long | flexures by design, flat on the plate: about 15 MPa when sprung 0.5 mm |
| Roof over the SD hatch's nut slot | 0.7 | unloaded: the screw pulls the nut down onto 4 mm of plastic |
| Web between the keyboard blocker's nut and its shaft socket | 0.5 | in compression between the nut and the shaft's end |
| Cartridge floor over the bump's groove | 1.1 | 4 mm wide groove on the plate side |
| Clasp strap | 1.5 | flexure: 0.6 % strain |
| Keyboard pocket ribs | 0.7 | part of the wall behind them |

## 5. Slicing results
Every print file, both optional parts and every coupon piece was sliced with Bambu Studio's command line
(`slice.py`), one part per run, with the settings of section 3. Per-part weight and time, the totals, and every
warning or note are in `docs/tables/PRINT_TABLE.md` (generated from `slicer_results.json`).

What the slicer run does and does not establish:
- it does: each part slices in its stated orientation on an X1C plate, with the stated supports; its filament
  weight and time; the colour-change heights are whole layers; whether Bambu Studio sees a floating region
- it does not: that the print succeeds, that bridges and thin walls come out as modelled, or that any fit is
  right. No preview was inspected by eye. Bambu Studio leaves out a wall too thin to print and says nothing
  (see "Knife edges" in section 4)

The slicer was also the reviewer that found four unprintable features in an earlier revision (section 4,
"Unsupported islands"). A warning in the print table on the final revision is a defect to fix before printing
that part, not a remark.

## 6. Print order
1. Coupons (`docs/COUPONS.md`). About a day of printing. Pass them, and enter what they change.
2. Small mechanism parts: pawls (four), ears, barrels, latches, gibs, rails, shutters, tracks.
3. Base halves, lid halves, spine, `base_rail`.
4. Everything else.
