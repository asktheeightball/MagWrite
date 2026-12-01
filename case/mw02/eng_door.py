"""Audio door (finding B01): a real hinge with a steel pin, a window that is trapped mechanically, and a sliding latch.

Door stack, outside to inside (4 mm):  ring 1.2 | window sheet 2.0 | back lip 0.8.
The ring screws to the back frame and traps the sheet. The hinge axis is in the gap beside the door at
mid-thickness; the lid carries the stationary knuckles, so the hinge loads go straight into the shell.
"""
import eng_common as ec
import generate as g
from registry import V

E, ZC = g.E, g.ZC
X0, X1, Y0, Y1 = g.DOOR_X0, g.DOOR_X1, g.DOOR_Y0, g.DOOR_Y1
ZF = ZC + 0.5                                   # door's outer face
ZR = ZF + V["door_ring_t"]                      # ring / sheet plane
ZS = ZR + V["door_win_t"]                       # sheet / back lip plane
ZK = ZF + V["door_t"]                           # door's inner face = bay front plane
assert abs(ZK - g.BAY_Z0) < 1e-6
RAIL = V["door_rail"]
OV = 1.5                                        # sheet under the ring, each side
XP, ZP = X1 + V["door_axis_off"], ZF + V["door_t"] / 2          # hinge axis
KR = V["door_knuckle_d"] / 2
PIVOT = [XP, 0.0, ZP]
SIGN = -1                                       # rotation about +Y that swings the free edge out
LID_K = [(Y0 + 0.2, 20.0), (64.0, 89.0), (133.0, Y1 - 0.2)]      # stationary knuckles (on the lid)
DOOR_K = [(20.3, 63.7), (89.3, 132.7)]                           # moving knuckles (on the door)
DOOR_SET = ["audio_door", "door_ring", "door_window"]            # everything that swings


def door():
    def frame():
        b = "audio_door"
        c = ec.box(b, X0, X1, Y0, Y1, ZR, ZK, "door_frame_blank", None)
        c.append(g.cut(b, X0 + RAIL - OV - 0.1, X1 - RAIL + OV + 0.1, Y0 + RAIL - OV - 0.1, Y1 - RAIL + OV + 0.1, ZR - E, ZS, "door_sheet_rebate"))
        c.append(g.cut(b, X0 + RAIL, X1 - RAIL, Y0 + RAIL, Y1 - RAIL, ZS - E, ZK + E, "door_aperture"))
        for i, (a, e) in enumerate(DOOR_K):
            c.append(g.add(b, X1 - E, XP, a, e, ZR, ZK, f"door_knuckle_web{i+1}"))
            c.append(g.cyl(b, [XP, a, ZP], 2 * KR, e - a, "Y", f"door_knuckle{i+1}", "join"))
        for i, (a, e) in enumerate(LID_K):                      # the leaf steps back where the lid's knuckles stand
            c.append(g.cut(b, X1 - 2.4, X1 + E, a - 0.3, e + 0.3, ZR - E, ZK + E, f"door_knuckle_gap{i+1}"))
        c.append(g.cyl(b, [XP, Y0 - E, ZP], V["door_pin_d"] + 0.1, Y1 - Y0 + 2 * E, "Y", "door_pin_bore", "cut"))
        return c

    def ring():
        b = "door_ring"
        c = ec.box(b, X0, X1, Y0, Y1, ZF, ZR, "door_ring_blank", None)
        c.append(g.cut(b, X0 + RAIL, X1 - RAIL, Y0 + RAIL, Y1 - RAIL, ZF - E, ZR + E, "door_ring_aperture"))
        for i, (a, e) in enumerate(LID_K):
            c.append(g.cut(b, X1 - 2.4, X1 + E, a - 0.3, e + 0.3, ZF - E, ZR + E, f"door_ring_gap{i+1}"))
        c.append(g.cut(b, X0 - E, X0 + 1.8, 66.0, 84.0, ZF - E, ZR + E, "door_ring_latch_step"))   # the latch nose sits here
        return c

    def window():
        return ec.box("door_window", X0 + RAIL - OV, X1 - RAIL + OV, Y0 + RAIL - OV, Y1 - RAIL + OV, ZR + 0.02, ZS - 0.03,
                      "door_window_blank", None)
    ec.NEW.update({"audio_door": frame, "door_ring": ring, "door_window": window})
    ec.COL.update({"audio_door": g.CHAR, "door_ring": g.CHAR, "door_window": g.AMBER})
    ec.LIDSET.extend(DOOR_SET)
    bx0, bx1, by = X0 + (RAIL - OV) / 2, X1 - 2.6, (RAIL - OV) / 2      # screws sit in the band the sheet does not reach
    for i, (x, y) in enumerate(((bx0, 28.0), (bx0, 125.0), (bx1, 42.0), (bx1, 111.0), ((X0 + X1) / 2, Y0 + by), ((X0 + X1) / 2, Y1 - by))):
        fid = f"ring{i+1}"
        p = [x, y, ZF]
        ec.cut("door_ring", ec.cyl("door_ring", ec.at(p, "+Z", -E), "+Z", 2.2, V["door_ring_t"] + 2 * E, f"f{fid}_clr"))
        ec.cut("door_ring", ec.countersink("door_ring", p, "+Z", "M2", f"f{fid}_csk"))
        ec.cut("audio_door", ec.cyl("audio_door", [x, y, ZR - E], "+Z", 1.7, ZK - ZR + 2 * E, f"f{fid}_pilot"))
        DOOR_SET.append(ec.screw(fid, p, "+Z", "M2", 4.0, "csk", lid=True))
        ec.FAST.append(dict(id=fid, type="S", size="M2", length=4.0, head="csk", insert="thread-forming, 1.7 pilot", pos=p, axis="+Z",
                            through=["door_ring"], into="audio_door", engage=round(4.0 - V["door_ring_t"], 2), step="audio",
                            note="door ring to door frame; traps the window sheet"))


def hinge():
    for i, (a, e) in enumerate(LID_K):
        ec.join("lid_audio", g.cyl("lid_audio", [XP, a, ZP], 2 * KR, e - a, "Y", f"door_lid_knuckle{i+1}", "join"))
        ec.join("lid_audio", g.add("lid_audio", XP, g.FX1 + 1.0, a, e, ZP - 1.3, ZK + 0.2, f"door_lid_knuckle_web{i+1}"))
    # where the leaf's edge and the door's knuckles swing, the recess wall steps back; its far face stops the door at 100 deg
    for i, (a, e) in enumerate(DOOR_K):
        ec.cut("lid_audio", ec.box("lid_audio", g.FX1 - E, XP + 2.35, a - 0.3, e + 0.3, ZC - E, ZK + 0.4, f"door_hinge_relief{i+1}"))
    ec.cut("lid_audio", ec.cyl("lid_audio", [XP, -E, ZP], "+Y", V["door_pin_d"] + 0.1, Y1 + E, "door_pin_bore_lid"))
    ec.cut("lid_audio", ec.box("lid_audio", XP - 1.5, XP + 3.5, -E, 2.5, ZP - 1.5, ZP + 1.5, "door_pin_hook_recess"))
    pin = ec.hw_cyl("door_pin", [XP, 0.5, ZP], "+Y", V["door_pin_d"], Y1 - 0.7, lid=True)
    ec.FAST.append(dict(id="door_pin", type="P", size="2 mm rod", length=round(Y1 - 0.7, 1), head="hook", insert="-", pos=[XP, 0.5, ZP],
                        axis="+Y", through=["lid_audio", "audio_door"], into=pin, engage=0, step="audio",
                        note="door hinge pin, pushed in from the lid's front edge; its bent end sits in a recess there"))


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
        c.append(g.cyl(b, [XP, y0 - E, ZP], V["door_pin_d"] + 0.3, 3.5, "Y", "bezel_pin_pass", "cut"))
        return c
    ec.NEW["door_bezel"] = make
    ec.COL["door_bezel"] = g.CHAR
    ec.LIDSET.append("door_bezel")
    for i, (a, e) in enumerate(((y0, Y0 - 0.2), (Y1 + 0.2, y1))):         # sockets for the rail ends
        ec.cut("lid_audio", ec.box("lid_audio", g.FX1 - E, g.FX1 + 1.5, a - 0.15, e + 0.15, ZF - 0.15, ZK + 0.15, f"bezel_rail_socket{i+1}"))
    for i, y in enumerate((11.5, 141.5)):
        ec.joint_a(f"dbezel{i+1}", [(sx0 + sx1) / 2 + 1.5, y, ZF], "+Z", ["door_bezel"], "lid_audio", V["door_t"], 8.0, size="M2.5",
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
    ec.SIZES["M2"] = dict(d=2.0, clear=2.2, csk_d=3.8, csk_h=1.2, btn_d=3.8, btn_h=1.3, ins_d=3.2, ins_hole=2.8, ins_l=3.0)
    door()
    hinge()
    bezel()
    latch()


def latch_strain():
    """Peak bending strain in a flexure arm at full travel (fixed at the anchor, guided at the bolt)."""
    return 3 * 1.0 * V["latch_travel"] / V["latch_arm"] ** 2
