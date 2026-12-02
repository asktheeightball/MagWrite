"""Native I/O (findings M02, M03): open windows over the Pi's sockets, and plug stand-ins.

There are no shutters and no track plates any more (owner, 2026-12-02: simple). Each group of sockets looks out through
a plain window in the base wall; behind it the recess ("garage") that used to hide parked plugs is simply room for them.
"""
import eng_common as ec
import generate as g
from registry import V

E, D = g.E, g.D
REAR_WIN_Z = (5.5, 21.0)                         # POWER / AUX window, as the old track plate had it
SIDE_WIN_Z = (8.5, 27.0)                         # DATA / NETWORK window; its top is the recess's roof, so they bridge as one
PLUG_SET = []                                    # bodies shown only in the "cables connected" states


def _mullion():
    """X range of the post left standing between the A/V and HDMI plugs."""
    xa = g.PX1 - V["pi_jack_x"] + V["plug_jack_d"] / 2                 # A/V plug's edge
    xb = g.PX1 - V["pi_hdmi_x"] - V["plug_hdmi_w"] / 2                 # HDMI plug's edge
    assert xb - xa >= 6.0, "no room for a post between the two plugs"
    x0 = (xa + xb) / 2 - 1.5
    return x0, x0 + 3.0


def windows():
    z0, z1 = REAR_WIN_Z
    m0, m1 = _mullion()
    for i, (a, e) in enumerate(((g.RW0, m0), (m1, g.RW1))):            # two openings: the post between them halves the bridge
        ec.cut("base", ec.box("base", a, e, g.R_GROOVE0 - E, D + E, z0, z1, f"rear_window{i+1}"))
    z0, z1 = SIDE_WIN_Z
    ec.cut("base", ec.box("base", -E, g.S_GROOVE1 + E, g.SW0, g.SW1, z0, z1, "side_window"))


def garage_partition():
    """A 3 mm wall across the POWER / AUX recess, midway between the A/V and HDMI plugs. It props the recess's roof and
    base_rail above it, right under the left detent pawl's tip, where the rail otherwise spans 125 mm."""
    x0, x1 = _mullion()
    # it runs into the rear wall, where it is the post between the two window openings
    ec.join("base", ec.box("base", x0, x1, g.R_PANEL1 + 0.3, g.R_GROOVE0 + E, 4.5, 27.5, "garage_partition", "join"))


def usb_room():
    """1.5 mm more room beside the USB stack nearest the keyboard: a 16 mm overmould had 0.5 mm to the garage's front wall."""
    y0, y1 = g.SW0 - 1.5, g.SW0 + E
    z0, z1 = g.PZ1 + 4.6 - V["plug_usb_h"] / 2 - 1.5, g.PZ1 + 12.4 + V["plug_usb_h"] / 2 + 1.5
    ec.cut("base", ec.box("base", -E, g.S_PANEL0 + E, y0, y1, z0, z1, "usb_plug_room"))


def finger_notch():
    """Room above the Ethernet jack for a finger on the plug's release tab (tab side to be confirmed on the board)."""
    y = g.PY1 - V["pi_eth_y"]
    ec.cut("base", ec.box("base", -E, g.S_PANEL0, y - 9.0, y + 9.0, 26.0, 33.0, "eth_tab_notch_base"))


def sd_hatch_screw():
    sdy = g.PY1 - V["pi_sd_y"]
    x, y = g.PX1 + 2.5, sdy + 14.5
    ec.join("sd_hatch", g.add("sd_hatch", x - 4.0, x + 4.0, sdy + 10.2 - E, y + 4.0, -2.0, 0.0, "sd_hatch_ear"))
    # one body, not split by colour layer: its top 1.5 mm would be an island of the stripe layer, which the kernel names
    # "base_stripe (n)" and the nut slot's cut then misses (2026-12-02). It is inside the machine; its colour does not show.
    ec.join("base_plinth", g.add("base_plinth", x - 5.0, x + 5.0, y - 4.0, y + 5.0, g.FLOOR - 0.5, g.FLOOR + 4.5, "sd_hatch_boss"))      # clear of the hatch opening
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
    windows()
    finger_notch()
    usb_room()
    garage_partition()
    sd_hatch_screw()
    exhaust()
    plugs()
