#!/usr/bin/env python3
"""Optional logo inlays: a second version of lid_display and name_plate with the MagWrite mark inlaid in colour.

  python logos.py jobs      writes scripts/logo_export.json (a batch for the SolidCraft MCP server)
  python logos.py collect   turns the kernel's exports into print-oriented STLs in manufacturing/print_logo/

The plain parts are untouched: the batch cuts the artwork 0.6 mm (three layers) into the lid's outer back and the
name plate's top, builds the inlay pieces that fill those cuts, exports everything, and ends in a deliberately failing
step so the server rolls it all back. Both faces print on the bed, so the inlay is in the first three layers.

Artwork: brand/heritage.svg (the owner's traced heritage badge, straight segments only; copied from brand-package/
05-heritage/master.svg). The lid back carries the whole badge, the name plate its wordmark. The badge was drawn for a
dark ground: on the ivory case its ground is a black inlay (filament 4, the feet's spool), its cream parts are the
ivory of the part itself, and its orange prints in the case's orange (filament 2). The tagline's strokes are 0.42 to
0.51 mm at this size: they are thickened by TAG_FAT a side so a 0.4 mm nozzle draws them. The registered mark (strokes
of 0.15 mm) is too fine and is left out.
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
ORANGE, CREAM = "#E0741F", "#F2E7D6"
MINW = 0.45                                          # mm: narrower than this a 0.4 mm nozzle will not draw
TAG_FAT = 0.08                                       # mm added to each side of the tagline's strokes (owner, 2026-12-04: the FULL badge)
C = g.C
LID_W, LID_C = 146.0, (84.0, 76.0)                 # badge width and centre on the lid back, model frame


def fills():
    """{(group, fill): shapely geometry} of the artwork, in drawing units. Each path is filled even-odd."""
    s = open(SVG, encoding="utf-8").read()
    out = {}
    for gid, body in re.findall(r'<g id="([^"]+)">(.*?)</g>', s, re.S):
        for fill, d in re.findall(r'<path fill="(#[0-9A-Fa-f]+)"[^>]*? d="([^"]*)"', body):
            f = None
            for sub in re.findall(r"M([^MZ]*)Z", d):
                l = [tuple(map(float, q.split())) for q in re.findall(r"[\d.\-]+ [\d.\-]+", sub)]
                if len(l) >= 3:
                    q = Polygon(l).buffer(0)
                    f = q if f is None else f.symmetric_difference(q)
            if f is not None and not f.is_empty:
                out.setdefault((gid, fill.upper()), []).append(f)
    return out


def polys(geom):
    return [q for q in getattr(geom, "geoms", [geom]) if q.geom_type == "Polygon" and not q.is_empty]


def badge(width):
    """The whole heritage badge for an ivory case, as print colours. The badge was drawn for a dark ground, so its
    ground becomes a black inlay; its cream parts are the case's own ivory left standing; orange stays orange.
    Features narrower than MINW mm are dropped (the registered mark goes that way); the tagline is thickened first."""
    F = fills()
    every = unary_union([q for v in F.values() for q in v])
    u = (every.bounds[2] - every.bounds[0]) / width              # drawing units per mm
    opened = lambda q: q.buffer(-MINW * u / 2, quad_segs=3).buffer(MINW * u / 2, quad_segs=3)
    sil = every.buffer(40, quad_segs=4).buffer(-40, quad_segs=4)       # closes the frame where the slashes break out of it
    sil = unary_union([Polygon(q.exterior) for q in polys(sil)])
    strip = sorted(F[("04-strip", CREAM)], key=lambda q: -q.area)      # the MW-02 pill first, then the centre of its 0 and the tagline's letters
    pill = unary_union([Polygon(q.exterior) for q in polys(strip[0])])
    inside = [q for q in strip[1:] if pill.contains(q.representative_point())]     # the centre of the 0: a path of its own (it was dropped until 2026-12-04)
    tagline = unary_union([q for q in strip[1:] if not pill.contains(q.representative_point())]).buffer(TAG_FAT * u, quad_segs=2)
    strip = strip[:1] + inside + [tagline]
    orange = opened(unary_union([q for k, v in F.items() if k[1] == ORANGE for q in v]))
    cream = opened(unary_union(strip + [q for k, v in F.items() if k[1] == CREAM and k[0] != "04-strip" for q in v]))
    dark = opened(sil.difference(cream).difference(orange.buffer(0.01)))
    tidy = lambda q: [r for r in polys(q.simplify(0.04 * u)) if r.area > (0.5 * u) ** 2]
    return {"dark": tidy(dark), "orange": tidy(orange)}, every.bounds


def wordmark():
    F = fills()
    w = F[("03-wordmark", CREAM)]
    tall = max(q.bounds[3] - q.bounds[1] for q in w)
    g_ = unary_union([q for q in w if q.bounds[3] - q.bounds[1] > 0.6 * tall])      # the letters; not the registered mark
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
    Dark goes first: its holes are given back to the part, and the orange pieces are then cut into those."""
    pieces, (u0, v0, u1, v1) = art
    s, uc, vc, sg = width / (u1 - u0), (u0 + u1) / 2, (v0 + v1) / 2, (-1 if flip else 1)
    tf = lambda l: clean([(xc + sg * s * (u - uc), yc - sg * s * (v - vc)) for u, v in l])
    cmds, bodies, k = [], {"orange": [], "dark": []}, 0

    def sketch(name, loops, z):
        c = [C("sketch.create", plane="XY", offset=round(z, 4), name=name)]
        c += [C("sketch.line", closed=True, points=tf(l)) for l in loops]
        return c + [C("sketch.finish")]
    z0 = ztop - DEPTH
    for col in ("dark", "orange"):
        for q in pieces[col]:
            k += 1
            b = f"{tag}_{k}"
            holes = [list(r.coords)[:-1] for r in q.interiors]
            cmds += sketch("sk_" + b, [list(q.exterior.coords)[:-1]], z0)
            cmds.append(C("solid.extrude", sketch="sk_" + b, distance=DEPTH, operation="cut", targets=[target], name=b + "_cut"))
            cmds.append(C("solid.extrude", sketch="sk_" + b, distance=DEPTH, operation="new", body_name=b, name=b + "_ink"))
            for n, h in enumerate(holes):                # one at a time: back into the part, out of the inlay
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
    lid, lb, lsz = place("lid_display", badge(LID_W), LID_C[0], LID_C[1], LID_W, True, g.ZA, "logo_lid")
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
