# MW-02 known limitations

What this release candidate does not do, does less well than the brief asked, or has not shown. Numbers are
computed, not measured. Each item says what would change it. The figures behind items 1, 2, 3, 12 and 17 are in
the block at the foot of this page, written from `validation.json`.

## In use
1. **With the bar stowed the open machine can be pushed over backward.** Keyboard in, lid on its stop, bar
   stowed: it stands, but a light push at the lid's top edge tips it before it slides. A touch on the screen
   does not; a hand leaning on the lid does. With the bar out it slides before it tips. Working rule until test S6 says otherwise: bar out whenever
   the lid is open on a desk. *Would change it:* S6; TPU feet do not help (they raise the sliding force, not the
   tipping force).
2. **The lid has five positions, not any position.** Shut, 70, 85, 100 and 115 degrees. Between them it is held
   only by a light drag that will fade. The detent force is computed, and it varies about fourfold across the
   plausible range of friction and stiffness. *Would change it:* coupon A; pawl thickness.
3. **The interlock stops the bar 5 mm short of home, not at its out position.** With the keyboard out, what
   keeps the bar out under load is its detent (computed at about three times the most that desk friction can
   push on it), not the latch blockers. If the bar is pushed in by hand with the keyboard out, the machine will
   fall backward. *Would change it:* a second blocker position; not designed.
4. **The audio door's window is translucent, not clear.** It is printed. The pocket takes a cut 2.0 mm clear
   sheet if one is ever wanted.
5. **The Echo Mini's USB-C and card slot cannot be reached while it is in its insert.** It lies across the bay
   and fills its width; its jacks have room, its other end does not. It is charged out of the bay.
6. **The audio door has no crisp stop at 90 degrees.** It opens to 90 by design; the leaf meets the recess wall
   at about 100, and from about 94 the door's outer face rubs the lid's skirt at the front corner.
7. **R4 plugs must be right-angle with the door shut.** The plug well is 18 mm deep. Where each R4 control is
   along its edge has not been measured; the insert's notches are generous guesses.
8. **Changing a detent pawl means taking the lid off**, and that means taking the display out first, because the
   cables have no slack. About half an hour. Tune the pawls on coupon A.
9. **Typing height.** Key tops are 43 mm above the desk and the keyboard lies flat. The front lip is 21 mm.
   Nothing was done about it; a wrist rest is the answer.
10. **Shutters stay open while their sockets are in use**, and a shutter pushed against a plug stops on it.
11. **The bank's button and charging port cannot be reached in the bay.** The bank must start on load and is
    charged out of the cartridge. USB-C-only banks need a C-to-A lead in the cartridge.

## Size and weight
12. **Deeper and thicker than the brief's provisional targets.** 185 mm deep against 160 to 175; 74 mm shut
    with its feet against 45 to 55. Weight as carried: see the foot of this page. FINDINGS M13 gives the stack
    that makes it so.

## Not shown by this work
13. **Nothing has been printed, assembled, powered or measured.** Every fit is a CAD fit.
14. **Printed threads.** 62 screws cut their own thread in plastic. They survive a limited number of removals.
    The joints opened in service use nuts.
15. **Cable life.** The flexing span's radius (7.2 mm) is computed. No maker gives a figure to compare it
    with. The cable's contact side and the LCD socket's exact place are predicted, not confirmed.
16. **Temperatures.** None measured. No limit is known for the R4 or for any candidate bank.
17. **One rail alone.** If the heaviest machine tips diagonally so one rail takes all its weight, the computed
    deflection exceeds the 5 mm foot gap: the base's rear corner touches the desk first.
18. **Left detent may be softer than right.** The left pawl sits where `base_rail` spans the POWER / AUX garage.
    A partition now props it there, through a 1 mm roof. Coupon A is the right-hand hinge and cannot show it.
19. **Keyboard unknowns.** Case border height, the place of its USB-C and mode switch, and its strap loop are
    not measured. The notch for its sockets is a placeholder; there is no relief for the loop.
20. **Slicer previews not inspected.** Each part slices; nobody has looked at the layers. The slicer drops a
    wall too thin to print without saying so; the only trace is a part that ends a layer short, which happens on
    the cable shield's top edge and the cable cover's lip (both knife edges, both better blunt).
21. **Assembly order reasoned, not rehearsed.** Screw access was worked out from the geometry.

## In the documentation and the model
22. **The independent review's full text was not available.** Its findings table was.
23. **Feature positions are literals in the code**, not registry rows. Hardware sizes, clearances and mechanism
    parameters are in the registry.
24. **The measurement sheet has no drawings or photographs.**
25. **Plugs for the players and the keyboard are not modelled**, and no cable is modelled beyond its plug.
26. **The door latch and the clasp are not swept in the kernel**: they bend. Their strains are computed.
    **The two optional dummy parts for the control strip are not in any check**: they are built beside the
    assembly from the same dimensions, exported and sliced.
27. **No finite-element or flow model** of anything.

## Found on the last revision
28. **The Echo Mini insert's front skin is free along its hinge-end edge.** The relief that lets the insert tip
    out cuts its 2 mm end wall away there. Nothing loads the skin, but it flexes under a finger, and the insert
    needs printed supports (PRINTING.md section 4). *Would change it:* a 4.5 mm end wall on that insert, a
    one-part reprint. Not done here: it would have meant a fifth geometry revision and a full re-validation for
    a cosmetic stiffness.

## Figures behind items 1, 2, 3, 12 and 17
<!-- gen:limits -->
- Item 1: keyboard in, bar stowed, lid on its stop: rear margin 35 to 45 mm; 3.5 to 4.5 N at the lid's top edge tips it (4.9 to 6.2 N at the screen's centre); it would slide at 4.5 to 5.7 N.
- Item 2: detent holding torque 0.57 N.m computed; 0.34 to 1.37 across friction 0.15 to 0.4 and modulus 1500 to 2200 MPa. Gravity asks for 0.24 N.m at 70 degrees and 0.19 at 100 with the R4 in.
- Item 3: 17 N to push the bar in from deployed (computed; 12 at low friction) against at most 5.7 N of desk friction.
- Item 12: 185.0 mm deep, 74.0 mm shut on its feet, 2.32 kg as carried with R4, keyboard and a 220 g bank (slicer filament weight, part only, for 59 print files (0.20 mm layers, 4 walls, 25 % gyroid, PETG); no printed part is on the density estimate).
- Item 17: one rail alone 6.8 mm at the heaviest machine, against a 5 mm foot gap; both rails sharing 3.7 mm.
<!-- /gen:limits -->
