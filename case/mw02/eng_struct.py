"""Structural joints (finding B04): base halves, base_rail, decks, name plate, lid halves, LCD bezel, front clasp.

Hinge fixings are in eng_hinge.py; the door bezel and strip plate fix in eng_audio.py / eng_ctrl.py.
"""
import eng_common as ec
import generate as g
from registry import V

W, D, E, XS, LS = g.W, g.D, g.E, g.XS, g.LS
FH = V["foot_h"]
KEEL_Z0 = -FH + 0.4
KEEL = (XS - V["keel_w"] / 2, XS + V["keel_w"] / 2, 8.0, 172.0)


def keel():
    """Strap under the base seam: it clamps the two halves together and its four pegs set their alignment."""
    x0, x1, y0, y1 = KEEL
    pegs = [(XS - 6.0, 35.0), (XS + 6.0, 35.0), (XS - 6.0, 140.0), (XS + 6.0, 140.0)]

    def make():
        c = ec.box("base_keel", x0, x1, y0, y1, KEEL_Z0, 0.0, "keel_blank", None)
        for i, (x, y) in enumerate(pegs):
            c.append(g.cyl("base_keel", [x, y, -E], 6.0, 1.4 + E, "Z", f"keel_peg{i+1}", "join"))
        return c
    ec.NEW["base_keel"] = make
    ec.COL["base_keel"] = g.CHAR
    for i, (x, y) in enumerate(pegs):
        ec.cut("base", ec.cyl("base", [x, y, -E], "+Z", 6.3, 1.6 + E, f"keel_peg_hole{i+1}"))
    grip = g.FLOOR + 0.75
    n = 0
    for y in (15.0, 55.0, 95.0, 115.0, 165.0):
        for x, sd in ((XS - 6.0, "-X"), (XS + 6.0, "+X")):
            n += 1
            ec.joint_b(f"keel{n}", [x, y, g.FLOOR], "-Z", ["base"], "base_keel", grip, 8.0, sd, 1.4, step="base",
                       note="keel to one base half; head flush in the pocket or bay floor")


def rail_fixing():
    """base_rail is pulled down onto the rear wall by long screws from below; their heads hide in the bar's seat."""
    z0, y = g.BAR_Z1 + 0.2, D - 4.4
    for i, x in enumerate((174.0, 215.0, 262.0)):
        ec.joint_a(f"rail{i+2}", [x, y, z0], "+Z", ["base"], "base_rail", g.DECK_Z0 + 0.5 - z0, 30.0, step="base",
                   note="base_rail to the rear wall; these three carry the lid's stop load")
    # the left end has the POWER/AUX track's fixings beside it: one screw from above instead, into the solid corner
    ec.joint_a("rail1", [31.5, y, g.ZC - 1.0], "-Z", ["base_rail"], "base", g.ZC - 1.0 - (g.DECK_Z0 + 0.5), 16.0, step="base",
               note="base_rail's left end to the rear-left corner, from above, before the lid goes on")


def decks():
    """Decks are trapped: front tongues in slots of the divider wall, rear tongues under notches of base_rail."""
    z0, z1 = g.DECK_Z0, g.DECK_Z1
    for deck, fronts, rears in (("deck_pi", (21.0, 95.0), (50.0, 88.0)), ("deck_bank", (160.0, 255.0), (192.0, 245.0))):
        for i, x in enumerate(fronts):
            ec.join(deck, g.add(deck, x - 5.8, x + 5.8, g.RY0 - 1.5, g.RY0 + 0.4, z0, z1, f"{deck}_front_tongue{i+1}"))
            ec.cut("base", ec.box("base", x - 6.1, x + 6.1, g.RY0 - 1.8, g.RY0 + E, z0 - 0.1, z1 + 0.15, f"{deck}_front_slot{i+1}"))
        for i, x in enumerate(rears):
            ec.join(deck, g.add(deck, x - 5.8, x + 5.8, g.AY - 9.4, g.AY - 7.4, z0 + 0.55, z1, f"{deck}_rear_tongue{i+1}"))
            ec.cut("base_rail", ec.box("base_rail", x - 6.1, x + 6.1, g.AY - 8.8 - E, g.AY - 7.1, z0 + 0.5 - E, z1 + 0.2, f"{deck}_rear_notch{i+1}"))
    for i, (x, deck) in enumerate(((105.0, "deck_pi"), (180.0, "deck_bank"))):
        ec.joint_a(f"plate{i+1}", [x, 136.0, z0], "+Z", [deck], "name_plate", V["deck_t"], 8.0, step="base",
                   note="name plate to a deck, from below before the deck goes in")


def lid_seam():
    """Box joint between the lid parts: two tabs of lid_display in pockets of lid_audio, one hidden screw each."""
    z0 = g.ZC + 18.0
    for i, y0 in enumerate((7.0, 126.0)):       # clear of the latch's flexure seats and of the stile's own screws
        ec.join("lid_display", g.add("lid_display", LS - E, LS + 13.0, y0, y0 + 20.0, z0, g.ZA, f"lid_tab{i+1}"))
        ec.cut("lid_audio", ec.box("lid_audio", LS - E, LS + 13.3, y0 - 0.3, y0 + 20.3, z0 - 0.2, g.ZA + E, f"lid_tab_pocket{i+1}"))
        ec.joint_a(f"lidseam{i+1}", [LS + 7.5, y0 + 10.0, g.BAY_Z0], "+Z", ["lid_audio"], "lid_display", z0 - g.BAY_Z0, 20.0, lid=True,
                   step="lid", note="lid halves; head under the door bezel's latch stile")


def lcd_bezel_screws():
    z = g.ZC + 0.5
    for i, (x, y) in enumerate(((20.0, 9.5), (132.0, 9.5), (20.0, 143.5), (132.0, 143.5))):
        ec.joint_a(f"bezel{i+1}", [x, y, z], "+Z", ["lcd_bezel"], "lid_display", 2.5, 6.0, size="M2.5", lid=True, step="lid",
                   note="LCD bezel to the lid, visible graphite screw")


def clasp():
    """Front transport clasp: a sprung strap bolted to the lid's front skirt; a window in it snaps over a rib on the base."""
    x0, x1 = 132.0, 164.0
    lh = V["lip_h"] + 0.5

    def make():
        c = ec.box("front_latch", x0, x1, 0.0, 1.5, 13.0, 30.0, "front_latch_blank", None)
        c.append(g.cut("front_latch", x0 + 7.6, x1 - 7.6, -E, 1.5 + E, 13.3, 15.1, "front_latch_window"))
        return c
    ec.NEW["front_latch"] = make
    ec.COL["front_latch"] = g.CHAR
    ec.LIDSET.append("front_latch")
    ec.join("base", ec.box("base", x0 + 8.0, x1 - 8.0, 1.0, 1.7 + E, 13.6, 14.8, "clasp_rib", "join"))
    for i, x in enumerate((x0 + 6.0, x1 - 6.0)):      # through-bolts: button head outside, nut inside the skirt
        p = [x, 0.0, 27.5]
        for t in ("front_latch", "lid_display"):
            ec.cut(t, ec.cyl(t, ec.at(p, "+Y", -E), "+Y", V["m3_clear"], 3.0 + 2 * E, f"fclasp{i+1}_clr_{t}"))
        ec.screw(f"clasp{i+1}", p, "+Y", "M3", 6.0, "btn", lid=True)
        nb = f"HW_nut_clasp{i+1}"
        ec.PROX[nb] = (lambda nb=nb, x=x: ec.cyl(nb, [x, 3.0, 27.5], "+Y", 6.0, V["nut_m3_h"], nb + "_blank", None)
                       + [g.cyl(nb, [x, 3.0 - E, 27.5], 3.0, V["nut_m3_h"] + 2 * E, "Y", nb + "_bore", "cut")])
        ec.COL[nb] = ec.STEEL
        ec.LIDSET.append(nb)
        ec.FAST.append(dict(id=f"clasp{i+1}", type="N", size="M3", length=6.0, head="btn", insert="DIN 562 M3 nut, loose", pos=p,
                            axis="+Y", through=["front_latch", "lid_display"], into=nb, engage=V["nut_m3_h"], step="clamshell",
                            note="clasp to the lid skirt; nut held from inside the skirt"))
    assert lh < 22.0


def build():
    ec.DROP.add("front_latch")
    keel()
    rail_fixing()
    decks()
    lid_seam()
    lcd_bezel_screws()
    clasp()
