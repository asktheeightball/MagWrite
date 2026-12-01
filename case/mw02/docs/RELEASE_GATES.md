# MW-02 release gates

The five gates of work package WP-MW02-001 section 28, each criterion with its evidence. A gate passes only if
every criterion under it does. "Pass (CAD)" means passed as far as CAD and analysis can show; it is not a
physical result.

**Disposition: ENGINEERING COMPLETE - PHYSICAL VALIDATION REQUIRED.**
Gates A, B, C and D pass on the evidence below. Gate E has not been attempted: nothing has been measured,
printed or powered. The enclosure is not released for printing; the coupons are.

## Gate A: industrial design preservation - PASS
| Criterion | Result | Evidence |
|---|---|---|
| Option 3 recognizable | Pass | `renders/final/` against `renders/option3/` |
| LCD on the left and dominant | Pass | unchanged |
| Audio bay on the right | Pass | unchanged |
| TH40 removable | Pass | latches; `chk_sweep_keyboard` |
| Colours and materials coherent | Pass, with one owner-directed change | the window is translucent printed PETG, not clear sheet (DECISIONS E00) |
| Closed appearance intentional | Pass | renders 06, 07 |
| Mechanical changes documented and justified | Pass | DECISIONS.md, "Deviations from the Option 3 exterior" |

## Gate B: engineering completeness - PASS, with provisional geometry named
| Criterion | Result | Evidence or caveat |
|---|---|---|
| All mechanisms have functional geometry | Pass | ENGINEERING_REVIEW sections 3 to 7 |
| Joints and fasteners modelled | Pass | 88 entries, `docs/tables/FASTENERS.md` |
| Hardware retention implemented | Pass | Pi posts, LCD bars, inserts, latches, cartridge detent |
| Hinge and stop engineered | Pass | detent hinge; parametric stop |
| Rear stabilizer engineered | Pass | printed T rails, gibs, stop, detent |
| DSI routing resolved | Pass | continuous route; elastica |
| Native ports have usable connector access | Pass against typical plugs | owner's plugs to be measured |
| Both audio inserts supported | Pass, provisional | control positions along the players' edges are placeholders (FINDINGS M04) |
| Keyboard extraction and retention resolved | Pass, provisional | case height, socket position and strap loop unmeasured (FINDINGS M05) |
| Bank removal and power architecture resolved | Pass | the bank itself is not chosen |
| Assembly order executable | Pass on paper | ASSEMBLY.md; reasoned from the geometry, not rehearsed |
| No critical geometry depends on an unexplained placeholder | Pass | five placeholders remain, each explained, each named as such in the model: `r4_*_PLACEHOLDER` and `echo_*_PLACEHOLDER` notches (the two inserts, each a short reprint), `kb_port_notch_PLACEHOLDER` (a notch in the base's divider wall: file it or reprint the base half if it is wrong, so measure first), `lcd_dsi_connector_ESTIMATE` (where the socket sits on the back of the panel: it moves the last 30 mm of the cable's run in the lid and nothing printed), the bank stand-in (cartridge packing) |

## Gate C: CAD and analytical validation - PASS
| Criterion | Result | Evidence |
|---|---|---|
| Final geometry reproducible | Pass | `python assembly.py`, then `scripts/full.json` through the SolidCraft MCP server; the revision is the hash of that script |
| All expected bodies accounted for | Pass | `evidence/raw/build_full.json`: no missing, no unexpected body |
| Current volume and centroid data drive the analysis | Pass | PARTS.csv from the kernel's `measure`; same revision |
| All final-state regression checks executed | Pass | `evidence/checks.json`: every check on the final revision |
| Mechanism trajectories validated | Pass, with stated gaps | lid, door, keyboard, cartridge, shutters, bar, player and insert removal, keys. Door latch and clasp bend and are not swept (ENGINEERING_REVIEW section 11) |
| No unexplained interference | Pass | every reported overlap matches one of five named rules |
| Critical clearances documented | Pass | `evidence/clearances.json`, tabulated in `docs/tables/CHECKS.md` with the pairs that touch by design named |
| Stability uses actual support geometry | Pass | `docs/tables/STABILITY.md` |
| Hinge and stabilizer calculations current | Pass | `validation.json` |
| Final size and weight documented | Pass | ENGINEERING_REVIEW section 10; printed masses are the slicer's filament weights, not yet a scale's |
| Evidence corresponds to one revision | Pass | every raw file carries it; `evidence.py report` lists stale files (none) |

## Gate D: manufacturing readiness - PASS (CAD and slicer; nothing printed)
| Criterion | Result | Evidence |
|---|---|---|
| All printed parts fit the X1C | Pass | `manufacturing/plate_fit.json`, from the exported meshes |
| Orientations defined | Pass | `docs/tables/PRINT_TABLE.md` |
| Structural layer orientations justified | Pass | PRINTING.md section 4 |
| Supports and bridges assessed | Pass | PRINTING.md section 4 |
| Minimum wall thickness assessed | Pass | PRINTING.md "Sections at or under 1.2 mm" |
| Materials specified | Pass | PRINTING.md section 2 |
| Fasteners specified | Pass | BOM.csv; FASTENERS.md |
| Manufacturing files exist | Pass | `manufacturing/` |
| Assembly and service documents exist | Pass | ASSEMBLY.md, SERVICE.md |
| Test coupons supplied | Pass | `manufacturing/coupons/`, COUPONS.md |
| Slicer verification completed or recorded as pending | Completed in Bambu Studio for every print file, both optional parts and every coupon piece | `manufacturing/slicer_results.json`, `docs/tables/PRINT_TABLE.md` ("What the slicer said"). Pending: nobody has looked at a layer preview |

## Gate E: physical prototype release - NOT PASSED (not attempted)
This gate cannot pass on CAD. Every row is open.

| Criterion | Evidence required | State |
|---|---|---|
| Actual hardware fit | OWNER_MEASUREMENTS entered; tests FIT1 to FIT7 | open |
| Hinge torque and retention | coupon A1, A5, A6; then M1, M2 | open |
| Hinge stop | coupon A4 | open |
| Stabilizer structural behaviour | coupon C | open |
| Stability in intended configurations | S1 to S7 | open |
| DSI cable movement | coupon B; EL7, EL8, M3 | open |
| Shutter clearance and retention | coupon D; M10 | open |
| Keyboard retention | coupon E (E1 to E5); M5 to M7 | open |
| Audio door and latch | coupon F (F1 to F3); M8 | open |
| Power-bank compatibility | bank chosen; EL2 to EL6, EL11 to EL13 | open |
| External power compatibility | EL5 | open |
| Safe shutdown | EL9 | open |
| Thermal performance | T1 to T7 | open; two limits unresolved |

## What may be printed now
- **Yes:** the coupons (`manufacturing/coupons/`).
- **Not yet:** the enclosure. Before it: the measurements of priority 1 to 5 in `OWNER_MEASUREMENTS.md` entered in the registry; coupons A to G passed and
  what they change entered; the model rebuilt and the checks rerun (`START_HERE.md`).
