# MW-02: disposition of the earlier review findings

The independent review listed 21 findings (B01 to B06, M01 to M13, N01, N02). Work package WP-MW02-001 answered each
as if for a product. This is a one-off hobby build, so each is now put in one of five classes:

- **FIX**: a real practical defect; fixed in the design.
- **SIMPLIFY**: the finding went away because the complicated thing it was about was removed.
- **TEST**: only a simple physical try settles it (`TESTS.md`).
- **ACCEPT**: a reasonable limit for a personal build.
- **OBSOLETE**: no longer applies.

"Checked in CAD" means the kernel's interference and clearance checks pass on the current geometry revision (named in
`START_HERE.md`). It says nothing about how a printed part behaves. Nothing has been printed.

Two owner decisions of 2026-12-01 sit on top of this table. The whole case is printed in PLA, not PETG. And there is
no graphite: shell and trim are one colour, ivory, with orange accents, a translucent amber audio door and black
feet. Neither changes the geometry. Where one changes what stands for a finding, the row says so.

| ID | Finding | Class | What stands now |
|---|---|---|---|
| B01 | Audio door has no working hinge or latch | TEST | Filament-pin hinge and printed sliding latch kept; the door itself is now one amber part instead of a frame, a window and four straps. Door swept open with each player in CAD. Tried on the machine (TESTS row 7); the latch is a 15 minute reprint. The latch arms are PLA now and need care. The hinge pin is a length of PETG filament if available; a PLA filament pin is the kind reported to go brittle |
| B02 | Not stable with the keyboard out | ACCEPT, with one rule | The slide-out rear bar stays. The keyboard-to-bar interlock is removed. Rule: bar out before the lid is opened on a desk, and always before the keyboard comes out. With keyboard and bank out, lid open and bar stowed, the machine goes over backward at a touch; that state is now possible and is the owner's to avoid. TESTS rows 1 to 3 |
| B03 | No usable moving display cable path | TEST | Kept as designed: a guide that ends on the hinge axis, so the flexing span keeps its length; removable cover; the lid end is taped down instead of wedged. A free service loop was looked at and rejected for this hinge (the spine shuts to 1 mm above the rail, so a loose loop has somewhere to be pinched). Computed smallest radius 7.2 mm. T1 tries it with the real cable before the shells are printed |
| B04 | No structural assembly or fasteners | FIX (done), trimmed | Every part is attached. Screw count cut from 87 to 68 by removing parts and halving the screws on plates that did not need four. The 18 joints that are opened in service now use heat-set inserts. T2 picks the pilot hole size |
| B05 | Printed friction hinge not validated | TEST | The hinge does not rely on friction: M5 pivots, two printed click pawls, a hard stop at 115 degrees where gravity also holds the lid back. Research for this pass confirmed the choice (clamped plastic loses its preload). T1 tries one side; pawl thickness is the only adjustment. In PLA the computed holding torque is 0.85 N.m (was 0.57 in PETG), about 10 N at the lid's front edge to open from shut, so expect T1 to ask for thinner pawls (`det_t` 2.8 instead of 3.2) |
| B06 | Rear stabilizer not validated structurally | TEST | Printed T rails kept; the four guide strips became two one-piece guides. Computed 7.6 MPa at full weight transfer. The click is computed for PLA at about 12 N to pull out and 25 N to push back. T3 hangs 1.2 kg on one rail |
| M01 | Mass analysis transcribed by hand | FIX (done) | Masses come from the kernel's volumes and the slicer's filament weights; kept |
| M02 | Socket openings not checked against plugs | TEST | Openings sized to typical plugs with 1 mm to spare, checked in CAD. Print the two small I/O panels first and try your own plugs (TESTS, fit gauges) |
| M03 | Shutter retention and fit incomplete | SIMPLIFY | Sprung detent strips and wall reliefs removed. A shutter is a flat plate behind a screwed track plate, with a 0.35 mm bump and a dimple at each end; the thumb slot's ends are the stops |
| M04 | Player controls and sockets not reachable | FIX (done), then TEST | Both inserts reworked on 2026-12-01 after the owner printed them. R4: pocket to the player's real outline and 16.8 mm thickness, a cut-out for every opening of a clip-on reference case, a 2.5 mm back panel and a bar behind the sockets (the first print was weak at the hook end). Echo Mini: size kept (it fitted); the button cut-out now covers all five buttons to the pocket floor. Checked in CAD; the reprints are the test |
| M05 | Keyboard retention and removal incomplete | SIMPLIFY | Two printed turn buttons on one screw each. No blockers, no long bolts, no interlock. Needs the keyboard's border height (item G) |
| M06 | Power-bank carrier and extraction incomplete | SIMPLIFY | Blind-mate USB dock removed. Open tray, short cable plugged by hand, 43 mm of room at the port end |
| M07 | LCD and audio mounting unresolved | SIMPLIFY | LCD carrier bars and their eight screws removed. The panel stands on four lid posts with pegs in its own pillars and is held in by the screwed bezel. Dimensions from Waveshare's own CAD |
| M08 | Cooling not verified | ACCEPT | Slots under and over the Pi, through the strip and the lid back. A 2 W board in a vented box; one temperature reading on the prototype (TESTS row 12). PLA softens at about 55 to 60 degC; normal Pi heat is not expected to reach that, but the machine must not be left in a parked car or in direct sun |
| M09 | Dual-source power incomplete | ACCEPT | One input, the Pi's own micro-USB: the bank lead or an external supply, never both. Whether a given bank stays on at the Pi's idle current is a bench try before buying a second one (TESTS row 11) |
| M10 | Motion and regression checks incomplete | ACCEPT | The CAD checks that exist are kept and were re-run on the simplified model. The interlock check is gone with the interlock. No further checking infrastructure is added |
| M11 | Plate fit mistaken for printability | ACCEPT | Every part is exported, oriented, checked against the X1C plate and sliced. That shows it can be sliced, not that it prints well; the first prints decide (PRINTING.md lists what to watch) |
| M12 | Centre control panel is cosmetic | FIX (done) | Real encoder, four keys and an LED are fitted as standard and wired to the Pi with stock overlays (`ELECTRICAL.md`). What each control does is a software decision still to be made |
| M13 | Larger and heavier than the first targets | ACCEPT | 187 mm deep and 80 mm shut, after refitting to the measured keyboard (it was 185 and 74). The keyboard, the R4 and the Pi set those; the shape of the industrial design is approved as it is. Its two-tone colouring was given up on 2026-12-01: the case is all ivory with orange accents |
| N01 | Open height not computed fully | OBSOLETE | Answered from the kernel's bounding boxes in the earlier pass; unchanged |
| N02 | Tipping analysis support boundary uncertain | OBSOLETE | Answered in the earlier pass; the stability table is regenerated for the simplified model (`docs/tables/STABILITY.md`) |

## Risks that are real, in order

1. **Tipping** with the bar stowed (B02). A rule of use, not a mechanism, now covers the worst case.
2. **Hinge hold** (B05). Printed detent force is not known within a factor of two until T1. In PLA the pawls are
   computed stiffer than wanted; thinner pawls are the expected fix.
3. **Display cable** (B03). Computed, not cycled. T1.
4. **Hardware fit**: keyboard border height, its strap loop (which is moulded on and has no relief in the pocket yet),
   player control positions, the bank. `OWNER_MEASUREMENTS.md`.
5. **Screws in plastic** (B04). T2. PLA is more brittle than PETG: drive screws by hand.
6. **Brittle thin features in PLA.** The key strip's webs (1.4 % strain per press) are the part most likely to crack;
   if they do, the strip is split back into separate keys. Also the 1.9 mm LCD pegs, the keyboard button boss with
   its 0.85 mm wall, the door latch arms, and the insert and tray tabs.
7. **Heat.** PLA softens at about 55 to 60 degC. Not in a parked car, not in direct sun.
