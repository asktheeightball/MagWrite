#!/usr/bin/env python3
"""Manufacturing files for the Bambu Lab X1C: what each printed part is, how it lies on the plate, and the exports.

  python manufacture.py jobs      writes scripts/export_*.json (batches for the SolidCraft MCP server) and lists them
  python manufacture.py collect   copies the kernel's exports into manufacturing/
  python manufacture.py orient    turns the exported assembly-frame STLs into print-frame STLs, checks the plate, writes
                                  manufacturing/plate_fit.json
  python manufacture.py table     prints the part table (PRINTING.md is written from it by docs.py)

Exports are made by the kernel from the built assembly, never redrawn. The base is one multi-colour body in CAD and is
too wide for the plate, so its two halves are cut at the seam inside a batch that ends in a deliberately failing step:
the server rolls the cut back, the exported files stay.
"""
import json
import math
import os
import re
import struct
import sys

import generate as g

HERE = os.path.dirname(os.path.abspath(__file__))
TEMP = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Temp", "solidcraft-mcp-76124-264be544")
OUT = os.path.join(HERE, "manufacturing")
PLATE = (256.0, 256.0, 250.0)          # Bambu Lab X1C, usable (docs/research/HARDWARE_LOOKUP.md section 9)
EXCLUDE = (18.0, 28.0)                 # front-left corner the slicer keeps clear
BRIM = 5.0

IVORY, GRAPHITE, ORANGE, AMBER, BLACK = "ivory", "graphite", "orange", "translucent amber", "black"
S_NONE, S_PLATE = "none", "from the plate only"
# id: (bodies, model direction that points up on the plate, yaw on the plate, colour, supports, quantity note)
PARTS = {
    "base_l": (["base", "base_plinth", "base_stripe"], "+Z", 0, "graphite 0-6, orange 6-8, ivory above", S_PLATE, "left half, cut at X = %g" % g.XS),
    "base_r": (["base", "base_plinth", "base_stripe"], "+Z", 0, "graphite 0-6, orange 6-8, ivory above", S_PLATE, "right half"),
    "base_rail": (["base_rail"], "+Z", 0, GRAPHITE, S_NONE, "cable guide and pawl pockets face up"),
    "base_keel": (["base_keel"], "+Z", 0, GRAPHITE, S_NONE, ""),
    "deck_pi": (["deck_pi"], "-Z", 0, GRAPHITE, S_NONE, "top face on the plate; posts and bosses stand up"),
    "deck_bank": (["deck_bank"], "+Z", 0, GRAPHITE, S_NONE, ""),
    "name_plate": (["name_plate"], "-Z", 0, IVORY, S_NONE, "top face on the plate; the hood is open upward"),
    "io_rear": (["io_rear"], "+Y", 0, GRAPHITE, S_NONE, ""),
    "io_side": (["io_side"], "+X", 0, GRAPHITE, S_NONE, ""),
    "track_rear": (["track_rear"], "+Y", 0, GRAPHITE, S_NONE, "inner face on the plate"),
    "track_side": (["track_side"], "-X", 0, GRAPHITE, S_NONE, "inner face on the plate"),
    "shutter_rear": (["shutter_rear"], "+Y", 0, GRAPHITE, S_NONE, "grip up"),
    "shutter_side": (["shutter_side"], "-X", 0, GRAPHITE, S_NONE, "grip up"),
    "bank_carrier": (["bank_carrier"], "+Z", 0, IVORY, S_NONE, ""),
    "bank_pull": (["bank_pull"], "+Z", 0, ORANGE, S_NONE, ""),
    "sd_hatch": (["sd_hatch"], "+Z", 0, GRAPHITE, S_PLATE, "2 mm of support under the plate; the ear is on the bed"),
    "usb_dock": (["usb_dock"], "+Z", 0, GRAPHITE, S_NONE, ""),
    "rear_bar": (["rear_bar"], "+Z", 45, GRAPHITE, S_NONE, "284 mm long: diagonal on the plate"),
    "accent_bar": (["accent_bar"], "+Y", 0, ORANGE, S_NONE, "on its side: 30 x 2.5 on the plate, 1 mm tall"),
    "rail_l": (["rail_l"], "-Z", 0, GRAPHITE, S_NONE, "flange on the plate, layers run along the rail"),
    "rail_r": (["rail_r"], "-Z", 0, GRAPHITE, S_NONE, "flange on the plate"),
    "rail_gib_lo": (["rail_gib_lo"], "+Z", 0, GRAPHITE, S_NONE, ""),
    "rail_gib_li": (["rail_gib_li"], "+Z", 0, GRAPHITE, S_NONE, "detent finger flexes in the plane of the layers"),
    "rail_gib_ro": (["rail_gib_ro"], "+Z", 0, GRAPHITE, S_NONE, ""),
    "rail_gib_ri": (["rail_gib_ri"], "+Z", 0, GRAPHITE, S_NONE, ""),
    "foot_l": (["foot_l"], "+Z", 0, BLACK, S_NONE, "TPU if available, otherwise PETG"),
    "foot_r": (["foot_r"], "+Z", 0, BLACK, S_NONE, "TPU if available, otherwise PETG"),
    "kb_latch_l": (["kb_latch_l"], "-Z", 0, ORANGE, S_NONE, "hub top and arm on the plate"),
    "kb_latch_r": (["kb_latch_r"], "-Z", 0, ORANGE, S_NONE, ""),
    "kb_block_l": (["kb_block_l"], "-Z", 0, GRAPHITE, S_NONE, "top face on the plate (hub and arm are flush there); nut pocket opens upward"),
    "kb_block_r": (["kb_block_r"], "-Z", 0, GRAPHITE, S_NONE, "top face on the plate"),
    "hinge_pawl_l": (["hinge_pawl_l"], "+Z", 0, GRAPHITE, S_NONE, "wear part: print two spares"),
    "hinge_pawl_r": (["hinge_pawl_r"], "+Z", 0, GRAPHITE, S_NONE, "wear part: print two spares"),
    "ffc_cover": (["ffc_cover"], "+Z", 0, GRAPHITE, S_PLATE, "support under the curved nose; smooth that face afterwards"),
    "lid_display": (["lid_display"], "-Z", 0, IVORY, S_PLATE, "outer back on the plate"),
    "lid_audio": (["lid_audio"], "-Z", 0, IVORY, S_PLATE, "outer back on the plate"),
    "lid_spine": (["lid_spine"], "+Y", 0, IVORY, S_PLATE, "mating face on the plate"),
    "hinge_barrel_l": (["hinge_barrel_l"], "+X", 0, GRAPHITE, S_NONE, "axis vertical: the detent ring prints in the plane of the layers"),
    "hinge_barrel_r": (["hinge_barrel_r"], "-X", 0, GRAPHITE, S_NONE, "axis vertical"),
    "hinge_ear_l": (["hinge_ear_l"], "+X", 0, GRAPHITE, S_NONE, "flat on its side: the layers wrap the pivot bore"),
    "hinge_ear_r": (["hinge_ear_r"], "+X", 0, GRAPHITE, S_NONE, ""),
    "ffc_clamp": (["ffc_clamp"], "-Z", 0, GRAPHITE, S_NONE, "wedge: flat top on the plate"),
    "lcd_bezel": (["lcd_bezel"], "+Z", 0, GRAPHITE, S_NONE, "visible face on the plate"),
    "strip_plate": (["strip_plate"], "+Z", 0, GRAPHITE, S_NONE, "visible face on the plate"),
    "lcd_bar_l": (["lcd_bar_l"], "+Z", 0, GRAPHITE, S_NONE, ""),
    "lcd_bar_r": (["lcd_bar_r"], "+Z", 0, GRAPHITE, S_NONE, ""),
    "knob": (["knob"], "+Z", 0, GRAPHITE, S_NONE, "visible face on the plate"),
    "dial_carrier": (["dial_carrier"], "+Z", 0, GRAPHITE, S_NONE, ""),
    "button1": (["button1"], "-Z", 0, GRAPHITE, S_NONE, "flange on the plate"),
    "button2": (["button2"], "-Z", 0, GRAPHITE, S_NONE, ""),
    "button3": (["button3"], "-Z", 0, GRAPHITE, S_NONE, ""),
    "button4": (["button4"], "-Z", 0, ORANGE, S_NONE, ""),
    "front_latch": (["front_latch"], "+Y", 0, GRAPHITE, S_NONE, ""),
    "audio_door": (["audio_door"], "+Z", 0, GRAPHITE, S_NONE, "outer face on the plate; the four corner straps bridge"),
    "door_window": (["door_window"], "+Z", 0, AMBER, S_NONE, "100 % infill, outer face on a smooth plate"),
    "door_bezel": (["door_bezel"], "+Z", 0, GRAPHITE, S_NONE, ""),
    "door_latch": (["door_latch"], "-Z", 0, ORANGE, S_PLATE, "arms on the plate; a little support under the nose"),
    "insert_r4": (["insert_r4"], "-Z", 0, GRAPHITE, S_NONE, "back straps on the plate"),
    "insert_echo": (["insert_echo"], "-Z", 0, GRAPHITE, S_PLATE, "open back on the plate; supports stand inside the hollow under the 2 mm front skin and come out through the back"),
}
# Printed parts that are not in the assembly: id: (model direction up, yaw, colour, supports, note)
OPTIONAL = {
    "optional_ctrl_blank": ("-Z", 0, GRAPHITE, S_NONE, "only when the control electronics are NOT fitted: goes on the two board posts and backs the four keys"),
    "optional_dial_pin": ("-Z", 0, GRAPHITE, S_NONE, "only when the encoder is NOT fitted: sits behind the dial carrier; the dial pushes on and turns"),
}
SPLIT = {"base_l": ("x_max", g.XS), "base_r": ("x_min", g.XS)}
UP = {"+Z": ((1, 0, 0), (0, 1, 0), (0, 0, 1)), "-Z": ((1, 0, 0), (0, -1, 0), (0, 0, -1)),
      "+Y": ((1, 0, 0), (0, 0, -1), (0, 1, 0)), "-Y": ((1, 0, 0), (0, 0, 1), (0, -1, 0)),
      "+X": ((0, 0, -1), (0, 1, 0), (1, 0, 0)), "-X": ((0, 0, 1), (0, 1, 0), (-1, 0, 0))}


def actual():
    return json.load(open(os.path.join(HERE, "evidence", "bodies.json"), encoding="utf-8"))["bodies"]


def expand(names, bodies):
    out = []
    for n in names:
        out += [a for a in bodies if a == n or re.fullmatch(re.escape(n) + r" \(\d+\)'*", a)]
    return out


def check_table(bodies):
    """Every printed body is in exactly one print part (the base is in two, as halves)."""
    meta = json.load(open(os.path.join(HERE, "scripts", "meta.json"), encoding="utf-8"))
    printed = {b for b, c in meta["category"].items() if c == "printed"}
    used = {}
    for pid, (names, *_rest) in PARTS.items():
        for n in names:
            used.setdefault(n, []).append(pid)
    missing = sorted(printed - set(used))
    extra = sorted(set(used) - printed)
    assert not missing and not extra, f"printed bodies with no print part: {missing}; print parts with no body: {extra}"
    return meta


def jobs():
    bodies = actual()
    meta = check_table(bodies)
    rev = meta["geometry_rev"]
    tdir = os.path.join(TEMP, "export_" + rev)
    plain, written = [], []
    import csv
    box = {}
    for r in csv.DictReader(open(os.path.join(HERE, "PARTS.csv"), encoding="utf-8")):
        assert r["geometry_rev"] == rev, "PARTS.csv is from another revision: run parts.py first"
        box[r["body"]] = (float(r["min_x"]), float(r["max_x"]))
    for pid, (names, *_r) in PARTS.items():
        bs = expand(names, bodies)
        if pid in SPLIT:
            side, x = SPLIT[pid]
            x0, x1 = (x, 1000.0) if side == "x_max" else (-1000.0, x)       # what to cut away
            # a piece that lies wholly in the other half would be removed by the cut and cannot be exported: leave it out
            bs = [b for b in bs if (box[b][0] < x - 0.01 if side == "x_max" else box[b][1] > x + 0.01)]
            cmds = [g.C("solid.box", length=x1 - x0, width=2000.0, height=2000.0, corner=[x0, -1000.0, -1000.0], operation="cut",
                        targets=bs, name=f"export_cut_{pid}")]
            cmds.append(g.C("export", path=os.path.join(tdir, pid + ".stl"), bodies=bs))
            cmds.append(g.C("export", path=os.path.join(tdir, pid + ".step"), bodies=bs))
            cmds.append(g.C("export", path=os.path.join(tdir, pid + ".3mf"), bodies=bs))
            for b in bs:                                                    # colour layers one by one, for a multi-colour project
                tag = re.sub(r"[^a-z0-9]+", "_", b.lower()).strip("_")
                cmds.append(g.C("export", path=os.path.join(tdir, f"{pid}__{tag}.stl"), bodies=[b]))
            cmds.append(g.C("solid.box", length=1.0, width=1.0, height=1.0, corner=[0, 0, 0], operation="cut",
                            targets=["THIS_BODY_DOES_NOT_EXIST"], name="deliberate_failure_to_roll_the_cut_back"))
            g.write("export_" + pid, cmds)
            written.append("export_" + pid)
        else:
            plain.append(g.C("export", path=os.path.join(tdir, pid + ".stl"), bodies=bs))
            plain.append(g.C("export", path=os.path.join(tdir, pid + ".step"), bodies=bs))
    printed_all = [b for b in bodies if meta["category"].get(re.sub(r" \(\d+\)'*$", "", b)) == "printed"]
    off = set(expand(["insert_echo"], bodies))
    plain.append(g.C("export", path=os.path.join(tdir, "MW02_assembly.step"), bodies=[b for b in bodies if "ffc_flex" not in b or b.endswith("_000")]))
    plain.append(g.C("export", path=os.path.join(tdir, "MW02_printed_parts.3mf"), bodies=[b for b in printed_all if b not in off]))
    plain.append(g.C("export", path=os.path.join(tdir, "MW02_assembly.glb"), bodies=[b for b in bodies if "ffc_flex" not in b or b.endswith("_000")]))
    g.write("export_parts", plain)
    written.insert(0, "export_parts")
    import eng_ctrl
    opt = []
    for oid, cmds in eng_ctrl.optional_parts().items():
        assert oid in OPTIONAL
        opt += cmds + [g.C("export", path=os.path.join(tdir, oid + ".stl"), bodies=[oid]), g.C("export", path=os.path.join(tdir, oid + ".step"), bodies=[oid])]
    opt.append(g.C("solid.box", length=1.0, width=1.0, height=1.0, corner=[0, 0, 0], operation="cut",
                   targets=["THIS_BODY_DOES_NOT_EXIST"], name="deliberate_failure_to_roll_the_optional_parts_back"))
    g.write("export_optional", opt)
    written.append("export_optional")
    json.dump(dict(geometry_rev=rev, dir=tdir, scripts=written), open(os.path.join(HERE, "scripts", "export_manifest.json"), "w"), indent=1)
    print("geometry_rev", rev, "| export folder", tdir)
    for w in written:
        print("  scripts/%s.json" % w)


# ---------------------------------------------------------------- STL in, STL out
def read_stl(path):
    data = open(path, "rb").read()
    n = struct.unpack_from("<I", data, 80)[0]
    assert len(data) == 84 + 50 * n, f"{path}: not a binary STL"
    tris = [struct.unpack_from("<12f", data, 84 + 50 * i)[3:] for i in range(n)]
    return tris


def write_stl(path, tris, name):
    with open(path, "wb") as f:
        f.write(name.encode()[:79].ljust(80, b"\0"))
        f.write(struct.pack("<I", len(tris)))
        for t in tris:
            a, b, c = t[0:3], t[3:6], t[6:9]
            u = [b[i] - a[i] for i in range(3)]
            v = [c[i] - a[i] for i in range(3)]
            n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
            m = math.sqrt(sum(x * x for x in n)) or 1.0
            f.write(struct.pack("<12fH", n[0] / m, n[1] / m, n[2] / m, *t, 0))


def collect():
    """Copy what the kernel exported (in the CAD server's own folder) into manufacturing/."""
    import shutil
    man = json.load(open(os.path.join(HERE, "scripts", "export_manifest.json"), encoding="utf-8"))
    src = man["dir"]
    n = 0
    for f in sorted(os.listdir(src)):
        p = os.path.join(src, f)
        stem, ext = os.path.splitext(f)
        if ext == ".stl" and "__" in stem:
            dst = os.path.join(OUT, "base_colour_layers")        # colour layers stay in the assembly frame, so they register with each other
        elif ext == ".stl":
            dst = os.path.join(OUT, "stl_assembly_frame")
        elif ext == ".step":
            dst = os.path.join(OUT, "step")
        else:
            dst = OUT
        os.makedirs(dst, exist_ok=True)
        shutil.copyfile(p, os.path.join(dst, f))
        n += 1
    missing = [pid for pid in PARTS if not os.path.exists(os.path.join(OUT, "stl_assembly_frame", pid + ".stl"))]
    print(f"{n} files collected from {src}; parts with no STL: {missing or 'none'}")


def turn(tris, up, yaw=0):
    """Triangles turned so the model direction `up` points up, then by yaw on the plate, then dropped onto the origin."""
    m = UP[up]
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    out, lo, hi = [], [1e9] * 3, [-1e9] * 3
    for t in tris:
        q = []
        for k in range(3):
            v = t[3 * k:3 * k + 3]
            x, y, z = (sum(m[r][c] * v[c] for c in range(3)) for r in range(3))
            x, y = x * cy - y * sy, x * sy + y * cy
            q += [x, y, z]
            for i, w in enumerate((x, y, z)):
                lo[i], hi[i] = min(lo[i], w), max(hi[i], w)
        out.append(q)
    return [[t[i] - lo[i % 3] for i in range(9)] for t in out], [round(hi[i] - lo[i], 2) for i in range(3)]


def plate_check(size):
    with_brim = [size[0] + 2 * BRIM, size[1] + 2 * BRIM]
    ok = with_brim[0] <= PLATE[0] and with_brim[1] <= PLATE[1] and size[2] <= PLATE[2]
    corner = with_brim[0] > PLATE[0] - EXCLUDE[0] and with_brim[1] > PLATE[1] - EXCLUDE[1]     # must it reach into the excluded corner?
    return dict(size=size, footprint_with_brim=[round(v, 1) for v in with_brim], fits=bool(ok and not corner), needs_excluded_corner=bool(corner))


def orient():
    man = json.load(open(os.path.join(HERE, "scripts", "export_manifest.json"), encoding="utf-8"))
    src = os.path.join(OUT, "stl_assembly_frame")
    dst = os.path.join(OUT, "print")
    os.makedirs(dst, exist_ok=True)
    fit = {}
    for pid, (names, up, yaw, colour, sup, note) in PARTS.items():
        p = os.path.join(src, pid + ".stl")
        assert os.path.exists(p), f"missing export {p}"
        out, size = turn(read_stl(p), up, yaw)
        write_stl(os.path.join(dst, pid + ".stl"), out, f"MW02 {pid} rev {man['geometry_rev']}")
        fit[pid] = dict(plate_check(size), triangles=len(out), up=up, yaw=yaw)
    for oid, (up, yaw, colour, sup, note) in OPTIONAL.items():
        p = os.path.join(src, oid + ".stl")
        if not os.path.exists(p):
            print("optional part not exported:", oid)
            continue
        out, size = turn(read_stl(p), up, yaw)
        write_stl(os.path.join(dst, oid + ".stl"), out, f"MW02 {oid} rev {man['geometry_rev']}")
        fit[oid] = dict(plate_check(size), triangles=len(out), up=up, yaw=yaw, optional=True)
    json.dump(dict(geometry_rev=man["geometry_rev"], plate=PLATE, excluded_corner=EXCLUDE, brim=BRIM, parts=fit),
              open(os.path.join(OUT, "plate_fit.json"), "w"), indent=1)
    bad = [k for k, v in fit.items() if not v["fits"]]
    print(f"{len(fit)} parts oriented; do not fit: {bad or 'none'}")
    for k, v in sorted(fit.items(), key=lambda kv: -max(kv[1]["size"][:2]))[:8]:
        print(f"  {k:16s} {v['size']}  up {v['up']} yaw {v['yaw']}")


def table():
    for pid, (names, up, yaw, colour, sup, note) in PARTS.items():
        print(f"{pid:16s} {up} {yaw:3d}  {colour:42s} {sup:20s} {note}")


if __name__ == "__main__":
    {"jobs": jobs, "collect": collect, "orient": orient, "table": table}[sys.argv[1]]()
