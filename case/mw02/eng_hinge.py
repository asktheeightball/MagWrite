"""Main hinge (finding B05): the clamped friction stack, the ear and spine fixings, and the opening stop.

Per side, from the outer face inward:
  button head | washer | disc springs (in a counterbore of the outer tower leaf) | leaf | EAR | leaf | captive nyloc nut
The two faces of the ear are the only friction faces in the clamp path.
"""
import math

import eng_common as ec
import generate as g
from registry import V

AY, AZ, W, E = g.AY, g.AZ, g.W, g.E
CB = V["m5_btn_h"] + V["m5_washer_t"] + V["dsp_n"] * V["dsp_h"]        # counterbore depth: head, washer, free springs
assert abs(CB - (V["hinge_leaf_out"] - V["hinge_under_head"])) < 1e-6, "outer leaf = counterbore + plastic under the springs"
NUT_X = g.TL - (V["m5_nut_h"] + 0.4)                                  # nut pocket floor, measured from the outer face


def _side(nm):
    """Outer-face X, inward axis, and a function mapping 'distance in from the outer face' to X."""
    if nm == "l":
        return 0.0, "+X", (lambda d: d)
    return W, "-X", (lambda d: W - d)


def stack(nm):
    xo, ax, X = _side(nm)
    # counterbore for head, washer and springs; pocket that stops the nut turning (flats against its side walls)
    ec.cut("base", ec.cyl("base", [xo, AY, AZ], ax, V["m5_washer_d"] + 0.6, CB, f"hinge_{nm}_counterbore"))
    x0, x1 = sorted((X(NUT_X), X(g.TL + E)))
    af = V["m5_nut_af"] + 0.3
    ec.cut("base", ec.box("base", x0, x1, AY - af / 2, AY + af / 2, AZ - 4.9, AZ + 4.9, f"hinge_{nm}_nut_pocket"))
    # hardware
    b = f"HW_hinge_scr_{nm}"
    ec.PROX[b] = lambda: (ec.cyl(b, [xo, AY, AZ], ax, V["m5_btn_d"], V["m5_btn_h"], b + "_head", None)
                          + [g.cyl(b, *ec._cylargs([X(V["m5_btn_h"]), AY, AZ], ax, 5.0, V["m5_len"]), b + "_shank", "join")])
    s = f"HW_hinge_springs_{nm}"
    ec.PROX[s] = lambda: (ec.cyl(s, [X(V["m5_btn_h"]), AY, AZ], ax, V["m5_washer_d"], CB - V["m5_btn_h"], s + "_blank", None)
                          + [g.cyl(s, *ec._cylargs([X(V["m5_btn_h"] - E), AY, AZ], ax, 5.0, CB), s + "_bore", "cut")])
    n = f"HW_hinge_nut_{nm}"
    nx = sorted((X(NUT_X + 0.2), X(NUT_X + 0.2 + V["m5_nut_h"])))
    ec.PROX[n] = lambda: (ec.box(n, nx[0], nx[1], AY - 4.0, AY + 4.0, AZ - 4.6, AZ + 4.6, n + "_blank", None)
                          + [g.cyl(n, [nx[0] - E, AY, AZ], 5.0, V["m5_nut_h"] + 2 * E, "X", n + "_bore", "cut")])
    for h in (b, s, n):
        ec.COL[h] = ec.STEEL


def ear_screws(nm):
    xo, ax, X = _side(nm)
    lid = "lid_display" if nm == "l" else "lid_audio"
    grip = V["hinge_leaf_out"] + V["ear_t"] + 2 * V["ear_gap"]          # ear pocket's inner wall
    for i, y in enumerate((g.LY1 - 10.5, g.LY1 - 3.5)):
        ec.joint_a(f"ear_{nm}{i+1}", [xo, y, g.ZC + 10.0], ax, [lid, f"hinge_ear_{nm}"], lid, grip, 20.0, lid=True,
                   step="clamshell", note="fixes the hinge ear in its pocket; takes the friction torque in shear")


def spine_screws():
    """M3 along +Y from inside the lid cavities into inserts in the spine and barrel webs."""
    z = g.ZC + 10.0
    plan = [("sp1", 34.0, "hinge_barrel_l", 139.0, 14.0, 16.0), ("sp2", 62.0, "hinge_barrel_l", 139.0, 14.0, 16.0),
            ("sp3", 130.0, "lid_spine", 139.0, 14.0, 16.0), ("sp4", g.SX, "lid_spine", 141.0, 12.0, 16.0),
            ("sp5", 212.0, "lid_spine", g.BAY_Y1 + 18.0, 0.0, 8.0), ("sp6", 240.0, "hinge_barrel_r", g.BAY_Y1 + 18.0, 0.0, 8.0),
            ("sp7", 262.0, "hinge_barrel_r", g.BAY_Y1 + 18.0, 0.0, 8.0)]
    for fid, x, part, yface, cbore, length in plan:
        lid = "lid_display" if x < g.LS else "lid_audio"
        seat = yface + cbore                                           # head seat, at the bottom of a counterbore
        if cbore:
            ec.cut(lid, ec.cyl(lid, [x, yface - E, z], "+Y", 6.5, cbore + E, f"f{fid}_counterbore"))
        ec.joint_a(fid, [x, seat, z], "+Y", [lid], part, g.LY1 - seat, length, head="btn", lid=True, step="lid",
                   note="spine or barrel web to the lid heel")


def _open_to_closed(y, z):
    """A point given relative to the hinge axis with the lid on its stop, returned in the closed model frame."""
    t = math.radians(V["open_angle"])
    return (AY + y * math.cos(t) - z * math.sin(t), AZ + y * math.sin(t) + z * math.cos(t))


def stop_rib(body, x0, x1, gap, name):
    """Rib that lands flat on base_rail's top at open_angle. Drawn in the open position, turned back to closed."""
    zs = (g.ZC - 1.0) - AZ + gap                                      # base_rail top, relative to the axis
    y0, y1 = V["stop_y0"], V["stop_y1"]
    pts = [_open_to_closed(y0, zs), _open_to_closed(y1, zs), _open_to_closed(y1, -2.0), _open_to_closed(y0, -5.0)]
    ec.join(body, g.yz_prism(body, [(round(a, 4), round(b, 4)) for a, b in pts], x0, x1 - x0, name, "join"))


SOLID_X0 = g.RW1 + 64.0 + 4.0        # base_rail sits on the solid rear wall from here rightward (past the POWER/AUX groove)


def build():
    for nm in ("l", "r"):
        stack(nm)
        ear_screws(nm)
    spine_screws()
    stop_rib("lid_spine", SOLID_X0, W - 70.2, 0.0, "stop_rib_spine")
    stop_rib("hinge_barrel_r", W - 70.0 + 2.0, W - g.BARREL_X0 - 2.0, 0.0, "stop_rib_barrel_r")
    stop_rib("hinge_barrel_l", g.BARREL_X0 + 1.0, g.RW0 - 4.0, 0.2, "stop_rib_barrel_l")   # backup: lands 0.2 mm later
    ec.DROP.update({"PROXY_hinge_l", "PROXY_hinge_r"})


STOP_AREA = (V["stop_y1"] - V["stop_y0"]) * ((W - 70.2 - SOLID_X0) + (W - g.BARREL_X0 - 2.0 - (W - 70.0 + 2.0)))
STOP_ARM = (V["stop_y0"] + V["stop_y1"]) / 2
