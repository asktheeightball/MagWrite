# Print table

Generated from `manufacture.py`, `manufacturing/plate_fit.json`. Geometry revision `c3d1cdafdc`.

Up = the model direction that points up on the plate. Size = the part as it lies on the plate (X, Y, Z), from the exported mesh.

| Part | Up | Yaw | Colour | Supports | Size on plate | Fits 256 x 256 x 250 with 5 mm brim | Sliced: g / time | Note |
|---|---|---|---|---|---|---|---|---|
| `base_l` | +Z |  | ivory, with an orange stripe from 6 to 8 mm | from the plate only | 148 x 187 x 62 | yes | 172 g / 4h36m | left half, cut at X = 148 |
| `base_r` | +Z |  | ivory, with an orange stripe from 6 to 8 mm | from the plate only | 148 x 187 x 62 | yes | 165 g / 4h17m | right half |
| `base_rail` | +Z |  | ivory | none | 244.4 x 16.8 x 25.64 | yes | 31 g / 1h05m | cable guide and pawl pockets face up |
| `base_keel` | +Z |  | ivory | none | 20 x 164 x 6 | yes | 12 g / 29m |  |
| `deck_pi` | -Z |  | ivory | none | 107.4 x 64.1 x 27.8 | yes | 17 g / 45m | top face on the plate; posts and bosses stand up |
| `deck_bank` | +Z |  | ivory | none | 170.4 x 64.1 x 5.5 | yes | 26 g / 43m |  |
| `name_plate` | -Z |  | ivory | none | 112 x 54 x 8 | yes | 20 g / 38m | top face on the plate; the hood is open upward |
| `io_rear` | +Y |  | ivory | none | 66.4 x 30.1 x 10 | yes | 4 g / 16m |  |
| `io_side` | +X |  | ivory | none | 30.1 x 56.9 x 2 | yes | 3 g / 12m |  |
| `track_rear` | +Y |  | ivory | none | 141.6 x 25 x 2 | yes | 6 g / 17m | inner face on the plate |
| `track_side` | -X |  | ivory | none | 28 x 132.1 x 2 | yes | 6 g / 17m | inner face on the plate |
| `shutter_rear` | +Y |  | ivory | none | 62 x 23.4 x 4.6 | yes | 4 g / 13m | grip up |
| `shutter_side` | -X |  | ivory | none | 23.4 x 57 x 4.6 | yes | 3 g / 13m | grip up |
| `bank_carrier` | +Z |  | ivory | none | 173.5 x 68.7 x 30 | yes | 53 g / 1h02m |  |
| `bank_pull` | +Z |  | orange | none | 1 x 32 x 10 | yes | 1 g / 11m |  |
| `sd_hatch` | +Z |  | ivory | from the plate only | 21.4 x 28.7 x 10.2 | yes | 2 g / 14m | 2 mm of support under the plate; the ear is on the bed |
| `rear_bar` | +Z | 45 | ivory | none | 206.48 x 206.48 x 9.8 | yes | 14 g / 29m | 284 mm long: diagonal on the plate |
| `accent_bar` | +Y |  | orange | none | 30 x 2.5 x 1 | yes | 0 g / 8m | on its side: 30 x 2.5 on the plate, 1 mm tall |
| `rail_l` | -Z |  | ivory | none | 17.7 x 136 x 6.2 | yes | 10 g / 24m | flange on the plate, layers run along the rail |
| `rail_r` | -Z |  | ivory | none | 17.7 x 136 x 6.2 | yes | 10 g / 24m | flange on the plate |
| `rail_guide_l` | +Z |  | ivory | none | 31.3 x 136.5 x 4.6 | yes | 10 g / 26m | one U-shaped guide per rail; detent finger flexes in the plane of the layers |
| `rail_guide_r` | +Z |  | ivory | none | 31.3 x 136.5 x 4.6 | yes | 10 g / 25m |  |
| `foot_l` | +Z |  | black | none | 14 x 14 x 5 | yes | 1 g / 10m | TPU if available, otherwise PLA |
| `foot_r` | +Z |  | black | none | 14 x 14 x 5 | yes | 1 g / 10m | TPU if available, otherwise PLA |
| `kb_latch_l` | -Z |  | orange | none | 19.5 x 12 x 7.5 | yes | 1 g / 11m | turn button: hub top and arm on the plate |
| `kb_latch_r` | -Z |  | orange | none | 19.5 x 12 x 7.5 | yes | 1 g / 11m |  |
| `hinge_pawl_l` | +Z |  | ivory | none | 31.7 x 8 x 4.7 | yes | 1 g / 10m | wear part: print two spares |
| `hinge_pawl_r` | +Z |  | ivory | none | 31.7 x 8 x 4.7 | yes | 1 g / 10m | wear part: print two spares |
| `ffc_cover` | +Z |  | ivory | from the plate only | 34 x 11.28 x 14.28 | yes | 2 g / 15m | support under the curved nose; smooth that face afterwards |
| `lid_display` | -Z |  | ivory | from the plate only | 193.6 x 169 x 58.5 | yes | 246 g / 6h22m | outer back on the plate |
| `lid_audio` | -Z |  | ivory | from the plate only | 115.4 x 169 x 58.5 | yes | 157 g / 4h09m | outer back on the plate |
| `lid_spine` | +Y |  | ivory | from the plate only | 155.6 x 19.05 x 18 | yes | 24 g / 47m | mating face on the plate |
| `hinge_barrel_l` | +X |  | ivory | none | 18.97 x 18 x 44 | yes | 9 g / 28m | axis vertical: the detent ring prints in the plane of the layers |
| `hinge_barrel_r` | -X |  | ivory | none | 19.05 x 18 x 44 | yes | 9 g / 30m | axis vertical |
| `hinge_ear_l` | +X |  | ivory | none | 15.8 x 32.5 x 5.6 | yes | 2 g / 12m | flat on its side: the layers wrap the pivot bore |
| `hinge_ear_r` | +X |  | ivory | none | 15.8 x 32.5 x 5.6 | yes | 2 g / 12m |  |
| `lcd_bezel` | +Z |  | ivory | none | 177.2 x 142.4 x 2.5 | yes | 37 g / 1h03m | the one-piece fascia: LCD bezel and control strip; visible face on the plate |
| `knob` | +Z |  | ivory | none | 23 x 23 x 6 | yes | 2 g / 11m | visible face on the plate |
| `dial_carrier` | +Z |  | ivory | none | 24 x 32 x 2 | yes | 2 g / 11m |  |
| `key_strip` | -Z |  | ivory | none | 18.4 x 37 x 4.6 | yes | 2 g / 12m | three keys joined by two-layer webs; flanges and webs on the plate |
| `button4` | -Z |  | orange | none | 18.4 x 9 x 4.6 | yes | 1 g / 10m |  |
| `front_latch` | +Y |  | ivory | none | 32 x 30 x 2.2 | yes | 3 g / 12m |  |
| `audio_door` | +Z |  | translucent amber | none | 97.4 x 137 x 5 | yes | 40 g / 54m | one piece, translucent; 100 % infill, outer face on a smooth plate |
| `door_bezel` | +Z |  | ivory | none | 108.1 x 142.4 x 4 | yes | 7 g / 19m |  |
| `door_latch` | -Z |  | orange | from the plate only | 8.6 x 100 x 7 | yes | 2 g / 12m | arms on the plate; a little support under the nose |
| `insert_r4` | -Z |  | ivory | none | 85.4 x 137.3 x 19.8 | yes | 40 g / 1h07m | back panel on the plate |
| `insert_echo` | -Z |  | ivory | from the plate only | 85.4 x 137.3 x 19.8 | yes | 67 g / 1h45m | open back on the plate; supports stand inside the hollow under the 2 mm front skin and come out through the back |

## What the slicer said

Bambu Studio 02.09.02.62; printer `Bambu Lab X1 Carbon 0.4 nozzle`; process `0.20mm Standard @BBL X1C`; filament `Bambu PLA Basic @BBL X1C`; plate Textured PEI Plate.
47 of 47 print files sliced: 1241 g of filament in all (1198 g in the parts, 27 g in supports; the rest is the start purge), 37.9 h of machine time if every part is printed alone.

Warnings are Bambu Studio's own words. Notes are what `slice.py` noticed in the result. A part with neither is not listed.

Test pieces are sliced with supports from the plate allowed; where the slicer finds nothing to support it uses none.

| File | Warning (slicer) | Note (script) |
|---|---|---|
| `base_l` | - | 151 of the 461 layers hold only support, at heights of their own |
| `base_r` | - | 154 of the 464 layers hold only support, at heights of their own |
| `base_rail` | - | the STL is 25.64 tall but the part's last layer is at 25.40: the slicer printed nothing of it above that (it drops walls too thin to print and says nothing) |
| `sd_hatch` | - | 4 of the 55 layers hold only support, at heights of their own |
| `foot_l` | - | turned -45 degrees about Z by the arranger (its own choice of placement; the part is not tipped or scaled) |
| `foot_r` | - | turned -45 degrees about Z by the arranger (its own choice of placement; the part is not tipped or scaled) |
| `lid_audio` | - | 37 of the 329 layers hold only support, at heights of their own |
| `lid_spine` | - | 24 of the 114 layers hold only support, at heights of their own |
| `knob` | - | turned -179.9 degrees about Z by the arranger (its own choice of placement; the part is not tipped or scaled) |
| `door_latch` | - | 18 of the 53 layers hold only support, at heights of their own |
| `insert_echo` | - | 48 of the 147 layers hold only support, at heights of their own |
