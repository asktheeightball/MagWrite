"""Main hinge (finding B05): bolt pivots, printed detents, the ear and spine fixings, and the opening stop.

Nothing is bought but two M5 x 25 socket cap screws with flange nuts and M3 screws. Per side, from the outer face inward:
  cap head (in a counterbore of the outer tower leaf) | leaf | EAR | leaf | captive flange nut
The screw is the pivot. Tightening it squeezes the two faces of the ear and sets the drag, but drag is not what
holds the lid: a printed pawl under each ribbed barrel drops into notches at the shut position, at three
viewing angles and at the stop. A pawl is unloaded whenever it sits in a notch, so nothing creeps while the
lid is parked. At open_angle the lid also rests on the stop rib under its own weight.
"""
import math

import eng_common as ec
import generate as g
from registry import V

AY, AZ, W, E = g.AY, g.AZ, g.W, g.E
CB = V["m5_cap_h"] + 0.25                                              # counterbore depth: the socket cap head sits just below the face
UNDER_HEAD = V["hinge_leaf_out"] - CB                                 # plastic left under the head (6.0 with the old button head)
assert UNDER_HEAD >= 3.5 and V["m5_cbore_d"] >= V["m5_cap_d"] + 1.0, "outer leaf: plastic under the cap head, and room round it"
NUT_X = g.TL - (V["m5_nut_h"] + 0.4)                                  # nut pocket floor, measured from the outer face
R = V["hinge_r"]
ZT = (g.ZC - 1.0) - AZ                                                # base_rail's top face, relative to the axis
DET_ANGLES = (0.0, V["det_a1"], V["det_a2"], V["det_a3"], V["open_angle"])
LIFT, FLANK = V["det_lift"], math.tan(math.radians(90.0 - V["det_flank"]))   # flank run per unit rise
TIP_HW = 0.45                                                         # half width of the pawl tip's flat
PAWL_T, PAWL_HW = V["det_t"], V["det_w"] / 2
PAWLS = {"l": dict(tip=g.BARREL_X0 + 26.0, s=1), "r": dict(tip=W - g.BARREL_X0 - 26.0, s=-1)}   # tip centre X: under the fourth ring


def _side(nm):
    """Outer-face X, inward axis, and a function mapping 'distance in from the outer face' to X."""
    if nm == "l":
        return 0.0, "+X", (lambda d: d)
    return W, "-X", (lambda d: W - d)


def stack(nm):
    xo, ax, X = _side(nm)
    # counterbore for the head; pocket that stops the nut turning (flats against its side walls)
    ec.cut("base", ec.cyl("base", [xo, AY, AZ], ax, V["m5_cbore_d"], CB, f"hinge_{nm}_counterbore"))
    x0, x1 = sorted((X(NUT_X), X(g.TL + E)))
    af = V["m5_nut_af"] + 0.3
    ec.cut("base", ec.box("base", x0, x1, AY - af / 2, AY + af / 2, AZ - 4.9, AZ + 4.9, f"hinge_{nm}_nut_pocket"))
    # the nut is a flange nut, hex end first: a round recess at the pocket's mouth takes its flange
    ec.cut("base", ec.cyl("base", [X(g.TL - 1.5), AY, AZ], ax, V["m5_flange_d"] + 0.6, 1.5 + E, f"hinge_{nm}_flange_recess"))
    b = f"HW_hinge_scr_{nm}"
    ec.PROX[b] = lambda: (ec.cyl(b, [X(CB - V["m5_cap_h"]), AY, AZ], ax, V["m5_cap_d"], V["m5_cap_h"], b + "_head", None)
                          + [g.cyl(b, *ec._cylargs([X(CB - E), AY, AZ], ax, 5.0, V["m5_len"] + E), b + "_shank", "join")])
    n = f"HW_hinge_nut_{nm}"
    nx = sorted((X(NUT_X + 0.2), X(NUT_X + 0.2 + V["m5_nut_h"])))
    ec.PROX[n] = lambda: (ec.box(n, nx[0], nx[1], AY - 4.0, AY + 4.0, AZ - 4.6, AZ + 4.6, n + "_blank", None)
                          + [g.cyl(n, [nx[0] - E, AY, AZ], 5.0, V["m5_nut_h"] + 2 * E, "X", n + "_bore", "cut")])
    for h in (b, n):
        ec.COL[h] = ec.STEEL
    ec.FAST.append(dict(id=f"hinge_{nm}", type="N", size="M5", length=V["m5_len"], head="cap", insert="M5 flange nut", pos=[xo, AY, AZ],
                        axis=ax, through=["base", f"hinge_ear_{nm}"], into=n, engage=V["m5_nut_h"], step="clamshell",
                        note="hinge pivot; tighten until the lid moves with a light drag, no further. The nut does not lock: check it now and then"))


EAR_SINK = 4.0


def ear_screws(nm):
    xo, ax, X = _side(nm)
    lid = "lid_display" if nm == "l" else "lid_audio"
    grip = V["hinge_leaf_out"] + V["ear_t"] + 2 * V["ear_gap"]          # ear pocket's inner wall
    for i, y in enumerate((g.LY1 - 10.5, g.LY1 - 3.5)):
        # M3 x 16: the head sits EAR_SINK down a counterbore in the lid's side, so the thread beyond the ear is what the x 20 had
        ec.cut(lid, ec.cyl(lid, [X(-E), y, g.ZC + 10.0], ax, 6.6, EAR_SINK + E, f"fear_{nm}{i+1}_counterbore"))
        ec.joint_p(f"ear_{nm}{i+1}", [X(EAR_SINK), y, g.ZC + 10.0], ax, [lid, f"hinge_ear_{nm}"], lid, grip - EAR_SINK, 16.0, lid=True,
                   step="clamshell", note="pins the hinge ear in its pocket; loaded in shear")


def spine_screws():
    """M3 along +Y from inside the lid cavities into the spine and barrel webs."""
    z = g.ZC + 10.0
    # two stock lengths only: M3 x 16 at the bottom of a counterbore on the display side, M3 x 10 through the thin wall of the plug well
    plan = [("sp1", 34.0, "hinge_barrel_l", 139.0, 18.0, 16.0), ("sp2", 62.0, "hinge_barrel_l", 139.0, 18.0, 16.0),
            ("sp3", 130.0, "lid_spine", 139.0, 18.0, 16.0), ("sp4", g.SX, "lid_spine", 141.0, 16.0, 16.0),
            ("sp5", 212.0, "lid_spine", g.BAY_Y1 + 18.0, 0.0, 10.0), ("sp6", 240.0, "hinge_barrel_r", g.BAY_Y1 + 18.0, 0.0, 10.0),
            ("sp7", 262.0, "hinge_barrel_r", g.BAY_Y1 + 18.0, 0.0, 10.0)]
    for fid, x, part, yface, cbore, length in plan:
        lid = "lid_display" if x < g.LS else "lid_audio"
        seat = yface + cbore                                           # head seat, at the bottom of a counterbore
        if cbore:
            ec.cut(lid, ec.cyl(lid, [x, yface - E, z], "+Y", 6.5, cbore + E, f"f{fid}_counterbore"))
        ec.joint_p(fid, [x, seat, z], "+Y", [lid], part, g.LY1 - seat, length, lid=True, step="lid",
                   note="spine or barrel web to the lid heel")


def _open_to_closed(y, z, angle=None):
    """A point given relative to the hinge axis with the lid at `angle` (default: on its stop), in the closed model frame."""
    t = math.radians(V["open_angle"] if angle is None else angle)
    return (AY + y * math.cos(t) - z * math.sin(t), AZ + y * math.sin(t) + z * math.cos(t))


def stop_rib(body, x0, x1, gap, name):
    """Rib that lands flat on base_rail's top at open_angle. Drawn in the open position, turned back to closed."""
    zs = ZT + gap
    y0, y1 = V["stop_y0"], V["stop_y1"]
    pts = [_open_to_closed(y0, zs), _open_to_closed(y1, zs), _open_to_closed(y1, -2.0), _open_to_closed(y0, -5.0)]
    ec.join(body, g.yz_prism(body, [(round(a, 4), round(b, 4)) for a, b in pts], x0, x1 - x0, name, "join"))


def detents():
    """Notches in one ring of each ribbed barrel, and a printed pawl in base_rail under it."""
    r_bot = R - LIFT - 0.1                                            # notch floor: 0.1 clear of the seated tip
    hw_bot = TIP_HW + 0.1
    for nm, d in PAWLS.items():
        barrel, pawl, s, xt = f"hinge_barrel_{nm}", f"hinge_pawl_{nm}", d["s"], d["tip"]
        for k, a in enumerate(DET_ANGLES):
            # the tip stands straight below the axis; drawn there with the lid at angle a, then turned back to closed
            prof = [(-(hw_bot + (R + 0.3 - r_bot) * FLANK), -(R + 0.3)), (hw_bot + (R + 0.3 - r_bot) * FLANK, -(R + 0.3)),
                    (hw_bot, -r_bot), (-hw_bot, -r_bot)]
            pts = [_open_to_closed(y, z, a) for y, z in prof]
            ec.cut(barrel, g.yz_prism(barrel, [(round(p, 4), round(q, 4)) for p, q in pts], xt - 2.1, 4.2, f"{barrel}_notch{k+1}", "cut"))
        # pawl: a flat bar, flush with the rail's top; root screwed down, finger free over a relief, tip under the ring
        root0, root1 = sorted((xt + s * V["det_l"], xt + s * (V["det_l"] + 12.0)))
        fin0, fin1 = sorted((xt - s * 1.7, xt + s * V["det_l"]))
        zb = ZT - PAWL_T                                              # pawl underside, relative to the axis

        def make(pawl=pawl, root0=root0, root1=root1, fin0=fin0, fin1=fin1, xt=xt):
            c = ec.box(pawl, root0, root1, AY - PAWL_HW, AY + PAWL_HW, AZ + zb, AZ + ZT, pawl + "_root", None)
            a, b = (fin0, fin1 + 0.5) if root0 >= fin1 - 1e-6 else (fin0 - 0.5, fin1)      # 0.5 into the root, exact at the tip end
            c.append(g.add(pawl, a, b, AY - PAWL_HW, AY + PAWL_HW, AZ + zb, AZ + ZT, pawl + "_finger"))
            hwp = TIP_HW + (LIFT + 0.05) * FLANK                      # tip half width where it meets its pedestal
            c.append(g.add(pawl, xt - 1.7, xt + 1.7, AY - hwp, AY + hwp, AZ + ZT - 0.5, AZ - R - 0.03, pawl + "_pedestal"))
            tip = [(AY - hwp, AZ - R - 0.05), (AY + hwp, AZ - R - 0.05), (AY + TIP_HW, AZ - R + LIFT), (AY - TIP_HW, AZ - R + LIFT)]   # flanks at det_flank exactly
            c += g.yz_prism(pawl, [(round(p, 4), round(q, 4)) for p, q in tip], xt - 1.7, 3.4, pawl + "_tip", "join")
            return c
        ec.NEW[pawl] = make
        ec.COL[pawl] = g.CHAR
        x0, x1 = min(root0, fin0) - 0.15, max(root1, fin1) + 0.15
        ec.cut("base_rail", ec.box("base_rail", x0, x1, AY - PAWL_HW - 0.2, AY + PAWL_HW + 0.2, AZ + zb, AZ + ZT + E, f"pawl_pocket_{nm}"))
        ec.cut("base_rail", ec.box("base_rail", min(fin0, fin1) - 0.15, max(fin0, fin1), AY - PAWL_HW - 0.2, AY + PAWL_HW + 0.2,
                                   AZ + zb - 1.0, AZ + zb + E, f"pawl_relief_{nm}"))
        ec.joint_p(f"pawl_{nm}", [(root0 + root1) / 2, AY, AZ + ZT], "-Z", [pawl], "base_rail", PAWL_T, 10.0, step="base",
                   note="detent pawl root to base_rail; the pawl is a wear part", extra=1.5)      # the pilot runs out of the rail's underside


def pawl_numbers(mu=None, e=None):
    """Tip force, holding torque and bending stress of the detent pawls (both together)."""
    mu = V["hinge_mu"] if mu is None else mu
    e = V["print_E"] if e is None else e
    i = V["det_w"] * PAWL_T ** 3 / 12
    k = 3 * e * i / V["det_l"] ** 3                                   # N/mm at the tip
    f = k * LIFT
    ramp = math.radians(V["det_flank"]) + math.atan(mu)
    torque = 2 * f * R * math.tan(ramp) / 1000.0                      # N.m, two pawls
    stress = 6 * f * V["det_l"] / (V["det_w"] * PAWL_T ** 2)
    return dict(k=round(k, 1), tip_force=round(f, 1), hold_torque=round(torque, 3), stress=round(stress, 1),
                strain_pct=round(100 * stress / e, 2))


SOLID_X0 = g.RW1 + 64.0 + 4.0        # base_rail sits on the solid rear wall from here rightward (past the POWER/AUX groove)


def build():
    for nm in ("l", "r"):
        stack(nm)
        ear_screws(nm)
    spine_screws()
    stop_rib("lid_spine", SOLID_X0, W - 70.2, 0.0, "stop_rib_spine")
    stop_rib("hinge_barrel_r", W - 70.0 + 2.0, W - g.BARREL_X0 - 2.0, 0.0, "stop_rib_barrel_r")
    stop_rib("hinge_barrel_l", g.BARREL_X0 + 1.0, g.RW0 - 4.0, 0.2, "stop_rib_barrel_l")   # backup: lands 0.2 mm later
    detents()
    ec.DROP.update({"PROXY_hinge_l", "PROXY_hinge_r"})
    assert V["stop_y0"] > PAWL_HW + 0.2, "the stop ribs must land behind the pawl pockets"


STOP_AREA = (V["stop_y1"] - V["stop_y0"]) * ((W - 70.2 - SOLID_X0) + (W - g.BARREL_X0 - 2.0 - (W - 70.0 + 2.0)))
STOP_ARM = (V["stop_y0"] + V["stop_y1"]) / 2
