# MW-02 assembly procedure

Status: written from the CAD. The order was reasoned from the geometry so that every screw can be reached
with a 2 mm hex key at the step where it is driven; that reasoning was not checked by a tool-access
simulation, and the procedure has not been carried out on printed parts. Expect to correct it at the first build.

Fastener names in `code` are the ids in `BOM.csv` / `scripts/meta.json`; `docs/tables/FASTENERS.md` lists
each with its position. Two joint types only:
- **P**: an M3 screw cuts its own thread in a printed 2.7 mm pilot hole. Drive each P screw once into its
  bare part before assembly, back it out, then assemble. Stop when the head seats: 0.4 N.m is plenty. Do
  not power-drive.
- **N**: an M3 screw runs into a steel hex nut that sits in a printed pocket or slot.

Tools: 2 mm and 3 mm hex keys, 5.5 mm and 8 mm spanners or pliers, tweezers, a 2.0 mm drill bit held in the
fingers, a fine marker, a steel rule, side cutters, a deburring knife.

## 0. Prepare the printed parts

| Check | Parts | How |
|---|---|---|
| Remove support | both base halves (under the rear bar seat, the cartridge doorway), lid parts, `sd_hatch`, `ffc_cover`, `door_latch` | fingers, knife; smooth the curved underside of `ffc_cover` (the cable bears on it) |
| Clear holes | every 3.4 mm clearance hole | an M3 screw must drop through |
| Pin bores | `audio_door`, the three knuckles on `lid_audio` | turn the 2.0 mm bit through by hand; the filament must slide freely |
| Nuts | keel, gibs, SD hatch boss, keyboard blockers, hinge towers | each nut must drop into its pocket; trim elephant's foot if it does not |
| Sliding fits | rails in the floor slots, shutters in their grooves, cartridge in the bay, keyboard latches in their bores | each must move under its own weight or with a light push |
| Detent pawls | `hinge_pawl_l`, `hinge_pawl_r` | flat, no stringing on the tip |

Print the coupons and pass them first (`COUPONS.md`). Do not print the enclosure before that.

## 1. Base shell

1. **Keel.** Lay `base_keel` on the bench, pegs up. Drop ten M3 hex nuts into its ten pockets. Set the left
   and right base halves down onto it; two pegs locate each half. From inside (keyboard pocket floor and
   bank bay floor) drive ten M3 x 6 countersunk screws `keel1` to `keel10`.
   *Inspect:* the seam is closed along its length, heads are flush.
2. **Stabilizer rails.** Turn the base over. Lay `rail_l` and `rail_r` into their floor slots, flange into
   the slot, stop lug toward the front and toward the middle of the machine. Put a nut into the top
   pocket of each gib marked N below and set the four gib strips beside the rail webs.

   | Gib | Front fixing | Rear fixing |
   |---|---|---|
   | `rail_gib_lo` (left outer) | `gib_l1` P, M3 x 10 from below | `gib_l2` P, M3 x 10 from below |
   | `rail_gib_li` (left inner, with the detent finger) | `gib_l3` N, M3 x 6 from the Pi bay floor | `gib_l4` P, M3 x 10 from below |
   | `rail_gib_ro` (right outer) | `gib_r1` P, M3 x 10 from below | `gib_r2` N, M3 x 6 from the bank bay floor |
   | `rail_gib_ri` (right inner, with the detent finger) | `gib_r3` N, M3 x 6 from the bank bay floor | `gib_r4` N, M3 x 6 from the bank bay floor |

   Drive the P screws now. Tape the N gibs in place, stand the base right way up on two books and drive the
   N screws from inside.
   *Inspect:* each rail slides its full 55 mm, clicks at both ends, and stops against the inner gib.
   *Risk:* a gib screw overtightened into the 3 mm floor pulls its nut through. Stop at head-flush.
3. **Rear bar.** Pull both rails out. Lower `rear_bar` onto the rail ends and drive four M3 x 8 countersunk
   screws `bar_l1`, `bar_l2`, `bar_r1`, `bar_r2` down through the bar's two bosses into the rails. Press
   `accent_bar` into its groove (cosmetic; a drop of glue if it is loose).
4. **Feet.** `foot_l`, `foot_r`: one M3 x 8 button screw each, from below.
5. **Keyboard latches.** With the bar pulled out: drop `kb_latch_l` into its bore from above, arm over the
   keyboard pocket. From below, put a nut in `kb_block_l`'s pocket and fit the blocker onto the end of the
   shaft, arm pointing the same way as the latch arm. One M3 x 35 button screw `kblatch_l` from the top.
   Tighten until the latch turns stiffly and stays where it is put. Same on the right.
   *Inspect:* with the bar pushed home the latch cannot be turned open; with the bar out it turns 60 degrees.
6. **Power dock.** Press the internal lead's USB-A plug into `usb_dock` (it snaps under two nibs), lead out
   through the slot. Set the dock on the floor against the bay partition, shell through the partition, and
   drive `usbdock` (M3 x 8 countersunk) from below. Lay the lead through the notch into the POWER/AUX garage.
7. **Raspberry Pi.** Slide `io_side` and `io_rear` down into their slots. The Pi's connectors reach 1.5 mm into
   both panels, so it does not drop straight in: hold it tilted, rear edge down, about 2 mm to the right of
   its place, and enter the HDMI, micro-USB and A/V connectors into `io_rear` (those openings are plug-sized
   and generous); lay it flat on the standoffs; then slide it left until the USB and Ethernet shells are in
   `io_side` and the board's holes are over the standoffs. Nothing holds it yet: the deck's pegs do (step 9).
   Fit the display cable to the Pi's DISPLAY socket now (lift the latch, cable
   in square, press the latch): this is the last moment the socket can be reached by hand. If the control
   electronics are fitted, push the ten female jumper leads onto the header pins listed in `ELECTRICAL.md`
   now as well. Plug the internal lead's micro-USB into the Pi (or hang it on the two prongs on `io_rear`).
8. **Shutters.** Lay `shutter_rear` in its groove from outside, grip outward. Cover it with `track_rear`
   and drive `trk_rl1`, `trk_rl2`, `trk_rr1`, `trk_rr2` (M3 x 6 countersunk). Same on the left face with
   `shutter_side`, `track_side`, `trk_sf1`, `trk_sf2`, `trk_sr1`, `trk_sr2`.
   *Inspect:* each shutter runs end to end, stops at both ends, clicks at both ends, cannot be lifted out.
9. **Decks.** `deck_pi`: lead the display cable (and the ten jumper leads) up through the opening in the
   deck, tip the deck front edge down, push its two front tongues into the slots in the divider wall, and
   lower the rear edge. The four posts under it come down onto the Pi's four hole pads and their pegs enter
   the holes. `deck_bank` the same way.
   *Inspect:* the Pi cannot be lifted or slid; nothing is pinched under a post.
10. **Rear rail.** Lower `base_rail` onto the rear wall, its notches over the decks' rear tongues, cable
    guide up. `rail1` (M3 x 16 countersunk) from above at the left end. Pull the rear bar out, tip the base
    onto its front edge, and drive `rail2`, `rail3`, `rail4` (M3 x 35 countersunk) up through the ceiling of
    the bar's seat.
11. **Detent pawls.** Drop `hinge_pawl_l` and `hinge_pawl_r` into their pockets in the rail's top, tip
    toward the outside of the machine, and drive `pawl_l`, `pawl_r` (M3 x 10 countersunk).
    *Inspect:* each tip stands 1.5 mm above the rail and springs back when pressed down.

## 2. Lid shell

12. **Lid halves.** Both halves back-down on a cloth. Slide `lid_audio` onto the two tabs of `lid_display`.
    `lidseam1`, `lidseam2` (M3 x 20 countersunk) through the floor of the door recess.
13. **Spine and barrels.** Seat `hinge_barrel_l`, `lid_spine`, `hinge_barrel_r` against the lid's rear face.
    `sp1` to `sp4` (M3 x 20 button) from inside the display cavity and the strip pocket, `sp5` to `sp7`
    (M3 x 8 button) from inside the plug well.
14. **Hinge ears.** Push `hinge_ear_l` and `hinge_ear_r` into their pockets from behind. `ear_l1`, `ear_l2`,
    `ear_r1`, `ear_r2` (M3 x 20 countersunk) from the lid's side faces.
15. **Clasp.** `front_latch` to the lid's front skirt: `clasp1`, `clasp2` (M3 x 6 button) with a nut each,
    held from inside the skirt.

## 3. Cables through the hinge, and joining the clamshell

16. **Mark the cables.** On the display cable, measure from the edge of the stiffener at the base (Pi) end
    and make a fine mark at the distance in the row "MARK" of `docs/tables/CABLE.md`. Same for the
    auxiliary cable, if fitted, measuring from the stiffener at its breakout-board end, with its own figure.
17. **Lay the cables in the guide.** Display cable below, auxiliary above. Run them back across the deck,
    up the open guide in `base_rail`: round the bend, up the rear blade to the lips. Fit `ffc_cover`:
    `ffccover1`, `ffccover2` (M3 x 10 countersunk). The cables must still slide.
    *Risk:* a cable edge trapped under a cover ear. Check both edges are in the slot before tightening.
18. **Hinge nuts.** Put an M5 nyloc nut into the pocket in each tower's inner leaf (a dab of grease holds it).
19. **Lid on.** Hold the lid open at about its stop angle behind the base. Feed both cable ends forward
    through the window in the spine, the chamber and the clamp seat into the display cavity. Lower the lid
    so the ears enter the tower slots and the cable post enters the spine window. Push the two M5 x 25
    screws `hinge_l`, `hinge_r` through from outside into the nuts. Tighten until the lid moves with a light,
    even drag, no more: the pawls hold the lid, the screws only pivot it.
    *Inspect:* the lid clicks at shut, 70, 85, 100 and 115 degrees and rests on its stop rib at 115.
20. **Lid clamp.** With the lid on its stop, draw each cable through until its mark is level with the mouth
    of the clamp seat (where the seat opens into the display cavity), then push `ffc_clamp` (the wedge) into
    the seat from the display cavity until it is tight.
    *Inspect:* open and close the lid slowly five times and watch the cable through the spine window: it
    must bow smoothly, never kink, and never be pulled tight.

## 4. Lid contents

21. **Control strip** (optional electronics; see `ELECTRICAL.md`). Board onto its two posts with `board1`,
    `board2` (M3 x 8 button); encoder on `dial_carrier`, carrier onto its posts with `dial1`, `dial2` (M3 x 8
    countersunk); auxiliary cable into the breakout. Lay the four key caps on the switches. Fit
    `strip_plate` over them with `strip1` to `strip4` (M3 x 8 countersunk). Press `knob` onto the shaft, its
    flat to the shaft's flat; if it will not go on by hand, ream the bore with a 6 mm drill held in the fingers.
    *Without electronics:* put `optional_ctrl_blank` on the two board posts in place of the board (same two
    screws, pads toward the keys), and drop `optional_dial_pin` into the cavity, shaft toward the front, before
    the dial carrier goes over its neck; the knob then presses onto the pin. Everything else is the same.
22. **Display.** Panel face-down on a cloth: `lcd_bar_l` and `lcd_bar_r` onto the four corner pillars with the
    four M2.5 screws from the panel's kit (`lcd_l1`, `lcd_l2`, `lcd_r1`, `lcd_r2`). Plug the display cable
    into the panel. Fold the cable as creased (one 45 degree fold) and lower the panel into the cavity.
    `lcdlid_l1`, `lcdlid_l2`, `lcdlid_r1`, `lcdlid_r2` (M3 x 8 countersunk) from the front into the lid bosses.
    *Inspect:* the glass stands just behind the bezel plane and nothing presses on it.
23. **Bezel.** `lcd_bezel` with `bezel1` to `bezel4` (M3 x 8 countersunk).

## 5. Deck and name plate

24. Lay both cables flat on `deck_pi`. Display cable: one 45 degree fold, then left and down through the
    deck opening (already plugged in at step 7). Auxiliary cable: one 45 degree fold, then right into the
    breakout board, which sits in its fenced seat on `deck_bank`. Solder or plug the ten jumper leads to the
    breakout.
25. Lower `name_plate` over everything. `plate1`, `plate2` (M3 x 16 countersunk) into `deck_pi`; `plate3`,
    `plate4` (M3 x 10 countersunk) into `deck_bank`. Its rib now holds both cables to the deck.
    *Inspect:* tug each cable gently at the hinge: it must not slide.

## 6. Audio compartment

26. **Door.** Bow `door_window` and tuck its four corners under the four straps on the back of
    `audio_door`. Seat `door_latch` in its pockets in the lid. Offer the door up to the lid's three
    knuckles and push a 145 mm length of 1.75 mm filament through all five knuckles from the lid's front
    edge. Bend the last 3 mm over into the recess (warm it with a lighter held well away, or just kink it).
27. **Door bezel.** Rails into their two sockets, stile over the latch. `dbezel1`, `dbezel2` (M3 x 10
    countersunk).
    *Inspect:* the door opens to 90 degrees; the latch snaps over the door's edge and releases when the
    orange pad is drawn toward the control strip.
28. **Insert.** Hook the two lugs of `insert_r4` (or `insert_echo`) into the hinge-side wall and click the
    sprung tab into the far wall. Player in, door shut.

## 7. Finish

29. **microSD.** Card into the Pi from below; `sd_hatch` with `sdhatch` (M3 x 10 countersunk) into its nut.
30. **Cartridge.** Short lead from the bank into the socket clipped in `bank_carrier`; bank in the carrier;
    slide the cartridge in until its tab drops over the bump on the bay floor.
31. **Keyboard.** Bar out, latches open, keyboard in, latches shut, bar home.
32. **Final inspection** before power: lid sweeps freely to its stop with every cable in view moving as in
    step 20; both shutters, the bar, the cartridge, the door and both latches work; nothing rattles.
33. **First power-up:** follow tests EL1 to EL7 in `ELECTRICAL.md` in order.
