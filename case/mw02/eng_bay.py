"""Audio bay inserts (findings M04, M07): open cradles with tool-free retention, real access to controls and jacks.

Both inserts hook two lugs into the bay's hinge-side wall and click a sprung tab into its far wall.
Player control and jack positions along each edge are still unmeasured: those notches are sized
generously and marked PLACEHOLDER; which EDGE each control is on comes from the makers' guides.
"""
import eng_common as ec
import eng_door as door
import generate as g
from registry import V

E = g.E
BX0, BX1, BY0, BY1 = g.BAY_X0, g.BAY_X1, g.BAY_Y0, g.BAY_Y1
Z0 = g.BAY_Z0 + 1.0                # insert front face: 1 mm behind the door (the window's printed pads fill it)
Z1 = g.BAY_Z1 - 0.2
CX, CY = (BX0 + BX1) / 2, (BY0 + BY1) / 2
OX0, OX1, OY0, OY1 = BX0 + 0.3, BX1 - 0.3, BY0 + 0.3, BY1 - 0.3
TAB_X = (BX0 + 8.0, BX0 + 18.0)    # sprung tab, in the far (lid front edge) rail
LUGS = ((BX0 + 0.8, BX0 + 4.8), (BX1 - 9.3, BX1 - 5.3))
LUG_Z = (Z1 - 5.0, Z1 - 2.0)       # the lugs, near the bay's back wall
PIVOT_Z = LUG_Z[0]                 # an insert tips out about this line (the lugs' lower root edge) at the bay's hinge-end wall; used by the removal sweep, not by any geometry
TIP_MAX = 12.0                     # degrees of tip the relief and the sockets allow; removal needs 10.8 (far end over the lid's face)
BACK_T = round(g.BAY_Z1 - 0.2 - (g.BAY_Z0 + 1.0 + 0.3 + g.R4_OUTLINE["thick"]) - 0.2, 3)   # R4 insert back panel: what the 16.8 mm player leaves, less 0.2 of air: 2.5
BAR_H = BACK_T + 1.8               # bar behind the sockets: the reference case's socket slots start 2 mm above the player's back
R4_END_CLR = 0.75                  # clearance at the R4's top and bottom ends (the sides get player_clr)
RELIEF = 3.6                       # the hinge-end face is cut back this much at the door side, tapering to 0.3 just under the lugs


def _retention(b, c):
    for i, (a, e) in enumerate(LUGS):
        c.append(g.add(b, a, e, OY1 - E, BY1 + 1.8, LUG_Z[0], LUG_Z[1], f"{b}_lug{i+1}"))
    # everything on the door side of the lugs swings toward the end wall as the insert tips out: taper that face back
    zt = LUG_Z[0] - 0.2
    taper = [(OY1 + E, zt), (OY1 - 0.3, zt), (OY1 - RELIEF, Z0 - E), (OY1 + E, Z0 - E)]
    c += g.yz_prism(b, [(round(y, 4), round(z, 4)) for y, z in taper], OX0 - E, OX1 - OX0 + 2 * E, f"{b}_tip_relief", "cut")
    for i, x in enumerate((TAB_X[0] - 0.6, TAB_X[1])):                    # free the tab on both sides
        c.append(g.cut(b, x, x + 0.6, OY0 - E, OY0 + 1.4 + E, Z0 - E, Z0 + 16.0, f"{b}_tab_slot{i+1}"))
    c.append(g.add(b, TAB_X[0] + 2.0, TAB_X[1] - 2.0, BY0 - 0.5, OY0 + E, Z0 + 1.5, Z0 + 4.0, f"{b}_tab_bump"))
    c.append(g.chamfer(b, [[(TAB_X[0] + TAB_X[1]) / 2, BY0 - 0.5, Z0 + 4.0]], 0.6, f"{b}_tab_bump_ramp"))
    return c


def bay_features():
    """Sockets for lugs and tab, and the side channel that gives fingers and plugs room beside the players."""
    for i, (a, e) in enumerate(LUGS):
        # 0.5 above and below the lug and 0.6 beyond its tip: a lug 1.8 long and 3.0 tall turns 12 degrees in that
        ec.cut("lid_audio", ec.box("lid_audio", a - 0.3, e + 0.3, BY1 - E, BY1 + 2.4, LUG_Z[0] - 0.5, LUG_Z[1] + 0.5, f"bay_lug_socket{i+1}"))
    ec.cut("lid_audio", ec.box("lid_audio", TAB_X[0] + 1.6, TAB_X[1] - 1.6, BY0 - 0.9, BY0 + E, Z0 + 1.1, Z0 + 4.4, "bay_tab_notch"))
    ec.cut("lid_audio", ec.box("lid_audio", BX1 - E, door.X1, BY0, BY1 + E, g.BAY_Z0 - E, g.BAY_Z0 + 14.5, "bay_side_channel"))


def r4():
    """Open cradle for the HiBy R4. Outline, socket and button positions: g.R4_OUTLINE and g.R4_PORTS."""
    b = "insert_r4"
    o, pt = g.R4_OUTLINE, g.R4_PORTS
    w, ln, cl, ce = V["r4_w"], o["len"], V["player_clr"], R4_END_CLR
    u0, v0 = CX - w / 2, CY - ln / 2                         # the player's top left corner, front view
    px0, px1, py0, py1 = u0 - cl, u0 + w + cl, v0 - ce, v0 + ln + ce
    U, Vv = (lambda u: u0 + u), (lambda v: v0 + v)
    m = 1.5                                                  # room each side of an opening taken from the reference case
    zs = Z0 + 0.3 + o["thick"] - 1.8                         # side and top notches reach to 1.8 mm from the player's back, as the reference case's do

    def make():
        c = ec.box(b, OX0, OX1, OY0, OY1, Z0, Z1, b + "_blank", None)
        c.append(g.cut(b, px0, px1, py0, py1, Z0 - E, Z1 + E, "r4_pocket"))
        # one notch for both jacks and USB-C; the rail right of it stays whole and carries the right-hand lug
        c.append(g.cut(b, max(U(pt["bottom"][0] - m), px0 + 2.5), U(pt["bottom"][1] + m), py1 - E, OY1 + E, Z0 - E, Z1 + E, "r4_sockets_bottom"))
        c.append(g.cut(b, px1 - E, OX1 + E, Vv(pt["right"][0] - m), Vv(pt["right"][1] + m), Z0 - E, zs, "r4_right_buttons"))
        c.append(g.cut(b, OX0 - E, px0 + E, Vv(pt["left"][0] - m), Vv(pt["left"][1] + m), Z0 - E, zs, "r4_left_volume_sd"))
        # back: one panel the player rests on. Its window is the reference case's back window: the R4's raised back panel stands in it
        c.append(g.add(b, px0 - E, px1 + E, py0 - E, py1 + E, Z1 - BACK_T, Z1, "r4_back_panel"))
        bw = o["back_window"]
        c.append(g.cut(b, U(bw[0] - 0.5), U(bw[1] + 0.5), Vv(bw[2] - 0.5), Vv(bw[3] + 0.5), Z1 - BACK_T - E, Z1 + E, "r4_back_window"))
        # bar behind the sockets: joins the two bottom corners. The reference case's socket slots start 2 mm above the player's back
        c.append(g.add(b, px0, px1, py1, OY1, Z1 - BAR_H, Z1, "r4_bottom_bar"))      # from the pocket's end wall outward: never into the pocket
        # the pocket follows the player: corners filled where the R4 is cut away
        c.append(g.add(b, U(o["step_u"]) + cl, px1 + E, py0 - E, Vv(o["step_d"]) - ce, Z0, Z1 - BACK_T + E, "r4_fill_top_right"))
        for name, (x, y, sx, sy), leg in (("r4_fill_top_left", (px0, py0, 1, 1), o["tl"]), ("r4_fill_bottom_right", (px1, py1, -1, -1), o["br"] - 0.3)):
            tri = [(x - sx * E, y - sy * E), (x + sx * leg, y - sy * E), (x - sx * E, y + sy * leg)]
            c += g.xy_prism(b, [(round(p_, 4), round(q_, 4)) for p_, q_ in tri], Z0, Z1 - BACK_T + E - Z0, name, "join")
        # top: the handle end is open for a finger; the button on the lower shelf gets its own notch through the fill
        c.append(g.cut(b, U(o["tl"] + 1.0), U(o["step_u"] - 4.0), OY0 - E, py0 + E, Z0 - E, zs, "r4_top_handle"))
        c.append(g.cut(b, U(pt["top"][0] - m), U(pt["top"][1] + m), OY0 - E, Vv(o["step_d"]) - ce + E, Z0 - E, zs, "r4_top_button"))
        return _retention(b, c)
    ec.NEW[b] = make
    ec.COL[b] = g.CHAR


def echo():
    b = "insert_echo"
    cl = 0.5
    px0 = OX0 + 1.2                                          # player against the strip-side wall: plug room on the other
    eb = g.ECHO_BODY
    px1 = px0 + eb["l"] + 2 * cl
    hl = eb["w"] / 2 + cl
    depth = eb["t"] + 1.0
    jy0 = CY + eb["end_slot"][0] - 1.5                       # the jack channel starts 1.5 mm outside the sleeve's end slot (either way up)

    def make():
        c = ec.box(b, OX0, OX1, OY0, OY1, Z0, Z1, b + "_blank", None)
        c.append(g.cut(b, px0, px1, CY - hl, CY + hl, Z0 - E, Z0 + depth, "echo_pocket"))
        c.append(g.cut(b, px1 - E, OX1 + E, jy0, OY1 + E, Z0 - E, Z0 + depth, "echo_jack_channel"))   # jack edge, and the lead's way down
        bx0, bx1 = px0 + cl + min(eb["buttons"][0], eb["l"] - eb["buttons"][1]) - 1.5, px0 + cl + max(eb["buttons"][1], eb["l"] - eb["buttons"][0]) + 1.5   # either end first
        bz = depth                                               # down to the pocket floor: the first print's 9 mm scoop left the buttons half hidden
        c.append(g.cut(b, bx0, bx1, OY0 + 12, CY - hl + E, Z0 - E, Z0 + bz, "echo_button_scoop"))
        # lighten: everything behind a 2 mm skin is hollow
        c.append(g.cut(b, OX0 + 2, OX1 - 2, OY0 + 2, CY - hl - 2, Z0 + bz + 2.0, Z1 + E, "echo_hollow_far"))
        c.append(g.cut(b, OX0 + 2, OX1 - 2, CY + hl + 2, OY1 - 2, Z0 + 2.0, Z1 + E, "echo_hollow_near"))
        c.append(g.cut(b, OX0 + 2, OX1 - 2, CY - hl - 2 - E, CY + hl + 2 + E, Z0 + depth + 2.0, Z1 + E, "echo_hollow_back"))
        return _retention(b, c)
    ec.NEW[b] = make
    ec.COL[b] = g.CHAR
    ec.DROP.add("PROXY_echo_mini")
    ec.PROX["PROXY_echo_mini"] = lambda: ec.box("PROXY_echo_mini", px0 + cl, px0 + cl + eb["l"], CY - eb["w"] / 2, CY + eb["w"] / 2,
                                                Z0 + 0.3, Z0 + 0.3 + eb["t"], "echo_blank", None)
    ec.COL["PROXY_echo_mini"] = "#15151a"
    ec.LIDSET.append("PROXY_echo_mini")
    return (px0 + cl, CY)


ECHO_AT = None


def build():
    global ECHO_AT
    ec.DROP.update({"insert_r4", "insert_echo"})
    bay_features()
    r4()
    ECHO_AT = echo()
