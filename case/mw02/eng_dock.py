"""Keyboard dock (finding M05): two printed turn buttons and the pocket's locating ribs.

One turn button (picture-frame style) sits in a well in each cheek, beside the finger recess. Its arm reaches
3.5 mm over the keyboard's case border; turned 60 degrees it is clear and the keyboard lifts out.
Each button turns on a boss that is part of the base and is held by one M3 x 16 button-head screw:

    well floor (ZK) -> boss, 6.6 dia, up inside the hub's 7.0 bore to 0.3 under the hub's top web
                    -> spigot, 4.4 dia, up through the web's 4.8 hole, ending PLAY (0.2) above the hub's top
                    -> screw head (5.7 dia) tightened down onto the spigot; it overlaps the web all round

So the screw is tight on the base, not on the button: the button keeps 0.1 mm under it and 0.2 mm over it and
turns freely, and cannot lift off. (If a spigot ever crushes, the web lands on the boss shoulder 0.3 lower and the
button becomes an ordinary friction turn button: tighten the screw until it turns stiffly.)
There is no interlock with the rear bar any more, and nothing from this module is in the foot gap.
"""
import math

import eng_common as ec
import generate as g
from registry import V

E, W = g.E, g.W
SY = 37.0                               # button axis, Y (ahead of the DATA shutter's parking groove and its track ear)
SOFF = 8.0                              # button axis, in from each side face
ZK = g.FLOOR + V["kb_case_h"]           # top of the keyboard's case border (ESTIMATE) = floor of the button's well
Z_ARM = ZK + 0.6                        # arm underside: passes over the case border
HUB_Z0 = ZK + 0.1                       # drawn 0.1 above the well floor
HUB_TOP = 30.6
HUB_D, WELL_D = 12.0, 12.8
WEB_T = 2.0                             # the hub's top web, the part trapped under the screw head
BOSS_D, BORE_D = 6.6, 7.0               # boss on the base, and the hub's bore over it
SPIGOT_D, WEB_HOLE_D = 4.4, 4.8         # thin top of the boss, through the web
SHOULDER_GAP = 0.3                      # boss shoulder to the underside of the web
PLAY = 0.2                              # spigot top above the hub's top: the screw clamps the spigot, the button stays free
Z_SHOULDER = HUB_TOP - WEB_T - SHOULDER_GAP
Z_SEAT = HUB_TOP + PLAY                 # top of the spigot = underside of the screw head
SCREW_L = 16.0                          # 2.5 in the spigot, 5.3 in the boss, the rest in the solid cheek below the well
BOSS_ROOT = 22.0 - 0.3                  # the boss starts 0.3 under the finger recess floor (Z 22), see latch()
ARM_L = 14.5                            # hold-down arm, axis to tip: 3.5 mm over the case border
OPEN_DEG = 60.0
LATCH_SET = {}

assert abs(Z_SEAT - HUB_TOP - 0.2) < 1e-9, "the boss stands 0.2 mm taller than the button"
assert HUB_Z0 - ZK < SHOULDER_GAP, "the button must land on the well floor before its web lands on the boss shoulder"
assert (V["m3_btn_d"] - WEB_HOLE_D) / 2 >= 0.4, "screw head must overlap the web"
assert V["m3_btn_d"] > SPIGOT_D and WEB_HOLE_D - SPIGOT_D > 0.39 and BORE_D - BOSS_D > 0.39
assert (BOSS_D - V["m3_pilot"]) / 2 >= 1.6, "plastic round the pilot hole in the boss"
assert (HUB_D - BORE_D) / 2 >= 2.0 and WELL_D > HUB_D
assert Z_SEAT + V["m3_btn_h"] < g.ZC - 2.0, "screw head stays well under the closed lid"


def release_deg():
    """Angle at which the arm's tip leaves the keyboard's case border (degrees)."""
    return math.degrees(math.acos((g.KX0 + V["kb_clr"] - SOFF) / ARM_L))


def latch(nm):
    sx = SOFF if nm == "l" else W - SOFF
    s = 1 if nm == "l" else -1                       # +1: the keyboard is toward +X
    top = f"kb_latch_{nm}"

    def make_top():
        c = ec.cyl(top, [sx, SY, HUB_Z0], "+Z", HUB_D, HUB_TOP - HUB_Z0, top + "_hub", None)
        x0, x1 = sorted((sx, sx + s * ARM_L))
        c.append(g.add(top, x0, x1, SY - 1.7, SY + 1.7, Z_ARM, HUB_TOP, top + "_arm"))        # up to the hub's top: prints flat, top down
        c.append(g.cyl(top, [sx, SY, HUB_Z0 - E], BORE_D, HUB_TOP - WEB_T - HUB_Z0 + E, "Z", top + "_bore", "cut"))
        c.append(g.cyl(top, [sx, SY, HUB_TOP - WEB_T - E], WEB_HOLE_D, WEB_T + 2 * E, "Z", top + "_web_hole", "cut"))
        return c
    ec.NEW[top] = make_top
    ec.COL[top] = g.ORANGE
    # cheek: a well for the hub, and room for the arm's root to swing. Both are PRE cuts (before any join), so that the
    # boss joined next stands in them.
    ec.pre("base", ec.cyl("base", [sx, SY, ZK], "+Z", WELL_D, g.ZC - ZK + E, f"kb_latch_well_{nm}"))
    x0, x1 = sorted((sx - s * 1.7, sx + s * 2.2))
    ec.pre("base", ec.box("base", x0, x1, SY, SY + 7.5, ZK, HUB_TOP + 0.4, f"kb_latch_swing_{nm}"))
    # The boss. The cheek is solid under the well except on the keyboard side, where the finger recess (8 mm wide from the
    # pocket wall, Y 35 to 70, floor at Z 22) comes within 0.65 mm of the pilot hole. The boss is therefore joined from
    # 0.3 mm below the recess floor, not from the well floor: it fills that corner of the recess (inside the hub's own
    # footprint) and puts 1.95 mm of plastic round the pilot all the way up. SY and SOFF stay where they were.
    ec.join("base", ec.cyl("base", [sx, SY, BOSS_ROOT], "+Z", BOSS_D, Z_SHOULDER - BOSS_ROOT, f"kb_latch_boss_{nm}", "join"))
    ec.join("base", ec.cyl("base", [sx, SY, Z_SHOULDER - 0.3], "+Z", SPIGOT_D, Z_SEAT - Z_SHOULDER + 0.3, f"kb_latch_spigot_{nm}", "join"))
    fid = f"kbbtn_{nm}"
    ec.joint_p(fid, [sx, SY, Z_SEAT], "-Z", [], "base", 0.0, SCREW_L, head="btn", step="keyboard",
               note="keyboard turn button: tighten fully onto the boss; the button stays free to turn")
    LATCH_SET[nm] = dict(bodies=[top, "HW_scr_" + fid], origin=[sx, SY, 0.0], sign=s)


RIB_GAP = 0.3     # printed locating ribs stop this far short of the keyboard's nominal case (kb_clr is 1 mm)


def pads():
    """Printed ribs on the pocket walls take up most of the 1 mm clearance. They face the keyboard's case, not its keys."""
    t = V["kb_clr"] - RIB_GAP
    spots = [(g.KX0 - E, g.KX0 + t, 14, 26), (g.KX0 - E, g.KX0 + t, 78, 90), (g.KX1 - t, g.KX1 + E, 14, 26), (g.KX1 - t, g.KX1 + E, 78, 90)]
    for i, (x0, x1, y0, y1) in enumerate(spots):
        ec.join("base", ec.box("base", x0, x1, y0, y1, 8.0, 18.0, f"kb_rib_side{i+1}", "join"))
    for i, x in enumerate((60.0, 236.0)):
        ec.join("base", ec.box("base", x - 6, x + 6, g.KY0 - E, g.KY0 + t, 8.0, 14.0, f"kb_rib_front{i+1}", "join"))
        ec.join("base", ec.box("base", x - 6, x + 6, g.KY1 - t, g.KY1 + E, 8.0, 18.0, f"kb_rib_rear{i+1}", "join"))


def build():
    assert OPEN_DEG >= release_deg() + 10.0, "open position must clear the keyboard's border with margin"
    # the pilot (SCREW_L + 1 deep) ends in solid cheek, above the floor and anything let into it
    assert Z_SEAT - SCREW_L - 1.0 > g.STRIPE_Z + 2.0
    for nm in ("l", "r"):
        latch(nm)
    pads()
