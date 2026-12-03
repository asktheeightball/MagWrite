#!/usr/bin/env python3
"""Optional riser tray for the Kano wireless keyboard (PartPicker HW-003), so it can dock in the TH40's pocket.

  python kanotray.py jobs      writes scripts/kano_tray_export.json (a batch for the SolidCraft MCP server)
  python kanotray.py collect   manufacturing/print_options/kano_tray.stl (both halves, as they print) and the STEP of one half

The tray's outside is the TH40's case as the pocket knows it (kb_w x kb_d, kb_case_h tall), so the two turn buttons hold
it exactly as they hold the TH40 and nothing in the case changes. The Kano lies in a recess in its top, inside the
envelope the TH40's keys have in every check (5 mm in from the pocket walls, no higher than kb_h), so the checks made
for the TH40 cover it.

It is two identical halves: 260 mm does not fit the printer's 256 mm plate. A half turned half a turn is the other
half (the tray is the same front and rear), each is held by its own turn button, and the keyboard bridges the seam.
The rim is cut away at the seam, front and rear, to get fingers on the keyboard's edges.
Under the keyboard the tray is open cells between 3 mm ribs, right through: solid, the pair weighed 267 g and took 8 h.

Kano: 250 x 87 x 17.3 mm, 155.8 g (owner, from the maker's manual, 2026-12-02; not measured).
"""
import json
import os
import sys

import generate as g
import manufacture as man
from registry import V

HERE = os.path.dirname(os.path.abspath(__file__))
C, E = g.C, g.E
NAME = "kano_tray"
KANO = (250.0, 87.0, 17.3)
FIT = 0.5                                  # recess larger than the keyboard by this much on every side
TOP_GAP = 0.7                              # the Kano's top stays this far under the TH40's keycap height
HALF = V["kb_w"] / 2                       # 130
DEPTH, RIM_Z = V["kb_d"], V["kb_case_h"]   # 101, 31: the turn buttons' arms pass 0.6 over this
SEAT_Z = round(V["kb_h"] - TOP_GAP - KANO[2], 3)          # recess floor: 23.0
RIM_X = round((V["kb_w"] - KANO[0]) / 2 - FIT, 3)         # 4.5
RIM_Y = round((DEPTH - KANO[1]) / 2 - FIT, 3)             # 6.5
NOTCH = 15.0                               # finger gap in the rim, per half, at the seam
RIB = 3.0                                  # ribs the keyboard lies on, and the wall at the seam
CELLS = (3, 2)                             # open cells per half, along and across
CELL_X = round((HALF - RIM_X - RIB * CELLS[0]) / CELLS[0], 4)
CELL_Y = round((DEPTH - 2 * RIM_Y - RIB * (CELLS[1] - 1)) / CELLS[1], 4)
GAP = 6.0                                  # between the two halves on the plate

assert RIM_X >= 3.5 + 0.8, "the turn button's arm (3.5 reach) must land on the rim, clear of the keyboard"
assert RIM_X + FIT + V["kb_clr"] >= 5.0 and RIM_Y + FIT + V["kb_clr"] >= 5.0, "the Kano must stay inside the TH40 keys' envelope"
assert SEAT_Z + KANO[2] <= V["kb_h"] and RIM_Z - SEAT_Z >= 6.0, "not above the TH40's keycaps; recess deep enough to locate it"
assert HALF <= 250.0 and 2 * DEPTH + GAP <= 250.0, "both halves on one plate"


def jobs():
    meta = json.load(open(os.path.join(HERE, "scripts", "meta.json"), encoding="utf-8"))
    tdir = os.path.join(man.TEMP, "kano_" + meta["geometry_rev"])
    os.makedirs(tdir, exist_ok=True)                 # the server exports only into a folder that exists
    b = NAME
    cmds = [
        g.box(b, 0, HALF, 0, DEPTH, 0, RIM_Z, "kano_tray_blank"),
        g.cut(b, RIM_X, HALF + E, RIM_Y, DEPTH - RIM_Y, SEAT_Z, RIM_Z + E, "kano_recess"),
        g.cut(b, HALF - NOTCH, HALF + E, -E, RIM_Y + E, SEAT_Z, RIM_Z + E, "kano_finger_gap_front"),
        g.cut(b, HALF - NOTCH, HALF + E, DEPTH - RIM_Y - E, DEPTH + E, SEAT_Z, RIM_Z + E, "kano_finger_gap_rear"),
    ] + [
        g.cut(b, RIM_X + i * (CELL_X + RIB), RIM_X + i * (CELL_X + RIB) + CELL_X, RIM_Y + j * (CELL_Y + RIB), RIM_Y + j * (CELL_Y + RIB) + CELL_Y,
              -E, SEAT_Z + E, f"kano_cell_{i+1}{j+1}") for i in range(CELLS[0]) for j in range(CELLS[1])
    ] + [
        C("export", path=os.path.join(tdir, NAME + ".stl"), bodies=[b]),
        C("export", path=os.path.join(tdir, NAME + ".step"), bodies=[b]),
        C("solid.box", length=1.0, width=1.0, height=1.0, corner=[0, 0, 0], operation="cut", targets=["THIS_BODY_DOES_NOT_EXIST"],
          name="deliberate_failure_to_roll_the_kano_tray_back"),
    ]
    g.write("kano_tray_export", cmds)
    vol = HALF * DEPTH * RIM_Z - (HALF - RIM_X) * (DEPTH - 2 * RIM_Y) * (RIM_Z - SEAT_Z) - 2 * NOTCH * RIM_Y * (RIM_Z - SEAT_Z)
    vol -= CELLS[0] * CELLS[1] * CELL_X * CELL_Y * SEAT_Z
    json.dump(dict(geometry_rev=meta["geometry_rev"], dir=tdir, half_mm=(HALF, DEPTH, RIM_Z), seat_z=SEAT_Z, rim=(RIM_X, RIM_Y), volume_mm3=round(vol, 1)),
              open(os.path.join(HERE, "scripts", "kano_tray_manifest.json"), "w"), indent=1)
    print("scripts/kano_tray_export.json:", len(cmds), "steps | export folder", tdir, "| half", (HALF, DEPTH, RIM_Z), "| seat at", SEAT_Z, "| volume", round(vol, 1))


def collect():
    m = json.load(open(os.path.join(HERE, "scripts", "kano_tray_manifest.json"), encoding="utf-8"))
    dst = os.path.join(man.OUT, "print_options")
    os.makedirs(dst, exist_ok=True)
    tris = man.read_stl(os.path.join(m["dir"], NAME + ".stl"))          # prints as modelled: flat underside down
    lo = [min(t[i] for t in tris for i in range(a, 9, 3)) for a in range(3)]
    hi = [max(t[i] for t in tris for i in range(a, 9, 3)) for a in range(3)]
    size = [hi[i] - lo[i] for i in range(3)]
    assert all(abs(s - w) < 0.05 for s, w in zip(size, m["half_mm"])), ("exported half is not the size asked", size)
    one = [[v - lo[i % 3] for i, v in enumerate(t)] for t in tris]
    two = one + [[v + (size[1] + GAP if i % 3 == 1 else 0.0) for i, v in enumerate(t)] for t in one]   # the second half: the same part again
    man.write_stl(os.path.join(dst, NAME + ".stl"), two, f"MW02 {NAME} x2 rev {m['geometry_rev']}")
    step = os.path.join(m["dir"], NAME + ".step")
    if os.path.exists(step):
        open(os.path.join(man.OUT, "step", NAME + ".step"), "wb").write(open(step, "rb").read())
    print(f"{NAME}: 2 x {len(tris)} triangles, each half {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} mm | manufacturing/print_options/{NAME}.stl")


if __name__ == "__main__":
    {"jobs": jobs, "collect": collect}[sys.argv[1]]()
