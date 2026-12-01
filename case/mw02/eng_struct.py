"""Structural joints (finding B04): base halves, base_rail, decks, name plate, lid halves, LCD bezel, front clasp,
and the Pi's hold-down.

Every joint is an M3 screw that either cuts its own thread in a printed pilot hole (type P) or runs into a hex
nut held in a printed pocket (type N). Hinge fixings are in eng_hinge.py; door, strip and I/O fixings are in
their own modules.
"""
import eng_cable as cab
import eng_common as ec
import generate as g
from registry import V

W, D, E, XS, LS = g.W, g.D, g.E, g.XS, g.LS
FH = V["foot_h"]
KEEL_Z0 = -FH + 0.4
KEEL = (XS - V["keel_w"] / 2, XS + V["keel_w"] / 2, 8.0, 172.0)
ZN1 = g.ZC - 2.0                       # name plate top
ROOF = ZN1 - 2.0                       # underside of the name plate's roof
BOSS_TOP = g.DECK_Z1 + 3.0             # deck_bank's bosses the name plate screws into
UNDER = 6.0                            # deck_pi's bosses hang under it instead, so that deck prints flat on its top face
PLATE = ((96.5, 156.0, "deck_pi"), (187.0, 122.0, "deck_bank"))     # two screws, on a diagonal
HOOD = (94.0, 202.0, 120.0, 164.4)     # cavity under the name plate: x0, x1, y0, y1
DECK_OPENING = (92.6, 100.8, 124.5, 147.0)   # over the Pi's DSI connector: the cable and the control wires come up here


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
    n = 0
    for y in (15.0, 95.0, 165.0):
        for x in (XS - 6.0, XS + 6.0):
            n += 1
            ec.joint_n(f"keel{n}", [x, y, g.FLOOR], "-Z", ["base"], "base_keel", g.FLOOR, 6.0, along="+Y", step="base",
                       note="keel to one base half; head flush in the pocket or bay floor, hex nut in a pocket in the keel's top face")


def rail_fixing():
    """base_rail is pulled down onto the rear wall by long screws from below; their heads hide in the bar's seat."""
    z0, y = g.BAR_Z1 + 0.2, D - 4.4
    grip = g.DECK_Z0 + 0.5 - z0
    length = 5.0 * round((grip + 9.0) / 5.0)          # stock length nearest to 9 mm of thread in the rail (40 since the deck went up; was 35)
    assert 6.0 <= length - grip <= (g.ZC - 1.0) - (g.DECK_Z0 + 0.5) - 2.0, "rail screws: thread in base_rail, and plastic left above the pilot"
    for i, x in enumerate((174.0, 204.0, 262.0)):
        ec.joint_p(f"rail{i+2}", [x, y, z0], "+Z", ["base"], "base_rail", grip, length, step="base",
                   note="base_rail to the rear wall, from below")
    # the left end has the POWER/AUX track's fixings beside it: one screw from above instead, into the solid corner
    ec.joint_p("rail1", [31.5, y, g.ZC - 1.0], "-Z", ["base_rail"], "base", g.ZC - 1.0 - (g.DECK_Z0 + 0.5), 16.0, step="base",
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


def pi_holddown():
    """The Pi takes no screws (its holes are for M2.5): four posts under the deck sit on its hole pads, 0.2 mm clear,
    and a peg on each goes through the hole. With the deck in, the board cannot lift or slide."""
    hx = V["pi_hole_inset"]
    for i, (dx, dy) in enumerate(((0, 0), (V["pi_hole_dx"], 0), (0, V["pi_hole_dy"]), (V["pi_hole_dx"], V["pi_hole_dy"]))):
        x, y = g.PX1 - hx - dx, g.PY1 - hx - dy
        ec.join("deck_pi", g.cyl("deck_pi", [x, y, g.PZ1 + 0.2], 5.0, g.DECK_Z0 - g.PZ1 - 0.2 + E, "Z", f"pi_post{i+1}", "join"))
        ec.join("deck_pi", g.cyl("deck_pi", [x, y, g.PZ0 + 0.2], 2.4, g.PZ1 - g.PZ0 + E, "Z", f"pi_peg{i+1}", "join"))
        ec.cut("PROXY_pi2b", g.cyl("PROXY_pi2b", [x, y, g.PZ0 - E], 2.75, g.PZ1 - g.PZ0 + 2 * E, "Z", f"pi_hole{i+1}", "cut"))


def hood():
    """The name plate is hollow: under it the cables cross the deck, fold, and the display cable drops into the Pi.

    It goes on last, from above, with two countersunk screws, one into a boss on each deck; its rib presses the
    cable pair onto a pedestal just in front of base_rail, which is the base-side strain relief."""
    x0, x1, y0, y1 = HOOD
    z0 = g.DECK_Z1
    ec.pre("name_plate", g.cut("name_plate", x0, x1, y0, y1, z0 - E, ROOF, "name_plate_cavity"))
    ec.pre("name_plate", g.cut("name_plate", cab.SLX0 - 0.5, cab.SLX1 + 0.5, y1 - E, 166.0 + E, z0 - E, ROOF, "name_plate_cable_gap"))
    ox0, ox1, oy0, oy1 = DECK_OPENING
    ec.cut("deck_pi", g.cut("deck_pi", ox0, ox1, oy0, oy1, g.DECK_Z0 - E, z0 + E, "deck_cable_opening"))
    for i, (x, y, deck) in enumerate(PLATE):
        if deck == "deck_pi":          # boss under the deck; the name plate's own boss comes all the way down to the deck
            ec.join(deck, g.add(deck, x - 4.0, x + 4.0, y - 4.0, y + 4.0, g.DECK_Z0 - UNDER, g.DECK_Z0 + E, f"plate_boss{i+1}"))
            ec.join("name_plate", g.add("name_plate", x - 4.0, x + 4.0, y - 4.0, y + 4.0, z0 + 0.1, ROOF + E, f"plate_roof_boss{i+1}"))
            ec.joint_i(f"plate{i+1}", [x, y, ZN1], "-Z", ["name_plate"], deck, ZN1 - z0, 16.0, step="cables",
                       note="name plate to deck_pi, from above; the last part on before the lid is closed")
        else:
            ec.pre("name_plate", g.cut("name_plate", x - 4.2, x + 4.2, y - 4.2, y + 4.2, z0 - E, BOSS_TOP + 0.2, f"plate_boss_pocket{i+1}"))
            ec.join(deck, g.add(deck, x - 4.0, x + 4.0, y - 4.0, y + 4.0, z0 - E, BOSS_TOP, f"plate_boss{i+1}"))
            ec.join("name_plate", g.add("name_plate", x - 4.0, x + 4.0, y - 4.0, y + 4.0, BOSS_TOP + 0.2, ROOF + E, f"plate_roof_boss{i+1}"))
            ec.joint_i(f"plate{i+1}", [x, y, ZN1], "-Z", ["name_plate"], deck, ZN1 - BOSS_TOP, 10.0, step="cables", kind="short",
                       note="name plate to a boss on deck_bank, from above; the last part on before the lid is closed")
    # strain relief: a rib under the name plate's roof presses the cable pair onto the deck's flat top
    ca, cb = cab.CLAMP_Y
    ec.join("name_plate", g.add("name_plate", cab.SLX0, cab.SLX1, ca, cb, cab.ZLAY + cab.T2 + 0.02, ROOF + E, "ffc_clamp_rib"))
    # seat for the auxiliary cable's breakout board, flat on deck_bank: a fence round it, and a rib from the roof keeps it down
    bx0, bx1, by0, by1, zb = cab.AUX_BOARD
    zf = zb + 1.6
    feats = [(bx0, bx1, by0 - 1.6, by0 - 0.2, "fence1"), (bx0, bx1, by1 + 0.2, by1 + 1.6, "fence2"),
             (bx1 + 0.2, bx1 + 1.7, by0 - 1.6, by1 + 1.6, "stop1"),
             (bx0 - 1.7, bx0 - 0.2, by0 - 1.6, by0 + 1.6, "stop2"), (bx0 - 1.7, bx0 - 0.2, by1 - 1.6, by1 + 1.6, "stop3")]
    for a, b, c, d, nm in feats:
        ec.join("deck_bank", g.add("deck_bank", a, b, c, d, z0 - E, zf, "aux_seat_" + nm))
    ym = (by0 + by1) / 2
    ec.join("name_plate", g.add("name_plate", bx0 + 0.5, bx0 + 5.5, ym - 5.0, ym + 5.0, zb + 4.1 + 0.2, ROOF + E, "aux_board_holddown"))


def lid_seam():
    """Box joint between the lid parts: two tabs of lid_display in pockets of lid_audio, one hidden screw each."""
    z0 = g.ZC + 18.0
    for i, y0 in enumerate((7.0, 126.0)):       # clear of the latch's flexure seats and of the stile's own screws
        ec.join("lid_display", g.add("lid_display", LS - E, LS + 13.0, y0, y0 + 20.0, z0, g.ZA, f"lid_tab{i+1}"))
        ec.cut("lid_audio", ec.box("lid_audio", LS - E, LS + 13.3, y0 - 0.3, y0 + 20.3, z0 - 0.2, g.ZA + E, f"lid_tab_pocket{i+1}"))
        ec.joint_p(f"lidseam{i+1}", [LS + 7.5, y0 + 10.0, g.BAY_Z0], "+Z", ["lid_audio"], "lid_display", z0 - g.BAY_Z0, 20.0, lid=True,
                   step="lid", note="lid halves; head under the door bezel's latch stile")


def lcd_bezel_screws():
    z = g.ZC + 0.5
    for i, (x, y) in enumerate(((20.0, 9.5), (132.0, 9.5), (20.0, 143.5), (132.0, 143.5))):
        ec.joint_i(f"bezel{i+1}", [x, y, z], "+Z", ["lcd_bezel"], "lid_display", 2.5, 8.0, lid=True, step="lid",
                   note="LCD bezel to the lid, visible screw")


CLASP_T = 2.2      # strap thickness. The strap is 24 mm long now (was 13), so it is thicker than the old 1.5 to keep a usable snap


def clasp():
    """Front transport clasp: a sprung strap bolted to the lid's front skirt; a window in it snaps over a rib on the base.

    All of it rides on the front face, Y = g.YF. The rib and the window stay at the height of the base's front lip (lip_h).
    The two bolts and their loose nuts are at g.CLASP_ZB: the nuts stand 2.4 mm into the keyboard pocket from the skirt's
    inside face, where the keyboard's case is 1 mm away, so they have to be ABOVE its case border. With the border at 31
    (owner) that put them 11 mm higher than before (38.5, was 27.5), which makes the strap's free length 24.3 mm instead of
    13.3 and the snap about six times softer. If the keyboard's FRONT edge proves lower than its sides, CLASP_ZB can come down."""
    x0, x1 = 132.0, 164.0
    lh = V["lip_h"] + 0.5
    yf, zb = g.YF, g.CLASP_ZB
    yn = g.KY0                                        # inside face of the skirt's front wall: the nuts sit on it
    assert abs(yn - (yf + 3.0)) < 1e-9 and zb - 3.0 >= g.ZKB + 1.5, "clasp nuts: on the skirt's inside face, above the keyboard's case border"

    def make():
        c = ec.box("front_latch", x0, x1, yf - (CLASP_T - 1.5), yf + 1.5, 11.0, g.CLASP_Z1, "front_latch_blank", None)     # thicker than the 1.5 seat: it stands proud
        c.append(g.cut("front_latch", x0 + 7.6, x1 - 7.6, yf - (CLASP_T - 1.5) - E, yf + 1.5 + E, 13.3, 15.1, "front_latch_window"))
        return c
    ec.NEW["front_latch"] = make
    ec.COL["front_latch"] = g.CHAR
    ec.LIDSET.append("front_latch")
    ec.join("base", ec.box("base", x0 + 8.0, x1 - 8.0, yf + 1.0, yf + 1.7 + E, 13.6, 14.8, "clasp_rib", "join"))
    ec.join("base", g.chamfer("base", [[(x0 + x1) / 2, yf + 1.0, 14.8]], 0.5, "clasp_rib_ramp"))
    for i, x in enumerate((x0 + 6.0, x1 - 6.0)):      # through-bolts: button head outside, nut inside the skirt
        p = [x, yf - (CLASP_T - 1.5), zb]          # on the strap's front face
        for t in ("front_latch", "lid_display"):
            ec.cut(t, ec.cyl(t, ec.at(p, "+Y", -E), "+Y", V["m3_clear"], 3.0 + 2 * E, f"fclasp{i+1}_clr_{t}"))
        ec.screw(f"clasp{i+1}", p, "+Y", "M3", 6.0, "btn", lid=True)
        nb = f"HW_nut_clasp{i+1}"
        ec.PROX[nb] = (lambda nb=nb, x=x: ec.cyl(nb, [x, yn, zb], "+Y", 6.0, V["nut_m3_h"], nb + "_blank", None)
                       + [g.cyl(nb, [x, yn - E, zb], 3.0, V["nut_m3_h"] + 2 * E, "Y", nb + "_bore", "cut")])
        ec.COL[nb] = ec.STEEL
        ec.LIDSET.append(nb)
        ec.FAST.append(dict(id=f"clasp{i+1}", type="N", size="M3", length=6.0, head="btn", insert="DIN 934 M3 hex nut, loose", pos=p,
                            axis="+Y", through=["front_latch", "lid_display"], into=nb, engage=V["nut_m3_h"], step="clamshell",
                            note="clasp to the lid skirt; nut held from inside the skirt"))
    assert lh < 22.0


def build():
    ec.DROP.add("front_latch")
    keel()
    rail_fixing()
    decks()
    pi_holddown()
    hood()
    lid_seam()
    lcd_bezel_screws()
    clasp()
