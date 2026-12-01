"""Display and control cables through the hinge (finding B03). Geometry maths is in eng_cable_geom.py.

Base side: a slotted post on base_rail guides both FFCs from the hinge axis down, round one static bend and out
of base_rail's FRONT face into the hollow name plate. The front half of the guide is a removable cover (two M3
screws): an FFC's stiffened end is 15 mm long and cannot be threaded round a bend, so the cables are laid in and
the cover closes over them. A solid sector behind the post closes the view into the hinge from the rear.
Lid side: the spine has a window whose barrel is hollow and keeps only the sector the post never sweeps; the
cables flex inside a closed chamber in the lid heel and are held once, by a printed wedge.
Nothing is bought but the cables themselves and two M3 screws.
"""
import math

import eng_cable_geom as cg
import eng_common as ec
import generate as g
from registry import V

AY, AZ, E = g.AY, g.AZ, g.E
CX0 = g.PX1 + 1.6                      # cable lane, 16 wide, in the SD / cable zone beside the Pi
CX1 = CX0 + V["ffc_w"]
SLX0, SLX1 = CX0 - 1.0, CX1 + 1.0      # guide slot
POX0, POX1 = SLX0 - 1.6, SLX1 + 1.6    # post
WX0, WX1 = POX0 - 0.7, POX1 + 0.7      # window in the spine
HALF_SLOT = V["ffc_slot"] / 2
HALF_POST = HALF_SLOT + V["ffc_blade"]
SHELL_R = 6.6                          # inside radius of the hollow barrel in the window
SHIELD_R = 6.0                         # base-fixed sector behind the post, inside the shell
FLEX_ANGLES = (0, 30, 60, 90, int(V["open_angle"]))
ZT = (g.ZC - 1.0) - AZ                 # base_rail's top face, relative to the axis
YF = -(V["hinge_r"] + 0.8)             # base_rail's front face, relative to the axis
EAR, EAR_Y1 = 8.0, 0.2                 # cover ears: length each side, and how far back they reach
T2 = V["ffc_t"] * V["ffc_n"]           # the two cables together
ZCAB = AZ + V["ffc_exit_z"]            # cable pair's mid-height where it leaves base_rail and crosses the deck
CLAMP_Y = (160.0, 165.5)               # where the name plate presses the pair onto a pedestal on the deck
DSI_X = g.PX1 - 3.05                   # the Pi's DSI connector (top entry), and the cable's width along Y there
DSI_Y = (g.PY1 - V["pi_dsi_y"] - V["ffc_w"] / 2, g.PY1 - V["pi_dsi_y"] + V["ffc_w"] / 2)
AUX_Y = (143.5, 159.5)                 # the auxiliary cable folds here and runs right, to its breakout
AUX_BOARD = (126.5, 158.5, 141.0, 162.0, g.DECK_Z1 + 1.4)     # breakout board: x0, x1, y0, y1, underside
WEDGE_SLOPE = math.tan(math.radians(5.0))


def _abs(pts):
    return [(round(AY + y, 4), round(AZ + z, 4)) for y, z in pts]


def _prism(body, pts, x0, x1, name, op):
    return g.yz_prism(body, _abs(pts), x0, x1 - x0, name, op)


def base_side():
    line = cg.guide_centreline()
    post = [q for q in line if q[1] >= ZT - 2.5]                            # down to 2.5 mm inside base_rail
    ec.join("base_rail", _prism("base_rail", cg.offset_polygon(post, HALF_POST), POX0, POX1, "ffc_post", "join"))
    ec.join("base_rail", _prism("base_rail", cg.pie(SHIELD_R, 300.0, 430.0), POX0, POX1, "ffc_shield", "join"))
    # between the cheeks everything in front of the slot's rear wall is open: the slot itself, and the cover's seat
    outer = cg.offset_line(cg.guide_centreline(up=3.0), HALF_SLOT)
    ec.cut("base_rail", _prism("base_rail", outer + [(outer[-1][0], outer[0][1])], SLX0, SLX1, "ffc_open", "cut"))
    z0 = V["ffc_exit_z"] + HALF_SLOT                                        # underside of the cover over the exit run
    seats = ((SLX0 - EAR - 0.2, SLX0 + E), (SLX1 - E, SLX1 + EAR + 0.2))
    for i, (a, e) in enumerate(seats):
        ec.cut("base_rail", ec.box("base_rail", a, e, AY + YF - E, AY + EAR_Y1 + 0.2, AZ + z0, AZ + ZT + E, f"ffc_cover_ear_seat{i+1}"))
    inner = [q for q in cg.offset_line(line, -HALF_SLOT) if q[0] >= YF]
    face = cg.offset_line(line, -HALF_POST)
    k = next(i for i, q in enumerate(face) if q[1] < ZT)                   # where the blade's front face meets the rail top
    (ya, za), (yb, zb) = face[k - 1], face[k]
    cross = (ya + (yb - ya) * (za - ZT) / (za - zb), ZT)
    poly = inner + [(YF, z0), (YF, ZT), cross] + face[:k][::-1]

    def make():
        c = _prism("ffc_cover", poly, SLX0 + 0.15, SLX1 - 0.15, "ffc_cover_blank", "new")
        for i, (a, e) in enumerate(((SLX0 - EAR, SLX0 + 0.3), (SLX1 - 0.3, SLX1 + EAR))):
            c.append(g.add("ffc_cover", a, e, AY + YF, AY + EAR_Y1, AZ + z0, AZ + ZT, f"ffc_cover_ear{i+1}"))
        return c
    ec.NEW["ffc_cover"] = make
    ec.COL["ffc_cover"] = g.CHAR
    for i, x in enumerate((SLX0 - EAR / 2, SLX1 + EAR / 2)):
        ec.joint_p(f"ffccover{i+1}", [x, AY + (YF + EAR_Y1) / 2, AZ + ZT], "-Z", ["ffc_cover"], "base_rail", ZT - z0, 10.0, step="cables",
                   note="cable guide cover to base_rail; fitted before the lid goes on its hinge", extra=1.2)


def lid_side():
    w = WX1 - WX0
    # No lid material may stand where the post is, at any lid angle: as the lid sees it the post sweeps on by open_angle.
    lo, hi = cg.polar_range(cg.offset_polygon(cg.guide_centreline(), HALF_POST), 5.0, 10.0)
    a0, a1 = lo - 3.0, hi + V["open_angle"] + 3.0
    ec.cut("lid_spine", _prism("lid_spine", cg.pie(9.6, a0, a1), WX0, WX1, "ffc_window_sector", "cut"))
    ec.cut("lid_spine", ec.box("lid_spine", WX0, WX1, g.LY1 - E, AY, g.ZC + 3.0, g.ZC + 14.5, "ffc_window_web"))
    ec.cut("lid_spine", ec.cyl("lid_spine", [WX0, AY, AZ], "+X", 2 * SHELL_R, w, "ffc_window_hollow"))
    x0, x1 = WX0 + 0.6, WX1 - 0.6
    zc = AZ + cg.RHO * cg.u(cg.PHI_L)[1]                                   # cable height at the clamp
    ec.cut("lid_display", ec.box("lid_display", x0, x1, g.LY1 - 14.0, g.LY1 + E, g.ZC + 4.0, g.ZC + 16.0, "ffc_chamber"))
    # clamp seat: opens into the LCD cavity; its floor climbs 5 deg toward the hinge, so a wedge pushed in from the
    # cavity rises and pins the cables against the seat's ceiling. 5 deg is self-locking down to a friction of 0.09.
    ya, yb, zf = 139.0 - E, g.LY1 - 14.0 + E, g.ZC + 4.0
    top = zc + T2 / 2 + 0.02
    seat = [(ya, zf), (yb, zf + (yb - ya) * WEDGE_SLOPE), (yb, top), (ya, top)]
    ec.cut("lid_display", g.yz_prism("lid_display", [(round(a, 4), round(b, 4)) for a, b in seat], x0, x1 - x0, "ffc_clamp_seat", "cut"))
    wy0, wy1, wt = 141.0, 149.0, zc - T2 / 2 - 0.02

    def clamp():
        pts = [(wy0, zf + (wy0 - ya) * WEDGE_SLOPE + 0.02), (wy1, zf + (wy1 - ya) * WEDGE_SLOPE + 0.02), (wy1, wt), (wy0, wt)]
        return g.yz_prism("ffc_clamp", [(round(a, 4), round(b, 4)) for a, b in pts], x0 + 0.2, x1 - x0 - 0.4, "ffc_clamp_blank", "new")
    ec.NEW["ffc_clamp"] = clamp
    ec.COL["ffc_clamp"] = g.CHAR
    ec.LIDSET.append("ffc_clamp")
    return zc


def _sheet(b, pts, name):
    return [g.C("sketch.create", plane="YZ", offset=CX0, name="sk_" + name),
            g.C("sketch.line", closed=True, points=[list(q) for q in _abs(pts)]),
            g.C("sketch.solve"), g.C("sketch.finish"),
            g.C("solid.extrude", sketch="sk_" + name, distance=CX1 - CX0, operation="new", body_name=b, name=name)]


def proxies(zc):
    """Cable stand-ins. The flexing span is one body per lid angle, in the base frame at that angle."""
    for a in FLEX_ANGLES:
        b = f"PROXY_ffc_flex_{a:03d}"
        pts = cg.offset_polygon(cg.free_span(a)[13:-2:3], T2 / 2)     # from just outside the guide's lips to just short of the clamp
        ec.PROX[b] = (lambda b=b, pts=pts: _sheet(b, pts, b + "_blank"))
        ec.COL[b] = "#e8e8e8"
    line = cg.guide_centreline()
    z0, z1 = ZCAB - T2 / 2, ZCAB + T2 / 2
    zm = ZCAB

    def base_run():
        b = "PROXY_ffc_base"
        c = _sheet(b, cg.offset_polygon(line[2:], T2 / 2), b + "_guide")
        c.append(g.add(b, CX0, CX1, AUX_Y[0] - 0.5, AY + YF + 0.5, z0, z1, b + "_run"))                 # both cables, through the clamp
        c.append(g.add(b, CX0, CX1, AUX_Y[0], AUX_Y[1], z1 - 0.05, z1 + 0.3, b + "_aux_fold"))          # auxiliary: 45 deg fold, turns right
        c.append(g.add(b, CX1 - 0.5, AUX_BOARD[0] - 0.2, AUX_Y[0], AUX_Y[1], zm, z1, b + "_aux_cross"))
        c.append(g.add(b, CX0, CX1, DSI_Y[0], AUX_Y[0], z0, zm, b + "_dsi_run"))                        # DSI: on forward
        c.append(g.add(b, CX0, CX1, DSI_Y[0], DSI_Y[1], zm - 0.05, z1, b + "_dsi_fold"))                # 45 deg fold, turns left
        c.append(g.add(b, DSI_X - 0.15, CX0 + 0.5, DSI_Y[0], DSI_Y[1], z0, zm, b + "_dsi_cross"))
        c.append(g.add(b, DSI_X - 0.15, DSI_X + 0.15, DSI_Y[0], DSI_Y[1], g.PZ1 + 5.6, z0 + 0.05, b + "_dsi_drop"))   # down into the Pi's connector
        return c
    ec.PROX["PROXY_ffc_base"] = base_run
    ec.COL["PROXY_ffc_base"] = "#e8e8e8"

    def breakout():
        b = "PROXY_aux_breakout_base"
        x0, x1, y0, y1, zb = AUX_BOARD
        c = ec.box(b, x0, x1, y0, y1, zb, zb + 1.6, b + "_board", None)
        c.append(g.add(b, x0, x0 + 6.0, y0 + 1.0, y1 - 1.0, zb + 1.6 - E, zb + 4.1, b + "_connector"))
        return c
    ec.PROX["PROXY_aux_breakout_base"] = breakout
    ec.COL["PROXY_aux_breakout_base"] = "#2f6f4a"

    def lid_run():
        import eng_lcd as lcd                       # the DSI socket is on the LCD's rear; its position is an estimate
        b = "PROXY_ffc_lid"
        zr = lcd.ZT + lcd.BAR_T + 0.6               # the cable runs just behind the carrier bars
        fy0, fy1 = lcd.DSI_Y - V["ffc_w"] / 2, lcd.DSI_Y + V["ffc_w"] / 2
        c = ec.box(b, CX0, CX1, 138.2, AY - cg.RHO - 0.3, zc - T2 / 2, zc + T2 / 2, b + "_clamped", None)
        c.append(g.add(b, CX0, CX1, 124.0, 138.6, zc - 0.3, zr + T2, b + "_rise"))         # up behind the LCD
        c.append(g.add(b, CX0, CX1, fy1 - 0.5, 124.5, zr, zr + T2, b + "_run"))
        c.append(g.add(b, CX0, CX1, fy0, fy1, zr, zr + 2 * T2, b + "_fold"))               # second 45 degree fold (static)
        c.append(g.add(b, lcd.DSI_X - T2 / 2, CX0 + 0.5, fy0, fy1, zr, zr + T2, b + "_cross"))
        c.append(g.add(b, lcd.DSI_X - T2 / 2, lcd.DSI_X + T2 / 2, fy0, fy1, lcd.ZP + 5.6, zr + T2, b + "_drop"))
        return c
    ec.PROX["PROXY_ffc_lid"] = lid_run
    ec.COL["PROXY_ffc_lid"] = "#e8e8e8"
    ec.LIDSET.append("PROXY_ffc_lid")


def build():
    base_side()
    zc = lid_side()
    proxies(zc)
    ec.DROP.add("PROXY_dsi_ribbon")


FLEX_BODIES = [f"PROXY_ffc_flex_{a:03d}" for a in FLEX_ANGLES]
