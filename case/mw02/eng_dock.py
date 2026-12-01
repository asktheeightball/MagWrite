"""Keyboard dock (finding M05) and the stability interlock (finding B02).

Two turn latches, one in each finger recess, hold the keyboard down by its case border. Each latch's shaft
goes down through the cheek to a blocker arm in the foot gap, just ahead of the stowed rail:
  * bar stowed  -> the rail's front end stops the blocker after about 21 deg; the latch needs 43 deg to let go.
  * latch open (60 deg) -> the blocker stands where the rail would be, so the bar cannot be pushed home.
So the keyboard can only come out with the rear bar deployed.
"""
import math

import eng_common as ec
import eng_stab as stab
import generate as g
from registry import V

E, W = g.E, g.W
SY = 37.0                               # latch axis, Y (ahead of the DATA shutter's parking groove and its track ear)
SOFF = 8.0                              # latch axis, in from each side face
ZK = g.FLOOR + V["kb_case_h"]           # top of the keyboard's case border (ESTIMATE)
Z_ARM = ZK + 0.6
HUB_TOP = 30.6
BLK_Z0, BLK_Z1 = -4.5, -0.4          # blocker hub, in the foot gap
SHAFT_Z0 = -1.4
ARM_L = 14.5                            # hold-down arm, axis to tip: 3.5 mm over the case border
BLOCK_L = 13.0
OPEN_DEG = 60.0
LATCH_SET = {}


def latch(nm):
    sx = SOFF if nm == "l" else W - SOFF
    s = 1 if nm == "l" else -1                       # +1: the keyboard is toward +X
    top, blk = f"kb_latch_{nm}", f"kb_block_{nm}"

    def make_top():
        c = ec.cyl(top, [sx, SY, ZK + 0.3], "+Z", 12.0, HUB_TOP - ZK - 0.3, top + "_hub", None)
        x0, x1 = sorted((sx, sx + s * ARM_L))
        c.append(g.add(top, x0, x1, SY - 1.7, SY + 1.7, Z_ARM, HUB_TOP, top + "_arm"))        # up to the hub's top: prints flat, top down
        c.append(g.cyl(top, [sx, SY, SHAFT_Z0], 7.0, ZK + 0.3 - SHAFT_Z0 + E, "Z", top + "_shaft", "join"))
        c.append(g.cyl(top, [sx, SY, SHAFT_Z0 - E], V["m3_clear"], HUB_TOP - SHAFT_Z0 + 2 * E, "Z", top + "_bolt_hole", "cut"))
        return c

    def make_blk():
        c = ec.cyl(blk, [sx, SY, BLK_Z0], "+Z", 11.0, BLK_Z1 - BLK_Z0, blk + "_hub", None)
        x0, x1 = sorted((sx, sx + s * BLOCK_L))
        c.append(g.add(blk, x0, x1, SY - 1.5, SY + 1.5, -3.4, BLK_Z1, blk + "_arm"))
        c.append(g.cyl(blk, [sx, SY, SHAFT_Z0 - 0.1], 7.2, BLK_Z1 - SHAFT_Z0 + 0.1 + E, "Z", blk + "_shaft_socket", "cut"))
        c.append(g.cyl(blk, [sx, SY, BLK_Z0 - E], V["m3_clear"], 4.0, "Z", blk + "_bolt_hole", "cut"))
        c.append(g.cut(blk, sx - 2.95, sx + 2.95, SY - 3.4, SY + 3.4, BLK_Z0 - E, BLK_Z0 + 2.5, blk + "_nut_pocket"))
        return c
    ec.NEW[top], ec.NEW[blk] = make_top, make_blk
    ec.COL[top], ec.COL[blk] = g.ORANGE, g.CHAR
    # cheek: shaft bore, a well for the hub, and room for the arm's root to swing
    ec.cut("base", ec.cyl("base", [sx, SY, -E], "+Z", 7.4, ZK + 0.3 + E, f"kb_latch_bore_{nm}"))
    ec.cut("base", ec.cyl("base", [sx, SY, ZK], "+Z", 12.8, g.ZC - ZK + E, f"kb_latch_well_{nm}"))
    x0, x1 = sorted((sx - s * 1.7, sx + s * 2.2))
    ec.cut("base", ec.box("base", x0, x1, SY, SY + 7.5, ZK, HUB_TOP + 0.4, f"kb_latch_swing_{nm}"))
    # axial bolt: M3 x 35 from the top through the shaft, hex nut in a pocket under the blocker hub (in the foot gap)
    scr = ec.screw(f"kblatch_{nm}", [sx, SY, HUB_TOP], "-Z", "M3", 35.0, "btn")
    nut = f"HW_nut_kblatch_{nm}"
    nz = BLK_Z0 + 0.05
    ec.PROX[nut] = lambda: (ec.box(nut, sx - 2.75, sx + 2.75, SY - 3.175, SY + 3.175, nz, nz + V["nut_m3_h"], nut + "_blank", None)
                            + [g.cyl(nut, [sx, SY, nz - E], 3.0, V["nut_m3_h"] + 2 * E, "Z", nut + "_bore", "cut")])
    ec.COL[nut] = ec.STEEL
    ec.FAST.append(dict(id=f"kblatch_{nm}", type="N", size="M3", length=35.0, head="btn", insert="DIN 934 M3 hex nut in the blocker", pos=[sx, SY, HUB_TOP],
                        axis="-Z", through=[top, blk], into=nut, engage=V["nut_m3_h"], step="keyboard",
                        note="clamps latch top, shaft and blocker together; tightened until the latch turns stiffly"))
    LATCH_SET[nm] = dict(bodies=[top, blk, scr, nut], origin=[sx, SY, 0.0], sign=s)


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
    for nm in ("l", "r"):
        latch(nm)
    pads()


def interlock_numbers():
    """Angles that make the interlock work, from the geometry above (degrees)."""
    edge = g.KX0 + V["kb_clr"]                                     # keyboard case edge
    release = math.degrees(math.acos((edge - SOFF) / ARM_L))       # arm tip leaves the case border
    rail_x = V["rail_cx"] - V["rail_w"] / 2                        # rail's outer edge
    tip = math.hypot(BLOCK_L, 1.5)
    blocked = math.degrees(math.asin((stab.RAIL_Y0 - SY) / tip)) - math.degrees(math.atan2(1.5, BLOCK_L))
    open_tip = (SOFF + BLOCK_L * math.cos(math.radians(OPEN_DEG)), SY + BLOCK_L * math.sin(math.radians(OPEN_DEG)))
    return dict(release_deg=round(release, 1), blocked_at_deg=round(blocked, 1), open_deg=OPEN_DEG,
                open_tip_in_rail_lane=bool(open_tip[0] > rail_x and open_tip[1] > stab.RAIL_Y0), open_tip=[round(v, 1) for v in open_tip])
