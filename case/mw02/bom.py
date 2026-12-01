#!/usr/bin/env python3
"""BOM.csv, written from the build itself: fasteners from scripts/meta.json, printed parts from PARTS.csv and manufacture.py.

  python bom.py      writes BOM.csv and prints the purchase summary

Three groups, as the work package asks: hardware the owner already has, things to buy, printed parts.
Owner rule (2026-11-30): the only mechanical hardware bought is M3 to M6 screws and nuts. Everything else on the
'buy' list is electrical (cables, the optional control electronics) or the power bank itself.
"""
import csv
import json
import os

import manufacture as man
from registry import V

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ["id", "group", "description", "qty", "specification", "material", "supplier_or_reference", "compatibility", "status", "assembly_step"]
STD = {"csk": "ISO 10642 (DIN 7991) hex socket countersunk", "btn": "ISO 7380 hex socket button head"}


def rows():
    meta = json.load(open(os.path.join(HERE, "scripts", "meta.json"), encoding="utf-8"))
    parts = list(csv.DictReader(open(os.path.join(HERE, "PARTS.csv"), encoding="utf-8")))
    assert {p["geometry_rev"] for p in parts} == {meta["geometry_rev"]}, "PARTS.csv is from another geometry revision"
    out = []

    def add(**kw):
        out.append({k: kw.get(k, "") for k in FIELDS})

    # ---- existing hardware
    own = [("E01", "Raspberry Pi 2 Model B", 1, "85 x 56 mm board; 40-pin header; DSI socket at the microSD end", "base bay, connectors native", "pi"),
           ("E02", "Waveshare 5inch DSI LCD, board Rev 2.2", 1, "800 x 480; PCB 121 x 76; four corner pillars on 113 x 68, M2.5", "its four M2.5 screws are used (E03)", "lcd"),
           ("E03", "M2.5 screws supplied with the LCD", 4, "M2.5 x 5 to 6, into the LCD's own pillars", "if the kit's screws are longer than 6 mm, add a washer or shorten", "lcd"),
           ("E04", "Epomaker TH40 keyboard, unmodified", 1, "258 x 97 x 35 mm nominal", "pocket and latch height provisional until measured", "keyboard"),
           ("E05", "TH40 2.4 GHz receiver", 1, "nano USB-A receiver", "sits in a native USB port behind the DATA shutter", "io"),
           ("E06", "HiBy R4", 1, "129.6 x 68.3 x 18.5 mm, 231 g", "insert_r4", "audio"),
           ("E07", "Snowsky Echo Mini", 1, "80 x 54.5 x 14.5 mm, 55 g", "insert_echo", "audio"),
           ("E08", "microSD card", 1, "any", "", "service")]
    for i, d, q, spec, comp, step in own:
        add(id=i, group="existing", description=d, qty=q, specification=spec, compatibility=comp, status="owned", assembly_step=step)

    # ---- screws and nuts, counted from the fastener table
    groups, nuts, steps = {}, {}, {}
    for f in meta["fasteners"]:
        if f["size"] == "M2.5" or f["type"] == "F":
            continue
        key = (f["size"], f["length"], f["head"])
        groups[key] = groups.get(key, 0) + 1
        steps.setdefault(key, set()).add(f.get("step") or "-")
        if f["type"] == "N":
            nk = "DIN 985 M5 nyloc nut" if f["size"] == "M5" else "DIN 934 M3 hex nut"
            nuts[nk] = nuts.get(nk, 0) + 1
    n = 0
    for (size, length, head), q in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2])):
        n += 1
        add(id=f"S{n:02d}", group="buy", description=f"{size} x {length:g} screw, {head}", qty=q, specification=STD[head] + ", steel, black oxide or zinc",
            material="steel", supplier_or_reference="any metric fastener supplier", compatibility="length is the length under the head (countersunk: overall)",
            status="to buy", assembly_step=", ".join(sorted(steps[(size, length, head)])))
    for k, q in sorted(nuts.items()):
        n += 1
        add(id=f"S{n:02d}", group="buy", description=k, qty=q, specification="standard metric, steel", material="steel",
            supplier_or_reference="any metric fastener supplier", status="to buy", assembly_step="see ASSEMBLY.md")

    # ---- other purchases: electrical, not mechanical
    buy = [("C01", "Display cable: 15-way 1.0 mm FFC, about 300 mm", 1, "same-side contacts predicted; sold as a Raspberry Pi camera / display cable 30 cm",
            "the panel's own 50 and 160 mm cables are too short; confirm contact side by dry fit", "required", "cables"),
           ("C02", "Internal power lead: USB-A plug to right-angle micro-USB plug, about 150 mm", 1, "5 V, 2 A rated", "USB-A end sits in the printed dock", "required", "power"),
           ("C03", "Short USB-A extension (socket to plug), 10 to 15 cm", 1, "5 V, 2 A rated", "socket end clips into the cartridge; not needed if the bank mates the dock directly", "required unless direct-mate", "power"),
           ("P01", "USB power bank", 1, "USB-A out, 5 V at 1.5 A or more; no low-current auto-off; at most %(l)s x %(w)s x %(t)s mm" % dict(l="125.9", w="64.5", t="21.4"),
            "not chosen; see OWNER_MEASUREMENTS.md", "to choose", "power"),
           ("X01", "EC11 rotary encoder with push switch, 15 mm shaft", 1, "12 x 12 mm body, M7 bushing", "optional: the strip works as a dummy without it", "optional", "controls"),
           ("X02", "6 x 6 mm tact switch, 5.0 mm high", 4, "through-hole", "optional", "optional", "controls"),
           ("X03", "3 mm LED and 1 kOhm resistor", 1, "any colour", "optional", "optional", "controls"),
           ("X04", "Perfboard about 22 x 78 mm", 1, "1.6 mm, two 3.2 mm holes", "optional", "optional", "controls"),
           ("X05", "Auxiliary cable: 15-way 1.0 mm FFC, 250 mm", 1, "same-side contacts; the route is 203 mm", "optional; only with the control electronics", "optional", "controls"),
           ("X06", "15-way 1.0 mm FFC to 2.54 mm breakout board", 2, "about 21 x 32 mm", "optional; one in the strip cavity, one under the name plate", "optional", "controls"),
           ("X07", "Hook-up wire, 10 lengths of about 120 mm", 1, "26 to 30 AWG", "optional; breakout to the Pi's header", "optional", "controls"),
           ("F01", "Printer filament, 1.75 mm, 145 mm length", 1, "PETG", "the audio door's hinge pin: cut from the spool", "from stock", "audio")]
    for i, d, q, spec, comp, status, step in buy:
        add(id=i, group="buy", description=d, qty=q, specification=spec, compatibility=comp, status=status, assembly_step=step)

    # ---- printed parts
    grams = {}
    for p in parts:
        if p["category"] == "printed":
            grams[p["logical_part"]] = grams.get(p["logical_part"], 0.0) + float(p["mass_g"])
    for pid, (names, up, yaw, colour, sup, note) in man.PARTS.items():
        m = sum(grams.get(nm, 0.0) for nm in names)
        if pid in man.SPLIT:
            m /= 2
        mat = "TPU 95A or PETG" if pid.startswith("foot") else "PETG, translucent" if pid == "door_window" else "PETG"
        add(id="PR_" + pid, group="printed", description=pid.replace("_", " "), qty=1,
            specification=f"prints with model {up} up" + (f", turned {yaw} deg on the plate" if yaw else "") + f"; supports: {sup}",
            material=f"{mat}, {colour}", supplier_or_reference=f"manufacturing/print/{pid}.stl", compatibility=note,
            status=f"about {m:.0f} g (estimate until sliced)", assembly_step="see ASSEMBLY.md")
    return out


if __name__ == "__main__":
    r = rows()
    with open(os.path.join(HERE, "BOM.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(r)
    by = {}
    for x in r:
        by[x["group"]] = by.get(x["group"], 0) + 1
    print("BOM.csv:", len(r), "lines", by)
    for x in r:
        if x["id"].startswith("S"):
            print(f"  {x['qty']:3} x {x['description']}")
