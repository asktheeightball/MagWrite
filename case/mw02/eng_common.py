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
NEW, PROX = {}, {}          # new printed bodies / new proxy and hardware bodies: name -> function
DROP = set()                # generate bodies that no longer exist
LIDSET = []                 # new bodies that turn with the lid
COL = {}                    # body -> colour
FAST = []                   # fastener table rows (BOM, assembly, checks)
STEEL, BRASS, ALU, RUBBER = "#9aa0a6", "#b08d3c", "#c9ccd1", "#1c1c1e"

AX = {"+X": (0, 1), "-X": (0, -1), "+Y": (1, 1), "-Y": (1, -1), "+Z": (2, 1), "-Z": (2, -1)}
BASE_Z = (("base_plinth", 0.0, g.PLINTH_Z), ("base_stripe", g.PLINTH_Z, g.STRIPE_Z), ("base", g.STRIPE_Z, 999.0))


def join(body, cmds):
    JOIN.setdefault(body, []).extend(cmds if isinstance(cmds, list) else [cmds])


def cut(body, cmds):
    CUT.setdefault(body, []).extend(cmds if isinstance(cmds, list) else [cmds])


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


SIZES = {"M3": dict(d=3.0, clear="m3_clear", csk_d="m3_csk_d", csk_h="m3_csk_h", btn_d="m3_btn_d", btn_h="m3_btn_h",
                    ins_d="ins_m3_d", ins_hole="ins_m3_hole", ins_l="ins_m3_l"),
         "M2.5": dict(d=2.5, clear="m25_clear", csk_d=5.4, csk_h=1.5, btn_d=4.7, btn_h=1.4,
                      ins_d="ins_m25_d", ins_hole="ins_m25_hole", ins_l="ins_m25_l")}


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


def joint_a(fid, p, axis, through, into, grip, length, size="M3", head="csk", ins_l=None, lid=False, step="", note=""):
    """Type A joint: screw from p along axis, clearance through `through`, heat-set insert in `into` starting `grip` in."""
    s = SIZES[size]
    il = _v(ins_l or s["ins_l"])
    for t in through:
        cut(t, cyl(t, at(p, axis, -E), axis, _v(s["clear"]), grip + E + 0.3, f"f{fid}_clr_{t}"))
    if head == "csk" and through:
        cut(through[0], countersink(through[0], p, axis, size, f"f{fid}_csk"))
    q = at(p, axis, grip)
    cut(into, cyl(into, q, axis, _v(s["ins_hole"]), il + 1.0, f"f{fid}_inshole"))
    ib = "HW_ins_" + fid
    PROX[ib] = lambda: (cyl(ib, q, axis, _v(s["ins_d"]), il, ib + "_blank", None)
                        + [g.cyl(ib, *_cylargs(at(q, axis, -E), axis, s["d"], il + 2 * E), ib + "_bore", "cut")])
    COL[ib] = BRASS
    if lid:
        LIDSET.append(ib)
    screw(fid, p, axis, size, length, head, lid)
    FAST.append(dict(id=fid, type="A", size=size, length=length, head=head, insert=f"{size} x {il:g}", pos=[round(x, 2) for x in p],
                     axis=axis, through=list(through), into=into, engage=round(min(length - grip, il), 2), step=step, note=note))


def joint_b(fid, p, axis, through, nut_in, grip, length, slot_dir, slot_len, lid=False, step="", note=""):
    """Type B joint: countersunk M3 from p, square nut trapped in `nut_in` at `grip`; the nut slot opens along slot_dir."""
    s = SIZES["M3"]
    for t in through + [nut_in]:
        cut(t, cyl(t, at(p, axis, -E), axis, V["m3_clear"], length + E + 0.5, f"f{fid}_clr_{t}"))
    cut(through[0], countersink(through[0], p, axis, "M3", f"f{fid}_csk"))
    i, sg = AX[axis]
    q = at(p, axis, grip)
    hs, hh, cl = V["nut_m3_s"] / 2, V["nut_m3_h"], V["nut_slot_clr"]
    lo = [q[k] - hs - cl for k in range(3)]
    hi = [q[k] + hs + cl for k in range(3)]
    lo[i], hi[i] = min(q[i], q[i] + sg * (hh + 2 * cl)), max(q[i], q[i] + sg * (hh + 2 * cl))
    j, sj = AX[slot_dir]
    if sj > 0:
        hi[j] += slot_len
    else:
        lo[j] -= slot_len
    cut(nut_in, box(nut_in, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], f"f{fid}_nutslot"))
    nlo = [q[k] - hs for k in range(3)]
    nhi = [q[k] + hs for k in range(3)]
    nlo[i], nhi[i] = min(q[i] + sg * cl, q[i] + sg * (cl + hh)), max(q[i] + sg * cl, q[i] + sg * (cl + hh))
    nb = "HW_nut_" + fid
    PROX[nb] = lambda: (box(nb, nlo[0], nhi[0], nlo[1], nhi[1], nlo[2], nhi[2], nb + "_blank", None)
                        + [g.cyl(nb, *_cylargs(at(q, axis, -E), axis, 3.0, hh + 2 * cl + 2 * E), nb + "_bore", "cut")])
    COL[nb] = STEEL
    if lid:
        LIDSET.append(nb)
    screw(fid, p, axis, "M3", length, "csk", lid)
    FAST.append(dict(id=fid, type="B", size="M3", length=length, head="csk", insert="DIN 562 M3 nut", pos=[round(x, 2) for x in p],
                     axis=axis, through=list(through), into=nut_in, engage=V["nut_m3_h"], step=step, note=note))
