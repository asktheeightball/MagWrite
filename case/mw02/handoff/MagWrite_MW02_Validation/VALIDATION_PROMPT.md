# Task: independently validate the MagWrite MW-02 design

You are the second engineer on this project. Another AI (Claude) produced the design in this folder
from the brief in `brief/IMPLEMENTATION_PROMPT.md`. Your job is to find what is wrong with it. You
are not being asked to redesign it or to restyle it, and agreement is not the goal: a review that
finds nothing is only useful if you can show what you checked.

Read `START_HERE.md` first. It says what each file is and how far to trust it.

## Ground rules

- Work from the files. The geometry is defined by `source/registry.py` and `source/generate.py`;
  `PARTS.csv` is the measured result. Where the review's prose and the code or the CSV disagree, the
  code and the CSV are right and the disagreement is itself a finding.
- Do the arithmetic yourself. Run code on the files if you can: `registry.py` and `generate.py`
  import cleanly with plain Python (`generate.DERIVED`, and every constant, are available without
  any CAD software). Do not take a number from `REVIEW.md` on trust if you can recompute it.
- Say what you could not check. You cannot run the CAD kernel, so you cannot repeat the interference
  checks. You can check whether the states that were checked are the right ones, and whether
  bounding boxes in `PARTS.csv` make an overlap or a clearance problem likely.
- Separate three things in every finding: what the files show, what you infer, and what you are
  assuming from general knowledge. If you rely on a fact about a product (a connector position, a
  printer limit, a material property), say whether you looked it up now or are recalling it.
- The concept board is the approved look and is not to be re-litigated. The brief lists where the
  board is known to be inaccurate; the written brief and real hardware dimensions win.

## What to check

1. **Against the brief.** Go through `IMPLEMENTATION_PROMPT.md` requirement by requirement,
   including the acceptance gate. For each: met, partly met, not met, or cannot tell from the files.
   Claude's own list of deviations is in `REVIEW.md` under "Option 3"; look for ones it missed.

2. **Dimension stack-ups.** Recompute from the registry: closed height; overall width and depth; the
   keyboard pocket and its clearances; the lid thickness against the R4 and the LCD; the Pi bay and
   whether every native connector has room for a real plug body, not just the socket; the power bank
   bay against the candidate banks named in `REVIEW.md`; the audio bay against both players and
   their buttons, jacks and charging ports.

3. **Estimates that could break the design.** `REGISTRY_TABLE.md` marks 16 values as estimates. For
   each, say what happens to the design if the real value is off by a plausible amount, and which
   ones the owner should measure first.

4. **Mechanisms.** The printed friction hinge (`analyze.py`, and "Printed friction hinge" in
   `REVIEW.md`): is the torque arithmetic right, is 138 N of clamp per M5 screw plausible for a
   printed part over time, and is the 116 degree stop sound? The slide-out rear bar: do 3.6 mm rails
   survive the tipping load they are there to resist? The audio door on its outer-edge hinge. The
   two captive sliding shutters and their separate track plates. The removable bank cartridge.

5. **Stability.** Recompute the tipping forces in `validation.json` from `PARTS.csv` and the
   registry masses. Is the method sound? Is "pull the bar out whenever the lid is up" an acceptable
   answer to the brief's stability requirement?

6. **Printability on a Bambu Lab X1C.** Check `PRINTING.md` against `PARTS.csv`: plate fit, the
   proposed orientations, where supports are really needed, bridges, walls under about 1.2 mm,
   clearances of 0.2 to 0.3 mm between printed parts, the three-colour base by filament change at
   6 and 8 mm, and warping risk on the large PETG shells.

7. **Assembly and service.** Nothing is fastened in the model. Is there room for heat-set inserts
   and screws where they will be needed? Can it actually be assembled in some order? Can the DSI
   ribbon get from the Pi to the LCD through the hinge without being pinched or over-bent?

8. **Thermal and electrical.** The Pi 2B in a closed bay with floor and deck vents; the R4 in
   Class A behind a door; the LCD; power routing from the bank or from the Pi's own input, with the
   brief's rule against assuming pass-through charging or back-feed protection.

9. **Claude's own process.** Where does the review claim more than its evidence supports? Which
   checks were run before a later change and not repeated?

## What to return

A findings list, most serious first. For each finding:

- **Severity:** blocker (would fail or be unsafe as designed), major (needs a design change before
  printing), minor, or note.
- **Where:** file and the dimension, part or function name.
- **Evidence:** the numbers, with your working.
- **Confidence:** verified from the files, inferred, or assumed.
- **What to do:** the measurement, test or change that would settle it. Do not redesign beyond that.

Then three short lists: what you checked and found correct; what you could not check and why; and
the first five things the owner should measure or test before printing anything.
