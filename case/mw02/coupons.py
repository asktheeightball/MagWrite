#!/usr/bin/env python3
"""Physical test coupons A to H: slices of the REAL parts, cut from the built assembly by the kernel.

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
    out = {}
    # ---------------------------------------------------------------- A: main hinge, right side (it carries a full stop rib)
    xr = 208.0
    parts = [("cpA_base", ["base", "base_plinth", "base_stripe"], (xr, W, 150, g.D, 20, 60), "+Z"),
             ("cpA_rail", ["base_rail"], (xr, W, 0, 300, 0, 100), "+Z"),
             ("cpA_lid", ["lid_audio"], (xr, W, 60, 166, 39, 70), "-Z"),
             ("cpA_barrel", ["hinge_barrel_r"], None, "-X"), ("cpA_ear", ["hinge_ear_r"], None, "+X"), ("cpA_pawl", ["hinge_pawl_r"], None, "+Z")]
    out["A"] = dict(title="Main hinge: pivot, detent pawl, stop rib, tower and ear fixings (right side)", parts=parts, extra=[],
                    hardware="1 x M5 x 25 button + nyloc nut; 2 x M3 x 20 csk (ear); 2 x M3 x 8 button (barrel); 1 x M3 x 16 csk (rail, from below); 1 x M3 x 10 csk (pawl)")
    # ---------------------------------------------------------------- B: cable transition, with a pivot jig
    xa, xb = 86.0, 132.0
    jig = []
    for i, (x0, x1) in enumerate(((xa - 3.6, xa + E), (xb - E, xb + 3.6))):                 # base cheeks, joined to the rail slice
        jig.append(C("solid.box", length=x1 - x0, width=18.0, height=AZ + 8.0 - 28.0, corner=[x0, AY - 9.0, 28.0], operation="join", targets=["base_rail"],
                     name=f"cpB_base_cheek{i+1}"))
    for i, (x0, x1) in enumerate(((xa - 8.0, xa - 4.0), (xb + 4.0, xb + 8.0))):             # lid cheeks, joined to the lid heel slice
        jig.append(C("solid.box", length=x1 - x0, width=AY + 8.0 - 150.0, height=16.0, corner=[x0, 150.0, g.ZC], operation="join", targets=["lid_display"],
                     name=f"cpB_lid_cheek{i+1}"))
    jig.append(C("solid.cylinder", diameter=V["m5_clear"], height=xb - xa + 20.0, base=[xa - 10.0, AY, AZ], axis="X", operation="cut",
                 targets=["base_rail", "lid_display"], name="cpB_pivot_bore"))
    jig.append(C("solid.combine", operation="join", target="lid_display", tools=["lid_spine"], name="cpB_spine_to_heel"))
    parts = [("cpB_rail", ["base_rail"], (xa - 3.6, xb + 3.6, 0, 300, 0, 100), "+Z"),
             ("cpB_lid", ["lid_display"], (xa - 8.0, xb + 8.0, 136, 300, 39, 70), "-Z"),
             ("cpB_cover", ["ffc_cover"], None, "+Z"), ("cpB_wedge", ["ffc_clamp"], None, "-Z"),
             ("cpB_deck", ["deck_pi"], (xa, 122, 118, 166, 0, 100), "-Z"), ("cpB_plate", ["name_plate"], (0, 132, 0, 300, 0, 100), "-Z")]
    out["B"] = dict(title="Display cable through the hinge: guide, cover, lid window, wedge clamp, deck clamp", parts=parts, extra=jig,
                    pre_trim=[("lid_spine", (xa + 0.3, xb - 0.3, 0, 300, 0, 100))],          # the spine slice turns between the jig's base cheeks
                    hardware="2 x M5 x 25 + nuts as pivots (the product's own); 2 x M3 x 10 csk; the 300 mm display cable")
    # ---------------------------------------------------------------- C: rear stabilizer, right side
    parts = [("cpC_base", ["base", "base_plinth", "base_stripe"], (255, W, 88, g.D, -1, 8), "+Z"),
             ("cpC_bar", ["rear_bar"], (255, W, 0, 300, -10, 20), "+Z"),
             ("cpC_rail", ["rail_r"], None, "-Z"), ("cpC_gib_o", ["rail_gib_ro"], None, "+Z"), ("cpC_gib_i", ["rail_gib_ri"], None, "+Z")]
    out["C"] = dict(title="Rear stabilizer: rail, gibs, floor slot, detent, stop, bar joint (right side)", parts=parts, extra=[],
                    hardware="1 x M3 x 10 csk; 3 x M3 x 6 csk + 3 hex nuts; 2 x M3 x 8 csk")
    # ---------------------------------------------------------------- D and H: POWER / AUX wall, shutter clearances, real plugs
    v3, c3 = shutter_variant("c03", 0.2)
    v4, c4 = shutter_variant("c04", 0.4)
    parts = [("cpD_base", ["base", "base_plinth", "base_stripe"], (10, 176, 150, g.D, -1, 30), "+Z"),
             ("cpD_panel", ["io_rear"], None, "+Y"), ("cpD_track", ["track_rear"], None, "+Y"),
             ("cpD_shutter_c02", ["shutter_rear"], None, "+Y"), ("cpD_shutter_c03", [v3], None, "+Y"), ("cpD_shutter_c04", [v4], None, "+Y")]
    out["D"] = dict(title="POWER / AUX wall: track, shutter at 0.2 / 0.3 / 0.4 mm clearance per side, stops, detent; real plugs (coupon H)",
                    parts=parts, extra=c3 + c4, hardware="4 x M3 x 6 csk; the Pi itself and the owner's own HDMI, micro-USB and A/V plugs")
    # ---------------------------------------------------------------- E: keyboard dock, left cheek
    parts = [("cpE_base", ["base", "base_plinth", "base_stripe"], (0, 46, 6, 78, -1, 41), "+Z"),
             ("cpE_latch", ["kb_latch_l"], None, "-Z"), ("cpE_block", ["kb_block_l"], None, "+Z")]
    out["E"] = dict(title="Keyboard dock: latch, finger recess, pocket corner and ribs (left cheek)", parts=parts, extra=[],
                    hardware="1 x M3 x 35 button + hex nut; the TH40 itself")
    # ---------------------------------------------------------------- F: audio door, hinge and latch; the inserts are printed whole
    box = (180.6, W, 0, 100, 39, 50.5)
    parts = [("cpF_lid", ["lid_audio"], box, "-Z"), ("cpF_door", ["audio_door"], (0, 400, 0, 100, 0, 100), "+Z"),
             ("cpF_window", ["door_window"], (0, 400, 0, 96, 0, 100), "+Z"), ("cpF_bezel", ["door_bezel"], (0, 400, 0, 100, 0, 100), "+Z"),
             ("cpF_latch", ["door_latch"], None, "-Z"), ("cpF_insert_r4", ["insert_r4"], None, "-Z"), ("cpF_insert_echo", ["insert_echo"], None, "-Z")]
    out["F"] = dict(title="Audio compartment: door hinge, latch, window straps; both inserts whole, for the players' fit", parts=parts, extra=[],
                    hardware="1 x M3 x 10 csk; 100 mm of 1.75 mm filament; the R4 and the Echo Mini with their plugs")
    # ---------------------------------------------------------------- G: structural joints
    blk = "cpG_thread_block"
    g_extra = [new_box(blk, 400, 470, 0, 24, 0, 12, "cpG_block")]
    for i, d in enumerate((2.5, 2.6, 2.7, 2.8, 2.9)):
        g_extra.append(C("solid.cylinder", diameter=d, height=10.0, base=[408 + 13 * i, 8, 3.0], axis="Z", operation="cut", targets=[blk], name=f"cpG_pilot_v{i}"))
        g_extra.append(C("solid.cylinder", diameter=d, height=10.0, base=[408 + 13 * i, 24 - 10.0, 6.0], axis="Y", operation="cut", targets=[blk], name=f"cpG_pilot_h{i}"))
        g_extra.append(C("solid.box", length=d, width=0.6, height=0.6, corner=[408 + 13 * i - d / 2, 2, 11.5], operation="cut", targets=[blk], name=f"cpG_mark{i}"))
    pl = "cpG_plate"
    g_extra.append(new_box(pl, 400, 470, 30, 54, 0, 3.0, "cpG_plate_blank"))
    for i in range(5):
        p = [408 + 13 * i, 38, 3.0]
        g_extra.append(C("solid.cylinder", diameter=V["m3_clear"], height=3.0 + 2 * E, base=[p[0], p[1], -E], axis="Z", operation="cut", targets=[pl], name=f"cpG_clr{i}"))
        g_extra.append(g.chamfer(pl, [[round(p[0] + V["m3_clear"] / 2, 4), p[1], p[2]]], (V["m3_csk_d"] - V["m3_clear"]) / 2, f"cpG_csk{i}"))
    nb = "cpG_nut_block"
    g_extra.append(new_box(nb, 400, 470, 60, 78, 0, 6.0, "cpG_nut_blank"))
    for i, af in enumerate((5.7, 5.9, 6.1)):
        x = 412 + 22 * i
        g_extra.append(C("solid.box", length=af, width=V["nut_m3_e"] + 0.4, height=V["nut_m3_h"] + 0.4, corner=[x - af / 2, 69 - (V["nut_m3_e"] + 0.4) / 2, 6.0 - V["nut_m3_h"] - 0.4],
                         operation="cut", targets=[nb], name=f"cpG_nut_pocket{i}"))
        g_extra.append(C("solid.cylinder", diameter=V["m3_clear"], height=6.0 + 2 * E, base=[x, 69, -E], axis="Z", operation="cut", targets=[nb], name=f"cpG_nut_bore{i}"))
    parts = [("cpG_thread_block", [blk], None, "+Z"), ("cpG_plate", [pl], None, "+Z"), ("cpG_nut_block", [nb], None, "+Z"),
             ("cpG_floor_l", ["base", "base_plinth", "base_stripe"], None, "+Z"), ("cpG_keel", ["base_keel"], (0, 400, 0, 68, -10, 10), "+Z"),
             ("cpG_lid_tab", ["lid_display"], (166, 200, 0, 36, 39, 70), "-Z"), ("cpG_lid_pocket", ["lid_audio"], (166, 204, 0, 36, 39, 70), "-Z")]
    # the base floor round the keel: both halves, cut at the seam and trimmed (special-cased below)
    out["G"] = dict(title="Structural joints: thread-forming pilots, nut pockets, countersinks; keel joint across the base seam; lid seam tab",
                    parts=parts, extra=g_extra, base_floor=(126, 170, 5, 68, -1, 3.5),
                    hardware="M3 x 8 and M3 x 10 csk for the pilots; 4 x M3 x 6 csk + 4 hex nuts for the keel; 1 x M3 x 20 csk for the lid tab")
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
            if key == "G" and pid == "cpG_floor_l":
                x0, x1, y0, y1, z0, z1 = cp["base_floor"]
                t, cut = keep(names, (x0, x1, y0, y1, z0, z1), bodies)
                cmds += cut
                # the seam: a 0.2 mm saw cut at X = XS turns the slab into the two half floors
                cmds.append(C("solid.box", length=0.2, width=2 * BIG, height=2 * BIG, corner=[g.XS - 0.1, -BIG, -BIG], operation="cut", targets=t, name="cpG_seam"))
            elif box is None:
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
    lines = ["# Test coupon files", "", f"Cut by the kernel from geometry revision `{man_['geometry_rev']}` (`coupons.py`). Procedures: `docs/COUPONS.md`.", "",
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
