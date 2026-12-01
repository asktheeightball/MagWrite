#!/usr/bin/env python3
"""Final-revision renders: one state script pair and one camera per picture, all from the built assembly.

  python renders.py     writes scripts/render_<id>_do.json, scripts/render_<id>_undo.json and scripts/render_manifest.json

For each picture the MCP client runs the _do script (visibility and moves), takes a screenshot with the manifest's
camera, then runs the _undo script. Needs evidence/bodies.json, like states.py, and uses its body sets and moves.
Camera: target [x, y, z], yaw (0 = from the front, pi = from the rear, negative = toward the right), pitch (0 level,
pi/2 straight down), distance, fov (0 = orthographic). All angles in radians, the field of view too.
"""
import json
import math
import os

import eng_door as door
import eng_io as io
import eng_dock as dock
import generate as g
import states as st
from registry import V

HERE = g.HERE
C, A, W, D = g.C, V["open_angle"], g.W, g.D
MID = [W / 2, D / 2, 40.0]
OPEN_MID = [W / 2, 150.0, 85.0]
PI = math.pi


FOV = round(math.radians(28.0), 6)      # the server takes every camera angle in radians, the field of view included


def cam(target, yaw, pitch, distance, fov=FOV):
    return dict(target=[round(v, 1) for v in target], yaw=round(yaw, 4), pitch=round(pitch, 4), distance=distance, fov=fov)


def lid_set():
    return st.LID


def exploded(s):
    """Parts moved apart along Z (and the cartridge and bar along their own travel), lid lifted and opened."""
    up = lambda names, dz, tag: s.move(st.expand(names), translate=[0, 0, dz], tag=tag)
    s.move(st.BAR, translate=[0, 70, -30], tag="bar")
    s.move(st.expand(["rail_gib_lo", "rail_gib_li", "rail_gib_ro", "rail_gib_ri", "base_keel", "foot_l", "foot_r", "kb_block_l", "kb_block_r", "sd_hatch",
                      "HW_nut_kblatch_l", "HW_nut_kblatch_r"] + [b for b in st.ALL if b.startswith(("HW_scr_gib", "HW_nut_gib", "HW_scr_foot", "HW_nut_keel", "HW_scr_sdhatch"))]),
           translate=[0, 0, -30], tag="under")
    s.move(st.CART, translate=[110, 0, 0], tag="cart")
    s.move(st.KB, translate=[0, -40, 70], tag="kb")
    up(["PROXY_pi2b", "PROXY_microsd", "io_rear", "io_side", "usb_dock", "PROXY_usb_a_fixed", "PROXY_ra_microusb", "PROXY_nano_receiver"], 25, "pi")
    up(["deck_pi", "deck_bank", "PROXY_aux_breakout_base"], 55, "deck")
    up(["base_rail", "hinge_pawl_l", "hinge_pawl_r", "ffc_cover", "PROXY_ffc_base"] + [b for b in st.ALL if b.startswith(("HW_scr_rail", "HW_scr_pawl", "HW_scr_ffccover"))], 75, "rail")
    up(["name_plate"] + [b for b in st.ALL if b.startswith("HW_scr_plate")], 95, "plate")
    s.move(st.expand(["track_rear", "shutter_rear"]) + [b for b in st.ALL if b.startswith("HW_scr_trk_r")], translate=[0, 35, 0], tag="trr")
    s.move(st.expand(["track_side", "shutter_side"]) + [b for b in st.ALL if b.startswith("HW_scr_trk_s")], translate=[-35, 0, 0], tag="trs")
    s.move(st.LID, translate=[0, 30, 120], tag="lidup")
    s.move(st.LID, axis=[-1, 0, 0], angle=A, origin=[0, g.AY + 30, g.AZ + 120], tag="lidopen")


def views():
    v = []

    def add(name, title, camera, **state):
        v.append(dict(name=name, title=title, camera=camera, state=state))
    o = dict(lid=A, bar=True)
    add("01_front_three_quarter", "Open, front three-quarter", cam([W / 2, 140.0, 72.0], -0.62, 0.42, 800), **o)
    add("02_rear_three_quarter", "Open, rear three-quarter, bar out", cam(OPEN_MID, PI + 0.62, 0.38, 760), **o)
    add("03_front_ortho", "Open, true front", cam([W / 2, 0, 108], 0.0, 0.0, 345, 0.0), **o)
    add("04_side_ortho", "Open, true side (from the right)", cam([W, 133, 108], -PI / 2, 0.0, 345, 0.0), **o)
    add("05_top", "Open, top view", cam([W / 2, 133, 0], 0.0, PI / 2 - 0.001, 400, 0.0), **o)
    add("06_closed", "Closed clamshell", cam(MID, -0.62, 0.42, 620))
    add("07_closed_side_ortho", "Closed, side profile (from the right)", cam([W, D / 2, 32], -PI / 2, 0.0, 180, 0.0))
    add("08_door_open_r4", "Audio door open, HiBy R4", cam([230, 120, 110], -0.35, 0.3, 430), lid=A, bar=True, door=door.OPEN)
    add("09_door_open_echo", "Audio door open, Snowsky Echo Mini", cam([230, 120, 110], -0.35, 0.3, 430), lid=A, bar=True, door=door.OPEN, player="echo")
    add("10_bay_empty", "Audio compartment empty, door open", cam([230, 120, 110], -0.35, 0.3, 430), lid=A, bar=True, door=door.OPEN, player="none")
    add("11_keyboard_removed", "Keyboard out (latches open, bar out)", cam(OPEN_MID, -0.45, 0.6, 720), lid=A, bar=True, latch=dock.OPEN_DEG, kb=(0, -90, 70))
    add("12_cartridge_removed", "Power-bank cartridge drawn", cam([W, 140, 30], -1.05, 0.35, 620), lid=A, bar=True, cart=190.0)
    add("13_shutters_closed", "Both shutters shut (rear-left corner)", cam([40, D, 20], PI - 0.75, 0.25, 420))
    add("14_shutters_open", "Both shutters open", cam([40, D, 20], PI - 0.75, 0.25, 420), shutters=True)
    add("15_cables_connected", "Native cables connected", cam([40, D, 20], PI - 0.75, 0.3, 520), shutters=True, plugs=True, lid=A, bar=True)
    add("16_bar_stowed", "Stabilizer stowed (rear, low)", cam([W / 2, D, 0], PI + 0.5, 0.12, 620), lid=A)
    add("17_bar_deployed", "Stabilizer deployed", cam([W / 2, D + 30, 0], PI + 0.5, 0.12, 660), lid=A, bar=True)
    add("18_internal_layout", "Internal layout: lid, decks, name plate and keyboard hidden", cam([W / 2, D / 2, 0], 0.0, PI / 2 - 0.001, 280, 0.0),
        hide=["deck_pi", "deck_bank", "name_plate", "PROXY_th40", "base_rail"] + ["LID"])
    add("19_hinge_detail", "Main hinge, left end: tower, ear, barrel, pawl (lid at 100)", cam([45, g.AY, g.AZ], PI - 0.9, 0.25, 210), lid=100.0, bar=True,
        hide=["lid_display", "lcd_bezel", "PROXY_lcd"])
    add("20_cable_detail", "Display cable through the hinge (lid at 60, shells cut away)", cam([110, g.AY - 10, g.AZ - 4], -PI / 2 + 0.25, 0.12, 190), lid=60.0, bar=True,
        hide=["name_plate", "lid_audio", "hinge_barrel_r", "audio_door", "door_window", "door_bezel", "door_latch", "insert_r4", "PROXY_hiby_r4", "deck_bank",
              "bank_carrier", "PROXY_power_bank", "strip_plate", "lcd_bezel"], section=dict(origin=[118.5, 0, 0], normal=[1, 0, 0]))
    add("21_fasteners", "Every screw and nut, printed parts hidden", cam(MID, -0.62, 0.5, 620), only_hardware=True)
    add("22_exploded", "Exploded assembly", cam([W / 2, 150, 110], -0.6, 0.35, 1150), explode=True)
    add("23_print_segmentation", "Print segmentation: printed parts only, apart", cam([W / 2, 150, 110], PI + 0.6, 0.35, 1150), explode=True, only_printed=True)
    add("25a_section_centre", "Section at X = 77 (through the LCD and the Pi)", cam([77, D / 2, 32], -PI / 2, 0.0, 180, 0.0), section=dict(origin=[77, 0, 0], normal=[1, 0, 0]))
    add("25b_section_bay", "Section at X = 240 (through the audio bay and the cartridge)", cam([240, D / 2, 32], -PI / 2, 0.0, 180, 0.0),
        section=dict(origin=[240, 0, 0], normal=[1, 0, 0]))
    add("25c_section_hinge_open", "Section at X = 109 with the lid on its stop (cable guide)", cam([109, 133, 108], -PI / 2, 0.0, 360, 0.0), lid=A, bar=True,
        section=dict(origin=[109.1, 0, 0], normal=[1, 0, 0]))
    return v


def write():
    out = []
    for v in views():
        s = st.Script("render_" + v["name"])
        e = v["state"]
        hide = [h for h in e.get("hide", []) if h != "LID"]
        s.show(player=e.get("player", "r4"), lid_angle=e.get("lid", 0.0), plugs=e.get("plugs", False), hide=hide)
        extra_hidden = set()
        if "LID" in e.get("hide", []):
            extra_hidden |= set(st.LID)
        if e.get("only_hardware"):
            extra_hidden |= {b for b in st.ALL if not b.startswith("HW_")}
        if e.get("only_printed"):
            extra_hidden |= {b for b in st.ALL if b.startswith(("HW_", "PROXY_"))}
        if extra_hidden:
            s.do.append(C("browser.visibility", visible=False, items=sorted(extra_hidden)))
        if e.get("explode"):
            exploded(s)
        else:
            if e.get("bar"):
                s.move(st.BAR, translate=[0, V["rail_travel"], 0], tag="bar")
            if e.get("shutters"):
                s.move(st.expand(["shutter_rear"]), translate=[io.TR_REAR, 0, 0], tag="shr")
                s.move(st.expand(["shutter_side"]), translate=[0, -io.TR_SIDE, 0], tag="shs")
            if e.get("cart"):
                s.move(st.CART, translate=[e["cart"], 0, 0], tag="cart")
            if e.get("latch"):
                s.latches(e["latch"])
            if e.get("kb"):
                s.move(st.KB, translate=list(e["kb"]), tag="kb")
            if e.get("door"):
                s.door(e["door"])
            if e.get("lid"):
                s.lid(e["lid"])
        g.write(f"render_{v['name']}_do", s.do)
        undo = s.undo + [C("browser.visibility", visible=True, items=st.ALL),
                         C("browser.visibility", visible=False, items=sorted(set(st.ECHO) | set(st.PLUGS) | {b for a, b in st.FLEX.items() if a != 0}))]
        g.write(f"render_{v['name']}_undo", undo)
        out.append(dict(name=v["name"], title=v["title"], camera=v["camera"], section=e.get("section"), file=v["name"] + ".png"))
    meta = json.load(open(os.path.join(HERE, "scripts", "meta.json"), encoding="utf-8"))
    json.dump(dict(geometry_rev=meta["geometry_rev"], views=out), open(os.path.join(HERE, "scripts", "render_manifest.json"), "w"), indent=1)
    print(len(out), "views")


def readme():
    """renders/final/README.md: what each current picture shows, and which are missing."""
    man = json.load(open(os.path.join(HERE, "scripts", "render_manifest.json"), encoding="utf-8"))
    final = os.path.join(HERE, "renders", "final")
    lines = ["# Current renders and drawing", "",
             f"Geometry revision `{man['geometry_rev']}`. Screenshots of the kernel's model through the SolidCraft MCP server; states and cameras",
             "come from `renders.py` (`scripts/render_manifest.json`). Colours are the model's body colours, not a material render.",
             "Stand-ins for bought parts are plain boxes at true size. Screws and nuts are drawn as plain cylinders and blocks.", "",
             "| File | Shows | Section |", "|---|---|---|"]
    missing = []
    for v in man["views"]:
        ok = os.path.exists(os.path.join(final, v["file"]))
        if not ok:
            missing.append(v["file"])
        sec = "-" if not v["section"] else "cut at X = %g" % v["section"]["origin"][0]
        lines.append(f"| `{v['file']}`{'' if ok else ' (NOT TAKEN)'} | {v['title']} | {sec} |")
    d = "24_dimensioned_drawing.svg"
    lines.append(f"| `{d}`{'' if os.path.exists(os.path.join(final, d)) else ' (NOT MADE)'} | Dimensioned drawing: four views, envelope and key dimensions, from the registry and the kernel's boxes (`drawings.py`) | - |")
    open(os.path.join(final, "README.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print(len(man["views"]) - len(missing), "of", len(man["views"]), "pictures present;", "missing:", missing or "none")


def crop(margin=70):
    """Orthographic pictures come back with the model small in the frame: crop each to the model plus a margin.
    Nothing is redrawn: pixels are only cut away. Background = the colour at the left edge of each row."""
    from PIL import Image, ImageChops
    man = json.load(open(os.path.join(HERE, "scripts", "render_manifest.json"), encoding="utf-8"))
    for v in man["views"]:
        if v["camera"]["fov"] != 0.0:
            continue
        p = os.path.join(HERE, "renders", "final", v["file"])
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGB")
        if im.size != (1600, 1000):
            print(f"{v['file']}: already cropped ({im.size[0]} x {im.size[1]})")
            continue
        bg = im.crop((0, 0, 1, im.size[1])).resize(im.size)                 # each row filled with its own edge colour
        box = ImageChops.difference(im, bg).convert("L").point(lambda a: 255 if a > 12 else 0).getbbox()
        if not box:
            continue
        box = (max(0, box[0] - margin), max(0, box[1] - margin), min(im.size[0], box[2] + margin), min(im.size[1], box[3] + margin))
        im.crop(box).save(p)
        print(f"{v['file']}: cropped to {box[2] - box[0]} x {box[3] - box[1]}")


if __name__ == "__main__":
    import sys
    {"readme": readme, "crop": crop}.get(sys.argv[1] if len(sys.argv) > 1 else "", write)()
