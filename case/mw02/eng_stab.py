"""Rear stabilizer (finding B06) and the feet: aluminium flat-bar rails in printed trays, a printed bar, real stops.

The earlier printed 3.6 mm rails could not carry the load (see docs/DECISIONS.md E06). Everything that moves is
listed in RAIL_SET; it travels V["rail_travel"] straight back.
"""
import eng_common as ec
import generate as g
from registry import V

W, D, E = g.W, g.D, g.E
FH = V["foot_h"]
RT, RW = V["rail_t"], V["rail_w"]
Z_RT = -V["rail_top_clr"]                         # rail top
Z_RB = Z_RT - RT                                  # rail bottom
Z_TF = Z_RB - V["rail_under_clr"]                 # tray floor top
Z_TB = Z_TF - V["tray_floor"]                     # tray underside
assert Z_TB > -FH + 0.2, "the tray must clear the desk"
TY0, TY1 = V["tray_y0"], g.BAR_Y0 - 0.5
RAIL_Y1 = D - 2.0                                 # stowed: rear end of the rail, inside the bar
RAIL_Y0 = RAIL_Y1 - V["rail_len"]
STOP_Y = RAIL_Y0 + 20.0                           # stop screw, stowed
DETENT_Y = 153.0
BAR_TOP, BOSS_TOP = g.BAR_Z1, 4.8
PAD_T = 1.0
RAIL_SET = ["rear_bar", "accent_bar"]


def cx(nm):
    return V["rail_cx"] if nm == "l" else W - V["rail_cx"]


def tray(nm):
    c0 = cx(nm)
    b = f"rail_tray_{nm}"
    hw = RW / 2 + V["rail_side_clr"]
    wo = hw + V["tray_wall"]

    def make():
        c = ec.box(b, c0 - wo, c0 + wo, TY0, TY1, Z_TB, 0.0, b + "_blank", None)
        c.append(g.cut(b, c0 - hw, c0 + hw, TY0 - E, TY1 + E, Z_TF, E, b + "_channel"))
        # detent: a finger cut free on three sides in the floor, with a bump that drops into a dimple in the rail
        for k, (x0, x1, y0, y1) in enumerate(((c0 - 3.1, c0 - 2.5, DETENT_Y - 3, DETENT_Y + 14), (c0 + 2.5, c0 + 3.1, DETENT_Y - 3, DETENT_Y + 14),
                                              (c0 - 3.1, c0 + 3.1, DETENT_Y - 3.6, DETENT_Y - 3))):
            c.append(g.cut(b, x0, x1, y0, y1, Z_TB - E, Z_TF + E, f"{b}_finger_slot{k+1}"))
        c.append(g.add(b, c0 - 1.5, c0 + 1.5, DETENT_Y - 1.5, DETENT_Y + 1.5, Z_TF, Z_TF + 0.7, b + "_detent_bump"))
        return c
    ec.NEW[b] = make
    ec.COL[b] = g.CHAR
    sgn = 1 if nm == "l" else -1
    xo, xi = c0 - sgn * (hw + V["tray_wall"] / 2), c0 + sgn * (hw + V["tray_wall"] / 2)   # outer / inner wall centres
    grip_b = g.FLOOR + 0.75
    out_dir, in_dir = ("-X", "+X") if nm == "l" else ("+X", "-X")
    # (wall x, y, joint type, where the nut slot opens)
    plan = [(xo, 98.0, "A", None), (xi, 98.0, "B", in_dir), (xi, 170.0, "A" if nm == "l" else "B", in_dir),
            (xo, 170.0, "A" if nm == "l" else "B", out_dir)]
    for k, (x, y, typ, sd) in enumerate(plan):
        fid = f"tray_{nm}{k+1}"
        if typ == "A":
            ec.joint_a(fid, [x, y, Z_TB], "+Z", [b], "base", -Z_TB, 10.0, step="stabilizer",
                       note="rail tray to the base, insert in solid plastic above")
        else:
            ec.joint_b(fid, [x, y, g.FLOOR], "-Z", ["base"], b, grip_b, 8.0, sd, 1.2, step="stabilizer",
                       note="rail tray to the base through the 3 mm floor, nut trapped in the tray wall")


def rail(nm):
    c0 = cx(nm)
    b = f"HW_rail_{nm}"

    def make():
        c = ec.box(b, c0 - RW / 2, c0 + RW / 2, RAIL_Y0, RAIL_Y1, Z_RB, Z_RT, b + "_blank", None)
        for k, y in enumerate((DETENT_Y, DETENT_Y - V["rail_travel"])):          # dimples: stowed, deployed
            c.append(g.cyl(b, [c0, y, Z_RB - E], 5.0, 0.8 + E, "Z", f"{b}_dimple{k+1}", "cut"))
        c.append(g.cyl(b, [c0, STOP_Y, Z_RB - E], 3.0, RT + 2 * E, "Z", b + "_stop_tap", "cut"))
        for k, dx in enumerate((-3.5, 3.5)):
            c.append(g.cyl(b, [c0 + dx, D - 4.0, Z_RB - E], 3.0, RT + 2 * E, "Z", f"{b}_bar_tap{k+1}", "cut"))
        return c
    ec.PROX[b] = make
    ec.COL[b] = ec.ALU
    RAIL_SET.append(b)
    # stop screw: an M3 x 5 grub screw standing 1.4 mm proud of the rail, running in a blind groove under the base
    s = ec.hw_cyl(f"rail_stop_{nm}", [c0, STOP_Y, Z_RB + 0.2], "+Z", 3.0, RT + 1.2)
    RAIL_SET.append(s)
    ec.cut("base", ec.box("base", c0 - 1.9, c0 + 1.9, STOP_Y - 1.9, STOP_Y + V["rail_travel"] + 1.9, -E, 1.6, f"rail_stop_groove_{nm}"))
    # bar to rail: two countersunk M3 x 8 from the bar's boss into tapped holes in the rail
    for k, dx in enumerate((-3.5, 3.5)):
        p = [c0 + dx, D - 4.0, BOSS_TOP]
        fid = f"bar_{nm}{k+1}"
        ec.cut("rear_bar", ec.cyl("rear_bar", ec.at(p, "-Z", -E), "-Z", V["m3_clear"], BOSS_TOP - Z_RT + E, f"f{fid}_clr"))
        ec.cut("rear_bar", ec.countersink("rear_bar", p, "-Z", "M3", f"f{fid}_csk"))
        RAIL_SET.append(ec.screw(fid, p, "-Z", "M3", 8.0, "csk"))
        ec.FAST.append(dict(id=fid, type="T", size="M3", length=8.0, head="csk", insert="tapped hole in the rail", pos=p, axis="-Z",
                            through=["rear_bar"], into=b, engage=round(8.0 - (BOSS_TOP - Z_RT), 2), step="stabilizer",
                            note="bar to rail; drill 2.5 and tap M3 in the aluminium"))
    pad = ec.hw_box(f"bar_pad_{nm}", c0 - 10, c0 + 10, g.BAR_Y0 + 1, D - 1, -FH, -FH + PAD_T, ec.RUBBER)
    RAIL_SET.append(pad)


def bar():
    def make():
        b = "rear_bar"
        c = ec.box(b, 6.0, W - 6.0, g.BAR_Y0, D, -FH + PAD_T, BAR_TOP, "rear_bar_blank", None)
        for nm in ("l", "r"):
            c0 = cx(nm)
            c.append(g.add(b, c0 - 9.0, c0 + 9.0, g.BAR_Y0, D, BAR_TOP, BOSS_TOP, f"rear_bar_boss_{nm}"))
        for nm in ("l", "r"):
            c0 = cx(nm)
            c.append(g.cut(b, c0 - RW / 2 - 0.2, c0 + RW / 2 + 0.2, g.BAR_Y0 - E, RAIL_Y1 + 0.2, -FH, Z_RT + 0.1, f"rear_bar_rail_slot_{nm}"))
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
    ec.COL[b] = ec.RUBBER
    ec.joint_a(f"foot_{nm}", [x, 12.0, -FH + 2.0], "+Z", [b], "base", FH - 2.0, 8.0, head="btn", step="feet",
               note="TPU foot, screw head sunk 0.35 mm below the sole")


def build():
    ec.DROP.update({"rear_bar", "rail_l", "rail_r", "guide_la", "guide_lb", "guide_ra", "guide_rb", "foot_l", "foot_r"})
    bar()
    for nm in ("l", "r"):
        tray(nm)
        rail(nm)
        foot(nm)


def rail_section():
    """Second moment of area and section modulus of one rail about its bending axis (mm4, mm3)."""
    i = RW * RT ** 3 / 12
    return i, i / (RT / 2)


CANTILEVER = (g.SUPPORT_Y + V["rail_travel"]) - TY1        # bar centre, deployed, to the tray's rear end
ENGAGED = TY1 - (RAIL_Y0 + V["rail_travel"])                # rail left inside the tray when deployed
