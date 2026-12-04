"""Shared plumbing for the engineering-completion modules (eng_*.py).

generate.py still defines the Option 3 bodies. Each eng module adds to these tables and assembly.py
merges them: for every body, generate's commands, then JOIN, then CUT (joins first, so that a later
join never refills a hole).

Body name prefixes decide the category everywhere downstream:
  PROXY_  bought device stand-in        HW_  fastener or stock hardware        anything else: printed
"""
import generate as g
from registry import V

C, E = g.C, g.E

JOIN, CUT = {}, {}          # body -> [commands] appended to a generate body
PRE = {}                    # body -> [commands] run straight after the body's own, before any JOIN (a cavity that later joins stand in)
NEW, PROX = {}, {}          # new printed bodies / new proxy and hardware bodies: name -> function
DROP = set()                # generate bodies that no longer exist
LIDSET = []                 # new bodies that turn with the lid
COL = {}                    # body -> colour
FAST = []                   # fastener table rows (BOM, assembly, checks)
STEEL, SOFT = "#9aa0a6", "#1c1c1e"

AX = {"+X": (0, 1), "-X": (0, -1), "+Y": (1, 1), "-Y": (1, -1), "+Z": (2, 1), "-Z": (2, -1)}
BASE_Z = (("base_plinth", 0.0, g.PLINTH_Z), ("base_stripe", g.PLINTH_Z, g.STRIPE_Z), ("base", g.STRIPE_Z, 999.0))


def join(body, cmds):
    JOIN.setdefault(body, []).extend(cmds if isinstance(cmds, list) else [cmds])


def cut(body, cmds):
    CUT.setdefault(body, []).extend(cmds if isinstance(cmds, list) else [cmds])


def pre(body, cmds):
    PRE.setdefault(body, []).extend(cmds if isinstance(cmds, list) else [cmds])


def at(p, axis, dist):
    i, s = AX[axis]
    q = list(p)
    q[i] += s * dist
    return q


def _span(p, axis, length, r):
    """Z extent of a cylinder from p along axis."""
    i, s = AX[axis]
    if i == 2:
        return min(p[2], p[2] + s * length), max(p[2], p[2] + s * length)
    return p[2] - r, p[2] + r


def layers(body, z0, z1):
    """'base' is three colour-layer bodies: return the ones a feature between z0 and z1 touches."""
    if body != "base":
        return [(body, None, None)]
    return [(b, lo, hi) for b, lo, hi in BASE_Z if z0 < hi - 1e-6 and z1 > lo + 1e-6]


def cyl(body, p, axis, d, length, name, op="cut"):
    """Cylinder from p along a signed axis, as a cut or join on body (layer-aware), or a new body (op=None)."""
    i, s = AX[axis]
    base = list(p) if s > 0 else at(p, axis, length)
    if op is None:
        return [g.cyl(body, base, d, length, "XYZ"[i], name)]
    z0, z1 = _span(p, axis, length, d / 2)
    out = []
    for b, lo, hi in layers(body, z0, z1):
        bb, ll = base, length
        if op == "join" and lo is not None and i == 2:          # clip a vertical boss to its colour layer
            a, c = max(z0, lo), min(z1, hi)
            bb, ll = [base[0], base[1], a], c - a
        out.append(g.cyl(b, bb, d, ll, "XYZ"[i], f"{name}_{b[5:] or 'u'}" if body == "base" else name, op))
    return out


def box(body, x0, x1, y0, y1, z0, z1, name, op="cut"):
    if op is None:
        return [g.box(body, x0, x1, y0, y1, z0, z1, name)]
    out = []
    for b, lo, hi in layers(body, z0, z1):
        a, c = (max(z0, lo), min(z1, hi)) if (op == "join" and lo is not None) else (z0, z1)
        nm = f"{name}_{b[5:] or 'u'}" if body == "base" else name
        out.append(g.box(b, x0, x1, y0, y1, a, c, nm, op))
    return out


def hw_cyl(name, p, axis, d, length, colour=STEEL, lid=False):
    """A piece of round hardware (pin, rod, washer stack) as its own body HW_<name>."""
    b = "HW_" + name
    PROX[b] = lambda: cyl(b, p, axis, d, length, b + "_blank", None)
    COL[b] = colour
    if lid:
        LIDSET.append(b)
    return b


def hw_box(name, x0, x1, y0, y1, z0, z1, colour=STEEL, lid=False):
    b = "HW_" + name
    PROX[b] = lambda: box(b, x0, x1, y0, y1, z0, z1, b + "_blank", None)
    COL[b] = colour
    if lid:
        LIDSET.append(b)
    return b


SIZES = {"M3": dict(d=3.0, clear="m3_clear", csk_d="m3_csk_d", csk_h="m3_csk_h", btn_d="m3_btn_d", btn_h="m3_btn_h"),
         # M2.5 exists only for the four screws Waveshare supplies with the LCD, into the LCD's own pillars
         "M2.5": dict(d=2.5, clear="m25_clear", csk_d=5.4, csk_h=1.5, btn_d=4.7, btn_h=1.4)}


def _v(x):
    return V[x] if isinstance(x, str) else x


def rim(p, axis, r):
    """A point on the rim of a hole of radius r whose mouth is centred on p."""
    i, _ = AX[axis]
    q = list(p)
    q[(i + 1) % 3] += r
    return [round(x, 4) for x in q]


def countersink(body, p, axis, size, name):
    """90 degree countersink at the mouth of an existing clearance hole (chamfer its rim)."""
    s = SIZES[size]
    z0, z1 = _span(p, axis, 0.2, 0)
    b = layers(body, z0 - 1e-3, z1 + 1e-3)[0][0] if body == "base" else body
    return [g.chamfer(b, [rim(p, axis, _v(s["clear"]) / 2)], (_v(s["csk_d"]) - _v(s["clear"])) / 2, name)]


def screw(fid, p, axis, size, length, head="csk", lid=False):
    """Screw body. p is on the face the head sits against (csk: flush with it; btn: proud of it)."""
    s = SIZES[size]
    b = "HW_scr_" + fid
    cone = (_v(s["csk_d"]) - _v(s["clear"])) / 2 - 0.2          # head sits 0.2 below the face, on the cone
    hd, hh = (_v(s["csk_d"]) - 0.4, cone) if head == "csk" else (_v(s["btn_d"]), _v(s["btn_h"]))
    hp = at(p, axis, 0.2) if head == "csk" else at(p, axis, -hh)

    def make():
        c = cyl(b, hp, axis, hd, hh, b + "_head", None)
        if head == "csk":
            c.append(g.chamfer(b, [rim(at(hp, axis, hh), axis, hd / 2)], cone, b + "_cone"))
        c += [g.cyl(b, *(_cylargs(at(p, axis, 0.3 if head == "csk" else 0), axis, s["d"], length - 0.3)), b + "_shank", "join")]
        return c
    PROX[b] = make
    COL[b] = "#3a3a3e"
    if lid:
        LIDSET.append(b)
    return b


def _cylargs(p, axis, d, length):
    i, s = AX[axis]
    return (list(p) if s > 0 else at(p, axis, length), d, length, "XYZ"[i])


def joint_p(fid, p, axis, through, into, grip, length, head="csk", lid=False, step="", note="", extra=1.0):
    """Type P joint: M3 machine screw from p along axis, clearance through `through`, cutting its own thread in a
    printed pilot hole in `into` that starts `grip` in. No insert: the owner buys screws and nuts only."""
    for t in through:
        cut(t, cyl(t, at(p, axis, -E), axis, V["m3_clear"], grip + E + 0.3, f"f{fid}_clr_{t}"))
    if head == "csk" and through:
        cut(through[0], countersink(through[0], p, axis, "M3", f"f{fid}_csk"))
    eng = length - grip
    assert eng >= 3.5, (fid, "thread engagement", eng)
    q = at(p, axis, grip)
    cut(into, cyl(into, q, axis, V["m3_pilot"], eng + extra, f"f{fid}_pilot"))
    screw(fid, p, axis, "M3", length, head, lid)
    FAST.append(dict(id=fid, type="P", size="M3", length=length, head=head, insert="-", pos=[round(x, 2) for x in p],
                     axis=axis, through=list(through), into=into, engage=round(eng, 2), step=step, note=note))


# "std": the owner measured the kit's M3 inserts on 2026-12-04: 6, 8 and 10 long, all 4.2 outside. The 6 mm one is used. The hole stays as drawn for 5.7
# (4.0 across, 6.5 deep, a 3.3 mm hole for the screw beyond it): 0.2 mm of bite on the knurls and 0.5 mm under the insert, so no reprint
INSERTS = {"std": dict(length=5.7, name="M3 heat-set insert, 6 long and 4.2 outside (owner's kit HW-162)"),
           "short": dict(length=3.0, name="M3 heat-set insert, 3.0 long, 4.6 outside (CNC Kitchen short)")}
INS_HOLE = 4.0          # printed hole for both (the makers' figure); 1.6 mm of wall round it at least


def joint_i(fid, p, axis, through, into, grip, length, head="csk", lid=False, step="", note="", kind="std", extra=None):
    """Type I joint: M3 machine screw into a brass heat-set insert melted into `into`, flush with the face at `grip`.
    For joints that are opened in service (owner, 2026-12-01: inserts are allowed where they earn their place)."""
    for t in through:
        cut(t, cyl(t, at(p, axis, -E), axis, V["m3_clear"], grip + E + 0.3, f"f{fid}_clr_{t}"))
    if head == "csk" and through:
        cut(through[0], countersink(through[0], p, axis, "M3", f"f{fid}_csk"))
    il = INSERTS[kind]["length"]
    assert length - grip >= 2.4, (fid, "screw reaches too little of its insert", length - grip)
    q = at(p, axis, grip)
    cut(into, cyl(into, q, axis, INS_HOLE, il + 0.8, f"f{fid}_insert_hole"))
    tail = length - grip + 0.8
    if tail > il + 0.8:
        cut(into, cyl(into, q, axis, 3.3, tail, f"f{fid}_tail"))
    b = "HW_ins_" + fid
    PROX[b] = lambda: (cyl(b, at(q, axis, 0.05), axis, INS_HOLE, il, b + "_blank", None)
                       + [g.cyl(b, *_cylargs(at(q, axis, -2 * E), axis, 3.0, il + 4 * E), b + "_bore", "cut")])
    COL[b] = "#b08d3c"
    if lid:
        LIDSET.append(b)
    screw(fid, p, axis, "M3", length, head, lid)
    FAST.append(dict(id=fid, type="I", size="M3", length=length, head=head, insert=INSERTS[kind]["name"], pos=[round(x, 2) for x in p],
                     axis=axis, through=list(through), into=into, engage=round(min(il, length - grip), 2), step=step, note=note))


def joint_n(fid, p, axis, through, nut_in, grip, length, slot_dir=None, slot_len=0.0, along=None, lid=False, step="", note=""):
    """Type N joint: countersunk M3 from p, DIN 934 hex nut held in `nut_in` at `grip`.

    slot_dir None: the nut drops into a pocket that is open toward the head side (the mating face closes it);
    `along` names the axis its corners point along (the pocket is longer that way).
    slot_dir given: the nut slides into a slot that opens along slot_dir; flats bear on the slot's side walls."""
    for t in through + [nut_in]:
        cut(t, cyl(t, at(p, axis, -E), axis, V["m3_clear"], length + E + 0.5, f"f{fid}_clr_{t}"))
    cut(through[0], countersink(through[0], p, axis, "M3", f"f{fid}_csk"))
    i, sg = AX[axis]
    q = at(p, axis, grip)
    hs, hc, hh, cl = V["nut_m3_s"] / 2, V["nut_m3_e"] / 2, V["nut_m3_h"], V["nut_slot_clr"]
    j = AX[slot_dir][0] if slot_dir else AX[along][0] if along else (i + 1) % 3      # the nut's corners point along j
    k = 3 - i - j
    lo, hi, nlo, nhi = [0.0] * 3, [0.0] * 3, [0.0] * 3, [0.0] * 3
    lo[k], hi[k], nlo[k], nhi[k] = q[k] - hs - cl, q[k] + hs + cl, q[k] - hs, q[k] + hs
    lo[j], hi[j], nlo[j], nhi[j] = q[j] - hc - cl, q[j] + hc + cl, q[j] - hc, q[j] + hc
    if slot_dir:
        a, b = q[i], q[i] + sg * (hh + 2 * cl)
        if AX[slot_dir][1] > 0:
            hi[j] += slot_len
        else:
            lo[j] -= slot_len
        n0 = q[i] + sg * cl
    else:
        a, b = q[i] - sg * E, q[i] + sg * (hh + 0.4)
        n0 = q[i] + sg * 0.1
    lo[i], hi[i] = min(a, b), max(a, b)
    nlo[i], nhi[i] = min(n0, n0 + sg * hh), max(n0, n0 + sg * hh)
    cut(nut_in, box(nut_in, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], f"f{fid}_nutseat"))
    nb = "HW_nut_" + fid
    PROX[nb] = lambda: (box(nb, nlo[0], nhi[0], nlo[1], nhi[1], nlo[2], nhi[2], nb + "_blank", None)
                        + [g.cyl(nb, *_cylargs(at(q, axis, -2 * E), axis, 3.0, hh + 0.5 + 4 * E), nb + "_bore", "cut")])
    COL[nb] = STEEL
    if lid:
        LIDSET.append(nb)
    screw(fid, p, axis, "M3", length, "csk", lid)
    assert length >= grip + hh, (fid, "screw too short for its nut")
    FAST.append(dict(id=fid, type="N", size="M3", length=length, head="csk", insert="DIN 934 M3 hex nut", pos=[round(x, 2) for x in p],
                     axis=axis, through=list(through), into=nut_in, engage=V["nut_m3_h"], step=step, note=note))
