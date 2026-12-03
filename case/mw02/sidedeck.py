#!/usr/bin/env python3
"""Side-deck cartridges: extra inserts for the audio bay (handoff from the software session, 2026-12-02).

  python sidedeck.py jobs      writes scripts/sidedeck_export.json (a batch for the SolidCraft MCP server)
  python sidedeck.py collect   manufacturing/print_options/<insert>.stl, print-oriented, and the STEP files

Every cartridge is the blank of insert_r4 / insert_echo (eng_bay: same outline, same two lugs, same sprung tab, same
tip relief), so it fits the bay and tips out of it exactly as those two do, and nothing in lid, door or bezel changes.
It prints like insert_r4: back on the plate, no supports.

pocket() is the general one: a device L x W x T lying flat behind the door, with notches through the insert's walls
and an optional cavity behind the device. A cartridge is one entry in INSERTS.

Device sizes here are PUBLISHED figures, not measurements (the MacroPad: from the maker's CAD model). Measure before printing.
"""
import json
import os
import sys

import eng_bay as bay
import generate as g
import manufacture as man

HERE = os.path.dirname(os.path.abspath(__file__))
C, E = g.C, g.E
SET_BACK = 0.3            # device front behind the insert's front face, as the two players
BACK_MIN = 1.5            # least plastic behind a pocket or cavity
WALL_MIN = 1.2            # least wall beside a pocket (insert_echo has 1.2)
TAB_KEEP = 4.0            # a pocket stays this far from the tab's wall
DEPTH = round(bay.Z1 - bay.Z0, 3)

# name: device (along X, along Y, thick), clearance per side, notches (wall, from, to along that wall, measured from the
# device's centre; a fourth number makes a side notch a relief that deep, not a through cut), cavity behind the device (along X, along Y, deep), note
INSERTS = {
    "insert_blank": dict(device=None, note="blanking plate for an empty bay"),
    "insert_magtag": dict(device=(80.0, 53.0, 9.3), clr=1.0, notches=(("+X", -15.0, 15.0),), cavity=(62.0, 38.0, 8.0),
                          note="Adafruit MagTag (PartPicker HW-013), landscape, screen to the door; published 80 x 53 x 9.3 mm. "
                               "LiPo in the cavity behind it. The notch in the wall is for a fingertip on the board's short edge, not for a plug: "
                               "an 80 mm board leaves no room for one in an 86 mm bay, so it charges out of the bay."),
    "insert_playdate": dict(device=(76.0, 74.0, 9.0), clr=1.0, notches=(("+X", -37.0, 37.0), ("+Y", -15.0, 15.0)),
                            note="Panic Playdate (PartPicker HW-205), published 76 x 74 x 9 mm. The whole crank side is open, to lift it out by; "
                                 "the crank cannot be turned in the bay (the open door stands beside it). The channel toward the hinge end is for a "
                                 "USB-C or headphone lead into the plug well."),
    "insert_xteink": dict(device=(69.0, 114.0, 6.0), clr=1.0, notches=(("+X", -20.0, 20.0), ("+Y", -15.0, 15.0)),
                          note="Xteink e-ink reader (not in PartPicker), about 114 x 69 x 6 mm from the handoff; upright. Side notch for a fingertip, "
                               "channel toward the hinge end for a USB-C lead."),
    "insert_macropad": dict(device=(59.7, 104.2, 17.6), clr=1.0, shift=(0.0, round(bay.OY0 + TAB_KEEP + 53.5 - bay.CY, 3)),
                            notches=(("+Y", -9.0, 9.0), ("+X", 27.0, 45.0, 6.0)),
                            note="Adafruit MacroPad RP2040 (product 5100, kit 5128). Sizes from Adafruit's own CAD model of the kit, not from the "
                                 "owner's board: board 59.69 x 104.14 mm, 15.6 mm from the bottom plate's screw heads to the key plate's top, USB-C "
                                 "in the middle of one short end and 1.1 mm proud of it, reset button 1.06 mm proud of one long edge. Fitted with "
                                 "its USB-C end toward the hinge (the pad turned half a turn; its firmware can rotate keys and display), plug and "
                                 "lead in the channel to the plug well. The 6 mm relief in the side wall clears the reset button (press it with a pen) and the STEMMA QT socket; it stops short of the outside so the corner with the lug stays joined to the wall. The pocket "
                                 "is as deep as the bay allows (18.3 mm): the key plate lies 2.7 mm below the insert's face, the switch stems stand "
                                 "7.8 mm above it and the encoder shaft 19 mm, keycaps and knob more, so the door stays open and the pad comes out "
                                 "before the lid is shut."),
}


def pocket(name, device=None, clr=1.0, notches=(), cavity=None, shift=(0.0, 0.0), note=""):
    b = name
    c = [g.box(b, bay.OX0, bay.OX1, bay.OY0, bay.OY1, bay.Z0, bay.Z1, b + "_blank")]
    vol = (bay.OX1 - bay.OX0) * (bay.OY1 - bay.OY0) * DEPTH
    if device:
        sx, sy, t = device
        cx, cy = bay.CX + shift[0], bay.CY + shift[1]             # the device's centre
        x0, x1, y0, y1 = cx - sx / 2 - clr, cx + sx / 2 + clr, cy - sy / 2 - clr, cy + sy / 2 + clr
        zp = bay.Z0 + SET_BACK + t + 0.4                       # pocket floor
        assert x0 - bay.OX0 >= WALL_MIN and bay.OX1 - x1 >= WALL_MIN, (name, "walls beside the pocket", x0 - bay.OX0)
        assert y0 - bay.OY0 >= TAB_KEEP and bay.OY1 - y1 >= bay.RELIEF + 1.0, (name, "pocket too near the tab or the lugs' end")
        assert bay.Z1 - zp >= BACK_MIN - 1e-9, (name, "device too thick for the bay")
        c.append(g.cut(b, x0, x1, y0, y1, bay.Z0 - E, zp, b + "_pocket"))
        for i, (wall, a0, a1, *into) in enumerate(notches):
            if wall in ("+X", "-X"):
                assert y0 <= cy + a0 < cy + a1 <= y1
                nx = (x1 - E, bay.OX1 + E) if wall == "+X" else (bay.OX0 - E, x0 + E)
                if into:                                    # a relief this far into the wall, not through it
                    assert bay.OX1 - x1 - into[0] >= WALL_MIN, (name, "relief leaves too little wall")
                    nx = (x1 - E, x1 + into[0]) if wall == "+X" else (x0 - into[0], x0 + E)
                c.append(g.cut(b, nx[0], nx[1], cy + a0, cy + a1, bay.Z0 - E, zp, f"{b}_notch{i+1}"))
            else:
                assert wall == "+Y" and x0 <= cx + a0 < cx + a1 <= x1, (name, "only the lugs' end (+Y, toward the plug well) may be notched: the tab is in the other")
                assert cx + a0 >= bay.LUGS[0][1] + 2.0 and cx + a1 <= bay.LUGS[1][0] - 2.0, (name, "notch too near a lug")
                c.append(g.cut(b, cx + a0, cx + a1, y1 - E, bay.OY1 + E, bay.Z0 - E, zp, f"{b}_notch{i+1}"))
        if cavity:
            kx, ky, kd = cavity
            assert kx <= sx - 6.0 and ky <= sy - 6.0, (name, "the device needs a shelf to lie on round the cavity")
            assert bay.Z1 - (zp + kd) >= BACK_MIN - 1e-9, (name, "cavity too deep", bay.Z1 - zp - BACK_MIN)
            c.append(g.cut(b, cx - kx / 2, cx + kx / 2, cy - ky / 2, cy + ky / 2, zp - E, zp + kd, b + "_cavity"))
    return bay._retention(b, c)


def jobs():
    meta = json.load(open(os.path.join(HERE, "scripts", "meta.json"), encoding="utf-8"))
    tdir = os.path.join(man.TEMP, "sidedeck_" + meta["geometry_rev"])
    os.makedirs(tdir, exist_ok=True)                 # the server exports only into a folder that exists
    cmds = []
    for name, spec in INSERTS.items():
        cmds += pocket(name, **spec)
        cmds.append(C("measure", body=name, summary=True))
        cmds += [C("export", path=os.path.join(tdir, name + ext), bodies=[name]) for ext in (".stl", ".step")]
    cmds.append(C("solid.box", length=1.0, width=1.0, height=1.0, corner=[0, 0, 0], operation="cut", targets=["THIS_BODY_DOES_NOT_EXIST"],
                  name="deliberate_failure_to_roll_the_side_deck_inserts_back"))
    g.write("sidedeck_export", cmds)
    json.dump(dict(geometry_rev=meta["geometry_rev"], dir=tdir, inserts=list(INSERTS), envelope=(round(bay.OX1 - bay.OX0, 3), round(bay.OY1 - bay.OY0, 3), DEPTH)),
              open(os.path.join(HERE, "scripts", "sidedeck_manifest.json"), "w"), indent=1)
    print("scripts/sidedeck_export.json:", len(cmds), "steps | export folder", tdir, "| inserts", ", ".join(INSERTS))


def collect():
    m = json.load(open(os.path.join(HERE, "scripts", "sidedeck_manifest.json"), encoding="utf-8"))
    dst = os.path.join(man.OUT, "print_options")
    os.makedirs(dst, exist_ok=True)
    for name in m["inserts"]:
        tris = man.read_stl(os.path.join(m["dir"], name + ".stl"))
        tris = [[v if i % 3 == 0 else -v for i, v in enumerate(t)] for t in tris]      # half a turn about X: the back goes onto the plate
        lo = [min(t[i] for t in tris for i in range(a, 9, 3)) for a in range(3)]
        hi = [max(t[i] for t in tris for i in range(a, 9, 3)) for a in range(3)]
        man.write_stl(os.path.join(dst, name + ".stl"), [[v - lo[i % 3] for i, v in enumerate(t)] for t in tris], f"MW02 {name} rev {m['geometry_rev']}")
        step = os.path.join(m["dir"], name + ".step")
        if os.path.exists(step):
            open(os.path.join(man.OUT, "step", name + ".step"), "wb").write(open(step, "rb").read())
        print(f"{name}: {len(tris)} triangles, {hi[0] - lo[0]:.1f} x {hi[1] - lo[1]:.1f} x {hi[2] - lo[2]:.1f} mm | manufacturing/print_options/{name}.stl")


if __name__ == "__main__":
    {"jobs": jobs, "collect": collect}[sys.argv[1]]()
