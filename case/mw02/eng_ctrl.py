"""Centre control strip (finding M12): real parts behind the fascia instead of cosmetic blocks.

  intake slots | jog dial on an EC11 encoder | three keys + one orange key on 6 x 6 tact switches | one LED
Encoder and switch sizes are typical catalogue values (EST) until the parts are bought; the dial and key caps are
printed and follow them. Wiring and the stock device-tree overlays are in docs/ELECTRICAL.md.
"""
import eng_common as ec
import generate as g
from registry import V

E, ZC, SX = g.E, g.ZC, g.SX
ZF = ZC + 0.5                       # fascia plane (front of the strip plate)
ZPB = ZC + 3.0                      # back of the strip plate
PROUD = 0.6                         # dial and keys stand this far proud of the lid's inner face, as before
KEY_Y = (80.0, 94.0, 108.0, 124.0)
LED_Y = 136.0
Z_TIP = ZC - PROUD + 0.5            # encoder shaft tip, 0.5 mm inside the dial's face
Z_ENC = Z_TIP + V["enc_shaft_l"]    # encoder body's mounting face = back of the dial carrier
Z_SW = ZPB + 1.0 + 0.1 + V["tact_h"]   # front face of the control board (key flange 1.0, 0.1 free play, switch)
BOARD = (SX - 11.0, SX + 11.0, 62.0, 141.0 - 0.6)
BOARD_HOLES = ((-7.0, 73.0), (7.0, 136.0))          # the first post stands clear of the dial carrier
AUX_Y = (115.5, 131.5)              # the auxiliary cable's lane where it crosses behind the LCD to the strip (16 wide)


def plate():
    def make():
        b = "strip_plate"
        c = ec.box(b, g.XS + 0.15, g.DOOR_GAP_X - 0.1, g.FY0 + 0.3, g.FY1 - 0.3, ZF, ZPB, "strip_blank", None)
        for i in range(4):
            c.append(g.cut(b, SX - 9, SX + 9, 14 + 5 * i, 16 + 5 * i, ZF - E, ZPB + E, f"strip_intake{i+1}"))
        c.append(g.cyl(b, [SX, g.DIAL_Y, ZF - E], V["knob_d"] + 1.2, 2.5 + 2 * E, "Z", "strip_dial_hole", "cut"))
        for i, y in enumerate(KEY_Y):
            c.append(g.cut(b, SX - 8.2, SX + 8.2, y - 4.7, y + 4.7, ZF - E, ZPB + E, f"strip_key_hole{i+1}"))
        c.append(g.cut(b, SX - 3, SX + 3, LED_Y - 0.8, LED_Y + 0.8, ZF - E, ZPB + E, "strip_led_window"))
        return c
    ec.NEW["strip_plate"] = make
    ec.COL["strip_plate"] = g.CHAR
    ec.LIDSET.append("strip_plate")
    for i, (dx, y) in enumerate(((-10.0, 8.8), (10.0, 144.2))):          # two, on a diagonal
        ec.joint_p(f"strip{i+1}", [SX + dx, y, ZF], "+Z", ["strip_plate"], "lid_display", 2.5, 8.0, lid=True, step="controls",
                   note="strip plate to the lid, visible graphite screw")


def dial():
    def knob():
        c = ec.cyl("knob", [SX, g.DIAL_Y, ZC - PROUD], "+Z", V["knob_d"], V["knob_h"], "knob_blank", None)
        c.append(g.cyl("knob", [SX, g.DIAL_Y - 6.5, ZC - PROUD - E], 7.0, 1.2 + E, "Z", "knob_dimple", "cut"))
        c.append(g.cyl("knob", [SX, g.DIAL_Y, Z_TIP], V["knob_bore_d"], V["knob_h"], "Z", "knob_shaft_bore", "cut"))
        # the key: a flat in the bore, 0.05 clear of the shaft's flat as drawn. It turns the shaft and makes the push fit
        c.append(g.add("knob", SX + V["enc_flat"] + 0.05, SX + 3.4, g.DIAL_Y - 2.7, g.DIAL_Y + 2.7, Z_TIP - 0.3, ZC - PROUD + V["knob_h"],
                       "knob_bore_flat"))
        return c

    def encoder():
        b = "PROXY_encoder"
        h = V["enc_body"] / 2
        c = ec.box(b, SX - h, SX + h, g.DIAL_Y - h, g.DIAL_Y + h, Z_ENC, Z_ENC + V["enc_body_h"], "enc_body", None)
        c.append(g.cyl(b, [SX, g.DIAL_Y, Z_ENC - V["enc_bush_l"]], 7.0, V["enc_bush_l"] + 0.2, "Z", "enc_bushing", "join"))
        c.append(g.cyl(b, [SX, g.DIAL_Y, Z_TIP], 6.0, V["enc_shaft_l"] - V["enc_bush_l"] + 0.2, "Z", "enc_shaft", "join"))
        c.append(g.cut(b, SX + V["enc_flat"], SX + 3.5, g.DIAL_Y - 3.5, g.DIAL_Y + 3.5, Z_TIP - E, Z_TIP + V["enc_flat_l"], "enc_shaft_flat"))
        c.append(g.cyl(b, [SX, g.DIAL_Y, Z_ENC - 2.0 - 2.0], 10.0, 2.0, "Z", "enc_nut", "join"))
        return c

    def carrier():
        b = "dial_carrier"
        c = ec.box(b, g.SP0 + 0.2, g.SP1 - 0.2, g.DIAL_Y - 16, g.DIAL_Y + 16, Z_ENC - 2.0, Z_ENC, "dial_carrier_blank", None)
        c.append(g.cyl(b, [SX, g.DIAL_Y, Z_ENC - 2.0 - E], 7.3, 2.0 + 2 * E, "Z", "dial_carrier_hole", "cut"))
        return c
    ec.NEW["knob"], ec.NEW["dial_carrier"], ec.PROX["PROXY_encoder"] = knob, carrier, encoder
    ec.COL.update({"knob": g.CHAR, "dial_carrier": g.CHAR, "PROXY_encoder": "#6a6f78"})
    ec.LIDSET.extend(["knob", "dial_carrier", "PROXY_encoder"])
    for i, dy in enumerate((-11.5, 11.5)):          # posts from the lid's back wall carry the encoder's push load
        p = [SX, g.DIAL_Y + dy, Z_ENC - 2.0]
        ec.join("lid_display", ec.cyl("lid_display", [SX, g.DIAL_Y + dy, Z_ENC + 0.1], "+Z", 8.0, g.ZB - Z_ENC, f"dial_post{i+1}", "join"))
        ec.joint_p(f"dial{i+1}", p, "+Z", ["dial_carrier"], "lid_display", 2.1, 8.0, lid=True, step="controls",
                   note="dial carrier to a post on the lid's back wall")
    # the encoder's pins end 0.6 mm short of the back wall: a shallow relief gives the solder joints room
    ec.cut("lid_display", ec.box("lid_display", SX - 7, SX + 7, g.DIAL_Y - 8, g.DIAL_Y + 8, g.ZB - E, g.ZB + 1.5, "enc_pin_relief"))


def keys():
    for i, y in enumerate(KEY_Y):
        b = f"button{i+1}"

        def cap(b=b, y=y):
            c = ec.box(b, SX - 8, SX + 8, y - 4.5, y + 4.5, ZC - PROUD, ZPB + E, b + "_cap", None)
            c.append(g.add(b, SX - 9.2, SX + 9.2, y - 5.7, y + 5.7, ZPB + 0.05, ZPB + 1.0, b + "_flange"))
            return c
        ec.NEW[b] = cap
        ec.COL[b] = g.ORANGE if i == 3 else g.CHAR
        ec.LIDSET.append(b)
        t = f"PROXY_tact{i+1}"
        ec.PROX[t] = (lambda t=t, y=y: ec.box(t, SX - 3, SX + 3, y - 3, y + 3, Z_SW - V["tact_h"] + 1.2, Z_SW, t + "_body", None)
                      + [g.cyl(t, [SX, y, Z_SW - V["tact_h"]], 3.5, 1.4, "Z", t + "_actuator", "join")])
        ec.COL[t] = "#6a6f78"
        ec.LIDSET.append(t)
    x0, x1, y0, y1 = BOARD
    holes = BOARD_HOLES
    ec.PROX["PROXY_ctrl_board"] = lambda: (ec.box("PROXY_ctrl_board", x0, x1, y0, y1, Z_SW, Z_SW + 1.6, "ctrl_board_blank", None)
                                           + [g.cyl("PROXY_ctrl_board", [SX + dx, y, Z_SW - E], 3.2, 1.6 + 2 * E, "Z", f"ctrl_board_hole{k+1}", "cut")
                                              for k, (dx, y) in enumerate(holes)])
    ec.PROX["PROXY_led"] = lambda: ec.cyl("PROXY_led", [SX, LED_Y, ZPB + 0.4], "+Z", 3.0, Z_SW - ZPB - 0.4, "led_blank", None)
    ec.COL.update({"PROXY_ctrl_board": "#2f6f4a", "PROXY_led": "#d8d8d8"})
    ec.LIDSET.extend(["PROXY_ctrl_board", "PROXY_led"])
    for i, (dx, y) in enumerate(holes):
        ec.join("lid_display", ec.cyl("lid_display", [SX + dx, y, Z_SW + 1.7], "+Z", 8.0, g.ZB - Z_SW - 1.7 + E, f"board_post{i+1}", "join"))
        p = [SX + dx, y, Z_SW]
        fid = f"board{i+1}"
        ec.joint_p(fid, p, "+Z", [], "lid_display", 1.7, 8.0, head="btn", lid=True, step="controls",
                   note="control board to a post on the lid's back wall (hole in the perfboard)")


def aux_cable():
    """The auxiliary FFC leaves the hinge chamber with the DSI cable, crosses behind the LCD and enters the strip cavity."""
    import eng_cable as cab
    import eng_lcd as lcd
    zr = lcd.ZT + lcd.BAR_T + 1.8             # behind the panel, its DSI connector and the DSI cable
    y0, y1 = AUX_Y                            # the lane passes 1.5 mm clear of the LCD's rear right post (Y 107 .. 114)
    ec.cut("lid_display", ec.box("lid_display", 146.0 - E, g.SP0 + E, y0 - 2.0, y1 + 2.0, zr - 1.5, zr + 2.5, "aux_cable_pass"))

    def run():
        b = "PROXY_ffc_aux_lid"
        t = V["ffc_t"]
        c = ec.box(b, cab.CX0, cab.CX1, y0, y1, zr, zr + 2 * t, b + "_fold", None)
        c.append(g.add(b, cab.CX1 - 0.5, SX - 9.5, y0, y1, zr, zr + t, b + "_cross"))
        return c
    ec.PROX["PROXY_ffc_aux_lid"] = run
    ec.PROX["PROXY_aux_breakout_lid"] = lambda: ec.box("PROXY_aux_breakout_lid", SX - 10, SX + 10, 96.0, 130.0, Z_SW + 1.8, Z_SW + 6.8,
                                                         "aux_breakout_lid_blank", None)
    ec.COL.update({"PROXY_ffc_aux_lid": "#e8e8e8", "PROXY_aux_breakout_lid": "#2f6f4a"})
    ec.LIDSET.extend(["PROXY_ffc_aux_lid", "PROXY_aux_breakout_lid"])


def optional_parts():
    """Two printed parts for a strip with no electronics behind it. They are not in the assembly (which shows the electronics
    fitted); manufacture.py builds them beside it, exports them and rolls them back.
      optional_ctrl_blank  the control board's outline on the same two posts, with four pads where the switches would be
      optional_dial_pin    a block trapped between the dial carrier and the lid's back wall, with the encoder's bushing and D-shaft
    """
    x0, x1, y0, y1 = BOARD
    b = "optional_ctrl_blank"
    c = ec.box(b, x0, x1, y0, y1, Z_SW, Z_SW + 1.6, b + "_plate", None)
    for k, (dx, y) in enumerate(BOARD_HOLES):
        c.append(g.cyl(b, [SX + dx, y, Z_SW - E], 3.4, 1.6 + 2 * E, "Z", f"{b}_hole{k+1}", "cut"))
    for i, y in enumerate(KEY_Y):
        c.append(g.add(b, SX - 4.0, SX + 4.0, y - 4.0, y + 4.0, Z_SW - V["tact_h"], Z_SW + 0.2, f"{b}_pad{i+1}"))
    p = "optional_dial_pin"
    d = ec.box(p, SX - 10.0, SX + 10.0, g.DIAL_Y - 7.0, g.DIAL_Y + 7.0, Z_ENC, g.ZB - 0.4, p + "_block", None)
    d.append(g.cyl(p, [SX, g.DIAL_Y, Z_ENC - 2.2], 7.0, 2.4, "Z", p + "_neck", "join"))
    d.append(g.cyl(p, [SX, g.DIAL_Y, Z_TIP], 6.0, Z_ENC - 2.0 - Z_TIP, "Z", p + "_shaft", "join"))
    d.append(g.cut(p, SX + V["enc_flat"], SX + 3.5, g.DIAL_Y - 3.5, g.DIAL_Y + 3.5, Z_TIP - E, Z_TIP + V["enc_flat_l"], p + "_flat"))
    return {b: c, p: d}


def build():
    ec.DROP.update({"strip_plate", "dial_carrier", "knob", "button1", "button2", "button3", "button4"})
    plate()
    dial()
    keys()
    aux_cable()
    assert Z_ENC + V["enc_body_h"] + V["enc_pin"] < g.ZB + 1.5, "encoder pins must end inside the relief"
