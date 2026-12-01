"""Removable power-bank cartridge and the single power input (findings M06, M09).

The cartridge is an open tray and the bank's lead is plugged in by hand; there is no blind-mate dock.
The bank lies against the tray's inner end and its front wall, with its port end toward the pull. A keeper rib
across the floor stops it sliding toward the pull, and beyond that rib at least 25 mm of the tray is left empty
("lead room") for the plug and a U-turn of cable. The cable then runs back inward along the tray's rear wall, in the
gap beside the bank, above a low guide rib that keeps the bank against the front wall, and leaves through the notch
at the tray's inner end and the notch in the bay partition, toward the Pi. To take the bank out: pull the cartridge
part-way, unplug the lead in the lead room, pull the cartridge clear.
The Pi keeps one power input, its own micro-USB socket: the internal lead normally sits in it, and is parked on
a clip on the POWER/AUX panel when an external supply is plugged in instead. No bank model is chosen yet, so the
bank is a placeholder envelope (ESTIMATE) inside the largest space the cartridge really offers; the keeper and the
guide rib follow the registry's bank_l and bank_w.
"""
import eng_common as ec
import generate as g
from registry import V

E = g.E
CAR_X0, CAR_X1 = g.BKX0 + 0.5, g.W                     # cartridge outer
IN_X0, IN_X1 = g.BKX0 + 2.1, g.BKX1                    # cartridge inner faces (generate's carrier_cavity)
IN_Y0, IN_Y1 = g.RY0 + 2.6, g.BKY1 - 2.5
IN_Z0 = g.FLOOR + 1.8
DETENT_H = 0.5                                           # bump on the bay floor that the cartridge's sprung tab drops over
BANK_X0 = IN_X0 + 1.0                                  # the bank sits against the tray's INNER end
BANK_Y0 = IN_Y0 + 0.5                                  # and against its front wall
BANK_Z0 = IN_Z0 + 0.4
LEAD_ROOM = 25.0                                       # least free length kept at the pull end for the plug and the cable's U-turn
KEEP_T, KEEP_H, KEEP_CLR = 2.0, 6.0, 0.5               # keeper rib across the floor, just outboard of the bank
KEEP_CABLE_GAP = 12.0                                  # the keeper stops this far short of the rear wall: the cable passes
KEEP_PORT_GAP = 30.0                                   # and is open this wide about the bank's centreline: the plug passes, wherever the port is
GUIDE_T, GUIDE_H, GUIDE_CLR = 1.5, 5.0, 0.4            # guide rib along the floor, on the bank's rear side
CHANNEL_MIN = 4.5                                      # least cable channel between the bank and the tray's rear wall
LEAD_T = 4.0                                           # cable stand-in thickness
RIB_LAP = 0.3                                          # ribs start this far inside the tray floor so that the joins touch
MAX_BANK = dict(l=round(IN_X1 - BANK_X0 - LEAD_ROOM - KEEP_T - KEEP_CLR, 1), w=round(IN_Y1 - BANK_Y0 - CHANNEL_MIN, 1),
                t=round(g.DECK_Z0 - 0.3 - IN_Z0 - 1.0, 1))


def cartridge():
    b = "bank_carrier"
    bx1, by1 = BANK_X0 + V["bank_l"], BANK_Y0 + V["bank_w"]            # the bank's outer end and rear side
    yc, zc = BANK_Y0 + V["bank_w"] / 2, BANK_Z0 + V["bank_t"] / 2        # port: taken as the middle of the outer end (ESTIMATE)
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

    # keeper: two lengths of one rib across the floor. The middle is open for the plug, the rear end for the cable.
    kx0 = bx1 + KEEP_CLR
    for k, (y0, y1) in enumerate(((IN_Y0 - RIB_LAP, yc - KEEP_PORT_GAP / 2), (yc + KEEP_PORT_GAP / 2, IN_Y1 - KEEP_CABLE_GAP))):
        assert y1 - y0 >= 6.0, "keeper length"
        ec.join(b, g.add(b, kx0, kx0 + KEEP_T, y0, y1, IN_Z0 - RIB_LAP, IN_Z0 + KEEP_H, f"carrier_keeper{k+1}"))
    assert IN_X1 - (kx0 + KEEP_T) >= LEAD_ROOM, "lead room"
    # guide rib: holds the bank against the front wall. The cable lies above it, in the full gap between bank and rear wall.
    gy0 = by1 + GUIDE_CLR
    assert IN_Y1 - by1 >= CHANNEL_MIN and gy0 + GUIDE_T < IN_Y1, "cable channel"
    ec.join(b, g.add(b, BANK_X0 + 8.0, bx1 - 8.0, gy0, gy0 + GUIDE_T, IN_Z0 - RIB_LAP, IN_Z0 + GUIDE_H, "carrier_guide_rib"))
    # generate's cable notches (tray inner end, bay partition) stop 1.5 mm short of the tray's rear inside wall, which would leave
    # the cable 3.5 mm beside the bank's corner. Both are widened to that wall's line.
    ny0 = g.BKY1 - 4.0
    assert IN_Y1 > ny0
    ec.cut(b, g.cut(b, g.BKX0, g.BKX0 + 3.0, ny0 - E, IN_Y1, 8.0, 18.0, "carrier_cable_notch_wide"))
    ec.cut("base", ec.box("base", g.SDZ1 - E, g.BKX0 + E, ny0 - E, IN_Y1, 8.0, 18.0, "partition_cable_notch_wide"))
    # The tray's notch is open to the top of its end wall: with the tray out of the bay the lead is dropped into the slot from
    # above, and as the tray is drawn out the wall slides along the lead until the unplugged plug passes through. A closed
    # window there would have to be threaded every time.
    ec.cut(b, g.cut(b, g.BKX0, g.BKX0 + 3.0, g.PY1 - 12.0, IN_Y1, 18.0 - E, g.DECK_Z0 + E, "carrier_cable_notch_open_top"))
    # The window from the bay into the POWER / AUX garage passed 8.6 x 10 mm: a right-angle micro-USB plug (11 x 7.5 typical)
    # did not go through. It is now 8.6 x 16.
    ec.cut("base", ec.box("base", g.PX1 - 4.0, g.PX1 + 1.5, g.R_PANEL1 + 1.5, g.BKY1, 6.0, 22.0, "pigtail_notch_tall"))
    assert tx0 - 0.6 > kx0 + KEEP_T + 5.0, "the sprung tab and its slits lie outboard of the keeper and the guide rib"

    def bank():
        s = "PROXY_power_bank"
        return ec.box(s, BANK_X0, bx1, BANK_Y0, by1, BANK_Z0, BANK_Z0 + V["bank_t"], "bank_blank", None)
    ec.PROX["PROXY_power_bank"] = bank
    ec.COL["PROXY_power_bank"] = "#5b6470"

    # the lead: plug at the port, across to the rear wall inside the lead room, then inward above the guide rib and out through the notches
    lz0 = max(IN_Z0 + GUIDE_H, 8.0) + 0.5                                 # the run's underside: over the guide rib, inside the notches (Z 8 to 18)
    ly1 = IN_Y1 - 0.5
    px1 = bx1 + 22.0
    assert lz0 + LEAD_T <= 18.0 - 0.5, "the cable fits the notches"
    assert min(zc + 4.0, lz0 + LEAD_T) - max(zc - 4.0, lz0) >= 2.0, "the cable's run meets the plug body (stand-in must be one solid)"
    assert zc - 4.0 >= BANK_Z0 and ly1 - LEAD_T >= by1 + 0.4 and px1 + LEAD_T <= IN_X1 - 2.0
    assert yc + 6.0 + 1.0 <= yc + KEEP_PORT_GAP / 2 and ly1 - LEAD_T >= IN_Y1 - KEEP_CABLE_GAP + 1.0, "plug and cable pass the keeper's gaps"

    def lead():
        s = "PROXY_bank_lead"
        c = ec.box(s, bx1, px1, yc - 6.0, yc + 6.0, zc - 4.0, zc + 4.0, s + "_plug", None)
        c.append(g.add(s, px1 - 1.0, px1 + LEAD_T, yc - LEAD_T / 2, ly1, lz0, lz0 + LEAD_T, s + "_turn"))
        c.append(g.add(s, g.SDZ1, px1 + LEAD_T, ly1 - LEAD_T, ly1, lz0, lz0 + LEAD_T, s + "_run"))
        return c
    ec.PROX["PROXY_bank_lead"] = lead
    ec.COL["PROXY_bank_lead"] = "#4060c0"


def lead_park():
    """Two prongs on the POWER/AUX panel hold the internal lead's plug while an external supply is in the socket."""
    x = g.PX1 - V["pi_musb_x"]
    for i, dx in enumerate((-8.0, 6.0)):
        ec.join("io_rear", g.add("io_rear", x + dx, x + dx + 1.8, g.R_PANEL1 - E, g.R_PANEL1 + 8.0, 19.5, 26.5, f"lead_park_prong{i+1}"))


CARTRIDGE_SET = ["bank_carrier", "bank_pull", "PROXY_power_bank", "PROXY_bank_lead"]


def build():
    ec.DROP.add("PROXY_power_bank")
    cartridge()
    lead_park()
    # MAX_BANK: length = tray inner length less the inner-end gap, the lead room and the keeper; width keeps the cable channel
    assert V["bank_l"] <= MAX_BANK["l"] and V["bank_w"] <= MAX_BANK["w"] and V["bank_t"] <= MAX_BANK["t"], MAX_BANK
