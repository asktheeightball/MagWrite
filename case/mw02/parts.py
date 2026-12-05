#!/usr/bin/env python3
"""PARTS.csv straight from the kernel: one row per body of the built assembly, nothing transcribed by hand.

  python parts.py        reads evidence/raw/measure_closed.json (the reply to `measure {}` on the closed build)

Mass of each body, in order of preference:
  proxy     the registry's mass for that bought device
  hardware  kernel volume x handbook density of its material (steel, brass, aluminium, rubber)
  printed   kernel volume x rho_print  (an ESTIMATE of walls + infill; replaced by slicer weights when they exist)
The file carries geometry_rev; analysis.py refuses a PARTS.csv from another revision.
"""
import csv
import json
import os
import re

from registry import V

HERE = os.path.dirname(os.path.abspath(__file__))
DENSITY = {"steel": 7.85, "petg": 1.27}     # g/cm3, handbook values
NUT_MASS = {"HW_nut_": (0.38, "DIN 934 M3 nut, handbook"), "HW_hinge_nut_": (1.3, "DIN 985 M5 nyloc nut, handbook")}
PROXY_MASS = {"PROXY_th40": "kb_mass", "PROXY_pi2b": "pi_mass", "PROXY_lcd": "lcd_mass", "PROXY_hiby_r4": "r4_mass",
              "PROXY_echo_mini": "echo_mass", "PROXY_power_bank": "bank_mass"}
# small bought parts with no registry row: (grams, why)
PROXY_FIXED = {"PROXY_microsd": (0.3, "typical"), "PROXY_nano_receiver": (2.0, "typical"), "PROXY_ra_microusb": (8.0, "plug and 150 mm lead, typical"),
               "PROXY_encoder": (4.0, "typical"), "PROXY_ctrl_board": (5.0, "perfboard, estimated"), "PROXY_led": (0.2, "typical"),
               "PROXY_aux_breakout_lid": (3.0, "typical"), "PROXY_aux_breakout_base": (3.0, "typical"),
               "PROXY_usb_a_fixed": (12.0, "plug and lead, typical"),
               "PROXY_usb_a_socket": (10.0, "socket and lead, typical"),
               "PROXY_ffc_base": (2.0, "both cables' base-side runs, typical for 15-way FFC"), "PROXY_ffc_lid": (1.5, "display cable in the lid, typical"),
               "PROXY_ffc_aux_lid": (1.0, "auxiliary cable in the lid, typical")}
CONFIG = [  # (pattern, configuration it belongs to); everything else is in every configuration
    (r"^(insert_r4|PROXY_hiby_r4)$", "player:r4"),
    (r"^(insert_echo|PROXY_echo_mini)$", "player:echo"),
    (r"^PROXY_plug_", "cables:connected"),
    (r"^PROXY_ffc_flex_(\d+)$", "lid_angle"),
]


def material(body):
    return "petg" if body == "HW_door_pin" else "steel"      # the door pin is a length of filament


def config_of(body):
    for pat, cfg in CONFIG:
        m = re.match(pat, body)
        if m:
            return cfg + (":" + m.group(1) if cfg == "lid_angle" else "")
    return "all"


def mass(body, vol):
    if body in PROXY_MASS:
        return V[PROXY_MASS[body]], "registry " + PROXY_MASS[body]
    if body in PROXY_FIXED:
        return PROXY_FIXED[body][0], PROXY_FIXED[body][1]
    if body.startswith("PROXY_tact"):
        return 0.25, "typical"
    if body.startswith("PROXY_"):
        return 0.0, ("flexing cable span at one lid angle: its mass is in the fixed runs" if "ffc_flex" in body else
                     "plug of a cable that is not part of the machine" if "plug" in body else "NO MASS: add one")
    for prefix, (grams, why) in NUT_MASS.items():          # nuts are drawn as their bounding box: use the handbook mass
        if body.startswith(prefix) and not body.startswith("HW_nut_clasp"):
            return grams, why
    if body.startswith("HW_"):
        m = material(body)
        return vol / 1000.0 * DENSITY[m], f"volume x {m} {DENSITY[m]}"
    if body in ("door_window",):
        return vol / 1000.0 * DENSITY["petg"], "volume x PETG 1.27 (printed solid)"
    return vol / 1000.0 * V["rho_print"], "volume x rho_print (ESTIMATE)"


def main():
    meta = json.load(open(os.path.join(HERE, "scripts", "meta.json"), encoding="utf-8"))
    raw = json.load(open(os.path.join(HERE, "evidence", "raw", "measure_closed.json"), encoding="utf-8"))
    assert raw["geometry_rev"] == meta["geometry_rev"], "measure_closed.json is from another geometry revision"
    reply = raw["reply"]
    bodies = reply.get("bodies") or next(r["bodies"] for r in reply["results"] if isinstance(r, dict) and "bodies" in r)
    lid = set(meta["lid"])
    rows, missing_mass = [], []
    for b in bodies:
        n = b["name"]
        logical = re.sub(r" \(\d+\)'*$", "", n)
        m, src = mass(n, b["volume_mm3"])
        if src.startswith("NO MASS"):
            missing_mass.append(n)
        c, lo, hi = b["center_of_mass"], b["bbox"]["min"], b["bbox"]["max"]
        rows.append(dict(body=n, logical_part=logical, category=meta["category"].get(logical, "printed"), assembly="lid" if logical in lid else "base",
                         configuration=config_of(n), qty=1, geometry_rev=meta["geometry_rev"], volume_mm3=round(b["volume_mm3"], 2),
                         cx=round(c[0], 3), cy=round(c[1], 3), cz=round(c[2], 3),
                         min_x=round(lo[0], 2), min_y=round(lo[1], 2), min_z=round(lo[2], 2), max_x=round(hi[0], 2), max_y=round(hi[1], 2),
                         max_z=round(hi[2], 2), mass_g=round(m, 2), mass_source=src, closed=b.get("closed", True)))
    assert not missing_mass, f"bodies with no mass rule: {missing_mass}"
    got = {r["logical_part"] for r in rows}
    want = set(meta["bodies"])
    assert got == want, f"missing {sorted(want - got)}; unexpected {sorted(got - want)}"
    with open(os.path.join(HERE, "PARTS.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    by = {}
    for r in rows:
        by[r["category"]] = by.get(r["category"], 0) + 1
    print(f"PARTS.csv: {len(rows)} bodies, geometry_rev {meta['geometry_rev']}, {by}")


if __name__ == "__main__":
    main()
