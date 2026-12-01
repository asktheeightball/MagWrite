"""Removable power-bank cartridge and the single power input (findings M06, M09).

The cartridge blind-mates: a USB-A plug held in a printed dock beside the bay partition meets a USB-A socket held
in the cartridge's inner end. Pulling the cartridge unplugs the bank; nothing has to be reached inside the bay.
The Pi keeps one power input, its own micro-USB socket: the internal lead normally sits in it, and is parked on
a clip on the POWER/AUX panel when an external supply is plugged in instead. No bank model is chosen yet, so the
bank is a placeholder envelope (ESTIMATE) inside the largest space the cartridge really offers.
"""
import eng_common as ec
import generate as g
from registry import V

E = g.E
CAR_X0, CAR_X1 = g.BKX0 + 0.5, g.W                     # cartridge outer
IN_X0 = g.BKX0 + 2.1                                   # cartridge inner faces
IN_Y0, IN_Y1 = g.RY0 + 2.6, g.BKY1 - 2.5
IN_Z0 = g.FLOOR + 1.8
UH, UW = V["plug_usb_h"], V["plug_usb_w"]
YC = IN_Y1 - UW / 2 - 0.2                              # blind-mate axis: against the cartridge's rear wall
ZCN = 13.2
SOCKET_L = 26.0
DETENT_H = 0.5                                           # bump on the bay floor that the cartridge's sprung tab drops over
DOCK_X0, DOCK_X1 = g.SDZ1 - 16.0, g.SDZ1
BANK_X0 = IN_X0 + SOCKET_L + 2.0 + V["bank_lead_room"]
MAX_BANK = dict(l=round(g.BKX1 - 1.0 - BANK_X0, 1), w=round(IN_Y1 - IN_Y0 - 1.0, 1), t=round(g.DECK_Z0 - 0.3 - IN_Z0 - 1.0, 1))


def dock():
    def make():
        b = "usb_dock"
        c = ec.box(b, DOCK_X0, DOCK_X1, YC - UW / 2 - 2.4, YC + UW / 2 + 2.4, g.FLOOR + 0.1, 19.0, "usb_dock_blank", None)
        c.append(g.cut(b, DOCK_X0 + 2.0, DOCK_X1 - 2.0, YC - UW / 2 - 0.2, YC + UW / 2 + 0.2, 9.0, 19.0 + E, "usb_dock_channel"))
        c.append(g.cut(b, DOCK_X0 - E, DOCK_X0 + 2.0 + E, YC - 2.5, YC + 2.5, 10.7, 19.0 + E, "usb_dock_cable_slot"))
        c.append(g.cut(b, DOCK_X1 - 2.0 - E, DOCK_X1 + E, YC - 6.3, YC + 6.3, ZCN - 2.6, 19.0 + E, "usb_dock_shell_slot"))
        for i, s in enumerate((-1, 1)):                # nibs the plug's overmould snaps under
            y0, y1 = sorted((YC + s * (UW / 2 + 0.2), YC + s * (UW / 2 - 0.6)))
            c.append(g.add(b, DOCK_X0 + 4.0, DOCK_X1 - 4.0, y0, y1, 9.4 + UH + 0.3, 9.4 + UH + 1.1, f"usb_dock_nib{i+1}"))
        return c
    ec.NEW["usb_dock"] = make
    ec.COL["usb_dock"] = g.CHAR
    ec.joint_p("usbdock", [(DOCK_X0 + DOCK_X1) / 2, YC, 0.0], "+Z", ["base"], "usb_dock", g.FLOOR + 0.1, 8.0, step="power",
               note="USB dock block to the floor, head under the base", extra=0.5)

    def plug():
        b = "PROXY_usb_a_fixed"
        c = ec.box(b, DOCK_X0 + 2.2, DOCK_X1 - 2.0, YC - UW / 2, YC + UW / 2, 9.4, 9.4 + UH, b + "_overmould", None)
        c.append(g.add(b, DOCK_X1 - 2.0 - E, DOCK_X1 + 10.0, YC - 6.0, YC + 6.0, ZCN - 2.25, ZCN + 2.25, b + "_shell"))
        return c
    ec.PROX["PROXY_usb_a_fixed"] = plug
    ec.COL["PROXY_usb_a_fixed"] = "#4060c0"


def cartridge():
    b = "bank_carrier"
    # mouth for the fixed plug's shell, and a pocket that grips the socket's overmould against the rear wall
    ec.cut(b, ec.box(b, CAR_X0 - E, IN_X0 + E, YC - 6.6, YC + 6.6, ZCN - 2.9, ZCN + 2.9, "carrier_socket_mouth"))
    ec.join(b, g.add(b, IN_X0 - E, IN_X0 + SOCKET_L + 2.0, YC - UW / 2 - 2.2, YC - UW / 2 - 0.2, IN_Z0 - E, ZCN + UH / 2 + 1.5, "carrier_socket_rib"))
    ec.join(b, g.add(b, IN_X0 + SOCKET_L, IN_X0 + SOCKET_L + 2.0, YC - UW / 2 - 0.2 - E, IN_Y1 + E, IN_Z0 - E, ZCN - 1.5, "carrier_socket_stop"))
    ec.join(b, g.add(b, IN_X0 + 4.0, IN_X0 + SOCKET_L - 4.0, YC - UW / 2 - 0.2 - E, YC - UW / 2 + 0.6, ZCN + UH / 2 + 0.3, ZCN + UH / 2 + 1.1, "carrier_socket_nib"))
    # detent: a bump on the bay floor, and a sprung tab in the cartridge floor with a hole that drops over it.
    # A groove under the cartridge lets its floor pass the bump; only the tab's own land has to ride over it.
    # (This way round the cartridge's underside is flat and it prints without support.)
    tx0, tx1, ty0, ty1 = g.W - 33.0, g.W - 19.0, 138.0, 144.0
    ym, xb, zu = (ty0 + ty1) / 2, tx0 + 6.0, g.FLOOR + 0.2
    for k, (x0, x1, y0, y1) in enumerate(((tx0 - 0.6, tx1, ty0 - 0.6, ty0), (tx0 - 0.6, tx1, ty1, ty1 + 0.6), (tx0 - 0.6, tx0, ty0 - 0.6, ty1 + 0.6))):
        ec.cut(b, g.cut(b, x0, x1, y0, y1, zu - E, IN_Z0 + E, f"carrier_tab_slit{k+1}"))
    ec.cut(b, g.cyl(b, [xb, ym, zu - E], 3.6, IN_Z0 - zu + 2 * E, "Z", "carrier_tab_hole", "cut"))
    ec.cut(b, g.cut(b, CAR_X0 - E, tx0 - 0.6 + E, ym - 2.0, ym + 2.0, zu - E, zu + DETENT_H, "carrier_bump_groove"))
    ec.join("base", ec.cyl("base", [xb, ym, g.FLOOR - E], "+Z", 3.0, DETENT_H + E, "carrier_detent_bump", "join"))
    ec.join("base", g.chamfer("base_plinth", [ec.rim([xb, ym, g.FLOOR + DETENT_H], "+Z", 1.5)], 0.4, "carrier_detent_bump_ramp"))

    def socket():
        s = "PROXY_usb_a_socket"
        c = ec.box(s, IN_X0, IN_X0 + SOCKET_L, YC - UW / 2, YC + UW / 2, ZCN - UH / 2, ZCN + UH / 2, s + "_overmould", None)
        c.append(g.cut(s, IN_X0 - E, IN_X0 + 11.0, YC - 6.2, YC + 6.2, ZCN - 2.4, ZCN + 2.4, s + "_mouth"))      # where the dock's plug goes in
        return c
    ec.PROX["PROXY_usb_a_socket"] = socket
    ec.COL["PROXY_usb_a_socket"] = "#4060c0"

    def bank():
        s = "PROXY_power_bank"
        return ec.box(s, BANK_X0, BANK_X0 + V["bank_l"], IN_Y0 + 0.5, IN_Y0 + 0.5 + V["bank_w"], IN_Z0 + 0.4, IN_Z0 + 0.4 + V["bank_t"],
                      "bank_blank", None)
    ec.PROX["PROXY_power_bank"] = bank
    ec.COL["PROXY_power_bank"] = "#5b6470"


def lead_park():
    """Two prongs on the POWER/AUX panel hold the internal lead's plug while an external supply is in the socket."""
    x = g.PX1 - V["pi_musb_x"]
    for i, dx in enumerate((-8.0, 6.0)):
        ec.join("io_rear", g.add("io_rear", x + dx, x + dx + 1.8, g.R_PANEL1 - E, g.R_PANEL1 + 8.0, 19.5, 26.5, f"lead_park_prong{i+1}"))


CARTRIDGE_SET = ["bank_carrier", "bank_pull", "PROXY_power_bank", "PROXY_usb_a_socket"]


def build():
    ec.DROP.add("PROXY_power_bank")
    dock()
    cartridge()
    lead_park()
    assert V["bank_l"] <= MAX_BANK["l"] and V["bank_w"] <= MAX_BANK["w"] and V["bank_t"] <= MAX_BANK["t"], MAX_BANK
