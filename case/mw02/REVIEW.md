# MagWrite MW-02: integrated design and engineering review

> **HISTORY. Not current.** This is the log of the Option 3 design cycle as it stood at commit `45b134a`, kept
> for the record. Its numbers, its mechanisms (the printed friction hinge, the keeper-lip rails, the ribbon
> slots marked unresolved) and its analysis were superseded by work package WP-MW02-001. Start at
> `START_HERE.md`; the engineering record is `docs/ENGINEERING_REVIEW.md`.

Status, 2026-11-30, revision 4: **review package. Not released for printing.** Revision 4 answers the owner's styling review (see "Revision 4" below): one-slab lid, one fascia, and a slide-out rear bar in place of the fold-out feet. Of 84 registry
values, 16 are placeholder estimates and none has been measured on the hardware. Revision 3
adds the printed friction hinge and the port positions found by lookup (see "Lookup"). The five
owner decisions are made (see the end). Revision 2 adds the offset audio-door pivot, feet and
fold-out rear feet, and the base split; the stability failure is now closed only when the rear
feet are folded out.

## Revision 4: one fascia, one slab, slide-out rear bar

Owner review of revision 3: the lid face read as two mismatched housings, and the orange fold-out
tabs at the rear did not belong. Reference photos of the original desk machine's back were
supplied (slotted grille, recessed spec plate). Changes, all rebuilt through the SolidCraft MCP:

- **One slab.** Both lid halves are now 29 mm thick with the same brow and heel chamfers. The step
  down the middle of the back is gone. The LCD needs only 20 mm; the spare 9 mm is the price.
  Closed height is 69 mm everywhere (73 with feet), where the LCD side was 60.
- **One fascia.** A single graphite band, 284.6 x 143 mm, fills one recess in an ivory frame:
  LCD bezel, control strip, amber door, latch rail, all with the same top and bottom edge and the
  same face plane (0.5 mm below the frame). The print seam of the lid falls on the bezel/strip
  joint, so it reads as a panel line. The fake speaker grille on the strip is gone (one LED
  window remains).
- **Door hinge gap.** The door's hinge edge sweeps a 3 mm arc. Revisions 2 and 3 checked the door
  only at 95 degrees; mid-swing it would have cut the frame. The strip plate now stops short and
  steps down under the gap, so the gap shows graphite. Checked at 30, 60, 85 and 95: 0.
- **Back.** One grille of 34 round-ended slots across both halves (it vents the LCD board, the
  strip cavity and the audio bay; the R4 insert's slots line up with it), and a recessed graphite
  spec plate that spans the seam and ties the halves. Its screws are not modelled.
- **Rear bar.** The two fold-out feet are replaced by one full-width graphite bar under the rear
  edge on two T-section slides that run in the 4 mm foot gap. Stowed, it is the rear foot and the
  base's lower trim line. Pulled straight back 55 mm it is the outrigger. Detent, end stop and
  keeper-strip screws are not modelled. It is still a manual step.

| Check (revision 4, 51 bodies) | Interferences |
|---|---|
| Closed, everything installed, bar stowed | 0 |
| Open 115, bar out | 0 |
| Open 115, audio door at 95 | 0 |
| Door at 30, 60, 85 against lid, strip, latch rail, insert, R4 | 0 |

Not re-run in revision 4: the full 15-degree hinge sweep, ports-open, Echo insert, keyboard-out and
battery-out states. The lid's rear edge now matches the audio half that passed the sweep in
revisions 1 to 3, but that is an argument, not a check.

| Lid open 115 | Mass | Bar stowed: margin, force to tip | Bar out: margin, force to tip |
|---|---|---|---|
| All installed | 2070 g | 31 mm, 4.4 N | 86 mm, 14.4 N |
| Keyboard out | 1570 g | 1 mm, 0.1 N | 55 mm, 7.1 N |
| Keyboard and bank out | 1323 g | -6 mm, tips | 48 mm, 5.2 N |
| Bank out, keyboard in | 1823 g | 30 mm, 3.8 N | 85 mm, 12.6 N |

Lid 884 g (estimate), hinge torque unchanged at 0.77 N.m closed. Where the sections below say
"rear feet", read "rear bar"; their revision 2 and 3 numbers are superseded by this table.

## Options 1 and 2 (owner: "keep this as option 1 ... push styling further")

**Option 1** is revision 4 exactly as described above, frozen in `options/option1_rev4/` (sources,
step files, `out/mw02_assembly.sc`, renders `19` to `23`). Nothing in that folder is edited again.

**Option 2** is the working `generate.py`: Option 1's packaging, unchanged, with more surface
styling. Assembly `out/mw02_option2.sc`, renders `24` to `27`. It adds:

- 5 mm chamfers down both sides of the lid back, so the lid is chamfered on all four edges.
- The grille sits in a field sunk 1 mm into the back (a stepped surface, not a flat one).
- The /// mark, as three slanted orange inlays, on a graphite name plate on the chin and on the
  spec plate. The plain orange bars are gone.
- An orange collar at each end of the hinge barrel (the barrel is 3.1 mm shorter each end).
- The whole rear deck in graphite (the bank deck was ivory), so it reads as one surface with the
  fascia above it.
- The front pinstripe turns both corners (36 mm along each side, 0.6 mm deep).
- Three-rib thumb grips on both shutters, with an orange index mark on the case at each grip's
  shut position.

Checks on Option 2 (62 bodies shown): closed 0; open 115 with the bar out 0. The door swing, the
hinge sweep and the service states were not re-run on Option 2; its door, bay and hinge geometry
are Option 1's. Mass and stability were not re-measured: the sunk field removes about 17 g from the
lid and the collars add under 1 g, so Option 1's table is slightly pessimistic for Option 2.

## Option 3: as close to the concept board as the hardware allows

Owner, with the board attached: "lets get as close to this as possible", and "lettering I can add as
a label after". Option 2 as it stood is frozen in `options/option2_detail/`. Option 3 is now the
working `generate.py`; assembly `out/mw02_option3_board.sc`, renders `28` to `31`.

Taken from the board:

- **Two-tone base.** Graphite plinth (0 to 6 mm), orange pinstripe (6 to 8 mm) all the way round,
  ivory above. It is one printed part with two filament changes by layer height; the model carries
  it as three bodies (`base_plinth`, `base_stripe` in two pieces, `base`) only to hold the colours.
- **Lid seam moved** from the middle to the strip/door joint (X 180.6), where the board has it. The
  left lid part is 180.6 mm wide and still fits the plate.
- **Closed top:** plain ivory with one grille panel over the audio bay, slots running across, and a
  graphite front clasp. The full-width grille and the spec plate of Options 1 and 2 are gone.
- **Control strip in the board's order:** intake slots, dial, three graphite buttons, one orange.
  The dial is at the top of the strip, which earlier revisions could not do because a knob there
  would hit the keys. It is now a 23 mm jog dial, 0.6 mm proud like the buttons, turned by a finger
  dimple. The divider wall has a 1.2 mm relief where the third button closes over it.
- **Screen:** the bezel now shows the whole glass (118.7 x 75.2 mm) instead of only the active area,
  so the black border of the panel reads as screen. The lit area is still 109 x 65.8.
- **Hinge:** ribbed barrels in a warm grey at each end (separate wear parts), shell-coloured centre.
- **Name plate** raised on the rear deck between keyboard and hinge, with a sloped front. It also
  roofs the ribbon where it comes up through the deck.
- **Lettering:** not modelled. Label seats 0.3 mm deep: 92 x 18 on the name plate, 80 x 13 on the
  lid top.

Where it still differs from the board, and why:

- The screen is about half the width of the lid, not two thirds. That is the real 5 inch panel.
- The lid is 69 mm closed, not the slim slab drawn. The R4 bay needs 29 mm over a 40 mm base.
- The DATA / NETWORK shutter is on the left, not the right: the Pi's USB end faces left.
- The keyboard well is shell-coloured, not graphite. Nothing in the well is a separate part.
- No side vents at the front corners: there is nothing behind them to vent.
- The rear bar exists; the board has no stand because it never considered tipping.
- "MW-02" on the chin and all other lettering are labels, by the owner's decision.

**Option 3 is the chosen design** (owner, 2026-11-30: "option 3 is my fave"), and the universal
audio bay stays (owner: "Keep universal bay"; an Echo-only lid would have saved about 5 mm of
closed height and 176 g in the lid, nothing in width or depth).

Validation of Option 3, 2026-11-30 (`check_scripts.py` writes the step files):

| Check | Bodies | Interferences |
|---|---|---|
| Closed, everything installed, bar stowed | 58 | 0 |
| Open 115, bar out | 58 | 0 |
| Hinge sweep 15, 30, 45, 60, 75, 90, 105 | 58 | 0 at every step |
| Hinge at 120 (past the 116 stop) | 58 | 2: each ear heel 0.25 mm3 into its stop. The stop working |
| Audio door at 30, 60, 85, 95 against the lid parts round it (lid closed) | 14 | 0 |
| Open 115, door at 95, R4 in | 58 | 0 |
| Open 115, door at 95, Echo Mini insert in | 58 | 0 |
| Open 115, bar out, keyboard lifted out | 58 | 0 |
| Open 115, both shutters open | 56 | 0 |
| Closed, both shutters open | 56 | 0 |
| Open 115, bar out, bank cartridge drawn 140 mm | 58 | 0 |
| Lid and decks off (internal layout) | 32 | 0 |

The first closed check found one hit: the third button closing 0.6 mm into the divider wall behind
the keyboard (14.4 mm3). Fixed with a 1.2 mm relief in the wall; the table is after the fix.

Mass and stability, re-measured on Option 3 (`validation.json`):

| Lid open 115 | Mass | Bar stowed: margin, force to tip | Bar out: margin, force to tip |
|---|---|---|---|
| All installed | 2100 g | 31 mm, 4.5 N | 86 mm, 14.6 N |
| Keyboard out | 1600 g | 1 mm, 0.2 N | 56 mm, 7.3 N |
| Keyboard and bank out | 1353 g | -5 mm, tips | 49 mm, 5.4 N |

Lid 888 g (estimate), hinge torque 0.78 N.m closed, 138 N clamp per M5 screw for 1.5 times that.
These supersede the Option 1 table above. Buttons and rail guides were not re-measured (under 5 g).

**Door flipped, bezel added (owner: "Yes, flip it ... try to fit a bezel around it too").** With the
hinge on the strip side the open door stood across the dial, the buttons and the right edge of the
screen. It now hinges on the OUTER edge and stands clear of everything at 95. The orange latch moved
to the strip side. Round the door is one graphite frame (`door_bezel`): a 10 mm latch stile, 2.5 mm
rails top and bottom (all the R4 leaves: the bay is 135 of the fascia's 143 mm), and a sunk floor
under the hinge edge. The bay moved 7.5 mm outward to make room; the door leaf is 93 x 137.
Re-checked after the change, full rebuild: closed 0; door at 30, 60, 85, 95 against the lid parts 0;
open 115 with door at 95 and the R4 in 0; same with the Echo insert 0; open 115 with the bar out 0.
The hinge sweep, shutter, keyboard-out and battery-out checks above were run before the flip and
not repeated; nothing they touch changed. The whole of `renders/option3/` was re-rendered after the flip (2026-11-30), and each state was
checked again as it was set up: bar out, Echo insert, keyboard out, bank out, shutters open (lid
open and closed) and internal layout, all 0. The full 15-degree hinge sweep is the one check not
repeated after the flip. `12` now hides the name plate so the Pi and bank show; `13` is spread
1.7 times wider than before but the door and fascia layers still sit close together.

**X1C printability audit (owner: "make sure this is printable on a bambulab x1c").** See
`PRINTING.md` for the per-part plan. Every part fits the 256 mm plate (base in two halves; `base_rail`
and `rear_bar` diagonally). The audit changed the model: the shutter track lips are now separate
flat plates (`track_rear`, `track_side`), the rear window is 21 mm tall instead of 26.5, the sunk
grille panel is an outline groove, the label seats are 0.4 mm, and the orange index marks are gone.
After a full rebuild: closed 0; shutters open with the lid closed 0; shutters open with the lid at
115, 0. Renders `05`, `07` and `08` are after these changes; the others predate them (the only
visible differences are the dark track plates round the port openings and the grille outline).

Renders of Option 3 are in `renders/option3/`, numbered like the original review set (`01` front,
`02` rear with the bar out, `03` fascia square-on, `04` closed side, `05` to `06b` shutters open,
`07`/`08` closed, `09`/`10` audio door open with each player, `11`/`11b` keyboard and battery out,
`12` internal, `13` exploded). `06` and `06b` leave the lower third of the frame empty. No print-segmentation render or dimensioned drawing has been
made for Option 3; `renders/14_dimensioned_drawing.svg` and `17` are older revisions.

What this is: a true-scale packaging model of the MW-02 clamshell, built through the SolidCraft
MCP server from `registry.py`, with proxy solids for every bought part, checked for interference
closed, through the hinge sweep and in each service state. It is deliberately a packaging and
proportion model. Fasteners, insert bosses, snap details, hollowing and surface detail are not
modelled yet; those belong to the release stage, after this review.

## Files

| File | What |
|---|---|
| `registry.py` / `REGISTRY_TABLE.md` | The single dimension registry: value, status, source |
| `generate.py` | Parts and proxies as SolidCraft commands, all derived from the registry |
| `mcp_scripts.py` | Writes the step files the MCP server runs (`scripts/full.json`, `scripts/state_*.json`) |
| `analyze.py` / `validation.json` | Mass, centre of gravity, tipping, hinge torque, plate fit |
| `drawings.py` | Dimensioned outline drawing, from the same numbers |
| `out/mw02_assembly.sc` | The 44-body closed assembly (revision 3), saved from the MCP session |
| `renders/` | The views below |

The SolidCraft MCP server may only read and write its own working folder, so the step files are
copied there to run and the results copied back.

## Audit of the existing CAD (`case/model`, `case/*.md`)

The existing model is a fixed desk terminal: Pi bolted behind the screen in a raked head, screen
on the right, a missile-switch console, a separate tray for an unmeasured 240 x 85 keyboard
(HW-004). It has no clamshell, no audio bay and no power-bank carrier, and `PRODUCT.md` still
describes that product. None of its geometry fits MW-02. Reused:

- the Waveshare and Raspberry Pi figures already read from the vendor drawings (`DIMENSIONS.md`);
- the parametric generate-then-build approach, with a status on every dimension;
- the microSD keeper tongue (the Pi 2's push-push latch is worn), now on a floor hatch;
- the open measurement list (`MEASURE.md` sections B and C still apply to the panel and Pi).

Not reused: head, base, tray, visor, back cover, panel bars. `PRODUCT.md` needs rewriting for
MW-02 (TH40 instead of HW-004, audio players, clamshell) once this direction is confirmed.

## Result against the brief's targets

| Target | Brief | Model | Verdict |
|---|---|---|---|
| Width | 285 to 300 | 296 | Met |
| Closed depth | 160 to 175 | 183 | **Over by 8.** Accepted (D2). Keyboard pocket 99 + Pi 56 + a 14 mm recess so the power plug stays in with the shutter shut |
| Closed thickness | 45 to 55 "if the stack permits" | 69 everywhere (one-slab lid, revision 4), plus 4 mm feet | **Not achievable.** Floor 3 + TH40 35 + gap 2 = 40 before any lid; the R4 bay alone needs 29. Accepted (D2) |
| Lid height | about 160 | 175 to the hinge axis | Follows the depth |
| Opening angle | 110 to 120 | 115, swept to 120 | Met geometrically; no hinge chosen |
| Wall | 2.5 to 3 | 3 | Met |

Open, the lid top is 214 mm above the desk and overhangs the back of the base by 85 mm. The
fold-out rear feet reach 58 mm behind the base, so they sit under that overhang.

## Findings that change the design

1. **The Pi cannot have data ports on the right and power ports at the rear at once.** With the
   board component-side up, USB/Ethernet on the right puts micro-USB, HDMI and A/V facing the
   keyboard. The model puts the Pi at the **rear left**: DATA / NETWORK on the left side,
   POWER / AUX on the rear. This also puts the Pi's DSI connector directly under the LCD, so the
   ribbon runs straight down through the hinge instead of crossing the machine with folds.
   The alternative that keeps the art's right-hand shutter is the Pi upside down, which puts the
   microSD on top and the processor against the floor. **Owner decision D1.**
2. **The LCD is not the largest thing on the lid at true scale.** Visible area 109 x 66 mm; the
   R4 is 68 x 130. The graphite bezel is 140 x 124 so the display reads as the main element,
   but the amber door is as tall as the whole bezel (`renders/03_ortho_front.png`).
3. **The Echo Mini does not fit the provisional 72 mm pocket.** It is 80 mm long. The bay is
   therefore a common 86 x 135 x 22 and each player sits in its own insert, the Echo Mini
   landscape.
4. **It tips backward with the keyboard lifted out, unless the rear feet are out.** Revision 2
   adds two fold-out rear feet, 62 mm long, that swing out from under the rear edge in the 4 mm
   gap the base feet create. With them out it is stable in every case; with them stowed it is
   not. They are a manual step. See Stability.
5. **The knob cannot sit at the top of the strip.** There are 2 mm between keycaps and lid. The
   knob is at the bottom, over the rear deck, which is dropped 10 mm to make room for it, for
   plugs left in the R4 and for the door hardware. Buttons and latch are flush.
6. **A plain door hinged on its edge binds.** Pivoted on its mid-thickness it cut 1.4 mm into
   the frame at 100 degrees. Revision 2 moves the pivot to the hinge-side edge of the door's
   outer face (two 3 mm knuckles, with reliefs in the frame) and stops it at 95 degrees: zero
   interference. Open, the door stands square to the lid beside the control strip.
7. **A sliding lid needs a skirt.** The front lip is 16 mm so the keyboard is comfortable; the
   closed shell is sealed by a 24 mm skirt on the lid's front edge, which stands forward as a
   brow over the screen when open. The art shows a flush lid.
8. **Power-bank space is 171 x 71 x 24.5 mm.** A slim 10 Ah bank (about 140 x 66 x 16) fits with
   30 mm for the lead; thicker or wider banks do not. The carrier slides out of the right side.

## Validation evidence

Interference, exact solids, SolidCraft `inspect.interference`:

| State | Bodies | Overlapping pairs |
|---|---|---|
| Rev | State | Bodies | Overlapping pairs |
|---|---|---|---|
| 1 | Closed, keyboard, R4, bank, nano receiver and right-angle power plug installed, shutters shut | 36 | 0 |
| 1 | Hinge sweep 15, 30, 45, 60, 75, 90, 105, 120 degrees | 36 | 0 at every step |
| 1 | Open 115, both shutters slid open | 34 | 0 |
| 1 | Open, audio door at 100 on a mid-thickness pivot | 36 | 1: door into its frame, 366 mm3 |
| 2 | Closed, everything installed, feet stowed | 42 | 0 |
| 2 | Lid at 20 and at 120 | 42 | 0 |
| 2 | Open 115, audio door at 95 on the offset pivot, rear feet out | 42 | 0 |
| 3 | Closed, everything installed, printed hinge | 44 | 0 |
| 3 | Lid at 60 | 44 | 0 |
| 3 | Open 115, audio door at 95, rear feet out | 44 | 0 |
| 3 | Lid forced to 120 | 7 (hinge parts) | 2: each ear heel 0.2 mm into its stop, which is the stop working |

Not re-run on revision 2: the intermediate sweep angles (the only lid change is the two door
knuckles, which the closed, 20 and 120 degree checks cover), the shutters-open state and the
Echo Mini insert with the door open. Not run at all: keyboard-removed and battery-removed
states (parts are simply withdrawn), and the lid sweep with the door open.

Mass and stability (`validation.json`). Printed parts are taken at an estimated 0.70 g/cm3 of
their solid volume, which already stands in for infill; bought parts use the registry masses,
of which the LCD and bank are estimates. Force is a push square to the R4 screen at its centre.

| Case, lid open 115 | Mass | Rear feet stowed: margin, force to tip | Rear feet out: margin, force to tip |
|---|---|---|---|
| Everything installed | 2.04 kg | 25 mm, 3.4 N | 87 mm, 14.4 N |
| Bank out | 1.79 kg | 24 mm, 2.9 N | 86 mm, 12.5 N |
| Keyboard out | 1.54 kg | **6 mm behind, tips unaided** | 56 mm, 7.0 N |
| Keyboard and bank out | 1.29 kg | **13 mm behind, tips unaided** | 49 mm, 5.1 N |

With the feet stowed even the fully loaded machine goes over at 3.4 N, about a firm tap. So the
rule is: feet out whenever the lid is up. A linkage that throws them out as the lid opens would
remove the manual step and is not designed. The lid carries 0.87 kg (estimate) with the R4
high up. Hinge holding torque needed: 0.77 NÂ·m with the lid near closed,
0.36 NÂ·m at 115, before any touch load.

Printer fit (plate 256 x 256, front-left exclusion about 18 x 28 per a forum report, unverified):
every part fits flat. The **base tub is split at the centreline** into two 148 x 183 x 56
halves (`renders/17_print_segmentation.png`); the cut is a plain plane so far, with no lap,
tongue or screws modelled. The hinge rail and lid spine bridge the seam and at 251 mm fit
only along the plate diagonal.

## PartPicker lookup (2026-11-30)

Read from the live PartPicker inventory. It confirms variants; it holds no dimensions, and
its own records say to measure the Pi and the panel.

| Part | PartPicker | What it settles |
|---|---|---|
| Raspberry Pi 2 Model B | HW-265, "V1.1", bench-tested, microSD latch worn, currently screwed to the back of HW-266 | Revision. For MW-02 the Pi comes off the panel and moves to the base |
| Waveshare 5inch DSI LCD | HW-266, "Rev2.2", 800x480 capacitive, about 1.2 W over DSI, M2.5 standoffs | Variant: the base model, not the (B), (C) or (D) |
| Snowsky Echo Mini | HW-206, owned | Present; no dimensions on record |
| Rotary encoder | HW-034, "EC11 style, likely", unconfirmed (5 pins = encoder, 3 = potentiometer) | Not confirmed to be an encoder |
| Keyboard | HW-004, "40% mechanical, black / cream / red keycaps, brand unknown" | Probably the TH40; the record does not name it |
| Epomaker TH40, HiBy R4, power bank, Wi-Fi dongle | no record | Not in the inventory |
| Heat-set inserts, screws | HW-162 (M2 to M6 kit), HW-164 (M2 to M5 button-head kit), HW-166 (M3 x 5) | M5 hinge screws and M2.5 Pi inserts are in stock; nyloc nuts and spring washers are not listed |
| Filament | HW-140 SUNLU PLA+ beige, HW-142 SUNLU PETG black | Ivory PETG is not in stock: the shell colour is beige PLA+ unless PETG is bought |

## Lookup: what the web search added (2026-11-30)

Sources are in `registry.py` where a number changed. "Guide" is HiBy's own R4 guide.

| Part | Found | Effect on the design |
|---|---|---|
| TH40 | USB-C and the 3-way mode switch are at the **left end of the rear edge** (two reviewers; no mm). Typing angles 7 and 11 degrees on two flip-out feet. ABS case, Cherry-profile keycaps. **No dongle storage in the case.** Four rubber feet | The placeholder notch moved to the left. That end sits over the Pi, so there is no room for a plug well: the keyboard runs on its 2.4 GHz dongle while docked and is lifted out to charge, unless a right-angle USB-C lead (HW-112) proves to fit. The dongle lives in a Pi USB socket behind the DATA / NETWORK shutter |
| HiBy R4 | Guide: bottom edge 4.4 mm, 3.5 mm, USB-C; left edge microSD and volume; right edge power, previous, play, next; a lever on top. Line-out shares the phone jacks. The display can be locked flipped top to bottom | The insert now opens on the bottom, left and right edges. Flipping the display would put the jacks at the top of the lid instead of in the chin: an option, not adopted |
| HiBy R4 heat | No temperature figure from HiBy. A reviewer: "does get warm at times". Forum reports of Class A running hot, one above 45 C in 15 minutes (unverified) | PLA+ softens at about 55 C. **Print the audio housing, door frame and R4 insert in PETG**, and bench-test with the door shut |
| Echo Mini | Buttons on top, both jacks on the right, USB-C and microSD on the left (one reviewer with the unit; one source disagrees) | The insert now opens on the top, right and left |
| Pi 2B | USB and Ethernet overhang the board by 2 mm (a Raspberry Pi engineer, forum post). microSD on the underside and protrudes; no figure. USB stack 17 mm high including the board | `pi_usb_over` is now sourced. HDMI, micro-USB and A/V overhangs, the microSD position and the DSI connector position were not found in text: measure |
| Waveshare LCD | Nothing new: connector position, thickness and standoff height are in pictures only. No report of a 15-pin ribbon longer than 160 mm on a Pi 2B | Still to measure. The ribbon run must stay within 160 mm |
| Printed hinges | Three open designs found (screw-clamped gap, TPU core, slider on shaft), none with a torque or lid-mass figure. Cyberdeck builders report printed hinges loosening or snapping and switching to salvaged metal hinges | Supports a clamped, re-tightenable design with a metal screw as the axle, and a coupon test first. A metal torque hinge stays the fallback |
| Power banks that fit the 171 x 71 x 24.5 bay | Nitecore NB10000 Gen4, 116 x 46.8 x 14.5, 143 g, 3 A, pass-through stated. Nitecore Carbo 10000, 124 x 59 x 11.5, 157 g. Xiaomi Ultra Slim 5000, 113 x 53 x 10. Port edges not stated for any | Candidates only; the owner has not chosen. Most 10 Ah banks from Anker, INIU, UGREEN and Baseus are 69 to 71 mm wide and do not fit the 66 mm carrier |

## Printed friction hinge (owner: print it if possible)

No bought torque hinge. Each side is a three-leaf knuckle: a lid ear (a separate, replaceable
wear part, printed on its side so the layers wrap the axle) sits in a slot between two leaves
of the base tower, and an M5 screw through tower, ear and the end of the lid spine clamps the
stack with a nyloc nut and a spring washer. Three friction faces a side.

- Holding torque wanted: 1.16 N·m, which is 1.5 times the 0.77 N·m the lid needs near closed.
- Clamp force for that at an assumed friction coefficient of 0.25: about 136 N per screw,
  0.8 MPa on the faces. Both are small for an M5 screw and for PETG.
- A heel on each ear lands on the floor of its slot at 116 degrees, so a push on the open
  screen loads a stop, not the friction.
- Not printed: the two M5 screws, nyloc nuts, spring washers and plain washers.
- Checked in CAD: no interference closed, at 60 or at 115; at 120 the heels are 0.2 mm into
  their stops (`renders/18_printed_hinge_open.png`).
- Unproven: the friction coefficient, how fast the faces wear, and whether the clamp force
  relaxes as the plastic creeps (worse in PLA+ than PETG, and worse warm). A two-leaf test
  coupon answers all three before anything else is printed.

## Not validated

- **Any fit to real hardware.** Nothing has been measured.
- **Thermal.** The R4 runs Class A behind a closed door; the lid has ten vent slots and the
  insert eight, unsized. One reviewer comment says it gets very hot after an hour. The Pi has
  floor and deck slots, also unsized. PETG softens near 69 C. Needs a bench test.
- **Power.** Official figures for the Pi 2B are 1.8 A recommended supply and 1.2 A across the
  USB ports, not the 2.5 A in the brief; neither is a measurement of this system. The model's
  arrangement is one micro-USB socket, so bank and external supply are mutually exclusive by
  construction.
- **DSI ribbon through the hinge.** Only a slot is cut. How the ribbon passes the barrel, its
  bend radius and flex life are undesigned; standard FFC is not rated for repeated flexing.
  Waveshare ship 50 and 160 mm ribbons; the run here is roughly 120 to 160 mm.
- **Hinges.** Printed friction hinge as above; friction, wear and creep untested.
- **Control strip.** Encoder and three buttons are shown; no interface is validated. It is a
  separate plate and can ship blank.
- **Shutter detents, track strength, door latch, keyboard retention, insert retention.**
- **Aesthetic detail.** Palette, stepped vented lid, chamfered corners, orange accents and the
  barrel are there. Typography, labels, seam treatment and bezel recess detail are not.

## Open measurements (block release)

Each is an ESTIMATE row in `registry.py`.

- TH40: the owner confirmed 258 x 97 x 35. Still open: case height; where on the back edge the USB-C
  and mode switch are (the model has a placeholder notch; a plug there competes with the bank
  bay).
- LCD: variant confirmed Rev2.2. Still open: which glass edge is "top", connector position,
  depth behind the board.
- Pi 2B: confirm the B+ layout on the board; connector overhangs; microSD position and
  overhang; board thickness.
- R4 and Echo Mini: edges are now sourced; positions along each edge, and any cases, are not.
- Power bank: model, size, where its sockets are.
- Hinge: friction coefficient and creep, from a printed coupon.
- Encoder and knob, if kept.

## Decisions for the owner

- **D1, decided 2026-11-30** (owner left it to the designer): Pi at rear left, component side
  up, DATA / NETWORK on the left side, POWER / AUX on the rear, as modelled. Reasons: the
  microSD stays on the underside behind the keeper hatch, the processor faces up into free air
  rather than down at the floor, and the DSI ribbon runs straight from the LCD to the Pi with
  no folds. Cost: the art's right-side shutter moves to the left.
- **D2** Accept 183 deep and 60/69 thick, or drop the in-lid R4 bay to get thinner.
  Recommended: accept; the bay in the lid is the approved look.
- **D3** Stability: a fold-out rear foot, a lower opening angle, moving the audio bay to the
  base, or accepting "do not open without the keyboard". Recommended: a fold-out rear foot.
  Done in revision 2 (hollowing the lid would double-count the infill allowance, so the feet
  are sized on the mass as it stands).
- **D4** Lid skirt and brow (as modelled), or a flush lid with the keyboard visible at the
  sides when closed. Recommended: keep the skirt; the closed machine has to look finished.
- **D5** Audio door hinge: left edge as in the art, or top. Recommended: left edge with an
  offset pivot and a 95 degree stop, so it matches the art and clears the frame.

D2 to D5: the owner accepted all four recommendations on 2026-11-30. They are decided.

## Renders

`01` front three-quarter, `02` rear three-quarter, `03` front orthographic, `04` side
orthographic, `05`/`06` port covers shut and open, `07` closed, `08` closed side orthographic,
`09` audio door open with R4, `10` with Echo Mini, `11` keyboard and battery removed,
`12` internal layout, `13` exploded, `14` dimensioned drawing, `16` top orthographic open, `17` print segmentation.

`01` to `13` are revision 1: they show the machine without feet and, in `09` and `10`, the old
door pivot. `15` to `17` are revision 2; `18` is the revision 3 printed hinge at 115. Keyboard-removed and battery-removed are still one
view (`11`).

Revision 4: `19` front three-quarter, `20` fascia square-on, `21` rear with the bar out, `22` closed
front, `23` closed rear. **`01` to `13` and `16` to `18` show the old two-housing lid and are
superseded for appearance**; they have not been re-rendered. `15` (fold-out feet) is deleted.
