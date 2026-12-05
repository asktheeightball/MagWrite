# MW-02 assembly

> **Superseded.** This page describes the earlier design. The current build guide is `BUILD_GUIDE.md`; where the two differ, the guide is right.

Status: nothing has been printed or assembled yet. This procedure is written from the CAD model. The order was checked against
the fastener table so that every screw can be reached with a hex key at the step where it is driven, but that is reasoning on
paper, not a build. Expect to correct it the first time through.

![Exploded assembly](../renders/final/22_exploded.png)

There are 68 screws and one filament pin. Names in `code` are the ids in `tables/FASTENERS.md`, which gives each one's size,
position and direction; `BOM.csv` has the quantities to buy. Three joint types:

- **P**: an M3 screw cuts its own thread in a printed 2.7 mm pilot hole. Drive each P screw once into its bare part, back it
  out, then assemble. Stop when the head seats. Do not power-drive: the parts are PLA, which is more brittle than
  PETG, so every screw in this build is driven by hand.
- **N**: an M3 screw runs into a steel hex nut that sits in a printed pocket or slot.
- **I**: an M3 screw runs into a brass heat-set insert. Used on the 18 joints that are opened in service: LCD bezel
  (`bezel1` to `bezel4`), name plate (`plate1`, `plate2`), cable guide cover (`ffccover1`, `ffccover2`), door bezel
  (`dbezel1`, `dbezel2`), control board (`board1`, `board2`), hinge pawls (`pawl_l`, `pawl_r`) and the four shutter track
  plates (`trk_*`). Set every insert before assembly starts: soldering iron at about 220 degC (the parts are PLA) with an insert tip, melt the
  insert in until it is nearly flush, then press it flush with something flat and let it cool. The hole is 4.0 mm. Eleven are
  the 5.7 mm long type; seven are the 3.0 mm short type (cable guide cover, `plate2`, track plates), where the plastic behind
  is thin. `docs/tables/FASTENERS.md` says which is which.

![Every screw and nut, printed parts hidden](../renders/final/21_fasteners.png)

Tools: soldering iron with an M3 insert tip, 2 mm hex key (all M3 screws), 3 mm hex key (the two M5 hinge screws), small pliers (clasp nuts), tweezers, 2.0 mm and 2.5
mm drill bits held in the fingers, a fine marker, a steel rule, side cutters, a knife, a little grease.

## Prepare the printed parts

Print and pass the three test pieces first (T1 hinge and cable, T2 screws and nuts, T3 stabilizer slide: `TESTS.md`), and take
the measurements in `OWNER_MEASUREMENTS.md` before printing the parts that depend on them.

| Check | Parts | How |
|---|---|---|
| Remove support | `base_l`, `base_r`, `lid_display`, `lid_audio`, `lid_spine`, `sd_hatch`, `ffc_cover`, `door_latch`, `insert_echo` | fingers and knife. Smooth the curved underside of `ffc_cover`: the cable bears on it |
| Clear holes | every 3.4 mm clearance hole | an M3 screw must drop through |
| Pilot holes | every 2.7 mm pilot | run the screw in once and back out. Ease a tight hole that printed lying down with the 2.5 mm bit |
| Nut pockets | keel (6), rail guides (1 left, 3 right), SD hatch boss (1), hinge towers (2 x M5) | each nut goes in with a push; trim the first-layer flare if not |
| Pin bores | `audio_door`, the three knuckles on `lid_audio` | 2.0 mm bit through by hand; 1.75 mm filament must slide freely |
| Sliding fits | rails in slots and guides, shutters, bank tray, turn buttons on their bosses | each moves under its own weight or with a light push |
| Thin features | pawls, LCD pegs, turn-button spigots, cable guide blades, door latch arms, key strip webs, insert and tray tabs | whole, no stringing, no cracks (list in `PRINTING.md`). PLA is brittle: handle them with care |

## Base

![Internal layout: lid, decks, name plate and keyboard hidden](../renders/final/18_internal_layout.png)

1. **Keel.** Lay `base_keel` on the bench, pegs up, with six M3 hex nuts in its six pockets. Set the two base halves down onto
   it; two pegs locate each half. From inside (keyboard pocket floor and bank bay floor) drive six M3 x 6 countersunk screws
   `keel1` to `keel6`. *Check:* seam closed along its length, heads flush.
2. **Stabilizer rails and guides.** Turn the base over. Lay `rail_l` and `rail_r` in their floor slots, flange into the slot,
   stop lug at the front end and on the side toward the middle of the machine. Each rail gets one U-shaped guide. Press a nut
   into each pocket in the guide's top face (the face against the base) with a dab of grease, then lower the guide over the
   rail: a leg each side of the web, cross tie ahead of the rail's front end, the leg with the detent finger toward the middle
   of the machine.

   | Guide | From below, type P, M3 x 10 countersunk | From inside, type N, M3 x 6 countersunk |
   |---|---|---|
   | `rail_guide_l` | `gib_l1`, `gib_l2`, `gib_l4`, `gib_l5` | `gib_l3`, through the Pi bay floor |
   | `rail_guide_r` | `gib_r1`, `gib_r5` | `gib_r2`, `gib_r3`, `gib_r4`, through the bank bay floor |

   Drive the P screws. The right guide then hangs on its two outer-leg screws only, so tape its inner leg down. Stand the base
   the right way up on two books and drive the N screws from inside, to head-flush and no further: the floor under them is 3 mm.
   *Check:* each rail slides its full 55 mm with one finger, clicks at both ends, stops hard when pulled out.

   ![Stabilizer stowed](../renders/final/16_bar_stowed.png) ![Stabilizer deployed](../renders/final/17_bar_deployed.png)
3. **Rear bar.** Pull both rails out. Lower `rear_bar` onto the rail ends and drive four M3 x 8 countersunk screws `bar_l1`,
   `bar_l2`, `bar_r1`, `bar_r2` down through the bar's bosses into the rails. Press `accent_bar` into its groove (cosmetic; a
   drop of glue if loose).
4. **Feet.** `foot_l`, `foot_r`: one M3 x 8 button-head screw each, from below.
5. **Keyboard turn buttons.** Drop `kb_latch_l` over the boss in the well of the left cheek, arm toward the keyboard pocket.
   Drive `kbbtn_l` (M3 x 16 button head) down the middle of the boss and tighten it fully: it clamps the top of the boss, not
   the button, so the button must still turn freely. Same on the right (`kb_latch_r`, `kbbtn_r`). *Check:* each button turns
   with a finger and cannot be lifted off. *Risk:* the top 2.5 mm of the boss is a thin spigot; drive slowly by hand. If it
   crushes, the button settles 0.3 mm onto the boss shoulder and works as a plain friction button: tighten until it turns
   stiffly.
6. **Raspberry Pi.** Slide an M3 nut into the slot in the rear face of the SD hatch boss on the floor (grease keeps it there).
   Slide `io_side` and `io_rear` down into their slots. The Pi's connectors reach 1.5 mm into both panels, so hold it tilted,
   rear edge down, about 2 mm to the right of its place, and enter the HDMI, micro-USB and A/V connectors into `io_rear`; lay it
   flat on the standoffs; slide it left until the USB and Ethernet shells are in `io_side`. Nothing holds it until the deck is
   on (step 9). Fit the display cable to the Pi's DISPLAY socket now: this is the last moment the socket can be reached by hand.
   If the control electronics are fitted, push the ten jumper leads onto the header pins listed in `ELECTRICAL.md` as well.
7. **Bank lead.** Thread the lead's right-angle micro-USB end from the bank bay through the notch in the bay partition, across
   behind the card and cable zone and through the small window into the POWER/AUX garage behind `io_rear`, and plug it into the
   Pi, reaching in through the open rear face. Leave the bank end in the bank bay with its plug at the bay mouth. The window is
   8.6 x 16 mm (about 13 mm of that height is clear of the lead-park prong): try your plug through it first.
8. **Shutters.** Lay `shutter_rear` in its groove from outside, grip outward. Cover it with `track_rear` and drive `trk_rl1`,
   `trk_rr1` (M3 x 6 countersunk, one per ear). Same on the left face with `shutter_side`, `track_side`, `trk_sf1`, `trk_sr1`.
   These four have 4 mm of thread: stop as soon as the head seats. *Check:* each shutter runs end to end with a light drag,
   clicks at both ends, cannot be lifted out.

   ![Both shutters open](../renders/final/14_shutters_open.png)
9. **Decks.** `deck_pi`: lead the display cable (and the jumper leads) up through the opening in the deck, tip the deck front
   edge down, push its two front tongues into the slots in the divider wall, and lower the rear edge. Its four posts land on the
   Pi's hole pads and their pegs enter the holes. `deck_bank` the same way. *Check:* the Pi cannot be lifted or slid; nothing is
   pinched; the bank lead is free.
10. **Rear rail.** Lower `base_rail` onto the rear wall, its notches over the decks' rear tongues, cable guide up. `rail1` (M3 x
    16 countersunk) from above at the left end. Pull the rear bar out, tip the base onto its front edge, and drive `rail2`,
    `rail3`, `rail4` (M3 x 40 countersunk) up through the ceiling of the bar's seat.
11. **Detent pawls.** Drop `hinge_pawl_l` and `hinge_pawl_r` into their pockets in the rail's top, tip toward the outside of the
    machine, and drive `pawl_l`, `pawl_r` (M3 x 10 countersunk). *Check:* each tip stands above the rail and springs back when
    pressed down.

## Lid shell

12. **Lid halves.** Both halves back-down on a cloth. Slide `lid_audio` onto the two tabs of `lid_display`. `lidseam1`,
    `lidseam2` (M3 x 20 countersunk) through the floor of the door recess.
13. **Spine and barrels.** Seat `hinge_barrel_l`, `lid_spine`, `hinge_barrel_r` against the lid's rear face. `sp1` to `sp3` (M3
    x 20 button head) from inside the display cavity, `sp4` from inside the strip pocket, `sp5` to `sp7` (M3 x 8 button head)
    from inside the audio bay through the plug well. All seven point toward the hinge: put the long arm of the key in the screw.
    They cannot be reached once the lid is filled.
14. **Hinge ears.** Push `hinge_ear_l` and `hinge_ear_r` into their pockets from behind. `ear_l1`, `ear_l2`, `ear_r1`, `ear_r2`
    (M3 x 20 countersunk) from the lid's side faces.
15. **Clasp.** `front_latch` to the lid's front skirt: `clasp1`, `clasp2` (M3 x 6 button head), a nut each, held from inside the
    skirt.

## Cables through the hinge, and joining the two halves

16. **Mark the cables.** On the display cable, measure from the edge of the stiffener at the base (Pi) end and make a fine mark
    at the "MARK" distance in `tables/CABLE.md` (120 mm at this revision). Same for the auxiliary cable, from the
    stiffener at its breakout-board end (106 mm).
17. **Lay the cables in the guide.** Display cable below, auxiliary above. Run them back across the deck and up the open guide
    in `base_rail`: round the bend, up the rear blade to the lips. They are laid in, never threaded: a stiffened end does not go
    round the bend. Fit `ffc_cover` with `ffccover1`, `ffccover2` (M3 x 10 countersunk). *Check:* both cable edges are in the
    slot, not under a cover ear, and the cables still slide.

    ![Display cable through the hinge (lid at 60, shells cut away)](../renders/final/20_cable_detail.png)
18. **Hinge nuts.** An M5 nyloc nut into the pocket in each tower's inner leaf (a dab of grease holds it).
19. **Lid on.** Hold the lid open at about its stop angle behind the base. Feed both cable ends forward through the window in
    the spine, the chamber and the clamp seat into the display cavity. Lower the lid so the ears enter the tower slots and the
    cable post enters the spine window. Push the two M5 x 25 button-head screws `hinge_l`, `hinge_r` through from outside into
    the nuts. Tighten until the lid moves with a light, even drag, no more: the pawls hold the lid, the screws only pivot it.
    *Check:* the lid clicks at shut, 70, 85, 100 and 115 degrees and rests on its stop rib at 115.

    ![Main hinge, left end: tower, ear, barrel, pawl (lid at 100)](../renders/final/19_hinge_detail.png)
20. **Lid anchor.** With the lid on its stop, draw each cable through until its mark is level with the mouth of the seat
    (where the passage from the hinge opens into the display cavity), then tape both cables down flat on the lid's inner back
    wall just inside the cavity with a 20 mm strip of polyimide or cloth tape, pressed down hard. There is no printed wedge
    any more. *Check:* open and close the lid slowly five times, watching the cable through the spine window: it must bow
    smoothly, never kink, never be pulled tight.

    ![Section with the lid on its stop (cable guide)](../renders/final/25c_section_hinge_open.png)

## Lid contents

![Section through the LCD and the Pi](../renders/final/25a_section_centre.png)

21. **Control strip** (wire the board first; see `ELECTRICAL.md`). Board onto its two posts with `board1`, `board2` (M3 x 8
    button head); encoder on `dial_carrier`, carrier onto its posts with `dial1`, `dial2` (M3 x 8 countersunk); auxiliary cable
    across behind where the panel will sit and into the breakout. Lay `key_strip` (the three ivory keys in one piece) and the orange `button4` on the
    switches. Do not flex the strip: its thin webs are the part most likely to crack in PLA. The strip plate is now the right-hand end of the one-piece fascia `lcd_bezel`, which goes on at step 23;
    until then the keys only rest in place, so keep the lid leaning back. Press `knob` onto the shaft, flat to flat; ream its bore with a 6 mm
    drill in the fingers if it is too tight.
22. **Display.** No screws hold the panel. Plug the display cable into it and fold the cable as creased (one 45 degree fold) so
    it lies flat behind the panel. Lower the panel from the front onto the four posts on the lid's back wall: the 1.9 mm peg on
    each post enters the threaded hole of one corner pillar. Hold it there until the bezel is on; tipping the machine back so
    the open lid lies on a stack of books makes this easier. *Risk:* the pegs are thin and PLA is brittle. Lower the panel square onto all four; do
    not lever it.
23. **Fascia.** `lcd_bezel` (LCD bezel and control strip in one piece) over the panel and the keys, the dial through its
    hole, with `bezel1` to `bezel4` (M3 x 8 countersunk, into inserts) and `strip1`, `strip2` (M3 x 8 countersunk, self-tapping).
    *Check:* each key clicks and springs back on its own. Its lip keeps the glass in, 0.3 mm
    clear of it. *Check:* nothing presses on the glass. If the panel rattles, put a thin strip of foam tape under the bezel's
    lip.

## Deck and name plate

24. Lay both cables flat on `deck_pi`. Display cable: one 45 degree fold, then left and down through the deck opening (plugged
    in at step 6). Auxiliary cable: one 45 degree fold, then right into the breakout board in its fenced seat on `deck_bank`.
    Solder or plug the ten jumper leads to the breakout.
25. Lower `name_plate` over everything. `plate1` (M3 x 16 countersunk) into `deck_pi`, `plate2` (M3 x 10 countersunk) into the
    boss on `deck_bank`. Its rib now holds both cables to the deck. *Check:* tug each cable gently at the hinge: it must not
    slide.

## Audio compartment

26. **Door and latch.** Seat `door_latch` in its pockets in the lid, nose toward the door. Offer `audio_door` (one amber part,
    frame and window together) up to the lid's three knuckles and push a 145 mm length of 1.75 mm filament (`door_pin`)
    through all five knuckles from the lid's front edge. Use PETG filament for the pin if you have any: a PLA filament
    pin is the kind reported to go brittle. Bend the last 3 mm over into the recess (warm it first, or just kink
    it).
27. **Door bezel.** Rails into their two sockets, stile over the latch, `dbezel1`, `dbezel2` (M3 x 10 countersunk). The bezel is
    what traps the latch. *Check:* the door opens to 90 degrees; the latch snaps over the door's edge and lets go when the
    orange pad is drawn toward the control strip.
28. **Insert.** Hook the two lugs of `insert_r4` (or `insert_echo`) into the bay wall nearest the main hinge and click the
    sprung tab into the opposite wall. Player in, door shut.

    ![Audio door open, HiBy R4](../renders/final/08_door_open_r4.png) ![Audio door open, Snowsky Echo Mini](../renders/final/09_door_open_echo.png)
    ![Section through the audio bay and the power bank tray](../renders/final/25b_section_bay.png)

## Finish

29. **microSD.** Card into the Pi from below; `sd_hatch` with `sdhatch` (M3 x 10 countersunk) into its nut.
30. **Power bank.** Glue `bank_pull` into the seat in the outer end of `bank_carrier` (no screw is drawn for it). Start the tray
    into the bay and drop the lead into the open-topped slot in the tray's inner end wall. Lay the bank in the tray against the inner
    end and the front wall, port end toward the pull. Push the tray in until about 45 mm is still out, the cable lying along the
    tray's rear wall above the low rib. Plug the lead into the bank and push the tray home until its tab drops over the bump on
    the bay floor.

    ![Power bank tray drawn](../renders/final/12_cartridge_removed.png)
31. **Keyboard.** Pull the rear bar out. Turn both buttons outward, lower the keyboard into its pocket, turn the buttons back
    over its case border.

    ![Keyboard out](../renders/final/11_keyboard_removed.png)
32. **Final inspection** before power: the lid sweeps freely to its stop with the cable moving as in step 20; both shutters, the
    bar, the tray, the door and its latch and both turn buttons work; nothing rattles.
33. **First power-up:** the tests in section 7 of `ELECTRICAL.md`, in order, then "On the assembled prototype" in `TESTS.md`.

Rule of use: pull the rear bar out before opening the lid on a desk, and always before lifting the keyboard out. Nothing
enforces this. With the keyboard and the bank both out and the bar stowed, the open machine tips backward at a touch.

Second rule of use: PLA softens at about 55 to 60 degC. Do not leave the machine in a parked car or in direct sun.

## Service

Do not carry the machine by the rear bar: it is a foot and a stabilizer, not a handle (`START_HERE.md`, possible later additions).

Not yet done on printed parts. A type P screw tolerates a limited number of removals: start it by turning it backward until it
drops into the existing thread, then drive it. The SD hatch screw runs in a steel nut.

- **SD card.** Shut down and unplug the bank. Stand the machine on its rear edge and undo `sdhatch`; the hatch comes away with
  its keeper tongue. Push the card to release it. On refitting, the keeper sits behind the card.
- **Keyboard out.** Pull the rear bar out to its stop. Turn both orange buttons outward, about 60 degrees, until each arm is
  clear of the keyboard's border. Lift the keyboard by the two finger recesses. Refit in reverse.
- **Bank out, or bank on charge.** Draw the tray out about 45 mm by its orange pull and unplug the lead at the bank. Draw the
  tray right out; the lead's plug slips back through the slot in the tray's inner end wall and stays in the bay mouth. Refit as step
  30.
- **Replace a hinge pawl.** The pawls are under the barrels, so the lid comes off its axis, and the cables must be freed from
  the lid first. Lid on its stop. Bezel off (`bezel1` to `bezel4`); lift the panel off its posts and unplug it. If the auxiliary
  cable is fitted, take off the control board and unplug it from its breakout. Peel the tape off the cables. Undo `hinge_l` and `hinge_r`, catch the nuts, and lift the lid away, drawing the cable ends out
  through the spine window. One screw per pawl (`pawl_l`, `pawl_r`). A thicker pawl holds harder (`det_t`; `TESTS.md`, T1).
  Refit: steps 18 to 23.
- **Replace the display cable.** As for a pawl, up to lifting the lid away. Then name plate off (`plate1`, `plate2`), guide
  cover off (`ffccover1`, `ffccover2`), cables out of the guide. The base end is under `deck_pi`: undo `rail1` from above and
  `rail2` to `rail4` from below with the bar out, lift `base_rail` off, lift `deck_pi` out by its rear edge, release the cable
  at the Pi. Mark the new cable (step 16), fit it to the Pi, then steps 9, 10 and 17 to 25.
- **Swap the player insert.** Open the door and lift the player out. Press the sprung tab at the end of the insert away from the
  main hinge toward the middle and tip that end out of the bay until it stands clear of the lid's face (about 11 degrees), then
  draw the insert off its two lugs. Hook the other insert's lugs in at the same angle, lower the far end and click its tab.

