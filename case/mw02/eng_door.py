"""Audio door (finding B01): a real hinge, a window that is trapped mechanically, and a sliding latch.

Nothing is bought. The door is one printed frame: a front lip the window sheet rests against, and four corner
straps behind it. The window is printed in translucent filament and is bowed in under the straps from the
inside, like a photograph into corner mounts, so it can be changed without tools. The hinge pin is a length of
1.75 mm filament pushed in from the lid's front edge. The lid carries the stationary knuckles, so the hinge
loads go straight into the shell.

Door stack, outside to inside (4 mm):  front lip 1.2 | window sheet 2.0 | corner straps 0.8.
"""
import eng_common as ec
import generate as g
from registry import V

E, ZC = g.E, g.ZC
X0, X1, Y0, Y1 = g.DOOR_X0, g.DOOR_X1, g.DOOR_Y0, g.DOOR_Y1
ZF = ZC + 0.5                                   # door's outer face
ZR = ZF + V["door_ring_t"]                      # front lip / sheet plane
ZS = ZR + V["door_win_t"]                       # sheet / strap plane
ZK = ZF + V["door_t"]                           # door's inner face = bay front plane
assert abs(ZK - g.BAY_Z0) < 1e-6
RAIL = V["door_rail"]
OV = 1.5                                        # sheet under the front lip, each side
XP, ZP = X1 + V["door_axis_off"], ZF + V["door_t"] / 2          # hinge axis
KR = V["door_knuckle_d"] / 2
BORE = V["door_pin_bore"]
PIVOT = [XP, 0.0, ZP]
SIGN = -1                                       # rotation about +Y that swings the free edge out
OPEN = 90.0                                     # design opening; the leaf's edge meets the recess wall at about 100
LID_K = [(Y0 + 0.2, 20.0), (64.0, 89.0), (133.0, Y1 - 0.2)]      # stationary knuckles (on the lid)
DOOR_K = [(20.3, 63.7), (89.3, 132.7)]                           # moving knuckles (on the door)
DOOR_SET = ["audio_door", "door_window"]                         # everything that swings
PX0, PX1, PY0, PY1 = X0 + RAIL - OV - 0.1, X1 - RAIL + OV + 0.1, Y0 + RAIL - OV - 0.1, Y1 - RAIL + OV + 0.1   # sheet pocket
PADS = ((-28.0, -58.0), (28.0, -58.0), (-28.0, 58.0), (28.0, 58.0))   # bumps on the window that steady the player


def door():
    def frame():
        b = "audio_door"
        c = ec.box(b, X0, X1, Y0, Y1, ZF, ZK, "door_frame_blank", None)
        c.append(g.cut(b, X0 + RAIL, X1 - RAIL, Y0 + RAIL, Y1 - RAIL, ZF - E, ZK + E, "door_aperture"))
        c.append(g.cut(b, PX0, PX1, PY0, PY1, ZR, ZK + E, "door_sheet_pocket"))
        # corner straps: a square block in each pocket corner, cut back to a triangle. They print as bridges.
        leg = V["door_strap"]
        for i, (x, sx, y, sy) in enumerate(((PX0, 1, PY0, 1), (PX1, -1, PY0, 1), (PX0, 1, PY1, -1), (PX1, -1, PY1, -1))):
            xa, xb = sorted((x - sx * E, x + sx * leg))
            ya, yb = sorted((y - sy * E, y + sy * leg))
            c.append(g.add(b, xa, xb, ya, yb, ZS, ZK, f"door_strap{i+1}"))
            c.append(g.chamfer(b, [[x + sx * leg, y + sy * leg, (ZS + ZK) / 2]], leg - 0.4, f"door_strap{i+1}_cut"))
        for i, (a, e) in enumerate(DOOR_K):
            c.append(g.add(b, X1 - E, XP, a, e, ZR, ZK, f"door_knuckle_web{i+1}"))
            c.append(g.cyl(b, [XP, a, ZP], 2 * KR, e - a, "Y", f"door_knuckle{i+1}", "join"))
        for i, (a, e) in enumerate(LID_K):                      # the leaf steps back where the lid's knuckles stand
            c.append(g.cut(b, X1 - 2.4, X1 + E, a - 0.3, e + 0.3, ZF - E, ZK + E, f"door_knuckle_gap{i+1}"))
        c.append(g.cut(b, X1 - E, XP + KR + E, Y0 - E, Y1 + E, ZF - 1.0, ZF, "door_knuckle_flat"))      # nothing below the outer face: it is the print bed
        c.append(g.cyl(b, [XP, Y0 - E, ZP], BORE, Y1 - Y0 + 2 * E, "Y", "door_pin_bore", "cut"))
        c.append(g.cut(b, X0 - E, X0 + 1.8, 66.0, 84.0, ZF - E, ZR, "door_latch_step"))                 # the latch nose sits here, on the band's front face
        c.append(g.chamfer(b, [[X0, 75.0, ZK]], 1.6, "door_latch_leadin"))                                # shutting the door pushes the nose back
        return c

    def window():
        b = "door_window"
        c = ec.box(b, PX0 + 0.1, PX1 - 0.1, PY0 + 0.1, PY1 - 0.1, ZR + 0.02, ZS - 0.03, "door_window_blank", None)
        cx, cy = (g.BAY_X0 + g.BAY_X1) / 2, (g.BAY_Y0 + g.BAY_Y1) / 2
        for i, (dx, dy) in enumerate(PADS):
            c.append(g.add(b, cx + dx - 5, cx + dx + 5, cy + dy - 4, cy + dy + 4, ZS - 0.03 - E, ZK + 1.0, f"door_window_pad{i+1}"))
        return c
    ec.NEW.update({"audio_door": frame, "door_window": window})
    ec.COL.update({"audio_door": g.CHAR, "door_window": g.AMBER})
    ec.LIDSET.extend(DOOR_SET)


def hinge():
    for i, (a, e) in enumerate(LID_K):
        ec.join("lid_audio", g.cyl("lid_audio", [XP, a, ZP], 2 * KR, e - a, "Y", f"door_lid_knuckle{i+1}", "join"))
        ec.join("lid_audio", g.add("lid_audio", XP, g.FX1 + 1.0, a, e, ZP - 1.3, ZK + 0.2, f"door_lid_knuckle_web{i+1}"))
    # where the leaf's edge and the door's knuckles swing, the recess wall steps back; its far face stops the door at about 100 deg
    for i, (a, e) in enumerate(DOOR_K):
        ec.cut("lid_audio", ec.box("lid_audio", g.FX1 - E, XP + 2.35, a - 0.3, e + 0.3, ZC - E, ZK + 0.4, f"door_hinge_relief{i+1}"))
    ec.cut("lid_audio", ec.cyl("lid_audio", [XP, -E, ZP], "+Y", BORE, Y1 + E, "door_pin_bore_lid"))
    ec.cut("lid_audio", ec.box("lid_audio", XP - 1.5, XP + 3.5, -E, 2.5, ZP - 1.5, ZP + 1.5, "door_pin_hook_recess"))
    pin = ec.hw_cyl("door_pin", [XP, 0.5, ZP], "+Y", V["door_pin_d"], Y1 - 0.7, colour=g.CHAR, lid=True)
    ec.FAST.append(dict(id="door_pin", type="F", size="1.75 mm filament", length=round(Y1 - 0.7, 1), head="bent end", insert="-", pos=[XP, 0.5, ZP],
                        axis="+Y", through=["lid_audio", "audio_door"], into=pin, engage=0, step="audio",
                        note="door hinge pin: a length of printer filament pushed in from the lid's front edge; its end is bent over into a recess"))


def bezel():
    """Graphite surround of the door: latch stile on the strip side, rails top and bottom tucked into the far wall."""
    y0, y1 = g.FY0 + 0.3, g.FY1 - 0.3
    sx0, sx1 = g.DOOR_GAP_X + 0.1, X0 - 0.4

    def make():
        b = "door_bezel"
        c = ec.box(b, sx0, sx1, y0, y1, ZF, ZK, "bezel_stile", None)
        c.append(g.cut(b, sx0 + 0.8, sx1 + E, 60.5, 89.5, ZF - E, ZK + E, "bezel_latch_window"))
        c.append(g.add(b, sx1 - E, g.FX1 + 1.2, y0, Y0 - 0.2, ZF, ZK, "bezel_rail_top"))
        c.append(g.add(b, sx1 - E, g.FX1 + 1.2, Y1 + 0.2, y1, ZF, ZK, "bezel_rail_bottom"))
        c.append(g.cyl(b, [XP, y0 - E, ZP], BORE + 0.2, 3.5, "Y", "bezel_pin_pass", "cut"))
        return c
    ec.NEW["door_bezel"] = make
    ec.COL["door_bezel"] = g.CHAR
    ec.LIDSET.append("door_bezel")
    for i, (a, e) in enumerate(((y0, Y0 - 0.2), (Y1 + 0.2, y1))):         # sockets for the rail ends
        ec.cut("lid_audio", ec.box("lid_audio", g.FX1 - E, g.FX1 + 1.5, a - 0.15, e + 0.15, ZF - 0.15, ZK + 0.15, f"bezel_rail_socket{i+1}"))
    for i, y in enumerate((11.5, 141.5)):
        ec.joint_p(f"dbezel{i+1}", [(sx0 + sx1) / 2, y, ZF], "+Z", ["door_bezel"], "lid_audio", V["door_t"], 10.0,
                   lid=True, step="audio", note="door bezel stile to the lid")


def latch():
    """Sliding bolt with two printed flexure arms. Pull the orange pad toward the strip to free the door."""
    bx0, bx1 = g.DOOR_GAP_X + 3.7, X0 - 0.8             # bolt body, latched
    ax, az0, az1 = (bx0 + bx1) / 2, ZK + 0.2, ZK + 2.7   # arms run under the stile
    arm = V["latch_arm"]

    def make():
        b = "door_latch"
        c = ec.box(b, bx0, bx1, 61.0, 89.0, ZF - 0.3, az1, "latch_body", None)
        c.append(g.add(b, bx1 - E, X0 + 1.6, 66.4, 83.6, ZF, ZR - 0.1, "latch_nose"))
        for i, (a, e) in enumerate(((61.0 - arm, 61.0 + E), (89.0 - E, 89.0 + arm))):
            c.append(g.add(b, ax - 0.5, ax + 0.5, a, e, az0, az1, f"latch_arm{i+1}"))
        for i, y in enumerate((61.0 - arm - 4.0, 89.0 + arm)):
            c.append(g.add(b, ax - 2.0, ax + 2.0, y, y + 4.0, az0, az1, f"latch_anchor{i+1}"))
        return c
    ec.NEW["door_latch"] = make
    ec.COL["door_latch"] = g.ORANGE
    ec.LIDSET.append("door_latch")
    t = V["latch_travel"]
    ec.cut("lid_audio", ec.box("lid_audio", bx0 - t - 0.3, X0 - 0.3, 60.0, 90.0, ZC - E, az1 + 0.3, "latch_bolt_pocket"))
    ec.cut("lid_audio", ec.box("lid_audio", ax - 0.5 - t - 0.3, ax + 0.8, 61.0 - arm - 0.2, 89.0 + arm + 0.2, ZK - E, az1 + 0.3, "latch_arm_pocket"))
    for i, y in enumerate((61.0 - arm - 4.2, 89.0 + arm - 0.2)):
        ec.cut("lid_audio", ec.box("lid_audio", ax - 2.2, ax + 2.2, y, y + 4.4, ZK - E, az1 + 0.3, f"latch_anchor_seat{i+1}"))


def build():
    ec.DROP.update({"audio_door", "door_bezel", "door_latch"})
    door()
    hinge()
    bezel()
    latch()


def latch_strain():
    """Peak bending strain in a flexure arm at full travel (fixed at the anchor, guided at the bolt)."""
    return 3 * 1.0 * V["latch_travel"] / V["latch_arm"] ** 2


def window_strain():
    """Bending strain in the window sheet while it is bowed far enough to pass under the corner straps at one end."""
    length = PY1 - PY0
    need = V["door_strap"] / 1.41 + 1.0                       # end must clear the strap's long edge
    sag = (0.375 * length * need) ** 0.5
    return 4 * (V["door_win_t"] - 0.05) * sag / length ** 2
