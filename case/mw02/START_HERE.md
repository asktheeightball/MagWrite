# MagWrite MW-02 case: engineering release candidate

**Disposition: ENGINEERING COMPLETE - PHYSICAL VALIDATION REQUIRED.**
The CAD, the analysis, the manufacturing files and the documents are complete and agree with each other on one
geometry revision. Nothing has been measured on the real hardware, printed, assembled or powered. The coupons
may be printed now. The enclosure may not, until the owner's measurements and the coupon tests are in.

| | |
|---|---|
| Work package | WP-MW02-001, integrated engineering completion |
| Design baseline | Option 3, commit `45b134a` on branch `mw02-option3-case` |
| This work | branch `mw02-engineering-completion` (not merged) |
| Geometry revision | `05d2636b0e` (the hash of `scripts/full.json`; every piece of evidence carries it) |
| Owner rule | almost entirely 3D printed; the only bought mechanical hardware is M3 and M5 screws and nuts (DECISIONS E00) |

## Read in this order
1. `docs/RELEASE_GATES.md`: what passes, on what evidence, and what is still open.
2. `docs/KNOWN_LIMITATIONS.md`: what it does not do.
3. `docs/FINDINGS_CLOSURE.md`: the review's 21 findings, one by one.
4. `docs/OWNER_MEASUREMENTS.md`, `docs/COUPONS.md`, `docs/OWNER_TEST_PLAN.md`: what the owner does next, in that order.
5. `docs/ENGINEERING_REVIEW.md` and `docs/DECISIONS.md`: how it works and why.
6. `PRINTING.md`, `docs/ASSEMBLY.md`, `docs/SERVICE.md`, `docs/ELECTRICAL.md`, `BOM.csv`.
7. `docs/REQUIREMENTS_TRACEABILITY.md`: every requirement of the work package and the brief.

## The numbers
<!-- gen:numbers -->
| | |
|---|---|
| Shut | 296.4 x 185.0 x 74.0 mm on its feet |
| Open on its stop (115 degrees) | 296.4 x 265.5 x 227.2 mm |
| As carried: R4, keyboard, 220 g bank | 2.32 kg (printed parts 1.03 kg; slicer filament weight, part only, for 59 print files (0.20 mm layers, 4 walls, 25 % gyroid, PETG); no printed part is on the density estimate) |
| Lid with the R4 | 951 g; gravity torque 0.84 N.m when shut, 0.39 N.m on the stop |
| Hinge | M5 pivots; detents at shut, 70, 85, 100, 115 degrees; computed holding torque 0.57 N.m |
| Stabilizer | printed T rails, 55 mm travel; 7.6 MPa and 3.7 mm at full weight transfer |
| Display cable | 300 mm; flexing span's smallest radius 7.2 mm (computed) |
| Bodies in the model | 205: 61 printed bodies in 59 print files, 109 screws and nuts, 35 stand-ins for bought parts |
| Fasteners | 81 M3 screws (62 cutting their own thread, 19 into M3 hex nuts), 2 M5 x 25 with nyloc nuts, the LCD's own 4 M2.5 screws, 1 filament pin |
| Kernel checks on this revision | 114 interference checks, 114 passed; 20 clearance checks, 20 passed (`docs/tables/CHECKS.md`) |
| Sliced with Bambu Studio | 59 of 59 print files slice (Bambu Studio 02.09.02.62, 0.20mm Standard @BBL X1C, Bambu PETG Basic @BBL X1C); 1.13 kg of filament with supports, 44 h of printing in all; 0 with a slicer warning (`docs/tables/PRINT_TABLE.md`) |
<!-- /gen:numbers -->

## What is the authority
| For | Authority | Generated from it |
|---|---|---|
| Every dimension | `registry.py`, `reg_eng.py` | `REGISTRY_TABLE.md`, `docs/OWNER_MEASUREMENTS.md` |
| Geometry | `generate.py` (Option 3 bodies) and `eng_*.py` (mechanisms), merged by `assembly.py` | `scripts/full.json`, `scripts/meta.json` |
| Volumes, centroids, boxes | the kernel's `measure` of that build | `PARTS.csv` |
| Mass, hinge, stability, envelope | `analysis.py` | `validation.json`, `DERIVED.json`, `docs/tables/` |
| Interference and clearances | the kernel, through `states.py` and `evidence.py` | `evidence/raw/`, `evidence/checks.json`, `evidence/clearances.json` |
| Print files | the kernel's exports, through `manufacture.py`, `coupons.py`, `slice.py` | `manufacturing/` |
| Fasteners and BOM | the fastener table built by the `eng_*.py` modules | `docs/tables/FASTENERS.md`, `BOM.csv` |

Superseded and removed: `analyze.py`, `mcp_scripts.py`, `check_scripts.py` (the Option 3 pipeline with its
hand-typed measurement table). Kept as history only: `REVIEW.md` (the Option 3 log), `renders/option3/`,
`out/mw02_option3_board.sc`, `options/` (Options 1 and 2, frozen), `handoff/` (the package sent for review).
Current pictures are in `renders/final/` and nowhere else.

## Rebuild and re-validate
The CAD kernel is SolidCraft, driven through its MCP server (not its command line). Python 3 for everything else.

```
python assembly.py            # scripts/full.json and scripts/meta.json; prints the geometry revision
#  through the MCP server: new_design, then batch {path: full.json}; save the reply; measure {}; save the reply
python evidence.py ingest <build reply> build_full
python evidence.py ingest <measure reply> measure_closed
python parts.py               # PARTS.csv from the kernel's measure
python states.py              # scripts/chk_*.json for this build's body names
#  through the MCP server: batch each chk_*.json; save each reply
python evidence.py ingest <reply> <chk name>        # once per check script
python evidence.py report     # evidence/checks.json and evidence/clearances.json; prints every failure
python analysis.py            # validation.json
python manufacture.py jobs    # scripts/export_*.json;  python coupons.py  writes scripts/coupon_*.json
#  through the MCP server: batch each export_*.json and coupon_*.json (the ones that cut end in a deliberate
#  failure so the cut is rolled back; the exported files stay)
python manufacture.py collect ; python manufacture.py orient ; python coupons.py collect
python slice.py               # Bambu Studio on every file in manufacturing/print (parts and the two optional parts)
python slice.py --src manufacturing/coupons     # and on every coupon piece
python analysis.py            # again: it now takes the printed masses from the slicer
python renders.py             # scripts/render_*.json, then screenshots through the MCP server
python bom.py ; python docs_gen.py ; python drawings.py
```

Every script refuses input from another geometry revision. To change a dimension: edit the registry, run the
list above from the top.

## Entering an owner measurement
Change the row's value in `registry.py` or `reg_eng.py`, change its class from `EST` to `MEAS` (or `TST` for a
coupon result), rebuild as above. `docs/OWNER_MEASUREMENTS.md` says which part each number blocks.

## Rules of use that follow from the design
- Pull the rear bar out whenever the lid is open on a desk (KNOWN_LIMITATIONS 1).
- The keyboard comes out only with the bar out; that is intended.
- A shutter stays open while a cable is in one of its sockets.
- Shut down with the orange key or from the keyboard before drawing the cartridge.

## Deliverable manifest
See `docs/MANIFEST.md` (generated: every file of the package with its purpose).
