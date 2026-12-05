"""LCD mounting (finding M07). The panel is carried by its own M2.5 pillars, never by its glass.

Waveshare's drawing and wiki (docs/research/HARDWARE_LOOKUP.md): PCB 121 x 76, eight M2.5 threaded pillars 4 mm
tall on the rear, the corner four on a 113 x 68 pattern; glass front to PCB rear 9.0. Two printed bars screw to the
corner pillars from behind, and the bars screw to four bosses in the lid from the front, outside the panel's
outline. The glass stands lcd_glass_gap behind the bezel lip; a thin foam gasket closes the gap without load.
The DSI connector position is scaled from the maker's photo (+/- 1 mm) and is an estimate until measured.
"""
import eng_common as ec
import generate as g
from registry import V

E, ZC = g.E, g.ZC
CX, CY = g.LCD_CX, g.LCD_CY
ZG = ZC + 3.0 + V["lcd_glass_gap"]              # glass front (the bezel's back face is at ZC + 3)
ZP = ZG + V["lcd_stack"]                        # PCB rear face
ZT = ZP + V["lcd_pillar"]                       # pillar tips = front face of the carrier bars
BAR_T = 2.5
PX, PY = V["lcd_hole_dx"] / 2, V["lcd_hole_dy"] / 2
BOSS_Y = (22.0, 131.0)                          # lid bosses, outside the PCB (38.5 .. 114.5)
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


def carrier():
    for nm, sx in (("l", -1), ("r", 1)):
        b = f"lcd_bar_{nm}"
        x = CX + sx * PX

        def make(b=b, x=x):
            return ec.box(b, x - 5.5, x + 5.5, BOSS_Y[0] - 6.0, BOSS_Y[1] + 6.0, ZT, ZT + BAR_T, b + "_blank", None)
        ec.NEW[b] = make
        ec.COL[b] = g.CHAR
        ec.LIDSET.append(b)
        for i, sy in enumerate((-1, 1)):                         # bar to the panel's pillars, from behind
            p = [x, CY + sy * PY, ZT + BAR_T]
            fid = f"lcd_{nm}{i+1}"
            ec.cut(b, ec.cyl(b, ec.at(p, "-Z", -E), "-Z", V["m25_clear"], BAR_T + 2 * E, f"f{fid}_clr"))
            ec.screw(fid, p, "-Z", "M2.5", 5.0, "btn", lid=True)
            ec.FAST.append(dict(id=fid, type="T", size="M2.5", length=5.0, head="btn", insert="LCD's own M2.5 pillar; screw supplied with the LCD", pos=p, axis="-Z",
                                through=[b], into="PROXY_lcd", engage=round(5.0 - BAR_T, 2), step="lcd",
                                note="carrier bar to the LCD's threaded pillar, before the panel goes into the lid"))
        for i, y in enumerate(BOSS_Y):                           # bar to the lid, from the front
            ec.join("lid_display", ec.cyl("lid_display", [x, y, ZT + BAR_T + 0.1], "+Z", 9.0, g.ZB - (ZT + BAR_T + 0.1) + E, f"lcd_boss_{nm}{i+1}", "join"))
            ec.joint_p(f"lcdlid_{nm}{i+1}", [x, y, ZT], "+Z", [b], "lid_display", BAR_T + 0.1, 8.0, lid=True, step="lcd",
                       note="LCD carrier bar to a lid boss, reachable with the bezel off")


def build():
    ec.DROP.add("PROXY_lcd")
    panel()
    carrier()
    assert ZT + BAR_T + 1.5 < g.ZB - 4.0, "room for the bosses and the screw heads behind the bars"
