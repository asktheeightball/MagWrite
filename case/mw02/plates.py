#!/usr/bin/env python3
"""One Bambu Studio project with every printed part on colour-pure plates, sliced: manufacturing/MW02_all_plates.3mf.

  python plates.py [--keep-work]

Reads manufacturing/print/<id>.stl and manufacture.PARTS, writes the project and manufacturing/PLATES.md (the plate
table, read back from the finished file). Profiles, printer, overrides and the stripe heights come from slice.py.

How it is done, with Bambu Studio 02.09.02.62 from the command line (three runs of it):
1. Layout. All STLs, --arrange 1 and --allow-multicolor-oneplate=0 (the "=0" form is the one it takes): the arranger
   then never puts two filaments on one plate. Two things are dressed up for this run only:
   - The base halves change filament by LAYER for their stripe, and that change is for the whole plate, so they may
     only share a plate with parts that end below the stripe. Those parts and the base halves are a fifth filament here.
   - The arranger leaves 2 mm between parts, and supports stick out further than that (the base plate then ends with
     -101, a G-code conflict). Switching supports on for the run costs 12 mm around EVERY part and two more plates. So
     a part that prints with supports goes in as a copy with a thin slab under it, PAD wider than the part all round.
2. Project. The real STLs with their real filaments, arranged any way (this run only makes the container). Then every
   object is given the place it has in the layout, the plates are rebuilt in order (ivory with the biggest shell
   first, orange, amber, black), each object gets its own support / infill settings in Metadata/model_settings.config
   and the filament changes go into Metadata/custom_gcode_per_layer.xml. Old pictures and G-code are left out.
   The prime tower is switched off for the project: no plate mixes filaments within a layer, and the arranger, which
   sees one filament per plate, leaves no room for a tower (with it on, the base plates end with -101, a G-code
   conflict between tower and parts). The two changes per base plate are flushed in the printer's chute as always.
3. Validate. Bambu Studio slices that file as its only input and exports the project again. That export is the
   deliverable. It is read back and checked: every part once, on a plate, nothing outside, one filament per plate
   (two on the base plates), not tipped, per-object settings present, the stripe at the right layers in the G-code.
"""
import copy
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

import slice as S
from manufacture import PARTS, S_PLATE

MAN = os.path.join(S.HERE, "manufacturing")
SRC = os.path.join(MAN, "print")
OUT = os.path.join(MAN, "MW02_all_plates.3mf")
TABLE = os.path.join(MAN, "PLATES.md")
FILAMENTS = (("ivory", "#E4D9BD"), ("orange", "#D2601A"), ("translucent amber", "#C8741C"), ("black", "#101010"))   # project filaments 1 to 4
STRIPE = 2                                  # the filament of the base's stripe
ARRANGE_ONLY = 5                            # stand-in filament that keeps the stripe plates apart while arranging
PAD = 5.0                                   # mm kept clear around a part that prints with supports
NO_TOWER = {"enable_prime_tower": "0"}      # see the module text
STRIDE = 256.0 * 1.2                        # Bambu Studio's plate grid: plate i is at (column, -row) * STRIDE


def filament_of(pid):
    colour = PARTS[pid][3]
    return 1 if pid in S.COLOUR_PARTS else [c for c, _hex in FILAMENTS].index(colour) + 1


def object_settings(pid):
    """What differs per part, with the keys slice.OVERRIDES uses. The project's process has the 'every part' keys."""
    out = dict(S.OVERRIDES["supports " + PARTS[pid][4]])
    out.update(S.OVERRIDES.get(pid, {}))
    return out


def origin(i, n):
    cols = math.ceil(math.sqrt(n) - 1e-9)
    return (i % cols) * STRIDE, -(i // cols) * STRIDE


def studio(work, name, inputs, filaments=0, extra=()):
    """Run Bambu Studio; with filaments > 0 the inputs are (STLs, their filaments) and the profiles are loaded, otherwise a project."""
    cmd = [S.EXE]
    if filaments:
        inputs, slots = inputs
        cmd += ["--orient", "0", "--arrange", "1", "--allow-multicolor-oneplate=0", "--curr-bed-type", S.BED_TYPE,
                "--load-settings", os.path.join(work, "machine.json") + ";" + os.path.join(work, "process.json"),
                "--load-filaments", ";".join([os.path.join(work, "filament.json")] * filaments),
                "--load-filament-ids", ",".join(str(s) for s in slots),
                "--filament-colour", ";".join(([h for _c, h in FILAMENTS] + [FILAMENTS[0][1]])[:filaments])]
    cmd += list(extra) + ["--debug", "2", "--outputdir", work, "--export-3mf", name] + inputs
    for f in ("result.json", name):
        if os.path.exists(os.path.join(work, f)):
            os.remove(os.path.join(work, f))
    code, _console, took = S.run(cmd, work, 3600)
    result = S.load(os.path.join(work, "result.json")) or {}
    if code != 0 or result.get("return_code", 0) != 0 or not os.path.isfile(os.path.join(work, name)):
        raise SystemExit("Bambu Studio failed (%s, %s): %s\n%s" % (code, result.get("return_code"), result.get("error_string"), subprocess.list2cmdline(cmd)))
    print("  %s in %.0f s" % (name, took))
    return cmd, result


def meta(el, key, value=None):
    """Read, or with a value set (adding it if need be), a <metadata key= value=/> child."""
    for m in el.findall("metadata"):
        if m.get("key") == key:
            if value is not None:
                m.set("value", value)
            return m.get("value")
    if value is not None:
        m = ET.Element("metadata", {"key": key, "value": value})
        m.tail = "\n    "
        el.insert(sum(1 for c in el if c.tag == "metadata" and c.get("key")), m)
    return value


def read_project(path):
    """(plates, objects) of a project. plates: [{objects: [ids], info: slice_info plate or None}]; objects: id -> facts."""
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        cfg = ET.fromstring(z.read("Metadata/model_settings.config"))
        items = re.findall(r'<item objectid="(\d+)"[^>]*?transform="([^"]+)"', z.read("3D/3dmodel.model").decode("utf-8"))
        info = ET.fromstring(z.read("Metadata/slice_info.config")) if "Metadata/slice_info.config" in names else None
        custom = z.read("Metadata/custom_gcode_per_layer.xml").decode("utf-8") if "Metadata/custom_gcode_per_layer.xml" in names else ""
    objects = {}
    for o in cfg.findall("object"):
        objects[o.get("id")] = {"id": meta(o, "name")[:-4], "extruder": int(meta(o, "extruder")), "plates": [],
                                "settings": {m.get("key"): m.get("value") for m in o.findall("metadata") if m.get("key") not in (None, "name", "extruder")}}
    for oid, t in items:
        objects[oid].setdefault("transforms", []).append([float(v) for v in t.split()])
    plates = []
    for n, p in enumerate(cfg.findall("plate"), 1):
        if int(meta(p, "plater_id")) != n:
            raise SystemExit("%s: plates are not numbered in order" % path)
        ids = [meta(i, "object_id") for i in p.findall("model_instance")]
        for oid in ids:
            objects[oid]["plates"].append(n)
        plates.append({"objects": ids, "info": None, "custom": []})
    for p in info.findall("plate") if info is not None else []:
        plates[int(meta(p, "index")) - 1]["info"] = p
    for n, layers in re.findall(r'<plate_info id="(\d+)"\s*/>(.*?)</plate>', custom, re.S):
        plates[int(n) - 1]["custom"] = [(float(z), int(e)) for z, e in re.findall(r'<layer top_z="([\d.]+)" type="2" extruder="(\d+)"', layers)]
    return plates, objects


def stripe_layers(stock):
    """[(top of the first layer in the new filament, filament)]: orange above 6 mm, ivory again above 8 mm."""
    cc = S.colour_change(stock)
    if cc["adaptive_layer_height"] or not all(h["on_layer_boundary"] for h in cc["heights"]):
        raise SystemExit("the stripe heights %s are not layer boundaries of %s" % (S.COLOUR_Z, S.PROCESS))
    return [(round(h["z"] + cc["layer_height"], 4), f) for h, f in zip(cc["heights"], (STRIPE, 1))]


def padded(pid, folder):
    """A copy of the part's STL with a slab one layer thick under it, PAD wider all round: what the arranger is shown."""
    data = open(os.path.join(SRC, pid + ".stl"), "rb").read()
    v = [t[3:12] for t in struct.iter_unpack("<12fH", data[84:])]
    lo = [min(min(t[i::3]) for t in v) for i in range(3)]
    hi = [max(max(t[i::3]) for t in v) for i in range(3)]
    c = [(x, y, z) for z in (lo[2], lo[2] + 0.2) for y in (lo[1] - PAD, hi[1] + PAD) for x in (lo[0] - PAD, hi[0] + PAD)]
    faces = ((0, 2, 1), (1, 2, 3), (4, 5, 6), (5, 7, 6), (0, 1, 4), (1, 5, 4), (2, 6, 3), (3, 6, 7), (0, 4, 2), (2, 4, 6), (1, 3, 5), (3, 7, 5))
    path = os.path.join(folder, pid + ".stl")
    with open(path, "wb") as fh:
        fh.write(data[:80] + struct.pack("<I", len(v) + 12) + data[84:])
        for f in faces:
            fh.write(struct.pack("<12fH", 0, 0, 0, *c[f[0]], *c[f[1]], *c[f[2]], 0))
    return path


def rewrite(layout, container, target, stock):
    """Step 2 of the module text: the container's objects at the layout's places, as the project that is to be validated."""
    lay_plates, lay = read_project(layout)
    plates, objects = read_project(container)
    by_id = {o["id"]: oid for oid, o in objects.items()}
    where = {o["id"]: o for o in lay.values()}
    if sorted(by_id) != sorted(where) or any(len(o["plates"]) != 1 for o in where.values()):
        raise SystemExit("the arranger left parts off the plates: %s" % sorted(p for p, o in where.items() if len(o["plates"]) != 1))
    size = {p: S.stl_facts(os.path.join(SRC, p + ".stl"))[0] for p in by_id}
    groups = [[lay[o]["id"] for o in p["objects"]] for p in lay_plates]

    def rank(i):                            # ivory first with the biggest shell first, then orange, amber, black
        return (min(filament_of(p) for p in groups[i]), -max(size[p][0] * size[p][1] * size[p][2] for p in groups[i]), i)
    order = sorted((i for i in range(len(groups)) if groups[i]), key=rank)
    place = {}
    for new, old in enumerate(order):
        (ax, ay), (bx, by) = origin(old, len(groups)), origin(new, len(order))
        for pid in groups[old]:
            t = list(where[pid]["transforms"][0])
            t[9], t[10] = t[9] - ax + bx, t[10] - ay + by
            place[by_id[pid]] = " ".join("%.9g" % v for v in t)

    def move(m):
        return m.group(0).replace(m.group(2), place[m.group(1)])

    changes = stripe_layers(stock)
    custom = ['<?xml version="1.0" encoding="utf-8"?>', "<custom_gcodes_per_layer>"]
    with zipfile.ZipFile(container) as z, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as out:
        cfg = ET.fromstring(z.read("Metadata/model_settings.config"))
        for o in cfg.findall("object"):
            pid = objects[o.get("id")]["id"]
            for k, v in object_settings(pid).items():
                meta(o, k, v)
            meta(o, "extruder", str(filament_of(pid)))
        old_plates = cfg.findall("plate")
        at = list(cfg).index(old_plates[0])
        instance = {meta(i, "object_id"): i for p in old_plates for i in p.findall("model_instance")}
        for p in old_plates:
            cfg.remove(p)
            for i in p.findall("model_instance"):
                p.remove(i)
        for new, old in enumerate(order, 1):
            p = copy.deepcopy(old_plates[0])
            meta(p, "plater_id", str(new))
            for key, name in (("gcode_file", ""), ("thumbnail_file", "Metadata/plate_%d.png"), ("thumbnail_no_light_file", "Metadata/plate_no_light_%d.png"),
                              ("top_file", "Metadata/top_%d.png"), ("pick_file", "Metadata/pick_%d.png")):
                meta(p, key, name % new if name else "")
            p.extend(instance[by_id[pid]] for pid in groups[old])
            cfg.insert(at + new - 1, p)
            ids = groups[old]
            if set(ids) & set(S.COLOUR_PARTS):
                tall = [i for i in ids if i not in S.COLOUR_PARTS and size[i][2] > S.COLOUR_Z[0] + 1e-6]
                if tall:
                    raise SystemExit("plate %d: %s would get the base's stripe too" % (new, ", ".join(tall)))
                custom += ["<plate>", '<plate_info id="%d"/>' % new]
                custom += ['<layer top_z="%g" type="2" extruder="%d" color="%s" extra="" gcode="tool_change"/>' % (z_, f, FILAMENTS[f - 1][1]) for z_, f in changes]
                custom += ['<mode value="MultiAsSingle"/>', "</plate>"]
        for name in z.namelist():
            if name == "Metadata/model_settings.config":
                out.writestr(name, '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(cfg, encoding="unicode"))
            elif name == "3D/3dmodel.model":
                out.writestr(name, re.sub(r'<item objectid="(\d+)"[^>]*?transform="([^"]+)"', move, z.read(name).decode("utf-8")))
            elif name == "_rels/.rels":                                 # only the model: the pictures it names are not here
                out.writestr(name, re.sub(r'<Relationship (?![^>]*3dmodel)[^>]*/>', "", z.read(name).decode("utf-8")))
            elif name.startswith("3D/") or name in ("[Content_Types].xml", "Metadata/cut_information.xml", "Metadata/project_settings.config"):
                out.writestr(name, z.read(name))
        out.writestr("Metadata/custom_gcode_per_layer.xml", "\n".join(custom + ["</custom_gcodes_per_layer>", ""]))


def check(path, result, stock):
    """Read the sliced project back. Returns (table rows, problems)."""
    plates, objects = read_project(path)
    bad = []
    ids = sorted(o["id"] for o in objects.values())
    if ids != sorted(PARTS):
        bad.append("parts in the file are not the %d of manufacture.PARTS: %s" % (len(PARTS), sorted(set(ids) ^ set(PARTS))))
    for o in objects.values():
        pid, t = o["id"], o.get("transforms", [])
        if len(o["plates"]) != 1 or len(t) != 1:
            bad.append("%s is on %d plates and built %d times" % (pid, len(o["plates"]), len(t)))
            continue
        t = t[0]
        if abs(t[8] - 1) > 1e-6 or max(abs(t[2]), abs(t[5]), abs(t[6]), abs(t[7])) > 1e-6 or abs(math.hypot(t[0], t[1]) - 1) > 1e-6:
            bad.append("%s is tipped or scaled" % pid)
        if o["extruder"] != filament_of(pid):
            bad.append("%s has filament %d" % (pid, o["extruder"]))
        wrong = {k: o["settings"].get(k) for k, v in object_settings(pid).items() if not S.same(o["settings"].get(k, ""), v)}
        if wrong:
            bad.append("%s: per-object settings not as asked: %s" % (pid, wrong))
    sliced = {p.get("id"): p for p in result.get("sliced_plates") or []}
    rows, changes = [], stripe_layers(stock)
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        for n, p in enumerate(plates, 1):
            ids = [objects[o]["id"] for o in p["objects"]]
            info = p["info"]
            used = sorted({objects[o]["extruder"] for o in p["objects"]})
            base = sorted(set(ids) & set(S.COLOUR_PARTS))
            row = {"plate": n, "parts": ids, "colour": " + ".join(FILAMENTS[f - 1][0] for f in used) + (", %s stripe on %s" % (FILAMENTS[STRIPE - 1][0], ", ".join(base)) if base else ""),
                   "grams": None, "seconds": None, "filaments": {}}
            rows.append(row)
            if len(used) != 1:
                bad.append("plate %d holds filaments %s" % (n, used))
            if info is None or "Metadata/plate_%d.gcode" % n not in names:
                bad.append("plate %d was not sliced" % n)
                continue
            row["grams"], row["seconds"] = float(meta(info, "weight")), int(meta(info, "prediction"))
            row["filaments"] = {int(f.get("id")): float(f.get("used_g")) for f in info.findall("filament")}
            row["supports"] = meta(info, "support_used") == "true"
            row["warnings"] = ["%s (%s)" % (w.get("msg"), w.get("error_code")) for w in info.findall("warning")]
            row["warnings"] += [w.strip() for w in str(sliced.get(n, {}).get("warning_message") or "").splitlines() if w.strip()]
            if meta(info, "outside") != "false":
                bad.append("plate %d has an object outside the plate" % n)
            if sorted(o.get("name")[:-4] for o in info.findall("object")) != sorted(ids):
                bad.append("plate %d: slice_info lists other objects than the plate" % n)
            if sorted(row["filaments"]) != sorted(set(used) | ({STRIPE} if base else set())):
                bad.append("plate %d prints with filaments %s" % (n, sorted(row["filaments"])))
            if p["custom"] != (changes if base else []):
                bad.append("plate %d: filament changes by layer are %s" % (n, p["custom"]))
            if base:                        # where the G-code really changes filament: the layer that ends at Z, and the tool
                at, found = None, []
                for ln in z.open("Metadata/plate_%d.gcode" % n):
                    if ln.startswith(b"; Z_HEIGHT: "):
                        at = float(ln[12:])
                    elif at is not None and re.match(rb"T\d+\s*$", ln) and int(ln[1:]) < 16:
                        found.append((at, int(ln[1:]) + 1))
                row["changes"] = found
                if found != changes:
                    bad.append("plate %d: the G-code changes filament at %s, wanted %s" % (n, found, changes))
    if len(sliced) != len(plates):
        bad.append("Bambu Studio reports %d plates sliced, the file has %d" % (len(sliced), len(plates)))
    return rows, bad


def write_table(rows, bad, command):
    old = S.load(os.path.join(MAN, "slicer_results.json")) or {}
    parts = old.get("parts") or {}
    g1, s1 = sum(v.get("grams") or 0 for k, v in parts.items() if k in PARTS), sum(v.get("seconds") or 0 for k, v in parts.items() if k in PARTS)
    g, s, n = sum(r["grams"] or 0 for r in rows), sum(r["seconds"] or 0 for r in rows), sum(len(r["parts"]) for r in rows)
    L = ["# MW-02 print plates", "",
         "Generated by `python plates.py` from `manufacturing/MW02_all_plates.3mf` itself (read back after Bambu Studio sliced it). Do not edit by hand.", "",
         "%s, %s, %s, %s, 0.2 mm layers." % (old.get("slicer", "Bambu Studio"), S.PRINTER, "Bambu PLA Basic", S.BED_TYPE), "",
         "| Plate | Colour | Parts | Filament | Print time |", "|---|---|---|---|---|"]
    for r in rows:
        grams = "%.2f g" % r["grams"] if r["grams"] is not None else "not sliced"
        if len(r["filaments"]) > 1:
            grams += " (" + ", ".join("%.2f g %s" % (v, FILAMENTS[k - 1][0]) for k, v in sorted(r["filaments"].items())) + ")"
        L.append("| %d | %s | %s | %s | %s |" % (r["plate"], r["colour"], ", ".join(r["parts"]), grams, S.hm(r["seconds"]) if r["seconds"] else "not sliced"))
    L += ["| **Total** | | **%d parts on %d plates** | **%.2f g** | **%s** |" % (n, len(rows), g, S.hm(s)), "",
          "Per filament: " + ", ".join("%s %.2f g" % (c, sum(r["filaments"].get(i, 0) for r in rows)) for i, (c, _h) in enumerate(FILAMENTS, 1)) + ".", "",
          "Compared with slicing every part alone (`slicer_results.json`, %d parts): %.2f g and %s there, %.2f g and %s here. "
          "That is %+.2f g and %s %s: every job has about 7 minutes of start sequence and 0.33 g of purge, and here there are %d jobs, not %d."
          % (len([k for k in parts if k in PARTS]), g1, S.hm(s1), g, S.hm(s), g - g1, S.hm(abs(s - s1)), "less" if s < s1 else "more", len(rows), len([k for k in parts if k in PARTS])), ""]
    notes = ["plate %d: %s" % (r["plate"], w) for r in rows for w in r.get("warnings", [])]
    L += ["Checks on the file: " + ("all passed (every part once and on a plate, nothing outside a plate, one filament per plate apart from the stripe, "
                                    "print orientation kept, per-object support and infill settings present, stripe changes in the G-code at the right layers)."
                                    if not bad else "FAILED: " + "; ".join(bad)), ""]
    L += ["Slicer warnings: " + ("none." if not notes else "; ".join(notes)), "",
          "Validation command: `%s`" % command, "",
          "## How to use it", "",
          "1. Open `MW02_all_plates.3mf` in Bambu Studio; it is already sliced, one plate per print job.",
          "2. Load the AMS: slot 1 ivory PLA, slot 2 orange PLA, slot 3 translucent amber PLA, slot 4 black.",
          "3. The plates with base_l and base_r change to orange for the layers between %g and %g mm and back to ivory, on their own, so both slots must be loaded for those plates." % S.COLOUR_Z,
          "4. The feet (last plate) are better in TPU if you have it: change filament 4 to a TPU profile and slice that plate again.",
          "5. Look at the layer preview of every plate before printing: nobody has looked at these toolpaths yet.", ""]
    with open(TABLE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L))


def main(argv):
    if not os.path.isfile(S.EXE):
        raise SystemExit("Bambu Studio is not at %s (set BAMBU_STUDIO to its bambu-studio.exe)" % S.EXE)
    missing = [p for p in PARTS if not os.path.isfile(os.path.join(SRC, p + ".stl"))]
    if missing:
        raise SystemExit("no STL in %s for: %s" % (SRC, ", ".join(missing)))
    work = tempfile.mkdtemp(prefix="mw02_plates_")
    prof = S.Profiles(S.profile_root()[0])
    stock = prof.flat("process", S.PROCESS)
    filament = next(f for f in S.FILAMENTS if prof.has("filament", f))
    process = S.process_for(stock, dict(S.OVERRIDES["every part"], **S.OVERRIDES["supports " + S.S_NONE], **NO_TOWER))   # supports are switched on per object
    for kind, cfg in (("machine", prof.flat("machine", S.PRINTER)), ("process", process), ("filament", prof.flat("filament", filament))):
        with open(os.path.join(work, kind + ".json"), "w", encoding="utf-8") as fh:
            json.dump(cfg, fh, indent=1)

    ids = list(PARTS)
    real = [os.path.join(SRC, p + ".stl") for p in ids]
    low = {p for p in ids if PARTS[p][3] == FILAMENTS[0][0] and S.stl_facts(os.path.join(SRC, p + ".stl"))[0][2] <= S.COLOUR_Z[0] + 1e-6}
    os.mkdir(os.path.join(work, "padded"))
    shown = [padded(p, os.path.join(work, "padded")) if PARTS[p][4] == S_PLATE else f for p, f in zip(ids, real)]
    print("arranging %d parts ..." % len(ids))
    studio(work, "layout.3mf", (shown, [ARRANGE_ONLY if p in low or p in S.COLOUR_PARTS else filament_of(p) for p in ids]), filaments=5)
    studio(work, "container.3mf", (real, [filament_of(p) for p in ids]), filaments=4)
    rewrite(os.path.join(work, "layout.3mf"), os.path.join(work, "container.3mf"), os.path.join(work, "MW02_all_plates.3mf"), stock)
    print("slicing the project ...")
    cmd, result = studio(work, "MW02_all_plates_sliced.3mf", [os.path.join(work, "MW02_all_plates.3mf")], extra=("--slice", "0"))
    final = os.path.join(work, "MW02_all_plates_sliced.3mf")
    rows, bad = check(final, result, stock)
    shutil.copyfile(final, OUT)
    write_table(rows, bad, subprocess.list2cmdline(cmd).replace(work, "<work>"))
    for r in rows:
        print("%2d  %-42s %8s g %8s  %s" % (r["plate"], r["colour"], r["grams"], S.hm(r["seconds"] or 0), ", ".join(r["parts"])))
    for b in bad:
        print("FAILED: " + b)
    print("%s\n%s" % (OUT, TABLE))
    if "--keep-work" in argv:
        print("work folder kept: %s" % work)
    else:
        S.remove_tree(work)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
