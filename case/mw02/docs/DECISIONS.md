# MW-02 engineering completion: decision record

Work package WP-MW02-001. Baseline: commit `45b134a` (branch `mw02-option3-case`, "Option 3").
Engineering branch: `mw02-engineering-completion`. Frame: mm; X right, Y rear, Z up; lid modelled
closed and rotated about the hinge axis (parallel to X through Y `AY`, Z `AZ`).

Each decision says what was chosen, why, and what it costs. Numbers here are design intent; the
registry (`registry.py`) is the authority once a value is in it.

Input not available: the full text of the independent review was not in the repository or the
working tree. The findings were taken from the closure table in the work package (B01 to B06, M01
to M13, N01, N02). If the full review says more than its table, that is not yet traced.

## E01 Fastener system
- One screw family: M3 (ISO 10642 countersunk and ISO 7380 button), M2.5 for the Pi and the LCD
  standoffs, M5 for the main hinge, M2 thread-forming only for the door stile.
- Two joint types. **Type A:** brass heat-set insert in solid plastic, screw through the other part.
  **Type B:** countersunk screw through a thin floor, DIN 562 square nut trapped in a slot of the
  mating part. Type B is used wherever the wall is too thin for an insert (3 mm floors).
- Inserts are modelled at their real outer diameter in holes of the as-printed diameter, so the
  kernel reports each one as an overlap. Those overlaps are intended press fits and are allow-listed
  by name. Screws overlap their insert or nut the same way (thread engagement).

## E02 Base halves (seam at X = XS)
- A printed keel strap under the seam in the foot gap, 10 Type B screws from above (flush heads in
  the keyboard pocket floor and the bank bay floor). One 3 mm steel dowel in the rear wall for
  alignment. `base_rail` across the top rear, held by long screws from below whose heads hide in the
  rear bar's seat.
- The decks are trapped, not screwed: front edge under a lip on the divider wall, rear edge under a
  lip on `base_rail`. The name plate screws to both decks from below.

## E03 Lid halves (seam at X = LS)
- Box joint: two finger tabs of `lid_display` run into pockets of `lid_audio` and reach the outer
  back, so they print flat on the bed. Each takes a vertical M3 screw from the door-bezel recess
  floor (hidden under the latch stile) into an insert in the tab.
- Spine and barrels: M3 screws along Y from inside the lid cavities (LCD cavity rear wall, strip
  pocket, plug well) into inserts in the spine/barrel web.
- Hinge ears: two M3 screws along X from the lid's side face through the ear tang into inserts.
- Fascia plates (LCD bezel, strip plate) and the door bezel's latch stile: countersunk screws from
  the front into inserts. They are visible, in graphite, as on period equipment.

## E04 Main hinge (B05)
- Kept printed, as the owner asked, but with steel doing the clamping: per side one M5 x 25 button
  screw, a stack of DIN 2093 disc springs under the head, and a nyloc nut with a washer captive in a
  hex pocket of the inner tower leaf. All plastic in the stack is in compression.
- Friction faces actually clamped: the two faces of each lid ear against the two tower leaves. That
  is 2 per side, 4 in total. The earlier count of 3 per side was wrong: the barrel end is not in the
  clamp path.
- The ear is the replaceable wear part. The screw is adjusted from outside through the side wall.
- Stop: a rib along the lid's spine and right barrel that lands flat on `base_rail` at exactly
  `open_angle`. Its section is computed from `open_angle`, with no fixed trigonometric constants.
  It lands only where `base_rail` sits on the solid rear wall (right of the POWER/AUX groove); a
  short rib on the left barrel lands over the solid left corner as the anti-twist backup. The old
  ear heels are deleted.
- A commercial torque hinge stays the fallback if the coupon test fails (see OWNER_TEST_PLAN).

## E05 Display and control cables through the hinge (B03)
- The base-side cable guide ends ON the hinge axis. A slotted post, printed in one piece with
  `base_rail`, carries the cables up to the axis leaning forward by half the opening angle. On the
  axis the exit point does not move when the lid turns; only its direction does. The free span to
  the lid-side clamp therefore keeps a constant length, with no sliding and no service loop.
- Free span about 36 mm inside a closed chamber in the lid heel; end rotation is +/- half the
  opening angle; estimated minimum bend radius about 8 mm (to be confirmed by the flex model and the
  coupon).
- The spine has a window for the post; inside the window the barrel keeps only the sector the post
  never sweeps.
- Two 15-way 1.0 mm FFCs share the slot, stacked: the DSI cable, and an auxiliary cable for the
  control strip (and LCD 5 V if the panel needs it; under lookup).
- Base side: the cable leaves the Pi upward, turns flat, takes one 45 degree fold over a radiused
  former (static), and runs rearward to the post under the name plate.

## E06 Rear stabilizer (B06)
- The printed 3.6 mm rails are replaced. A check showed about 30 MPa and 8.6 mm of tip deflection
  per rail at full weight transfer: the base's rear edge would reach the desk before the bar carried
  the load, so the outrigger would not have worked.
- Rails are now 1/8 in x 1/2 in (3.18 x 12.7 mm) aluminium flat bar, a hardware-store stock size.
  Estimated 0.4 mm deflection and 35 MPa at the same load.
- Each rail runs in a printed tray (floor under the whole rail, two walls) screwed under the base:
  Type A into the solid cheek and rear corner, Type B through the thin floors.
- `foot_h` rises from 4 to 5 mm to make room for rail, tray floor and clearances. Cost: 1 mm of
  closed height.
- Full-extension stop: a grub screw in the rail running in a blind groove in the base underside.
  Detents at stowed and deployed: a sprung finger in the tray floor and two dimples drilled in the
  rail. The printed bar screws to both rails with two M3 each.

## E07 Keyboard dock and stability interlock (M05, B02)
- Two quarter-turn latches in the finger recesses hold the keyboard down by its case border, never
  by its keycaps.
- Each latch shaft carries a blocker in the foot gap beside its rail. With the rear bar stowed the
  rail is in the blocker's path, so the latch cannot be opened and the keyboard cannot be lifted
  out. With a latch open, the bar cannot be stowed. Removing the keyboard therefore always has the
  bar deployed: the unstable state (keyboard out, bar stowed) is designed out, not labelled.
- Felt pads on the pocket walls take up the 1 mm clearance against rattle.

## E08 Audio door, latch and inserts (B01, M04, M07)
- Door = printed graphite frame (4 mm) with a 2 mm transparent amber acrylic window sliding in
  grooves; the latch-side stile screws on and traps the window. No glue.
- Door zone grows from 3.5 to 4.5 mm and the bay shrinks from 22 to 21 mm, so lid thickness is
  unchanged. The inserts lose their back web and become open cradles.
- Hinge: axis in the gap beside the door at mid-thickness, two 2 mm steel pins. Stationary knuckles
  are part of the lid, so hinge loads go straight into the shell. The pins go in from the middle and
  are trapped by a rib on the door bezel.
- Latch: sliding bolt with printed flexure arms and an orange thumb pad in the stile window; the
  bevelled nose snaps over a step on the door's free edge.
- Inserts: two fixed lugs and one sprung tab, tool-free.
- R4 jacks face the hinge: headphone and USB-C plugs must be right-angle and leave through the chin
  slot. That is a use constraint, recorded as such.

## E09 Shutters (M03)
- Track plates thicken from 1.2 to 2.0 mm and gain mounting ears beyond the shutter travel, screwed
  into solid base. The thumb slot's ends are the open and closed stops. A sprung tab cut into each
  shutter gives the detents.

## E10 Power (M06, M09)
- Bank cartridge blind-mates: a USB-A plug fixed in the bay partition meets a USB-A socket clamped
  in the cartridge's inner end, so pulling the cartridge disconnects the bank and nothing has to be
  unplugged by hand inside the bay.
- One power input only: the Pi's own micro-USB. Bank mode: the internal lead is plugged into it,
  inside the POWER/AUX garage. External mode: unplug that lead, park it in its clip, and plug the
  supply in. The two sources can never be connected together. No added port, no added circuit.
- Shutdown: the orange strip button on GPIO3 with the stock `gpio-shutdown` overlay.

## E11 Control strip (M12)
- Real parts: EC11 encoder behind the dial, four 6 x 6 mm tact switches under printed caps, one
  LED, on a perfboard in the strip cavity, wired by the auxiliary FFC to the Pi's GPIO header.
- Software interface is stock device-tree overlays only (`rotary-encoder`, `gpio-key`,
  `gpio-shutdown`). The LED is wired to the 3V3 rail: it shows that the Pi is powered, nothing more.
- No media or battery claims are made.

## E12 Analysis and evidence
- Body volumes, centroids and boxes are computed from the exported geometry of each build by script;
  nothing is transcribed by hand. Every export, measurement and check carries the hash of the
  command script that built it (`geometry_rev`), and the analysis refuses mixed revisions.
- Raw kernel replies are kept under `evidence/raw/`.

## Deviations from the Option 3 exterior (to be confirmed against final renders)
| Change | Why |
|---|---|
| Closed height +1 mm (feet 4 to 5 mm) | stabilizer rails that actually carry the load |
| Stop rib along the spine and right barrel, about 3.6 mm proud at the top rear when closed | a designed stop at a workable radius |
| Graphite cable post visible in a 24 mm window of the spine | a real, protected cable path |
| Door gains a 5 mm graphite frame; visible window about 83 x 127 mm | a replaceable real window |
| Visible graphite screws on the fascia plates and track plates | mechanical attachment without glue |
| Two finger tabs visible at the lid seam on the back | a lid joint that prints flat and bolts |
