"""Audio door (finding B01): a real hinge, a one-piece door with its window printed in, and a sliding latch.

Nothing is bought. The door is ONE part printed in translucent amber, outside face down on the bed: a rim RAIL
wide and the full 4 mm thick carries the knuckles and the latch step, and the middle is thinned from the inside
to a WIN_T window. Four low pads on the inside of the window steady the player. The hinge pin is a length of
1.75 mm filament pushed in from the lid's front edge. The lid carries the stationary knuckles, so the hinge
loads go straight into the shell.

Door section (4 mm):  rim 4.0 solid  |  window 2.0 with a 2.0 deep pocket behind it.
"""
import eng_common as ec
import generate as g
from registry import V

E, ZC = g.E, g.ZC
X0, X1, Y0, Y1 = g.DOOR_X0, g.DOOR_X1, g.DOOR_Y0, g.DOOR_Y1
ZF = ZC + 0.5                                   # door's outer face
ZR = ZF + V["door_ring_t"]                      # the latch step's depth, and where the knuckle webs start
WIN_T = V["door_win_t"]                         # window thickness left in the middle of the door
ZW = ZF + WIN_T                                 # inside face of the window
ZK = ZF + V["door_t"]                           # door's inner face = bay front plane
assert abs(ZK - g.BAY_Z0) < 1e-6
RAIL = V["door_rail"]
XP, ZP = X1 + V["door_axis_off"], ZF + V["door_t"] / 2          # hinge axis
KR = V["door_knuckle_d"] / 2
BORE = V["door_pin_bore"]
PIVOT = [XP, 0.0, ZP]
SIGN = -1                                       # rotation about +Y that swings the free edge out
OPEN = 90.0                                     # design opening; the leaf's edge meets the recess wall at about 100
LID_K = [(Y0 + 0.2, 20.0), (64.0, 89.0), (133.0, Y1 - 0.2)]      # stationary knuckles (on the lid)
DOOR_K = [(20.3, 63.7), (89.3, 132.7)]                           # moving knuckles (on the door)
DOOR_SET = ["audio_door"]                                        # everything that swings
PADS = ((-28.0, -58.0), (28.0, -58.0), (-28.0, 58.0), (28.0, 58.0))   # bumps on the window that steady the player


def door():
    def make():
        b = "audio_door"
        c = ec.box(b, X0, X1, Y0, Y1, ZF, ZK, "door_blank", None)
        # the window: the middle thinned from the INSIDE, so the outside face is one flat face on the print bed
        c.append(g.cut(b, X0 + RAIL, X1 - RAIL, Y0 + RAIL, Y1 - RAIL, ZW, ZK + E, "door_window_pocket"))
        cx, cy = (g.BAY_X0 + g.BAY_X1) / 2, (g.BAY_Y0 + g.BAY_Y1) / 2
        for i, (dx, dy) in enumerate(PADS):
            c.append(g.add(b, cx + dx - 5, cx + dx + 5, cy + dy - 4, cy + dy + 4, ZW - 0.5, ZK + 1.0, f"door_pad{i+1}"))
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
    ec.NEW["audio_door"] = make
    ec.COL["audio_door"] = g.AMBER
    ec.LIDSET.extend(DOOR_SET)


def hinge():
    for i, (a, e) in enumerate(LID_K):
        ec.join("lid_audio", g.cyl("lid_audio", [XP, a, ZP], 2 * KR, e - a, "Y", f"door_lid_knuckle{i+1}", "join"))
        ec.join("lid_audio", g.add("lid_audio", XP, g.FX1 + 1.0, a, e, ZP - 1.3, ZK + 0.2, f"door_lid_knuckle_web{i+1}"))
    # where the leaf's edge and the door's knuckles swing, the recess wall steps back; its far face stops the door at about 100 deg
    for i, (a, e) in enumerate(DOOR_K):
        ec.cut("lid_audio", ec.box("lid_audio", g.FX1 - E, XP + 2.35, a - 0.3, e + 0.3, ZC - E, ZK + 0.4, f"door_hinge_relief{i+1}"))
    yf = g.YF                                      # the lid's front edge: the pin goes in from there
    pin_l = (Y1 - 0.2) - (yf + 0.5)                # from 0.5 inside the front edge to 0.2 short of the door's far end
    ec.cut("lid_audio", ec.cyl("lid_audio", [XP, yf - E, ZP], "+Y", BORE, Y1 - yf + E, "door_pin_bore_lid"))
    ec.cut("lid_audio", ec.box("lid_audio", XP - 1.5, XP + 3.5, yf - E, yf + 2.5, ZP - 1.5, ZP + 1.5, "door_pin_hook_recess"))
    pin = ec.hw_cyl("door_pin", [XP, yf + 0.5, ZP], "+Y", V["door_pin_d"], pin_l, colour=g.CHAR, lid=True)
    ec.FAST.append(dict(id="door_pin", type="F", size="1.75 mm filament", length=round(pin_l, 1), head="bent end", insert="-", pos=[XP, yf + 0.5, ZP],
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
                   lid=True, step="audio", note="door bezel stile to the lid", extra=0.8)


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
