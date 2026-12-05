"""LCD mounting (finding M07). The panel is trapped, not screwed: it is carried by its own pillars, never by its glass.

Waveshare's drawing and wiki (docs/research/HARDWARE_LOOKUP.md): PCB 121 x 76, eight M2.5 threaded pillars 4 mm
tall on the rear, the corner four on a 113 x 68 pattern; glass front to PCB rear 9.0. Four printed posts stand on
the lid's inner back wall, one under each corner pillar, and stop POST_GAP short of the pillar tips; a peg on each
post enters the pillar's threaded bore and locates the panel sideways. The panel is dropped onto the pegs from the
front and the LCD bezel (generate.lcd_bezel, four M3 screws in eng_struct) closes over it: its 1 mm lip keeps the
glass in, lcd_glass_gap in front of the glass, and a thin foam gasket closes that gap without load. No carrier
bars, no M2.5 screws, nothing to undo behind the panel.
"""
import eng_common as ec
import generate as g
from registry import V

E, ZC = g.E, g.ZC
CX, CY = g.LCD_CX, g.LCD_CY
ZG = ZC + 3.0 + V["lcd_glass_gap"]              # glass front (the bezel's back face is at ZC + 3)
ZP = ZG + V["lcd_stack"]                        # PCB rear face
ZT = ZP + V["lcd_pillar"]                       # pillar tips
# There are no carrier bars any more. BAR_T stays as a name because eng_cable and eng_ctrl lay the cables at
# ZT + BAR_T + 0.6 (display) and + 1.8 (auxiliary): it is now only "how far behind the pillar tips the cables' datum is".
# It cannot be 0: the DSI connector stands lcd_rear_clr (5.68) behind the PCB, 1.68 past the pillar tips, and the
# display cable has to run behind it (at 0, eng_cable's drop into the connector would also have a negative height).
BAR_T = 2.5
PX, PY = V["lcd_hole_dx"] / 2, V["lcd_hole_dy"] / 2
POST_D = 7.0                                    # printed post under each corner pillar (the pillar is 5.0)
POST_GAP = 0.15                                 # post face to pillar tip: the panel is trapped with this much float
PEG_D, PEG_L = 1.9, 2.0                         # locating peg into the pillar's M2.5 bore (drawn 2.5 in the stand-in)
BORE_Z0 = ZP + 0.5                              # the stand-in's bore starts here, 0.5 from the PCB
POST_ROOT = 0.6                                 # posts run this far into the lid's back wall, so the join is a real overlap
CAV = (9.0, 146.0, 14.0, 139.0)                 # generate.lid_display's lcd_cavity: x0, x1, y0, y1
POSTS = [(CX + sx * PX, CY + sy * PY) for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1))]
# DSI connector on the PCB rear, in the model frame (the maker's "back view, from left / from top")
DSI_X = CX + V["lcd_pcb_w"] / 2 - V["lcd_dsi_from_left"]
DSI_Y = CY - V["lcd_pcb_h"] / 2 + V["lcd_dsi_from_top"]


def panel():
    def make():
        b = "PROXY_lcd"
        c = ec.box(b, CX - V["lens_w"] / 2, CX + V["lens_w"] / 2, CY - V["lens_h"] / 2, CY + V["lens_h"] / 2, ZG, ZG + V["lcd_tp"],
                   "lcd_glass", None)
        c.append(g.add(b, CX - 55, CX + 55, CY - 34, CY + 34, ZG + V["lcd_tp"] - 0.2, ZP - 1.4, "lcd_frame"))
        c.append(g.add(b, CX - V["lcd_pcb_w"] / 2, CX + V["lcd_pcb_w"] / 2, CY - V["lcd_pcb_h"] / 2, CY + V["lcd_pcb_h"] / 2,
                       ZP - 1.6, ZP, "lcd_pcb"))
        for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
            x, y = CX + sx * PX, CY + sy * PY
            c.append(g.cyl(b, [x, y, ZP - 0.2], 5.0, V["lcd_pillar"] + 0.2, "Z", f"lcd_pillar{i+1}", "join"))
            c.append(g.cyl(b, [x, y, ZP + 0.5], 2.5, V["lcd_pillar"], "Z", f"lcd_pillar_thread{i+1}", "cut"))
        c.append(g.add(b, DSI_X - 2.0, DSI_X + 2.0, DSI_Y - 11.0, DSI_Y + 11.0, ZP - 0.2, ZP + 5.5, "lcd_dsi_connector_ESTIMATE"))
        return c
    ec.PROX["PROXY_lcd"] = make
    ec.COL["PROXY_lcd"] = "#0c0c10"
    ec.LIDSET.append("PROXY_lcd")


def posts():
    """Four posts on the lid's inner back wall with a peg each. They print standing on the back wall (the lid prints
    outer back down), need no support, and the pegs take the panel's weight in shear."""
    z0 = ZT + POST_GAP                                           # post faces
    for i, (x, y) in enumerate(POSTS):
        ec.join("lid_display", ec.cyl("lid_display", [x, y, z0], "+Z", POST_D, g.ZB + POST_ROOT - z0, f"lcd_post{i+1}", "join"))
        ec.join("lid_display", ec.cyl("lid_display", [x, y, z0 - PEG_L], "+Z", PEG_D, PEG_L + 0.5, f"lcd_peg{i+1}", "join"))


def build():
    ec.DROP.add("PROXY_lcd")
    panel()
    posts()
    r = POST_D / 2
    assert all(CAV[0] + r < x < CAV[1] - r and CAV[2] + r < y < CAV[3] - r for x, y in POSTS), "posts stand on the LCD cavity's floor"
    assert max(x for x, _ in POSTS) + r < g.SP0, "no post in the strip pocket"
    assert ZT + POST_GAP - PEG_L > BORE_Z0 + 0.5, "peg ends inside the pillar's bore"
    assert PEG_D < 2.5 - 0.2 and POST_GAP > 0, "peg clear in the bore, post clear of the pillar tip"
    assert ZT + BAR_T + 0.6 > ZP + V["lcd_rear_clr"] + 0.5, "the display cable's plane is behind the DSI connector"
    assert g.ZB - (ZT + BAR_T + 1.8 + 2 * V["ffc_t"]) > 3.0, "room for both cables between the panel and the lid's back wall"
