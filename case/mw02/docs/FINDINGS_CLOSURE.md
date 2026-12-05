# MW-02 findings closure register

One entry per finding of the independent review, as listed in work package WP-MW02-001 section 5. The review's
own text was not available; severity is taken from the finding's letter (B blocker, M major, N note).

Statuses are the work package's: OPEN / IMPLEMENTED - NOT VERIFIED / CAD VERIFIED / PHYSICAL TEST REQUIRED /
VERIFIED / NOT APPLICABLE - JUSTIFIED. Nothing here is VERIFIED by a physical result: none exists.
"CAD VERIFIED" means the kernel's checks and the analysis pass on the final geometry revision named in
`START_HERE.md`; it says nothing about how the printed part behaves.

"Blocks printing" answers one question: may the enclosure be printed before this is settled? Coupons are
never blocked; they are how the answer is found.

## Summary
| ID | Sev. | Finding | Status | Remaining dependency | Blocks the enclosure print |
|---|---|---|---|---|---|
| B01 | Blocker | Audio door has no functional hinge or latch | PHYSICAL TEST REQUIRED | coupon F | Yes, until F1 to F3 pass |
| B02 | Blocker | Insufficient stability without keyboard | PHYSICAL TEST REQUIRED | tests S1 to S7 on the machine | No (needs the machine); see limitation 1 |
| B03 | Blocker | No usable moving DSI cable path | PHYSICAL TEST REQUIRED | coupon B; the LCD socket, Pi socket and cable rows of OWNER_MEASUREMENTS (priority 2) | Yes, until B1 to B5 pass |
| B04 | Blocker | Structural assembly and fasteners absent | CAD VERIFIED | coupon G sets the pilot diameter | Yes, until G1, G2 pass (one registry value) |
| B05 | Blocker | Printed friction hinge unvalidated | PHYSICAL TEST REQUIRED | coupon A | Yes, until A1 to A7 pass |
| B06 | Blocker | Rear stabilizer structurally unvalidated | PHYSICAL TEST REQUIRED | coupon C | Yes, until C1 to C5 pass |
| M01 | Major | Stale manually transcribed mass analysis | VERIFIED | none | No |
| M02 | Major | Socket openings not validated against plugs | CAD VERIFIED | the owner's own plugs: coupon D/H; the 'Your cables' rows of OWNER_MEASUREMENTS (priority 6) | Only the two I/O panels and track plates |
| M03 | Major | Shutter retention and fit incomplete | PHYSICAL TEST REQUIRED | coupon D picks the clearance | Only the shutters and track plates |
| M04 | Major | Audio-player controls and connector access incomplete | IMPLEMENTED - NOT VERIFIED | the R4 and Echo Mini rows of OWNER_MEASUREMENTS (priority 3); coupon tests F4, F5 | Only the two inserts |
| M05 | Major | Keyboard retention and removal incomplete | PHYSICAL TEST REQUIRED | coupon E; the TH40 rows of OWNER_MEASUREMENTS (priority 4) | Yes: the base halves carry the pocket and latch seats |
| M06 | Major | Power-bank carrier and extraction incomplete | CAD VERIFIED | choose the bank (priority 5 in OWNER_MEASUREMENTS) | Only the cartridge's bank-specific packing |
| M07 | Major | LCD and audio mounting unresolved | CAD VERIFIED | the Waveshare LCD rows of OWNER_MEASUREMENTS (priority 1) | Only the two LCD carrier bars |
| M08 | Major | Cooling unverified | PHYSICAL TEST REQUIRED | tests T1 to T7 | No |
| M09 | Major | Dual-source power incomplete | PHYSICAL TEST REQUIRED | tests EL1 to EL13; choose the bank | No |
| M10 | Major | Incomplete motion and regression validation | CAD VERIFIED | none in CAD; flexing parts are coupon items | No |
| M11 | Major | Nominal plate fit mistaken for printability | CAD VERIFIED | first prints (tests P1 to P5) | No |
| M12 | Major | Centre control panel cosmetic | CAD VERIFIED | tests EL9, EL10 if the electronics are fitted | No |
| M13 | Major | Size and weight exceed targets | VERIFIED | none (the deviation stands and is justified) | No |
| N01 | Note | Open height calculation incomplete | VERIFIED | none | No |
| N02 | Note | Tipping support boundary uncertain | CAD VERIFIED | tests S1 to S7 | No |

---

## B01 Audio door has no functional hinge or latch
- **Implemented.** A one-piece 4 mm door frame with a front lip and four corner straps that hold a printed,
  replaceable window; two knuckles on the door, three on the lid, a 1.75 mm filament pin pushed in from the
  lid's front edge and bent over into a recess; a sliding bolt on two printed flexure arms with an orange thumb
  pad; a ramp on the back of the door's free edge that pushes the bolt aside as the door shuts; a separate
  graphite bezel that covers the latch. Designed opening 90 degrees.
- **Changed.** `eng_door.py` (new): `door()`, `hinge()`, `bezel()`, `latch()`, `window_strain()`, `latch_strain()`.
  Registry: `door_*`, `latch_*`.
- **Evidence.** `chk_sweep_door_r4`, `chk_sweep_door_echo`: door swept in 10 degree steps to 90 with each
  player, no interference. `chk_static2`: door open with R4, Echo Mini and empty. Latch arm and window strains
  at assembly are in `docs/tables/NUMBERS.md` (both under 1 %).
- **Not shown in CAD.** That the flexure arms survive use, that the latch holds a 231 g player when the lid is
  shaken, that a printed window bows in without cracking. The bolt's travel is not swept in the kernel because
  its arms bend.
- **Owner rule.** The window is translucent, not clear (DECISIONS E00, E08).
- **Status.** PHYSICAL TEST REQUIRED: coupon F (F1 to F3), then M8 on the machine.

## B02 Insufficient stability without keyboard
- **Implemented.** Two things. (1) A structural rear bar on printed T rails that moves the rear support line
  55 mm back. (2) An interlock: each keyboard latch carries a blocker in the foot gap; with the bar stowed the
  rail stops the latch at 31 degrees and the keyboard is not free until 41; with a latch open the bar cannot be
  pushed fully home. The keyboard can only be out with the bar out.
- **Changed.** `eng_stab.py`, `eng_dock.py` (`latch()`, `interlock_numbers()`), `analysis.py` (stability).
<!-- gen:b02 -->
- **Evidence.** `validation.json` "stability": 144 configurations (three players, keyboard in or out, three bank masses, bar stowed or out, four lid angles), each with its centre of gravity inside the real support polygon; `docs/tables/STABILITY.md`. `chk_interlock`: latch free 2 degrees short of the block, in the rail 2 degrees past it (it is stopped at 31 degrees and frees the keyboard at 41). Bar out, keyboard out, no bank, R4 in, lid on its stop: rear margin 58 mm; it slides (3.9 N) before it tips (4.5 N at the lid's top edge).
- **What the numbers also say.** With the keyboard in and the bar stowed the machine stands (rear margin 35 to 45 mm) but a push of 3.5 to 4.5 N at the lid's top edge tips it back. At the height of the screen's centre that is 4.9 to 6.2 N. The interlock stops the bar 5 mm short of home, not at its deployed position: what keeps the bar out under load is its detent (about 17 N to push in, computed).
<!-- /gen:b02 -->
- **Status.** PHYSICAL TEST REQUIRED: S1 to S7. The brief's requirement (stable with the keyboard removed) is
  met in CAD only with the bar out, which the interlock enforces. KNOWN_LIMITATIONS 1 and 3.

## B03 No usable moving DSI cable path
- **Implemented.** A continuous route from the Pi's socket to the LCD's: up through the deck, flat under the
  hollow name plate (which clamps it), up a ramp into a covered guide in `base_rail` that ends on the hinge
  axis, 27.75 mm of free cable across the axis inside a closed chamber in the lid heel, a wedge clamp, then
  behind the panel to its socket. Because the guide ends on the axis, the free span keeps its length as the lid
  turns. Both lips of the guide are flared 0.8 mm so the cable bears on a slope, not a corner. `rail_ribbon_slot_UNRESOLVED`, `spine_ribbon_slot_UNRESOLVED` and `ribbon_channel` are gone.
- **Changed.** `eng_cable_geom.py` (guide path, elastica solver), `eng_cable.py` (`base_side()`, `lid_side()`,
  `proxies()`, `lengths()`), `eng_struct.hood()`, `generate.py` (name plate, deck, spine).
- **Evidence.** Elastica solved every 2.5 degrees on both branches: smallest radius 7.16 mm over the whole
  travel, against a design limit of 5 mm. `chk_cable_flex`: the flexing span at 0, 30, 60, 90 and 115 degrees
  with the lid at that angle, no interference. `evidence/clearances.json`: smallest distance from the span to
  hinge, chamber and guide at each of those angles. Route 283 mm for a 300 mm cable (`docs/tables/CABLE.md`).
- **Not shown in CAD.** Flex life. No maker publishes a dynamic bend radius for this cable; 5 mm is an
  assumption. The contact side of the cable (same-side predicted) and the LCD socket's exact place and
  orientation are not confirmed.
- **Status.** PHYSICAL TEST REQUIRED: coupon B (B1 to B5), then EL7, EL8, M3.

## B04 Structural assembly and fasteners absent
- **Implemented.** Every body is attached. 88 fastener entries: 81 M3 screws in two joint types, 19 M3 hex nuts,
  two M5 pivots with nyloc nuts, the LCD's own four M2.5 screws, one filament pin. Keel across the base seam;
  box joint across the lid seam; spine, barrels and ears screwed to the lid; decks trapped by tongues; rail,
  gibs, tracks, panels, name plate, bezels, feet, clasp, dock, hatch all fixed. An assembly order in which every
  screw is reachable when it is driven.
- **Changed.** `eng_common.py` (`joint_p`, `joint_n`, `screw`, `countersink`), `eng_struct.py`, and every
  `eng_*.py` module. `docs/tables/FASTENERS.md`, `docs/ASSEMBLY.md`, `BOM.csv`.
- **Evidence.** The build has no unattached printed body; all static and sweep checks pass with the only
  screw-to-part overlaps being thread engagement, allow-listed per screw and capped by its length.
- **Owner rule.** No heat-set inserts (DECISIONS E00, E01).
- **Not shown in CAD.** Thread strength in the owner's filament; the best pilot diameter.
- **Status.** CAD VERIFIED. Coupon G fixes `m3_pilot` before the enclosure is printed.

## B05 Printed friction hinge unvalidated
- **Implemented.** The friction hinge is replaced, because nothing printed holds a clamp load for months and no
  spring may be bought. M5 screws pivot the lid; two printed pawls under the ribbed barrels drop into notches
  at shut, 70, 85, 100 and 115 degrees; a stop rib computed from `open_angle` lands on `base_rail` at 115. A
  pawl is unloaded in every notch. A partition across the POWER / AUX garage props `base_rail` under the left
  pawl, where the rail otherwise spanned 125 mm.
- **Changed.** `eng_hinge.py`: `stack()`, `detents()`, `stop_rib()`, `pawl_numbers()`. Registry: `det_*`,
  `m5_*`, `print_E`, `print_sy`. The 65 degree constants and the ear heels are gone from `generate.py`.
- **Evidence.** `validation.json` "lid", "hinge", "stop": lid mass and centre of gravity for R4, Echo Mini and
  empty; gravity torque through the arc; detent holding torque with its sensitivity to friction (0.15 to 0.40)
  and stiffness; stop bearing stress under the lid's weight plus a 20 N push at its top edge.
  `chk_sweep_lid`: lid swept every 5 degrees. At 70, 85, 100 and 115 the pawls sit in their notches with no
  overlap; between them they overlap the ring by the lift (allow-listed as a detent in transit); at 116 the only
  new overlaps are the stop ribs on `base_rail`.
- **Not shown in CAD.** Everything that matters about a printed detent: its force, its wear, its creep, the
  feel. The computed holding torque spans a factor of three across plausible friction.
- **Status.** PHYSICAL TEST REQUIRED: coupon A. If no pawl thickness passes A1, A5 and A6 together this
  finding is OPEN again.

## B06 Rear stabilizer structurally unvalidated
- **Implemented.** Printed T rails 6.2 mm deep in a slot in the base floor, held by screwed gib strips; a lug
  that meets the inner gib at full travel; a sprung finger in the gib with a ramped bump that clicks into the
  rail at stowed and at deployed, gentle to pull out and steep to push back; the bar screwed onto the rail ends.
- **Changed.** `eng_stab.py`: `gibs()`, `rail()`, `bar()`, `rail_section()`, `detent_numbers()`. `foot_h` 4 to 5.
- **Evidence.** `validation.json` "stabilizer": with the whole machine's weight on the bar, stress, deflection
  and reactions per rail from the true T section; `chk_sweep_slides`: bar in five steps over its travel;
  clearance checks stowed and deployed. ENGINEERING_REVIEW section 4 adds shear, bearing and the one-rail case.
- **Not shown in CAD.** The real stiffness of a printed rail (the result scales with the modulus, an estimate),
  and its behaviour after many cycles.
- **Status.** PHYSICAL TEST REQUIRED: coupon C.

## M01 Stale manually transcribed mass analysis
- **Implemented.** `analyze.py` and its typed-in table are deleted. `parts.py` writes PARTS.csv from the
  kernel's `measure` reply; `analysis.py` reads only that. Both refuse another geometry revision, a missing or
  unexpected body, and a body with no mass rule. Bodies that cannot coexist are selected by configuration.
- **Evidence.** PARTS.csv and `validation.json` carry the same `geometry_rev` as the build and the checks.
- **Status.** VERIFIED (by running it on the final revision).

## M02 Native socket openings not validated against plugs
- **Implemented.** A plug stand-in for every native socket (three USB-A beside the keyboard's receiver, RJ45,
  HDMI, micro-USB, A/V), each as long as the plug's own travel. The POWER / AUX panel's openings were too small
  for the overmoulds and are now sized to the plug with 1 mm to spare, so a plug seats fully. A finger notch
  above the Ethernet jack. 1.5 mm more room beside the USB stack nearest the keyboard, where the kernel measured
  0.5 mm between a 16 mm plug and the garage wall. The Ethernet jack's own opening in the DATA / NETWORK panel
  has 0.5 mm all round (0.3 before).
- **Changed.** `eng_io.plugs()`, `generate.io_rear()`, registry `plug_*`.
- **Evidence.** `chk_static1`, `chk_static3` "shutters open, cables in": no interference. Clearance check
  "native plugs to openings".
- **Status.** CAD VERIFIED against typical plug sizes. The owner's plugs decide (coupon D/H, test FIT7).

## M03 Shutter retention and fit incomplete
- **Implemented.** 2 mm track plates with ears screwed to the walls; the shutter is captive under the plate; the
  thumb slot's ends are the stops; a sprung strip in each shutter carries a ramped bump that drops into a dimple
  at each end. The strip is thinned on its outer face so the shutter prints flat; the wall behind its travel is
  relieved so it can spring (DECISIONS E09). The first version of the strip could not be printed without
  support: Bambu Studio reported it, and it was redesigned.
- **Changed.** `eng_io.tracks()`, `eng_io.detents()`; `generate.py` track and shutter bodies.
- **Evidence.** `chk_sweep_slides`: both shutters in four steps, bumps overlapping only in transit. Both shutters
  slice without a warning in their print orientation (`docs/tables/PRINT_TABLE.md`).
- **Status.** PHYSICAL TEST REQUIRED: coupon D chooses between 0.2, 0.3 and 0.4 mm per side.

## M04 Audio-player controls and connector access incomplete
- **Implemented.** Open-cradle inserts. R4: side channels 12 and 9 mm wide along both long edges, a notch at
  the lever, an 18 mm plug well at the jack end. Echo Mini: a scoop over its buttons and a channel at its jack
  end. Each insert's hinge-end face is tapered so that it can be tipped out about its lugs (DECISIONS E08): the
  first removal sweep showed that without the taper it could not.
- **Evidence.** Kernel: players sit in their inserts with clearance; door opens fully over them.
  `chk_sweep_audio_r4`, `chk_sweep_audio_echo`: door open, the player lifted out of its insert in 6 mm steps,
  then the insert tipped out in four steps to 12 degrees, drawn 3 mm off its lugs and lifted away.
- **Not verified.** Where each control is along its edge is not known for either player; the notches are
  generous placeholders. Plugs for the players are not modelled. The Echo Mini's USB-C and card slot face the
  bay wall and cannot be reached while it is seated.
- **Status.** IMPLEMENTED - NOT VERIFIED. Measure (the R4 and Echo Mini rows, priority 3), then coupon tests F4, F5. Blocks the two inserts only.

## M05 Keyboard retention and removal incomplete
- **Implemented.** Quarter-turn latches over the case border, finger recesses, printed ribs, interlock with the
  bar (B02).
- **Evidence.** `chk_sweep_keyboard`: latches turned in four steps, keyboard lifted in five, lid open, no
  interference. Clearance check "keycaps to the shut lid".
- **Not verified.** The case border's height is an estimate; the place of the keyboard's USB-C and mode switch
  is unknown (placeholder notch); its strap loop has no relief.
- **Status.** PHYSICAL TEST REQUIRED: coupon E after the TH40 measurements (priority 4).

## M06 Power-bank carrier and extraction incomplete
- **Implemented.** A cartridge that draws fully out of the right-hand end, a blind-mate USB dock, a floor bump
  and sprung tab as its detent, an orange pull.
- **Evidence.** `chk_sweep_slides`: cartridge in eight 25 mm steps to 200 mm (it is 174 mm long), no
  interference. Largest bank 125.9 x 64.5 x 21.4 mm from the CAD.
- **Status.** CAD VERIFIED. The bank is not chosen: its packing inside the cartridge waits for it.

## M07 LCD and audio mounting details unresolved
- **Implemented.** The LCD hangs from its four corner pillars on two printed bars screwed to lid bosses; nothing
  bears on the glass. The inserts hook by two lugs and click by a sprung tab.
- **Evidence.** Clearance check "LCD to bezel, lid and strip"; static checks; the insert removal sweeps (M04).
- **Status.** CAD VERIFIED against the maker's drawing. The Waveshare LCD measurements (priority 1) confirm the panel.

## M08 Cooling performance unverified
- **Implemented.** Air path: floor slots, across the Pi, up through deck slots, out between deck and lid;
  strip intake and lid exhaust slots for the display cavity; open cradle and lid grille for the player.
- **Evidence.** Free areas in `validation.json` "cooling". No flow or temperature model.
- **Status.** PHYSICAL TEST REQUIRED: T1 to T7. Two limits (R4, bank) are unresolved for want of a maker's figure.

## M09 Dual-source power integration incomplete
- **Implemented.** One input, the Pi's micro-USB, used by either the docked bank lead or an external supply;
  the unused lead parks on two prongs. Shutdown on GPIO3. `ELECTRICAL.md`.
- **Status.** PHYSICAL TEST REQUIRED: EL1 to EL13. Nothing has been powered.

## M10 Incomplete motion and regression validation
- **Implemented.** `states.py` generates every state and sweep from the built body list; `evidence.py` keeps
  each raw reply with its geometry revision and judges every overlap against a five-rule allow-list
  (ENGINEERING_REVIEW section 11). Added in this work package: insert and player removal, the four keys pressed,
  connected-cable states, minimum-clearance measurements with their intended contacts named.
- **Evidence.** `evidence/checks.json`, `evidence/clearances.json`, `evidence/raw/`. All from one revision.
- **Gaps, stated.** The door latch and the front clasp bend, so they are not swept as rigid bodies. The lid is
  sampled every 5 degrees, the door every 10, not continuously. The two optional dummy parts for the control
  strip are built beside the assembly for export and are not in any check.
- **Status.** CAD VERIFIED.

## M11 Nominal plate fit mistaken for printability
- **Implemented.** Every printed part is exported by the kernel, turned into its print orientation, checked
  against the 256 x 256 x 250 plate with a 5 mm brim and the excluded corner, and sliced with Bambu Studio.
  An audit of thin sections, bridges, overhangs and supports is in `PRINTING.md`. Slicing an earlier revision
  found four parts with a floating cantilever (both shutters, both keyboard blockers); they were redesigned or
  turned over on the plate, and the final revision was sliced again.
- **Evidence.** `manufacturing/plate_fit.json`, `manufacturing/slicer_results.json`, `docs/tables/PRINT_TABLE.md`.
- **Status.** CAD VERIFIED. No part has been printed; the slicer's layer previews were not looked at by a person.

## M12 Centre control panel is cosmetic
- **Implemented.** A real encoder on a carrier, the dial keyed to its D-shaft, four tact switches under printed
  caps, an LED, a board on posts, a cable to the Pi, stock overlays. If the owner does not fit the electronics,
  two optional printed parts stand in for the board and the encoder so the keys and dial still sit and move.
- **Evidence.** Kernel: all strip parts in place without interference; `chk_keys`: the four keys pressed, the
  only overlap being each cap on its switch's plunger (allow-listed as switch travel). The optional parts are
  exported and sliced but not interference-checked.
- **Status.** CAD VERIFIED. EL9, EL10 if fitted.

## M13 Size and weight exceed initial targets
<!-- gen:m13 -->
- **Result.** Width 296.4 mm (target 285 to 300: met). Depth 185.0 (160 to 175: not met). Closed height 74.0 with its 5 mm feet, 69.0 without (45 to 55 "only if the actual stack permits": not met). 2.32 kg as carried with R4, keyboard and a 220 g bank; 1.34 kg for the case, Pi and LCD alone. Mass basis: slicer filament weight, part only, for 59 print files (0.20 mm layers, 4 walls, 25 % gyroid, PETG); no printed part is on the density estimate.
<!-- /gen:m13 -->
- **Why.** Depth: front wall 3 + keyboard pocket 99 + divider 3 + gap 1.5 + Pi 56 + panel, garage, shutter
  and wall 20.5 = 183.0 for the body; the clasp's two screw heads (1.65) and the rear shutter's grip (0.4) make
  the box 185.0. Height: feet 5 + floor 3 + keyboard 35 + gap 2 + lid 29. The lid is 29 because the R4 is 18.5
  thick behind a 4.5 mm door zone and a 3.5 mm back. None of these can shrink without dropping a requirement.
- **Changed in this work package.** +1 mm height (feet). Width, depth and lid thickness unchanged from Option 3.
- **Status.** VERIFIED as a computed fact; the deviation stands.

## N01 Open height calculation incomplete
- **Result.** From the kernel's bounding boxes of every body in the open states (`chk_envelope`):
  see `validation.json` "envelope" and the dimensioned drawing.
- **Status.** VERIFIED.

## N02 Tipping analysis support boundary uncertain
- **Implemented.** The support polygon is the convex hull of the two 14 mm foot discs and the bar's underside,
  stowed or deployed. Margins are distances from the centre of gravity to its edges. A second column gives the
  rear margin if a warped bar bears on its front edge (8 mm less).
- **Status.** CAD VERIFIED. S1 to S7 compare the real machine.
