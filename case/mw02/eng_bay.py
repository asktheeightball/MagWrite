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
    b = "insert_r4"
    hw, hl = V["r4_w"] / 2 + V["player_clr"], V["r4_l"] / 2 + V["player_clr"]

    def make():
        c = ec.box(b, OX0, OX1, OY0, OY1, Z0, Z1, b + "_blank", None)
        c.append(g.cut(b, CX - hw, CX + hw, CY - hl, CY + hl, Z0 - E, Z1 + E, "r4_pocket"))            # open cradle, no back web
        # which edge: HiBy's guide. Where along the edge: PLACEHOLDER until measured.
        c.append(g.cut(b, CX - 30, CX + 30, CY + hl - E, OY1 + E, Z0 - E, Z1 + E, "r4_jacks_bottom"))
        c.append(g.cut(b, CX + hw - E, OX1 + E, 20, 110, Z0 - E, Z0 + 14.5, "r4_right_buttons_PLACEHOLDER"))
        c.append(g.cut(b, OX0 - E, CX - hw + E, 20, 110, Z0 - E, Z0 + 14.5, "r4_left_volume_sd_PLACEHOLDER"))
        # owner, 2026-12-01: the R4's power button is at the top LEFT, so the top-edge notch runs the pocket's full width
        c.append(g.cut(b, CX - 30, CX + 30, OY0 - E, CY - hl + E, Z0 - E, Z0 + 14.5, "r4_top_edge_PLACEHOLDER"))
        for i, y in enumerate((CY - 40.0, CY + 40.0)):      # two straps across the back: the player rests on them
            c.append(g.add(b, CX - hw - E, CX + hw + E, y - 8, y + 8, Z1 - 0.8, Z1, f"r4_back_strap{i+1}"))
        return _retention(b, c)
    ec.NEW[b] = make
    ec.COL[b] = g.CHAR


def echo():
    b = "insert_echo"
    cl = 0.5
    px0 = OX0 + 1.2                                          # player against the strip-side wall: plug room on the other
    px1 = px0 + V["echo_l"] + 2 * cl
    hl = V["echo_w"] / 2 + cl
    depth = V["echo_t"] + 1.0

    def make():
        c = ec.box(b, OX0, OX1, OY0, OY1, Z0, Z1, b + "_blank", None)
        c.append(g.cut(b, px0, px1, CY - hl, CY + hl, Z0 - E, Z0 + depth, "echo_pocket"))
        c.append(g.cut(b, px1 - E, OX1 + E, CY - 14, OY1 + E, Z0 - E, Z0 + depth, "echo_jack_channel"))   # jack edge, and the lead's way down
        c.append(g.cut(b, px0 + 10, px1 - 10, OY0 + 12, CY - hl + E, Z0 - E, Z0 + 9.0, "echo_button_scoop"))
        # lighten: everything behind a 2 mm skin is hollow
        c.append(g.cut(b, OX0 + 2, OX1 - 2, OY0 + 2, CY - hl - 2, Z0 + 11.0, Z1 + E, "echo_hollow_far"))
        c.append(g.cut(b, OX0 + 2, OX1 - 2, CY + hl + 2, OY1 - 2, Z0 + 2.0, Z1 + E, "echo_hollow_near"))
        c.append(g.cut(b, OX0 + 2, OX1 - 2, CY - hl - 2 - E, CY + hl + 2 + E, Z0 + depth + 2.0, Z1 + E, "echo_hollow_back"))
        return _retention(b, c)
    ec.NEW[b] = make
    ec.COL[b] = g.CHAR
    ec.DROP.add("PROXY_echo_mini")
    ec.PROX["PROXY_echo_mini"] = lambda: ec.box("PROXY_echo_mini", px0 + cl, px0 + cl + V["echo_l"], CY - V["echo_w"] / 2, CY + V["echo_w"] / 2,
                                                Z0 + 0.3, Z0 + 0.3 + V["echo_t"], "echo_blank", None)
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
