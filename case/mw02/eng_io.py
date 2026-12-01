"""Native I/O (findings M02, M03): screwed track plates, shutters with real stops and detents, and plug stand-ins.

The track plates and the shutters themselves are generate.py bodies; this module adds what makes them mechanisms.
Stops: the thumb slot in each track plate is exactly grip + travel long. Detents: a sprung strip cut into each
shutter carries a bump that drops into a dimple in the track plate at both ends of travel.
"""
import eng_common as ec
import generate as g
from registry import V

E, D = g.E, g.D
TR_REAR, TR_SIDE = 61.0, 57.0                    # shutter travel: +X for POWER/AUX, -Y for DATA/NETWORK
Z0, Z1 = g.TRK_Z0 + 0.2, 27.8
SIDE_Z1 = 30.8
EAR = 8.0
EAR_Z0 = g.STRIPE_Z + 0.4                        # the ears and their seats stay in the base's ivory layer
PLUG_SET = []                                    # bodies shown only in the "cables connected" states


def tracks():
    # ---- POWER / AUX (rear face). Ears run past the shutter's travel and screw into solid wall.
    xl, xr = g.RW0 - 1.8, g.RW1 + 63.8
    for nm, a, e in (("l", xl - EAR, xl), ("r", xr, xr + EAR)):
        ec.join("track_rear", g.add("track_rear", a - (0 if nm == "l" else E), e + (E if nm == "l" else 0), g.R_GROOVE1, D, EAR_Z0, Z1, f"track_rear_ear_{nm}"))
        ec.cut("base", ec.box("base", a - 0.2, e + 0.2, g.R_GROOVE1, D + E, EAR_Z0 - 0.2, 28.0, f"track_rear_ear_seat_{nm}"))
        for k, z in enumerate((12.0, 19.0)):          # countersinks clear of the ear's lower edge
            ec.joint_p(f"trk_r{nm}{k+1}", [(a + e) / 2, D, z], "-Y", ["track_rear"], "base", V["track_lip"], 6.0,
                       step="io", note="POWER/AUX track plate to the rear wall")
    # ---- DATA / NETWORK (left face)
    yf, yr = g.SW0 - 59.3, g.SW1 + 1.8
    for nm, a, e in (("f", yf - EAR, yf), ("r", yr, yr + EAR)):
        ec.join("track_side", g.add("track_side", 0, g.S_LIP, a - (0 if nm == "f" else E), e + (E if nm == "f" else 0), EAR_Z0, SIDE_Z1, f"track_side_ear_{nm}"))
        ec.cut("base", ec.box("base", -E, g.S_LIP, a - 0.2, e + 0.2, EAR_Z0 - 0.2, 31.0, f"track_side_ear_seat_{nm}"))
        for k, z in enumerate((12.0, 19.0)):          # countersinks clear of the ear's lower edge
            ec.joint_p(f"trk_s{nm}{k+1}", [0.0, (a + e) / 2, z], "+X", ["track_side"], "base", V["track_lip"], 6.0,
                       step="io", note="DATA/NETWORK track plate to the left wall")


def detents():
    """Sprung strip in each shutter, bump toward the track plate, dimples in the plate at shut and open."""
    # rear shutter: strip along its top edge, hidden behind the track's top frame (the window stops at Z 21)
    y0, y1 = g.R_GROOVE0 + 0.2, g.R_GROOVE1 - 0.2
    xs0, xs1, zt = g.RW0 + 14.0, g.RW0 + 27.0, 24.3                       # strip from xs0 (free) to xs1 (root)
    ec.cut("shutter_rear", g.cut("shutter_rear", xs0 - 0.6, xs1, y0 - E, y1 + E, zt - 0.6, zt, "shutter_rear_strip_slit"))
    ec.cut("shutter_rear", g.cut("shutter_rear", xs0 - 0.6, xs0, y0 - E, y1 + E, zt - 0.6, 27.7 + E, "shutter_rear_strip_end"))
    ec.cut("shutter_rear", g.cut("shutter_rear", xs0, xs1 - 1.0, y0 - E, y0 + 0.8, zt, 27.7 + E, "shutter_rear_strip_thin"))
    ec.join("shutter_rear", g.add("shutter_rear", xs0 + 0.5, xs0 + 2.5, y1 - E, y1 + 0.7, zt + 0.7, zt + 2.7, "shutter_rear_bump"))
    for k, x in enumerate((xs0 + 0.5, xs0 + 2.5)):
        ec.join("shutter_rear", g.chamfer("shutter_rear", [[x, y1 + 0.7, zt + 1.7]], 0.5, f"shutter_rear_bump_ramp{k+1}"))
    for k, dx in enumerate((0.0, TR_REAR)):
        ec.cut("track_rear", ec.cyl("track_rear", [xs0 + 1.5 + dx, g.R_GROOVE1 - E, zt + 1.7], "+Y", 3.4, 0.8 + E, f"track_rear_dimple{k+1}"))
    # side shutter: strip along its bottom edge, behind the track's bottom frame (the window starts at Z 8.5)
    x0, x1 = g.S_LIP + 0.2, g.S_GROOVE1 - 0.2
    ys0, ys1, zb = g.SW1 - 18.0, g.SW1 - 31.0, 7.7                          # free end ys0, root ys1
    ec.cut("shutter_side", g.cut("shutter_side", x0 - E, x1 + E, ys1, ys0 + 0.6, zb, zb + 0.6, "shutter_side_strip_slit"))
    ec.cut("shutter_side", g.cut("shutter_side", x0 - E, x1 + E, ys0, ys0 + 0.6, 4.3 - E, zb + 0.6, "shutter_side_strip_end"))
    ec.cut("shutter_side", g.cut("shutter_side", x1 - 0.8, x1 + E, ys1 + 1.0, ys0, 4.3 - E, zb, "shutter_side_strip_thin"))
    ec.join("shutter_side", g.add("shutter_side", x0 - 0.7, x0 + E, ys0 - 2.5, ys0 - 0.5, zb - 2.7, zb - 0.7, "shutter_side_bump"))
    for k, y in enumerate((ys0 - 2.5, ys0 - 0.5)):
        ec.join("shutter_side", g.chamfer("shutter_side", [[x0 - 0.7, y, zb - 1.7]], 0.5, f"shutter_side_bump_ramp{k+1}"))
    for k, dy in enumerate((0.0, -TR_SIDE)):
        ec.cut("track_side", ec.cyl("track_side", [g.S_LIP + E, ys0 - 1.5 + dy, zb - 1.7], "-X", 3.4, 0.8 + E, f"track_side_dimple{k+1}"))


def finger_notch():
    """Room above the Ethernet jack for a finger on the plug's release tab (tab side to be confirmed on the board)."""
    y = g.PY1 - V["pi_eth_y"]
    for b in ("track_side", "base"):
        ec.cut(b, ec.box(b, -E, g.S_PANEL0, y - 9.0, y + 9.0, 26.0, 33.0, f"eth_tab_notch_{b}"))


def sd_hatch_screw():
    sdy = g.PY1 - V["pi_sd_y"]
    x, y = g.PX1 + 2.5, sdy + 14.5
    ec.join("sd_hatch", g.add("sd_hatch", x - 4.0, x + 4.0, sdy + 10.2 - E, y + 4.0, -2.0, 0.0, "sd_hatch_ear"))
    ec.join("base", ec.box("base", x - 5.0, x + 5.0, y - 4.0, y + 5.0, g.FLOOR - 0.5, g.FLOOR + 4.5, "sd_hatch_boss", "join"))      # clear of the hatch opening
    # undone at every card change, so it runs in a steel nut, not in plastic: the nut slides into the boss from behind
    ec.joint_n("sdhatch", [x, y, -2.0], "+Z", ["sd_hatch"], "base", 6.0, 10.0, slot_dir="+Y", slot_len=3.0, step="service",
               note="microSD hatch; the one screw to undo to change the card")


def exhaust():
    """Outlet slots in the lid back over the strip cavity: with the intake slots in the strip plate they give the
    LCD and control cavities a through path."""
    for i in range(4):
        ec.cut("lid_display", ec.box("lid_display", g.SX - 9, g.SX + 9, 14 + 5 * i, 16 + 5 * i, g.ZB - E, g.ZA + E, f"lid_exhaust{i+1}"))


def _plug(name, lo, hi):
    b = "PROXY_plug_" + name
    ec.PROX[b] = lambda: ec.box(b, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], b + "_blank", None)
    ec.COL[b] = "#4060c0"
    PLUG_SET.append(b)


def plugs():
    """Overmould envelopes of real plugs in every native socket at once (typical sizes: ESTIMATE until measured)."""
    px0, px1, py1, pz1 = g.PX0, g.PX1, g.PY1, g.PZ1
    face = px0 - V["pi_usb_over"]                                   # socket mouths on the DATA / NETWORK side
    uw, uh, ul = V["plug_usb_w"], V["plug_usb_h"], V["plug_usb_l"]
    for k, yr in enumerate((V["pi_usb1_y"], V["pi_usb2_y"])):
        for j, zc in enumerate((pz1 + 4.6, pz1 + 12.4)):            # lower and upper socket of each stack
            if (k, j) == (0, 1):
                continue                                            # that socket holds the keyboard's receiver (PROXY_nano_receiver)
            _plug(f"usb{k+1}{'ab'[j]}", (face - ul, py1 - yr - uw / 2, zc - uh / 2), (face - 1.0, py1 - yr + uw / 2, zc + uh / 2))
    ew, eh, el = V["plug_rj45_w"], V["plug_rj45_h"], V["plug_rj45_l"]
    y = py1 - V["pi_eth_y"]
    _plug("eth", (face - el, y - ew / 2, pz1 + 6.75 - eh / 2), (face - 1.0, y + ew / 2, pz1 + 6.75 + eh / 2))
    rear = py1 + 1.0                                                # socket mouths on the POWER / AUX side
    hw, hh, hl = V["plug_hdmi_w"], V["plug_hdmi_h"], V["plug_hdmi_l"]
    x = px1 - V["pi_hdmi_x"]
    _plug("hdmi", (x - hw / 2, rear + 1.0, pz1 + 3.25 - hh / 2), (x + hw / 2, rear + hl, pz1 + 3.25 + hh / 2))
    mw, mh, ml = V["plug_musb_w"], V["plug_musb_h"], V["plug_musb_l"]
    x = px1 - V["pi_musb_x"]
    _plug("musb_ext", (x - mw / 2, rear + 0.5, pz1 + 1.4 - mh / 2), (x + mw / 2, rear + ml, pz1 + 1.4 + mh / 2))
    jd, jl = V["plug_jack_d"], V["plug_jack_l"]
    x = px1 - V["pi_jack_x"]
    _plug("av", (x - jd / 2, py1 + V["pi_jack_over"] + 0.5, pz1 + 3.0 - jd / 2), (x + jd / 2, py1 + V["pi_jack_over"] + jl, pz1 + 3.0 + jd / 2))


def build():
    tracks()
    detents()
    finger_notch()
    sd_hatch_screw()
    exhaust()
    plugs()
