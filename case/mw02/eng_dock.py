"""Keyboard dock (finding M05): two printed turn buttons and the pocket's locating ribs.

One turn button (picture-frame style) sits in a well in each cheek, inside the finger recess. Its arm reaches
3.5 mm over the keyboard's case border; turned 60 degrees toward the FRONT it is clear and the keyboard lifts out.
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
import eng_io as io
import generate as g
from registry import V

E, W = g.E, g.W
HUB_D, WELL_D = 12.0, 12.8
# Button axis, Y. The keyboard's case border is 31 high (owner), so the well's floor is at Z 34, and the parting line is sloped:
# ahead of ramp_y the cheek's top is lower than the parting plane and the lid's skirt wall rides over it. At the old
# position (Y 37) the hub would stand out of the cheek's sloping top and into that skirt wall. The button is therefore at the
# first Y where its WHOLE well is in full-height cheek: ramp_y + well radius + 0.1 = 49.5. That is inside the finger recess
# (Y 35 .. 70), 1.1 mm ahead of the strap-loop slot (Y 57 .. 93, left cheek), and its well floor is 3 mm ABOVE the DATA
# shutter's track ear, seat and groove (they end at Z 31), so on the left it now passes over them instead of ahead of them.
SY = V["ramp_y"] + WELL_D / 2 + 0.1
SOFF = 8.0                              # button axis, in from each side face (unchanged: 1.6 mm of wall outside the well)
SWING = -1                              # the arm opens toward the FRONT (-Y): away from the strap-loop slot, which the keyboard's loop rises through
ZK = g.ZKB                              # top of the keyboard's case border (owner, approximate) = floor of the button's well
Z_ARM = ZK + 0.6                        # arm underside: passes over the case border
HUB_Z0 = ZK + 0.1                       # drawn 0.1 above the well floor
HUB_H = 7.5                             # hub height (as before: it and the arm print flat, top down)
HUB_TOP = HUB_Z0 + HUB_H
WEB_T = 2.0                             # the hub's top web, the part trapped under the screw head
BOSS_D, BORE_D = 6.6, 7.0               # boss on the base, and the hub's bore over it
SPIGOT_D, WEB_HOLE_D = 4.4, 4.8         # thin top of the boss, through the web
SHOULDER_GAP = 0.3                      # boss shoulder to the underside of the web
PLAY = 0.2                              # spigot top above the hub's top: the screw clamps the spigot, the button stays free
Z_SHOULDER = HUB_TOP - WEB_T - SHOULDER_GAP
Z_SEAT = HUB_TOP + PLAY                 # top of the spigot = underside of the screw head
SCREW_L = 16.0                          # 2.5 in the spigot, 5.3 in the boss, the rest in the solid cheek below the well
BOSS_ROOT = g.FINGER[3] - 0.3           # the boss starts 0.3 under the finger recess floor (Z 22), see latch()
REACH = 3.5                             # how far the arm's tip reaches over the keyboard's case border
ARM_L = g.KX0 + V["kb_clr"] + REACH - SOFF     # hold-down arm, axis to tip (13.5; the keys' stand-in starts 0.5 beyond the tip)
ARM_HW = 1.7                            # half width of the arm
OPEN_DEG = 60.0
LATCH_SET = {}
HEAD_TOP = Z_SEAT + V["m3_btn_h"]       # top of the screw head: the highest point of the button

assert abs(Z_SEAT - HUB_TOP - 0.2) < 1e-9, "the boss stands 0.2 mm taller than the button"
assert HUB_Z0 - ZK < SHOULDER_GAP, "the button must land on the well floor before its web lands on the boss shoulder"
assert (V["m3_btn_d"] - WEB_HOLE_D) / 2 >= 0.4, "screw head must overlap the web"
assert V["m3_btn_d"] > SPIGOT_D and WEB_HOLE_D - SPIGOT_D > 0.39 and BORE_D - BOSS_D > 0.39
assert (BOSS_D - V["m3_pilot"]) / 2 >= 1.6, "plastic round the pilot hole in the boss"
assert (HUB_D - BORE_D) / 2 >= 2.0 and WELL_D > HUB_D
assert HEAD_TOP < g.ZC - 2.0, "screw head stays well under the closed lid"
assert max(HUB_TOP, HEAD_TOP) <= (g.ZC + 0.5) - 1.0 and HEAD_TOP < g.ZC, "hub and screw head: 1 mm or more under the lid's fascia plane"
assert BOSS_ROOT < Z_SEAT - SCREW_L - 1.0, "the boss must start below the pilot's end: it is the plastic round the pilot in the recess corner"
assert (BOSS_D - V["m3_pilot"]) / 2 >= V["boss_wall"] and BOSS_ROOT + 0.3 < ZK, "boss wall; the boss rises out of the recess floor"


def cheek_top(y):
    """Height of the base's top face over the cheeks at y (the parting line slopes up from the lip to ramp_y)."""
    if y >= V["ramp_y"]:
        return g.ZC
    return V["lip_h"] + max(y - g.KY0, 0.0) * (g.ZC - V["lip_h"]) / (V["ramp_y"] - g.KY0)


# the well: wholly in full-height cheek, its floor well below the cheek's top, 1.5 mm or more of wall outside it
assert cheek_top(SY - WELL_D / 2) == g.ZC and cheek_top(SY) - ZK >= 3.0, "the well must lie where the cheek is full height"
assert SOFF - WELL_D / 2 >= 1.5, "wall between the well and the side face"
# finger recess (both cheeks): the arm, at rest and through its swing, stays between the recess's front and rear edges
_fw, _fy0, _fy1, _fz = g.FINGER
_y_swept = sorted((SY - SWING * ARM_HW, SY + SWING * (ARM_L * math.sin(math.radians(OPEN_DEG)) + ARM_HW * math.cos(math.radians(OPEN_DEG)))))
assert _fy0 + 0.3 <= _y_swept[0] and _y_swept[1] <= _fy1 - 0.3, ("the arm's swing leaves the finger recess", _y_swept)
assert _fz < ZK, "the arm swings above the finger recess's floor"
# inboard of the recess's outer edge the arm is in the recess; outboard of it, it must still be inside the well's circle
assert (g.KX0 - _fw - SOFF + ARM_HW * math.sin(math.radians(OPEN_DEG))) / math.cos(math.radians(OPEN_DEG)) < WELL_D / 2, "arm root leaves the well"
# strap-loop slot (left cheek): the well stops short of it, and the open arm is on the other side of the axis
assert SY + WELL_D / 2 <= g.LOOP_SLOT[1] - 1.0 and SWING < 0, "the button must stay ahead of the strap-loop slot and open away from it"
# DATA shutter (left cheek): the well's floor is above the track plate, its ear and seat (top at Z 31) and the groove (Z 28);
# the pilot passes 2 mm or more inboard of the groove and ends above the ear's insert
assert ZK >= io.SIDE_Z1 + 0.2 + 2.0, "well floor to the DATA track seat below it"
assert SOFF - V["m3_pilot"] / 2 - g.S_GROOVE1 >= 2.0, "pilot to the DATA shutter groove"
assert Z_SEAT - SCREW_L - 1.0 >= io.SCREW_Z + ec.INS_HOLE / 2 + 2.0, "pilot to the DATA track ear's insert"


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
        c.append(g.add(top, x0, x1, SY - ARM_HW, SY + ARM_HW, Z_ARM, HUB_TOP, top + "_arm"))        # up to the hub's top: prints flat, top down
        c.append(g.cyl(top, [sx, SY, HUB_Z0 - E], BORE_D, HUB_TOP - WEB_T - HUB_Z0 + E, "Z", top + "_bore", "cut"))
        c.append(g.cyl(top, [sx, SY, HUB_TOP - WEB_T - E], WEB_HOLE_D, WEB_T + 2 * E, "Z", top + "_web_hole", "cut"))
        return c
    ec.NEW[top] = make_top
    ec.COL[top] = g.ORANGE
    # cheek: a well for the hub, and room for the arm's root to swing. Both are PRE cuts (before any join), so that the
    # boss joined next stands in them.
    ec.pre("base", ec.cyl("base", [sx, SY, ZK], "+Z", WELL_D, g.ZC - ZK + E, f"kb_latch_well_{nm}"))
    x0, x1 = sorted((sx - s * ARM_HW, sx + s * 2.2))
    y0, y1 = sorted((SY, SY + SWING * 7.5))
    # open to the top like the well (it used to be roofed at the hub's height: an overhang, and partly under the sloping top).
    # The arm does not need it to reach OPEN_DEG (asserted above: it stays inside the well and the recess); it is over-travel room.
    ec.pre("base", ec.box("base", x0, x1, y0, y1, ZK, g.ZC + E, f"kb_latch_swing_{nm}"))
    # The boss. The cheek is solid under the well except on the keyboard side, where the finger recess (8 mm wide from the
    # pocket wall, Y 35 to 70, floor at Z 22) now cuts 0.35 mm INTO the pilot hole's line (cheeks are 17 mm since the keyboard
    # was measured, and SOFF is still 8). The boss is therefore joined from 0.3 mm below the recess floor, not from the well
    # floor: it fills that corner of the recess (inside the hub's own footprint) and puts 1.95 mm of plastic round the pilot
    # all the way up; the pilot ends above the boss's root (asserted).
    ec.join("base", ec.cyl("base", [sx, SY, BOSS_ROOT], "+Z", BOSS_D, Z_SHOULDER - BOSS_ROOT, f"kb_latch_boss_{nm}", "join"))
    ec.join("base", ec.cyl("base", [sx, SY, Z_SHOULDER - 0.3], "+Z", SPIGOT_D, Z_SEAT - Z_SHOULDER + 0.3, f"kb_latch_spigot_{nm}", "join"))
    fid = f"kbbtn_{nm}"
    ec.joint_p(fid, [sx, SY, Z_SEAT], "-Z", [], "base", 0.0, SCREW_L, head="btn", step="keyboard",
               note="keyboard turn button: tighten fully onto the boss; the button stays free to turn")
    LATCH_SET[nm] = dict(bodies=[top, "HW_scr_" + fid], origin=[sx, SY, 0.0], sign=s * SWING)      # rotation about +Z that opens it


RIB_GAP = 0.3     # printed locating ribs stop this far short of the keyboard's nominal case (kb_clr is 1 mm)


def pads():
    """Printed ribs on the pocket walls take up most of the 1 mm clearance. They face the keyboard's case, not its keys."""
    t = V["kb_clr"] - RIB_GAP
    # left wall: the strap-loop slot takes Y 57 .. 93, so the rear rib sits behind it, at the keyboard's rear corner
    ly0, ly1 = g.LOOP_SLOT[2] + 1.5, g.KY1 - 0.5
    assert ly1 - ly0 >= 6.0 and ly0 >= g.LOOP_SLOT[2] + 1.0, "left rear locating rib"
    spots = [(g.KX0 - E, g.KX0 + t, 14, 26), (g.KX0 - E, g.KX0 + t, ly0, ly1), (g.KX1 - t, g.KX1 + E, 14, 26), (g.KX1 - t, g.KX1 + E, 78, 90)]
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
