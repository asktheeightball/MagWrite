#!/usr/bin/env python3
"""Physical test pieces T1 to T3: slices of the REAL parts, cut from the built assembly by the kernel.

  python coupons.py     writes scripts/coupon_<x>.json for the SolidCraft MCP server, and scripts/coupon_manifest.json

A coupon is a set of (body, keep-box) pairs: everything of that body outside the box is cut away, the pieces are
exported (STL, STEP, one 3MF per coupon), and a deliberately failing last step makes the server roll the cuts back.
Because the pieces are cut from the production geometry, a coupon predicts the production part; nothing is redrawn.
The only added geometry is the pivot jig of coupon B, the lever of coupon A and the thinner shutters of coupon D,
which are built here from boxes and from generate.py's own shutter.
"""
import json
import os
import re

import eng_cable as cab
import eng_hinge as hinge
import generate as g
import manufacture as man
from registry import V

HERE = os.path.dirname(os.path.abspath(__file__))
C, E, AY, AZ, W = g.C, g.E, g.AY, g.AZ, g.W
BIG = 1000.0


_BOX = {}


def _bbox(body):
    """A built body's bounding box from PARTS.csv (the kernel's measure of this revision)."""
    if not _BOX:
        import csv
        meta = json.load(open(os.path.join(HERE, "scripts", "meta.json"), encoding="utf-8"))
        for r in csv.DictReader(open(os.path.join(HERE, "PARTS.csv"), encoding="utf-8")):
            assert r["geometry_rev"] == meta["geometry_rev"], "PARTS.csv is from another revision: run parts.py first"
            _BOX[r["body"]] = tuple(float(r[k]) for k in ("min_x", "max_x", "min_y", "max_y", "min_z", "max_z"))
    return _BOX.get(body)


def keep(names, box, bodies):
    """Commands that cut away everything of `names` outside box = (x0, x1, y0, y1, z0, z1).
    A body whose own box lies wholly outside is left out: a trim would remove it entirely, and the kernel then refuses the
    next cut that still names it (a split piece such as 'base_stripe (1)', or a colour layer at another height)."""
    x0, x1, y0, y1, z0, z1 = box

    def inside(b):
        bb = _bbox(b)
        return bb is None or (bb[0] < x1 - 0.01 and bb[1] > x0 + 0.01 and bb[2] < y1 - 0.01 and bb[3] > y0 + 0.01 and bb[4] < z1 - 0.01 and bb[5] > z0 + 0.01)
    t = [b for b in man.expand(names, bodies) if inside(b)]
    slabs = [(-BIG, x0, -BIG, BIG, -BIG, BIG), (x1, BIG, -BIG, BIG, -BIG, BIG), (-BIG, BIG, -BIG, y0, -BIG, BIG),
             (-BIG, BIG, y1, BIG, -BIG, BIG), (-BIG, BIG, -BIG, BIG, -BIG, z0), (-BIG, BIG, -BIG, BIG, z1, BIG)]
    tag = re.sub(r"[^a-z0-9]+", "_", names[0].lower())
    return t, [C("solid.box", length=b - a, width=d - c, height=f - e, corner=[a, c, e], operation="cut", targets=t, name=f"cp_{tag}_trim{i}")
               for i, (a, b, c, d, e, f) in enumerate(slabs)]


def new_box(body, x0, x1, y0, y1, z0, z1, name):
    return C("solid.box", length=x1 - x0, width=y1 - y0, height=z1 - z0, corner=[x0, y0, z0], operation="new", body_name=body, name=name)


def shutter_variant(suffix, shave):
    """generate.py's own rear shutter under another name, with `shave` taken off its flat inner face."""
    cmds = json.loads(json.dumps(g.shutter_rear()).replace("shutter_rear", "shutter_rear_" + suffix))
    b = "shutter_rear_" + suffix
    cmds.append(g.cut(b, g.RW0 - 10, g.RW1 + 80, g.R_GROOVE0, g.R_GROOVE0 + 0.2 + shave, 0, 40, b + "_shave"))
    return b, cmds


def coupons(bodies):
    """Three tests, the smallest set that answers what cannot be answered on paper (docs/TESTS.md).
    Pieces named *_real are production parts printed whole: they go into the machine afterwards."""
    out = {}
    # ---------------------------------------------------------------- T1: hinge and display cable, left end of the hinge line
    x1 = 132.0
    jig = [C("solid.box", length=3.6 + E, width=18.0, height=AZ + 8.0 - (g.DECK_Z0 + 0.5), corner=[x1 - E, AY - 9.0, g.DECK_Z0 + 0.5], operation="join", targets=["base_rail"],
             name="cpT1_base_cheek"),
           C("solid.box", length=4.0, width=AY + 8.0 - 150.0, height=16.0, corner=[x1 + 4.0, 150.0, g.ZC], operation="join", targets=["lid_display"],
             name="cpT1_lid_cheek"),
           C("solid.box", length=4.0 + E, width=16.0, height=16.0, corner=[x1 - E, 150.0, g.ZC], operation="join", targets=["lid_display"],
             name="cpT1_lid_cheek_bridge"),
           C("solid.cylinder", diameter=V["m5_clear"], height=12.0, base=[x1 - 2.0, AY, AZ], axis="X", operation="cut",
             targets=["base_rail", "lid_display"], name="cpT1_pivot_bore")]
    parts = [("cpT1_base", ["base", "base_plinth", "base_stripe"], (0, x1, 150, g.D, -1, AZ + 12.0), "+Z"),
             ("cpT1_rail", ["base_rail"], (0, x1 + 3.6, 0, 300, 0, 100), "+Z"),
             ("cpT1_lid", ["lid_display"], (0, x1 + 8.0, 130, 300, g.ZC - 1.0, g.ZA + 1.0), "-Z"),
             ("cpT1_spine", ["lid_spine"], (0, x1, 0, 300, 0, 100), "+Y"),
             ("cpT1_barrel_real", ["hinge_barrel_l"], None, "+X"), ("cpT1_ear_real", ["hinge_ear_l"], None, "+X"),
             ("cpT1_pawl_real", ["hinge_pawl_l"], None, "+Z"), ("cpT1_cover_real", ["ffc_cover"], None, "+Z")]
    out["T1"] = dict(title="Hinge and display cable: pivot, detent pawl, stop, ear fixing, cable guide and cover (left end, with a jig cheek as the second pivot)",
                     parts=parts, extra=jig,
                     hardware="2 x M5 x 25 button + nyloc nuts (the product's own); 2 x M3 x 20 csk (ear); 3 x M3 x 20 button (barrel, spine); 1 x M3 x 16 csk (rail); "
                              "3 x M3 x 10 csk (pawl, cover); the display cable")
    # ---------------------------------------------------------------- T2: screws in plastic, nut pockets
    blk = "cpT2_thread_block"
    ex = [new_box(blk, 400, 500, 0, 24, 0, 12, "cpT2_block")]
    for i, d in enumerate((2.5, 2.6, 2.7, 2.8, 2.9)):
        ex.append(C("solid.cylinder", diameter=d, height=10.0, base=[408 + 13 * i, 8, 3.0], axis="Z", operation="cut", targets=[blk], name=f"cpT2_pilot_v{i}"))
        ex.append(C("solid.cylinder", diameter=d, height=10.0, base=[408 + 13 * i, 24 - 10.0, 6.0], axis="Y", operation="cut", targets=[blk], name=f"cpT2_pilot_h{i}"))
        ex.append(C("solid.box", length=d, width=0.6, height=0.6, corner=[408 + 13 * i - d / 2, 2, 11.5], operation="cut", targets=[blk], name=f"cpT2_mark{i}"))
    nb = "cpT2_nut_block"
    ex.append(new_box(nb, 400, 470, 60, 78, 0, 6.0, "cpT2_nut_blank"))
    for i, af in enumerate((5.7, 5.9, 6.1)):
        x = 412 + 22 * i
        ex.append(C("solid.box", length=af, width=V["nut_m3_e"] + 0.4, height=V["nut_m3_h"] + 0.4, corner=[x - af / 2, 69 - (V["nut_m3_e"] + 0.4) / 2, 6.0 - V["nut_m3_h"] - 0.4],
                    operation="cut", targets=[nb], name=f"cpT2_nut_pocket{i}"))
        ex.append(C("solid.cylinder", diameter=V["m3_clear"], height=6.0 + 2 * E, base=[x, 69, -E], axis="Z", operation="cut", targets=[nb], name=f"cpT2_nut_bore{i}"))
    for i, d in enumerate((3.9, 4.0, 4.1)):                 # heat-set insert holes, 6.5 deep, in the thread block's free end
        ex.append(C("solid.cylinder", diameter=d, height=6.5 + E, base=[478 + 8.0 * i, 12, 5.5], axis="Z", operation="cut", targets=[blk], name=f"cpT2_insert_hole{i}"))
        ex.append(C("solid.box", length=d, width=0.6, height=0.6, corner=[478 + 8.0 * i - d / 2, 2, 11.5], operation="cut", targets=[blk], name=f"cpT2_insert_mark{i}"))
    out["T2"] = dict(title="Screw joints: M3 pilot holes 2.5 to 2.9 (upright and lying), hex nut pockets 5.7 / 5.9 / 6.1, insert holes 3.9 / 4.0 / 4.1",
                     parts=[("cpT2_thread_block", [blk], None, "+Z"), ("cpT2_nut_block", [nb], None, "+Z")], extra=ex,
                     hardware="a few M3 x 10 screws, three M3 hex nuts and three M3 heat-set inserts")
    # ---------------------------------------------------------------- T3: stabilizer slide, right side
    parts = [("cpT3_floor", ["base", "base_plinth", "base_stripe"], (255, W, 30, g.D, -1, 8), "+Z"),
             ("cpT3_bar", ["rear_bar"], (255, W, 0, 300, -10, 20), "+Z"),
             ("cpT3_rail_real", ["rail_r"], None, "-Z"), ("cpT3_guide_real", ["rail_guide_r"], None, "+Z")]
    out["T3"] = dict(title="Stabilizer slide: rail in its guide and floor slot, click at stowed and deployed, stop, bar joint (right side)",
                     parts=parts, extra=[], hardware="2 x M3 x 10 csk; 3 x M3 x 6 csk + 3 hex nuts; 2 x M3 x 8 csk")
    return out


def write():
    bodies = man.actual()
    meta = json.load(open(os.path.join(HERE, "scripts", "meta.json"), encoding="utf-8"))
    tdir = os.path.join(man.TEMP, "coupons_" + meta["geometry_rev"])
    manifest = dict(geometry_rev=meta["geometry_rev"], dir=tdir, coupons={})
    for key, cp in coupons(bodies).items():
        cmds, exports, plist = [], [], []
        for nm, box in cp.get("pre_trim", []):
            cmds += keep([nm], box, bodies)[1]
        cmds += cp["extra"]
        for pid, names, box, up in cp["parts"]:
            if box is None:
                t = man.expand(names, bodies) or names
            else:
                t, cut = keep(names, box, bodies)
                cmds += cut
            exports.append(C("export", path=os.path.join(tdir, f"{pid}.stl"), bodies=t))
            exports.append(C("export", path=os.path.join(tdir, f"{pid}.step"), bodies=t))
            plist.append(dict(id=pid, bodies=t, up=up))
        allb = [b for p in plist for b in p["bodies"]]
        exports.append(C("export", path=os.path.join(tdir, f"coupon_{key}.3mf"), bodies=allb))
        cmds += exports
        cmds.append(C("solid.box", length=1.0, width=1.0, height=1.0, corner=[0, 0, 0], operation="cut", targets=["THIS_BODY_DOES_NOT_EXIST"],
                      name="deliberate_failure_to_roll_the_cuts_back"))
        g.write("coupon_" + key, cmds)
        manifest["coupons"][key] = dict(title=cp["title"], hardware=cp["hardware"], parts=plist, steps=len(cmds))
        print(f"coupon {key}: {len(cp['parts'])} parts, {len(cmds)} steps  {cp['title']}")
    json.dump(manifest, open(os.path.join(HERE, "scripts", "coupon_manifest.json"), "w"), indent=1)


def collect():
    """Copy the exported coupon pieces into manufacturing/coupons/, turn each into its print orientation, and write the piece table."""
    import shutil
    man_ = json.load(open(os.path.join(HERE, "scripts", "coupon_manifest.json"), encoding="utf-8"))
    src, dst = man_["dir"], os.path.join(man.OUT, "coupons")
    os.makedirs(os.path.join(dst, "step"), exist_ok=True)
    lines = ["# Test coupon files", "", f"Cut by the kernel from geometry revision `{man_['geometry_rev']}` (`coupons.py`). Procedures: `docs/TESTS.md`.", "",
             "`<piece>.stl` is in print orientation with its lowest corner at the origin. `step/` has the exact geometry in the assembly frame;",
             "`coupon_<x>.3mf` has all pieces of a coupon together, also in the assembly frame.", ""]
    fit = {}
    for key, cp in man_["coupons"].items():
        lines += [f"## Coupon {key}: {cp['title']}", "", f"Hardware: {cp['hardware']}", "",
                  "| Piece | Cut from | Up on the plate | Size on the plate (mm) | Fits the plate |", "|---|---|---|---|---|"]
        for p in cp["parts"]:
            stl = os.path.join(src, p["id"] + ".stl")
            assert os.path.exists(stl), f"missing {stl}"
            tris, size = man.turn(man.read_stl(stl), p["up"])
            man.write_stl(os.path.join(dst, p["id"] + ".stl"), tris, f"MW02 coupon {p['id']} rev {man_['geometry_rev']}")
            st = os.path.join(src, p["id"] + ".step")
            if os.path.exists(st):
                shutil.copyfile(st, os.path.join(dst, "step", p["id"] + ".step"))
            f = man.plate_check(size)
            fit[p["id"]] = dict(f, up=p["up"], triangles=len(tris))
            cut = ", ".join(sorted({re.sub(r" \(\d+\)'*$", "", b) for b in p["bodies"]}))
            lines.append(f"| `{p['id']}` | {cut} | {p['up']} | {size[0]:g} x {size[1]:g} x {size[2]:g} | {'yes' if f['fits'] else 'NO'} |")
        m3 = os.path.join(src, f"coupon_{key}.3mf")
        if os.path.exists(m3):
            shutil.copyfile(m3, os.path.join(dst, f"coupon_{key}.3mf"))
        lines.append("")
    open(os.path.join(dst, "README.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    json.dump(dict(geometry_rev=man_["geometry_rev"], pieces=fit), open(os.path.join(dst, "plate_fit.json"), "w"), indent=1)
    bad = [k for k, v in fit.items() if not v["fits"]]
    print(f"{len(fit)} coupon pieces oriented; do not fit the plate: {bad or 'none'}")


if __name__ == "__main__":
    import sys
    collect() if sys.argv[1:] == ["collect"] else write()
