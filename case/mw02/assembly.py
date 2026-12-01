#!/usr/bin/env python3
"""Merge the Option 3 bodies (generate.py) with the engineering modules (eng_*.py) into one build.

  python assembly.py            writes scripts/full.json and scripts/meta.json
  python assembly.py a b c      writes scripts/group.json with only the named bodies (for a quick trial build)

The build is run through the SolidCraft MCP server (batch {path: scripts/full.json}).
geometry_rev is the hash of the command script: every export, measurement and check records it.
"""
import fnmatch
import hashlib
import importlib
import json
import os
import sys

import eng_common as ec
import generate as g

MODULES = ["eng_hinge", "eng_cable", "eng_stab", "eng_struct", "eng_door", "eng_bay", "eng_lcd", "eng_ctrl", "eng_dock", "eng_io", "eng_power"]          # extended as each mechanism is engineered
for _m in MODULES:
    importlib.import_module(_m).build()

LAYERS = {"base": ["base_plinth", "base_stripe", "base"]}
HW_COL = {"HW_": ec.STEEL}


def printed():
    """name -> function, in build order: generate's bodies that survive, then the new ones."""
    out = {k: f for k, f in g.PRINTED.items() if k not in ec.DROP}
    out.update(ec.NEW)
    return out


def proxies():
    out = {k: f for k, f in g.PROXIES.items() if k not in ec.DROP}
    out.update(ec.PROX)
    return out


def body_cmds(key, fn):
    c = list(fn())
    for b in LAYERS.get(key, [key]):
        c += ec.PRE.get(b, [])
    for b in LAYERS.get(key, [key]):
        c += ec.JOIN.get(b, [])
    for b in LAYERS.get(key, [key]):
        c += ec.CUT.get(b, [])
    return c


def names(key):
    return g.names_of(key) if key in g.PRINTED or key in g.PROXIES else [key]


def all_bodies():
    out = []
    for k in list(printed()) + list(proxies()):
        out += names(k)
    return out


def lid_bodies():
    return [b for b in g.LID if b in all_bodies()] + [b for b in ec.LIDSET if b not in g.LID]


def colours():
    col = {b: c for b, c in g.COLOURS.items() if b in all_bodies()}
    col.update(ec.COL)
    return col


def category(body):
    return "proxy" if body.startswith("PROXY_") else "hardware" if body.startswith("HW_") else "printed"


def build_cmds(only=None):
    cmds = []
    for k, f in list(printed().items()) + list(proxies().items()):
        if only is None or k in only:
            cmds += body_cmds(k, f)
    by_col = {}
    present = all_bodies() if only is None else [b for k in only for b in names(k)]
    for b, col in colours().items():
        if b in present:
            by_col.setdefault((col, 0.45 if b in ("audio_door", "door_window") else 1.0), []).append(b)
    for (col, op), bodies in by_col.items():
        cmds.append(g.C("appearance.assign", bodies=bodies, color=col, opacity=op))
    return cmds


def geometry_rev(cmds):
    """Hash of the commands that make geometry. Colours (appearance.assign) are left out: repainting is not a new revision."""
    geo = [c for c in cmds if c["command"] != "appearance.assign"]
    return hashlib.sha1(json.dumps(geo, sort_keys=True).encode()).hexdigest()[:10]


def check_unknown_targets():
    """Every JOIN/CUT must name a body that is actually built."""
    known = set(all_bodies()) | {"base_plinth", "base_stripe"}
    bad = sorted(b for b in list(ec.PRE) + list(ec.JOIN) + list(ec.CUT) if b not in known)
    assert not bad, f"features target bodies that are not built: {bad}"


if __name__ == "__main__":
    check_unknown_targets()
    only = sys.argv[1:] or None
    if only:                                   # names or wildcards, e.g.  base "HW_*tray*";  --lid = everything that turns with the lid
        keys = list(printed()) + list(proxies())
        lid = set(lid_bodies()) if "--lid" in only else set()
        only = [k for k in keys if any(fnmatch.fnmatch(k, pat) for pat in only) or (lid and any(n in lid for n in names(k)))]
    cmds = build_cmds(only)
    os.makedirs(os.path.join(g.HERE, "scripts"), exist_ok=True)
    name = "group" if only else "full"
    g.write(name, cmds)
    if not only:
        meta = dict(geometry_rev=geometry_rev(cmds), features=len(cmds), open_angle=g.V["open_angle"], bodies=all_bodies(), lid=lid_bodies(),
                    category={b: category(b) for b in all_bodies()}, fasteners=ec.FAST)
        json.dump(meta, open(os.path.join(g.HERE, "scripts", "meta.json"), "w", encoding="utf-8"), indent=1)
        print("geometry_rev", meta["geometry_rev"], "| features", len(cmds), "| bodies", len(meta["bodies"]),
              "| fasteners", len(ec.FAST))
    else:
        print("group", only, "| features", len(cmds))
