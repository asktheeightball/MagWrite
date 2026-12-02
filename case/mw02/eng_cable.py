"""Display cable and control wires through the hinge (finding B03). Geometry maths is in eng_cable_geom.py.

Since 2026-12-02 the second ("auxiliary") flat cable and its two breakout boards are gone: the controls are wired with
plain jumper wires, about ten of them side by side on top of the display cable. Wherever this file says "auxiliary" or
"both cables" below, read "the control wires"; the stand-in bodies still show them as a second thin sheet.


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
ZLAY = g.DECK_Z1 + 0.02                # underside of the cables where they lie on the deck
# the guide's exit hangs from the hinge axis and the cables lie on the deck: the deck must follow the parting plane, or the
# ramp between them, the name plate's hood and the clamp rib all change. 3.98 is the checked value (deck 10 below the parting plane).
assert abs((ZCAB - ZLAY) - 3.98) < 1e-6, ("deck_z must stay 10 below the parting plane", ZCAB - ZLAY)
CLAMP_Y = (150.0, 156.0)               # where the name plate's rib presses the pair onto the deck: the base-side strain relief
RAMP_Y = (156.5, 164.5)                # between base_rail and the clamp the pair comes down from the guide's height to the deck
DSI_X = g.PX1 - 3.05                   # the Pi's DSI connector (top entry), and the cable's width along Y there
DSI_Y = (g.PY1 - V["pi_dsi_y"] - V["ffc_w"] / 2, g.PY1 - V["pi_dsi_y"] + V["ffc_w"] / 2)
WIRE_T = 1.5                           # the control wires (jumper wires, side by side on top of the display cable): thickest allowed
CLAMP_GAP = V["ffc_t"] + WIRE_T - 0.3  # under the name plate's rib: display cable plus wires, squeezed a little
GPIO_DROP = 60.0                       # from the deck opening down and along to the Pi's GPIO header (allowance, not a route)
assert V["ffc_slot"] >= V["ffc_t"] + WIRE_T + 0.5, "the hinge guide's slot takes the display cable and the wires"
WEDGE_SLOPE = math.tan(math.radians(5.0))
FLARE = 0.8                            # chamfer on each lip of the guide's slot
FLEX_R0 = 2.0 + FLARE + 0.3            # the flexing span's stand-in starts here (from the axis): just past the flare
FLEX_R1 = (AY - (g.LY1 - 14.0)) / abs(cg.u(cg.PHI_L)[0]) - 0.3     # and ends just short of the clamp seat's mouth in the chamber


def _abs(pts):
    return [(round(AY + y, 4), round(AZ + z, 4)) for y, z in pts]


def _prism(body, pts, x0, x1, name, op):
    return g.yz_prism(body, _abs(pts), x0, x1 - x0, name, op)


def _flare(lip, side):
    """The triangle that takes FLARE off one lip of the guide's slot, in the hinge-axis frame. lip: the lip's corner.
    side: +1 for the rear lip, -1 for the front one. Two of its corners are FLARE down the slot wall and FLARE along
    the lip's end face; the third stands 0.3 outside the corner so the cut does not end on the faces it removes."""
    d = cg.u(cg.PHI_B)                              # the slot's direction at its mouth
    n = (d[1], -d[0])                               # across the slot, toward the rear
    return [(lip[0] - FLARE * d[0], lip[1] - FLARE * d[1]),
            (lip[0] + 0.3 * d[0] - side * 0.3 * n[0], lip[1] + 0.3 * d[1] - side * 0.3 * n[1]),
            (lip[0] + side * FLARE * n[0], lip[1] + side * FLARE * n[1])]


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
    # flare the slot's mouth: the cable leaves the guide over a chamfer on each lip, not over a printed corner
    # (cut as a triangular prism: the kernel's chamfer could not resolve the corners where the lip meets the cheeks)
    lip_r = cg.offset_line(line, HALF_SLOT)[0]
    ec.cut("base_rail", _prism("base_rail", _flare(lip_r, 1), SLX0 - 0.3, SLX1 + 0.3, "ffc_lip_flare_rear", "cut"))
    inner = [q for q in cg.offset_line(line, -HALF_SLOT) if q[0] >= YF]
    face = cg.offset_line(line, -HALF_POST)
    k = next(i for i, q in enumerate(face) if q[1] < ZT)                   # where the blade's front face meets the rail top
    (ya, za), (yb, zb) = face[k - 1], face[k]
    cross = (ya + (yb - ya) * (za - ZT) / (za - zb), ZT)
    poly = inner + [(YF, z0), (YF, ZT), cross] + face[:k][::-1]

    def make():
        c = _prism("ffc_cover", poly, SLX0 + 0.15, SLX1 - 0.15, "ffc_cover_blank", "new")
        c += _prism("ffc_cover", _flare(poly[0], -1), SLX0 - 0.4, SLX1 + 0.4, "ffc_lip_flare_front", "cut")
        for i, (a, e) in enumerate(((SLX0 - EAR, SLX0 + 0.3), (SLX1 - 0.3, SLX1 + EAR))):
            c.append(g.add("ffc_cover", a, e, AY + YF, AY + EAR_Y1, AZ + z0, AZ + ZT, f"ffc_cover_ear{i+1}"))
        return c
    ec.NEW["ffc_cover"] = make
    ec.COL["ffc_cover"] = g.CHAR
    for i, x in enumerate((SLX0 - EAR / 2, SLX1 + EAR / 2)):
        ec.joint_p(f"ffccover{i+1}", [x, AY + (YF + EAR_Y1) / 2, AZ + ZT], "-Z", ["ffc_cover"], "base_rail", ZT - z0, 10.0, step="cables",
                   note="cable guide cover to base_rail; fitted before the lid goes on its hinge", extra=1.5)   # the pilot runs out of the rail's underside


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
    # The printed wedge is not built any more (owner, 2026-12-01: fewer parts). The seat stays as the cable's way from the
    # chamber into the display cavity; the cable is held just inside the cavity by a strip of tape on the lid's inner back
    # wall. To bring the wedge back, register clamp in ec.NEW, ec.COL and ec.LIDSET again.
    del clamp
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
        span = [q for q in cg.free_span(a) if FLEX_R0 <= math.hypot(*q) <= FLEX_R1]      # between the lips' flare and the mouth of the clamp seat
        pts = cg.offset_polygon(span[::3] + ([span[-1]] if (len(span) - 1) % 3 else []), T2 / 2)
        ec.PROX[b] = (lambda b=b, pts=pts: _sheet(b, pts, b + "_blank"))
        ec.COL[b] = "#e8e8e8"
    line = cg.guide_centreline()
    z0, z1 = ZCAB - T2 / 2, ZCAB + T2 / 2
    zm = ZCAB

    t1 = V["ffc_t"]
    f0, f1, f2 = ZLAY, ZLAY + t1, ZLAY + T2                              # on the deck: display cable below, auxiliary above

    def base_run():
        b = "PROXY_ffc_base"
        c = _sheet(b, cg.offset_polygon(line[2:], T2 / 2), b + "_guide")
        c.append(g.add(b, CX0, CX1, RAMP_Y[1] - 0.3, AY + YF + 0.5, z0, z1, b + "_exit"))               # out of base_rail's front face
        ramp = [(RAMP_Y[1], z1), (RAMP_Y[0], f2), (RAMP_Y[0], f0), (RAMP_Y[1], z0)]                     # down to the deck (two gentle bends in reality)
        c += g.yz_prism(b, [(round(p, 4), round(q, 4)) for p, q in ramp], CX0, CX1 - CX0, b + "_ramp", "join")
        c.append(g.add(b, CX0, CX1, CLAMP_Y[0] - 0.5, RAMP_Y[0] + 0.5, f0, f2, b + "_clamped"))         # both cables flat, under the rib
        c.append(g.add(b, CX0, CX1, DSI_Y[0], CLAMP_Y[0], f0, f1, b + "_dsi_run"))                      # display cable: on forward
        c.append(g.add(b, CX0, CX1, DSI_Y[0], DSI_Y[1], f1 - 0.02, f2, b + "_dsi_fold"))                # 45 deg fold, turns left
        c.append(g.add(b, DSI_X - 0.15, CX0 + 0.5, DSI_Y[0], DSI_Y[1], f0, f1, b + "_dsi_cross"))
        c.append(g.add(b, DSI_X - 0.15, DSI_X + 0.15, DSI_Y[0], DSI_Y[1], g.PZ1 + 5.6, f0 + 0.05, b + "_dsi_drop"))   # down into the Pi's connector
        # the control wires leave the clamp with the display cable and go down the same deck opening to the GPIO header (not drawn)
        return c
    ec.PROX["PROXY_ffc_base"] = base_run
    ec.COL["PROXY_ffc_base"] = "#e8e8e8"

    def lid_run():
        import eng_lcd as lcd                       # the DSI socket is on the LCD's rear; its position is an estimate
        b = "PROXY_ffc_lid"
        zr = lcd.ZT + lcd.BAR_T + 0.6               # the cable runs just behind the plane the old carrier bars occupied
        fy0, fy1 = lcd.DSI_Y - V["ffc_w"] / 2, lcd.DSI_Y + V["ffc_w"] / 2
        c = ec.box(b, CX0, CX1, 138.2, g.LY1 - 14.0, zc - T2 / 2, zc + T2 / 2, b + "_clamped", None)        # through the wedge and the seat, to the chamber
        c.append(g.add(b, CX0, CX1, 124.0, 138.6, zc - 0.3, zr + T2, b + "_rise"))         # up behind the LCD
        c.append(g.add(b, CX0, CX1, fy1 - 0.5, 124.5, zr, zr + T2, b + "_run"))
        c.append(g.add(b, CX0, CX1, fy0, fy1, zr, zr + 2 * T2, b + "_fold"))               # second 45 degree fold (static)
        c.append(g.add(b, lcd.DSI_X - T2 / 2, CX0 + 0.5, fy0, fy1, zr, zr + T2, b + "_cross"))
        c.append(g.add(b, lcd.DSI_X - T2 / 2, lcd.DSI_X + T2 / 2, fy0, fy1, lcd.ZP + 5.6, zr + T2, b + "_drop"))
        return c
    ec.PROX["PROXY_ffc_lid"] = lid_run
    ec.COL["PROXY_ffc_lid"] = "#e8e8e8"
    ec.LIDSET.append("PROXY_ffc_lid")


def lengths():
    """Cable lengths along the designed route, mm. `mark_*` is where the hinge-side end of the lid's wedge clamp falls,
    measured along the cable from the edge of the stiffener at its base end; it sets the free length across the hinge."""
    import eng_ctrl as ctrl
    import eng_lcd as lcd
    r = 5.0                                                     # static bend radius allowed for at each right-angle turn
    h0 = math.radians(cg.PHI_B + 180.0)
    l0 = (-V["ffc_exit_z"] - V["ffc_guide_r"] * (math.cos(h0) + 1.0)) / -math.sin(h0)
    arc = (h0 - math.pi) * V["ffc_guide_r"]
    cyc = math.cos(h0) * l0 + V["ffc_guide_r"] * math.sin(h0)   # where the guide's level run meets its bend, relative to the axis
    guide = (cyc - YF) + arc + l0
    ramp = math.hypot(RAMP_Y[1] - RAMP_Y[0], ZCAB - (ZLAY + T2 / 2))
    hinge = guide + cg.CABLE                                    # base_rail's front face to the lid clamp
    xm, zc = (CX0 + CX1) / 2, AZ + cg.RHO * cg.u(cg.PHI_L)[1]
    clamp_y = AY + cg.RHO * cg.u(cg.PHI_L)[0]
    # display cable, base end: up out of the Pi's socket, over, along the deck, up the ramp, to base_rail
    dsi_base = (ZLAY - (g.PZ1 + 5.5) - r) + math.pi / 2 * r + (xm - DSI_X - r) + (RAMP_Y[0] - sum(DSI_Y) / 2) + ramp + (AY + YF - RAMP_Y[1])
    zr = lcd.ZT + lcd.BAR_T + 0.6
    dsi_lid = (clamp_y - 138.2) + (zr - zc) + (138.2 - lcd.DSI_Y) + (xm - lcd.DSI_X) + (zr - (lcd.ZP + 5.5))
    aux_base = dsi_base + GPIO_DROP                              # the wires follow the display cable, then go on to the GPIO header
    zra = zr + 1.2
    aux_lid = (clamp_y - 138.2) + (zra - zc) + (138.2 - 123.5) + (ctrl.SX - 9.5 - xm)
    ins = 5.0                                                   # contacts inside each socket
    mouth = clamp_y - 139.0                                     # from the clamp point on to the seat's mouth in the display cavity: the visible reference
    return dict(free_span=round(cg.CABLE, 2), guide=round(guide, 1),
                display=dict(mark_at_seat_mouth=round(dsi_base + hinge + mouth, 0), base_side=round(dsi_base, 1), lid_side=round(dsi_lid, 1),
                             route_total=round(dsi_base + hinge + dsi_lid + 2 * ins, 0), cable_to_buy=300),
                auxiliary=dict(mark_at_seat_mouth=round(aux_base + hinge + mouth, 0), base_side=round(aux_base, 1), lid_side=round(aux_lid, 1),
                               route_total=round(aux_base + hinge + aux_lid + 2 * ins, 0), cable_to_buy=10 * round((aux_base + hinge + aux_lid + 60.0) / 10)))


def build():
    base_side()
    zc = lid_side()
    proxies(zc)
    ec.DROP.add("PROXY_dsi_ribbon")


FLEX_BODIES = [f"PROXY_ffc_flex_{a:03d}" for a in FLEX_ANGLES]
