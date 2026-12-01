# Print table

Generated from `manufacture.py`, `manufacturing/plate_fit.json`. Geometry revision `5b56da4464`.

Up = the model direction that points up on the plate. Size = the part as it lies on the plate (X, Y, Z), from the exported mesh.

| Part | Up | Yaw | Colour | Supports | Size on plate | Fits 256 x 256 x 250 with 5 mm brim | Sliced: g / time | Note |
|---|---|---|---|---|---|---|---|---|
| `base_l` | +Z |  | graphite 0-6, orange 6-8, ivory above | from the plate only | 148 x 183 x 56 | yes | 147 g / 4h36m | left half, cut at X = 148 |
| `base_r` | +Z |  | graphite 0-6, orange 6-8, ivory above | from the plate only | 148 x 183 x 56 | yes | 144 g / 4h24m | right half |
| `base_rail` | +Z |  | graphite | none | 244.4 x 16.8 x 25.64 | yes | 30 g / 1h17m | cable guide and pawl pockets face up |
| `base_keel` | +Z |  | graphite | none | 20 x 164 x 6 | yes | 12 g / 31m |  |
| `deck_pi` | -Z |  | graphite | none | 107.4 x 64.1 x 21.8 | yes | 16 g / 55m | top face on the plate; posts and bosses stand up |
| `deck_bank` | +Z |  | graphite | none | 170.4 x 64.1 x 5.5 | yes | 25 g / 48m |  |
| `name_plate` | -Z |  | ivory | none | 112 x 54 x 8 | yes | 19 g / 41m | top face on the plate; the hood is open upward |
| `io_rear` | +Y |  | graphite | none | 66.4 x 24.1 x 10 | yes | 3 g / 17m |  |
| `io_side` | +X |  | graphite | none | 24.1 x 56.9 x 2 | yes | 2 g / 11m |  |
| `track_rear` | +Y |  | graphite | none | 141.6 x 25 x 2 | yes | 6 g / 18m | inner face on the plate |
| `track_side` | -X |  | graphite | none | 28 x 132.1 x 2 | yes | 6 g / 18m | inner face on the plate |
| `shutter_rear` | +Y |  | graphite | none | 62 x 23.4 x 4.6 | yes | 4 g / 14m | grip up |
| `shutter_side` | -X |  | graphite | none | 23.4 x 57 x 4.6 | yes | 3 g / 14m | grip up |
| `bank_carrier` | +Z |  | ivory | none | 173.5 x 68.7 x 24 | yes | 45 g / 1h04m |  |
| `bank_pull` | +Z |  | orange | none | 1 x 32 x 10 | yes | 1 g / 16m |  |
| `sd_hatch` | +Z |  | graphite | from the plate only | 21.4 x 28.7 x 10.2 | yes | 2 g / 17m | 2 mm of support under the plate; the ear is on the bed |
| `rear_bar` | +Z | 45 | graphite | none | 206.48 x 206.48 x 9.8 | yes | 13 g / 32m | 284 mm long: diagonal on the plate |
| `accent_bar` | +Y |  | orange | none | 30 x 2.5 x 1 | yes | 0 g / 9m | on its side: 30 x 2.5 on the plate, 1 mm tall |
| `rail_l` | -Z |  | graphite | none | 17.7 x 136 x 6.2 | yes | 10 g / 25m | flange on the plate, layers run along the rail |
| `rail_r` | -Z |  | graphite | none | 17.7 x 136 x 6.2 | yes | 10 g / 25m | flange on the plate |
| `rail_guide_l` | +Z |  | graphite | none | 31.3 x 136.5 x 4.6 | yes | 10 g / 27m | one U-shaped guide per rail; detent finger flexes in the plane of the layers |
| `rail_guide_r` | +Z |  | graphite | none | 31.3 x 136.5 x 4.6 | yes | 10 g / 26m |  |
| `foot_l` | +Z |  | black | none | 14 x 14 x 5 | yes | 1 g / 13m | TPU if available, otherwise PETG |
| `foot_r` | +Z |  | black | none | 14 x 14 x 5 | yes | 1 g / 13m | TPU if available, otherwise PETG |
| `kb_latch_l` | -Z |  | orange | none | 20.5 x 12 x 7.5 | yes | 1 g / 15m | turn button: hub top and arm on the plate |
| `kb_latch_r` | -Z |  | orange | none | 20.5 x 12 x 7.5 | yes | 1 g / 15m |  |
| `hinge_pawl_l` | +Z |  | graphite | none | 31.7 x 8 x 4.7 | yes | 1 g / 11m | wear part: print two spares |
| `hinge_pawl_r` | +Z |  | graphite | none | 31.7 x 8 x 4.7 | yes | 1 g / 11m | wear part: print two spares |
| `ffc_cover` | +Z |  | graphite | from the plate only | 34 x 11.28 x 14.28 | yes | 2 g / 20m | support under the curved nose; smooth that face afterwards |
| `lid_display` | -Z |  | ivory | from the plate only | 193.6 x 165 x 52.5 | yes | 226 g / 6h35m | outer back on the plate |
| `lid_audio` | -Z |  | ivory | from the plate only | 115.4 x 165 x 52.5 | yes | 143 g / 4h25m | outer back on the plate |
| `lid_spine` | +Y |  | ivory | from the plate only | 155.6 x 19.05 x 18 | yes | 23 g / 50m | mating face on the plate |
| `hinge_barrel_l` | +X |  | graphite | none | 18.97 x 18 x 44 | yes | 8 g / 54m | axis vertical: the detent ring prints in the plane of the layers |
| `hinge_barrel_r` | -X |  | graphite | none | 19.05 x 18 x 44 | yes | 9 g / 56m | axis vertical |
| `hinge_ear_l` | +X |  | graphite | none | 15.8 x 32.5 x 5.6 | yes | 2 g / 15m | flat on its side: the layers wrap the pivot bore |
| `hinge_ear_r` | +X |  | graphite | none | 15.8 x 32.5 x 5.6 | yes | 2 g / 15m |  |
| `ffc_clamp` | -Z |  | graphite | none | 21 x 8 x 6.12 | yes | 1 g / 14m | wedge: flat top on the plate |
| `lcd_bezel` | +Z |  | graphite | none | 141.85 x 142.4 x 2.5 | yes | 26 g / 49m | visible face on the plate |
| `strip_plate` | +Z |  | graphite | none | 35.05 x 142.4 x 2.5 | yes | 10 g / 27m | visible face on the plate |
| `knob` | +Z |  | graphite | none | 23 x 23 x 6 | yes | 2 g / 14m | visible face on the plate |
| `dial_carrier` | +Z |  | graphite | none | 24 x 32 x 2 | yes | 2 g / 11m |  |
| `button1` | -Z |  | graphite | none | 18.4 x 11.4 x 4.6 | yes | 1 g / 12m | flange on the plate |
| `button2` | -Z |  | graphite | none | 18.4 x 11.4 x 4.6 | yes | 1 g / 12m |  |
| `button3` | -Z |  | graphite | none | 18.4 x 11.4 x 4.6 | yes | 1 g / 12m |  |
| `button4` | -Z |  | orange | none | 18.4 x 11.4 x 4.6 | yes | 1 g / 12m |  |
| `front_latch` | +Y |  | graphite | none | 32 x 19 x 1.5 | yes | 1 g / 10m |  |
| `audio_door` | +Z |  | translucent amber | none | 97.4 x 137 x 5 | yes | 38 g / 1h00m | one piece, translucent; 100 % infill, outer face on a smooth plate |
| `door_bezel` | +Z |  | graphite | none | 108.1 x 142.4 x 4 | yes | 7 g / 20m |  |
| `door_latch` | -Z |  | orange | from the plate only | 8.6 x 100 x 7 | yes | 2 g / 15m | arms on the plate; a little support under the nose |
| `insert_r4` | -Z |  | graphite | none | 85.4 x 137.3 x 19.8 | yes | 21 g / 48m | back straps on the plate |
| `insert_echo` | -Z |  | graphite | from the plate only | 85.4 x 137.3 x 19.8 | yes | 66 g / 1h50m | open back on the plate; supports stand inside the hollow under the 2 mm front skin and come out through the back |

## What the slicer said

Bambu Studio 02.09.02.62; printer `Bambu Lab X1 Carbon 0.4 nozzle`; process `0.20mm Standard @BBL X1C`; filament `Bambu PETG Basic @BBL X1C`; plate Textured PEI Plate.
51 of 51 print files sliced: 1120 g of filament in all (1074 g in the parts, 29 g in supports; the rest is the start purge), 41.7 h of machine time if every part is printed alone.

Warnings are Bambu Studio's own words. Notes are what `slice.py` noticed in the result. A part with neither is not listed.

Test pieces are sliced with supports from the plate allowed; where the slicer finds nothing to support it uses none.

| File | Warning (slicer) | Note (script) |
|---|---|---|
| `base_l` | - | 133 of the 413 layers hold only support, at heights of their own |
| `base_r` | - | 131 of the 411 layers hold only support, at heights of their own |
| `base_rail` | - | the STL is 25.64 tall but the part's last layer is at 25.40: the slicer printed nothing of it above that (it drops walls too thin to print and says nothing) |
| `sd_hatch` | - | 4 of the 55 layers hold only support, at heights of their own |
| `foot_l` | - | turned -45 degrees about Z by the arranger (its own choice of placement; the part is not tipped or scaled) |
| `foot_r` | - | turned -45 degrees about Z by the arranger (its own choice of placement; the part is not tipped or scaled) |
| `lid_audio` | - | 37 of the 299 layers hold only support, at heights of their own |
| `lid_spine` | - | 24 of the 114 layers hold only support, at heights of their own |
| `knob` | - | turned -179.9 degrees about Z by the arranger (its own choice of placement; the part is not tipped or scaled) |
| `door_latch` | - | 18 of the 53 layers hold only support, at heights of their own |
| `insert_echo` | - | 56 of the 155 layers hold only support, at heights of their own |
