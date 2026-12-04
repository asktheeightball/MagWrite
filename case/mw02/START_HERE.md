# MagWrite MW-02 case: start here

**Status: CAD PROTOTYPE READY - OWNER MEASUREMENTS / CRITICAL TESTS REQUIRED**

**2026-12-02: simple-kit revision.** The stabilizer bar, port shutters, heat-set inserts, perfboard and breakout boards are gone
(since 2026-12-03 six inserts are back, for the fascia's screws only);
the one build guide, with a picture for every step, is `docs/BUILD_GUIDE.md`. Sections below, `docs/ASSEMBLY.md`, `docs/ELECTRICAL.md`, `PRINTING.md`
and the pictures in `renders/` still describe the earlier design wherever they mention those parts. The generated tables
(`BOM.csv`, `docs/tables/`, `manufacturing/PLATES.md`) are current.

The design is simplified, built in CAD, checked for fit and interference, exported and sliced. Nothing has been
measured on the real hardware, printed, assembled or powered. The next status, READY FOR FIRST PROTOTYPE PRINT,
needs the measurements and the three test pieces below. PHYSICAL PROTOTYPE VALIDATED needs the machine built.

| | |
|---|---|
| Work package | WP-MW02-002, simplification and practical prototype readiness |
| Branch | `mw02-wp002-simplification` |
| Geometry revision | `5a62868040` (the hash of the geometry commands in `scripts/full.json`; colours are not part of it) |
| Earlier revision, recoverable | git tag `mw02-wp001-baseline` (geometry `05d2636b0e`, PR 2) |
| Design | Option 3 in shape and layout, refitted to the measured keyboard: 296 x 187 x 80 mm shut (190 deep over the front clasp). It was 296 x 185 x 74 before the keyboard was measured. One colour, ivory, with orange accents (owner, 2026-12-01) |
| Printer and material | Bambu Lab X1C, PLA throughout (Bambu PLA Basic; owner, 2026-12-01) |
| Bought mechanical hardware | 66 M3 screws, 13 M3 hex nuts, 18 M3 heat-set inserts (11 standard, 7 short), 2 M5 x 25 screws with nyloc nuts. Nothing else |

## What to do next, in order

1. **Measure** (an evening with a caliper and a kitchen scale): `docs/OWNER_MEASUREMENTS.md`, items A to Q, each
   with a diagram. Item K matters most: the TH40's strap loop is moulded on, and the keyboard pocket has no relief
   for it yet. Tell Claude the numbers, or put them in `registry.py` / `reg_eng.py`.
2. **Bench-try the power bank** as soon as you have one: Pi and display on the desk, an hour at the writing screen.
   A bank that switches itself off at low current is no use, and no maker publishes that figure.
3. **Print the three test pieces** (`manufacturing/coupons/`, 215 g, about 8 h) and run `docs/TESTS.md`
   T1 to T3: the hinge and display cable, screws in plastic, the stabilizer slide. Six of the fourteen pieces are
   production parts you keep.
4. **Print the small fit parts** listed in `docs/TESTS.md` (I/O panels, inserts, tray, a keyboard button, the door)
   and try them against the real hardware.
5. **Rebuild** with the measured numbers and any change from the tests (the list at the foot of this file), then
   print the four large shells and everything else: `PRINTING.md`, `docs/tables/PRINT_TABLE.md`.
6. **Assemble**: `docs/ASSEMBLY.md`, with `BOM.csv` for the screws.
7. **Try the machine**: the twelve checks at the end of `docs/TESTS.md`.

What may be printed today, before any measurement: everything except `base_l`, `base_r`, `lid_display` and
`lid_audio`.

## Rules of use that come with the design

- Pull the rear bar out before opening the lid on a desk, and always before lifting the keyboard out. With the
  keyboard and the bank both out, the lid open and the bar stowed, the machine goes over backward at a touch
  (computed: about 0.4 N at the top of the lid). There is no interlock now.
- A shutter stays open while a cable is in one of its sockets.
- Shut down before drawing the bank tray.
- The case is PLA, which softens at about 55 to 60 degC. Do not leave the machine in a parked car or in direct sun.
  Normal Pi heat is not expected to reach that; the one-hour temperature check in `docs/TESTS.md` stays.
- PLA is more brittle than PETG. Drive every screw by hand, and treat the thin features with care (the list in
  `PRINTING.md`).

## Documents

| Read | For |
|---|---|
| `docs/OWNER_MEASUREMENTS.md` | what to measure, with diagrams |
| `docs/TESTS.md` | the three test pieces and the twelve checks on the machine |
| `PRINTING.md`, `docs/tables/PRINT_TABLE.md` | settings, orientation, supports, weight and time per part |
| `docs/ASSEMBLY.md` | illustrated assembly and service |
| `BOM.csv` | every screw and nut by size and count, purchases, printed parts |
| `docs/SIMPLIFICATION.md` | what was removed, merged, simplified and kept, with before and after numbers |
| `docs/FINDINGS.md` | what became of each finding of the earlier review |
| `docs/REFERENCES.md` | reference designs and maker drawings used |
| `docs/ELECTRICAL.md` | power and the control strip wiring |

Pictures: `renders/final/` (26 views and sections, and a dimensioned drawing). CAD: `out/mw02_wp002.sc` (native,
not in git: rebuild from `scripts/full.json`), `manufacturing/step/` (the assembly and every part as STEP),
`manufacturing/MW02_all_plates.3mf` (ONE Bambu Studio project with all 47 parts on 11 labelled plates for the
AMS, plus three labelled OPTION plates: the logo lid, the logo name plate and the acrylic door frame; already sliced; plate list in `manufacturing/PLATES.md`; not in git, `python plates.py` remakes it),
`manufacturing/MW02_logo_parts.3mf` (optional: the lid's display half and the name plate with the heritage logo inlaid;
print these two INSTEAD of the plain ones; see "Logo version" in `PRINTING.md`; `python plates.py logo` remakes it),
`manufacturing/print_acrylic/` and `manufacturing/laser/door_pane.svg` (optional: the audio door as a printed frame with a
laser-cut 3 mm acrylic window; see "Acrylic door window" in `PRINTING.md`),
`manufacturing/print/` (print-oriented STL), `manufacturing/sliced/` (one Bambu Studio project per part, not in git:
`python slice.py` remakes them).

## The numbers

| | |
|---|---|
| Print files | 47, all re-sliced for PLA; 1.22 kg of filament with supports; 37 h if each is printed alone |
| Largest parts | `lid_display` 194 x 165 x 53 mm, `base_l` and `base_r` 148 x 183 x 56 mm; all fit the 256 mm plate; `rear_bar` lies diagonally |
| As carried: R4, keyboard, 150 g bank | 2.33 kg |
| Lid with the R4 | 983 g; it pulls shut with 0.89 N.m when shut and rests on its stop with 0.42 N.m at 115 degrees |
| Hinge | M5 pivots; clicks at shut, 70, 85, 100 and 115 degrees; computed holding torque 0.85 N.m (it was 0.57 in PETG: PLA is about 50 % stiffer, bending modulus 2700 MPa used, was 1800). About 10 N at the lid's front edge opens it from shut. Expect test T1 to ask for thinner pawls (`det_t` 2.8 instead of 3.2) |
| Stabilizer click | computed at about 12 N to pull the bar out and 25 N to push it back |
| Stability, lid open, keyboard and bank in | tips at about 3.8 N on the lid's top edge with the bar stowed, 9.6 N with the bar out (it slides first at about 5.7 N) |
| Display cable | 300 mm, 15-way, 1.0 mm pitch; computed smallest moving radius 7.2 mm |
| Kernel checks on this revision | 112 interference states and samples, 112 passed; 20 minimum clearances, 20 passed (`docs/tables/CHECKS.md`) |
| Slicing | every print file and test piece slices in Bambu Studio without a slicer warning. That shows a part can be sliced, not that it prints well; the layer previews were not looked at by a person |

## What is not known yet

- Whether the printed pawls hold the lid as computed (T1). In PLA they are computed stiffer than wanted, so a
  thinner pawl is the likely outcome.
- Whether the key strip's webs survive in PLA. They see 1.4 % strain per press and are the part most likely to
  crack; if they do, the strip is split back into separate keys.
- Whether the display cable is happy over many openings (T1, then the machine).
- The keyboard's border height, strap loop and socket positions; the R4's control positions; the bank (measurements).
- How well screws hold in your filament at the drawn pilot size, and which insert hole size suits it (T2).
- Anything about heat or power: nothing has been powered.

## Possible later additions (not designed yet)

Ideas that were talked through and set aside. None of them needs anything changed now.

- **Carry strap.** Two small printed lugs, one on each side face at the hinge, each held under a longer M5 hinge
  screw (about M5 x 35 in place of M5 x 25), with a bought strap between them. The hinge towers and their steel
  screws are the strongest part of the case, so this is the place to carry it from. It is a retrofit: print two lugs,
  swap one screw at a time, the lid never comes off. Still to check when it is designed: that the lugs clear the lid
  through its whole swing, and that the hinge screw stays only lightly tightened so the lid still turns.
- **The rear bar is not a handle.** It is 8 mm deep and bows about 10 mm under the machine's own weight if gripped
  in the middle; a jolt would crack it. Do not carry the machine by it.
- **Spine and hinge barrels as one part.** They were separate for colour. With the case all ivory they could be
  merged, saving two parts.

## Rebuild after a change

The CAD kernel is SolidCraft, driven through its MCP server. Change a number in `registry.py` or `reg_eng.py`, then:

```
python assembly.py                  # scripts/full.json, scripts/meta.json; prints the geometry revision
#   in the kernel: new design, run scripts/full.json, measure
python evidence.py ingest <build reply> build_full
python parts.py ; python states.py  # body table; check scripts for this build
#   in the kernel: run each scripts/chk_*.json
python evidence.py ingest <reply> <chk name> ; python evidence.py report
python manufacture.py jobs ; python coupons.py
#   in the kernel: run scripts/export_*.json and scripts/coupon_T*.json
python manufacture.py collect ; python manufacture.py orient ; python coupons.py collect
python slice.py --src manufacturing/coupons --out manufacturing/coupons/sliced
python slice.py
python analysis.py ; python bom.py ; python docs_gen.py
python renders.py                   # then the screenshots in the kernel
```

Claude can run the whole list; ask for "rebuild MW-02 with these measurements".
