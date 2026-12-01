# Test coupon files

Cut by the kernel from geometry revision `103129711e` (`coupons.py`). Procedures: `docs/TESTS.md`.

`<piece>.stl` is in print orientation with its lowest corner at the origin. `step/` has the exact geometry in the assembly frame;
`coupon_<x>.3mf` has all pieces of a coupon together, also in the assembly frame.

## Coupon T1: Hinge and display cable: pivot, detent pawl, stop, ear fixing, cable guide and cover (left end, with a jig cheek as the second pivot)

Hardware: 2 x M5 x 25 button + nyloc nuts (the product's own); 2 x M3 x 20 csk (ear); 3 x M3 x 20 button (barrel, spine); 1 x M3 x 16 csk (rail); 3 x M3 x 10 csk (pawl, cover); the display cable

| Piece | Cut from | Up on the plate | Size on the plate (mm) | Fits the plate |
|---|---|---|---|---|
| `cpT1_base` | base, base_plinth, base_stripe | +Z | 132 x 33 x 56 | yes |
| `cpT1_rail` | base_rail | +Z | 109.8 x 18 x 28 | yes |
| `cpT1_lid` | lid_display | -Z | 140 x 53 x 29 | yes |
| `cpT1_spine` | lid_spine | +Y | 61.8 x 16 x 18 | yes |
| `cpT1_barrel_real` | hinge_barrel_l | +X | 18.97 x 18 x 44 | yes |
| `cpT1_ear_real` | hinge_ear_l | +X | 15.8 x 32.5 x 5.6 | yes |
| `cpT1_pawl_real` | hinge_pawl_l | +Z | 31.7 x 8 x 4.7 | yes |
| `cpT1_cover_real` | ffc_cover | +Z | 34 x 11.28 x 14.28 | yes |

## Coupon T2: Screw joints: M3 pilot holes 2.5 to 2.9 (upright and lying), hex nut pockets 5.7 / 5.9 / 6.1, insert holes 3.9 / 4.0 / 4.1

Hardware: a few M3 x 10 screws, three M3 hex nuts and three M3 heat-set inserts

| Piece | Cut from | Up on the plate | Size on the plate (mm) | Fits the plate |
|---|---|---|---|---|
| `cpT2_thread_block` | cpT2_thread_block | +Z | 100 x 24 x 12 | yes |
| `cpT2_nut_block` | cpT2_nut_block | +Z | 70 x 18 x 6 | yes |

## Coupon T3: Stabilizer slide: rail in its guide and floor slot, click at stowed and deployed, stop, bar joint (right side)

Hardware: 2 x M3 x 10 csk; 3 x M3 x 6 csk + 3 hex nuts; 2 x M3 x 8 csk

| Piece | Cut from | Up on the plate | Size on the plate (mm) | Fits the plate |
|---|---|---|---|---|
| `cpT3_floor` | base_plinth, base_stripe | +Z | 41 x 153 x 8 | yes |
| `cpT3_bar` | rear_bar | +Z | 35 x 8 x 9.8 | yes |
| `cpT3_rail_real` | rail_r | -Z | 17.7 x 136 x 6.2 | yes |
| `cpT3_guide_real` | rail_guide_r | +Z | 31.3 x 136.5 x 4.6 | yes |
