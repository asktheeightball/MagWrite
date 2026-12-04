"""Centre control strip (finding M12): real parts behind the fascia instead of cosmetic blocks.

  intake slots | jog dial on an EC11 encoder | three keys + one orange key on 6 x 6 tact switches | one LED
Everything behind the keys is printed or already owned (owner, 2026-12-02: no perfboard, no breakout boards): the four
6 x 6 x 9 mm tact switches (PartPicker HW-036) and a 3 mm LED sit in a printed tray, and are wired with jumper wires.
The encoder mount is still drawn for a bare EC11 with a threaded bushing; the module bought (DFRobot SEN0235) has to be
measured before it is known to fit. Wiring and the stock device-tree overlays are in docs/ELECTRICAL.md.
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
Z_SW = ZPB + 1.0 + 0.1 + V["tact_h"]   # front face of the switch tray (key flange 1.0, 0.1 free play, switch)
TRAY_T = 2.0                        # printed switch tray, in place of the perfboard
BOARD = (SX - 11.0, SX + 11.0, 68.5, 141.0 - 0.6)   # it starts behind the dial carrier's end: with 9 mm switches they are at one depth
BOARD_HOLES = ((-7.0, 72.0), (7.0, 136.0))          # the first post stands clear of the dial carrier
TACT_BODY = 3.5                     # switch body height; the rest of tact_h is its plunger
LEG_Y, LEG_X = 3.25, 3.0            # switch legs: two rows 6.5 apart; each row gets one slot this far either side of centre
LED_TOWER = 4.0                     # tube on the tray that carries the 3 mm LED forward to just behind its window
AUX_Y = (115.5, 131.5)              # the auxiliary cable's lane where it crosses behind the LCD to the strip (16 wide)


def plate():
    """The control strip is the right-hand end of the one fascia (body lcd_bezel): LCD bezel and strip in one part."""
    b = "lcd_bezel"
    ec.join(b, g.add(b, g.XS - 0.15 - 0.5, g.DOOR_GAP_X - 0.1, g.FY0 + 0.3, g.FY1 - 0.3, ZF, ZPB, "fascia_strip_end"))
    for i in range(4):
        ec.cut(b, g.cut(b, SX - 9, SX + 9, 14 + 5 * i, 16 + 5 * i, ZF - E, ZPB + E, f"strip_intake{i+1}"))
    ec.cut(b, g.cyl(b, [SX, g.DIAL_Y, ZF - E], V["knob_d"] + 1.2, 2.5 + 2 * E, "Z", "strip_dial_hole", "cut"))
    for i, y in enumerate(KEY_Y):
        ec.cut(b, g.cut(b, SX - 8.2, SX + 8.2, y - 4.7, y + 4.7, ZF - E, ZPB + E, f"strip_key_hole{i+1}"))
    ec.cut(b, g.cut(b, SX - 3, SX + 3, LED_Y - 0.8, LED_Y + 0.8, ZF - E, ZPB + E, "strip_led_window"))
    for i, (dx, y) in enumerate(((-10.0, 8.8), (10.0, 144.2))):          # two, on a diagonal
        ec.joint_i(f"strip{i+1}", [SX + dx, y, ZF], "+Z", [b], "lid_display", 2.5, 10.0, lid=True, step="controls",
                   note="strip end of the fascia to the lid, visible screw; heat-set insert, as the bezel's four")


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
        ec.joint_p(f"dial{i+1}", p, "+Z", ["dial_carrier"], "lid_display", 2.1, 10.0, lid=True, step="controls",
                   note="dial carrier to a post on the lid's back wall")
    # the encoder's pins end 0.6 mm short of the back wall: a shallow relief gives the solder joints room
    ec.cut("lid_display", ec.box("lid_display", SX - 7, SX + 7, g.DIAL_Y - 8, g.DIAL_Y + 8, g.ZB - E, g.ZB + 1.5, "enc_pin_relief"))


WEB_W, WEB_T = 3.0, 0.4             # webs that join the three plain keys: two layers thick, on the print bed


def web_numbers(travel=0.3):
    """Strain in a web and the extra force it adds when one key is pressed while its neighbour stays put."""
    out = []
    for a, b_ in zip(KEY_Y[:2], KEY_Y[1:3]):
        span = (b_ - a) - 9.0
        k = 12 * V["print_E"] * (WEB_W * WEB_T ** 3 / 12) / span ** 3
        out.append(dict(span=span, strain_pct=round(100 * 3 * WEB_T * travel / span ** 2, 2), force_N=round(k * travel, 2)))
    return out


def keys():
    """Keys 1 to 3 are one printed strip: three caps joined by thin webs behind the fascia. The orange key is its own part."""
    def _cap(b, y, tag, new):
        c = (ec.box(b, SX - 8, SX + 8, y - 4.5, y + 4.5, ZC - PROUD, ZPB + E, tag + "_cap", None) if new
             else [g.add(b, SX - 8, SX + 8, y - 4.5, y + 4.5, ZC - PROUD, ZPB + E, tag + "_cap")])
        c.append(g.add(b, SX - 9.2, SX + 9.2, y - 4.5, y + 4.5, ZPB + 0.05, ZPB + 1.0, tag + "_flange"))   # flanges at the two sides only
        return c

    def strip():
        b = "key_strip"
        c = _cap(b, KEY_Y[0], "key1", True)
        for i in (1, 2):                 # each web is joined to the cap already there, then the next cap is joined to the web
            a, e = KEY_Y[i - 1], KEY_Y[i]
            c.append(g.add(b, SX - WEB_W / 2, SX + WEB_W / 2, a + 4.5 - 0.3, e - 4.5 + 0.3, ZPB + 1.0 - WEB_T, ZPB + 1.0, f"key_web{i}"))
            c += _cap(b, e, f"key{i+1}", False)
        return c
    ec.NEW["key_strip"] = strip
    ec.NEW["button4"] = lambda: _cap("button4", KEY_Y[3], "button4", True)
    ec.COL.update({"key_strip": g.CHAR, "button4": g.ORANGE})
    ec.LIDSET.extend(["key_strip", "button4"])
    assert all(w["strain_pct"] <= 1.5 for w in web_numbers()), web_numbers()
    for i, y in enumerate(KEY_Y):
        t = f"PROXY_tact{i+1}"
        ec.PROX[t] = (lambda t=t, y=y: ec.box(t, SX - 3, SX + 3, y - 3, y + 3, Z_SW - TACT_BODY, Z_SW, t + "_body", None)
                      + [g.cyl(t, [SX, y, Z_SW - V["tact_h"]], 3.5, V["tact_h"] - TACT_BODY + 0.2, "Z", t + "_actuator", "join")])
        ec.COL[t] = "#6a6f78"
        ec.LIDSET.append(t)
    x0, x1, y0, y1 = BOARD
    holes = BOARD_HOLES
    assert y0 >= g.DIAL_Y + 16 + 0.4, "the tray starts behind the dial carrier's end"

    def tray():
        """Flat plate the four switches stand on, legs through slots, and the LED's tube. Prints flat on its back."""
        b = "switch_tray"
        c = ec.box(b, x0, x1, y0, y1, Z_SW, Z_SW + TRAY_T, "switch_tray_blank", None)
        for k, y in enumerate(KEY_Y):
            for j, dy in enumerate((-LEG_Y, LEG_Y)):
                c.append(g.cut(b, SX - LEG_X, SX + LEG_X, y + dy - 0.7, y + dy + 0.7, Z_SW - E, Z_SW + TRAY_T + E, f"tray_leg_slot{k+1}{'ab'[j]}"))
        c.append(g.cyl(b, [SX, LED_Y, Z_SW - LED_TOWER], 6.4, LED_TOWER + E, "Z", "tray_led_tube", "join"))
        c.append(g.cyl(b, [SX, LED_Y, Z_SW - LED_TOWER - E], 3.3, LED_TOWER + TRAY_T + 2 * E, "Z", "tray_led_bore", "cut"))
        return c
    ec.NEW["switch_tray"] = tray
    # 3 mm LED, pushed in from the front: its rim sits on the tube's tip, its legs come out behind the tray
    ec.PROX["PROXY_led"] = lambda: ec.cyl("PROXY_led", [SX, LED_Y, Z_SW - LED_TOWER - 4.5], "+Z", 3.0, 4.45, "led_blank", None)
    ec.COL.update({"switch_tray": g.CHAR, "PROXY_led": "#d8d8d8"})
    ec.LIDSET.extend(["switch_tray", "PROXY_led"])
    assert Z_SW - LED_TOWER - 4.5 >= ZPB + 0.5, "the LED's tip stays behind the fascia"
    for i, (dx, y) in enumerate(holes):
        ec.join("lid_display", ec.cyl("lid_display", [SX + dx, y, Z_SW + TRAY_T + 0.1], "+Z", 8.0, g.ZB - Z_SW - TRAY_T - 0.1 + E, f"board_post{i+1}", "join"))
        ec.joint_p(f"board{i+1}", [SX + dx, y, Z_SW], "+Z", ["switch_tray"], "lid_display", TRAY_T + 0.1, 10.0, lid=True, step="controls",
                   note="switch tray to a post on the lid's back wall")


def aux_cable():
    """The control wires leave the hinge chamber with the DSI cable, cross behind the LCD and enter the strip cavity."""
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
    ec.COL.update({"PROXY_ffc_aux_lid": "#e8e8e8"})
    ec.LIDSET.extend(["PROXY_ffc_aux_lid"])


def build():
    ec.DROP.update({"strip_plate", "dial_carrier", "knob", "button1", "button2", "button3", "button4"})
    plate()
    dial()
    keys()
    aux_cable()
    assert Z_ENC + V["enc_body_h"] + V["enc_pin"] < g.ZB + 1.5, "encoder pins must end inside the relief"
