"""Rear stabilizer (finding B06) and the feet. Everything is printed; the only bought parts are M3 screws and nuts.

Each rail is a printed T: a 12.7 wide web that hangs in the foot gap, and a flange that runs in a slot cut 2 mm
into the base floor. Two printed gib strips screwed under the base hold the flange up. The rail's depth (6.2 mm)
is what makes a printed rail stiff enough: the 3.6 mm printed rail of the Option 3 baseline was not
(docs/DECISIONS.md E06). Everything that moves is listed in RAIL_SET; it travels V["rail_travel"] straight back.
"""
import eng_common as ec
import generate as g
from registry import V

W, D, E = g.W, g.D, g.E
FH = V["foot_h"]
RW, FW, FT = V["rail_w"], V["rail_flange_w"], V["rail_flange_t"]
Z_RB = -(FH - V["rail_desk_clr"])                 # rail underside
Z_FB = V["rail_z_clr"]                            # flange underside (the gibs' tops are the base underside, Z 0)
Z_FT = Z_FB + FT                                  # flange top
Z_ROOF = Z_FT + V["rail_z_clr"]                   # slot roof
assert abs(Z_ROOF - (g.FLOOR - V["rail_roof"])) < 1e-6, "slot roof = floor less the skin left above it"
assert abs(Z_ROOF - (g.BAR_Z1 + 0.2)) < 1e-6, "the rail slot runs straight into the bar's seat"
GIB_Z0 = -FH + 0.4
HW_ = RW / 2 + V["rail_side_clr"]                 # gib face, from the rail centreline
GIB_W = 9.0
TY0, TY1 = V["tray_y0"], g.BAR_Y0 - 0.5
RAIL_Y1 = D - 2.0                                 # stowed: rear end of the rail, inside the bar
RAIL_Y0 = RAIL_Y1 - V["rail_len"]
LUG = 6.0                                         # stop lug on the rail's inner side, at its front end
GIB_IN_Y0 = RAIL_Y0 + LUG + V["rail_travel"] + 0.3   # the inner gib's front end is the deployed stop
DETENT_Y = 140.0
FINGER_T = 2.0                                    # detent finger in the inner gib
BUMP = 0.7                                        # its bump stands this far proud (0.4 into the rail's notch)
STEEP_DEG = 60.0                                  # the bump's rear flank, from the direction of travel (70 would self-lock at a friction of 0.36)
STEEP = 0.577                                     # its run per rise: tan(90 - STEEP_DEG)
BAR_TOP, BOSS_TOP = g.BAR_Z1, 4.8
RAIL_SET = ["rear_bar", "accent_bar", "rail_l", "rail_r"]


def cx(nm):
    return V["rail_cx"] if nm == "l" else W - V["rail_cx"]


def gibs(nm):
    c0 = cx(nm)
    s = 1 if nm == "l" else -1                    # +1: the machine's centre is toward +X
    out, inn = f"rail_gib_{nm}o", f"rail_gib_{nm}i"
    xo0, xo1 = sorted((c0 - s * (HW_ + GIB_W), c0 - s * HW_))
    xi0, xi1 = sorted((c0 + s * HW_, c0 + s * (HW_ + GIB_W)))
    xf = c0 + s * HW_                             # inner gib's rail-facing face

    def make_out():
        return ec.box(out, xo0, xo1, TY0, TY1, GIB_Z0, 0.0, out + "_blank", None)

    def make_in():
        c = ec.box(inn, xi0, xi1, GIB_IN_Y0, TY1, GIB_Z0, 0.0, inn + "_blank", None)
        # detent: a finger left standing on the rail-facing side, free at its front end, with a bump toward the rail
        a, b = sorted((xf + s * FINGER_T, xf + s * (FINGER_T + 0.9)))
        c.append(g.cut(inn, a, b, DETENT_Y - 3.0, DETENT_Y + 14.0, GIB_Z0 - E, E, inn + "_finger_slot"))
        a, b = sorted((xf - s * E, xf + s * (FINGER_T + 0.9)))
        c.append(g.cut(inn, a, b, DETENT_Y - 3.6, DETENT_Y - 3.0 + E, GIB_Z0 - E, E, inn + "_finger_end"))
        # bump profile, seen from above. Front flank 45 deg: the rail's notch rides up it when the bar is pulled OUT.
        # Rear flank 60 deg: the deployed notch has to climb that one for the bar to be pushed back IN (about twice the force).
        tip = xf - s * BUMP
        ya, yb = DETENT_Y - 1.2 - BUMP, DETENT_Y + 1.2 + BUMP * STEEP
        prof = [(xf + s * 0.3, ya), (xf, ya), (tip, DETENT_Y - 1.2), (tip, DETENT_Y + 1.2), (xf, yb), (xf + s * 0.3, yb)]      # 0.3 of root inside the finger
        c += g.xy_prism(inn, prof, -4.0, 3.4, inn + "_detent_bump", "join")
        return c
    ec.NEW[out], ec.NEW[inn] = make_out, make_in
    ec.COL[out] = ec.COL[inn] = g.CHAR
    xo, xi = c0 - s * 11.7, c0 + s * 11.5
    # (gib, x, y, joint): P = screw from below into solid plastic above; N = screw from the floor above into a nut in the gib
    plan = [(out, xo, 100.5, "P"), (out, xo, 170.0, "P" if nm == "l" else "N"),
            (inn, xi, 116.0, "N"), (inn, xi, 170.0, "P" if nm == "l" else "N")]
    for k, (gib, x, y, typ) in enumerate(plan):
        fid = f"gib_{nm}{k+1}"
        if typ == "P":
            ec.joint_p(fid, [x, y, GIB_Z0], "+Z", [gib], "base", -GIB_Z0, 10.0, step="stabilizer",
                       note="gib strip to the base, from below into solid plastic", extra=0.5)      # the pilot stays inside the 6 mm graphite layer
        else:
            ec.joint_n(fid, [x, y, g.FLOOR], "-Z", ["base"], gib, g.FLOOR, 6.0, along="+Y", step="stabilizer",
                       note="gib strip to the base through the 3 mm floor; hex nut in a pocket in the gib's top face")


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


def foot(nm):
    x = 9.0 if nm == "l" else W - 9.0
    b = f"foot_{nm}"

    def make():
        c = ec.cyl(b, [x, 12.0, -FH], "+Z", 14.0, FH, b + "_blank", None)
        c.append(g.cyl(b, [x, 12.0, -FH - E], 6.6, 2.0 + E, "Z", b + "_counterbore", "cut"))
        return c
    ec.NEW[b] = make
    ec.COL[b] = ec.SOFT
    ec.joint_p(f"foot_{nm}", [x, 12.0, -FH + 2.0], "+Z", [b], "base", FH - 2.0, 8.0, head="btn", step="feet",
               note="printed foot (TPU if the owner has it, otherwise PETG); screw head sunk 0.35 mm below the sole")


def build():
    ec.DROP.update({"rear_bar", "rail_l", "rail_r", "guide_la", "guide_lb", "guide_ra", "guide_rb", "foot_l", "foot_r"})
    bar()
    for nm in ("l", "r"):
        gibs(nm)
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
