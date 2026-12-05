# MW-02 physical test coupons

Print these, and pass them, before the enclosure. Nothing here has been printed or tested: every result below is
the owner's to record.

Each coupon is cut by the CAD kernel from the production parts themselves (`coupons.py`), so it predicts the
part it stands for. Files are in `manufacturing/coupons/`: one STL per piece in print orientation, one STEP per
piece, one 3MF per coupon. Material for all: the same PETG as the enclosure, 0.2 mm layers, 4 walls, 25 %
gyroid infill, unless a row says otherwise. Orientation of every piece is the same as the production part it is
cut from (`docs/tables/PRINT_TABLE.md`); the piece table in `manufacturing/coupons/README.md` repeats it.

All 40 pieces were exported from the final geometry revision and sliced in Bambu Studio without a warning:
about 450 g of filament and 22 hours of machine time if each piece is printed alone (less when plates are
shared). One export note: the kernel reported three non-manifold edges in `cpB_lid`'s mesh, where the jig cheeks
are joined to the lid slice; the slicer accepts it. Check that piece's preview before printing it.
The coupon run allowed supports from the plate on every piece. When printing, give each piece the support
setting of the production part it is cut from (`docs/tables/PRINT_TABLE.md`), so that the coupon shows what the
part will do: the rail, gibs, pawl, shutters, latch and blocker print without supports.

Equipment: caliper, kitchen scale, a luggage scale or known weights (water bottles on string do), a protractor
or a phone's level, a marker, a multimeter.

## A. Main hinge (right side)
Pieces: `cpA_base` (tower and rear wall), `cpA_rail`, `cpA_lid` (a 106 mm long slice of the lid), `cpA_barrel`,
`cpA_ear`, `cpA_pawl` (print three).
Hardware: 1 M5 x 25 button + nyloc nut; 2 M3 x 20 csk; 2 M3 x 8 button; 1 M3 x 16 csk; 1 M3 x 10 csk.
Assemble as steps 10, 11, 13, 14, 18, 19 of `ASSEMBLY.md`. Clamp `cpA_base` to the bench.

| Test | Procedure | Pass |
|---|---|---|
| A1 Detent torque | Lid slice in the 100 degree notch. Hang weights on a string 100 mm from the axis until the lid leaves the notch. Torque = mass (kg) x 0.98 N.m. Repeat at 70 degrees | 0.18 to 0.50 N.m with one pawl (computed 0.28 at friction 0.25 and a modulus of 1800 MPa) |
| A2 Detent positions | Read each click with a protractor on the lid slice | shut, 70, 85, 100, 115, each within 3 degrees |
| A3 Pawl stiffness | Press the pawl's tip down 0.5 mm with the scale (use a 0.5 mm shim as the stop) | 7 to 14 N (computed 10.1 at a modulus of 1800 MPa) |
| A4 Stop | Lid on the stop. Hang 1.6 kg at 100 mm for 60 s, then 3.2 kg once | on its stop at 115 +/- 2 degrees; no crack; no more than 1 degree of set |
| A5 Creep | Park in the 100 degree notch with 100 g at 100 mm for 72 h at room temperature, then 2 h at 45 degC (a warm car, a radiator shelf) | no movement beyond the notch's own play; A1 afterwards at least 90 % of the first reading |
| A6 Wear | 500 open and close cycles through every notch | A1 afterwards at least 80 % of the first reading; no crack in the pawl; no white stress marks |
| A7 Pivot | Mark the nyloc nut and screw before A6 | marks still aligned after A6 |
| A8 Drag | Tighten the M5 screw until the lid just stays put between notches, then repeat after 24 h | recorded only: this drag is not relied on |

Changes in the registry: `det_t` (pawl thickness) until A1 is inside the window; `hinge_mu` and `print_E` from
A1 and A3; `open_angle` stays.
Fail action: if no thickness between 2.6 and 4.0 mm gives a pawl that passes A1, A5 and A6 together, the
printed detent hinge is not proven and finding B05 stays open.

## B. Display cable through the hinge
Pieces: `cpB_rail` (with two jig cheeks), `cpB_lid` (lid heel, spine slice and two jig cheeks, one piece),
`cpB_cover`, `cpB_wedge`, `cpB_deck`, `cpB_plate`.
Hardware: 2 M5 x 25 + nuts as jig pivots; 2 M3 x 10 csk; the 300 mm display cable (and the auxiliary cable if it
will be fitted).

| Test | Procedure | Pass |
|---|---|---|
| B1 Lay-in | Lay the cable(s) in the open guide, fit the cover | no edge trapped; cable still slides by hand |
| B2 Clamps | Wedge in; `cpB_plate` screwed down on `cpB_deck`. Hang 500 g on each cable end in turn | no slip against a pen mark |
| B3 Free length | Mark as `docs/tables/CABLE.md`. Turn the jig to 0, 57.5 and 115 degrees and look through the window | never taut, never kinked; at 57.5 the bow stays clear of the chamber roof and floor |
| B4 Cycling | Check all 15 ways end to end with the multimeter. Turn the jig 0 to 115 degrees 500 times. Check again | all 15 ways still continuous; no crease, no whitening of the film |
| B5 Radius | At 0 and at 115 degrees, hold a 10 mm rod (a pen) against the inside of the cable's bend | the cable's bend is no tighter than the rod |

Changes in the registry: `ffc_free`, `ffc_clamp_angle`, `ffc_slot`, `ffc_t`. A fail at B4 or B5 reopens finding B03.

## C. Rear stabilizer (right side)
Pieces: `cpC_base` (floor slice with the rail slot and the bar seat), `cpC_rail`, `cpC_gib_o`, `cpC_gib_i`,
`cpC_bar`.
Hardware: 1 M3 x 10 csk; 3 M3 x 6 csk + 3 hex nuts; 2 M3 x 8 csk.

| Test | Procedure | Pass |
|---|---|---|
| C1 Travel | Slide stowed to deployed | 55 +/- 1 mm; clicks at both ends; computed about 8 N to pull out of a detent and about 17 N to push back into the stowed one (accept 4 to 14 N out, 8 to 25 N in); under 5 N to slide between detents |
| C2 Stop | Pull the bar with 30 N at full travel | stops on the inner gib; nothing marks |
| C3 Stiffness | Clamp `cpC_base` flat with the bar out past the bench edge. Note the bar end's height with no load, pressing it lightly down to take up the play. Hang 1.2 kg on the bar over the rail (half the heaviest machine: one rail's share) | bar end drops under 5.0 mm (computed 3.5 at a modulus of 1800 MPa) |
| C4 Strength | Hang 2.4 kg for 60 s (the whole machine on one rail) | no crack; returns to within 0.5 mm; drop under 10 mm (computed 7.0) |
| C5 Cycling | 100 deploy and stow cycles | still clicks; no gib screw has moved |

Changes in the registry: `print_E` = 1800 x 3.5 / (drop in C3, in mm); `rail_side_clr`, `rail_z_clr` if the rail
binds. A drop over 5 mm at 1.2 kg means the base's rear edge would reach the desk before the bar carried the
machine: finding B06 stays open and the rail section must grow.

## D and H. POWER / AUX wall: shutter, track, real plugs
Pieces: `cpD_base` (rear wall slice with the two rear Pi standoffs), `cpD_panel`, `cpD_track`, and three
shutters: `cpD_shutter_c02`, `_c03`, `_c04` (0.2, 0.3, 0.4 mm clearance per side).
Hardware: 4 M3 x 6 csk; the Pi; the owner's own HDMI, micro-USB and A/V plugs.

| Test | Procedure | Pass |
|---|---|---|
| D1 Clearance | Try each shutter in the groove under the track plate | pick the tightest one that slides under 6 N without binding anywhere |
| D2 Travel | Slide end to end | 61 mm; stops at both ends; clicks at both ends; cannot be lifted out |
| D3 Retention | Shake the coupon, shutter shut | stays shut |
| H1 Plugs | Rest the Pi on the two standoffs, connectors through the panel. Shutter open. Insert each plug, then all three | each seats fully and can be gripped to pull out; no plug touches its neighbour or the opening |
| H2 Misuse | With a plug in, push the shutter toward shut with 10 N | it stops on the plug; nothing is marked |

Changes in the registry: the shutter clearance; `plug_*`; `pi_jack_over`, `pi_hdmi_over`. The DATA / NETWORK
side uses the same track, shutter and detent; it is checked on the enclosure itself.

## E. Keyboard dock (left cheek)
Pieces: `cpE_base`, `cpE_latch`, `cpE_block`. Hardware: 1 M3 x 35 button + hex nut; the TH40.

| Test | Procedure | Pass |
|---|---|---|
| E1 Latch | Turn 0 to 60 degrees fifty times | stays where it is put; the nut has not moved |
| E2 Hold-down | Keyboard's left end in the pocket corner, latch shut. Feeler gauge under the arm | 0.3 to 1.0 mm over the case border; the arm touches no keycap |
| E3 Fit | Lower the keyboard's corner in | drops in under its own weight; side play under 0.7 mm |
| E4 Finger room | Lift the keyboard by the recess | one finger gets under the case edge |
| E5 Strap loop | Look at the TH40's left edge against the pocket wall | the loop clears, or note where a relief is needed |

Changes in the registry: `kb_case_h`, `kb_clr`, the rib gap, and a relief for the strap loop if E5 asks for one.

## F. Audio compartment
Pieces: `cpF_lid` (door recess slice), `cpF_door`, `cpF_window`, `cpF_bezel`, `cpF_latch`, and both inserts
whole: `cpF_insert_r4`, `cpF_insert_echo`. Hardware: 1 M3 x 10 csk; 100 mm of 1.75 mm filament; both players
with their plugs.

| Test | Procedure | Pass |
|---|---|---|
| F1 Door | Assemble as steps 26, 27 | opens to 90 degrees without binding; even gap when shut |
| F2 Latch | Shut, pull the door's free edge with 10 N; release with the thumb; 200 cycles | holds; releases at 2 to 8 N; no crack in either flexure arm |
| F3 Window | Bow the window in under the straps, take it out, put it back | no crack; no rattle |
| F4 R4 | R4 into its insert | about 1 mm play all round; every control and jack on the list in OWNER_MEASUREMENTS reachable; your plugs fit |
| F5 Echo Mini | Same | same |

Changes in the registry: the insert notches, `player_clr`, `door_pin_bore`, `latch_arm`. Insert-to-bay
retention (two lugs and a tab) is checked on the printed lid, not here.

## G. Structural joints
Pieces: `cpG_thread_block` (pilot holes 2.5 to 2.9 mm, vertical and horizontal, marked by a notch as wide as
the hole), `cpG_plate` (clearance holes and countersinks), `cpG_nut_block` (pockets 5.7, 5.9, 6.1 mm),
`cpG_floor_l` (two floor slabs either side of the seam), `cpG_keel`, `cpG_lid_tab`, `cpG_lid_pocket`.
Hardware: M3 x 8 and M3 x 10 csk; 4 M3 x 6 csk + 4 nuts; 1 M3 x 20 csk.

| Test | Procedure | Pass |
|---|---|---|
| G1 Pilot | Drive an M3 x 10 through `cpG_plate` into each pilot, vertical and horizontal | choose the largest hole in which the screw seats firmly and cannot be stripped by a short hex key held in the fingers |
| G2 Pull-out | In the chosen size, engage 4 mm of thread and hang 5 kg from the screw for 60 s | no movement |
| G3 Re-use | Remove and refit the same screw ten times | still seats firmly |
| G4 Nut pocket | Drop a nut into each pocket | choose the one it drops into without play |
| G5 Countersink | Seat a screw in `cpG_plate` | head flush within 0.2 mm |
| G6 Keel | Bolt the two floor slabs to the keel | step across the seam under 0.2 mm; slabs cannot be twisted by hand |
| G7 Lid tab | Slide the tab into the pocket, drive the screw | gap at the seam under 0.2 mm |

Changes in the registry: `m3_pilot`, `nut_slot_clr`, `m3_csk_d`, the lid tab's clearance.
