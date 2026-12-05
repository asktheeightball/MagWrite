"""Feet. The sliding rear stabilizer is gone (owner, 2026-12-02: simple, a kit a teen could put together).

Four fixed printed feet, one M3 x 10 countersunk screw each, cutting its own thread in the base. The two rear feet stand
under the rear wall, where the stowed bar used to be the rear foot, so the machine stands exactly as it did with the
bar pushed in: with the lid fully open it tips back under a light push at the top of the lid (analysis.py has the figure).
The module keeps its old name because half the scripts import it.
"""
import eng_common as ec
import generate as g
from registry import V

W, D, E = g.W, g.D, g.E
FH = V["foot_h"]
FOOT_D = 14.0
UNDER_HEAD = 4.0                                  # foot left under the screw head; the rest of the foot is counterbore
SINK = FH - UNDER_HEAD
FOOT_X, FOOT_Y = 9.0, g.YF + 12.0                 # front feet: in from each side face, behind the front face (analysis.py reads these)
REAR_X, REAR_Y = 12.0, D - FOOT_D / 2             # rear feet: flush with the rear face
REAR_SCREW_Y = D - 4.4                            # their screws go up into the rear wall, on the line of base_rail's screws
FEET = {"l": (FOOT_X, FOOT_Y, FOOT_Y), "r": (W - FOOT_X, FOOT_Y, FOOT_Y),
        "rl": (REAR_X, REAR_Y, REAR_SCREW_Y), "rr": (W - REAR_X, REAR_Y, REAR_SCREW_Y)}
assert FOOT_X + V["m3_pilot"] / 2 + V["boss_wall"] <= g.KX0 and FOOT_Y - FOOT_D / 2 >= g.YF + 4.0, "front foot screws in the solid cheeks; feet behind the front toe chamfer"
assert REAR_SCREW_Y - V["m3_pilot"] / 2 - V["boss_wall"] >= g.BKY1 - 0.06, "rear foot screws in the solid rear wall"
assert abs(REAR_SCREW_Y - REAR_Y) + 3.3 <= FOOT_D / 2 - 1.0, "rear foot: rim left round the screw's counterbore"


def foot(nm):
    x, y, sy = FEET[nm]
    b = f"foot_{nm}"

    def make():
        c = ec.cyl(b, [x, y, -FH], "+Z", FOOT_D, FH, b + "_blank", None)
        c.append(g.cyl(b, [x, sy, -FH - E], 6.6, SINK + E, "Z", b + "_counterbore", "cut"))
        return c
    ec.NEW[b] = make
    ec.COL[b] = ec.SOFT
    ec.joint_p(f"foot_{nm}", [x, sy, -FH + SINK], "+Z", [b], "base", UNDER_HEAD, 10.0, step="feet",
               note="printed foot (TPU if the owner has it); the screw head sits at the bottom of the foot's counterbore")


def build():
    ec.DROP.update({"foot_l", "foot_r"})
    for nm in FEET:
        foot(nm)
