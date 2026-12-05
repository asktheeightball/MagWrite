#!/usr/bin/env python3
"""MagWrite MW-02: generate SolidCraft command scripts from registry.py.

Frame (device closed, sitting on the desk, seen from the typing side):
  X to the right, Y toward the rear, Z up. Origin: front-left-bottom corner.
The lid is modelled CLOSED so that closed-state interference is checked directly;
open states rotate the lid group about the hinge axis (and the audio door about its own).

Every body is a list of commands; a "state" picks bodies and adds moves.
Printed parts and PROXY solids (true-scale stand-ins for bought hardware) are kept apart.
"""
import json
import os

from registry import V

HERE = os.path.dirname(os.path.abspath(__file__))
E = V["eps"]

# ------------------------------------------------------------------ derived
W = V["W"]
WALL = V["wall"]
FLOOR = V["floor"]
KX0 = (W - (V["kb_w"] + 2 * V["kb_clr"])) / 2          # keyboard pocket
KX1 = W - KX0
KY0 = WALL
KY1 = KY0 + V["kb_d"] + 2 * V["kb_clr"]
RY0 = KY1 + WALL                                        # rear zone starts
ZC = FLOOR + V["kb_h"] + V["close_gap"]                 # parting plane = lid inner face (closed)
DECK_Z1 = V["deck_z"]
DECK_Z0 = DECK_Z1 - V["deck_t"]

# left side (DATA / NETWORK): lip | shutter groove | garage | panel | Pi
S_LIP = V["track_lip"]
S_GROOVE1 = S_LIP + V["shutter_t"] + 0.4
S_PANEL0 = S_GROOVE1 + V["garage_side"]
S_PANEL1 = S_PANEL0 + 2.0
PX0 = S_PANEL0 + 0.5 + V["pi_usb_over"]                 # Pi board, USB end (faces -X)
PX1 = PX0 + V["pi_l"]                                   # Pi board, SD/DSI end
PY0 = RY0 + 1.5                                         # Pi GPIO edge
PY1 = PY0 + V["pi_w"]                                   # Pi power/HDMI/AV edge (faces rear)
PZ0 = FLOOR + V["pi_standoff"]
PZ1 = PZ0 + V["pi_pcb_t"]
# rear (POWER / AUX): Pi | panel | garage | shutter groove | lip
R_PANEL0 = PY1 + 1.0
R_PANEL1 = R_PANEL0 + 2.0
R_GROOVE0 = R_PANEL1 + V["garage_rear"]
R_GROOVE1 = R_GROOVE0 + V["shutter_t"] + 0.4
D = R_GROOVE1 + S_LIP                                   # overall depth
AY = D - V["hinge_r"]                                   # hinge axis
AZ = ZC + V["hinge_r"]
LY1 = AY - 10.0                                         # lid housings end here; the spine takes over
ZL = ZC + V["lid_t_lcd"]
ZA = ZC + V["lid_t_audio"]
XS = W / 2                                              # lid seam and base seam
SDZ1 = PX1 + 20.5                                       # SD / ribbon zone ends, bank partition starts
BKX0 = SDZ1 + 2.0                                       # bank bay
BKX1 = W - WALL
BKY1 = R_GROOVE0 - 3.0                                  # bank bay rear wall (the parked rear shutter is behind it)
RW0, RW1 = PX1 - 62.5, PX1 - 2.5                        # rear window (X)
SW0, SW1 = PY0 + 0.5, PY1 - 0.5                         # side window (Y)
# lid layout
LCD_CX, LCD_CY = 77.0, 75.0
BAY_X0, BAY_X1 = 190.0, 190.0 + V["bay_w"]
BAY_Y0 = 9.0
BAY_Y1 = BAY_Y0 + V["bay_h"]
BAY_Z0 = ZC + 3.5
BAY_Z1 = BAY_Z0 + V["bay_d"]
# one fascia across the whole lid face: bezel | control strip | amber door | latch rail, all in one recess
FX0, FX1 = 5.7, W - 5.7
FY0, FY1 = 5.0, 148.0
DOOR_GAP_X = BAY_X0 - 6.7                               # the door's hinge-edge sweeps a 3 mm arc: keep it empty
SX = (XS + DOOR_GAP_X) / 2                              # control strip centreline
ZB = ZA - 3.5                                           # inner face of the lid back
SLOT_X0, SLOT_P, SLOT_N = 14.5, 8.0, 17                 # back vent grille: SLOT_N slots per lid half
SLOT_Y0, SLOT_Y1 = 21.5, 94.5
TIE = (98.0, 198.0, 108.0, 152.0)                       # spec plate on the back; it also bridges the lid seam
# slide-out rear rail (replaces the fold-out feet): the stowed bar is the rear foot and the base's lower trim
BAR_Y0 = D - 8.0
BAR_Z1 = 1.8
RAIL_CX = {"l": 14.0, "r": W - 14.0}

DERIVED = {k: round(v, 3) for k, v in dict(
    W=W, D=D, ZC=ZC, closed_h_lcd=ZL, closed_h_audio=ZA, lid_len=AY, hinge_y=AY, hinge_z=AZ,
    kb_pocket_w=KX1 - KX0, kb_pocket_d=KY1 - KY0, pi_x0=PX0, pi_x1=PX1, pi_y0=PY0, pi_y1=PY1,
    bank_bay_l=BKX1 - BKX0, bank_bay_w=BKY1 - RY0, bank_bay_h=DECK_Z0 - FLOOR).items()}


# ------------------------------------------------------------------ helpers
def C(command, **params):
    return {"command": command, "params": params}


def box(body, x0, x1, y0, y1, z0, z1, name, op=None):
    p = dict(length=round(x1 - x0, 4), width=round(y1 - y0, 4), height=round(z1 - z0, 4),
             corner=[round(x0, 4), round(y0, 4), round(z0, 4)], name=name)
    if op:
        p["operation"] = op
        p["targets"] = [body]
    else:
        p["body_name"] = body
    return C("solid.box", **p)


_n = [0]


def uid(prefix):
    _n[0] += 1
    return f"{prefix}_{_n[0]}"


def cut(body, x0, x1, y0, y1, z0, z1, name=None):
    return box(body, x0, x1, y0, y1, z0, z1, name or uid(body + "_cut"), "cut")


def add(body, x0, x1, y0, y1, z0, z1, name=None):
    return box(body, x0, x1, y0, y1, z0, z1, name or uid(body + "_add"), "join")


def cyl(body, base, dia, height, axis, name, op=None):
    p = dict(diameter=dia, height=round(height, 4), base=[round(b, 4) for b in base], axis=axis, name=name)
    if op:
        p["operation"] = op
        p["targets"] = [body]
    else:
        p["operation"] = "new"
        p["body_name"] = body
    return C("solid.cylinder", **p)


def slats(body, x0, y0, y1, z0, z1, count, name, pitch=7.0, w=3.0):
    return [cut(body, x0, x0 + w, y0, y1, z0, z1, name),
            C("solid.pattern.rectangular", features=[name], dir1=[1, 0, 0], count1=str(count), spacing1=pitch)]


def chamfer(body, edges, dist, name):
    return C("solid.chamfer", body=body, distance=dist, tangent_chain=False, name=name,
             edges=[[round(c, 3) for c in e] for e in edges])


def yz_prism(body, pts, x0, length, name, op):
    """Extrude a closed polygon drawn on the YZ plane (sketch x = Y, sketch y = Z) along +X."""
    sk = "sk_" + name
    p = [list(q) for q in pts]
    return [C("sketch.create", plane="YZ", offset=x0, name=sk),
            C("sketch.line", closed=True, points=p),
            C("sketch.solve"), C("sketch.finish"),
            C("solid.extrude", sketch=sk, distance=length, operation=op, targets=[body], name=name)]


def slashes(prefix, x0, yc, z0, z1, lean):
    """Three slanted bars, the MAGWRITE /// mark. Each is its own inlay body."""
    out = {}
    for i in range(3):
        b = f"{prefix}{i+1}"
        cx = x0 + 3.2 * i
        out[b] = (lambda b=b, cx=cx: [box(b, cx - 0.8, cx + 0.8, yc - 3, yc + 3, z0, z1, b + "_blank"),
                                      C("solid.move", bodies=[b], axis=[0, 0, 1], angle=lean,
                                        origin=[cx, yc, 0], name=b + "_lean")])
    return out


# printed friction hinge: lid ear between two base leaves, clamped by an M5 screw (see hinge_ear)
EAR = {"l": (9.2, 14.8), "r": (W - 14.8, W - 9.2)}
STOP = V["open_angle"] + 1.0
HEEL = (9.0 - 8.0 * 0.4226) / 0.9063 - 0.2      # heel length that lands on the slot floor at the open stop


def hinge_ear(nm):
    """Lid half of the hinge. A separate wear part: prints flat on its side so the layers wrap the screw."""
    b = f"hinge_ear_{nm}"
    e0, e1 = EAR[nm]
    c = [box(b, e0, e1, LY1 - 14.7, LY1 + 0.5, ZC + 4.3, ZC + 15.7, b + "_tang")]
    c.append(add(b, e0, e1, LY1, AY, ZC + 0.2, ZC + 16, b + "_web"))
    c.append(cyl(b, [e0, AY, AZ], 2 * V["hinge_r"] - 0.4, e1 - e0, "X", b + "_barrel", "join"))
    c.append(add(b, e0, e1, AY - 1, AY + HEEL, AZ, AZ + 8, b + "_stop_heel"))
    c.append(cyl(b, [e0 - E, AY, AZ], V["hinge_pin_d"] + 0.3, e1 - e0 + 2 * E, "X", b + "_bore", "cut"))
    return c


# ====================================================================== BASE
def base():
    b = "base"
    c = [box(b, 0, W, 0, D, 0, ZC, "base_blank")]
    ch = V["chamf"]
    c.append(chamfer(b, [[0, 0, ZC / 2], [W, 0, ZC / 2], [0, D, ZC / 2], [W, D, ZC / 2]], ch, "base_corners"))
    c.append(chamfer(b, [[W / 2, 0, 0]], 4.0, "base_front_toe"))
    # sloped parting line: low front lip rising to full height
    c += yz_prism(b, [(-E, V["lip_h"]), (KY0, V["lip_h"]), (V["ramp_y"], ZC), (V["ramp_y"], ZC + E), (-E, ZC + E)],
                  -E, W + 2 * E, "base_ramp", "cut")
    c.append(cut(b, KX0, KX1, KY0, KY1, FLOOR, ZC + E, "kb_pocket"))
    # rear zone: Pi bay, SD/ribbon zone, bank bay
    c.append(cut(b, S_PANEL1, BKX1, RY0, R_PANEL0, FLOOR, ZC + E, "rear_cavity"))
    c.append(cut(b, S_PANEL1, BKX1, R_PANEL0 - E, AY - 9, DECK_Z0, ZC + E, "deck_ledge"))
    c.append(cut(b, PX1 + 0.5, BKX1, R_PANEL0 - E, BKY1, FLOOR, DECK_Z0 + E, "bank_bay_rear"))
    c.append(add(b, SDZ1, BKX0, RY0 - 0.5, BKY1 + 0.5, FLOOR - 0.5, DECK_Z0, "bank_partition"))
    c.append(cut(b, SDZ1 - E, BKX0 + E, PY1 - 12, BKY1 - 4, 8, 18, "partition_cable_notch"))
    # top rear rail seat (the rail is its own part and ties the two base halves)
    c.append(cut(b, 22, W - 22, AY - 9, D + E, DECK_Z0 + 0.5, ZC + E, "rail_seat"))
    # hinge knuckles on the two rear towers
    for nm, x0 in (("l", WALL), ("r", W - 22)):
        c.append(add(b, x0, x0 + 19, AY - 8, D, ZC - 1, AZ, f"tower_{nm}"))
        c.append(cyl(b, [x0, AY, AZ], 2 * V["hinge_r"], 19, "X", f"knuckle_{nm}", "join"))
        c.append(cyl(b, [x0 - 1, AY, AZ], V["hinge_pin_d"] + 0.3, 21, "X", f"knuckle_{nm}_bore", "cut"))
        # slot between the two tower leaves for the lid's hinge ear (three friction faces per side)
        e0, e1 = EAR[nm]
        c.append(cut(b, e0 - 0.2, e1 + 0.2, AY - 9, D + E, ZC - 1, AZ + 9, f"ear_slot_{nm}"))
    # bank cartridge opening, right wall
    c.append(cut(b, BKX1 - E, W + E, RY0 + 0.5, BKY1 - 0.4, FLOOR, DECK_Z0, "bank_door"))
    # POWER / AUX: panel slot, garage, captive shutter groove, window, thumb slot
    c.append(cut(b, RW0 - 4, PX1 + 0.5 + E, R_PANEL0, R_PANEL1, FLOOR, DECK_Z0, "rear_panel_slot"))
    c.append(cut(b, RW0, RW1, R_PANEL1 - E, R_GROOVE0 + E, 5, 27, "rear_garage"))
    c.append(cut(b, RW0 - 2, RW1 + 64, R_GROOVE0, R_GROOVE1, 4, 28, "rear_groove"))
    c.append(cut(b, RW0, RW1, R_GROOVE1 - E, D + E, 5.5, 26.5, "rear_window"))
    c.append(cut(b, RW0, RW1 + 60, R_GROOVE1 - E, D + E, 13, 19, "rear_thumb_slot"))
    c.append(cut(b, PX1 - 4, PX1 + 1.5, R_PANEL1 + 1.5, BKY1, 8, 18, "pigtail_notch"))
    # DATA / NETWORK
    c.append(cut(b, S_PANEL0, S_PANEL1 + E, RY0 + 0.5, PY1 + 0.5, FLOOR, DECK_Z0, "side_panel_slot"))
    c.append(cut(b, S_GROOVE1 - E, S_PANEL0 + E, SW0, SW1, 5, 27, "side_garage"))
    c.append(cut(b, S_LIP, S_GROOVE1, SW0 - 59.5, SW1 + 2, 4, 28, "side_groove"))
    c.append(cut(b, -E, S_LIP + E, SW0, SW1, 5.5, 26.5, "side_window"))
    c.append(cut(b, -E, S_LIP + E, SW0 - 57.5, SW1, 13, 19, "side_thumb_slot"))
    # keyboard: finger recesses and a PLACEHOLDER notch for the rear USB-C/switch (position unknown)
    c.append(cut(b, KX0 - 10, KX0 + E, 35, 70, 22, ZC + E, "finger_l"))
    c.append(cut(b, KX1 - E, KX1 + 10, 35, 70, 22, ZC + E, "finger_r"))
    # TH40 USB-C and mode switch are at the LEFT end of its rear edge (reviewers; no mm figure): position is a PLACEHOLDER
    c.append(cut(b, KX0 + 12, KX0 + 52, KY1 - E, RY0 + E, DECK_Z1, ZC + E, "kb_port_notch_PLACEHOLDER"))
    # Pi: standoffs, microSD service opening in the floor, floor vents
    hx, hy = V["pi_hole_inset"], V["pi_hole_inset"]
    for i, (dx, dy) in enumerate([(0, 0), (V["pi_hole_dx"], 0), (0, V["pi_hole_dy"]), (V["pi_hole_dx"], V["pi_hole_dy"])]):
        c.append(cyl(b, [PX1 - hx - dx, PY1 - hy - dy, FLOOR - 0.5], 6.0, V["pi_standoff"] + 0.5, "Z",
                     f"pi_standoff{i+1}", "join"))
    sdy = PY1 - V["pi_sd_y"]
    c.append(cut(b, PX1 - 5.5, PX1 + 16.5, sdy - 10.5, sdy + 10.5, -E, FLOOR + E, "sd_opening"))
    c += slats(b, 31, PY0 + 6, PY1 - 6, -E, FLOOR + E, 9, "floor_vent")
    c.append(cut(b, 30, W - 30, -E, 1.0, 6, 8, "accent_groove"))
    c.append(cut(b, 5.7, W - 5.7, BAR_Y0 - 0.3, D + E, -E, BAR_Z1 + 0.2, "rear_bar_seat"))
    # option 2: the front pinstripe turns the corners; index marks show where each shutter's grip sits when shut
    c.append(cut(b, -E, 0.6, 8, 44, 6, 8, "stripe_groove_l"))
    c.append(cut(b, W - 0.6, W + E, 8, 44, 6, 8, "stripe_groove_r"))
    c.append(cut(b, RW0 + 2, RW0 + 8, D - 0.6, D + E, 2.4, 3.8, "index_pocket_rear"))
    c.append(cut(b, -E, 0.6, SW1 - 8, SW1 - 2, 2.4, 3.8, "index_pocket_side"))
    return c


def base_rail():
    b = "base_rail"
    c = [box(b, 22.3, W - 22.3, AY - 8.8, D, DECK_Z0 + 0.5, ZC - 1, "rail_blank")]
    c.append(cut(b, PX1 + 0.5, PX1 + 19.5, AY - 9, AY + 2, DECK_Z0, ZC, "rail_ribbon_slot_UNRESOLVED"))
    return c


def deck_pi():
    b = "deck_pi"
    c = [box(b, S_PANEL1 + 0.3, BKX0 - 0.3, RY0 + 0.3, AY - 9.3, DECK_Z0, DECK_Z1, "deck_pi_blank")]
    c += slats(b, 24, PY0 + 6, PY1 - 6, DECK_Z0 - E, DECK_Z1 + E, 10, "deck_vent")
    c.append(cut(b, PX1 + 0.5, PX1 + 19.5, PY1 - 12, AY - 8, DECK_Z0 - E, DECK_Z1 + E, "deck_ribbon_slot"))
    return c


def deck_bank():
    return [box("deck_bank", BKX0 + 0.3, BKX1 - 0.3, RY0 + 0.3, AY - 9.3, DECK_Z0, DECK_Z1, "deck_bank_blank")]


def io_rear():
    b = "io_rear"
    c = [box(b, RW0 - 3.7, PX1 + 0.2, R_PANEL0, R_PANEL1, FLOOR + 0.2, DECK_Z0 - 0.2, "io_rear_blank")]
    for nm, xc, hw, z1 in (("musb", PX1 - V["pi_musb_x"], 4.6, PZ1 + 3.6), ("hdmi", PX1 - V["pi_hdmi_x"], 8.2, PZ1 + 7.0),
                           ("av", PX1 - V["pi_jack_x"], 3.8, PZ1 + 6.6)):
        c.append(cut(b, xc - hw, xc + hw, R_PANEL0 - E, R_PANEL1 + E, PZ1 - 0.3, z1, "io_rear_" + nm))
    return c


def io_side():
    b = "io_side"
    c = [box(b, S_PANEL0, S_PANEL1, RY0 + 0.8, PY1 + 0.2, FLOOR + 0.2, DECK_Z0 - 0.2, "io_side_blank")]
    for nm, yc, hw, h in (("eth", PY1 - V["pi_eth_y"], 8.3, V["pi_eth_h"]), ("usb1", PY1 - V["pi_usb1_y"], 7.5, V["pi_usb_h"]),
                          ("usb2", PY1 - V["pi_usb2_y"], 7.5, V["pi_usb_h"])):
        c.append(cut(b, S_PANEL0 - E, S_PANEL1 + E, yc - hw, yc + hw, PZ1 - 0.3, PZ1 + h + 0.4, "io_side_" + nm))
    return c


def shutter_rear():
    b = "shutter_rear"
    c = [box(b, RW0 - 1, RW1 + 1, R_GROOVE0 + 0.2, R_GROOVE1 - 0.2, 4.3, 27.7, "shutter_rear_blank")]
    for i in range(3):
        c.append(add(b, RW0 + 2 + 2.3 * i, RW0 + 3.4 + 2.3 * i, R_GROOVE1 - 0.7, D + 0.4, 13.5, 18.5, f"shutter_rear_rib{i+1}"))
    return c


def shutter_side():
    b = "shutter_side"
    c = [box(b, S_LIP + 0.2, S_GROOVE1 - 0.2, SW0 - 1, SW1 + 1, 4.3, 27.7, "shutter_side_blank")]
    for i in range(3):
        c.append(add(b, -0.4, S_LIP + 0.7, SW1 - 8 + 2.3 * i, SW1 - 6.6 + 2.3 * i, 13.5, 18.5, f"shutter_side_rib{i+1}"))
    return c


def bank_carrier():
    b = "bank_carrier"
    c = [box(b, BKX0 + 0.5, W, RY0 + 1.0, BKY1 - 0.9, FLOOR + 0.2, DECK_Z0 - 0.3, "carrier_blank")]
    c.append(cut(b, BKX0 + 2.1, BKX1, RY0 + 2.6, BKY1 - 2.5, FLOOR + 1.8, DECK_Z0, "carrier_cavity"))
    c.append(cut(b, BKX0, BKX0 + 3, PY1 - 12, BKY1 - 4, 8, 18, "carrier_cable_notch"))
    c.append(cut(b, W - 1.0, W + E, 125, 157, 10, 20, "carrier_pull_seat"))
    return c


def bank_pull():
    return [box("bank_pull", W - 1.0, W, 125, 157, 10, 20, "bank_pull_blank")]


def sd_hatch():
    b = "sd_hatch"
    sdy = PY1 - V["pi_sd_y"]
    c = [box(b, PX1 - 5.2, PX1 + 16.2, sdy - 10.2, sdy + 10.2, 0, FLOOR, "sd_hatch_blank")]
    # keeper tongue behind the seated card (the Pi 2's push-push latch is worn; reused from the HW-266 case)
    c.append(add(b, PX1 + V["pi_sd_over"], PX1 + V["pi_sd_over"] + 3, sdy - 5, sdy + 5, FLOOR - 0.5, PZ0 + 0.2, "sd_keeper"))
    return c


def accent_front():
    return [box("accent_front", 30, W - 30, 0, 1.0, 6, 8, "accent_front_blank")]


# ======================================================================= LID
def _skirt(b, x0, length, xi0, xi1):
    lh = V["lip_h"] + 0.5
    yend = KY0 + (ZC - lh) / ((ZC - V["lip_h"]) / (V["ramp_y"] - KY0))
    c = yz_prism(b, [(0, lh), (KY0, lh), (yend, ZC), (0, ZC)], x0, length, b + "_skirt", "join")
    c.append(cut(b, xi0, xi1, WALL, V["ramp_y"] + 1, V["lip_h"] - 1, ZC, b + "_skirt_inside"))
    return c


def _grille(b, i0):
    """Round-ended vent slots through the lid back. One run across both halves: the same grille vents
    the LCD board, the control strip and the audio bay."""
    x = SLOT_X0 + SLOT_P * i0
    n = [f"{b}_slot", f"{b}_slot_a", f"{b}_slot_b"]
    c = [cut(b, x, x + 3, SLOT_Y0, SLOT_Y1, ZB - E, ZA + E, n[0]),
         cyl(b, [x + 1.5, SLOT_Y0, ZB - E], 3.0, 3.5 + 2 * E, "Z", n[1], "cut"),
         cyl(b, [x + 1.5, SLOT_Y1, ZB - E], 3.0, 3.5 + 2 * E, "Z", n[2], "cut"),
         C("solid.pattern.rectangular", features=n, dir1=[1, 0, 0], count1=str(SLOT_N), spacing1=SLOT_P)]
    return c


def lid_display():
    """Left lid half. Same thickness and same back as the audio half: the lid is one slab."""
    b = "lid_display"
    c = [box(b, 0, XS, 0, LY1, ZC, ZA, "lidd_blank")]
    c += _skirt(b, 0, XS, WALL, XS + E)
    c.append(chamfer(b, [[0, 0, 50]], V["chamf"], "lidd_corner"))
    c.append(chamfer(b, [[XS / 2, 0, ZA]], 6.0, "lidd_brow"))
    c.append(chamfer(b, [[XS / 2, LY1, ZA]], 5.0, "lidd_heel"))
    c.append(chamfer(b, [[0, LY1 / 2, ZA]], 5.0, "lidd_side"))
    c.append(cut(b, 9, XS + E, 15, 101, ZA - 1, ZA + E, "lidd_grille_field"))
    c.append(cut(b, FX0, XS + E, FY0, FY1, ZC - E, ZC + 3, "lidd_fascia_recess"))
    c.append(cut(b, 9, 146, 14, 138, ZC + 3 - E, ZB, "lcd_cavity"))
    c.append(cut(b, PX1 + 0.5, PX1 + 18.5, 137, LY1 + E, ZC + 11, ZC + 17, "ribbon_channel"))
    c.append(cut(b, BADGE[0], BADGE[1], BADGE[2], BADGE[3], ZC - E, ZC + 1.2, "badge_recess"))
    c.append(cut(b, EAR["l"][0] - 0.2, EAR["l"][1] + 0.2, LY1 - 15, LY1 + E, ZC + 4, ZC + 16, "ear_pocket_l"))
    c.append(cut(b, TIE[0], XS + E, TIE[2], TIE[3], ZA - 2, ZA + E, "lidd_tie_recess"))
    c += _grille(b, 0)
    return c


def lid_audio():
    b = "lid_audio"
    c = [box(b, XS, W, 0, LY1, ZC, ZA, "lida_blank")]
    c += _skirt(b, XS, W - XS, XS - E, W - WALL)
    c.append(chamfer(b, [[W, 0, 50]], V["chamf"], "lida_corner"))
    c.append(chamfer(b, [[W * 0.75, 0, ZA]], 6.0, "lida_brow"))
    c.append(chamfer(b, [[W * 0.75, LY1, ZA]], 5.0, "lida_heel"))
    c.append(chamfer(b, [[W, LY1 / 2, ZA]], 5.0, "lida_side"))
    c.append(cut(b, XS - E, W - 9, 15, 101, ZA - 1, ZA + E, "lida_grille_field"))
    c.append(cut(b, XS - E, DOOR_GAP_X + E, FY0, FY1, ZC - E, ZC + 3, "lida_fascia_recess"))
    c.append(cut(b, SX - 14, SX + 14, 12, 141, ZC + 3 - E, ZB, "strip_pocket"))
    c.append(cut(b, DOOR_GAP_X, FX1, FY0, FY1, ZC - E, BAY_Z0, "door_recess"))
    c.append(cut(b, DOOR_GAP_X - 2.5, BAY_X0 - 3.5, FY0, FY1, ZC + 3 - E, ZC + 5.2, "door_hinge_channel"))
    c.append(cut(b, BAY_X0, BAY_X1, BAY_Y0, BAY_Y1, BAY_Z0 - E, BAY_Z1, "audio_bay"))
    c.append(cut(b, BAY_X0 + 10, BAY_X1, BAY_Y1 - E, BAY_Y1 + 18, BAY_Z0, BAY_Z1 - 3.5, "plug_well"))
    c.append(cut(b, BAY_X0 + 14, BAY_X1 - 4, BAY_Y1 + 5, BAY_Y1 + 16, ZC - E, BAY_Z0 + E, "plug_slot"))
    c.append(cut(b, BAY_X1 + 4 - E, BAY_X1 + 13, 60, 90, ZC - E, ZC + 4, "latch_pocket"))
    c.append(cut(b, EAR["r"][0] - 0.2, EAR["r"][1] + 0.2, LY1 - 15, LY1 + E, ZC + 4, ZC + 16, "ear_pocket_r"))
    c.append(cut(b, XS - E, TIE[1], TIE[2], TIE[3], ZA - 2, ZA + E, "lida_tie_recess"))
    c += _grille(b, SLOT_N)
    return c


def lid_spine():
    b = "lid_spine"
    c = [box(b, 25.6, W - 25.6, LY1, AY, ZC, ZC + 16, "spine_blank")]
    c.append(cyl(b, [25.6, AY, AZ], 2 * V["hinge_r"], W - 51.2, "X", "spine_barrel", "join"))
    c.append(cut(b, PX1 + 0.5, PX1 + 18.5, LY1 - E, D + E, ZC + 11, ZC + 17, "spine_ribbon_slot_UNRESOLVED"))
    for nm, x0 in (("l", 22.5 - E), ("r", W - 41)):
        c.append(cyl(b, [x0, AY, AZ], V["hinge_pin_d"] + 0.3, 18.5 + E, "X", f"spine_bore_{nm}", "cut"))
    return c


def lcd_bezel():
    b = "lcd_bezel"
    c = [box(b, FX0 + 0.3, XS - 0.15, FY0 + 0.3, FY1 - 0.3, ZC + 0.5, ZC + 3, "bezel_blank")]
    gy0 = LCD_CY - V["lens_h"] / 2
    vy0 = gy0 + V["va_off_top"]
    c.append(cut(b, LCD_CX - V["va_w"] / 2 - 0.5, LCD_CX + V["va_w"] / 2 + 0.5, vy0 - 0.5, vy0 + V["va_h"] + 0.5,
                 ZC, ZC + 4, "bezel_window"))
    return c


def strip_plate():
    b = "strip_plate"
    c = [box(b, XS + 0.15, DOOR_GAP_X - 0.1, FY0 + 0.3, FY1 - 0.3, ZC + 0.5, ZC + 3, "strip_blank")]
    c.append(cut(b, SX - 6, SX + 6, 24, 26, ZC, ZC + 4, "strip_led_window"))
    # the plate steps down and runs under the door's hinge edge: the hinge gap shows graphite, not shell
    c.append(add(b, DOOR_GAP_X - 2.3, DOOR_GAP_X - 0.1, FY0 + 0.3, FY1 - 0.3, ZC + 3, ZC + 5, "strip_step"))
    c.append(add(b, DOOR_GAP_X - 0.1, BAY_X0 - 3.7, FY0 + 0.3, FY1 - 0.3, ZC + 3.6, ZC + 5, "strip_hinge_floor"))
    return c


def latch_rail():
    """Right-hand end of the fascia: the latch runs in it."""
    b = "latch_rail"
    c = [box(b, BAY_X1 + 3.9, FX1 - 0.3, FY0 + 0.3, FY1 - 0.3, ZC + 0.5, BAY_Z0, "latch_rail_blank")]
    c.append(cut(b, BAY_X1 + 3.8, BAY_X1 + 12.8, 60.5, 89.5, ZC, ZC + 4, "latch_rail_window"))
    return c


def lid_tie():
    """Spec plate inlaid in the lid back, screwed to both lid halves: it is the tie across the seam."""
    b = "lid_tie"
    c = [box(b, TIE[0] + 0.3, TIE[1] - 0.3, TIE[2] + 0.3, TIE[3] - 0.3, ZA - 2, ZA - 0.4, "tie_blank")]
    c.append(cut(b, 104, 115.5, 111, 118, ZA - 1.2, ZA, "tie_slash_pocket"))
    return c


BADGE = (16.0, 84.0, 151.0, 160.0)


def brand_badge():
    """Graphite name plate on the chin, with the /// mark."""
    b = "brand_badge"
    c = [box(b, BADGE[0] + 0.2, BADGE[1] - 0.2, BADGE[2] + 0.2, BADGE[3] - 0.2, ZC, ZC + 1.2, "badge_blank")]
    c.append(cut(b, 70, 81.5, 152, 159, ZC - E, ZC + 0.6, "badge_slash_pocket"))
    return c


def hinge_collar(nm):
    """Orange ring at each end of the hinge barrel; it turns with the lid."""
    b = f"accent_hinge_{nm}"
    x0 = 22.5 if nm == "l" else W - 25.4
    return [cyl(b, [x0, AY, AZ], 2 * V["hinge_r"], 2.9, "X", b + "_blank"),
            cyl(b, [x0 - E, AY, AZ], V["hinge_pin_d"] + 0.3, 2.9 + 2 * E, "X", b + "_bore", "cut")]


def accent_side(nm):
    x0, x1 = (0, 0.6) if nm == "l" else (W - 0.6, W)
    return [box(f"accent_side_{nm}", x0, x1, 8, 44, 6, 8, f"accent_side_{nm}_blank")]


def accent_io_rear():
    return [box("accent_io_rear", RW0 + 2, RW0 + 8, D - 0.6, D, 2.4, 3.8, "accent_io_rear_blank")]


def accent_io_side():
    return [box("accent_io_side", 0, 0.6, SW1 - 8, SW1 - 2, 2.4, 3.8, "accent_io_side_blank")]


BRAND_SLASH = slashes("accent_brand", 72.6, 155.5, ZC, ZC + 0.6, 20)
TIE_SLASH = slashes("accent_tie", 106.6, 114.5, ZA - 1.2, ZA - 0.4, -20)
ACCENTS2 = list(BRAND_SLASH) + list(TIE_SLASH) + ["accent_hinge_l", "accent_hinge_r", "accent_side_l", "accent_side_r",
                                                 "accent_io_rear", "accent_io_side"]


def knob():
    return [cyl("knob", [SX, 137, ZC + 0.5 - V["knob_h"]], V["knob_d"], V["knob_h"], "Z", "knob_blank")]


def button(i, y):
    return [box(f"button{i}", SX - 8, SX + 8, y - 4.5, y + 4.5, ZC - 0.6, ZC + 0.5, f"button{i}_blank")]


DOOR_PIVOT = [BAY_X0 - 3.5, 0, ZC + 0.5]     # hinge-side edge of the door's OUTER face: nothing swings into the frame


def audio_door():
    c = [box("audio_door", BAY_X0 - 3.5, BAY_X1 + 3.5, BAY_Y0 - 3.5, BAY_Y1 + 3.5, ZC + 0.5, BAY_Z0, "door_blank")]
    for i, y in enumerate((20, 112)):
        c.append(cyl("audio_door", [DOOR_PIVOT[0], y, DOOR_PIVOT[2]], 3.0, 20, "Y", f"door_knuckle{i+1}", "join"))
    return c


def foot(nm, x):
    return [cyl(f"foot_{nm}", [x, 12, -V["foot_h"]], 12.0, V["foot_h"], "Z", f"foot_{nm}_blank")]


SUPPORT_Y = D - 4.0          # centre of the rear bar, stowed


def rear_bar():
    """Full-width bar under the rear edge. Stowed it is the rear foot; pulled straight back on its two
    rails it is the outrigger that stops the open lid tipping the machine."""
    b = "rear_bar"
    c = [box(b, 6, W - 6, BAR_Y0, D, -V["foot_h"], BAR_Z1, "rear_bar_blank")]
    c.append(cut(b, XS - 15, XS + 15, D - 1, D + E, -2.5, 0, "bar_accent_groove"))
    return c


def accent_bar():
    return [box("accent_bar", XS - 15, XS + 15, D - 1, D, -2.5, 0, "accent_bar_blank")]


def rail(nm):
    """T-section slide in the 4 mm foot gap; bolts to the bar."""
    b = f"rail_{nm}"
    cx = RAIL_CX[nm]
    c = [box(b, cx - 5, cx + 5, 70, BAR_Y0, -3.8, -0.2, b + "_core")]
    c.append(add(b, cx - 9, cx + 9, 70, BAR_Y0, -1.8, -0.2, b + "_flange"))
    return c


def rail_guide(nm, side):
    """One of the two keeper strips that hold a rail's flange up against the floor."""
    b = f"guide_{nm}{'a' if side < 0 else 'b'}"
    cx = RAIL_CX[nm]
    o0, o1 = sorted((cx + side * 9.3, cx + side * 13.0))
    u0, u1 = sorted((cx + side * 5.3, cx + side * 9.3))
    c = [box(b, o0, o1, 128, BAR_Y0 - 0.5, -3.6, 0, b + "_side")]
    c.append(add(b, u0, u1, 128, BAR_Y0 - 0.5, -3.6, -2.1, b + "_lip"))
    return c


RAIL_SET = ["rear_bar", "accent_bar", "rail_l", "rail_r"]


def door_latch():
    return [box("door_latch", BAY_X1 + 4.5, BAY_X1 + 12.5, 61, 89, ZC + 0.2, ZC + 3.5, "latch_blank")]


INS_Z0 = BAY_Z0 + 1.0     # insert front face (1 mm behind the door for the soft pads)
INS_Z1 = BAY_Z1 - 0.2


def _insert(b):
    return [box(b, BAY_X0 + 0.3, BAY_X1 - 0.3, BAY_Y0 + 0.3, BAY_Y1 - 0.3, INS_Z0, INS_Z1, b + "_blank")]


def insert_r4():
    b = "insert_r4"
    cl = V["player_clr"]
    cx = (BAY_X0 + BAY_X1) / 2
    hw, hl = V["r4_w"] / 2 + cl, V["r4_l"] / 2 + cl
    cy = (BAY_Y0 + BAY_Y1) / 2
    c = _insert(b)
    c.append(cut(b, cx - hw, cx + hw, cy - hl, cy + hl, INS_Z0 - E, INS_Z0 + V["r4_t"] + 1.0, "r4_pocket"))
    # HiBy guide: bottom edge 4.4, 3.5, USB-C; right edge power, prev, play, next; left edge microSD, volume.
    # Which edge is sourced; positions ALONG each edge are placeholders.
    c.append(cut(b, cx - 30, cx + 30, cy + hl - E, BAY_Y1, INS_Z0 - E, INS_Z0 + V["r4_t"] + 1.0, "r4_port_notch"))
    c.append(cut(b, cx + hw - E, BAY_X1, 20, 90, INS_Z0 - E, INS_Z0 + 13.5, "r4_right_buttons"))
    c.append(cut(b, BAY_X0, cx - hw + E, 20, 75, INS_Z0 - E, INS_Z0 + 13.5, "r4_left_volume_sd"))
    c += slats(b, SLOT_X0 + SLOT_P * 24, 30, 94, INS_Z0 + V["r4_t"], INS_Z1 + E, 8, "r4_insert_vent", pitch=SLOT_P)
    return c


def insert_echo():
    b = "insert_echo"
    cl = V["player_clr"]
    cx = (BAY_X0 + BAY_X1) / 2
    cy = (BAY_Y0 + BAY_Y1) / 2
    hw, hl = V["echo_l"] / 2 + cl, V["echo_w"] / 2 + cl
    c = _insert(b)
    c.append(cut(b, cx - hw, cx + hw, cy - hl, cy + hl, INS_Z0 - E, INS_Z0 + V["echo_t"] + 1.0, "echo_pocket"))
    c.append(cut(b, cx + hw - E, BAY_X1, cy - 22, cy + 22, INS_Z0 - E, INS_Z0 + V["echo_t"] + 1.0, "echo_jack_notch_PLACEHOLDER"))
    c.append(cut(b, cx - 30, cx + 30, BAY_Y0, cy - hl + E, INS_Z0 - E, INS_Z0 + 8, "echo_button_notch_PLACEHOLDER"))
    # reviewers: buttons on top, jacks on the right, USB-C and microSD on the left
    c.append(cut(b, BAY_X0, cx - hw + E, cy - 22, cy + 22, INS_Z0 - E, INS_Z0 + V["echo_t"] + 1.0, "echo_usb_sd_notch"))
    return c


# ==================================================================== PROXIES
def th40():
    b = "PROXY_th40"
    c = [box(b, KX0 + 1, KX1 - 1, KY0 + 1, KY1 - 1, FLOOR, FLOOR + V["kb_case_h"], "th40_case")]
    c.append(add(b, KX0 + 5, KX1 - 5, KY0 + 5, KY1 - 5, FLOOR + V["kb_case_h"] - 0.5, FLOOR + V["kb_h"], "th40_keys"))
    return c


def pi():
    b = "PROXY_pi2b"
    c = [box(b, PX0, PX1, PY0, PY1, PZ0, PZ1, "pi_pcb")]
    z = PZ1 - 0.2
    for nm, yr, h in (("usb1", V["pi_usb1_y"], V["pi_usb_h"]), ("usb2", V["pi_usb2_y"], V["pi_usb_h"])):
        c.append(add(b, PX0 - V["pi_usb_over"], PX0 + 15.5, PY1 - yr - 6.6, PY1 - yr + 6.6, z, PZ1 + h, "pi_" + nm))
    c.append(add(b, PX0 - V["pi_usb_over"], PX0 + 19, PY1 - V["pi_eth_y"] - 8, PY1 - V["pi_eth_y"] + 8, z,
                 PZ1 + V["pi_eth_h"], "pi_eth"))
    c.append(add(b, PX1 - V["pi_hdmi_x"] - 7.5, PX1 - V["pi_hdmi_x"] + 7.5, PY1 - 11, PY1 + V["pi_hdmi_over"], z,
                 PZ1 + V["pi_hdmi_h"], "pi_hdmi"))
    c.append(add(b, PX1 - V["pi_musb_x"] - 4, PX1 - V["pi_musb_x"] + 4, PY1 - 5.5, PY1 + 1.0, z, PZ1 + 2.8, "pi_musb"))
    c.append(add(b, PX1 - V["pi_jack_x"] - 3.5, PX1 - V["pi_jack_x"] + 3.5, PY1 - 12, PY1 + V["pi_jack_over"], z,
                 PZ1 + V["pi_jack_h"], "pi_av"))
    c.append(add(b, PX1 - 58, PX1 - 7, PY0 + 1, PY0 + 6, z, PZ1 + V["pi_gpio_h"], "pi_gpio"))
    c.append(add(b, PX1 - 5, PX1 - 1.1, PY1 - V["pi_dsi_y"] - 11, PY1 - V["pi_dsi_y"] + 11, z, PZ1 + 5.5, "pi_dsi"))
    return c


def sdcard():
    sdy = PY1 - V["pi_sd_y"]
    return [box("PROXY_microsd", PX1 + V["pi_sd_over"] - 15, PX1 + V["pi_sd_over"], sdy - 5.5, sdy + 5.5,
                PZ0 - 1.2, PZ0 - 0.2, "sd_blank")]


def lcd():
    b = "PROXY_lcd"
    gz = ZC + 3
    c = [box(b, LCD_CX - V["lens_w"] / 2, LCD_CX + V["lens_w"] / 2, LCD_CY - V["lens_h"] / 2, LCD_CY + V["lens_h"] / 2,
             gz, gz + V["lcd_tp"], "lcd_glass")]
    c.append(add(b, LCD_CX - 55, LCD_CX + 55, LCD_CY - 34, LCD_CY + 34, gz + V["lcd_tp"] - 0.2,
                 gz + V["lcd_stack"] - 1.4, "lcd_frame"))
    c.append(add(b, LCD_CX - V["lcd_pcb_w"] / 2, LCD_CX + V["lcd_pcb_w"] / 2, LCD_CY - V["lcd_pcb_h"] / 2,
                 LCD_CY + V["lcd_pcb_h"] / 2, gz + V["lcd_stack"] - 1.6, gz + V["lcd_stack"], "lcd_pcb"))
    return c


def ribbon():
    return [box("PROXY_dsi_ribbon", PX1 + 1.5, PX1 + 17.5, 100, LY1 + 9, ZC + 13, ZC + 13.3, "ribbon_blank")]


def r4():
    cx, cy = (BAY_X0 + BAY_X1) / 2, (BAY_Y0 + BAY_Y1) / 2
    return [box("PROXY_hiby_r4", cx - V["r4_w"] / 2, cx + V["r4_w"] / 2, cy - V["r4_l"] / 2, cy + V["r4_l"] / 2,
                INS_Z0 + 0.3, INS_Z0 + 0.3 + V["r4_t"], "r4_blank")]


def echo():
    cx, cy = (BAY_X0 + BAY_X1) / 2, (BAY_Y0 + BAY_Y1) / 2
    return [box("PROXY_echo_mini", cx - V["echo_l"] / 2, cx + V["echo_l"] / 2, cy - V["echo_w"] / 2, cy + V["echo_w"] / 2,
                INS_Z0 + 0.3, INS_Z0 + 0.3 + V["echo_t"], "echo_blank")]


def bank():
    return [box("PROXY_power_bank", BKX0 + 4, BKX0 + 4 + V["bank_l"], RY0 + 3.2, RY0 + 3.2 + V["bank_w"],
                FLOOR + 2.2, FLOOR + 2.2 + V["bank_t"], "bank_blank")]


def hinge(nm, x0):
    return [cyl(f"PROXY_hinge_{nm}", [x0, AY, AZ], V["hinge_pin_d"], 40, "X", f"hinge_{nm}_blank")]


def plug_proxies():
    """Things left plugged in with the shutters SHUT: nano receiver, right-angle micro-USB."""
    y = PY1 - V["pi_usb1_y"]
    c = [box("PROXY_nano_receiver", PX0 - V["pi_usb_over"] - 6.5, PX0 - V["pi_usb_over"], y - 7, y + 7,
             PZ1 + 9.5, PZ1 + 14.5, "nano_blank")]
    x = PX1 - V["pi_musb_x"]
    c.append(box("PROXY_ra_microusb", x - 5.5, x + 7.5, R_PANEL1, R_PANEL1 + 9.5, PZ1 - 2.4, PZ1 + 5.0, "ramusb_blank"))
    return c


PRINTED = {
    "base": base, "base_rail": base_rail, "deck_pi": deck_pi, "deck_bank": deck_bank, "io_rear": io_rear,
    "io_side": io_side, "shutter_rear": shutter_rear, "shutter_side": shutter_side, "bank_carrier": bank_carrier,
    "bank_pull": bank_pull, "sd_hatch": sd_hatch, "accent_front": accent_front,
    "lid_display": lid_display, "lid_audio": lid_audio, "lid_spine": lid_spine, "lcd_bezel": lcd_bezel,
    "strip_plate": strip_plate, "knob": knob, "button1": lambda: button(1, 55), "button2": lambda: button(2, 75),
    "button3": lambda: button(3, 95), "audio_door": audio_door, "door_latch": door_latch,
    "insert_r4": insert_r4, "insert_echo": insert_echo,
    "foot_l": lambda: foot("l", 20.0), "foot_r": lambda: foot("r", W - 20.0),
    "rear_bar": rear_bar, "accent_bar": accent_bar, "rail_l": lambda: rail("l"), "rail_r": lambda: rail("r"),
    "guide_la": lambda: rail_guide("l", -1), "guide_lb": lambda: rail_guide("l", 1),
    "guide_ra": lambda: rail_guide("r", -1), "guide_rb": lambda: rail_guide("r", 1),
    "latch_rail": latch_rail, "lid_tie": lid_tie, "brand_badge": brand_badge,
    "accent_hinge_l": lambda: hinge_collar("l"), "accent_hinge_r": lambda: hinge_collar("r"),
    "accent_side_l": lambda: accent_side("l"), "accent_side_r": lambda: accent_side("r"),
    "accent_io_rear": accent_io_rear, "accent_io_side": accent_io_side,
    "hinge_ear_l": lambda: hinge_ear("l"), "hinge_ear_r": lambda: hinge_ear("r"),
}
PRINTED.update(BRAND_SLASH)
PRINTED.update(TIE_SLASH)
PROXIES = {
    "PROXY_th40": th40, "PROXY_pi2b": pi, "PROXY_microsd": sdcard, "PROXY_lcd": lcd, "PROXY_dsi_ribbon": ribbon,
    "PROXY_hiby_r4": r4, "PROXY_echo_mini": echo, "PROXY_power_bank": bank,
    "PROXY_hinge_l": lambda: hinge("l", 0.0), "PROXY_hinge_r": lambda: hinge("r", W - 40.0),
    "PROXY_plugs": plug_proxies,
}
PLUG_BODIES = ["PROXY_nano_receiver", "PROXY_ra_microusb"]
LID = ["lid_display", "lid_audio", "lid_spine", "lcd_bezel", "strip_plate", "knob", "button1", "button2", "button3",
       "audio_door", "door_latch", "brand_badge", "insert_r4", "insert_echo", "PROXY_lcd", "PROXY_dsi_ribbon",
       "PROXY_hiby_r4", "PROXY_echo_mini", "hinge_ear_l", "hinge_ear_r", "latch_rail", "lid_tie", "accent_hinge_l", "accent_hinge_r"] + list(BRAND_SLASH) + list(TIE_SLASH)
DEFAULT_OFF = {"insert_echo", "PROXY_echo_mini"}

IVORY, CHAR, ORANGE, AMBER = "#e4d9bd", "#2f2f33", "#d2601a", "#c8741c"
COLOURS = {
    "base": IVORY, "lid_display": IVORY, "lid_audio": IVORY, "bank_carrier": IVORY,
    "base_rail": CHAR, "deck_pi": CHAR, "io_rear": CHAR, "io_side": CHAR, "shutter_rear": CHAR, "shutter_side": CHAR,
    "sd_hatch": CHAR, "lid_spine": CHAR, "lcd_bezel": CHAR, "strip_plate": CHAR, "knob": CHAR, "button1": CHAR,
    "button2": CHAR, "insert_r4": CHAR, "insert_echo": CHAR, "foot_l": CHAR, "foot_r": CHAR, "hinge_ear_l": CHAR, "hinge_ear_r": CHAR,
    "rear_bar": CHAR, "rail_l": CHAR, "rail_r": CHAR, "guide_la": CHAR, "guide_lb": CHAR, "guide_ra": CHAR,
    "guide_rb": CHAR, "latch_rail": CHAR, "lid_tie": CHAR, "accent_bar": ORANGE, "deck_bank": CHAR, "brand_badge": CHAR,
    "button3": ORANGE, "door_latch": ORANGE, "accent_front": ORANGE, "bank_pull": ORANGE,
    "audio_door": AMBER,
    **{b: ORANGE for b in ACCENTS2},
    "PROXY_th40": "#8f8a7c", "PROXY_pi2b": "#2f8f55", "PROXY_microsd": "#c02020", "PROXY_lcd": "#0c0c10",
    "PROXY_dsi_ribbon": "#e8e8e8", "PROXY_hiby_r4": "#15151a", "PROXY_echo_mini": "#15151a",
    "PROXY_power_bank": "#5b6470", "PROXY_hinge_l": "#aab0b8", "PROXY_hinge_r": "#aab0b8",
    "PROXY_nano_receiver": "#4060c0", "PROXY_ra_microusb": "#4060c0",
}


def names_of(key):
    return PLUG_BODIES if key == "PROXY_plugs" else [key]


def state(angle=0.0, door=0.0, off=(), moves=(), echo_insert=False, plugs=True, extra=()):
    """One assembly script. off: bodies left out. moves: [(bodies, [dx,dy,dz])] applied before the lid opens."""
    off = set(off) | (DEFAULT_OFF if not echo_insert else {"insert_r4", "PROXY_hiby_r4"})
    if not plugs:
        off |= {"PROXY_plugs"}
    cmds, present = [], []
    for k, f in list(PRINTED.items()) + list(PROXIES.items()):
        if k in off:
            continue
        cmds += f()
        present += names_of(k)
    present = [p for p in present if p not in off]
    for bodies, t in moves:
        bs = [x for x in bodies if x in present]
        if bs:
            cmds.append(C("solid.move", bodies=bs, translate=list(t), name=uid("move")))
    if door and "audio_door" in present:
        cmds.append(C("solid.move", bodies=["audio_door"], axis=[0, 1, 0], angle=door,
                      origin=DOOR_PIVOT, name="door_swing"))
    if angle:
        cmds.append(C("solid.move", bodies=[x for x in LID if x in present], axis=[-1, 0, 0], angle=angle,
                      origin=[0, AY, AZ], name="lid_open"))
    cmds += list(extra)
    return cmds, present


def write(name, cmds):
    p = os.path.join(HERE, "scripts", name + ".json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(cmds, f, indent=1)
    return p


if __name__ == "__main__":
    for k, v in DERIVED.items():
        print(f"{k:16s} {v}")
