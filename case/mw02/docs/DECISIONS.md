# MW-02 engineering completion: decision record

Work package WP-MW02-001. Baseline: commit `45b134a` (branch `mw02-option3-case`, "Option 3").
Engineering branch: `mw02-engineering-completion`. Frame: mm; X right, Y rear, Z up; the lid is modelled shut
and turned about the hinge axis (parallel to X through Y `AY` = 175, Z `AZ` = 48).

Each decision says what was chosen, why, and what it costs. The registry (`registry.py`, `reg_eng.py`) is the
authority for every number; `docs/tables/NUMBERS.md` is generated from the code.

## Inputs that were not available
- The full text of the independent review was not in the repository. The findings were taken from the closure
  table in the work package (B01 to B06, M01 to M13, N01, N02). The review's requirement-by-requirement
  assessment could not be traced; `REQUIREMENTS_TRACEABILITY.md` traces the brief and the work package instead.
- No hardware was measured and nothing was printed or powered. Every physical result is still to come.

## E00 Owner rule: printed, with M3 to M6 screws and nuts only (2026-11-30)
The owner ruled, during this work package, that the case is to be almost entirely 3D printed and that the only
mechanical hardware to be bought is M3 to M6 screws and nuts. That overrides three things the brief and the
work package had allowed or preferred, and one thing an earlier draft of this work had chosen:

| Brief / work package said | Now | Cost |
|---|---|---|
| "heat-set threaded inserts" | none; screws cut their own thread in printed pilot holes, or run into hex nuts in printed pockets (E01) | printed threads wear: joints opened routinely use nuts |
| "metal torque hinges or validated alternative"; "consider a commercially available hinge" | none; printed hinge with M5 pivot screws and printed detent pawls (E04) | click-stop angles instead of stepless friction; unproven until coupon A passes |
| "smoked amber transparent door"; "do not assume a solid tinted FDM part will provide the clarity of acrylic" | the window is printed in translucent amber filament (E08) | it will be translucent, not clear. The pocket takes a cut 2.0 mm sheet if clarity is wanted later |
| "soft contact pads", rubber feet | printed pads, ribs and straps; printed feet (TPU if the owner has it) | harder contact; less grip on the desk with PETG feet |
| earlier draft: aluminium flat-bar stabilizer rails, disc springs, steel door pins, M2 and M2.5 screws | printed T rails (E06), no springs, a filament door pin, M3 everywhere | see each decision |

One exception is recorded, not hidden: the LCD is fixed by four M2.5 screws into its own pillars. They come in
the LCD's box. Electrical items (cables, the optional control electronics, the bank) are purchases too and are
listed as such in `BOM.csv`.

## E01 Fastener system
- One screw size, M3: ISO 10642 countersunk and ISO 7380 button, lengths 6, 8, 10, 16, 20 and 35. Two M5 x 25
  button screws with nyloc nuts are the hinge pivots.
- **Type P:** the screw cuts its own thread in a printed pilot hole drawn 2.7 mm. Engagement is 5 to 9 mm
  wherever the part behind allows, 4 mm where it does not (listed at the foot of `docs/tables/FASTENERS.md`).
- **Type N:** the screw runs into a DIN 934 hex nut in a printed pocket open to the joint face, or, for the
  SD hatch, in a slot from the side. Used through 3 mm floors and for every joint that is opened in service.
- In the CAD each P screw is drawn at 3.0 mm in its 2.7 mm hole, so the kernel reports a small overlap per
  screw. That overlap is the thread. It is allow-listed by screw id and capped by the engagement length.
- Evidence still needed: thread strength and the best pilot diameter in the owner's filament (coupon G).

## E02 Base halves (seam at X = 148)
- A printed keel strap under the seam in the foot gap, ten type N screws from above (heads flush in the
  keyboard pocket floor and the bank bay floor), four pegs for alignment. `base_rail` across the top rear ties
  the halves again, held by three long screws from below and one from above.
- The decks are trapped, not screwed: front tongues in slots of the divider wall, rear tongues under notches
  of `base_rail`.

## E03 Lid halves (seam at X = 180.6)
- Box joint: two tabs of `lid_display` run into pockets of `lid_audio` and reach the outer back, so both lid
  parts still print flat on their backs. One hidden screw each, under the door bezel's latch stile.
- Spine and barrels: screws along Y from inside the lid cavities. Hinge ears: two screws along X through each
  ear's tang. Fascia plates and the door bezel: visible graphite countersunk screws.

## E04 Main hinge (B05)
- The M5 screws are pivots. Tightening them squeezes the two faces of each ear and gives a light drag, but
  drag is no longer what holds the lid: a printed part cannot hold a clamp load for months without relaxing,
  and with no bought spring there is nothing to take the relaxation up.
- Holding is by two printed pawls, one in `base_rail` under each ribbed barrel. Each is a flat PETG finger whose
  tip drops into notches cut in one ring of the barrel: at shut, 70, 85, 100 and 115 degrees. A pawl is
  unloaded whenever it sits in a notch, so nothing creeps while the lid is parked. It bends only while the
  lid is moving between notches.
- At 115 degrees the lid also rests on its stop rib under its own weight.
- Stop: a rib along the lid's spine and right barrel that lands flat on `base_rail` at exactly `open_angle`.
  Its section is computed from `open_angle`; there are no fixed trigonometric constants left. It lands only
  where `base_rail` sits on the solid rear wall. A short rib on the left barrel lands 0.2 mm later as the
  anti-twist backup.
- The pawls and the ears are the wear parts. Detent force is tuned by pawl thickness (`det_t`).
- Cost: the lid has five positions, not any position. Changing a pawl means taking the lid off (SERVICE.md).

## E05 Display and control cables through the hinge (B03)
- The base-side guide ends ON the hinge axis. On the axis the cable's exit point does not move when the lid
  turns; only its direction does, and the lid-side clamp sits at a fixed radius. The free span therefore keeps
  a constant length, with no sliding and no service loop. It bends half the opening angle each way.
- The guide is a slotted post on `base_rail`. Below the axis it takes one static bend and leaves `base_rail`
  through its FRONT face. Its front half is a removable cover, because an FFC's stiffened end (15 mm) cannot
  be threaded round a bend: the cables are laid in, then covered.
- From there the cables come down a short ramp onto the deck and lie flat under the name plate, which is now a
  hollow hood. A rib under the hood presses them onto the deck: the base-side strain relief. The display cable
  takes one 45 degree fold and drops through the deck into the Pi's top-entry socket. The auxiliary cable folds
  the other way to a breakout board on the deck.
- Lid side: the spine has a window for the post; inside it the barrel keeps only the sector the post never
  sweeps. The cables flex inside a closed chamber in the lid heel and are held by a 5 degree printed wedge
  pushed in from the display cavity.
- Both lips of the guide's slot are flared (0.8 mm chamfers), so the flexing cable bears on a slope and not on a
  printed corner. Break the edges with a blade all the same (ASSEMBLY step 0).
- Computed smallest radius over the whole travel 7.16 mm against a design limit of 5 mm (elastica model, both
  branches). No maker publishes a dynamic bend radius for this cable class; the limit is an engineering
  assumption and coupon B is the evidence.
- Cost: the name plate is 6 mm deeper front to back than in Option 3 and carries four visible screws.

## E06 Rear stabilizer (B06)
- The Option 3 rail (printed, 3.6 mm thick, 1.5 mm keeper lips) could not carry the load: about 30 MPa and
  8.6 mm of tip deflection at full weight transfer, more than the 4 mm foot gap. The base's rear edge would
  have reached the desk before the bar took the weight.
- The rail stays printed and gets its stiffness from depth instead: a T section 6.2 mm deep. Its web hangs in
  the foot gap; its flange runs in a slot cut 2 mm into the 3 mm floor. Two printed gib strips screwed under
  the base hold the flange up. `foot_h` rises from 4 to 5 mm.
- Stops and detents are printed: a lug on the rail meets the front of the inner gib at full travel; a sprung
  finger in that gib clicks into a notch in the rail at stowed and at deployed.
- The bar screws down onto the rail ends with two M3 each.
- Cost: 1 mm of closed height; a 1 mm skin over the rail slot in the floor.

## E07 Keyboard dock and stability interlock (M05, B02)
- Two quarter-turn latches in the finger recesses hold the keyboard down by its case border, never by its
  keycaps. Each is clamped to a blocker arm in the foot gap by one M3 x 35 screw and nut.
- With the rear bar stowed, each rail's front end is in its blocker's path: the latch stops before it lets the
  keyboard go. With a latch open, the blocker stands where the rail would be and the bar cannot be pushed home.
  So the keyboard can only be out with the bar deployed: the unstable state is designed out, not labelled.
- Printed ribs on the pocket walls take up most of the 1 mm clearance.

## E08 Audio door, latch and inserts (B01, M04, M07)
- Door: one printed frame, 4 mm. A front lip the window rests against; four corner straps behind it. The window
  is bowed in under the straps from inside, so it is replaceable without tools or glue.
- Hinge: axis in the gap beside the door at mid-thickness; three stationary knuckles on the lid, two on the
  door; the pin is a length of 1.75 mm filament pushed in from the lid's front edge.
- Latch: sliding bolt on two printed flexure arms, orange thumb pad in the stile window.
- Door zone grows from 3.5 to 4.5 mm and the bay shrinks from 22 to 21 mm, so lid thickness is unchanged. The
  inserts are open cradles hooked by two lugs and one sprung tab.
- An insert comes out by pressing the tab and tipping its far end out about the lugs until that end is over the
  lid's face (10.8 degrees), then drawing it off the lugs. The lugs sit near the bay's back wall, so the insert's
  hinge-end face swings toward the end wall as it tips: that face is tapered back, 3.6 mm at the door side, and
  each lug socket has 0.5 mm above and below the lug. Both give room for 12 degrees.
- R4 jacks face the hinge: headphone and USB-C plugs must be right-angle and leave through the chin slot. A use
  constraint, recorded as such.

## E09 Shutters (M03)
- Track plates 2.0 mm with mounting ears beyond the shutter's travel, screwed into the wall. The thumb slot's
  ends are the open and shut stops. A sprung strip cut into each shutter carries the detent bump.
- The strip is thinned to 1.2 mm on its outer face, the face that is up on the print bed, so the shutter prints
  flat with nothing hanging. It springs inward (0.5 mm at most) while the bump rides on the track plate between
  the two dimples. The garage is open behind it; where a wall stands behind it for the rest of its travel, the
  wall is relieved 0.8 mm. An earlier revision thinned the inner face, and Bambu Studio flagged the strip as a
  floating cantilever: that is why it changed.
- A 3 mm partition crosses the POWER / AUX garage between the A/V and HDMI plugs and props the garage roof under
  the hinge rail. It stops 1.2 mm short of the shutter groove to leave the strip its room.
- 1.5 mm more room beside the USB stack nearest the keyboard: a 16 mm wide plug had 0.5 mm to the garage wall.

## E10 Power (M06, M09)
- The cartridge blind-mates: a USB-A plug held in a printed dock meets a USB-A socket clipped in the
  cartridge's inner end. Pulling the cartridge disconnects the bank.
- The cartridge's detent is a bump on the bay floor and a sprung tab with a hole in the cartridge floor, so the
  cartridge has a flat underside and prints without support.
- One power input only, the Pi's own micro-USB: bank mode or external mode, never both (ELECTRICAL.md).
- Shutdown: the orange strip key on GPIO3 with the stock `gpio-shutdown` overlay.

## E11 Control strip (M12)
- Real parts if the owner fits them: EC11 encoder, four tact switches, one LED on a perfboard, wired by the
  auxiliary cable to the Pi's header; stock device-tree overlays only. No media, battery or status claims.
- The dial pushes onto a 6 mm D-shaft ("half shaft") encoder: its bore is drawn 6.05 mm with a flat, a light
  push fit once printed. A knurled-shaft encoder does not enter the keyed bore, so the D-shaft type is a purchase
  constraint. The earlier plain 6.1 mm bore held nothing.
- If the owner does not fit the electronics, two optional printed parts make the strip an honest dummy:
  `optional_ctrl_blank` goes on the two board posts and backs the four keys, and `optional_dial_pin` sits behind
  the dial carrier in place of the encoder, so the dial pushes on and turns. Nothing claims they do anything.
  Both are exported with the print files but are not in the assembly, which shows the electronics fitted.

## E12 Raspberry Pi mounting
- The Pi's holes are for M2.5, which the owner rule excludes, and the board must not be drilled. The Pi stands
  on four printed standoffs and is held by four posts under `deck_pi`, each with a peg through a board hole and
  a shoulder 0.2 mm above the hole pad. With the deck in, the board cannot lift or slide.

## E13 Analysis and evidence
- Volumes, centroids and boxes come from the kernel's `measure` of each build (`PARTS.csv`); nothing is
  transcribed by hand. Every export, measurement and check carries the hash of the command script that built
  it (`geometry_rev`), and the analysis refuses mixed revisions.
- Raw kernel replies are kept under `evidence/raw/`; `evidence/checks.json` is the judged summary.

## E14 Four geometry revisions inside this work package
The model was built and checked four times. Only the last is the deliverable; the others are recorded here
because they explain features that would otherwise look arbitrary.

| Revision | What the kernel or the slicer found | What changed |
|---|---|---|
| A (`f1d987d360`) | first whole-assembly interference run: name plate into the deck bosses; track ears into the orange layer's corner piece; rear openings smaller than real plug overmoulds; SD hatch boss across its own opening; a lead-park prong in the wall | fixed in the modules; see FINDINGS_CLOSURE under each finding |
| B (`d9e1ed911d`) | 89 of 89 interference states explained. Clearance measurements: the cable's stand-in ran on into its clamp; 0.2 mm between cable and a printed lip; 0.5 mm beside one USB plug. Bambu Studio: floating cantilever in both shutters and both keyboard blockers; the dial's bore held nothing (found on review, not by a tool) | lip flares; cable stand-ins end at the clamp; USB plug room; garage partition; shutter strips thinned on the other face with wall reliefs; keyed dial bore; keyboard blockers and the accent bar turned over on the plate |
| C (`b968c89268`) | two checks that were new in this revision. Insert removal: tipping an insert out about its lugs drove its hinge-end face into the bay's end wall (76 mm3 of overlap at 4 degrees, growing), for both inserts. Clearance: 0.10 mm under the Ethernet jack in its panel opening, which turned out to be the Pi stand-in drawn 0.2 mm low where a connector overhangs the board, not the panel | the inserts' hinge-end faces taper back below the lugs and the lug sockets have room for a 12 degree tip; the Pi stand-in's overhanging connectors start at the board's top face; the Ethernet opening goes from 0.3 to 0.5 mm all round anyway. The kernel's chamfer also failed on the cable guide's lip in this revision's first build, so the two lip flares are cut as prisms |
| D (final; the revision named in `START_HERE.md`) | see `docs/tables/CHECKS.md` | - |

Each superseded revision's evidence was deleted when the next was built, so that nothing in `evidence/` refers to
a model that no longer exists. Revision C's run was stopped once its two failures were understood; its remaining
sweeps were not run.

## Deviations from the Option 3 exterior
| Change | Why |
|---|---|
| Closed height +1 mm (feet 4 to 5 mm) | printed stabilizer rails that carry the load |
| Stop rib along the spine and right barrel, about 3.6 mm proud at the top rear when shut | a designed stop at a workable radius |
| Graphite cable post visible in a 22 mm window of the spine | a real, protected cable path |
| Door has a 6 mm graphite frame; the window is translucent, not clear | a replaceable window with no bought sheet |
| Visible graphite screws: four on the LCD bezel, four on the strip, two on the door stile, four on the name plate, eight on the track plates | mechanical attachment without glue or inserts |
| Name plate reaches 6 mm further back, to the hinge rail | it hoods the cables |
| Two finger tabs visible at the lid seam on the back | a lid joint that prints flat and bolts |
| Five small notches on one rib of each hinge barrel | the detents |
| Orange keyboard latches are taller (flush with their hubs) | they print without support |
