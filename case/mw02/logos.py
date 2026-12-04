#!/usr/bin/env python3
"""Optional logo inlays: a second version of lid_display and name_plate with the MagWrite mark inlaid in colour.

  python logos.py jobs      writes scripts/logo_export.json (a batch for the SolidCraft MCP server)
  python logos.py collect   turns the kernel's exports into print-oriented STLs in manufacturing/print_logo/

The plain parts are untouched: the batch cuts the artwork 0.6 mm (three layers) into the lid's outer back and the
name plate's top, builds the inlay pieces that fill those cuts, exports everything, and ends in a deliberately failing
step so the server rolls it all back. Both faces print on the bed, so the inlay is in the first three layers.

Artwork: brand/heritage.svg, the owner's constructed heritage master (brand-package/05-heritage/master.svg of the brand
work, branch brand-v3-boot, copied 2026-12-04 while that work was still going on; tagline UNIFIED WRITING SYSTEM). Its amber (#F6B14A) and dark orange (#C2470F) both
print in the one orange: the owner's PETG is black, white, ivory and orange. The lid back carries the whole badge, the name plate its wordmark. The badge was drawn for a
dark ground: on the ivory case its ground is a black inlay (filament 4, the feet's spool), its cream parts are the
ivory of the part itself, and its orange prints in the case's orange (filament 2). The tagline's strokes are thickened
to TAG_STROKE where they are thinner, so a 0.4 mm nozzle draws them.
"""
import json
import os
import re
import sys

from shapely.geometry import Polygon
from shapely.ops import unary_union

import generate as g
import manufacture as man

HERE = os.path.dirname(os.path.abspath(__file__))
SVG = os.path.join(HERE, "brand", "heritage.svg")
DEPTH = 0.6
ORANGE, CREAM = ("#E0741F", "#F6B14A", "#C2470F"), "#F2E7D6"       # every warm colour of the artwork prints orange
MINW = 0.25                                          # mm: narrower than this a 0.4 mm nozzle will not draw
TAG_STROKE = 0.42                                    # mm: the tagline's strokes are thickened to this (owner, 2026-12-04: the FULL badge)
C = g.C
LID_W = 120.0                                        # badge width. Owner, 2026-12-04: a tool, not a toy, so not the 146 mm centred decal:
LID_EDGE = (188.2, 163.0, 12.0)                      # an equipment badge in the upper right corner of the back as seen with the lid open:
                                                     # the flat face's right and top edge there, and the margin kept from both


def _loops(d):
    """The closed loops of an SVG path made of absolute M, L, C and Z, curves as 8 straight pieces each."""
    out, cur = [], []
    for cmd, args in re.findall(r"([MLCZ])([^MLCZ]*)", d):
        n = [float(v) for v in re.findall(r"-?\d*\.?\d+(?:e-?\d+)?", args)]
        if cmd == "M":
            cur = [(n[0], n[1])] + [(n[i], n[i + 1]) for i in range(2, len(n), 2)]
        elif cmd == "L":
            cur += [(n[i], n[i + 1]) for i in range(0, len(n), 2)]
        elif cmd == "C":
            for i in range(0, len(n), 6):
                p0, (x1, y1, x2, y2, x3, y3) = cur[-1], n[i:i + 6]
                for k in range(1, 9):
                    t = k / 8.0
                    a, b, c, e = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
                    cur.append((a * p0[0] + b * x1 + c * x2 + e * x3, a * p0[1] + b * y1 + c * y2 + e * y3))
        else:
            if len(cur) >= 3:
                out.append(cur)
            cur = []
    return out


def shapes():
    """[(layer, id, fill, geometry)] of the artwork in drawing order, drawing units. The file is the owner's constructed
    master: layers "01-frame" ... "10-accents", in each a group per shape that carries the fill; paths fill even-odd."""
    s = open(SVG, encoding="utf-8").read()
    out, layer = [], None
    for gid, fill, d in re.findall(r'<g id="([^"]+)"(?: fill="(#[0-9A-Fa-f]+)")?[^>]*>|<path d="([^"]*)"', s):
        if gid and not fill:
            layer = gid
        elif gid:
            out.append([layer, gid, fill.upper(), None])
        else:
            f = out[-1][3]
            for l in _loops(d):
                q = Polygon(l).buffer(0)
                f = q if f is None else f.symmetric_difference(q)
            out[-1][3] = f
    return [tuple(o) for o in out if o[3] is not None and not o[3].is_empty]


def polys(geom):
    return [q for q in getattr(geom, "geoms", [geom]) if q.geom_type == "Polygon" and not q.is_empty]


def badge(width):
    """The whole heritage badge for an ivory case, as print colours. The shapes are painted over each other in drawing
    order, as a screen would. What ends up charcoal is a black inlay, what ends up amber, orange or burnt an orange
    one, and what ends up ivory is the case's own ivory left standing. The tagline's strokes are thickened to
    TAG_STROKE first; anything narrower than MINW mm is dropped."""
    S = shapes()
    sil = unary_union([q for *_, q in S])
    u = (sil.bounds[2] - sil.bounds[0]) / width                  # drawing units per mm
    opened = lambda q: q.buffer(-MINW * u / 2, quad_segs=3).buffer(MINW * u / 2, quad_segs=3)
    tag = [q for _l, i, _f, q in S if i.startswith("descriptor-")]
    stroke = 2 * sum(q.area for q in tag) / sum(q.length for q in tag) / u       # the letters' stroke, mm (area over half the outline)
    fat = max(0.0, (TAG_STROKE - stroke) / 2) * u
    ink = {}
    for _l, i, f, q in S:
        if i.startswith("descriptor-"):
            q = q.buffer(fat, quad_segs=2)
        col = "cream" if f == CREAM else "orange" if f in ORANGE else "dark"
        ink = {k: v.difference(q) for k, v in ink.items()}
        ink[col] = q if col not in ink else ink[col].union(q)
    orange = opened(ink["orange"])
    cream = opened(ink["cream"])
    dark = opened(sil.difference(cream).difference(orange.buffer(0.01)))
    badge.tag_mm = (round(stroke, 2), round(stroke + 2 * fat / u, 2), round(max(q.bounds[3] - q.bounds[1] for q in tag) / u, 2))
    tidy = lambda q: [r for r in polys(q.simplify(0.02 * u)) if r.area > (0.5 * u) ** 2]
    return {"dark": tidy(dark), "orange": tidy(orange)}, sil.bounds


def wordmark():
    g_ = unary_union([q for _l, i, _f, q in shapes() if i.startswith("word-")])
    return {"dark": polys(g_), "orange": []}, g_.bounds


def clean(pts):
    q = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - q[-1][0]) + abs(p[1] - q[-1][1]) > 0.02:
            q.append(p)
    if abs(q[0][0] - q[-1][0]) + abs(q[0][1] - q[-1][1]) < 0.02:
        q.pop()
    return [[round(a, 3), round(b, 3)] for a, b in q]


def place(target, art, xc, yc, width, flip, ztop, tag):
    """Commands that inlay the artwork into `target`'s face at Z = ztop, and the inlay bodies by colour.
    Dark goes first. A hole in it that an orange piece fills is left cut and becomes that orange piece, outline for
    outline (cutting the orange into an island given back first left a wall a thousandth of a millimetre thick, which the
    kernel could not close). Every other hole is given back to the part. Orange pieces outside the dark are cut on their own."""
    pieces, (u0, v0, u1, v1) = art
    s, uc, vc, sg = width / (u1 - u0), (u0 + u1) / 2, (v0 + v1) / 2, (-1 if flip else 1)
    tf = lambda l: clean([(xc + sg * s * (u - uc), yc - sg * s * (v - vc)) for u, v in l])
    cmds, bodies, k = [], {"orange": [], "dark": []}, 0

    def sketch(name, loops, z):
        c = [C("sketch.create", plane="XY", offset=round(z, 4), name=name)]
        c += [C("sketch.line", closed=True, points=tf(l)) for l in loops]
        return c + [C("sketch.finish")]
    z0 = ztop - DEPTH
    seated = set()                                   # orange pieces that a hole in the dark stands for
    for col in ("dark", "orange"):
        for qi, q in enumerate(pieces[col]):
            if col == "orange" and qi in seated:
                continue
            k += 1
            b = f"{tag}_{k}"
            holes = []
            for r in q.interiors:
                H = Polygon(r)
                inside = [i for i, o in enumerate(pieces["orange"]) if H.contains(o.representative_point())] if col == "dark" else []
                if inside and sum(pieces["orange"][i].intersection(H).area for i in inside) > 0.9 * H.area:
                    seated.update(inside)
                    holes.append((list(r.coords)[:-1], True))
                else:
                    holes.append((list(r.coords)[:-1], False))
            cmds += sketch("sk_" + b, [list(q.exterior.coords)[:-1]], z0)
            cmds.append(C("solid.extrude", sketch="sk_" + b, distance=DEPTH, operation="cut", targets=[target], name=b + "_cut"))
            cmds.append(C("solid.extrude", sketch="sk_" + b, distance=DEPTH, operation="new", body_name=b, name=b + "_ink"))
            for n, (h, is_orange) in enumerate(holes):   # one at a time: back into the part, out of the inlay
                if is_orange:                            # stays cut: the hole's own outline is the orange piece
                    hn, ob = f"sk_{b}_o{n}", f"{b}_o{n}"
                    cmds += sketch(hn, [h], z0 - 0.3)
                    cmds.append(C("solid.extrude", sketch=hn, distance=DEPTH + 0.3, operation="cut", targets=[b], name=f"{b}_counter{n}"))
                    cmds += sketch(hn + "i", [h], z0)
                    cmds.append(C("solid.extrude", sketch=hn + "i", distance=DEPTH, operation="new", body_name=ob, name=ob + "_ink"))
                    bodies["orange"].append(ob)
                    continue
                hn = f"sk_{b}_h{n}"
                cmds += sketch(hn, [h], z0 - 0.3)
                cmds.append(C("solid.extrude", sketch=hn, distance=DEPTH + 0.3, operation="join", targets=[target], name=f"{b}_island{n}"))
                cmds.append(C("solid.extrude", sketch=hn, distance=DEPTH + 0.3, operation="cut", targets=[b], name=f"{b}_counter{n}"))
            bodies[col].append(b)
    return cmds, bodies, (round(s * (u1 - u0), 1), round(s * (v1 - v0), 1))


def jobs():
    meta = json.load(open(os.path.join(HERE, "scripts", "meta.json"), encoding="utf-8"))
    tdir = os.path.join(man.TEMP, "logo_" + meta["geometry_rev"])
    zn = g.ZC - 2.0                                  # name plate top
    cmds = []
    # lid back: the heritage badge, read from behind with the lid open (so turned half a turn in the closed model)
    art = badge(LID_W)
    h = LID_W * (art[1][3] - art[1][1]) / (art[1][2] - art[1][0])
    xr, yt, m = LID_EDGE                             # seen from behind with the lid open: X = 193.6 - x, Y = 165 - y of the closed model
    cx, cy = 193.6 - (xr - m - LID_W / 2), 165.0 - (yt - m - h / 2)
    cmds.append(g.add("lid_display", 14, 94, 142, 155, g.ZA - 0.5, g.ZA, "logo_lid_seat_fill"))      # the label seat: the badge replaces the label
    lid, lb, lsz = place("lid_display", art, round(cx, 2), round(cy, 2), LID_W, True, g.ZA, "logo_lid")
    cmds += lid
    # name plate: wordmark, facing the typist. Its label seat is filled first so the lettering sits in a flat face
    cmds.append(g.add("name_plate", 102, 194, 127, 145, zn - 0.7, zn, "logo_np_seat_fill"))
    npl, nb, nsz = place("name_plate", wordmark(), 148.0, 136.0, 86.0, False, zn, "logo_np")
    cmds += npl
    ex = lambda name, bodies: C("export", path=os.path.join(tdir, name + ".stl"), bodies=bodies)
    files = {"lid_display_logo": ["lid_display"], "lid_display_logo__orange": lb["orange"], "lid_display_logo__dark": lb["dark"],
             "name_plate_logo": ["name_plate"], "name_plate_logo__orange": nb["orange"], "name_plate_logo__dark": nb["dark"]}
    files = {k: v for k, v in files.items() if v}
    cmds += [ex(k, v) for k, v in files.items()]
    cmds.append(C("solid.box", length=1.0, width=1.0, height=1.0, corner=[0, 0, 0], operation="cut", targets=["THIS_BODY_DOES_NOT_EXIST"],
                  name="deliberate_failure_to_roll_the_logo_back"))
    g.write("logo_export", cmds)
    json.dump(dict(geometry_rev=meta["geometry_rev"], dir=tdir, files=list(files), lid_size_mm=lsz, name_plate_size_mm=nsz,
                   pieces=dict(lid=dict(orange=len(lb["orange"]), dark=len(lb["dark"])), name_plate=dict(orange=len(nb["orange"]), dark=len(nb["dark"])))),
              open(os.path.join(HERE, "scripts", "logo_manifest.json"), "w"), indent=1)
    print("scripts/logo_export.json:", len(cmds), "steps | export folder", tdir, "| lid artwork", lsz, "mm | name plate artwork", nsz, "mm")


def collect():
    """Print-oriented STLs. A part and its inlay pieces get the SAME move, so they stay registered when loaded together."""
    m = json.load(open(os.path.join(HERE, "scripts", "logo_manifest.json"), encoding="utf-8"))
    dst = os.path.join(man.OUT, "print_logo")
    os.makedirs(dst, exist_ok=True)
    rot = man.UP["-Z"]                               # both parts print with their logo face on the bed
    turn = lambda t: [[sum(rot[r][c] * tri[3 * k + c] for c in range(3)) for k in range(3) for r in range(3)] for tri in t]
    for main in ("lid_display_logo", "name_plate_logo"):
        group = [f for f in m["files"] if f == main or f.startswith(main + "__")]
        tris = {f: turn(man.read_stl(os.path.join(m["dir"], f + ".stl"))) for f in group}
        lo = [min(t[i] for t in tris[main] for i in range(a, 9, 3)) for a in range(3)]
        for f, t in tris.items():
            out = [[v - lo[i % 3] for i, v in enumerate(tri)] for tri in t]
            man.write_stl(os.path.join(dst, f + ".stl"), out, f"MW02 {f} rev {m['geometry_rev']}")
            zs = [tri[i] for tri in out for i in (2, 5, 8)]
            print(f"{f}: {len(out)} triangles, Z {min(zs):.2f} .. {max(zs):.2f}")


if __name__ == "__main__":
    {"jobs": jobs, "collect": collect}[sys.argv[1]]()
