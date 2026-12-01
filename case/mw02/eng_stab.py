"""Rear stabilizer (finding B06) and the feet. Everything is printed; the only bought parts are M3 screws and nuts.

Each rail is a printed T: a 12.7 wide web that hangs in the foot gap, and a flange that runs in a slot cut 2 mm
into the base floor. ONE printed guide per rail, screwed under the base, holds the flange up: a U whose two legs
(the gibs) lie either side of the web and are joined by a cross tie ahead of the stowed rail's front end. The tie
fixes the gap between the legs, and that gap is the sliding fit, so it no longer depends on how two loose strips
were screwed on. The inner leg carries the deployed stop (a step the rail's lug meets) and the sprung detent finger.
The rail's depth (6.2 mm) is what makes a printed rail stiff enough: the 3.6 mm printed rail of the Option 3
baseline was not (the WP-001 baseline, decision E06). Everything that moves is listed in RAIL_SET (bar, accent bar, rails and
the bar's screws; the guides are fixed to the base); it travels V["rail_travel"] straight back.
"""
import eng_common as ec
import generate as g
from registry import V

W, D, E = g.W, g.D, g.E
FH = V["foot_h"]
RW, FW, FT = V["rail_w"], V["rail_flange_w"], V["rail_flange_t"]
Z_RB = -(FH - V["rail_desk_clr"])                 # rail underside
Z_FB = V["rail_z_clr"]                            # flange underside (the guide's top is the base underside, Z 0)
Z_FT = Z_FB + FT                                  # flange top
Z_ROOF = Z_FT + V["rail_z_clr"]                   # slot roof
assert abs(Z_ROOF - (g.FLOOR - V["rail_roof"])) < 1e-6, "slot roof = floor less the skin left above it"
assert abs(Z_ROOF - (g.BAR_Z1 + 0.2)) < 1e-6, "the rail slot runs straight into the bar's seat"
GIB_Z0 = -FH + 0.4
HW_ = RW / 2 + V["rail_side_clr"]                 # leg face, from the rail centreline
GIB_W = 9.0                                       # width of each leg of the guide
TY0, TY1 = V["tray_y0"], g.BAR_Y0 - 0.5
RAIL_Y1 = D - 2.0                                 # stowed: rear end of the rail, inside the bar
RAIL_Y0 = RAIL_Y1 - V["rail_len"]
LUG = 6.0                                         # stop lug on the rail's inner side, at its front end
LUG_W = (FW - RW) / 2                             # the lug stands this far out of the web (as far as the flange)
LUG_CLR = 0.3                                     # inner leg to the lug's sweep, ahead of the stop
GIB_IN_Y0 = RAIL_Y0 + LUG + V["rail_travel"] + 0.3   # the step in the inner leg is the deployed stop
TIE_GAP, TIE_W = 1.0, 6.0                         # cross tie: this far ahead of the stowed rail's front end, and its width (Y)
TIE_Y1 = RAIL_Y0 - TIE_GAP
TIE_Y0 = TIE_Y1 - TIE_W
assert GIB_W - (LUG_W + LUG_CLR - V["rail_side_clr"]) >= 3.0, "inner leg, where it stands back from the lug"
DETENT_Y = 140.0
FINGER_T = 2.0                                    # detent finger in the inner leg
BUMP = 0.7                                        # its bump stands this far proud (0.4 into the rail's notch)
STEEP_DEG = 60.0                                  # the bump's rear flank, from the direction of travel (70 would self-lock at a friction of 0.36)
STEEP = 0.577                                     # its run per rise: tan(90 - STEEP_DEG)
BAR_TOP, BOSS_TOP = g.BAR_Z1, 4.8
RAIL_SET = ["rear_bar", "accent_bar", "rail_l", "rail_r"]


def cx(nm):
    return V["rail_cx"] if nm == "l" else W - V["rail_cx"]


def guide(nm):
    """One U-shaped guide per rail: outer leg, inner leg, and the cross tie that joins their front ends.

    Seen from above (left rail; the right one is its mirror image):
        outer leg  X c0-15.65 .. c0-6.65      TIE_Y0 .. TY1
        inner leg  X c0+9.15  .. c0+15.65     TIE_Y0 .. GIB_IN_Y0   (stands back LUG_W + LUG_CLR: the lug passes)
                   X c0+6.65  .. c0+15.65     GIB_IN_Y0 .. TY1      (its front step is the deployed stop)
        tie        both legs' full width      TIE_Y0 .. TIE_Y1      (1 mm ahead of the stowed rail)
    All of it lies in the foot gap, Z GIB_Z0 .. 0, flat against the base's underside. Above the tie is the keyboard
    pocket's floor (3 mm, X KX0 .. KX1 = 17 .. 279) and, outboard of it, the solid cheek beside the pocket; nothing hangs below
    the base there. It is one box with the rail's channel and the lug's lane cut out of it."""
    c0 = cx(nm)
    s = 1 if nm == "l" else -1                    # +1: the machine's centre is toward +X
    b = f"rail_guide_{nm}"
    xa, xb = sorted((c0 - s * (HW_ + GIB_W), c0 + s * (HW_ + GIB_W)))
    xf = c0 + s * HW_                             # inner leg's rail-facing face
    xl = c0 + s * (RW / 2 + LUG_W + LUG_CLR)      # the same face ahead of the stop, clear of the lug

    def make():
        c = ec.box(b, xa, xb, TIE_Y0, TY1, GIB_Z0, 0.0, b + "_blank", None)
        c.append(g.cut(b, c0 - HW_, c0 + HW_, TIE_Y1, TY1 + E, GIB_Z0 - E, E, b + "_channel"))
        x0, x1 = sorted((xf - s * E, xl))
        c.append(g.cut(b, x0, x1, TIE_Y1, GIB_IN_Y0, GIB_Z0 - E, E, b + "_lug_lane"))
        # detent: a finger left standing on the rail-facing side, free at its front end, with a bump toward the rail
        x0, x1 = sorted((xf + s * FINGER_T, xf + s * (FINGER_T + 0.9)))
        c.append(g.cut(b, x0, x1, DETENT_Y - 3.0, DETENT_Y + 14.0, GIB_Z0 - E, E, b + "_finger_slot"))
        x0, x1 = sorted((xf - s * E, xf + s * (FINGER_T + 0.9)))
        c.append(g.cut(b, x0, x1, DETENT_Y - 3.6, DETENT_Y - 3.0 + E, GIB_Z0 - E, E, b + "_finger_end"))
        # bump profile, seen from above. Front flank 45 deg: the rail's notch rides up it when the bar is pulled OUT.
        # Rear flank 60 deg: the deployed notch has to climb that one for the bar to be pushed back IN (about twice the force).
        tip = xf - s * BUMP
        ya, yb = DETENT_Y - 1.2 - BUMP, DETENT_Y + 1.2 + BUMP * STEEP
        prof = [(xf + s * 0.3, ya), (xf, ya), (tip, DETENT_Y - 1.2), (tip, DETENT_Y + 1.2), (xf, yb), (xf + s * 0.3, yb)]      # 0.3 of root inside the finger
        c += g.xy_prism(b, prof, -4.0, 3.4, b + "_detent_bump", "join")
        return c
    ec.NEW[b] = make
    ec.COL[b] = g.CHAR
    xo, xi = c0 - s * 11.7, c0 + s * 11.5
    # (x, y, joint): P = screw from below into solid plastic above; N = screw from the floor above into a nut in the guide.
    # Two in each leg, where they were when the legs were separate strips: the front pair takes the deployed rail's
    # downward reaction, the rear pair is beside the bar. The tie and the legs' front 55 mm carry no load.
    plan = [(xo, 100.5, "P"), (xo, 170.0, "P" if nm == "l" else "N"),
            (xi, 116.0, "N"), (xi, 170.0, "P" if nm == "l" else "N")]
    plan.append((xo, TIE_Y0 + TIE_W / 2, "P"))         # the tie end would otherwise hang 60 mm ahead of the nearest screw
    for k, (x, y, typ) in enumerate(plan):
        fid = f"gib_{nm}{k+1}"
        if typ == "P":
            ec.joint_p(fid, [x, y, GIB_Z0], "+Z", [b], "base", -GIB_Z0, 10.0, step="stabilizer",
                       note="rail guide to the base, from below into solid plastic", extra=0.5)      # the pilot stays inside the bottom 6 mm layer
        else:
            ec.joint_n(fid, [x, y, g.FLOOR], "-Z", ["base"], b, g.FLOOR, 6.0, along="+Y", step="stabilizer",
                       note="rail guide to the base through the 3 mm floor; hex nut in a pocket in the guide's top face")


def rail(nm):
    c0 = cx(nm)
    s = 1 if nm == "l" else -1
    b = f"rail_{nm}"

    def make():
        c = ec.box(b, c0 - RW / 2, c0 + RW / 2, RAIL_Y0, RAIL_Y1, Z_RB, Z_FB + E, b + "_web", None)
        c.append(g.add(b, c0 - FW / 2, c0 + FW / 2, RAIL_Y0, TY1, Z_FB, Z_FT, b + "_flange"))
        c.append(g.add(b, c0 - RW / 2, c0 + RW / 2, TY1 - E, RAIL_Y1, Z_FB, Z_FT, b + "_bar_end"))
        x0, x1 = sorted((c0 + s * (RW / 2 - E), c0 + s * FW / 2))
        c.append(g.add(b, x0, x1, RAIL_Y0, RAIL_Y0 + LUG, Z_RB, Z_FB + E, b + "_stop_lug"))
        x0, x1 = sorted((c0 + s * (RW / 2 - 0.5), c0 + s * (RW / 2 + E)))
        for k, y in enumerate((DETENT_Y, DETENT_Y - V["rail_travel"])):          # notches: stowed, deployed
            c.append(g.cut(b, x0, x1, y - 1.7, y + 1.7, Z_RB - E, 0.0, f"{b}_notch{k+1}"))
        return c
    ec.NEW[b] = make
    ec.COL[b] = g.CHAR
    # slot in the base floor for the flange; it runs out into the bar's seat
    ec.cut("base", ec.box("base", c0 - FW / 2 - 0.3, c0 + FW / 2 + 0.3, RAIL_Y0 - 0.5, g.BAR_Y0 - 0.3 + E, -E, Z_ROOF, f"rail_slot_{nm}"))
    # bar to rail: two countersunk M3 from the bar's boss, threading into the rail
    for k, dx in enumerate((-3.5, 3.5)):
        RAIL_SET.append("HW_scr_" + f"bar_{nm}{k+1}")
        ec.joint_p(f"bar_{nm}{k+1}", [c0 + dx, D - 4.0, BOSS_TOP], "-Z", ["rear_bar"], b, BOSS_TOP - Z_FT, 8.0, step="stabilizer",
                   note="bar to rail, from the top of the bar's boss (reached with the bar pulled out)", extra=0.6)


def bar():
    def make():
        b = "rear_bar"
        c = ec.box(b, 6.0, W - 6.0, g.BAR_Y0, D, -FH, BAR_TOP, "rear_bar_blank", None)
        for nm in ("l", "r"):
            c0 = cx(nm)
            c.append(g.add(b, c0 - 9.0, c0 + 9.0, g.BAR_Y0, D, BAR_TOP, BOSS_TOP, f"rear_bar_boss_{nm}"))
        for nm in ("l", "r"):
            c0 = cx(nm)
            c.append(g.cut(b, c0 - RW / 2 - 0.2, c0 + RW / 2 + 0.2, g.BAR_Y0 - E, RAIL_Y1 + 0.2, -FH - E, Z_FT + 0.1, f"rear_bar_rail_slot_{nm}"))
        c.append(g.cut(b, g.XS - 15, g.XS + 15, D - 1, D + E, -2.5, 0, "bar_accent_groove"))
        return c
    ec.NEW["rear_bar"] = make
    ec.COL["rear_bar"] = g.CHAR
    for nm in ("l", "r"):
        c0 = cx(nm)
        ec.cut("base", ec.box("base", c0 - 9.4, c0 + 9.4, g.BAR_Y0 - 0.3, D + E, -E, BOSS_TOP + 0.2, f"rear_bar_boss_seat_{nm}"))


FOOT_X, FOOT_D = 9.0, 14.0                        # front feet: in from each side face, and their diameter
FOOT_Y = g.YF + 12.0                              # 12 mm behind the front face, wherever that is (analysis.py reads these)
assert FOOT_X + V["m3_pilot"] / 2 + V["boss_wall"] <= g.KX0 and FOOT_Y - FOOT_D / 2 >= g.YF + 4.0, "foot screws in the solid cheeks; feet behind the front toe chamfer"


def foot(nm):
    x = FOOT_X if nm == "l" else W - FOOT_X
    b = f"foot_{nm}"

    def make():
        c = ec.cyl(b, [x, FOOT_Y, -FH], "+Z", FOOT_D, FH, b + "_blank", None)
        c.append(g.cyl(b, [x, FOOT_Y, -FH - E], 6.6, 2.0 + E, "Z", b + "_counterbore", "cut"))
        return c
    ec.NEW[b] = make
    ec.COL[b] = ec.SOFT
    ec.joint_p(f"foot_{nm}", [x, FOOT_Y, -FH + 2.0], "+Z", [b], "base", FH - 2.0, 8.0, head="btn", step="feet",
               note="printed foot (TPU if the owner has it, otherwise PLA); screw head sunk 0.35 mm below the sole")


def build():
    ec.DROP.update({"rear_bar", "rail_l", "rail_r", "guide_la", "guide_lb", "guide_ra", "guide_rb", "foot_l", "foot_r"})
    bar()
    for nm in ("l", "r"):
        guide(nm)
        rail(nm)
        foot(nm)


def detent_numbers(mu=None, e=None):
    """Force to pull the bar out of its stowed detent and to push it back in from deployed (both rails together, N)."""
    import math
    mu = V["hinge_mu"] if mu is None else mu
    e = V["print_E"] if e is None else e
    h = -GIB_Z0                                               # finger height
    i = h * FINGER_T ** 3 / 12
    arm = 14.0                                                # bump to the finger's root
    lift = BUMP - V["rail_side_clr"]
    f = 3 * e * i * lift / arm ** 3
    out = 2 * f * math.tan(math.radians(45.0) + math.atan(mu))
    back = 2 * f * math.tan(math.radians(STEEP_DEG) + math.atan(mu))
    return dict(finger_force=round(f, 2), pull_out=round(out, 1), push_in=round(back, 1),
                stress=round(3 * e * FINGER_T * lift / (2 * arm ** 2), 1))


def rail_section(part="full"):
    """Second moment of area and least section modulus of one rail about its bending axis (mm4, mm3).

    full: web + flange (inside the base). web: the web alone plus the bar-end block, i.e. a 12.7 x 6.2 rectangle."""
    hw = Z_FB - Z_RB
    if part == "web":
        h = Z_FT - Z_RB
        i = RW * h ** 3 / 12
        return i, i / (h / 2)
    a1, c1 = RW * hw, (Z_RB + Z_FB) / 2
    a2, c2 = FW * FT, (Z_FB + Z_FT) / 2
    c = (a1 * c1 + a2 * c2) / (a1 + a2)
    i = RW * hw ** 3 / 12 + a1 * (c1 - c) ** 2 + FW * FT ** 3 / 12 + a2 * (c2 - c) ** 2
    return i, i / max(c - Z_RB, Z_FT - c)


FULCRUM_Y = g.BAR_Y0 - 0.3                                 # rear edge of the slot roof: where the deployed rail bears up on the base
CANTILEVER = (g.SUPPORT_Y + V["rail_travel"]) - FULCRUM_Y  # bar centre, deployed, to that edge
ENGAGED = FULCRUM_Y - (RAIL_Y0 + V["rail_travel"])         # flange left inside the base when deployed
