# MagWrite MW-02: independent validation package

Upload this whole folder (or the ZIP) to the reviewer and give it `VALIDATION_PROMPT.md` as the task.

This is the design Claude built from the brief in `brief/IMPLEMENTATION_PROMPT.md`. The owner chose
"Option 3", the version that follows the concept board. It is a true-scale packaging model, not a
released product: no part has been printed and none of the bought hardware has been measured.

## What is in here

| File | What it is | How far to trust it |
|---|---|---|
| `brief/IMPLEMENTATION_PROMPT.md`, `brief/START_HERE.md` | The original brief and its acceptance gate | The requirement |
| `brief/01_MagWrite_Design_Board.png` | The approved look. Not dimensioned; the brief lists its known inaccuracies | Appearance only |
| `REVIEW.md` | Claude's engineering review: findings, interference checks, mass and stability, open measurements. It is a running log, newest sections near the top; "Option 3" and the two paragraphs after its tables are current | Claude's own claims: this is what to test |
| `PRINTING.md` | Per-part print plan for the Bambu Lab X1C | Claude's own claims; nothing was sliced |
| `REGISTRY_TABLE.md` | Every input dimension with its source and status. 16 are estimates nobody has measured | Sources are quoted, not re-verified |
| `PARTS.csv` | Every body in the built assembly: volume and bounding box (mm), measured by the CAD kernel on the final build | Machine output |
| `DERIVED.json` | The main derived dimensions (overall size, hinge axis, bay sizes) | Machine output |
| `validation.json` | Mass, centre of gravity, hinge torque, tipping forces | Computed from estimates: printed density 0.70 g/cm3, friction 0.25, several masses |
| `source/registry.py`, `source/generate.py` | The parametric source. `generate.py` turns the registry into every solid. The geometry is exactly what this code says | Ground truth for geometry |
| `source/analyze.py`, `source/mcp_scripts.py`, `source/check_scripts.py` | The stability arithmetic and the definitions of each checked state | Ground truth for what was checked |
| `renders/` | Renders of the final assembly in each state | Pictures; `02`, `06`, `06b`, `09` to `13` predate the last small change (track plates and grille outline) |

## Frame and conventions

Millimetres. Device closed, on the desk, seen from the typing side: X to the right, Y toward the
rear, Z up, origin at the front-left-bottom corner of the base. The lid is modelled closed and
opened by rotating it about the hinge axis (parallel to X, through Y 175, Z 48). `PROXY_` bodies are
true-scale stand-ins for bought hardware.

## What Claude says it verified

- No interference between any two bodies, closed and at lid angles 15 to 105 degrees in 15 degree
  steps, in every service state (audio door open with each player, keyboard out, bank out, both port
  shutters open). At 120 degrees only the hinge stop heels touch. Method: the CAD kernel's
  body-against-body boolean check. It finds overlaps. It does not find parts that are too thin, too
  close, unsupported, or impossible to assemble.
- Every printed part fits a 256 mm plate (the base as two halves).

## What Claude says it did NOT verify

No physical measurement of any hardware (all 16 estimates are still open). No fasteners, bosses,
joints or detents are modelled. The DSI ribbon's path through the hinge is not resolved. Nothing was
sliced or printed. No thermal test. The printed friction hinge has no test data. No power bank is
selected.
