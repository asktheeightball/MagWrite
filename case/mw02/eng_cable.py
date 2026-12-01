"""Display and control cables through the hinge (finding B03). Geometry maths is in eng_cable_geom.py.

Base side: a slotted post, printed as part of base_rail, guides both FFCs up to the hinge axis; a thin shield
behind it closes the view from the rear. Lid side: the spine has a window whose barrel is hollow and keeps only
the sector the post never sweeps; the cables flex inside a closed chamber in the lid heel and are clamped once.
"""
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
SHIELD = (5.0, 6.0)                    # base-fixed shield, inside the shell
FLEX_ANGLES = (0, 30, 60, 90, int(V["open_angle"]))


def _abs(pts):
    return [(round(AY + y, 4), round(AZ + z, 4)) for y, z in pts]


def _prism(body, pts, x0, x1, name, op):
    return g.yz_prism(body, _abs(pts), x0, x1 - x0, name, op)


def base_side():
    line = cg.guide_centreline()
    post = [q for q in line if q[1] >= (g.ZC - 1.0 - AZ) - 2.5]            # down to 2.5 mm inside base_rail
    ec.join("base_rail", _prism("base_rail", cg.offset_polygon(post, HALF_POST), POX0, POX1, "ffc_post", "join"))
    ec.join("base_rail", _prism("base_rail", cg.ring_sector(SHIELD[0], SHIELD[1], 300.0, 400.0), POX0, POX1, "ffc_shield", "join"))
    ec.cut("base_rail", _prism("base_rail", cg.offset_polygon(line, HALF_SLOT), SLX0, SLX1, "ffc_slot", "cut"))


def lid_side():
    w = WX1 - WX0
    # The post is 2.4 mm either side of its centreline, so near the barrel radius it covers about 246 to 284 deg.
    # As the lid sees it, it sweeps on to 284 + open_angle. No lid material may stand in that sector.
    a0, a1 = 243.0, 284.0 + V["open_angle"] + 3.0
    ec.cut("lid_spine", _prism("lid_spine", cg.pie(9.6, a0, a1), WX0, WX1, "ffc_window_sector", "cut"))
    ec.cut("lid_spine", ec.box("lid_spine", WX0, WX1, g.LY1 - E, AY, g.ZC + 3.0, g.ZC + 14.5, "ffc_window_web"))
    ec.cut("lid_spine", ec.cyl("lid_spine", [WX0, AY, AZ], "+X", 2 * SHELL_R, w, "ffc_window_hollow"))
    x0, x1 = WX0 + 0.6, WX1 - 0.6
    zc = AZ + cg.RHO * cg.u(cg.PHI_L)[1]                                   # cable height at the clamp
    ec.cut("lid_display", ec.box("lid_display", x0, x1, g.LY1 - 14.0, g.LY1 + E, g.ZC + 4.0, g.ZC + 16.0, "ffc_chamber"))
    ec.cut("lid_display", ec.box("lid_display", x0, x1, 139.0 - E, g.LY1 - 14.0 + E, g.ZC + 4.0, zc + 0.4, "ffc_clamp_seat"))

    def clamp():
        return ec.box("ffc_clamp", x0 + 0.2, x1 - 0.2, g.LY1 - 23.0, g.LY1 - 15.0, g.ZC + 4.1, zc - 0.45, "ffc_clamp_blank", None)
    ec.NEW["ffc_clamp"] = clamp
    ec.COL["ffc_clamp"] = g.CHAR
    ec.LIDSET.append("ffc_clamp")
    return zc


def former():
    """Platform that holds the cable's one 45 degree fold, standing behind the SD hatch opening."""
    x0, x1 = CX0 - 0.5, g.SDZ1 - 0.4

    def make():
        c = ec.box("ffc_former", x0, x1, 124.0, 153.5, 22.0, 23.9, "former_plate", None)
        c += [g.add("ffc_former", x1 - 13.6, x1, 146.5, 153.5, g.FLOOR + 0.1, 22.0, "former_leg")]
        return c
    ec.NEW["ffc_former"] = make
    ec.COL["ffc_former"] = g.CHAR
    ec.joint_a("former", [x1 - 6.8, 150.0, 0.0], "+Z", ["base"], "ffc_former", g.FLOOR + 0.1, 8.0, step="pi",
               note="cable fold former to the floor, head under the base")


def proxies(zc):
    """Cable stand-ins. The flexing span is one body per lid angle, in the base frame at that angle."""
    t = V["ffc_t"] * V["ffc_n"]
    for a in FLEX_ANGLES:
        b = f"PROXY_ffc_flex_{a:03d}"
        pts = cg.offset_polygon(cg.free_span(a)[4:-2:3], t / 2)      # trimmed clear of both clamps
        ec.PROX[b] = (lambda b=b, pts=pts: [g.C("sketch.create", plane="YZ", offset=CX0, name="sk_" + b),
                                            g.C("sketch.line", closed=True, points=[list(q) for q in _abs(pts)]),
                                            g.C("sketch.solve"), g.C("sketch.finish"),
                                            g.C("solid.extrude", sketch="sk_" + b, distance=CX1 - CX0, operation="new",
                                                body_name=b, name=b + "_blank")])
        ec.COL[b] = "#e8e8e8"
    line = cg.guide_centreline()
    zend = AZ + line[-1][1]
    yend = AY + line[-1][0]

    def base_run():
        b = "PROXY_ffc_base"
        c = [g.C("sketch.create", plane="YZ", offset=CX0, name="sk_" + b),
             g.C("sketch.line", closed=True, points=[list(q) for q in _abs(cg.offset_polygon(line[10::2], t / 2))]),
             g.C("sketch.solve"), g.C("sketch.finish"),
             g.C("solid.extrude", sketch="sk_" + b, distance=CX1 - CX0, operation="new", body_name=b, name=b + "_guide")]
        c.append(g.add(b, CX0, CX1, 142.5, yend + 0.5, 24.0, zend + 0.5, b + "_turn"))        # leaves the guide, turns forward
        c.append(g.add(b, CX0, CX1, 126.5, 143.0, 24.0, 24.0 + 2 * t, b + "_fold"))                # the 45 degree fold, on the former
        c.append(g.add(b, g.PX1 - 3.2, CX0 + 0.5, 126.5, 142.5, 24.0, 24.0 + t, b + "_lead"))
        c.append(g.add(b, g.PX1 - 3.2, g.PX1 - 3.2 + t, 126.5, 142.5, g.PZ1 + 5.6, 24.0 + t, b + "_drop"))
        return c
    ec.PROX["PROXY_ffc_base"] = base_run
    ec.COL["PROXY_ffc_base"] = "#e8e8e8"

    def lid_run():
        import eng_lcd as lcd                       # the DSI socket is on the LCD's rear; its position is an estimate
        b = "PROXY_ffc_lid"
        zr = lcd.ZT + lcd.BAR_T + 0.6               # the cable runs just behind the carrier bars
        fy0, fy1 = lcd.DSI_Y - V["ffc_w"] / 2, lcd.DSI_Y + V["ffc_w"] / 2
        c = ec.box(b, CX0, CX1, 138.2, AY - cg.RHO - 0.3, zc - 0.3, zc + 0.3, b + "_clamped", None)
        c.append(g.add(b, CX0, CX1, 124.0, 138.6, zc - 0.3, zr + t, b + "_rise"))          # up behind the LCD
        c.append(g.add(b, CX0, CX1, fy1 - 0.5, 124.5, zr, zr + t, b + "_run"))
        c.append(g.add(b, CX0, CX1, fy0, fy1, zr, zr + 2 * t, b + "_fold"))                # second 45 degree fold (static)
        c.append(g.add(b, lcd.DSI_X - t / 2, CX0 + 0.5, fy0, fy1, zr, zr + t, b + "_cross"))
        c.append(g.add(b, lcd.DSI_X - t / 2, lcd.DSI_X + t / 2, fy0, fy1, lcd.ZP + 5.6, zr + t, b + "_drop"))
        return c
    ec.PROX["PROXY_ffc_lid"] = lid_run
    ec.COL["PROXY_ffc_lid"] = "#e8e8e8"
    ec.LIDSET.append("PROXY_ffc_lid")


def build():
    base_side()
    zc = lid_side()
    former()
    proxies(zc)
    ec.DROP.add("PROXY_dsi_ribbon")


FLEX_BODIES = [f"PROXY_ffc_flex_{a:03d}" for a in FLEX_ANGLES]
