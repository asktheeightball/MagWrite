#!/usr/bin/env python3
"""BOM.csv, written from the build itself: fasteners from scripts/meta.json, printed parts from PARTS.csv and manufacture.py.

  python bom.py      writes BOM.csv and prints the purchase summary

Three groups, as the work package asks: hardware the owner already has, things to buy, printed parts.
Owner rule (2026-12-02): simple, and built from what is already in the owner's inventory (PartPicker). Three kinds of
countersunk or cap screw, four black button-head screws from the owned kit, no inserts, no perfboard, no breakout boards.
The 'buy' group is kept as the name for hardware that is not printed; its status column says what is already owned.
"""
import csv
import json
import os

import assembly  # noqa: F401  (fills the module tables)
import eng_cable as cab
import eng_power
import manufacture as man
from registry import V

HERE = os.path.dirname(os.path.abspath(__file__))
MAXB = eng_power.MAX_BANK
FIELDS = ["id", "group", "description", "qty", "specification", "material", "supplier_or_reference", "compatibility", "status", "assembly_step"]
STD = {"csk": "ISO 10642 (DIN 7991) hex socket countersunk", "btn": "ISO 7380 hex socket button head", "cap": "DIN 912 hex socket cap"}
# where each fastener comes from in the owner's inventory (PartPicker HW ids; checked 2026-12-02)
OWNED = {"M3 heat-set insert, about 5.7 long and 4.6 outside (owner's kit HW-162, to be measured)": "owned: HW-162 kit (measure one first)",
         ("M3", 10.0, "csk"): "owned: HW-272 (6 packs; count the pieces)", ("M3", 16.0, "csk"): "owned: HW-273 (20)",
         ("M3", 16.0, "btn"): "owned: black screw kit HW-164", ("M3", 8.0, "btn"): "owned: black screw kit HW-164",
         ("M5", 25.0, "cap"): "owned: HW-271 (10)", "M5 flange nut": "owned: HW-274 (5)", "DIN 934 M3 hex nut": "owned: HW-275 (20)"}


def rows():
    meta = json.load(open(os.path.join(HERE, "scripts", "meta.json"), encoding="utf-8"))
    parts = list(csv.DictReader(open(os.path.join(HERE, "PARTS.csv"), encoding="utf-8")))
    assert {p["geometry_rev"] for p in parts} == {meta["geometry_rev"]}, "PARTS.csv is from another geometry revision"
    out = []

    def add(**kw):
        out.append({k: kw.get(k, "") for k in FIELDS})

    # ---- existing hardware
    own = [("E01", "Raspberry Pi 2 Model B", 1, "85 x 56 mm board; 40-pin header; DSI socket at the microSD end", "base bay, connectors native", "pi"),
           ("E02", "Waveshare 5inch DSI LCD, board Rev 2.2", 1, "800 x 480; PCB 121 x 76; four corner pillars on 113 x 68, M2.5", "stands on four printed posts; its M2.5 screws are not used", "lcd"),
           ("E04", "Epomaker TH40 keyboard, unmodified", 1, "about 260 x 101 x 41 mm as measured by the owner (published 258 x 97 x 35)", "pocket and latch height provisional until measured", "keyboard"),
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
            nk = "M5 flange nut" if f["size"] == "M5" else "DIN 934 M3 hex nut"
            nuts[nk] = nuts.get(nk, 0) + 1
        elif f["type"] == "I":
            nuts[f["insert"]] = nuts.get(f["insert"], 0) + 1
    n = 0
    for (size, length, head), q in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2])):
        n += 1
        add(id=f"S{n:02d}", group="buy", description=f"{size} x {length:g} screw, {head}", qty=q, specification=STD[head] + ", steel, black oxide or zinc",
            material="steel", supplier_or_reference="any metric fastener supplier", compatibility="length is the length under the head (countersunk: overall)",
            status=OWNED.get((size, length, head), "to buy"), assembly_step=", ".join(sorted(steps[(size, length, head)])))
    for k, q in sorted(nuts.items()):
        n += 1
        add(id=f"S{n:02d}", group="buy", description=k, qty=q, specification="brass, printed hole 4.0 mm" if "insert" in k else "standard metric, steel", material="brass" if "insert" in k else "steel",
            supplier_or_reference="any metric fastener supplier", status=OWNED.get(k, "to buy"), assembly_step="see docs/BUILD_GUIDE.md")

    # ---- other purchases: electrical, not mechanical
    buy = [("C01", "Display cable: 15-way 1.0 mm FFC (Raspberry Pi camera / display cable), 60 cm", 1, "the route needs about 300 mm; the spare length folds flat under the name plate",
            "confirm the contact side by dry fit before closing anything", "owned: HW-270 (2)", "cables"),
           ("C02", "Bank lead: the bank's output plug (USB-A or USB-C, to suit the bank) to a right-angle micro-USB plug, 200 to 250 mm", 1, "5 V, 2 A rated; thin and flexible",
            "plugged by hand at the bank's outer end; runs along the tray's rear wall to the Pi's power socket", "required", "power"),
           ("P01", "USB power bank", 1, "5 V at 1.5 A or more; must not switch off at the Pi's idle current; at most %(l)s x %(w)s x %(t)s mm with the lead beside it" % MAXB,
            "not chosen; placeholder is the Nitecore NB10000 class (122 x 59 x 10.6). See OWNER_MEASUREMENTS.md item P and TESTS.md row 11", "to choose", "power"),
           ("X01", "Rotary encoder with push switch (EC11 type)", 1, "drawn for a bare EC11: 12 x 12 mm body, threaded M7 bushing, 15 mm D-shaft",
            "the module bought (DFRobot SEN0235) is not measured yet: board size, bushing and shaft decide whether it fits as drawn", "owned: HW-269 (to measure), or the loose encoder HW-034", "controls"),
           ("X02", "6 x 6 x 9 mm tact switch", 4, "through-hole; legs go through the slots of the printed switch tray", "", "owned: HW-036 (50)", "controls"),
           ("X03", "3 mm LED and a resistor of about 1 kOhm", 1, "any colour", "pushed into the tube on the switch tray from the front", "owned: LED kit HW-050; resistor kit HW-188 (values to check)", "controls"),
           ("X07", "Control wires: 10 jumper wires, each about %d mm, one end a female header socket" % cab.lengths()["auxiliary"]["cable_to_buy"], 1,
            "at most 1.5 mm thick each; they lie side by side on the display cable through the hinge",
            "soldered to the switches, LED and encoder; pushed onto the Pi's header pins", "owned: jumper wires HW-084 / HW-086, hook-up wire HW-082; lengths to check", "controls"),
           ("F01", "Printer filament, 1.75 mm, 145 mm length", 1, "PETG if you have any (a PLA pin goes brittle), else PLA", "the audio door's hinge pin: cut from the spool", "from stock", "audio")]
    for i, d, q, spec, comp, status, step in buy:
        add(id=i, group="buy", description=d, qty=q, specification=spec, compatibility=comp, status=status, assembly_step=step)

    # ---- printed parts: the slicer's filament weight (with supports) where this revision has been sliced, else the estimate
    grams, vol = {}, {}
    for p in parts:
        if p["category"] == "printed":
            grams[p["logical_part"]] = grams.get(p["logical_part"], 0.0) + float(p["mass_g"])
            vol[p["logical_part"]] = vol.get(p["logical_part"], 0.0) + float(p["volume_mm3"])
    sl_p = os.path.join(HERE, "manufacturing", "slicer_results.json")
    sl = json.load(open(sl_p, encoding="utf-8")) if os.path.exists(sl_p) else {}
    sliced = sl.get("parts", {}) if sl.get("geometry_rev") == meta["geometry_rev"] else {}
    by_colour = {}

    def colour_of(pid, colour, g):
        if pid in man.SPLIT:                        # one part, three colours by height: split by the kernel's volumes
            tot = vol["base"] + vol["base_plinth"] + vol["base_stripe"]
            for c, b in (("ivory", "base_plinth"), ("orange", "base_stripe"), ("ivory", "base")):
                by_colour[c] = by_colour.get(c, 0.0) + g * vol[b] / tot
        else:
            by_colour[colour] = by_colour.get(colour, 0.0) + g

    def printed(pid, up, yaw, colour, sup, note, estimate, optional=False):
        s = sliced.get(pid)
        if s and s.get("ok"):
            status = f"{s['grams']:.1f} g of filament with supports, {s['time']} (Bambu Studio)"
            colour_of(pid, colour, s["grams"])
        else:
            status = (f"about {estimate:.0f} g (estimate; not sliced on this revision)" if estimate is not None else "not sliced on this revision")
            if estimate is not None:
                colour_of(pid, colour, estimate)
        mat = "TPU 95A or PLA" if pid.startswith("foot") else "PLA, translucent" if pid == "audio_door" else "PETG"
        add(id="PR_" + pid, group="printed (optional)" if optional else "printed", description=pid.replace("_", " "), qty=1,
            specification=f"prints with model {up} up" + (f", turned {yaw} deg on the plate" if yaw else "") + f"; supports: {sup}",
            material=f"{mat}, {colour}", supplier_or_reference=f"manufacturing/print/{pid}.stl", compatibility=note, status=status, assembly_step="see ASSEMBLY.md")

    for pid, (names, up, yaw, colour, sup, note) in man.PARTS.items():
        m = sum(grams.get(nm, 0.0) for nm in names)
        printed(pid, up, yaw, colour, sup, note, m / 2 if pid in man.SPLIT else m)
    n_main = dict(by_colour)
    for pid, (up, yaw, colour, sup, note) in man.OPTIONAL.items():
        printed(pid, up, yaw, colour, sup, note, None, optional=True)
    spare = 2 * (sliced.get("hinge_pawl_l", {}).get("grams") or 1.2)
    for c, g in sorted(n_main.items(), key=lambda kv: -kv[1]):
        add(id="FIL_" + c.split()[-1], group="buy", description=f"{'PETG' if c.split()[-1] in ('ivory', 'orange') else 'PLA'} filament, {c}", qty=1,
            specification=f"{g:.0f} g in the parts and their supports" + (f", plus about {spare:.0f} g for two spare pawls" if c == "ivory" else ""),
            material="PLA (TPU 95A for the four feet if available)" if c == "black" else "PETG" if c.split()[-1] in ("ivory", "orange") else "PLA", supplier_or_reference="PRINTING.md",
            compatibility="allow for the three test pieces (manufacturing/coupons) and failed prints on top", status="from stock or to buy", assembly_step="printing")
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
