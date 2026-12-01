# Test coupon files

Cut by the kernel from geometry revision `05d2636b0e` (`coupons.py`). Procedures: `docs/COUPONS.md`.

`<piece>.stl` is in print orientation with its lowest corner at the origin. `step/` has the exact geometry in the assembly frame;
`coupon_<x>.3mf` has all pieces of a coupon together, also in the assembly frame.

## Coupon A: Main hinge: pivot, detent pawl, stop rib, tower and ear fixings (right side)

Hardware: 1 x M5 x 25 button + nyloc nut; 2 x M3 x 20 csk (ear); 2 x M3 x 8 button (barrel); 1 x M3 x 16 csk (rail, from below); 1 x M3 x 10 csk (pawl)

| Piece | Cut from | Up on the plate | Size on the plate (mm) | Fits the plate |
|---|---|---|---|---|
| `cpA_base` | base | +Z | 88 x 33 x 36 | yes |
| `cpA_rail` | base_rail | +Z | 62.2 x 16.8 x 11 | yes |
| `cpA_lid` | lid_audio | -Z | 88 x 105 x 29 | yes |
| `cpA_barrel` | hinge_barrel_r | -X | 19.05 x 18 x 44 | yes |
| `cpA_ear` | hinge_ear_r | +X | 15.8 x 32.5 x 5.6 | yes |
| `cpA_pawl` | hinge_pawl_r | +Z | 31.7 x 8 x 4.7 | yes |

## Coupon B: Display cable through the hinge: guide, cover, lid window, wedge clamp, deck clamp

Hardware: 2 x M5 x 25 + nuts as pivots (the product's own); 2 x M3 x 10 csk; the 300 mm display cable

| Piece | Cut from | Up on the plate | Size on the plate (mm) | Fits the plate |
|---|---|---|---|---|
| `cpB_rail` | base_rail | +Z | 53.2 x 18 x 28 | yes |
| `cpB_lid` | lid_display | -Z | 62 x 47 x 29 | yes |
| `cpB_cover` | ffc_cover | +Z | 34 x 11.28 x 14.28 | yes |
| `cpB_wedge` | ffc_clamp | -Z | 21 x 8 x 6.12 | yes |
| `cpB_deck` | deck_pi | -Z | 35.7 x 48 x 21.8 | yes |
| `cpB_plate` | name_plate | -Z | 40 x 54 x 8 | yes |

## Coupon C: Rear stabilizer: rail, gibs, floor slot, detent, stop, bar joint (right side)

Hardware: 1 x M3 x 10 csk; 3 x M3 x 6 csk + 3 hex nuts; 2 x M3 x 8 csk

| Piece | Cut from | Up on the plate | Size on the plate (mm) | Fits the plate |
|---|---|---|---|---|
| `cpC_base` | base_plinth, base_stripe | +Z | 41 x 95 x 8 | yes |
| `cpC_bar` | rear_bar | +Z | 35 x 8 x 9.8 | yes |
| `cpC_rail` | rail_r | -Z | 17.7 x 136 x 6.2 | yes |
| `cpC_gib_o` | rail_gib_ro | +Z | 9 x 78.5 x 4.6 | yes |
| `cpC_gib_i` | rail_gib_ri | +Z | 9.7 x 68.2 x 4.6 | yes |

## Coupon D: POWER / AUX wall: track, shutter at 0.2 / 0.3 / 0.4 mm clearance per side, stops, detent; real plugs (coupon H)

Hardware: 4 x M3 x 6 csk; the Pi itself and the owner's own HDMI, micro-USB and A/V plugs

| Piece | Cut from | Up on the plate | Size on the plate (mm) | Fits the plate |
|---|---|---|---|---|
| `cpD_base` | base, base_plinth, base_stripe | +Z | 166 x 33 x 30 | yes |
| `cpD_panel` | io_rear | +Y | 66.4 x 24.1 x 10 | yes |
| `cpD_track` | track_rear | +Y | 141.6 x 25 x 2 | yes |
| `cpD_shutter_c02` | shutter_rear | +Y | 62 x 23.4 x 4.6 | yes |
| `cpD_shutter_c03` | shutter_rear_c03 | +Y | 62 x 23.4 x 4.4 | yes |
| `cpD_shutter_c04` | shutter_rear_c04 | +Y | 62 x 23.4 x 4.2 | yes |

## Coupon E: Keyboard dock: latch, finger recess, pocket corner and ribs (left cheek)

Hardware: 1 x M3 x 35 button + hex nut; the TH40 itself

| Piece | Cut from | Up on the plate | Size on the plate (mm) | Fits the plate |
|---|---|---|---|---|
| `cpE_base` | base, base_plinth, base_stripe | +Z | 46 x 72 x 40 | yes |
| `cpE_latch` | kb_latch_l | -Z | 20.5 x 12 x 32 | yes |
| `cpE_block` | kb_block_l | +Z | 18.5 x 11 x 4.1 | yes |

## Coupon F: Audio compartment: door hinge, latch, window straps; both inserts whole, for the players' fit

Hardware: 1 x M3 x 10 csk; 100 mm of 1.75 mm filament; the R4 and the Echo Mini with their plugs

| Piece | Cut from | Up on the plate | Size on the plate (mm) | Fits the plate |
|---|---|---|---|---|
| `cpF_lid` | lid_audio | -Z | 115.4 x 100 x 11.5 | yes |
| `cpF_door` | audio_door | +Z | 97.4 x 92 x 4.2 | yes |
| `cpF_window` | door_window | +Z | 84 x 83.5 x 3.78 | yes |
| `cpF_bezel` | door_bezel | +Z | 108.1 x 94.7 x 4 | yes |
| `cpF_latch` | door_latch | -Z | 8.6 x 100 x 7 | yes |
| `cpF_insert_r4` | insert_r4 | -Z | 85.4 x 137.3 x 19.8 | yes |
| `cpF_insert_echo` | insert_echo | -Z | 85.4 x 137.3 x 19.8 | yes |

## Coupon G: Structural joints: thread-forming pilots, nut pockets, countersinks; keel joint across the base seam; lid seam tab

Hardware: M3 x 8 and M3 x 10 csk for the pilots; 4 x M3 x 6 csk + 4 hex nuts for the keel; 1 x M3 x 20 csk for the lid tab

| Piece | Cut from | Up on the plate | Size on the plate (mm) | Fits the plate |
|---|---|---|---|---|
| `cpG_thread_block` | cpG_thread_block | +Z | 70 x 24 x 12 | yes |
| `cpG_plate` | cpG_plate | +Z | 70 x 24 x 3 | yes |
| `cpG_nut_block` | cpG_nut_block | +Z | 70 x 18 x 6 | yes |
| `cpG_floor_l` | base_plinth | +Z | 21.9 x 63 x 3 | yes |
| `cpG_keel` | base_keel | +Z | 20 x 60 x 6 | yes |
| `cpG_lid_tab` | lid_display | -Z | 27.6 x 36 x 30 | yes |
| `cpG_lid_pocket` | lid_audio | -Z | 23.4 x 36 x 30 | yes |
