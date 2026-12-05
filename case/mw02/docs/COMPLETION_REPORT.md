# MW-02 integrated completion report

Work package WP-MW02-001, section 29. Tables marked "generated" are written by `docs_gen.py` from
`validation.json`, `evidence/` and `scripts/meta.json` of the final geometry revision; nothing in them is typed in.

## 1. Executive disposition

**ENGINEERING COMPLETE - PHYSICAL VALIDATION REQUIRED.**

Why not lower: every mechanism the review found missing is now functional geometry with fasteners; the model
builds reproducibly; the analysis reads the kernel's own measurements; every interference and clearance check
ran on one final revision; every printed part was exported, oriented, plate-checked and sliced; the documents,
coupons and owner package exist.

Why not higher: nothing has been measured on the real hardware, printed, assembled, powered or tested. "Prototype
print ready" would need the owner's measurements entered and the coupons passed, because six of the findings
(hinge, stabilizer, cable, door, shutters, keyboard dock) can only be closed on printed parts, and several
dimensions of bought parts are still estimates. Gate E was not attempted.

What may be printed now: the coupons. Not the enclosure.

## 2. Implementation summary

Owner rule received during the work (2026-11-30): almost entirely 3D printed; the only bought mechanical
hardware is M3 to M6 screws and nuts. It replaced heat-set inserts, a bought hinge, an acrylic window and soft
pads, and it replaced an earlier draft of this work that used disc springs, aluminium rails and steel pins
(DECISIONS E00).

| Area | What was built | Decision |
|---|---|---|
| Fasteners | one screw size (M3) in two joint types: self-threading in a printed pilot, or into a hex nut in a printed pocket; two M5 pivots; a filament door pin | E01 |
| Base and lid structure | keel strap and hinge rail across the base seam; box-joint tabs and spine across the lid seam; decks trapped by tongues | E02, E03 |
| Main hinge | M5 pivot screws; two printed pawls dropping into notches at shut, 70, 85, 100, 115 degrees; a stop rib computed from the opening angle | E04 |
| Display cable | a covered guide that ends on the hinge axis, so the flexing span keeps its length; closed chamber and wedge clamp in the lid; hooded run under the name plate | E05 |
| Rear stabilizer | printed T rails in floor slots under screwed gibs; lug stop; sprung detent finger | E06 |
| Keyboard dock | two quarter-turn latches, each tied to a blocker that interlocks with the stabilizer rail: the keyboard can only be out with the bar out | E07 |
| Audio bay | one-piece door frame with replaceable printed window, filament-pin hinge, flexure latch; open-cradle inserts for the R4 and the Echo Mini | E08 |
| Native I/O | screwed track plates, captive shutters with stops and printed detents, plug-sized openings | E09 |
| Power | blind-mate cartridge with a printed USB dock; one power input, two exclusive sources; shutdown key | E10 |
| Control strip | encoder, four keys, LED on a board behind the strip, or two printed dummies in their place | E11 |
| Pi | on standoffs under four pegged deck posts; no screws | E12 |
| Pipeline | registry in seven classes; build script hashed as the geometry revision; PARTS.csv from the kernel's measure; analysis, checks, exports, slicing and documents all refuse another revision | E13 |

The model was built and checked four times in this work package. Each run's findings changed the geometry:
the first whole-assembly interference run, the clearance measurements and the slicer's dry run, and then two
checks that were new in the third revision (insert removal, and a clearance that exposed an error in the Pi
stand-in). DECISIONS E14 has the table. Only the last revision is delivered.

## 3. Findings closure

Full entries, with what is not shown in CAD: `FINDINGS_CLOSURE.md`. Status words are the work package's.
No finding is VERIFIED by a physical result; the three marked VERIFIED are facts about the pipeline or
computed dimensions.

| ID | Severity | Implementation | Changed files and functions | Evidence | Status | Remaining dependency | Blocks the enclosure print |
|---|---|---|---|---|---|---|---|
| B01 | Blocker | door frame, window, pin hinge, flexure latch, bezel | `eng_door.py`: `door`, `hinge`, `bezel`, `latch` | `chk_sweep_door_r4`, `chk_sweep_door_echo`, `chk_static2`; strains in NUMBERS.md | PHYSICAL TEST REQUIRED | coupon F | Yes, until F1 to F3 pass |
| B02 | Blocker | structural rear bar; latch-to-rail interlock | `eng_stab.py`, `eng_dock.py`: `latch`, `interlock_numbers`; `analysis.py` | stability table (every configuration); `chk_interlock` | PHYSICAL TEST REQUIRED | S1 to S7 on the machine | No (needs the machine) |
| B03 | Blocker | guide ending on the hinge axis, chamber, clamps, hooded run | `eng_cable_geom.py`, `eng_cable.py`, `eng_struct.hood` | elastica radius; `chk_cable_flex` at five angles; clearance rows | PHYSICAL TEST REQUIRED | coupon B; LCD socket and cable measurements | Yes, until B1 to B5 pass |
| B04 | Blocker | every body attached: 88 fastener entries | `eng_common.py`: `joint_p`, `joint_n`; every `eng_*.py` | all checks pass with only thread-forming overlaps | CAD VERIFIED | coupon G sets the pilot diameter | Yes, until G1, G2 pass |
| B05 | Blocker | friction hinge replaced by pivots, detent pawls and a designed stop | `eng_hinge.py`: `stack`, `detents`, `stop_rib`, `pawl_numbers` | `validation.json` lid, hinge, stop; `chk_sweep_lid` | PHYSICAL TEST REQUIRED | coupon A | Yes, until A1 to A7 pass |
| B06 | Blocker | T rails, gibs, stop, detent | `eng_stab.py`: `gibs`, `rail`, `bar`, `rail_section`, `detent_numbers` | `validation.json` stabilizer; `chk_sweep_slides` | PHYSICAL TEST REQUIRED | coupon C | Yes, until C1 to C5 pass |
| M01 | Major | hand-typed table deleted; PARTS.csv from the kernel | `parts.py`, `analysis.py` | same revision on every file | VERIFIED (pipeline) | none | No |
| M02 | Major | plug stand-ins in every native socket; openings resized | `eng_io.plugs`, `eng_io.usb_room`, `generate.io_rear` | cables-connected states; plug clearance row | CAD VERIFIED | the owner's plugs: coupon D/H | Only the I/O panels and track plates |
| M03 | Major | captive shutters, stops, detent strips that print flat | `eng_io.tracks`, `eng_io.detents` | `chk_sweep_slides`; slices without warning | PHYSICAL TEST REQUIRED | coupon D | Only the shutters and track plates |
| M04 | Major | open-cradle inserts with control channels | `eng_bay.py` | players seated; `chk_sweep_audio_r4`, `chk_sweep_audio_echo` | IMPLEMENTED - NOT VERIFIED | control positions unmeasured | Only the two inserts |
| M05 | Major | latches, recesses, ribs, interlock | `eng_dock.py` | `chk_sweep_keyboard`; keycap clearance rows | PHYSICAL TEST REQUIRED | coupon E; TH40 measurements | Yes (pocket is in the base halves) |
| M06 | Major | cartridge, dock, detent, pull | `eng_power.py` | `chk_sweep_slides` (cartridge) | CAD VERIFIED | choose the bank | Only the bank's packing |
| M07 | Major | LCD on its own pillars via two bars; inserts on lugs and a tab | `eng_lcd.py`, `eng_bay.py` | LCD clearance row; static checks | CAD VERIFIED | LCD measurements | Only the two carrier bars |
| M08 | Major | air path with free areas | `generate.py`, `eng_ctrl.plate` | areas only; no thermal model | PHYSICAL TEST REQUIRED | T1 to T7 | No |
| M09 | Major | one input, two exclusive sources, lead park, shutdown key | `eng_power.py`; ELECTRICAL.md | none possible in CAD | PHYSICAL TEST REQUIRED | EL1 to EL13; choose the bank | No |
| M10 | Major | generated states, sweeps, clearances, rule-based judging | `states.py`, `evidence.py` | `evidence/` on one revision | CAD VERIFIED | flexing parts are coupon items | No |
| M11 | Major | kernel exports, print orientation, plate check, slicing, audit | `manufacture.py`, `slice.py`, PRINTING.md | `plate_fit.json`, `slicer_results.json` | CAD VERIFIED | first prints (P1 to P5) | No |
| M12 | Major | real controls, keyed dial, or printed dummies | `eng_ctrl.py` | strip checks; `chk_keys` | CAD VERIFIED | EL9, EL10 if fitted | No |
| M13 | Major | size and weight computed and explained; not reduced | `analysis.py` | envelope and mass below | VERIFIED (computed) | none: the deviation stands | No |
| N01 | Note | open envelope from kernel boxes | `states.envelope` | `chk_envelope` | VERIFIED (computed) | none | No |
| N02 | Note | support polygon from real feet and bar; front-edge case tabulated | `analysis.py`: `hull`, `support`, `edge_margins` | STABILITY.md | CAD VERIFIED | S1 to S7 | No |

## 4. Requirement traceability

`REQUIREMENTS_TRACEABILITY.md` has one row per requirement of the work package (sections 2 to 28) and of the
original brief: 236 rows.

| Status | Rows | Meaning |
|---|---|---|
| DONE (CAD) | 99 | in the model and checked by the kernel or the analysis |
| DONE (DOC) | 67 | delivered as a document, table or procedure |
| PARTIAL | 29 | part done; the row says what is not |
| OWNER | 16 | waits for a named measurement or choice; geometry provisional and parametric |
| DEVIATION | 12 | met differently, by the owner's printed-only rule |
| PHYSICAL | 6 | closes only on a named owner test |
| mixed (CAD with OWNER or PHYSICAL) | 5 | |
| NOT DONE | 2 | the review's full text was not available; cable bend space beyond the plugs is not modelled |

The brief's requirements that are not met, stated plainly: closed depth and thickness exceed the provisional
targets (FINDINGS M13); the door window is translucent, not clear; the hinge has five positions, not a stepless
friction hold; there are no heat-set inserts (the last three by the owner's rule).

## 5. Quantitative results against the Option 3 baseline

Generated.

<!-- gen:mass -->
| | This revision | Option 3 baseline (its own, hand-transcribed analysis) |
|---|---|---|
| Width x depth, body | 296.0 x 183.0 | 296.0 x 183.0 |
| Box, shut, with feet, clasp screws and shutter grip | 296.4 x 185.0 x 74.0 | height 73 |
| As carried: R4, keyboard, 220 g bank | 2.32 kg | 2.10 kg |
| As carried: Echo Mini, keyboard, 220 g bank | 2.17 kg | not reported |
| Case and electronics only: no player, no keyboard, no bank | 1.34 kg | not reported |
| Printed parts (R4 insert) | 1.03 kg | 0.91 kg |
| Screws and nuts | 84 g | none modelled |
| Lid with R4 | 951 g | 889 g |
| Gravity torque shut / on the stop | 0.84 / 0.39 N.m | 0.79 / 0.37 N.m |
| Bodies / print files / fasteners | 205 / 59 / 88 | 87 / 38 / 0 |

Mass basis: slicer filament weight, part only, for 59 print files (0.20 mm layers, 4 walls, 25 % gyroid, PETG); no printed part is on the density estimate. Heaviest printed bodies: `lid_display` 226 g, `base` 144 g, `lid_audio` 140 g, `base_plinth` 130 g, `insert_echo` 46 g.
<!-- /gen:mass -->

<!-- gen:envelope -->
| State | Width x depth x height (mm) |
|---|---|
| Shut | 296.4 x 185.0 x 74.0 |
| Open on the stop (115 degrees), bar stowed | 296.4 x 265.5 x 227.2 |
| Open on the stop, bar out | 296.4 x 265.5 x 227.2 |
| Open, audio door open 90 degrees | 296.4 x 265.5 x 246.9 |
<!-- /gen:envelope -->

Hinge:

<!-- gen:hinge -->
| Quantity (R4 in the lid, the heavier case) | Value |
|---|---|
| Lid mass | 951 g (Echo Mini 800 g, empty 699 g) |
| Lid centre of gravity from the hinge axis | 89.8 mm |
| Gravity torque: shut / 70 / 85 / 100 / on the stop | -0.84 / -0.24 / -0.03 / +0.19 / +0.39 N.m (negative closes) |
| Pawl: finger 18 x 8 x 3.2 mm, lift 0.5 mm, flanks 60 degrees | stiffness 20 N/mm, tip force 10 N |
| Holding torque, both pawls, friction 0.25 | 0.57 N.m |
| Holding torque across friction 0.15 to 0.4 and modulus 1500 to 2200 MPa | 0.34 to 1.37 N.m |
| Safety over gravity at 70 and at 100 degrees | 2.3 and 3.0 (1.4 and 1.8 at the low end of both ranges); 1.5 is asked for |
| To open from shut | 1.40 N.m: 8.0 N at the lid's front edge |
| Pawl bending stress while between notches | 13 MPa (0.74 % strain); zero when parked |
<!-- /gen:hinge -->

Stabilizer:

<!-- gen:stabilizer -->
| Quantity | Heaviest (R4, keyboard in, 220 g bank: 2.32 kg) | Lightest that can occur (R4, keyboard out, no bank: 1.60 kg) |
|---|---|---|
| Load per rail | 11.4 N | 7.8 N |
| Bending stress | 7.6 MPa | 5.3 MPa |
| Safety on 34 MPa | 4.5 | 6.5 |
| Bar deflection, with guide play | 3.7 mm | 2.6 mm |
| Shear stress | 0.3 MPa | 0.2 MPa |
| Reaction on the slot roof / on the gibs | 20 N / 9 N | 14 N / 6 N |
| Bearing on the roof (over about 3 mm of flange length) | 0.4 MPa | 0.3 MPa |
| If one rail took everything: stress / deflection | 15.3 MPa / 6.8 mm | 10.5 MPa / 4.7 mm |

The foot gap is 5 mm. With both rails sharing, the bar carries the machine before the base's rear edge can reach the desk (3.7 mm against 5). If the heaviest machine tips diagonally so that one rail takes it all, the computed 6.8 mm exceeds the gap: the rear corner of the base touches first and the bar carries the rest. Nothing breaks, but the support line is then the base's corner.
<!-- /gen:stabilizer -->

Stability, lid on its stop, R4 in:

<!-- gen:stability -->
| Configuration | Mass | Rear margin | Tips back at (lid top / screen centre) | Slides at |
|---|---|---|---|---|
| keyboard in, 220 g bank, bar stowed | 2.32 kg | 36 mm | 4.0 N / 5.5 N | 5.7 N |
| keyboard in, 220 g bank, bar out | 2.32 kg | 90 mm | 10.1 N / 14.0 N | 5.7 N |
| keyboard in, no bank, bar stowed | 2.10 kg | 35 mm | 3.5 N / 4.9 N | 5.1 N |
| keyboard out, 220 g bank, bar out | 1.82 kg | 64 mm | 5.6 N / 7.8 N | 4.5 N |
| keyboard out, no bank, bar out | 1.60 kg | 58 mm | 4.5 N / 6.3 N | 3.9 N |
| keyboard out, no bank, bar stowed (prevented by the interlock) | 1.60 kg | 5 mm | 0.3 N / 0.5 N | 3.9 N |

Reading it:
- Every configuration stands (144 rows). With the bar out, the machine slides before it tips in 18 of the 18 open-lid rows when pushed at the lid's top edge.
- With the keyboard in and the bar stowed it stands with 35 to 45 mm in hand, but a push of 3.5 to 4.5 N at the lid's top edge tips it before it slides. A firm touch on the screen (1 to 2 N, assumed) acts at the screen's centre, where it takes 4.9 N or more. A hand leaning on the lid tips it.
- With the keyboard out and the bar stowed there is 4.6 to 17 mm in hand and as little as 0.3 N tips it. That state cannot be reached: the latches will not release with the bar stowed.
- Sideways margins exceed 125 mm in every row. Opening the audio door moves the centre of gravity by 0.8 mm at most.
- If a warped bar touches on its front edge rather than its rear, every rear margin is 8 mm smaller.
<!-- /gen:stability -->

The Option 3 baseline had no hinge holding analysis that survives (friction on a relaxing printed clamp), a
stabilizer rail computed at about 30 MPa and 8.6 mm of deflection in a 4 mm foot gap, no cable path, and an open
height taken from one point (214 mm).

## 6. Validation results

Generated.

<!-- gen:validation -->
Geometry revision `05d2636b0e`: 1353 build steps, 205 bodies, built with no missing and no unexpected body.

| Check script | States or samples executed | Passed | Failed |
|---|---|---|---|
| `chk_cable_flex` | 5 | 5 | 0 |
| `chk_interlock` | 2 | 2 | 0 |
| `chk_keys` | 1 | 1 | 0 |
| `chk_static1` | 5 | 5 | 0 |
| `chk_static2` | 5 | 5 | 0 |
| `chk_static3` | 4 | 4 | 0 |
| `chk_sweep_audio_echo` | 12 | 12 | 0 |
| `chk_sweep_audio_r4` | 12 | 12 | 0 |
| `chk_sweep_door_echo` | 9 | 9 | 0 |
| `chk_sweep_door_r4` | 9 | 9 | 0 |
| `chk_sweep_keyboard` | 9 | 9 | 0 |
| `chk_sweep_lid` | 24 | 24 | 0 |
| `chk_sweep_slides` | 17 | 17 | 0 |
| **Interference, all** | **114** | **114** | **0** |
| Minimum-clearance measurements (`chk_clearance`) | 20 | 20 | 0 |

A state passes when every overlap the kernel reports matches a named rule (thread forming, detent in transit, designed stop, interlock demonstration, switch travel) and no body pair was left unchecked.
<!-- /gen:validation -->

Not executed, and why:
- door latch bolt travel and the front clasp: flexures; a rigid-body sweep would report the bend as a collision.
  Strains are computed; coupon F and test M11 try them
- continuous motion: sweeps are sampled (lid every 5 degrees, door every 10, slides in four to eight steps)
- player plugs, keyboard cable, any cable beyond its plug: not modelled
- the two optional dummy parts of the control strip: built beside the assembly, exported and sliced, not checked
- finite-element stress, air flow, temperature: no model
- every physical test: none run

Raw evidence: `evidence/raw/` (one file per kernel reply, each carrying the geometry revision),
judged in `evidence/checks.json` and `evidence/clearances.json`, tabulated in `docs/tables/CHECKS.md`.

## 7. Remaining owner actions

**Measurements** (`OWNER_MEASUREMENTS.md`, in priority order): the Pi's connector overhangs and card position;
the LCD's rear clearance, stack, pillars, mass and DSI socket place; the cable's contact side; the R4's and Echo
Mini's control positions and the owner's audio plugs; the TH40's case height, size, socket place and strap loop;
the chosen bank; the owner's cable overmoulds and the keyboard receiver.

**Purchases** (`BOM.csv`): M3 screws in six lengths and two head types, M3 hex nuts, two M5 x 25 with nyloc nuts;
a 300 mm 15-way display cable; the internal power lead and a short USB-A extension; the power bank; PETG in four
colours; optionally the control electronics and their cable. No other mechanical hardware.

**Coupon prints** (`COUPONS.md`, `manufacturing/coupons/`): A hinge, B cable, C stabilizer, D and H shutter and
plugs, E keyboard dock, F audio door and inserts, G joints. About a day of printing.

**Electrical tests:** EL1 to EL13 (`ELECTRICAL.md` section 7, `OWNER_TEST_PLAN.md` section 5).

**Mechanical tests:** P1 to P5, FIT1 to FIT7, M1 to M11, S1 to S7 (`OWNER_TEST_PLAN.md`).

**Thermal tests:** T1 to T7. Two limits (the R4's and the bank's case temperatures) have no maker's figure and
carry a stop rule instead of a pass mark.

**Final confirmations:** enter measurements and coupon results in the registry and rebuild (`START_HERE.md`);
look at each sliced plate's preview before printing it; decide whether the control electronics are fitted;
confirm the cable's contact side by dry fit before first power.

## 8. Deliverable manifest

Every file with its purpose: `docs/MANIFEST.md` (generated). The ones the work package names:

| Deliverable | File |
|---|---|
| Entry point | `START_HERE.md` |
| Requirements traceability | `docs/REQUIREMENTS_TRACEABILITY.md` |
| Findings closure | `docs/FINDINGS_CLOSURE.md` |
| Engineering review | `docs/ENGINEERING_REVIEW.md` |
| Registry and estimates dossier | `registry.py`, `reg_eng.py`, `REGISTRY_TABLE.md` |
| Manufacturing | `PRINTING.md`, `docs/tables/PRINT_TABLE.md`, `manufacturing/` |
| Assembly, service | `docs/ASSEMBLY.md`, `docs/SERVICE.md` |
| Electrical | `docs/ELECTRICAL.md` |
| Bill of materials | `BOM.csv` |
| Owner package | `docs/OWNER_MEASUREMENTS.md`, `docs/COUPONS.md`, `docs/OWNER_TEST_PLAN.md` |
| Release gates | `docs/RELEASE_GATES.md` |
| Decisions, limitations | `docs/DECISIONS.md`, `docs/KNOWN_LIMITATIONS.md` |
| CAD source | `generate.py`, `eng_*.py`, `assembly.py`; build script `scripts/full.json` |
| Analysis | `analysis.py`, `validation.json`, `PARTS.csv`, `DERIVED.json`, `docs/tables/` |
| Validation | `states.py`, `evidence.py`, `evidence/` |
| Renders and drawing | `renders/final/` (the only current pictures; `renders/README.md`) |

## 9. Repository status

| | |
|---|---|
| Baseline | Option 3, commit `45b134a`, branch `mw02-option3-case` (untouched) |
| Work | branch `mw02-engineering-completion`, not merged, in its own worktree |
| Final commit | the commit that carries this file (`git log -1 mw02-engineering-completion`) |
| Scope of changes | `case/mw02/` only. `options/` (Options 1 and 2), `handoff/`, firmware, software and boot artwork are untouched |
| Removed | `analyze.py`, `mcp_scripts.py`, `check_scripts.py` (the Option 3 pipeline) |
| Kept local, not committed | the native CAD file (42 MB; rebuild it from `scripts/full.json`), the sliced projects (`manufacturing/sliced/`), kernel replies before judging (`evidence/incoming/`) |
| Build and validation commands | `START_HERE.md`, "Rebuild and re-validate" |

Outstanding issues: `KNOWN_LIMITATIONS.md` (in use, size and weight, not shown by this work, documentation).
The ones most likely to change the design: the detent hinge's force (coupon A), the open machine's resistance to
a push with the bar stowed (limitation 1), the display cable's flex life (coupon B), and the bought parts whose
dimensions are estimates.
