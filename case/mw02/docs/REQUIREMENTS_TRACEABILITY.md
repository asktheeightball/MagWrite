# MW-02 requirements traceability

One row per requirement of the work package WP-MW02-001 (sections 2 to 28) and per requirement of the original
implementation brief (`handoff/MagWrite_MW02_Validation/brief/IMPLEMENTATION_PROMPT.md`). Findings B01 to N02
have their own register, `FINDINGS_CLOSURE.md`.

Not traced: the independent review's requirement-by-requirement assessment. Its text was not in the repository;
only its findings table, as quoted in the work package, was available.

## Status words
| Status | Meaning |
|---|---|
| DONE (CAD) | in the model, and checked by the CAD kernel or the analysis on the final geometry revision |
| DONE (DOC) | delivered as a document, table or procedure |
| IMPLEMENTED | in the model; what it is for cannot be shown in CAD |
| PHYSICAL | in the model and checked as far as CAD goes; closes only on the named owner test |
| OWNER | waits for the named owner measurement or choice; geometry is provisional and parametric |
| PARTIAL | part done; the rest is stated in the row |
| DEVIATION | met differently from the text, by owner rule E00 (printed; M3 to M6 screws and nuts only) |
| NOT DONE | stated why |

Evidence files: `evidence/checks.json` (interference, every state and sweep), `evidence/clearances.json`
(minimum distances), `evidence/raw/` (the kernel's replies), `validation.json` (analysis), `PARTS.csv`.
Geometry revision: see `START_HERE.md`. Decision numbers E00 to E14 are in `DECISIONS.md`.

## Work package section 2: starting procedure
| # | Requirement | Status | Where |
|---|---|---|---|
| 2.1 | Inspect branch, tree, history | DONE (DOC) | baseline `45b134a` on `mw02-option3-case` |
| 2.2 | Establish the Option 3 baseline commit | DONE (DOC) | `45b134a`; recorded in START_HERE and DECISIONS |
| 2.3 | Read the implementation brief | DONE (DOC) | traced below |
| 2.4 | Read the complete independent validation | NOT DONE | its text is not in the repository; worked from the work package's table |
| 2.5 | Read REVIEW, PRINTING, REGISTRY_TABLE, PARTS, DERIVED, validation | DONE (DOC) | all superseded by this package; REVIEW.md kept as the Option 3 log |
| 2.6 | Read registry.py, generate.py, analyze.py, mcp_scripts.py, check_scripts.py | DONE (DOC) | the last three are removed: replaced by analysis.py, assembly.py, states.py, evidence.py |
| 2.7 | Inspect the design board and renders | DONE (DOC) | Option 3 renders kept in `renders/option3/` as the baseline |
| 2.8 | Establish what is authoritative | DONE (DOC) | START_HERE "What is the authority" |
| 2.9 | Dedicated branch or worktree | DONE (DOC) | branch `mw02-engineering-completion` in its own worktree |
| 2.10 | Preserve existing design and unrelated work | DONE (DOC) | nothing outside `case/mw02/` touched; Options 1 and 2 untouched; no merge |
| 2.11 | Traceability register, kept up to date | DONE (DOC) | this file and FINDINGS_CLOSURE.md |

## Section 3: execution rules
| # | Requirement | Status | Where |
|---|---|---|---|
| 3.1 | One wave, no routine approval stops | DONE (DOC) | one branch, one report |
| 3.2 | Missing information: parametric, provisional envelope, permitted variation, test | DONE (DOC) | estimates dossier in REGISTRY_TABLE.md; OWNER_MEASUREMENTS.md |
| 3.3 | No fabricated measurements, prints, tests or kernel replies | DONE (DOC) | every physical result is marked as not done; raw kernel replies kept |
| 3.4 | No physical gate marked passed without evidence | DONE (DOC) | RELEASE_GATES.md: Gate E not passed |
| 3.5 | One owner action package | DONE (DOC) | OWNER_MEASUREMENTS.md, COUPONS.md, OWNER_TEST_PLAN.md |

## Section 4: approved architecture
| # | Requirement | Status | Where |
|---|---|---|---|
| 4.1 | Identity: ivory, graphite, orange, amber; chamfers, seams; no Anastasia branding; no fictitious electronics | DONE (CAD) | colours per part in `docs/tables/PRINT_TABLE.md`; renders in `renders/final/` |
| 4.2 | Smoked amber audio window | DEVIATION | printed translucent amber, not clear (E00, E08) |
| 4.3 | Pi 2B; Waveshare 5 inch DSI Rev 2.2, landscape, left of the lid | DONE (CAD) | unchanged from Option 3 |
| 4.4 | Removable, unmodified TH40 | DONE (CAD) | latches hold its case border (E07) |
| 4.5 | Interchangeable R4 and Echo Mini inserts; R4 vertical on the right | DONE (CAD) | `eng_bay.py` |
| 4.6 | Removable bank or external 5 V | DONE (CAD) | E10; ELECTRICAL.md |
| 4.7 | Native Pi connectors behind captive shutters | DONE (CAD) | `eng_io.py` |
| 4.8 | Bambu X1C | DONE (CAD) | PRINTING.md; `manufacturing/plate_fit.json` |
| 4.9 | Preserve silhouette, bezel and door appearance, Pi orientation, dock, clamshell, stabilizer concept, cartridge, segmentation, tracks and shutters | DONE (CAD) | deviations listed at the foot of DECISIONS.md |
| 4.10 | Document and justify exterior changes | DONE (DOC) | DECISIONS.md "Deviations from the Option 3 exterior" |

## Section 6: registry
| # | Requirement | Status | Where |
|---|---|---|---|
| 6.1a | Every geometry-driving parameter classified in seven classes | DONE (DOC) | `registry.py`, `reg_eng.py`; REGISTRY_TABLE.md |
| 6.1b | Avoid unregistered geometry-driving constants; explain the rest | PARTIAL | hardware sizes, clearances, stock sizes and mechanism parameters are registered. Feature positions (screw locations, pocket extents) are literals in the `eng_*.py` modules, each with a comment saying what fixes it |
| 6.1c | A changed hardware dimension propagates | PARTIAL | geometry is computed from the registry throughout; no regression run with changed values was made |
| 6.2 | The sixteen estimates, each with value, source, variation, affected geometry, failure mode, range, test, blocking | DONE (DOC) | "Estimates dossier" in REGISTRY_TABLE.md. All sixteen are retained as estimates: none could be measured here |
| 6.3a | Keyboard feet and case profile | OWNER | `kb_case_h`; the TH40 rows of OWNER_MEASUREMENTS (priority 4) |
| 6.3b | Keyboard USB-C and mode switch | OWNER | placeholder notch; the TH40 rows of OWNER_MEASUREMENTS (priority 4) |
| 6.3c | LCD glass, PCB, mounting holes | DONE (DOC) | maker's drawing values: `lens_*`, `lcd_pcb_*`, `lcd_hole_*`, `lcd_pillar` |
| 6.3d | LCD rear component heights | OWNER | `lcd_rear_clr` |
| 6.3e | LCD DSI connector position and orientation | OWNER | `lcd_dsi_from_left`, `lcd_dsi_from_top`, scaled from a photo |
| 6.3f | Pi DSI connector position and orientation | DONE (DOC) | `pi_dsi_y` (maker drawing); orientation from Raspberry Pi documentation |
| 6.3g | Pi mounting holes | DONE (DOC) | `pi_hole_*` |
| 6.3h | Pi connector protrusions | OWNER | `pi_usb_over` (third party), `pi_jack_over`, `pi_hdmi_over` |
| 6.3i | Heatsink envelope | PARTIAL | not a body in the model; 14 mm of height is free above the SoC under `deck_pi` |
| 6.3j | Actual USB receiver | OWNER | `PROXY_nano_receiver` is a generic nano receiver |
| 6.3k | Wireless adapter envelopes | PARTIAL | a nano adapter is the same envelope as the receiver; anything longer stands out through the open DATA shutter |
| 6.3l | Cable plugs and overmoulds | OWNER | `plug_*` (typical sizes); stand-ins `PROXY_plug_*` |
| 6.3m | R4 buttons, switches, jacks, top lever | OWNER | which edge is from the maker's guide; where along it is not known |
| 6.3n | Echo Mini buttons and connectors | OWNER | edges from a third-party source |
| 6.3o | Audio-player removal clearance | DONE (CAD) | `chk_sweep_audio_r4`, `chk_sweep_audio_echo`: door open, player lifted out in 6 mm steps, then the insert tipped out, unhooked and lifted. Player plugs are not modelled |
| 6.3p | Padding and retention features | DEVIATION | printed pads, straps and ribs (E00) |
| 6.3q | Encoder and switch dimensions | OWNER | `enc_*`, `tact_h` (typical catalogue sizes) |
| 6.3r | Screw heads, nuts, washers, inserts | DONE (DOC) | `m3_*`, `m5_*`, `nut_m3_*`; no washers, no inserts (E00) |
| 6.3s | Hinge hardware | DONE (DOC) | `m5_*` |
| 6.3t | Stabilizer and shutter clearances | DONE (DOC) | `rail_*_clr`; shutter clearance is chosen on coupon D |
| 6.3u | Feet and desk contact | DONE (DOC) | two 14 mm feet, the bar's underside; used by the stability analysis |

## Section 7: structure and fasteners
| # | Requirement | Status | Where (fastener ids in `docs/tables/FASTENERS.md`) |
|---|---|---|---|
| 7.1 | Base-half joints | DONE (CAD) | keel, `keel1` to `keel10`; `base_rail` |
| 7.2 | Lid-half joints | DONE (CAD) | tabs, `lidseam1`, `lidseam2` |
| 7.3 | Rear lid structure, hinge spine | DONE (CAD) | `sp1` to `sp7` |
| 7.4 | Hinge attachments | DONE (CAD) | `ear_*`, `hinge_l`, `hinge_r` |
| 7.5 | Pi mounting standoffs | DONE (CAD) | four standoffs, four deck posts with pegs (E12); no screws |
| 7.6 | LCD mounting | DONE (CAD) | `lcd_*` (panel's own M2.5), `lcdlid_*` |
| 7.7 | Audio-bay attachment and insert retention | DONE (CAD) | the bay is part of `lid_audio`; inserts: two lugs and a sprung tab |
| 7.8 | Shutter-track attachment | DONE (CAD) | `trk_*` |
| 7.9 | Stabilizer-guide attachment | DONE (CAD) | `gib_*` |
| 7.10 | Power-cartridge retention | DONE (CAD) | floor bump and sprung tab |
| 7.11 | Control-panel mounting | DONE (CAD) | `strip*`, `dial*`, `board*` |
| 7.12 | Name plate attachment | DONE (CAD) | `plate1` to `plate4` |
| 7.13 | Feet retention | DONE (CAD) | `foot_l`, `foot_r` |
| 7.14 | Front transport clasp | DONE (CAD) | `clasp1`, `clasp2`; strap snaps over a ramped rib |
| 7.15 | Heat-set insert specification | DEVIATION | no inserts (E00). The equivalent data for the two joint types (pilot and clearance diameters, engagement per joint, pocket sizes) is in the registry and FASTENERS.md |
| 7.16 | Every screw installable and removable in a realistic sequence | PARTIAL | ASSEMBLY.md gives the order; access was reasoned from the geometry for each screw, not tried on parts. Two sets are reachable only with the lid off: the guide cover and the pawls |
| 7.17 | No blind traps, no inaccessible fasteners | PARTIAL | as 7.16 |
| 7.18 | No unsupported thin bosses | DONE (DOC) | PRINTING.md audit |
| 7.19 | No adhesive as primary structure | DONE (CAD) | none. Two cosmetic strips (`accent_bar`, `bank_pull`) are press fits that may take a drop of glue |
| 7.20 | Load path lid to hinge to base to desk | DONE (DOC) | ENGINEERING_REVIEW.md section 2 |

## Section 8: main hinge
| # | Requirement | Status | Where |
|---|---|---|---|
| 8.1a | Lid mass, true centre of gravity, torque through the arc, both players | DONE (CAD) | `validation.json` "lid" |
| 8.1b | Holding torque at viewing angles, safety factor | DONE (CAD) | `validation.json` "hinge": detents at 70, 85, 100 |
| 8.1c | Clamp force, friction radius, active friction faces | PARTIAL | four faces at a mean radius of 5.8 mm give 0.0058 N.m of drag per newton of clamp at friction 0.25. Reported, not relied on (E04) |
| 8.1d | Sensitivity to friction, mass, temperature | PARTIAL | friction 0.15 to 0.40 and stiffness 1500 to 2200 MPa tabulated; three lid masses; temperature only through the stiffness range, no warm test |
| 8.2a | Pin or bolt, nut, axial clearances, friction surfaces, clamp transfer, loosening, adjustment access, wear parts, reinforcement | DONE (CAD) | `eng_hinge.py` |
| 8.2b | Washers | DEVIATION | none (E00); the head bears on 6 mm of plastic |
| 8.2c | Consider a commercial hinge | DEVIATION | considered and excluded by the owner (E00); candidates remain in `research/HARDWARE_LOOKUP.md` section 13 |
| 8.3a | Stop no longer tied to the 65 degree constants; parametric | DONE (CAD) | `stop_rib()` is computed from `open_angle` |
| 8.3b | First contact angle, maximum opening, overtravel | DONE (CAD) | no overlap at 115, stop overlap at 116 (`chk_sweep_lid`) |
| 8.3c | Contact area, load path, wall thickness, user loads | DONE (CAD) | `validation.json` "stop" |
| 8.3d | Stress concentration | PARTIAL | bearing stress only; no finite-element model |
| 8.3e | Compatible with the DSI cable | DONE (CAD) | cable modelled and checked to 115 |
| 8.4 | Coupon, hardware list, tests; not reported as passed | DONE (DOC) | COUPONS.md A; nothing executed |

## Section 9: stabilizer and stability
| # | Requirement | Status | Where |
|---|---|---|---|
| 9.1a | Rail, guide, rail-to-bar, guide-to-base, captive retention, full-extension stop, stowed and deployed retention, grip, assembly, replaceability, desk contact | DONE (CAD) | `eng_stab.py`; ASSEMBLY steps 2, 3; SERVICE |
| 9.1b | Assess the 3.6 mm rail and 1.5 mm lips | DONE (DOC) | DECISIONS E06: failed, replaced |
| 9.1c | Actual cross-section | DONE (CAD) | T section, `rail_section()` |
| 9.1d | Bending, deflection, guide and fastener loading | DONE (CAD) | `validation.json` "stabilizer" |
| 9.1e | Shear, bearing, uneven loading, repeated deployment, overextension | PARTIAL | ENGINEERING_REVIEW section 4 gives shear, bearing and the one-rail case by hand; cycling and overextension are coupon tests C2, C5 |
| 9.1f | Layer orientation | DONE (DOC) | rails print flange-down, layers along the rail |
| 9.1g | Conservative estimates and a physical test where properties are uncertain | DONE (DOC) | `print_E`, `print_sy` are estimates; coupon C measures them |
| 9.2a | Keyboard in and out; bank in and out; R4, Echo, none; stowed and deployed; lid angles | DONE (CAD) | 144 configurations, `docs/tables/STABILITY.md` |
| 9.2b | Door open and closed | DONE (CAD) | `validation.json` "door_open_cg_shift_mm" |
| 9.2c | Touchscreen and R4 interaction | DONE (CAD) | "push back at screen centre" column |
| 9.2d | Off-centre loading, lateral and rearward tipping, sliding | DONE (CAD) | left and right margins, sideways push, sliding force |
| 9.2e | Actual support polygon; contact uncertainty | DONE (CAD) | hull of two feet and the bar; pessimistic bar contact column |
| 9.2f | A lighter bank | DONE (CAD) | 110 g rows |
| 9.3 | Stability with the keyboard removed; conditions for a manual stabilizer | PHYSICAL | interlock makes keyboard-out impossible with the bar stowed. With the keyboard in and the bar stowed the machine stands but a 3 to 4 N push at the lid's top edge tips it: KNOWN_LIMITATIONS 1; tests S1 to S7 |

## Section 10: display cable
| # | Requirement | Status | Where |
|---|---|---|---|
| 10.1 | Pi connector orientation | DONE (DOC) | Raspberry Pi documentation |
| 10.2 | LCD connector orientation | OWNER | the LCD socket row of OWNER_MEASUREMENTS (priority 2) |
| 10.3 | Cable type and length | DONE (CAD) | 15-way 1.0 mm, 300 mm; route 283 mm (`docs/tables/CABLE.md`) |
| 10.4 | Fixed base-side and lid-side terminations; strain relief | DONE (CAD) | name plate rib; lid wedge |
| 10.5 | Flexible transition, controlled slack, guides, bend radius | DONE (CAD) | constant-length span on the axis (E05); 7.16 mm computed against a 5 mm assumption |
| 10.6 | Protection from screw heads, sharp edges, hinge hardware, pinching | PARTIAL | no screw in the cable lane; the span lives in a closed chamber; checked by the kernel at five lid angles. Printed slot edges must be broken by hand (ASSEMBLY step 0) |
| 10.7 | Assembly and replacement procedure | DONE (DOC) | ASSEMBLY steps 7, 16 to 20, 22, 24, 25; SERVICE |
| 10.8 | Remove `rail_ribbon_slot_UNRESOLVED` and related placeholders | DONE (CAD) | removed from generate.py |
| 10.9 | Cable geometry in operating states; whole arc | PARTIAL | flex stand-ins at 0, 30, 60, 90, 115 in the kernel; the elastica is solved every 2.5 degrees |
| 10.10 | Replacement cable in the BOM | DONE (DOC) | BOM C01 |
| 10.11 | Hinge-and-ribbon test assembly | DONE (DOC) | coupon B |

## Section 11: LCD
| # | Requirement | Status | Where |
|---|---|---|---|
| 11.1 | Verify the exact hardware | OWNER | maker's data only; the Waveshare LCD rows of OWNER_MEASUREMENTS (priority 1 and 2) |
| 11.2 | Locating features, PCB mounting points, retaining screws | DONE (CAD) | two carrier bars on the four corner pillars; four lid bosses |
| 11.3 | Cushioning | DEVIATION | none bought; the glass stands 0.3 mm behind the bezel lip with an air gap (E00) |
| 11.4 | Glass protection; no load on a glass edge | DONE (CAD) | the panel hangs from its pillars; clearance check "LCD to bezel" |
| 11.5 | Active-area clearance | DONE (CAD) | bezel window is the glass less a 1 mm lip; visible area inside it |
| 11.6 | Connector access, cable strain relief | DONE (CAD) | plugged before the panel goes in; wedge |
| 11.7 | Rear component and thermal clearance | PARTIAL | 13 mm behind the PCB against an estimated 5; intake and exhaust slots; no temperature measured |
| 11.8 | Removal and replacement | DONE (DOC) | SERVICE |
| 11.9 | Closed-state clearances: keycaps, transport, door, knob, buttons, stops, tolerances | DONE (CAD) | `evidence/clearances.json` |
| 11.10 | Does the measured stack change the lid | DONE (DOC) | `lcd_stack` drives the bars; the lid has 8 mm in hand behind the panel |

## Section 12: audio compartment
| # | Requirement | Status | Where |
|---|---|---|---|
| 12.1 | Common interface for R4, Echo Mini and future inserts; no player modified | DONE (CAD) | envelope 85.4 x 134.4 x 19.8, two lugs, one tab |
| 12.2a | Stationary and moving hinge features, pin bore, pin, pin retention, assembly clearance | DONE (CAD) | `eng_door.py` |
| 12.2b | Opening stop | PARTIAL | designed opening 90 degrees; the leaf meets the recess wall at about 100 and the skirt at about 94 at the front corner: KNOWN_LIMITATIONS 6 |
| 12.2c | Latch engagement, release travel, positive retention | DONE (CAD) | sliding bolt, 2.5 mm travel; door ramp pushes it aside on shutting |
| 12.2d | Door stiffness | PHYSICAL | one-piece 4 mm frame; coupon F |
| 12.2e | Window attachment; replaceable | DONE (CAD) | four corner straps; bowed in from inside |
| 12.2f | Appropriate transparent material | DEVIATION | printed translucent (E00). The pocket takes a cut 2.0 mm sheet |
| 12.2g | Door retains the player in carrying | PHYSICAL | coupon test F2; machine test M8 |
| 12.3a | R4: touchscreen, power, playback, volume, lever, USB-C, 3.5, 4.4 | OWNER | channels and notches on the right edges; positions are placeholders |
| 12.3b | Actual plug envelopes, straight and right-angle, bend space | PARTIAL | plug well 18 mm deep; right-angle plugs only with the door shut. The player's own plugs are not bodies in the model |
| 12.3c | Finger access, removal path, pads, protruding controls, insert retention | DONE (CAD) | `eng_bay.py` |
| 12.3d | Complete insertion and removal verified | DONE (CAD) | as 6.3o; in the hand it is tests F4, F5 on coupon F |
| 12.4a | Echo Mini: equivalent verification | PARTIAL | buttons and jacks reachable; its USB-C and card slot face the bay wall and cannot be reached with the player seated: KNOWN_LIMITATIONS 5 |
| 12.4b | Reduce insert mass | DONE (CAD) | hollowed; about 36 g estimated |
| 12.5 | Ventilation path; thermal tests | PHYSICAL | open cradle, lid grille, door gap; tests T4, T5. No limit known for the R4 |

## Section 13: keyboard dock
| # | Requirement | Status | Where |
|---|---|---|---|
| 13.1 | Pocket, case profile, feet | OWNER | 260 x 99 pocket with ribs; `kb_case_h` estimated |
| 13.2 | Finger recesses | DONE (CAD) | both sides |
| 13.3 | Positive removable retention; transport; anti-rattle | DONE (CAD) | two latches; ribs |
| 13.4 | USB-C and mode-switch access | OWNER | placeholder notch |
| 13.5 | Receiver or wireless | DONE (CAD) | receiver in a native USB port |
| 13.6 | Tool-free; extraction trajectory | DONE (CAD) | `chk_sweep_keyboard` |
| 13.7 | Not held by its keycaps; no dismantling | DONE (CAD) | arm over the case border |
| 13.8 | Pads and clips in the clearance | DONE (CAD) | ribs are part of the base; clearance check |
| 13.9 | Shut lid does not press keys or touch them; keyboard cannot strike the display | DONE (CAD) | `evidence/clearances.json` first row |
| 13.10 | Typing ergonomics, front edge height, hand clearance | PARTIAL | front lip 21 mm above the desk, key tops 43 mm; flat. Stated in ENGINEERING_REVIEW; not improved |
| 13.11 | Dock coupon | DONE (DOC) | coupon E |

## Section 14: Pi and native I/O
| # | Requirement | Status | Where |
|---|---|---|---|
| 14.1 | PCB locating, mounting holes | DONE (CAD) | pegs through all four holes |
| 14.2 | Standoff screw bores, fastener access | DEVIATION | no screws (E00, E12) |
| 14.3 | Underside, heatsink, GPIO, DSI, microSD, receiver, adapter clearance | PARTIAL | as 6.3i to 6.3k; jumper housings on the header have 1.6 mm to spare under the deck |
| 14.4 | Four USB-A, Ethernet, HDMI, micro-USB, A/V exposed; nothing fictional | DONE (CAD) | native connectors only |
| 14.5 | No misleading labels | DONE (DOC) | lettering is the owner's labels |
| 14.1a | Plug assemblies for every native connector: length, overmould, strain relief | DONE (CAD) | `PROXY_plug_*`; sizes are estimates |
| 14.1b | Bend radius | NOT DONE | cables leave straight; nothing is modelled beyond the plug |
| 14.1c | Ethernet release tab; finger access | PARTIAL | notch above the jack; the tab's side is to be confirmed on the board |
| 14.1d | Receiver and larger adapters; adjacent connections | DONE (CAD) | all plugs and the receiver together in one state |
| 14.1e | Insertion and withdrawal trajectories | DONE (CAD) | each plug stand-in is its own swept path along the socket axis |
| 14.1f | Connected cables against clamshell, shutters, stabilizer | DONE (CAD) | states "cables in"; shutters must stay open with a plug in |
| 14.2 | microSD location, protrusion, removal, keeper, hatch | PARTIAL | hatch with keeper, one screw in a nut; `pi_sd_over`, `pi_sd_y` are estimates |

## Section 15: shutters
| # | Requirement | Status | Where |
|---|---|---|---|
| 15.1 | Track profiles, travel, stops, detents, grip, plate stiffness, mounting, assembly order, replaceability | DONE (CAD) | `eng_io.py`; `chk_sweep_slides` |
| 15.2 | Manufacturing clearance, wear allowance | PHYSICAL | coupon D picks 0.2, 0.3 or 0.4 mm |
| 15.3 | Resistance to unintended opening | PHYSICAL | ramped detent; test D3 |
| 15.4 | Full connector exposure when open | DONE (CAD) | clearance check "native plugs" |
| 15.5 | Cannot detach | DONE (CAD) | captive under the screwed track plate |
| 15.6 | Stay open with cables; not closable through a plug | DONE (DOC) | the shutter stops on the plug (test H2); stated in START_HERE |
| 15.7 | Ventilation not obstructed | DONE (CAD) | vents are in the floor, decks and lid |
| 15.8 | Visual language; manufacturable marking | DONE (DOC) | labels, no raised lettering |
| 15.9 | Coupon with 0.2, 0.3 and larger clearances | DONE (DOC) | coupon D |

## Section 16: power bank
| # | Requirement | Status | Where |
|---|---|---|---|
| 16.1a | Usable carrier dimensions | DONE (CAD) | 125.9 x 64.5 x 21.4 (`eng_power.MAX_BANK`) |
| 16.1b | Compare candidates | DONE (DOC) | ENGINEERING_REVIEW section 8 |
| 16.1c | Body, connector, cable, bend, pads, grip, charging, button, thermal | PARTIAL | 14 mm for the lead; pull grip. No access to the bank's button or charging port in place: the bank must switch on with load and is charged out of the cartridge |
| 16.2a | Insertion and extraction path, retention, cable connect and disconnect, detent, no disassembly | DONE (CAD) | `chk_sweep_slides` (200 mm, fully out); blind-mate dock |
| 16.2b | Anti-rattle; bank-specific retention insert | OWNER | waits for the bank; the carrier's interior is the parametric envelope |
| 16.2c | 140 mm demonstration no longer the evidence | DONE (CAD) | sweep to 200 mm |
| 16.3 | Qualified shortlist | DONE (DOC) | ENGINEERING_REVIEW section 8; none is confirmed electrically |

## Section 17: electrical
| # | Requirement | Status | Where |
|---|---|---|---|
| 17.1 | Bank and external supply, simple architecture, no assumed pass-through or back-feed | DONE (DOC) | ELECTRICAL.md section 2 |
| 17.2 | Practical manual source selection | DONE (CAD) | internal lead parks on two prongs behind the POWER shutter |
| 17.3 | Wiring diagram with all listed items | DONE (DOC) | ELECTRICAL.md sections 1 to 5 |
| 17.4 | Players independently powered | DONE (DOC) | no connection to either player |
| 17.5 | Pi 2B power recommendation from official documentation | DONE (DOC) | 5.1 V, 1.8 A recommended; lookup section 4 |
| 17.6 | Tests defined, none claimed | DONE (DOC) | EL1 to EL13 (ELECTRICAL.md section 7, OWNER_TEST_PLAN section 5) |

## Section 18: control strip
| # | Requirement | Status | Where |
|---|---|---|---|
| 18.1 | For each control: component, function, mounting, travel, retention, electrical, software, wiring, clearances, service | DONE (CAD) | `eng_ctrl.py`; ELECTRICAL.md section 4 |
| 18.2 | Encoder shaft interface and mounting | DONE (CAD) | carrier and nut; the dial's bore is keyed for a 6 mm D-shaft and drawn as a light push fit (a purchase constraint: D-shaft type); a printed pin stands in if no encoder is fitted |
| 18.3 | Indicators show only what the system knows | DONE (DOC) | one LED on the 3V3 rail |
| 18.4 | Disposition if not functional | DONE (DOC) | printed blank; E11 |

## Section 19: thermal
| # | Requirement | Status | Where |
|---|---|---|---|
| 19.1 | Ventilation for Pi, LCD, players, bank, controls, structure | PARTIAL | paths and free areas in ENGINEERING_REVIEW section 9 and `validation.json` "cooling"; qualitative, no flow model |
| 19.2 | Test procedure with configurations, locations, ambient, duration, workload, limits, stop criteria | DONE (DOC) | OWNER_TEST_PLAN section 6 |
| 19.3 | Unknown limits marked unresolved | DONE (DOC) | R4 and bank limits are unresolved |

## Section 20: analysis
| # | Requirement | Status | Where |
|---|---|---|---|
| 20.1 | Stale hand-typed table removed | DONE (CAD) | `analyze.py` deleted |
| 20.2 | Per-body export: name, category, revision, volume, box, centroid, mass source, assembly, configuration | DONE (CAD) | PARTS.csv (one row per body; quantity is always 1) |
| 20.3 | Fail on missing or unexpected body, other revision, exclusive bodies together, missing mass | DONE (CAD) | assertions in `parts.py`, `analysis.py`, `evidence.py` |
| 20.4 | Fasteners, pins, feet, cables, electronics, window, player, bank included | DONE (CAD) | PARTS.csv; no washers or inserts exist |
| 20.5 | Solid volume, density assumption, slicer weight, measured mass kept apart | DONE (CAD) | `mass_source`; slicer weights replace the estimate when present; nothing has been weighed |
| 20.6 | Total, printed, lid, base mass; centre of gravity; hinge moments; stability; tipping; envelope | DONE (CAD) | `validation.json` |
| 20.7 | Open envelope from CAD boxes | DONE (CAD) | `chk_envelope` |
| 20.8 | Portability against the targets | DONE (DOC) | FINDINGS M13 |

## Section 21: manufacturing
| # | Requirement | Status | Where |
|---|---|---|---|
| 21.1 | Every final part against the usable plate: orientation, brim, supports, exclusions; diagonal | DONE (CAD) | `manufacturing/plate_fit.json` from the exported meshes |
| 21.2 | Printability audit, with the listed attention points and sections near 1.2 mm | DONE (DOC) | PRINTING.md sections 3, 4 |
| 21.3 | Part-level material recommendation | DONE (DOC) | PRINTING.md section 2; `docs/tables/PRINT_TABLE.md` |
| 21.4 | Three colours at 6 and 8 mm against the slicer's layers | DONE (CAD) | `manufacturing/slicer_results.json` "colour_change" |
| 21.5 | Actually slice every production part | see PRINTING.md section 5 | per-part result in `docs/tables/PRINT_TABLE.md`; layer previews were not looked at by a person |

## Sections 22 to 28
| # | Requirement | Status | Where |
|---|---|---|---|
| 22.1 | Assembly procedure, 19 topics, per step: parts, fasteners, tools, access, inspection, risks | DONE (DOC) | ASSEMBLY.md; not carried out |
| 22.2 | Ten service procedures | DONE (DOC) | SERVICE.md |
| 23.0 | One final revision for all validation | DONE (CAD) | every raw file carries the same `geometry_rev` |
| 23.1 | Static configurations | DONE (CAD) | `chk_static1` to `3` |
| 23.2a | Clamshell, door, keyboard, cartridge, shutters, stabilizer trajectories | DONE (CAD) | `chk_sweep_*`; lid every 5 degrees plus 1 past the stop |
| 23.2b | Door latch, clasp | NOT DONE in the kernel | flexures: strain by calculation (`NUMBERS.md`), function on coupon F and test M11 |
| 23.2c | R4, Echo Mini and insert removal; control actuation | DONE (CAD) | as 6.3o; `chk_keys`: the four keys pressed 0.3 mm, each cap meeting only its own switch. The dial's turn and push are not swept (a round part on a round shaft) |
| 23.3 | Connected hardware | PARTIAL | native plugs, receiver, both power modes. Headphone, player USB-C and keyboard USB-C plugs are not modelled |
| 23.4 | Interference classification, allow-list, raw results | DONE (CAD) | `evidence.py` ALLOW: thread forming, detent in transit, designed stop, interlock demonstration |
| 23.5 | Critical clearances | DONE (CAD) | `evidence/clearances.json` |
| 24 | Coupons A to H, each with file, material, orientation, settings, hardware, procedure, criteria, registry effect | DONE (DOC) | COUPONS.md; `manufacturing/coupons/`. H is combined with D |
| 25 | Bill of materials | DONE (DOC) | BOM.csv |
| 26 | Deliverables | DONE (DOC) | manifest in START_HERE.md |
| 27.1 | Measurement sheet with all listed columns | PARTIAL | OWNER_MEASUREMENTS.md; no drawings or annotated photographs |
| 27.2 | Physical test checklist with objective criteria | DONE (DOC) | COUPONS.md, OWNER_TEST_PLAN.md |
| 28 | Gates A to E | DONE (DOC) | RELEASE_GATES.md |

## Original implementation brief
| Brief | Requirement | Status | Where |
|---|---|---|---|
| Direction | Cassette-futurist look; MAGWRITE / MW-02 only; no fake mechanisms or electronics | DONE (CAD) | Option 3 exterior kept; controls real or an honest blank |
| Hardware | LCD left, recessed replaceable graphite bezel, active pixels clear; verify variant | DONE (CAD) / OWNER | bezel on four screws; variant per maker data |
| Hardware | Optional centre strip, reduced if packaging demands; no unimplemented media claims | DONE (CAD) | E11 |
| Hardware | Universal bay, R4 portrait, removable without tools, Echo insert, common interface | DONE (CAD) | E08 |
| Hardware | Soft contact pads | DEVIATION | printed (E00) |
| Hardware | Hinged smoked amber transparent door, orange latch | DEVIATION | translucent printed window (E00); orange latch as asked |
| Hardware | Touchscreen, charging, headphone, button access; ventilate the R4; validate temperatures; no player modification; independent power | PARTIAL / PHYSICAL | 12.3, 12.5 above |
| Hardware | TH40 unmodified, tool-free, finger recesses, transport retention, charging and switch access, low front lip, no keys pressed | DONE (CAD) / OWNER | section 13 above |
| Hardware | Pi 2B, standoffs, cooling, heatsink and connector clearance, microSD underside, USB adapters and receiver, protected DSI path | DONE (CAD) / PHYSICAL | sections 10, 14, 19 above |
| Hardware | Removable bank or external 5 V; parametric carrier; safe shutdown; mutually exclusive inputs; native power access | DONE (CAD) | E10; ELECTRICAL.md |
| I/O | Native connectors only, right or rear by actual orientation; plug clearance; replaceable panels | DONE (CAD) | DATA on the left face, POWER on the rear, as Option 3 justified |
| I/O | Captive shutters, grips, orange marks, detents, replaceable tracks, labels, parking, full travel; not closed over cables; ventilation independent | DONE (CAD) | section 15 above |
| Envelope | Width 285 to 300, depth 160 to 175, thickness 45 to 55 if the stack permits, lid about 160, wall 2.5 to 3, opening 110 to 120 | PARTIAL | width and opening met; depth and thickness are not: FINDINGS M13 |
| Envelope | Metal torque hinges or validated alternative | DEVIATION | printed detent hinge (E00, E04); not validated until coupon A |
| Envelope | Reinforced attachment; cable bend and strain relief; closure checks; closed retention; perimeter stops; tipping resistance with R4 and keyboard removed | DONE (CAD) / PHYSICAL | sections 8 to 11 above |
| X1C | Verify the plate; split deliberately; PETG | DONE (CAD) | PRINTING.md |
| X1C | Heat-set inserts | DEVIATION | E00, E01 |
| X1C | Mechanical joints, alignment, reinforced hinge mounts, replaceable wear parts, service panels; no glue; seams styled; support minimised | DONE (CAD) | E01 to E04; PRINTING.md |
| Execution 1 | Single registry with status; true-scale proxies; estimates marked | DONE (DOC) | section 6 above |
| Execution 2 | Validate packaging, states, sweep, retention, inserts, battery, I/O, shutters, cable, ventilation, centre of gravity, print boundaries; show unresolved items | DONE (CAD) | section 23 above; KNOWN_LIMITATIONS.md |
| Execution 4 | Review package of renders, drawings, validation report | DONE (DOC) | `renders/final/` |
| Execution 5 | Source, STEP, STL or 3MF, BOM, fastener specs, assembly, orientations, coupons, evidence | DONE (DOC) | manifest in START_HERE.md |
| Gate | Unresolved measurements or interference block production release | DONE (DOC) | RELEASE_GATES.md: not released |
