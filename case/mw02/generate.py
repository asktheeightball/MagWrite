#!/usr/bin/env python3
"""MagWrite MW-02: generate SolidCraft command scripts from registry.py.

Frame (device closed, sitting on the desk, seen from the typing side):
  X to the right, Y toward the rear, Z up. Origin: on the left face and the underside, at the Y where the front face was
  when the keyboard was taken as 97 deep. The front face is now at Y = YF (negative): see the note at YF.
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
# The frame's origin is where the front-left-bottom corner was when the keyboard was taken as 97 deep. The measured keyboard
# is deeper, and the extra goes in FRONT: the front face of base and lid is at YF (negative), so that everything behind the
# keyboard (pocket rear wall, Pi, bays, decks, hinge, lid interior) keeps the Y it had.
YF = -(V["kb_d"] - 97.0)                                # front face of base and lid
KY0 = YF + WALL
KY1 = KY0 + V["kb_d"] + 2 * V["kb_clr"]
assert abs(KY1 - 102.0) < 1e-9, "the pocket's rear wall must stay at Y 102: everything behind it is placed in absolute Y"
RY0 = KY1 + WALL                                        # rear zone starts
ZC = FLOOR + V["kb_h"] + V["close_gap"]                 # parting plane = lid inner face (closed)
ZKB = FLOOR + V["kb_case_h"]                            # top of the keyboard's case border
# front clasp: its two bolts carry loose nuts on the inside of the lid's front skirt, 1 mm in front of the keyboard's case.
# They must sit above the case border (nut 6.0 across, 1.5 clear), or at 27.5 where they were when the border was lower.
CLASP_ZB = max(27.5, ZKB + 1.5 + 3.0)                   # clasp bolt axis
CLASP_Z1 = CLASP_ZB + 2.5                               # top of the clasp strap
assert CLASP_ZB + 3.0 <= ZC - 1.0, "clasp nuts must stay inside the skirt, under the lid's inner face"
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
LCD_CX, LCD_CY = 77.0, 76.5
BAY_X0, BAY_X1 = 197.5, 197.5 + V["bay_w"]             # 10 mm latch stile on the strip side, hinge on the outer edge
BAY_Y0 = BAY_Y0_ = 9.0
BAY_Y1 = BAY_Y0 + V["bay_h"]
BAY_Z0 = ZC + V["door_zone"]
BAY_Z1 = BAY_Z0 + V["bay_d"]
# one fascia across the whole lid face: bezel | control strip | amber door | latch rail, all in one recess
FX0, FX1 = 5.7, W - 5.7
FY0, FY1 = 5.0, 148.0
DOOR_GAP_X = 183.3                                      # where the control strip ends and the door bezel begins
DOOR_X0, DOOR_X1 = BAY_X0 - 3.5, BAY_X1 + 3.5           # door leaf; it hinges on DOOR_X1, the OUTER edge
DOOR_Y0, DOOR_Y1 = BAY_Y0_ - 1.0, BAY_Y0_ + V["bay_h"] + 1.0
SX = (XS + DOOR_GAP_X) / 2                              # control strip centreline
LS = DOOR_GAP_X - 2.7                                   # lid print seam: under the strip/door joint, as on the board
SP0, SP1 = SX - 12.2, SX + 12.2                         # strip cavity
DIAL_Y = 52.0
PLINTH_Z, STRIPE_Z = 6.0, 8.0                           # base colour changes by layer: graphite, orange, ivory
FINGER = (8.0, 35.0, 70.0, 22.0)                        # finger recess in each cheek: width out from the pocket wall, Y0, Y1, floor Z
# Moulded strap loop on the TH40's left side (owner, approximate): 5 mm proud, from about 11 mm to about 41 mm ahead of the
# keyboard's rear-left corner. The slot for it in the left pocket wall: depth (X), Y0, Y1 (3 mm spare at each end).
LOOP_OUT, LOOP_Y = 5.0, (KY1 - V["kb_clr"] - 41.0, KY1 - V["kb_clr"] - 11.0)
LOOP_SLOT = (6.0, LOOP_Y[0] - 3.0, LOOP_Y[1] + 3.0)
assert LOOP_SLOT[1:] == (57.0, 93.0), LOOP_SLOT
ZB = ZA - 3.5                                           # inner face of the lid back
SLOT_X0, SLOT_P = 14.5, 8.0                             # R4 insert vent pitch
GR_X0, GR_X1, GR_Y0, GR_P, GR_N = BAY_X0 + 7.5, BAY_X1 - 5.5, 14.0, 7.0, 18   # lid grille over the audio bay only
# slide-out rear rail (replaces the fold-out feet): the stowed bar is the rear foot and the base's lower trim
BAR_Y0 = D - 8.0
BAR_Z1 = 1.8
RAIL_CX = {"l": V["rail_cx"], "r": W - V["rail_cx"]}
# main hinge stack, from the outer face inward: outer leaf | gap | ear | gap | inner leaf | gap | barrel
TL = V["hinge_leaf_out"] + V["ear_t"] + 2 * V["ear_gap"] + V["hinge_leaf_in"]   # tower width
BARREL_X0 = TL + V["barrel_gap"]

DERIVED = {k: round(v, 3) for k, v in dict(
    W=W, D=D, front_y=YF, depth=D - YF, ZC=ZC, closed_h_lcd=ZL, closed_h_audio=ZA, lid_len=AY - YF, hinge_y=AY, hinge_z=AZ,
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
            C("solid.extrude", sketch=sk, distance=length, name=name,
              **(dict(operation="new", body_name=body) if op == "new" else dict(operation=op, targets=[body])))]


def xy_prism(body, pts, z0, height, name, op):
    """Extrude a closed polygon drawn on the XY plane (sketch x = X, sketch y = Y) along +Z from z0."""
    sk = "sk_" + name
    return [C("sketch.create", plane="XY", offset=z0, name=sk),
            C("sketch.line", closed=True, points=[[round(a, 4), round(b, 4)] for a, b in pts]),
            C("sketch.solve"), C("sketch.finish"),
            C("solid.extrude", sketch=sk, distance=height, name=name,
              **(dict(operation="new", body_name=body) if op == "new" else dict(operation=op, targets=[body])))]


TEXT_N = {"name_text": 8, "name_slash": 3, "lid_text": 13, "lid_slash": 3}


def text_names(body):
    return [body] + [f"{body} ({i})" for i in range(2, TEXT_N[body] + 1)]


def text_inlay(target, body, text, at, height, ztop, depth=0.6):
    """Lettering as a flush inlay in an upward face: cut the letters, then make them as bodies
    (one per letter). On the printer this is a colour change in the top layers."""
    sk = "sk_" + body
    return [C("sketch.create", plane="XY", offset=round(ztop - depth, 4), name=sk),
            C("sketch.text", text=text, at=list(at), height=height),
            C("sketch.finish"),
            C("solid.extrude", sketch=sk, distance=depth, operation="cut", targets=[target], name=body + "_cut"),
            C("solid.extrude", sketch=sk, distance=depth, operation="new", body_name=body, name=body + "_ink")]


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
_e0 = V["hinge_leaf_out"] + V["ear_gap"]
EAR = {"l": (_e0, _e0 + V["ear_t"]), "r": (W - _e0 - V["ear_t"], W - _e0)}


def hinge_ear(nm):
    """Lid half of the hinge. A separate wear part: prints flat on its side so the layers wrap the screw."""
    b = f"hinge_ear_{nm}"
    e0, e1 = EAR[nm]
    c = [box(b, e0, e1, LY1 - 14.7, LY1 + 0.5, ZC + 4.3, ZC + 15.7, b + "_tang")]
    c.append(add(b, e0, e1, LY1, AY, ZC + 0.2, ZC + 16, b + "_web"))
    c.append(cyl(b, [e0, AY, AZ], 2 * V["hinge_r"] - 0.4, e1 - e0, "X", b + "_barrel", "join"))
    c.append(cyl(b, [e0 - E, AY, AZ], V["m5_clear"], e1 - e0 + 2 * E, "X", b + "_bore", "cut"))
    return c


# ====================================================================== BASE
BASE_LAYERS = (("base_plinth", 0.0, PLINTH_Z, "_p"), ("base_stripe", PLINTH_Z, STRIPE_Z, "_s"), ("base", STRIPE_Z, None, ""))


def bcut(x0, x1, y0, y1, z0, z1, name):
    """Cut every colour layer of the base the box reaches."""
    out = []
    for body, lo, hi, suf in BASE_LAYERS:
        hi = ZC + 99 if hi is None else hi
        if z0 < hi and z1 > lo:
            out.append(cut(body, x0, x1, y0, y1, z0, z1, name + suf))
    return out


def badd(x0, x1, y0, y1, z0, z1, name):
    """Add to the base, clipped to each colour layer so the layers never overlap."""
    out = []
    for body, lo, hi, suf in BASE_LAYERS:
        hi = ZC + 99 if hi is None else hi
        a, b_ = max(z0, lo), min(z1, hi)
        if b_ > a:
            out.append(add(body, x0, x1, y0, y1, a, b_, name + suf))
    return out


def base():
    """One printed part in three colours by layer height: graphite plinth, orange pinstripe, ivory shell."""
    b = "base"
    P, S = "base_plinth", "base_stripe"
    ch = V["chamf"]
    c = [box(P, 0, W, YF, D, 0, PLINTH_Z, "plinth_blank"), box(S, 0, W, YF, D, PLINTH_Z, STRIPE_Z, "stripe_blank"),
         box(b, 0, W, YF, D, STRIPE_Z, ZC, "base_blank")]
    for body, zm, nm in ((P, PLINTH_Z / 2, "plinth"), (S, (PLINTH_Z + STRIPE_Z) / 2, "stripe"), (b, ZC / 2 + 4, "base")):
        c.append(chamfer(body, [[0, YF, zm], [W, YF, zm], [0, D, zm], [W, D, zm]], ch, nm + "_corners"))
    c.append(chamfer(P, [[W / 2, YF, 0]], 4.0, "base_front_toe"))
    # sloped parting line: low front lip rising to full height (ramp_y is an absolute Y; the slope starts at the pocket's front wall)
    c += yz_prism(b, [(YF - E, V["lip_h"]), (KY0, V["lip_h"]), (V["ramp_y"], ZC), (V["ramp_y"], ZC + E), (YF - E, ZC + E)],
                  -E, W + 2 * E, "base_ramp", "cut")
    c += bcut(KX0, KX1, KY0, KY1, FLOOR, ZC + E, "kb_pocket")
    # rear zone: Pi bay, SD/ribbon zone, bank bay
    c += bcut(S_PANEL1, BKX1, RY0, R_PANEL0, FLOOR, ZC + E, "rear_cavity")
    c += bcut(S_PANEL1, BKX1, R_PANEL0 - E, AY - 9, DECK_Z0, ZC + E, "deck_ledge")
    c += bcut(PX1 + 0.5, BKX1, R_PANEL0 - E, BKY1, FLOOR, DECK_Z0 + E, "bank_bay_rear")
    c += badd(SDZ1, BKX0, RY0 - 0.5, BKY1 + 0.5, FLOOR - 0.5, DECK_Z0, "bank_partition")
    c += bcut(SDZ1 - E, BKX0 + E, PY1 - 12, BKY1 - 4, 8, 18, "partition_cable_notch")
    # top rear rail seat (the rail is its own part and ties the two base halves)
    c += bcut(TL, W - TL, AY - 9, D + E, DECK_Z0 + 0.5, ZC + E, "rail_seat")
    # hinge knuckles on the two rear towers
    for nm, x0 in (("l", 0.0), ("r", W - TL)):
        c.append(add(b, x0, x0 + TL, AY - 8, D, ZC - 1, AZ, f"tower_{nm}"))
        c.append(cyl(b, [x0, AY, AZ], 2 * V["hinge_r"], TL, "X", f"knuckle_{nm}", "join"))
        c.append(cyl(b, [x0 - 1, AY, AZ], V["m5_clear"], TL + 2, "X", f"knuckle_{nm}_bore", "cut"))
        # slot between the two tower leaves for the lid's hinge ear (three friction faces per side)
        e0, e1 = EAR[nm]
        c.append(cut(b, e0 - 0.2, e1 + 0.2, AY - 9, D + E, ZC - 1, AZ + 9, f"ear_slot_{nm}"))
    # bank cartridge opening, right wall
    c += bcut(BKX1 - E, W + E, RY0 + 0.5, BKY1 - 0.4, FLOOR, DECK_Z0, "bank_door")
    # POWER / AUX: panel slot, garage, captive shutter groove, window, thumb slot
    c += bcut(RW0 - 4, PX1 + 0.5 + E, R_PANEL0, R_PANEL1, FLOOR, DECK_Z0, "rear_panel_slot")
    c += bcut(RW0, RW1, R_PANEL1 - E, R_GROOVE0 + E, 5, 27, "rear_garage")
    c += bcut(RW0 - 2, RW1 + 64, R_GROOVE0, R_GROOVE1, 4, 28, "rear_groove")
    c += bcut(RW0 - 2, RW1 + 64, R_GROOVE1 - E, D + E, TRK_Z0, 28, "rear_track_seat")
    c += bcut(PX1 - 4, PX1 + 1.5, R_PANEL1 + 1.5, BKY1, 8, 18, "pigtail_notch")
    # DATA / NETWORK
    c += bcut(S_PANEL0, S_PANEL1 + E, RY0 + 0.5, PY1 + 0.5, FLOOR, DECK_Z0, "side_panel_slot")
    c += bcut(S_GROOVE1 - E, S_PANEL0 + E, SW0, SW1, 5, 27, "side_garage")
    c += bcut(S_LIP, S_GROOVE1, SW0 - 59.5, SW1 + 2, 4, 28, "side_groove")
    c += bcut(-E, S_LIP, SW0 - 59.5, SW1 + 2, TRK_Z0, 31, "side_track_seat")
    # keyboard: finger recesses, placed from the pocket's side walls and (in Y) from its rear
    fw, fy0, fy1, fz = FINGER
    c += bcut(KX0 - fw, KX0 + E, fy0, fy1, fz, ZC + E, "finger_l")
    c += bcut(KX1 - E, KX1 + fw, fy0, fy1, fz, ZC + E, "finger_r")
    # slot in the LEFT pocket wall for the keyboard's strap loop: from the pocket floor up through the top, so the keyboard
    # still drops straight in. (The 1 mm floor skin over the left stabilizer rail's slot stays: the slot starts at FLOOR.)
    sd, sy0, sy1 = LOOP_SLOT
    c += bcut(KX0 - sd, KX0 + E, sy0, sy1, FLOOR, ZC + E, "kb_strap_loop_slot")
    # The TH40's USB-C socket and mode switch are on its rear edge near the left, facing the Pi bay's wall: nothing can be
    # plugged in while it is docked (owner, 2026-12-01), so the divider wall behind the keyboard stays whole.
    # Pi: standoffs, microSD service opening in the floor, floor vents
    hx, hy = V["pi_hole_inset"], V["pi_hole_inset"]
    for i, (dx, dy) in enumerate([(0, 0), (V["pi_hole_dx"], 0), (0, V["pi_hole_dy"]), (V["pi_hole_dx"], V["pi_hole_dy"])]):
        x, y = PX1 - hx - dx, PY1 - hy - dy
        c.append(cyl(P, [x, y, FLOOR - 0.5], 6.0, PLINTH_Z - FLOOR + 0.5, "Z", f"pi_standoff{i+1}_p", "join"))
        c.append(cyl(S, [x, y, PLINTH_Z], 6.0, PZ0 - PLINTH_Z, "Z", f"pi_standoff{i+1}_s", "join"))
    sdy = PY1 - V["pi_sd_y"]
    c += bcut(PX1 - 5.5, PX1 + 16.5, sdy - 10.5, sdy + 10.5, -E, FLOOR + E, "sd_opening")
    c += slats(P, 34, PY0 + 6, PY1 - 6, -E, FLOOR + E, 8, "floor_vent")      # starts clear of the left rail tray
    c += bcut(5.7, W - 5.7, BAR_Y0 - 0.3, D + E, -E, BAR_Z1 + 0.2, "rear_bar_seat")
    # front latch seat (the latch itself rides on the lid)
    c += bcut(131.7, 164.3, YF - E, YF + 1.7, 8.5, V["lip_h"] + E, "front_latch_seat")      # 2.5 mm under the strap for a fingernail
    c += bcut(SX - 9, SX + 9, KY1 - E, RY0 + E, ZC - 1.2, ZC + E, "button_relief")   # third button closes over the divider
    return c


def base_rail():
    b = "base_rail"
    c = [box(b, TL + 0.3, W - TL - 0.3, AY - 8.8, D, DECK_Z0 + 0.5, ZC - 1, "rail_blank")]
    return c


def deck_pi():
    b = "deck_pi"
    c = [box(b, S_PANEL1 + 0.3, BKX0 - 0.3, RY0 + 0.3, AY - 9.3, DECK_Z0, DECK_Z1, "deck_pi_blank")]
    c += slats(b, 24, PY0 + 6, PY1 - 6, DECK_Z0 - E, DECK_Z1 + E, 10, "deck_vent")
    return c


def deck_bank():
    return [box("deck_bank", BKX0 + 0.3, BKX1 - 0.3, RY0 + 0.3, AY - 9.3, DECK_Z0, DECK_Z1, "deck_bank_blank")]


def io_rear():
    b = "io_rear"
    c = [box(b, RW0 - 3.7, PX1 + 0.2, R_PANEL0, R_PANEL1, FLOOR + 0.2, DECK_Z0 - 0.2, "io_rear_blank")]
    # each opening passes the PLUG's overmould with 1 mm to spare, so a plug seats fully (finding M02); the socket sits inside it
    for nm, xc, hw, zc, hh in (("musb", PX1 - V["pi_musb_x"], V["plug_musb_w"] / 2 + 1.0, PZ1 + 1.4, V["plug_musb_h"] / 2 + 1.0),
                               ("hdmi", PX1 - V["pi_hdmi_x"], V["plug_hdmi_w"] / 2 + 1.0, PZ1 + 3.25, V["plug_hdmi_h"] / 2 + 1.0),
                               ("av", PX1 - V["pi_jack_x"], V["plug_jack_d"] / 2 + 1.0, PZ1 + 3.0, V["plug_jack_d"] / 2 + 1.0)):
        c.append(cut(b, xc - hw, xc + hw, R_PANEL0 - E, R_PANEL1 + E, zc - hh, zc + hh, "io_rear_" + nm))
    return c


def io_side():
    b = "io_side"
    c = [box(b, S_PANEL0, S_PANEL1, RY0 + 0.8, PY1 + 0.2, FLOOR + 0.2, DECK_Z0 - 0.2, "io_side_blank")]
    # the connectors' own shells pass through with 0.5 mm all round (0.9 beside the USB stacks); plug overmoulds stop outside
    for nm, yc, hw, h in (("eth", PY1 - V["pi_eth_y"], 8.5, V["pi_eth_h"]), ("usb1", PY1 - V["pi_usb1_y"], 7.75, V["pi_usb_h"]),
                          ("usb2", PY1 - V["pi_usb2_y"], 7.75, V["pi_usb_h"])):       # 15.5 wide, as the proven MakerWorld 2B/3B snap case has them (docs/REFERENCES.md)
        c.append(cut(b, S_PANEL0 - E, S_PANEL1 + E, yc - hw, yc + hw, PZ1 - 0.5, PZ1 + h + 0.5, "io_side_" + nm))
    return c


TRK_Z0 = 2.6     # the track plates start just above the rear bar's seat


def track_rear():
    """POWER / AUX track: the outer lip of the shutter groove, as a flat plate that screws on. Prints flat."""
    b = "track_rear"
    c = [box(b, RW0 - 1.8, RW1 + 63.8, R_GROOVE1, D, TRK_Z0 + 0.2, 27.8, "track_rear_blank")]
    c.append(cut(b, RW0, RW1, R_GROOVE1 - E, D + E, 5.5, 21, "track_rear_window"))
    c.append(cut(b, RW0 + 1.7, RW0 + 8.3 + 61.0, R_GROOVE1 - E, D + E, 13, 19, "track_rear_thumb_slot"))   # grip + travel: its ends are the stops
    return c


def track_side():
    """DATA / NETWORK track, same idea."""
    b = "track_side"
    c = [box(b, 0, S_LIP, SW0 - 59.3, SW1 + 1.8, TRK_Z0 + 0.2, 30.8, "track_side_blank")]
    c.append(cut(b, -E, S_LIP + E, SW0, SW1, 8.5, 26.5, "track_side_window"))
    c.append(cut(b, -E, S_LIP + E, SW1 - 8.3 - 57.0, SW1 - 1.7, 13, 19, "track_side_thumb_slot"))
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


# ======================================================================= LID
def _skirt(b, x0, length, xi0, xi1):
    lh = V["lip_h"] + 0.5
    yend = KY0 + (ZC - lh) / ((ZC - V["lip_h"]) / (V["ramp_y"] - KY0))
    c = yz_prism(b, [(YF, lh), (KY0, lh), (yend, ZC), (YF, ZC)], x0, length, b + "_skirt", "join")
    # hollow from the pocket's front wall line back: the keyboard's case border (kb_case_h) stands higher than the lip
    c.append(cut(b, xi0, xi1, KY0, V["ramp_y"] + 1, V["lip_h"] - 1, ZC, b + "_skirt_inside"))
    return c


def _grille(b):
    """Round-ended slots over the audio bay, running across the lid as on the concept board."""
    n = [f"{b}_slot", f"{b}_slot_a", f"{b}_slot_b"]
    return [cut(b, GR_X0, GR_X1, GR_Y0, GR_Y0 + 3, ZB - E, ZA + E, n[0]),
            cyl(b, [GR_X0, GR_Y0 + 1.5, ZB - E], 3.0, 3.5 + 2 * E, "Z", n[1], "cut"),
            cyl(b, [GR_X1, GR_Y0 + 1.5, ZB - E], 3.0, 3.5 + 2 * E, "Z", n[2], "cut"),
            C("solid.pattern.rectangular", features=n, dir1=[0, 1, 0], count1=str(GR_N), spacing1=GR_P)]


def lid_display():
    """Left lid part: display and control strip. The seam to the audio part hides under the strip/door joint."""
    b = "lid_display"
    c = [box(b, 0, LS, YF, LY1, ZC, ZA, "lidd_blank")]      # the front wall is thicker by -YF; FY0 and everything inside keep their Y
    c += _skirt(b, 0, LS, WALL, LS + E)
    c.append(chamfer(b, [[0, YF, ZC + 10]], V["chamf"], "lidd_corner"))
    c.append(chamfer(b, [[LS / 2, YF, ZA]], 6.0, "lidd_brow"))
    c.append(chamfer(b, [[LS / 2, LY1, ZA]], 5.0, "lidd_heel"))
    c.append(chamfer(b, [[0, LY1 / 2, ZA]], 5.0, "lidd_side"))
    c.append(cut(b, FX0, LS + E, FY0, FY1, ZC - E, ZC + 3, "lidd_fascia_recess"))
    c.append(cut(b, 9, 146, 14, 139, ZC + 3 - E, ZB, "lcd_cavity"))
    c.append(cut(b, SP0, SP1, 12, 141, ZC + 3 - E, ZB, "strip_pocket"))
    c.append(cut(b, EAR["l"][0] - 0.2, EAR["l"][1] + 0.2, LY1 - 15, LY1 + E, ZC + 4, ZC + 16, "ear_pocket_l"))
    lh = V["lip_h"] + 0.5
    c.append(cut(b, 131.7, 164.3, YF - E, YF + 1.7, lh - E, CLASP_Z1 + 0.3, "front_latch_pocket"))
    c.append(cut(b, 14, 94, 142, 155, ZA - 0.4, ZA + E, "lid_label_seat"))   # label seat (MAGWRITE MW-02 ///)
    return c


def lid_audio():
    b = "lid_audio"
    xm = (LS + W) / 2
    c = [box(b, LS, W, YF, LY1, ZC, ZA, "lida_blank")]
    c += _skirt(b, LS, W - LS, LS - E, W - WALL)
    c.append(chamfer(b, [[W, YF, ZC + 10]], V["chamf"], "lida_corner"))
    c.append(chamfer(b, [[xm, YF, ZA]], 6.0, "lida_brow"))
    c.append(chamfer(b, [[xm, LY1, ZA]], 5.0, "lida_heel"))
    c.append(chamfer(b, [[W, LY1 / 2, ZA]], 5.0, "lida_side"))
    c.append(cut(b, LS - E, DOOR_GAP_X + E, FY0, FY1, ZC - E, ZC + 3, "lida_fascia_recess"))
    c.append(cut(b, DOOR_GAP_X, FX1, FY0, FY1, ZC - E, BAY_Z0, "door_recess"))
    c.append(cut(b, DOOR_X1 - 0.1, FX1, FY0, FY1, BAY_Z0 - E, ZC + 5.2, "door_hinge_channel"))
    c.append(cut(b, BAY_X0, BAY_X1, BAY_Y0, BAY_Y1, BAY_Z0 - E, BAY_Z1, "audio_bay"))
    c.append(cut(b, BAY_X0 + 6, BAY_X1 - 10.5, BAY_Y1 - E, BAY_Y1 + 18, BAY_Z0, BAY_Z1 - 3.5, "plug_well"))
    c.append(cut(b, BAY_X0 + 10, BAY_X1 - 10, BAY_Y1 + 5, BAY_Y1 + 16, ZC - E, BAY_Z0 + E, "plug_slot"))
    c.append(cut(b, DOOR_GAP_X + 0.7, DOOR_X0 - 0.3, 60, 90, ZC - E, ZC + 4, "latch_pocket"))
    c.append(cut(b, EAR["r"][0] - 0.2, EAR["r"][1] + 0.2, LY1 - 15, LY1 + E, ZC + 4, ZC + 16, "ear_pocket_r"))
    gx0, gx1, gy0, gy1 = BAY_X0 - 2, BAY_X1 + 6, 10, 146      # panel line round the grille, 0.6 deep: bridges at 1.2 mm
    c.append(cut(b, gx0, gx1, gy0, gy0 + 1.2, ZA - 0.6, ZA + E, "lida_grille_line1"))
    c.append(cut(b, gx0, gx1, gy1 - 1.2, gy1, ZA - 0.6, ZA + E, "lida_grille_line2"))
    c.append(cut(b, gx0, gx0 + 1.2, gy0, gy1, ZA - 0.6, ZA + E, "lida_grille_line3"))
    c.append(cut(b, gx1 - 1.2, gx1, gy0, gy1, ZA - 0.6, ZA + E, "lida_grille_line4"))
    c += _grille(b)
    return c


def lid_spine():
    """Centre of the hinge line, in shell colour: the lid's chin runs down into it. The ribbed barrels are separate."""
    b = "lid_spine"
    c = [box(b, 70.2, W - 70.2, LY1, AY, ZC, ZC + 16, "spine_blank")]
    c.append(cyl(b, [70.2, AY, AZ], 2 * V["hinge_r"], W - 140.4, "X", "spine_barrel", "join"))
    return c


def hinge_barrel(nm):
    """Ribbed barrel at each end of the hinge line: the wear part that carries the friction faces."""
    b = f"hinge_barrel_{nm}"
    x0, x1 = (BARREL_X0, 70.0) if nm == "l" else (W - 70.0, W - BARREL_X0)
    c = [box(b, x0, x1, LY1, AY, ZC, ZC + 16, b + "_web")]
    c.append(cyl(b, [x0, AY, AZ], 2 * V["hinge_r"] - 1.6, x1 - x0, "X", b + "_core", "join"))
    k = 0
    while x0 + 8 * k + 4 <= x1 + 0.01:
        c.append(cyl(b, [x0 + 8 * k, AY, AZ], 2 * V["hinge_r"], 4.0, "X", f"{b}_ring{k+1}", "join"))
        k += 1
    bx = x0 - E if nm == "l" else x1 - 6.0     # room for the end of the hinge screw, which does not touch it
    c.append(cyl(b, [bx, AY, AZ], 6.5, 6.0 + E, "X", b + "_bore", "cut"))
    return c


def lcd_bezel():
    b = "lcd_bezel"
    c = [box(b, FX0 + 0.3, XS - 0.15, FY0 + 0.3, FY1 - 0.3, ZC + 0.5, ZC + 3, "bezel_blank")]
    # the window shows the whole glass less a 1 mm retaining lip: the black border of the panel is part of the screen
    hw, hh = V["lens_w"] / 2 - 1.0, V["lens_h"] / 2 - 1.0
    c.append(cut(b, LCD_CX - hw, LCD_CX + hw, LCD_CY - hh, LCD_CY + hh, ZC, ZC + 4, "bezel_window"))
    return c


def strip_plate():
    b = "strip_plate"
    c = [box(b, XS + 0.15, DOOR_GAP_X - 0.1, FY0 + 0.3, FY1 - 0.3, ZC + 0.5, ZC + 3, "strip_blank")]
    for i in range(4):   # intake slots: air in at the front, out through the back
        c.append(cut(b, SX - 9, SX + 9, 12 + 5 * i, 14 + 5 * i, ZC, ZC + 4, f"strip_intake{i+1}"))
    c.append(cut(b, SX - 3, SX + 3, 33, 34.5, ZC, ZC + 4, "strip_led_window"))
    c.append(cyl(b, [SX, DIAL_Y, ZC], V["knob_d"] + 1.2, 4, "Z", "strip_dial_hole", "cut"))
    return c


def dial_carrier():
    """Floor behind the dial: the encoder mounts on it."""
    return [box("dial_carrier", SP0 + 0.2, SP1 - 0.2, DIAL_Y - 14, DIAL_Y + 14, ZC + 5.6, ZC + 7.6, "dial_carrier_blank")]


def front_latch():
    """Graphite clasp on the lid's front edge; it drops into a seat in the base lip."""
    return [box("front_latch", 132, 164, YF, YF + 1.5, 13, CLASP_Z1, "front_latch_blank")]


def name_plate():
    """Raised plate on the rear deck between keyboard and hinge, as on the board. It also roofs the ribbon."""
    b = "name_plate"
    c = [box(b, 92, 204, 112, 166, DECK_Z1, ZC - 2, "name_plate_blank")]      # reaches back to base_rail: it hoods the cables
    c.append(chamfer(b, [[148, 112, ZC - 2]], 6.0, "name_plate_slope"))
    # owner: lettering goes on as a label afterwards. This is its seat (MAGWRITE ///)
    c.append(cut(b, 102, 194, 127, 145, ZC - 2.4, ZC, "name_label_seat"))
    return c


def door_bezel():
    """One graphite frame round the amber door: a latch stile on the strip side, rails top and bottom,
    and a sunk floor under the hinge edge (the door's edge sweeps a 3 mm arc there, so it must stay low)."""
    b = "door_bezel"
    y0, y1 = FY0 + 0.3, FY1 - 0.3
    c = [box(b, DOOR_GAP_X + 0.1, DOOR_X0 - 0.4, y0, y1, ZC + 0.5, BAY_Z0, "bezel_stile")]
    c.append(cut(b, DOOR_GAP_X + 0.9, DOOR_X0, 60.5, 89.5, ZC, ZC + 4, "bezel_latch_window"))
    c.append(add(b, DOOR_X0 - 0.4, FX1 - 0.3, y0, DOOR_Y0 - 0.2, ZC + 0.5, BAY_Z0, "bezel_rail_top"))
    c.append(add(b, DOOR_X0 - 0.4, FX1 - 0.3, DOOR_Y1 + 0.2, y1, ZC + 0.5, BAY_Z0, "bezel_rail_bottom"))
    c.append(add(b, DOOR_X1 + 0.1, FX1 - 0.3, y0, y1, ZC + 3.6, ZC + 5, "bezel_hinge_floor"))
    c.append(add(b, DOOR_X1 + 0.1, FX1 - 0.3, y0, DOOR_Y0 - 0.2, BAY_Z0 - 0.1, ZC + 3.7, "bezel_tie_top"))
    c.append(add(b, DOOR_X1 + 0.1, FX1 - 0.3, DOOR_Y1 + 0.2, y1, BAY_Z0 - 0.1, ZC + 3.7, "bezel_tie_bottom"))
    return c


ACCENTS2 = []


def knob():
    """Jog dial, flush with the buttons so it can sit over the keyboard: turned by the finger dimple."""
    c = [cyl("knob", [SX, DIAL_Y, ZC - 0.6], V["knob_d"], V["knob_h"], "Z", "knob_blank")]
    c.append(cyl("knob", [SX, DIAL_Y - 6.5, ZC - 0.6 - E], 7.0, 1.2 + E, "Z", "knob_dimple", "cut"))
    return c


def button(i, y):
    return [box(f"button{i}", SX - 8, SX + 8, y - 4.5, y + 4.5, ZC - 0.6, ZC + 0.5, f"button{i}_blank")]


DOOR_PIVOT = [DOOR_X1, 0, ZC + 0.5]          # outer edge of the door's OUTER face: it opens away from the controls
DOOR_SIGN = -1                               # sense of rotation about +Y that swings the free (strip-side) edge out


def audio_door():
    c = [box("audio_door", DOOR_X0, DOOR_X1, DOOR_Y0, DOOR_Y1, ZC + 0.5, BAY_Z0, "door_blank")]
    for i, y in enumerate((20, 112)):
        c.append(cyl("audio_door", [DOOR_PIVOT[0], y, DOOR_PIVOT[2]], 3.0, 20, "Y", f"door_knuckle{i+1}", "join"))
    return c


def foot(nm, x):
    return [cyl(f"foot_{nm}", [x, YF + 12, -V["foot_h"]], 12.0, V["foot_h"], "Z", f"foot_{nm}_blank")]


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
    return [box("door_latch", DOOR_GAP_X + 1.2, DOOR_X0 - 0.8, 61, 89, ZC + 0.2, ZC + 3.5, "latch_blank")]


INS_Z0 = BAY_Z0 + 1.0     # insert front face (1 mm behind the door for the soft pads)
INS_Z1 = BAY_Z1 - 0.2


def _insert(b):
    return [box(b, BAY_X0 + 0.3, BAY_X1 - 0.3, BAY_Y0 + 0.3, BAY_Y1 - 0.3, INS_Z0, INS_Z1, b + "_blank")]


# HiBy R4, front view, mm: u from the left edge, v from the top of the handle. Not a rectangle: the top left corner is
# cut off (tl), the handle ends at step_u and everything right of it is step_d lower, the bottom right corner is cut off
# (br). Measured on 2026-12-01 from the cavity of a tight clip-on case the owner supplied ("R4 Case v2.stl", from
# printables.com/model/1233608-hiby-r4-slim-case; dimensional reference only, no geometry copied): cavity 68.24 wide,
# 130.11 long over the handle, 127.0 right of it, 16.8 deep under its lip. HiBy's front-view product image agrees
# within 0.5 mm. Owner, 2026-12-01: use the case's measurements, so the player is taken as 16.8 thick, not the published
# 18.5 (which must include the raised back panel). back_window (u0, u1, v0, v1) is that case's window for the R4's raised back panel.
R4_OUTLINE = dict(len=130.1, thick=16.8, tl=5.0, step_u=43.1, step_d=3.1, br=5.1, back_window=(2.0, 66.2, 5.1, 49.1))
# Openings of the same case, along each edge: bottom (u) both jacks and USB-C; right (v) the four buttons; left (v) the
# small slot near the top and the two volume buttons; top (u) the button on the lower shelf.
R4_PORTS = dict(bottom=(3.3, 50.8), right=(17.2, 71.2), left=(4.7, 63.2), top=(48.4, 61.9))


# Snowsky Echo Mini, lying landscape, mm. Measured on 2026-12-01 from the cavity of a TPU sleeve case the owner supplied
# ("Echo Mini Case V5 TPU.3mf", MakerWorld model 1596691's TPU edition; dimensional reference only, no geometry copied):
# cavity 80.84 x 54.02 x 14.4. A TPU sleeve is made a little small, so each figure is the larger of the cavity and the
# published 80 x 54.5 x 14.5. end_slot: the sleeve's opening in each end (jacks one end, USB-C and card the other),
# across the width from the player's centre line; it is 6.5 high, centred 1 mm toward the back. The sleeve has no
# openings for the buttons (they are pressed through it), so it does not say where they are.
# A second reference the same day, a two-part hard case with a separate button strip ("snowsky_echomini_a/b/button.stl"):
# cavity 80.35 x 54.9 x 13.9, so the width is 54.9; five buttons along ONE long edge at 8.0-16.5, 20.5-37.0 (double),
# 40-48, 52-60 and 64-72 mm from one end, 3.7 to 9.55 from one face. Its end openings are 11 mm, inside end_slot.
# Owner, 2026-12-01, with the first printed insert (pocket for 54.5 wide, button scoop 9 deep) and the player in hand:
# "the width was fine but the buttons were semi hidden. The buttons are on the top, headphones are on the right."
# So the width stays 54.5, and the scoop now goes down to the pocket floor. "Length was fine" too: it stays 80.0.
ECHO_BODY = dict(l=80.0, w=54.5, t=14.5, end_slot=(-14.0, 9.0), buttons=(8.0, 72.0), button_depth=10.2)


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
    c += slats(b, BAY_X0 + 16.5, 30, 94, INS_Z0 + V["r4_t"], INS_Z1 + E, 8, "r4_insert_vent", pitch=SLOT_P)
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
    # strap loop on the left side (owner, approximate). Its height is not measured ("low on the case"): 12 mm is a stand-in,
    # and nothing depends on it because the slot in the pocket wall is open to the top.
    c.append(add(b, KX0 + 1 - LOOP_OUT, KX0 + 1 + 0.5, LOOP_Y[0], LOOP_Y[1], FLOOR, FLOOR + 12.0, "th40_strap_loop_APPROX"))
    return c


def pi():
    b = "PROXY_pi2b"
    c = [box(b, PX0, PX1, PY0, PY1, PZ0, PZ1, "pi_pcb")]
    # Each connector is two boxes: the part over the board, drawn from 0.2 mm inside it so that it joins, and the part that
    # overhangs the board's edge, drawn from the board's top face, which is where a real connector's underside is.
    z, lap = PZ1 - 0.2, 0.5
    xo = PX0 - V["pi_usb_over"]
    for nm, yr, h in (("usb1", V["pi_usb1_y"], V["pi_usb_h"]), ("usb2", V["pi_usb2_y"], V["pi_usb_h"])):
        c.append(add(b, PX0, PX0 + 15.5, PY1 - yr - 6.6, PY1 - yr + 6.6, z, PZ1 + h, "pi_" + nm))
        c.append(add(b, xo, PX0 + lap, PY1 - yr - 6.6, PY1 - yr + 6.6, PZ1, PZ1 + h, "pi_" + nm + "_overhang"))
    c.append(add(b, PX0, PX0 + 19, PY1 - V["pi_eth_y"] - 8, PY1 - V["pi_eth_y"] + 8, z, PZ1 + V["pi_eth_h"], "pi_eth"))
    c.append(add(b, xo, PX0 + lap, PY1 - V["pi_eth_y"] - 8, PY1 - V["pi_eth_y"] + 8, PZ1, PZ1 + V["pi_eth_h"], "pi_eth_overhang"))
    for nm, xc, hw, y0, over, h in (("hdmi", PX1 - V["pi_hdmi_x"], 7.5, PY1 - 11, V["pi_hdmi_over"], V["pi_hdmi_h"]),
                                    ("musb", PX1 - V["pi_musb_x"], 4.0, PY1 - 5.5, 1.0, 2.8),
                                    ("av", PX1 - V["pi_jack_x"], 3.5, PY1 - 12, V["pi_jack_over"], V["pi_jack_h"])):
        c.append(add(b, xc - hw, xc + hw, y0, PY1, z, PZ1 + h, "pi_" + nm))
        c.append(add(b, xc - hw, xc + hw, PY1 - lap, PY1 + over, PZ1, PZ1 + h, "pi_" + nm + "_overhang"))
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
    b, w, o = "PROXY_hiby_r4", V["r4_w"], R4_OUTLINE
    l, z0, t = o["len"], INS_Z0 + 0.3, o["thick"]
    x0, y0 = cx - w / 2, cy - l / 2                      # the player's top left corner, seen from the front (top = lid's free edge)
    c = [box(b, x0, x0 + w, y0, y0 + l, z0, z0 + t, "r4_blank")]
    for name, tri in (("r4_top_left_chamfer", [(-E, -E), (o["tl"], -E), (-E, o["tl"])]),
                      ("r4_handle_end", [(o["step_u"] - 3.5, -E), (o["step_u"] + E, -E), (o["step_u"] + E, o["step_d"])]),
                      ("r4_bottom_right_chamfer", [(w - o["br"], l + E), (w + E, l + E), (w + E, l - o["br"])])):
        c += xy_prism(b, [(round(x0 + u, 4), round(y0 + v, 4)) for u, v in tri], z0 - E, t + 2 * E, name, "cut")
    c.append(cut(b, x0 + o["step_u"], x0 + w + E, y0 - E, y0 + o["step_d"], z0 - E, z0 + t + E, "r4_top_right_step"))
    return c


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
    "bank_pull": bank_pull, "sd_hatch": sd_hatch, "name_plate": name_plate,
    "lid_display": lid_display, "lid_audio": lid_audio, "lid_spine": lid_spine,
    "hinge_barrel_l": lambda: hinge_barrel("l"), "hinge_barrel_r": lambda: hinge_barrel("r"), "lcd_bezel": lcd_bezel,
    "strip_plate": strip_plate, "dial_carrier": dial_carrier, "knob": knob,
    "button1": lambda: button(1, 80), "button2": lambda: button(2, 94), "button3": lambda: button(3, 108),
    "button4": lambda: button(4, 124), "audio_door": audio_door, "door_latch": door_latch, "front_latch": front_latch,
    "insert_r4": insert_r4, "insert_echo": insert_echo,
    "foot_l": lambda: foot("l", 20.0), "foot_r": lambda: foot("r", W - 20.0),
    "rear_bar": rear_bar, "accent_bar": accent_bar, "rail_l": lambda: rail("l"), "rail_r": lambda: rail("r"),
    "guide_la": lambda: rail_guide("l", -1), "guide_lb": lambda: rail_guide("l", 1),
    "guide_ra": lambda: rail_guide("r", -1), "guide_rb": lambda: rail_guide("r", 1),
    "door_bezel": door_bezel, "track_rear": track_rear, "track_side": track_side,
    "hinge_ear_l": lambda: hinge_ear("l"), "hinge_ear_r": lambda: hinge_ear("r"),
}
PROXIES = {
    "PROXY_th40": th40, "PROXY_pi2b": pi, "PROXY_microsd": sdcard, "PROXY_lcd": lcd, "PROXY_dsi_ribbon": ribbon,
    "PROXY_hiby_r4": r4, "PROXY_echo_mini": echo, "PROXY_power_bank": bank,
    "PROXY_hinge_l": lambda: hinge("l", 0.0), "PROXY_hinge_r": lambda: hinge("r", W - 40.0),
    "PROXY_plugs": plug_proxies,
}
PLUG_BODIES = ["PROXY_nano_receiver", "PROXY_ra_microusb"]
LID = (["lid_display", "lid_audio", "lid_spine", "hinge_barrel_l", "hinge_barrel_r", "lcd_bezel", "strip_plate",
        "dial_carrier", "knob", "button1", "button2", "button3", "button4", "audio_door", "door_latch", "front_latch",
        "insert_r4", "insert_echo", "PROXY_lcd", "PROXY_dsi_ribbon", "PROXY_hiby_r4", "PROXY_echo_mini",
        "hinge_ear_l", "hinge_ear_r", "door_bezel"])
DEFAULT_OFF = {"insert_echo", "PROXY_echo_mini"}

# Owner, 2026-12-01: no graphite, and after seeing a grey trim: all ivory ("think 80s PC"). CHAR and METAL keep their names
# in the code and now hold the shell colour, so shell and trim are one colour; orange accents and the amber door remain.
IVORY, CHAR, ORANGE, AMBER, METAL = "#e4d9bd", "#e4d9bd", "#d2601a", "#c8741c", "#e4d9bd"
COLOURS = {
    "base": IVORY, "lid_display": IVORY, "lid_audio": IVORY, "bank_carrier": IVORY, "lid_spine": IVORY,
    "name_plate": IVORY,
    "base_plinth": CHAR, "base_rail": CHAR, "deck_pi": CHAR, "deck_bank": CHAR, "io_rear": CHAR, "io_side": CHAR,
    "shutter_rear": CHAR, "shutter_side": CHAR, "sd_hatch": CHAR, "lcd_bezel": CHAR, "strip_plate": CHAR,
    "dial_carrier": CHAR, "knob": CHAR, "button1": CHAR, "button2": CHAR, "button3": CHAR, "insert_r4": CHAR,
    "insert_echo": CHAR, "foot_l": CHAR, "foot_r": CHAR, "hinge_ear_l": CHAR, "hinge_ear_r": CHAR,
    "rear_bar": CHAR, "rail_l": CHAR, "rail_r": CHAR, "guide_la": CHAR, "guide_lb": CHAR, "guide_ra": CHAR,
    "guide_rb": CHAR, "track_rear": CHAR, "track_side": CHAR, "door_bezel": CHAR, "front_latch": CHAR,
    "hinge_barrel_l": METAL, "hinge_barrel_r": METAL,
    "base_stripe": ORANGE, "accent_bar": ORANGE, "button4": ORANGE, "door_latch": ORANGE, "bank_pull": ORANGE,
    "audio_door": AMBER,
    **{b: ORANGE for b in ACCENTS2},
    "PROXY_th40": "#8f8a7c", "PROXY_pi2b": "#2f8f55", "PROXY_microsd": "#c02020", "PROXY_lcd": "#0c0c10",
    "PROXY_dsi_ribbon": "#e8e8e8", "PROXY_hiby_r4": "#15151a", "PROXY_echo_mini": "#15151a",
    "PROXY_power_bank": "#5b6470", "PROXY_hinge_l": "#aab0b8", "PROXY_hinge_r": "#aab0b8",
    "PROXY_nano_receiver": "#4060c0", "PROXY_ra_microusb": "#4060c0",
}


def names_of(key):
    if key == "PROXY_plugs":
        return PLUG_BODIES
    if key == "base":
        return ["base", "base_plinth", "base_stripe"]   # logical bodies; the kernel may split the 2 mm stripe into "base_stripe (n)" pieces
    return text_names(key) if key in TEXT_N else [key]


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
        cmds.append(C("solid.move", bodies=["audio_door"], axis=[0, 1, 0], angle=DOOR_SIGN * door,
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
