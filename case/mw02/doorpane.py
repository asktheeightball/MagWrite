#!/usr/bin/env python3
"""Optional audio door with a laser-cut acrylic window (owner, 2026-12-01: acrylic is allowed if a Glowforge cuts it).

  python doorpane.py jobs      writes scripts/door_acrylic_export.json (a batch for the SolidCraft MCP server)
  python doorpane.py collect   print-oriented STL in manufacturing/print_acrylic/, cut files in manufacturing/laser/

The printed one-piece door is untouched. The batch turns audio_door into a frame on the built model, exports it and
ends in a deliberately failing step, so the server rolls it back. Hinge barrels, pin bore and latch edge are the same
features as on the printed door, so nothing else in the machine changes.

Frame: the 6 mm rim stays 4 mm thick. The middle is open; a ledge LEDGE wide and LIP thick is left at the OUTER face.
The pane drops in from the inside onto that ledge and is glued. With the lid shut the player bears on the pane and
pushes it onto the ledge, not out of the door.

The four printed pads of the one-piece door are gone with its window: stick four 1 mm felt or silicone dots on the
inside of the pane at the PADS positions if the player rattles.
"""
import json
import os
import sys

import eng_door as d
import generate as g
import manufacture as man

HERE = os.path.dirname(os.path.abspath(__file__))
C, E = g.C, g.E
PANE_T = 3.2          # pocket depth: Glowforge "medium" acrylic, sold as 1/8 inch or 3 mm (2.7 to 3.2 as measured)
LIP = round(d.ZK - d.ZF - PANE_T, 3)   # ledge thickness left at the outer face: 0.8
LEDGE = 2.0           # ledge width all round
FIT = 0.2             # pane smaller than its pocket by this much on every side
PX0, PX1, PY0, PY1 = d.X0 + d.RAIL, d.X1 - d.RAIL, d.Y0 + d.RAIL, d.Y1 - d.RAIL      # the pocket
PANE = (round(PX1 - PX0 - 2 * FIT, 2), round(PY1 - PY0 - 2 * FIT, 2))
NAME = "audio_door_acrylic"


def jobs():
    meta = json.load(open(os.path.join(HERE, "scripts", "meta.json"), encoding="utf-8"))
    tdir = os.path.join(man.TEMP, "door_" + meta["geometry_rev"])
    os.makedirs(tdir, exist_ok=True)                 # the server exports only into a folder that exists
    b = "audio_door"
    cmds = [
        # the pocket, deepened to take the pane; it also takes the printed pads off (they stand 1 mm proud of the door)
        g.cut(b, PX0, PX1, PY0, PY1, d.ZF + LIP, d.ZK + 1.0 + E, "acrylic_pane_pocket"),
        # the opening, through the ledge
        g.cut(b, PX0 + LEDGE, PX1 - LEDGE, PY0 + LEDGE, PY1 - LEDGE, d.ZF - E, d.ZF + LIP + E, "acrylic_opening"),
        C("export", path=os.path.join(tdir, NAME + ".stl"), bodies=[b]),
        C("export", path=os.path.join(tdir, NAME + ".step"), bodies=[b]),
        C("solid.box", length=1.0, width=1.0, height=1.0, corner=[0, 0, 0], operation="cut", targets=["THIS_BODY_DOES_NOT_EXIST"],
          name="deliberate_failure_to_roll_the_acrylic_door_back"),
    ]
    g.write("door_acrylic_export", cmds)
    json.dump(dict(geometry_rev=meta["geometry_rev"], dir=tdir, pane_mm=PANE, pane_thickness_mm=PANE_T, ledge_mm=LEDGE, lip_mm=LIP,
                   opening_mm=(PX1 - PX0 - 2 * LEDGE, PY1 - PY0 - 2 * LEDGE)),
              open(os.path.join(HERE, "scripts", "door_acrylic_manifest.json"), "w"), indent=1)
    print("scripts/door_acrylic_export.json:", len(cmds), "steps | export folder", tdir, "| pane", PANE, "x", PANE_T, "| ledge", LEDGE, "wide,", LIP, "thick")


def cut_files(dst):
    """The pane, full size in mm: a plain rectangle. SVG for the Glowforge app, DXF for anything else."""
    w, h = PANE
    m = 5.0
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w + 2 * m}mm" height="{h + 2 * m}mm" viewBox="0 0 {w + 2 * m} {h + 2 * m}">\n'
           f'  <!-- MW-02 audio door pane: {w} x {h} mm, cut from {PANE_T} mm (1/8 inch) acrylic. Cut on the line: the laser\'s\n'
           f'       kerf makes the pane about 0.1 to 0.2 mm smaller, which only adds to the {FIT} mm fit allowance. -->\n'
           f'  <rect x="{m}" y="{m}" width="{w}" height="{h}" fill="none" stroke="#ff0000" stroke-width="0.1"/>\n</svg>\n')
    open(os.path.join(dst, "door_pane.svg"), "w", encoding="utf-8", newline="\n").write(svg)
    pts = [(0, 0), (w, 0), (w, h), (0, h)]
    dxf = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        dxf += ["0", "LINE", "8", "CUT", "10", str(x0), "20", str(y0), "30", "0", "11", str(x1), "21", str(y1), "31", "0"]
    dxf += ["0", "ENDSEC", "0", "EOF"]
    open(os.path.join(dst, "door_pane.dxf"), "w", encoding="utf-8", newline="\n").write("\n".join(dxf) + "\n")


def collect():
    m = json.load(open(os.path.join(HERE, "scripts", "door_acrylic_manifest.json"), encoding="utf-8"))
    dst = os.path.join(man.OUT, "print_acrylic")
    os.makedirs(dst, exist_ok=True)
    tris = man.read_stl(os.path.join(m["dir"], NAME + ".stl"))        # the door prints as modelled: outer face down
    lo = [min(t[i] for t in tris for i in range(a, 9, 3)) for a in range(3)]
    hi = [max(t[i] for t in tris for i in range(a, 9, 3)) for a in range(3)]
    man.write_stl(os.path.join(dst, NAME + ".stl"), [[v - lo[i % 3] for i, v in enumerate(t)] for t in tris], f"MW02 {NAME} rev {m['geometry_rev']}")
    step = os.path.join(m["dir"], NAME + ".step")
    if os.path.exists(step):
        open(os.path.join(man.OUT, "step", NAME + ".step"), "wb").write(open(step, "rb").read())
    laser = os.path.join(man.OUT, "laser")
    os.makedirs(laser, exist_ok=True)
    cut_files(laser)
    print(f"{NAME}: {len(tris)} triangles, {hi[0] - lo[0]:.1f} x {hi[1] - lo[1]:.1f} x {hi[2] - lo[2]:.1f} mm | pane {PANE[0]} x {PANE[1]} mm | manufacturing/laser/door_pane.svg, .dxf")


if __name__ == "__main__":
    {"jobs": jobs, "collect": collect}[sys.argv[1]]()
