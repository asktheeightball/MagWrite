#!/usr/bin/env python3
"""One Bambu Studio project with every printed part on colour-pure plates, sliced: manufacturing/MW02_all_plates.3mf.

  python plates.py [--keep-work]
  python plates.py logo [--keep-work]     the optional logo-inlay lid and name plate: manufacturing/MW02_logo_parts.3mf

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

Option plates. After the plates of the 47 parts come OPTIONS, one object each, named "OPTION ..." (every plate has a
name, its plater_name): the two logo objects, made as for "logo" below and merged into the project with ids of their
own, and the acrylic door frame, a plain STL. The logo plates mix filaments within a layer, and the prime tower is one
switch for the whole project, so it is ON in the project: it then also stands on the two base plates, and each tower
is put where its plate has room (wipe_tower_x / _y, one value per plate). The arranger is shown each base half with a
strip beside it so that this room exists. Read "switched off" in step 2 as: off while arranging.

logo: manufacturing/print_logo holds, for lid_display and name_plate, a body with 0.6 mm pockets in its first layers
and the inlay pieces that fill them, all in one frame. One run with --assemble makes ONE object of all the STLs, parts
where the files had them and each part with its filament. That object is split in the 3mf into one object per group,
Bambu Studio arranges and slices that, and the G-code's first layer is read back per object and filament. This
project mixes filaments within a layer, so its prime tower is on.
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
# The owner prints ivory and orange in PETG (2026-12-02: orange PETG bought, TINMORRY PETG-ECO, so the stripe bonds to the
# base); the amber door stays PLA. Black is PETG since 2026-12-04 (the owner has black PETG): the logo's black inlay then
# bonds to the PETG lid, which black PLA would not. The feet print in it too.
PETG, PETG2, PLA = "Bambu PETG Basic @BBL X1C", "Generic PETG", "Bambu PLA Basic @BBL X1C"
SLOT_PROFILE = (PETG, PETG2, PLA, PETG2)       # project filaments 1 to 4
FILAMENTS = (("ivory", "#E4D9BD"), ("orange", "#D2601A"), ("translucent amber", "#C8741C"), ("black", "#101010"))   # project filaments 1 to 4
STRIPE = 2                                  # the filament of the base's stripe
ARRANGE_ONLY = 5                            # stand-in filament that keeps the stripe plates apart while arranging
PAD = 10.0                                  # mm kept clear around a part that prints with supports
PAD_BASE = 5.0                              # the base halves: with more, the arranger no longer places them beside their tower's strip
# Plates by build stage (owner, 2026-12-04: "I printed 2, 3 and 7. Now I want to build the base"). The arranger keeps
# filaments apart, so each group is shown to it as a filament of its own. BASE_BUILD with the two base halves (plates 2, 3)
# and deck_bank is everything ivory that assembly steps 1 to 5 and the cable cover need.
BASE_BUILD = ("base_keel", "base_rail", "foot_l", "foot_r", "foot_rl", "foot_rr", "io_rear", "io_side", "deck_pi", "bank_carrier",
              "sd_hatch", "hinge_pawl_l", "hinge_pawl_r", "ffc_cover")
PRINTED = ("door_bezel", "deck_bank", "dial_carrier")       # printed already (the plate 7 of that day): kept a plate of their own
ARRANGE_AS = {p: 4 for p in BASE_BUILD + PRINTED}     # black's slot: no part of the main set is black
# Two arranger runs, the lid's ivory parts and the plate already printed in the second: asked for ten plates in one run,
# the arranger heaps the big parts on one plate (seen 2026-12-04 with a sixth and a seventh stand-in filament, and with 4).
SECOND_RUN = lambda p: filament_of(p) == 1 and p not in BASE_BUILD and p not in S.COLOUR_PARTS
PAD_FLAT = 4.0                              # parts without supports: plate 5 had parts 1.4 mm from the bed's edge, where the first layer let go (2026-12-04)
pad_of = lambda pid: PAD_FLAT if PARTS[pid][4] != S_PLATE else PAD_BASE if pid in S.COLOUR_PARTS else PAD   # tree supports spread wider than the part
NO_TOWER = {"enable_prime_tower": "0"}      # see the module text
LOGO_SRC = os.path.join(MAN, "print_logo")
LOGO_OUT = os.path.join(MAN, "MW02_logo_parts.3mf")
LOGO_HEAD = "## Logo version"
LOGO = {"lid_display": (("lid_display_logo", 1), ("lid_display_logo__orange", 2), ("lid_display_logo__dark", 4)),     # plain part: (STL, filament), body first
        "name_plate": (("name_plate_logo", 1), ("name_plate_logo__dark", 4))}
ACRYLIC = "audio_door_acrylic"               # the door frame for a laser-cut pane (doorpane.py): one plain STL, ivory
ACRYLIC_STL = os.path.join(MAN, "print_acrylic", ACRYLIC + ".stl")
KANO = "kano_tray"                          # riser tray for the Kano keyboard (kanotray.py): one plain STL holding both halves, ivory
KANO_STL = os.path.join(MAN, "print_options", KANO + ".stl")
DECK = ("insert_blank", "insert_magtag", "insert_playdate", "insert_xteink", "insert_macropad")     # side-deck cartridges for the audio bay (sidedeck.py): plain STLs, ivory
PLAIN = dict({ACRYLIC: ACRYLIC_STL, KANO: KANO_STL}, **{d: os.path.join(MAN, "print_options", d + ".stl") for d in DECK})       # options that are one plain STL (the others are logo objects)
EXTRA = "nothing (an extra part)"           # what the Kano tray replaces
# option plates, after the 47 parts: (object, the part it replaces, plate label). Print one INSTEAD of the plain part.
OPTIONS = (("lid_display_logo", "lid_display", "OPTION logo lid (AMS) - replaces lid_display"),
           ("name_plate_logo", "name_plate", "OPTION logo name plate (AMS) - replaces name_plate"),
           (ACRYLIC, "audio_door", "OPTION acrylic door frame - replaces audio_door"),
           (KANO, EXTRA, "OPTION Kano keyboard tray, both halves - an extra, replaces nothing"),
           ("insert_blank", EXTRA, "OPTION side-deck blank cartridge - an extra, for an empty bay"),
           ("insert_magtag", EXTRA, "OPTION side-deck MagTag cartridge - an extra, UNMEASURED device"),
           ("insert_playdate", EXTRA, "OPTION side-deck Playdate cartridge - an extra, UNMEASURED device"),
           ("insert_xteink", EXTRA, "OPTION side-deck Xteink cartridge - an extra, UNMEASURED device"),
           ("insert_macropad", EXTRA, "OPTION side-deck MacroPad cartridge - an extra, sized from the maker's CAD model"))
OPTION_OF = {o: plain for o, plain, _label in OPTIONS}
OFF = 1000                                  # added to the logo objects' ids when they are merged into the project
TOWER = (35.5, 35.5, 3.4, 3.4)              # room kept for a prime tower (x, y), and where its corner goes inside that room: a tower
                                            # put at (x, y) was seen to cover x - 3.2 to x + 31, the same in y (plate_N.json, wipe_tower)
TOWER_ROOM = 36.0                           # strip the arranger is made to leave beside a base half for its tower; with 40 it no longer places the halves
BED = (5.0, 5.0, 251.0, 251.0)              # where a tower's room may lie
CORNER = (0.0, 0.0, 18.0, 28.0)             # the X1's cut-off corner at the front left
STRIDE = 256.0 * 1.2                        # Bambu Studio's plate grid: plate i is at (column, -row) * STRIDE


def filament_of(pid):
    if pid in OPTION_OF:                    # the object's own filament; a logo object's inlay parts carry theirs
        return 1
    colour = PARTS[pid][3]
    return 1 if pid in S.COLOUR_PARTS else [c for c, _hex in FILAMENTS].index(colour) + 1


def object_settings(pid):
    """What differs per part, with the keys slice.OVERRIDES uses. The project's process has the 'every part' keys."""
    if pid in PLAIN:                        # no supports, and not the solid infill of the translucent door
        return dict(S.OVERRIDES["supports " + S.S_NONE])
    pid = OPTION_OF.get(pid, pid)
    out = dict(S.OVERRIDES["supports " + PARTS[pid][4]])
    out.update(S.OVERRIDES.get(pid, {}))
    return out


def filaments_of(pid):
    """Every filament the object prints with."""
    return sorted({f for _stl, f in LOGO[OPTION_OF[pid]]}) if pid in OPTION_OF and pid not in PLAIN else [filament_of(pid)]


def bare(name):
    return name[:-4] if name.endswith(".stl") else name


def turned_box(path, t):
    """(x0, y0, x1, y1) of an STL turned as the 3mf transform t turns it, about its own origin: an object's frame is its STL's."""
    data = open(path, "rb").read()
    pts = {(x, y) for tri in struct.iter_unpack("<12fH", data[84:]) for x, y in (tri[3:5], tri[6:8], tri[9:11])}
    xs = [t[0] * x + t[3] * y for x, y in pts]
    ys = [t[1] * x + t[4] * y for x, y in pts]
    return min(xs), min(ys), max(xs), max(ys)


def tower_spot(boxes, gap=0.0, step=0.5):
    """Corner for a prime tower on a plate holding these boxes (x0, y0, x1, y1), as far back and right as there is room; None if there is none."""
    w, h, dx, dy = TOWER
    y = BED[3] - h
    while y >= BED[1]:
        x = BED[2] - w
        while x >= BED[0]:
            if all(x + w <= b[0] - gap or x >= b[2] + gap or y + h <= b[1] - gap or y >= b[3] + gap for b in list(boxes) + [CORNER]):
                return x + dx, y + dy
            x -= step
        y -= step
    return None


def origin(i, n):
    cols = math.ceil(math.sqrt(n) - 1e-9)
    return (i % cols) * STRIDE, -(i // cols) * STRIDE


def studio(work, name, inputs, filaments=0, extra=(), one_profile=False):
    """Run Bambu Studio; with filaments > 0 the inputs are (STLs, their filaments) and the profiles are loaded, otherwise a project."""
    cmd = [S.EXE]
    if filaments:
        inputs, slots = inputs
        cmd += ["--orient", "0", "--arrange", "1", "--allow-multicolor-oneplate=0", "--curr-bed-type", S.BED_TYPE,
                "--load-settings", os.path.join(work, "machine.json") + ";" + os.path.join(work, "process.json"),
                "--load-filaments", ";".join(os.path.join(work, "filament_%d.json" % (2 if one_profile else i % len(SLOT_PROFILE) + 1)) for i in range(filaments)),
                "--load-filament-ids", ",".join(str(s) for s in slots),
                "--filament-colour", ";".join(([h for _c, h in FILAMENTS] + [FILAMENTS[0][1]] * 3)[:filaments])]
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
        objects[o.get("id")] = {"id": bare(meta(o, "name")), "extruder": int(meta(o, "extruder")), "plates": [],
                                "parts": [(bare(meta(q, "name")), int(meta(q, "extruder") or meta(o, "extruder"))) for q in o.findall("part")],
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
        plates.append({"objects": ids, "info": None, "custom": [], "name": meta(p, "plater_name") or ""})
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


def padded(pid, folder, pad=PAD, room=0.0):
    """A copy of the part's STL with a slab one layer thick under it, pad wider than the part all round: what the arranger is shown.
    With room, the slab also reaches that far out past the part's longer side: a place the arranger keeps free for a prime tower."""
    data = open(os.path.join(SRC, pid + ".stl"), "rb").read()
    v = [t[3:12] for t in struct.iter_unpack("<12fH", data[84:])]
    lo = [min(min(t[i::3]) for t in v) for i in range(3)]
    hi = [max(max(t[i::3]) for t in v) for i in range(3)]
    wide = hi[0] - lo[0] >= hi[1] - lo[1]
    c = [(x, y, z) for z in (lo[2], lo[2] + 0.2) for y in (lo[1] - pad, hi[1] + pad + (room if wide else 0)) for x in (lo[0] - pad, hi[0] + pad + (0 if wide else room))]
    faces = ((0, 2, 1), (1, 2, 3), (4, 5, 6), (5, 7, 6), (0, 1, 4), (1, 5, 4), (2, 6, 3), (3, 6, 7), (0, 4, 2), (2, 4, 6), (1, 3, 5), (3, 7, 5))
    path = os.path.join(folder, pid + ".stl")
    with open(path, "wb") as fh:
        fh.write(data[:80] + struct.pack("<I", len(v) + 12) + data[84:])
        for f in faces:
            fh.write(struct.pack("<12fH", 0, 0, 0, *c[f[0]], *c[f[1]], *c[f[2]], 0))
    return path


def plate_label(n, ids, size):
    big = max(ids, key=lambda p: size[p][0] * size[p][1] * size[p][2])
    stripe = " + %s stripe" % FILAMENTS[STRIPE - 1][0] if set(ids) & set(S.COLOUR_PARTS) else ""
    return "%02d %s%s - %s%s" % (n, FILAMENTS[filament_of(big) - 1][0], stripe, big, " +%d" % (len(ids) - 1) if len(ids) > 1 else "")


def rewrite(layout, container, target, stock, logo3mf):
    """Step 2 of the module text: the container's objects at the layout's places, then the option plates, as the project that is to be validated."""
    lay, groups, org = {}, [], []           # the layouts one after another: objects, plates' parts, plates' origins
    for path in layout:
        lp, lo = read_project(path)
        lay.update({(path, k): o for k, o in lo.items()})
        groups += [[lo[o]["id"] for o in p["objects"]] for p in lp]
        org += [origin(k, len(lp)) for k in range(len(lp))]
    plates, objects = read_project(container)
    by_id = {o["id"]: oid for oid, o in objects.items()}
    where = {o["id"]: o for o in lay.values()}
    if sorted(p for p in by_id if p not in PLAIN) != sorted(where) or any(len(o["plates"]) != 1 for o in where.values()):
        raise SystemExit("the arranger left parts off the plates: %s" % sorted(p for p, o in where.items() if len(o["plates"]) != 1))
    size = {p: S.stl_facts(os.path.join(SRC, p + ".stl"))[0] for p in where}
    fmt = lambda t: " ".join("%.9g" % v for v in t)
    if os.environ.get("MW02_SHOW_GROUPS"):
        for g in groups:
            print("  arranged together: " + ", ".join(g))

    def rank(i):                            # ivory first with the biggest shell first, then orange, amber, black
        ids = set(groups[i])                # ivory: the base build's plate, the base halves, the lid's plates, the plate already printed
        stage = 0 if ids & set(BASE_BUILD) else 1 if ids & set(S.COLOUR_PARTS) else 3 if ids & set(PRINTED) else 2
        return (min(filament_of(p) for p in groups[i]), stage, -max(size[p][0] * size[p][1] * size[p][2] for p in groups[i]), i)
    order = sorted((i for i in range(len(groups)) if groups[i]), key=rank)
    total = len(order) + len(OPTIONS)
    place, boxes, names = {}, {}, {}        # boxes: plate -> what stands on it, plate coordinates, supports' room included
    for new, old in enumerate(order):
        (ax, ay), (bx, by) = org[old], origin(new, total)
        names[new + 1] = plate_label(new + 1, groups[old], size)
        for pid in groups[old]:
            t = list(where[pid]["transforms"][0])
            cx, cy = t[9] - ax, t[10] - ay
            t[9], t[10] = cx + bx, cy + by
            place[by_id[pid]] = fmt(t)
            m = pad_of(pid)
            x0, y0, x1, y1 = turned_box(os.path.join(SRC, pid + ".stl"), t)
            boxes.setdefault(new + 1, []).append((cx + x0 - m, cy + y0 - m, cx + x1 + m, cy + y1 + m))
    logo_at = {}                            # logo object -> (plate, x, y of its corner): a logo object's frame is its body STL's
    for k, (name, plain, label) in enumerate(OPTIONS):
        n = len(order) + k + 1
        bx, by = origin(n - 1, total)
        names[n] = label
        lo, hi = stl_box(PLAIN[name] if name in PLAIN else os.path.join(LOGO_SRC, name + ".stl"))
        sx, sy = hi[0] - lo[0], hi[1] - lo[1]
        if name in PLAIN:
            t = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0, bx + 128.0 - sx / 2 - lo[0], by + 128.0 - sy / 2 - lo[1], 0.0]   # an object's frame is its STL's
            place[by_id[name]] = fmt(t)
            boxes[n] = [(128 - sx / 2, 128 - sy / 2, 128 + sx / 2, 128 + sy / 2)]
        else:                               # the lid nearly fills the plate: it goes to the front, the tower behind it
            x0, y0 = 128 - sx / 2, (12.0 if sy > 150 else 128 - sy / 2)
            m = pad_of(plain)
            boxes[n] = [(x0 - m, y0 - m, x0 + sx + m, y0 + sy + m)]
            logo_at[name] = (n, x0 + bx, y0 + by)
    towers = {}
    for n in sorted(boxes):
        ids = groups[order[n - 1]] if n <= len(order) else []
        if (n > len(order) and OPTIONS[n - len(order) - 1][0] not in PLAIN) or set(ids) & set(S.COLOUR_PARTS):
            towers[n] = tower_spot(boxes[n])
            if towers[n] is None:
                raise SystemExit("plate %d: no room for a prime tower beside %s" % (n, ", ".join(ids) or names[n]))

    def move(m):
        return m.group(0).replace(m.group(2), place[m.group(1)])

    with zipfile.ZipFile(logo3mf) as lz:
        lmodel = lz.read("3D/3dmodel.model").decode("utf-8")
        lcfg = ET.fromstring(lz.read("Metadata/model_settings.config"))
        lfiles = {n: lz.read(n).decode("utf-8") for n in lz.namelist() if n.startswith("3D/Objects/")}
    uu = lambda text: re.sub(r'(p:UUID=")([0-9a-f]{2})', r"\1ff", text)                # the container has the same UUIDs
    ren = lambda text: re.sub(r'(<object id="|objectid=")(\d+)', lambda m: m.group(1) + str(int(m.group(2)) + OFF), text)
    blocks = re.findall(r'[ \t]*<object id="\d+" p:UUID="[^"]+"[^>]*>\s*<components>.*?</components>\s*</object>\n?', lmodel, re.S)
    lobjects = "".join(ren(uu(b)).replace('p:path="/3D/Objects/', 'p:path="/3D/Objects/logo_') for b in blocks)
    lnames = {o.get("id"): meta(o, "name") for o in lcfg.findall("object")}
    if sorted(lnames.values()) != sorted(logo_at) or len(blocks) != len(logo_at):
        raise SystemExit("the logo project holds %s" % sorted(lnames.values()))
    litems = "".join('  <item objectid="%d" p:UUID="ff%06x-b1ec-4553-aec9-835e5b724bb4" transform="1 0 0 0 1 0 0 0 1 %.9g %.9g 0" printable="1"/>\n'
                     % (int(oid) + OFF, int(oid) + OFF, logo_at[name][1], logo_at[name][2]) for oid, name in lnames.items())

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
        for k, o in enumerate(lcfg.findall("object")):      # the logo objects, as python plates.py logo makes them, with ids of their own
            name = meta(o, "name")
            o.set("id", str(int(o.get("id")) + OFF))
            for q in o.findall("part"):
                q.set("id", str(int(q.get("id")) + OFF))
            cfg.insert(at, o)
            at += 1
            i = copy.deepcopy(next(iter(instance.values())))
            meta(i, "object_id", o.get("id"))
            meta(i, "identify_id", str(90000 + k))
            instance[name] = i
        for n in range(1, total + 1):
            p = copy.deepcopy(old_plates[0])
            meta(p, "plater_id", str(n))
            meta(p, "plater_name", names[n])
            for key, name in (("gcode_file", ""), ("thumbnail_file", "Metadata/plate_%d.png"), ("thumbnail_no_light_file", "Metadata/plate_no_light_%d.png"),
                              ("top_file", "Metadata/top_%d.png"), ("pick_file", "Metadata/pick_%d.png")):
                meta(p, key, name % n if name else "")
            if n > len(order):
                name = OPTIONS[n - len(order) - 1][0]
                p.append(instance[by_id[name]] if name in PLAIN else instance[name])
                cfg.insert(at + n - 1, p)
                continue
            ids = groups[order[n - 1]]
            p.extend(instance[by_id[pid]] for pid in ids)
            cfg.insert(at + n - 1, p)
            if set(ids) & set(S.COLOUR_PARTS):
                tall = [i for i in ids if i not in S.COLOUR_PARTS and size[i][2] > S.COLOUR_Z[0] + 1e-6]
                if tall:
                    raise SystemExit("plate %d: %s would get the base's stripe too" % (n, ", ".join(tall)))
                custom += ["<plate>", '<plate_info id="%d"/>' % n]
                custom += ['<layer top_z="%g" type="2" extruder="%d" color="%s" extra="" gcode="tool_change"/>' % (z_, f, FILAMENTS[f - 1][1]) for z_, f in changes]
                custom += ['<mode value="MultiAsSingle"/>', "</plate>"]
        for name in z.namelist():
            if name == "Metadata/model_settings.config":
                out.writestr(name, '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(cfg, encoding="unicode"))
            elif name == "3D/3dmodel.model":
                model = re.sub(r'<item objectid="(\d+)"[^>]*?transform="([^"]+)"', move, z.read(name).decode("utf-8"))
                out.writestr(name, model.replace(" </resources>", lobjects + " </resources>").replace(" </build>", litems + " </build>"))
            elif name == "3D/_rels/3dmodel.model.rels":
                rels = "".join(' <Relationship Target="/3D/Objects/logo_%s" Id="rel-logo-%d" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
                               % (os.path.basename(f), k) for k, f in enumerate(sorted(lfiles), 1))
                out.writestr(name, z.read(name).decode("utf-8").replace("</Relationships>", rels + "</Relationships>"))
            elif name == "_rels/.rels":                                 # only the model: the pictures it names are not here
                out.writestr(name, re.sub(r'<Relationship (?![^>]*3dmodel)[^>]*/>', "", z.read(name).decode("utf-8")))
            elif name == "Metadata/project_settings.config":            # the tower, on: the logo plates mix filaments within a layer
                ps = json.loads(z.read(name))
                ps["enable_prime_tower"] = "1"
                ps["prime_tower_brim_width"] = "0"     # PETG primes 45 mm3, not 30: with its 3 mm brim the tower no longer fits beside a base half
                dflt = (float(ps["wipe_tower_x"][0]), float(ps["wipe_tower_y"][0]))
                ps["wipe_tower_x"] = ["%.3f" % towers.get(n, dflt)[0] for n in range(1, total + 1)]
                ps["wipe_tower_y"] = ["%.3f" % towers.get(n, dflt)[1] for n in range(1, total + 1)]
                out.writestr(name, json.dumps(ps, indent=4))
            elif name.startswith("3D/") or name in ("[Content_Types].xml", "Metadata/cut_information.xml"):
                out.writestr(name, z.read(name))
        for f, text in lfiles.items():
            out.writestr("3D/Objects/logo_" + os.path.basename(f), ren(uu(text)))
        out.writestr("Metadata/custom_gcode_per_layer.xml", "\n".join(custom + ["</custom_gcodes_per_layer>", ""]))
    return towers


def check(path, result, stock, towers):
    """Read the sliced project back. Returns (table rows, problems)."""
    plates, objects = read_project(path)
    bad = []
    ids = sorted(o["id"] for o in objects.values())
    want_ids = sorted(list(PARTS) + [o for o, _p, _l in OPTIONS])
    if ids != want_ids:
        bad.append("objects in the file are not the %d parts and %d options: %s" % (len(PARTS), len(OPTIONS), sorted(set(ids) ^ set(want_ids))))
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
        if pid in OPTION_OF and pid not in PLAIN and o["parts"] != list(LOGO[OPTION_OF[pid]]):
            bad.append("%s: parts and filaments are %s" % (pid, o["parts"]))
        wrong = {k: o["settings"].get(k) for k, v in object_settings(pid).items() if not S.same(o["settings"].get(k, ""), v)}
        if wrong:
            bad.append("%s: per-object settings not as asked: %s" % (pid, wrong))
    sliced = {p.get("id"): p for p in result.get("sliced_plates") or []}
    rows, changes = [], stripe_layers(stock)
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        project = json.loads(z.read("Metadata/project_settings.config"))
        for n, p in enumerate(plates, 1):
            ids = [objects[o]["id"] for o in p["objects"]]
            info = p["info"]
            option = [i for i in ids if i in OPTION_OF]
            used = sorted({f for o in p["objects"] for f in filaments_of(objects[o]["id"])})
            base = sorted(set(ids) & set(S.COLOUR_PARTS))
            row = {"plate": n, "parts": ids, "colour": " + ".join(FILAMENTS[f - 1][0] for f in used) + (", %s stripe on %s" % (FILAMENTS[STRIPE - 1][0], ", ".join(base)) if base else ""),
                   "grams": None, "seconds": None, "filaments": {}, "name": p["name"], "option": OPTION_OF[option[0]] if option else None}
            rows.append(row)
            if not p["name"]:
                bad.append("plate %d has no name" % n)
            if option and len(ids) != 1:
                bad.append("plate %d: an option shares its plate: %s" % (n, ids))
            if len(used) != 1 and not option:
                bad.append("plate %d holds filaments %s" % (n, used))
            if info is None or "Metadata/plate_%d.gcode" % n not in names:
                bad.append("plate %d was not sliced" % n)
                continue
            row["grams"], row["seconds"] = float(meta(info, "weight")), int(meta(info, "prediction"))
            row["filaments"] = {int(f.get("id")): float(f.get("used_g")) for f in info.findall("filament")}
            row["supports"] = meta(info, "support_used") == "true"
            row["warnings"] = ["%s (%s)" % (w.get("msg"), w.get("error_code")) for w in info.findall("warning")]
            row["warnings"] += [w.strip() for w in str(sliced.get(n, {}).get("warning_message") or "").splitlines() if w.strip()]
            row["tool_changes"] = sliced.get(n, {}).get("filament_change_times")
            if meta(info, "outside") != "false":
                bad.append("plate %d has an object outside the plate" % n)
            if sorted(bare(o.get("name")) for o in info.findall("object")) != sorted(ids):
                bad.append("plate %d: slice_info lists other objects than the plate" % n)
            if sorted(row["filaments"]) != sorted(set(used) | ({STRIPE} if base else set())):
                bad.append("plate %d prints with filaments %s" % (n, sorted(row["filaments"])))
            if p["custom"] != (changes if base else []):
                bad.append("plate %d: filament changes by layer are %s" % (n, p["custom"]))
            if n in towers:                 # the tower stands where it was put
                at = (float(project["wipe_tower_x"][n - 1]), float(project["wipe_tower_y"][n - 1])) if len(project["wipe_tower_x"]) >= n else None
                if at is None or max(abs(at[0] - towers[n][0]), abs(at[1] - towers[n][1])) > 0.01:
                    bad.append("plate %d: the prime tower is at %s, it was put at %s" % (n, at, towers[n]))
            if len(used) > 1:               # a logo object: every inlay in the first layer, at the size of its STL
                seen = first_layer(z.open("Metadata/plate_%d.gcode" % n))
                for stl, f in LOGO[row["option"]][1:]:
                    lo, hi = stl_box(os.path.join(LOGO_SRC, stl + ".stl"))
                    b = seen.get(f)
                    if b is None:
                        bad.append("plate %d: no %s extrusion for %s in the first layer" % (n, FILAMENTS[f - 1][0], stl))
                    elif max(abs(a - c) for a, c in zip(sorted((b[2] - b[0], b[3] - b[1])), sorted((hi[0] - lo[0], hi[1] - lo[1])))) > 1.5:
                        bad.append("plate %d: %s is %.1f x %.1f mm in the first layer, the STL is %.1f x %.1f" % (n, stl, b[2] - b[0], b[3] - b[1], hi[0] - lo[0], hi[1] - lo[1]))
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
    main_rows, opt_rows = [r for r in rows if not r["option"]], [r for r in rows if r["option"]]
    g1, s1 = sum(v.get("grams") or 0 for k, v in parts.items() if k in PARTS), sum(v.get("seconds") or 0 for k, v in parts.items() if k in PARTS)
    g, s, n = sum(r["grams"] or 0 for r in main_rows), sum(r["seconds"] or 0 for r in main_rows), sum(len(r["parts"]) for r in main_rows)

    def line(r):
        grams = "%.2f g" % r["grams"] if r["grams"] is not None else "not sliced"
        if len(r["filaments"]) > 1:
            grams += " (" + ", ".join("%.2f g %s" % (v, FILAMENTS[k - 1][0]) for k, v in sorted(r["filaments"].items())) + ")"
        return "| %d | %s | %s | %s | %s | %s |" % (r["plate"], r["name"], r["colour"], ", ".join(r["parts"]), grams, S.hm(r["seconds"]) if r["seconds"] else "not sliced")
    L = ["# MW-02 print plates", "",
         "Generated by `python plates.py` from `manufacturing/MW02_all_plates.3mf` itself (read back after Bambu Studio sliced it). Do not edit by hand.", "",
         "%s, %s, %s, %s, 0.2 mm layers." % (old.get("slicer", "Bambu Studio"), S.PRINTER, "Bambu PETG Basic (ivory), Generic PETG (orange, black) and Bambu PLA Basic (amber)", S.BED_TYPE), "",
         "The label is the plate's name in Bambu Studio. Plates %d to %d are the whole machine; plates %d to %d are options: each is printed INSTEAD of one plain part, except the Kano keyboard tray and the side-deck cartridges, which are extra parts."
         % (main_rows[0]["plate"], main_rows[-1]["plate"], opt_rows[0]["plate"], opt_rows[-1]["plate"]), "",
         "| Plate | Label | Colour | Parts | Filament | Print time |", "|---|---|---|---|---|---|"]
    L += [line(r) for r in main_rows]
    L += ["| **Total** | | | **%d parts on %d plates** | **%.2f g** | **%s** |" % (n, len(main_rows), g, S.hm(s)), "",
          "Per filament: " + ", ".join("%s %.2f g" % (c, sum(r["filaments"].get(i, 0) for r in main_rows)) for i, (c, _h) in enumerate(FILAMENTS, 1)) + ".", "",
          "### Option plates", "",
          "Not in the total above. Print one in place of the plain part it names, and leave that plain part out of its plate (right-click it in Bambu Studio, untick Printable, slice the plate again).", "",
          "| Plate | Label | Colour | Parts | Filament | Print time |", "|---|---|---|---|---|---|"]
    L += [line(r) for r in opt_rows]
    L += ["", "The two logo plates mix filaments within their first three layers, so they print a small prime tower and change filament by AMS ("
          + ", ".join("plate %d: %s changes" % (r["plate"], r.get("tool_changes")) for r in opt_rows if len(r["filaments"]) > 1)
          + "). The acrylic door frame takes the laser-cut pane of `laser/door_pane.svg`. The Kano keyboard tray is two identical halves that lie side by side "
          "in the keyboard pocket under the turn buttons; the Kano keyboard (PartPicker HW-003) lies in their recess. Take them out to dock the TH40. The side-deck cartridges go in the audio bay in place of a player's insert "
          "(same lugs and tab); the MagTag, Playdate and Xteink ones are drawn from published sizes, so measure each device before printing its cartridge; the MacroPad one is sized from Adafruit's CAD model of the kit, so check it against the board before printing.", "",
          "Compared with slicing every part alone (`slicer_results.json`, %d parts): %.2f g and %s there, %.2f g and %s here. "
          "That is %+.2f g and %s %s: every job has about 7 minutes of start sequence and 0.33 g of purge, and here there are %d jobs, not %d."
          % (len([k for k in parts if k in PARTS]), g1, S.hm(s1), g, S.hm(s), g - g1, S.hm(abs(s - s1)), "less" if s < s1 else "more", len(main_rows), len([k for k in parts if k in PARTS])), ""]
    notes = ["plate %d: %s" % (r["plate"], w) for r in rows for w in r.get("warnings", [])]
    L += ["Checks on the file: " + ("all passed (every part and option once and on a plate, every plate named, nothing outside a plate, one filament per plate apart from the stripe "
                                    "and the logo options, print orientation kept, per-object support and infill settings present, stripe changes in the G-code at the right layers, "
                                    "prime towers where they were put, every logo inlay in the first layer at the size of its STL)."
                                    if not bad else "FAILED: " + "; ".join(bad)), ""]
    L += ["Slicer warnings: " + ("none." if not notes else "; ".join(notes)), "",
          "Validation command: `%s`" % command, "",
          "## How to use it", "",
          "1. Open `MW02_all_plates.3mf` in Bambu Studio; it is already sliced, one plate per print job, and every plate carries its label.",
          "2. Load the AMS: slot 1 ivory PETG, slot 2 orange PETG, slot 3 translucent amber PLA, slot 4 black PETG. The file is sliced for Bambu PETG Basic in slot 1 and Generic PETG in slots 2 and 4: with another make, pick its profile for that filament and slice again.",
          "3. The plates with base_l and base_r change to orange for the layers between %g and %g mm and back to ivory, on their own, so both slots must be loaded for those plates. They print a small prime tower." % S.COLOUR_Z,
          "4. The four feet print in ivory with the shell. Filament 4 (black) is used only by the two logo option plates.",
          "5. Plates labelled OPTION are alternatives (the Kano tray: an extra), not part of the machine: see the table above.",
          "6. Look at the layer preview of every plate before printing: nobody has looked at these toolpaths yet.", ""]
    write_md("\n".join(L), logo_section())


def logo_section():
    """The logo part of PLATES.md as it is now ('' if there is none): python plates.py and python plates.py logo each keep the other's text."""
    try:
        text = open(TABLE, encoding="utf-8").read()
    except OSError:
        return ""
    return text[text.index(LOGO_HEAD):] if LOGO_HEAD in text else ""


def write_md(main_text, logo_text):
    with open(TABLE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(main_text.rstrip("\n") + "\n" + ("\n" + logo_text.rstrip("\n") + "\n" if logo_text else ""))


def profiles(work, changes):
    """Write machine.json, process.json and filament.json for studio(); returns the flattened stock process."""
    prof = S.Profiles(S.profile_root()[0])
    stock = prof.flat("process", S.PROCESS)
    slots = [("filament_%d" % i, prof.flat("filament", name)) for i, name in enumerate(SLOT_PROFILE, 1)]
    for kind, cfg in [("machine", prof.flat("machine", S.PRINTER)), ("process", S.process_for(stock, changes))] + slots:
        with open(os.path.join(work, kind + ".json"), "w", encoding="utf-8") as fh:
            json.dump(cfg, fh, indent=1)
    return stock


def stl_box(path):
    data = open(path, "rb").read()
    v = [t[3:12] for t in struct.iter_unpack("<12fH", data[84:])]
    return [min(min(t[i::3]) for t in v) for i in range(3)], [max(max(t[i::3]) for t in v) for i in range(3)]


def split_assembly(source, target):
    """The one assembled object becomes one object per group of LOGO, parts untouched; returns {identify_id: plain part id}."""
    sizes = [len(g) for g in LOGO.values()]
    with zipfile.ZipFile(source) as z, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as out:
        model = z.read("3D/3dmodel.model").decode("utf-8")
        block = re.search(r'[ \t]*<object id="(\d+)" p:UUID="([^"]+)"([^>]*)>\s*<components>(.*?)</components>\s*</object>\n?', model, re.S)
        item = re.search(r'[ \t]*<item objectid="%s" p:UUID="([^"]+)"[^>]*/>\n?' % block.group(1), model)
        comps = re.findall(r"<component [^>]*/>", block.group(4))
        cfg = ET.fromstring(z.read("Metadata/model_settings.config"))
        obj, plate = cfg.find("object"), cfg.find("plate")
        inst = plate.find("model_instance")
        parts = obj.findall("part")
        if len(comps) != sum(sizes) or len(parts) != sum(sizes) or len(cfg.findall("object")) != 1:
            raise SystemExit("--assemble did not give one object of %d parts" % sum(sizes))
        first, ident, objects, items, who = int(block.group(1)), int(meta(inst, "identify_id")), "", "", {}
        cfg.remove(obj)
        plate.remove(inst)
        for n, (plain, group) in enumerate(LOGO.items()):
            a = sum(sizes[:n])
            if [meta(p, "name") for p in parts[a:a + len(group)]] != [stl + ".stl" for stl, _f in group]:
                raise SystemExit("--assemble did not keep the order of the files")
            uid = lambda u: "%08x" % (int(u[:8], 16) + n) + u[8:]
            objects += '  <object id="%d" p:UUID="%s"%s>\n   <components>\n    %s\n   </components>\n  </object>\n' % (
                first + n, uid(block.group(2)), block.group(3), "\n    ".join(comps[a:a + len(group)]))
            items += item.group(0).replace('objectid="%d"' % first, 'objectid="%d"' % (first + n)).replace(item.group(1), uid(item.group(1)))
            o = copy.deepcopy(obj)
            for p in o.findall("part")[:a] + o.findall("part")[a + len(group):]:
                o.remove(p)
            o.set("id", str(first + n))
            for k, v in [("name", plain + "_logo"), ("extruder", str(group[0][1]))] + list(object_settings(plain).items()):
                meta(o, k, v)
            cfg.insert(n, o)
            i = copy.deepcopy(inst)
            meta(i, "object_id", str(first + n))
            meta(i, "identify_id", str(ident + n))
            plate.append(i)
            who[ident + n] = plain
        model = model.replace(item.group(0), items).replace(block.group(0), objects)
        for name in z.namelist():
            if name == "3D/3dmodel.model":
                out.writestr(name, model)
            elif name == "Metadata/model_settings.config":
                out.writestr(name, '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(cfg, encoding="unicode"))
            elif name == "_rels/.rels":
                out.writestr(name, re.sub(r'<Relationship (?![^>]*3dmodel)[^>]*/>', "", z.read(name).decode("utf-8")))
            elif name.startswith("3D/") or name in ("[Content_Types].xml", "Metadata/cut_information.xml", "Metadata/project_settings.config"):
                out.writestr(name, z.read(name))
    return who


def first_layer(gcode):
    """{filament: [x0, y0, x1, y1, mm of filament]} of what the first layer extrudes for the objects themselves.

    The G-code does not say which object a move belongs to (objects are not labelled), so this is per plate."""
    out, tool, layer, feat, x, y = {}, 1, 0, "", 0.0, 0.0
    for ln in gcode:
        if ln[:1] == b"G" and ln[1:3] in (b"0 ", b"1 ", b"2 ", b"3 "):
            w = dict((t[:1], t[1:]) for t in ln.split(b";", 1)[0].split()[1:])
            x0, y0 = x, y
            x, y = float(w.get(b"X", x)), float(w.get(b"Y", y))
            if layer == 1 and feat not in S.NOT_PART and float(w.get(b"E", 0)) > 0 and (b"X" in w or b"Y" in w):
                b = out.setdefault(tool, [x0, y0, x0, y0, 0.0])
                b[:4] = min(b[0], x0, x), min(b[1], y0, y), max(b[2], x0, x), max(b[3], y0, y)
                b[4] += float(w[b"E"])
        elif ln.startswith(b"; CHANGE_LAYER"):
            layer += 1
            if layer > 1:
                break
        elif ln.startswith(b"; FEATURE: "):
            feat = ln[11:].strip().decode("ascii", "replace")
        else:                               # "M620 S1A" loads filament 2 (the start sequence has no T line for the first one), "T1" selects it
            m = re.match(rb"(?:T|M620 S)(\d+)(?:A|\s*$)", ln)
            if m and int(m.group(1)) < 16:
                tool = int(m.group(1)) + 1
    return out


def logo(argv):
    """python plates.py logo: the two logo objects as one sliced project, checked in its own G-code, and their section of PLATES.md."""
    files = {plain: [os.path.join(LOGO_SRC, stl + ".stl") for stl, _f in group] for plain, group in LOGO.items()}
    missing = [f for g in files.values() for f in g if not os.path.isfile(f)]
    if missing:
        raise SystemExit("no file %s" % ", ".join(missing))
    work = tempfile.mkdtemp(prefix="mw02_logo_")
    profiles(work, dict(S.OVERRIDES["every part"], **S.OVERRIDES["supports " + S.S_NONE]))     # as the plain parts; the prime tower stays on
    slots = [f for group in LOGO.values() for _stl, f in group]
    print("assembling %d files ..." % len(slots))
    studio(work, "assembled.3mf", ([f for g in files.values() for f in g], slots), filaments=len(FILAMENTS), extra=("--assemble",))
    who = split_assembly(os.path.join(work, "assembled.3mf"), os.path.join(work, "MW02_logo_parts.3mf"))
    print("arranging and slicing ...")
    cmd, result = studio(work, "MW02_logo_parts_sliced.3mf", [os.path.join(work, "MW02_logo_parts.3mf")], extra=("--arrange", "1", "--slice", "0"))
    final = os.path.join(work, "MW02_logo_parts_sliced.3mf")

    bad, L, lines = [], [], []
    with zipfile.ZipFile(final) as z:
        cfg = ET.fromstring(z.read("Metadata/model_settings.config"))
        info = ET.fromstring(z.read("Metadata/slice_info.config"))
        project = json.loads(z.read("Metadata/project_settings.config"))
        got = {}
        for o in cfg.findall("object"):
            plain = meta(o, "name")[:-len("_logo")]
            got[plain] = [(meta(p, "name")[:-4], int(meta(p, "extruder"))) for p in o.findall("part")]
            wrong = {k: meta(o, k) for k, v in object_settings(plain).items() if not S.same(meta(o, k) or "", v)}
            if wrong:
                bad.append("%s: per-object settings not as asked: %s" % (plain, wrong))
        if got != {k: list(v) for k, v in LOGO.items()}:
            bad.append("objects, parts and filaments in the file are %s" % got)
        if str(project.get("enable_prime_tower")) != "1":
            bad.append("the prime tower is off")
        for t in re.findall(r'<item [^>]*transform="([^"]+)"', z.read("3D/3dmodel.model").decode("utf-8")):
            t = [float(v) for v in t.split()]
            if abs(t[8] - 1) > 1e-6 or max(abs(t[2]), abs(t[5]), abs(t[6]), abs(t[7])) > 1e-6 or abs(math.hypot(t[0], t[1]) - 1) > 1e-6:
                bad.append("an object is tipped or scaled")
        sliced = {p.get("id"): p for p in result.get("sliced_plates") or []}
        plates = info.findall("plate")
        if len(sliced) != len(plates) or sum(len(p.findall("object")) for p in plates) != len(LOGO):
            bad.append("%d plates sliced of %d, %d objects on them" % (len(sliced), len(plates), sum(len(p.findall("object")) for p in plates)))
        L += [LOGO_HEAD, "",
              "Generated by `python plates.py logo` from `manufacturing/MW02_logo_parts.3mf` (read back after Bambu Studio sliced it). Optional: "
              "these two objects replace the plain %s of the table above. Each is one object whose parts carry their filament; the inlays fill 0.6 mm pockets "
              "in the first three layers of the face that lies on the plate. Same filaments and slots, same process, prime tower on." % " and ".join(LOGO), "",
              "| Plate | Objects | Filament | Print time | Filament changes |", "|---|---|---|---|---|"]
        total = {}
        for p in plates:
            n = int(meta(p, "index"))
            grams = {int(f.get("id")): float(f.get("used_g")) for f in p.findall("filament")}
            for k, v in grams.items():
                total[k] = total.get(k, 0) + v
            names = [o.get("name") for o in p.findall("object")]
            want = sorted({f for name in names for _stl, f in LOGO.get(name[:-len("_logo")], ())})
            if sorted(grams) != want:
                bad.append("plate %d prints with filaments %s, not %s" % (n, sorted(grams), want))
            if meta(p, "outside") != "false":
                bad.append("plate %d has an object outside the plate" % n)
            bad += ["plate %d, slicer warning: %s" % (n, w.get("msg")) for w in p.findall("warning")]
            changes = sliced.get(n, {}).get("filament_change_times")
            L.append("| %d | %s | %s | %s | %s |" % (n, ", ".join(names), ", ".join("%.2f g %s" % (v, FILAMENTS[k - 1][0]) for k, v in sorted(grams.items())),
                                                S.hm(int(meta(p, "prediction"))), changes if changes is not None else "not reported"))
            # what the first layer of the G-code really lays down, per object and filament, against the STLs
            seen = first_layer(z.open("Metadata/plate_%d.gcode" % n))
            if len(names) != 1:             # sharing a plate: the boxes below would be of both objects together
                lines.append("- plate %d holds %d objects: first layer not compared per object" % (n, len(names)))
                bad += ["plate %d: no %s in the first layer" % (n, FILAMENTS[f - 1][0]) for f in want if f not in seen]
                continue
            for o in p.findall("object"):
                plain = who.get(int(o.get("identify_id")))
                if plain is None:
                    bad.append("plate %d: object %s has an id the project did not have" % (n, o.get("name")))
                    continue
                body = seen.get(LOGO[plain][0][1])
                for (stl, f), path in zip(LOGO[plain], files[plain]):
                    lo, hi = stl_box(path)
                    b = seen.get(f)
                    text = "plate %d, %s, filament %d (%s): STL %.1f x %.1f mm" % (n, stl, f, FILAMENTS[f - 1][0], hi[0] - lo[0], hi[1] - lo[1])
                    if b is None or body is None:
                        bad.append("plate %d: no %s extrusion for %s in the first layer" % (n, FILAMENTS[f - 1][0], stl))
                        lines.append("- " + text + ", NOTHING in the first layer")
                        continue
                    dx, dy = b[2] - b[0], b[3] - b[1]
                    lines.append("- " + text + ", first layer %.1f x %.1f mm (%.0f mm of filament) at X %.1f to %.1f, Y %.1f to %.1f" % (dx, dy, b[4], b[0], b[2], b[1], b[3]))
                    if f != LOGO[plain][0][1] and max(abs(a - c) for a, c in zip(sorted((dx, dy)), sorted((hi[0] - lo[0], hi[1] - lo[1])))) > 1.5:
                        bad.append("plate %d: %s is %.1f x %.1f mm in the first layer, the STL is %.1f x %.1f" % (n, stl, dx, dy, hi[0] - lo[0], hi[1] - lo[1]))
                    if not (body[0] - 0.5 <= b[0] and body[1] - 0.5 <= b[1] and b[2] <= body[2] + 0.5 and b[3] <= body[3] + 0.5):
                        bad.append("plate %d: %s lies outside its body in the first layer" % (n, stl))
        L += ["", "In all: " + ", ".join("%.2f g %s" % (v, FILAMENTS[k - 1][0]) for k, v in sorted(total.items()))
              + ", %s." % S.hm(sum(int(meta(p, "prediction")) for p in plates)), "",
              "First layer of the G-code, per object and filament (extrusion of the object itself, without tower and supports), against the size of the STL (the body's first layer is smaller than its STL where the edge is rounded):", ""] + lines
    L += ["", "Checks on the file: " + ("all passed (one object per group with its parts and filaments, every filament of each object used, "
                                        "every inlay in the first layer at the size of its STL and inside its body, prime tower on, nothing outside the plate)."
                                        if not bad else "FAILED: " + "; ".join(bad)), "",
          "Validation command: `%s`" % subprocess.list2cmdline(cmd).replace(work, "<work>"), "",
          "Nobody has looked at the layer preview of this file either: do that before printing, the first three layers above all.", ""]
    shutil.copyfile(final, LOGO_OUT)
    try:
        main_text = open(TABLE, encoding="utf-8").read()
    except OSError:
        main_text = ""
    write_md(main_text[:main_text.index(LOGO_HEAD)] if LOGO_HEAD in main_text else main_text, "\n".join(L))
    print("\n".join(L[4:]))
    print("%s\n%s" % (LOGO_OUT, TABLE))
    if "--keep-work" in argv:
        print("work folder kept: %s" % work)
    else:
        S.remove_tree(work)
    return 1 if bad else 0


def main(argv):
    if not os.path.isfile(S.EXE):
        raise SystemExit("Bambu Studio is not at %s (set BAMBU_STUDIO to its bambu-studio.exe)" % S.EXE)
    if "logo" in argv:
        return logo(argv)
    missing = [p for p in PARTS if not os.path.isfile(os.path.join(SRC, p + ".stl"))]
    if missing:
        raise SystemExit("no STL in %s for: %s" % (SRC, ", ".join(missing)))
    work = tempfile.mkdtemp(prefix="mw02_plates_")
    stock = profiles(work, dict(S.OVERRIDES["every part"], **S.OVERRIDES["supports " + S.S_NONE], **NO_TOWER))   # supports are switched on per object, the tower in rewrite()

    ids = list(PARTS)
    real = [os.path.join(SRC, p + ".stl") for p in ids]
    logo_files = [os.path.join(LOGO_SRC, stl + ".stl") for group in LOGO.values() for stl, _f in group]
    missing = [f for f in logo_files + list(PLAIN.values()) if not os.path.isfile(f)]
    if missing:
        raise SystemExit("no file %s (python logos.py, python doorpane.py, python kanotray.py, python sidedeck.py)" % ", ".join(missing))
    low = {p for p in ids if PARTS[p][3] == FILAMENTS[0][0] and S.stl_facts(os.path.join(SRC, p + ".stl"))[0][2] <= S.COLOUR_Z[0] + 1e-6}
    os.mkdir(os.path.join(work, "padded"))
    pad = pad_of
    shown = [padded(p, os.path.join(work, "padded"), pad(p), TOWER_ROOM if p in S.COLOUR_PARTS else 0.0) if pad(p) or p in S.COLOUR_PARTS else f for p, f in zip(ids, real)]
    print("arranging %d parts ..." % len(ids))
    layouts = []
    for k, pick in enumerate((lambda p: not SECOND_RUN(p), SECOND_RUN), 1):     # the layout is geometry only: PLA in every slot. With PETG slots the arranger no longer places the base halves
        part = [(f, ARRANGE_ONLY if p in S.COLOUR_PARTS else ARRANGE_AS.get(p, filament_of(p))) for p, f in zip(ids, shown) if pick(p)]
        studio(work, "layout%d.3mf" % k, ([f for f, _s in part], [n for _f, n in part]), filaments=5, one_profile=True)
        layouts.append(os.path.join(work, "layout%d.3mf" % k))
    studio(work, "container.3mf", (real + list(PLAIN.values()), [filament_of(p) for p in ids] + [filament_of(o) for o in PLAIN]), filaments=4)
    print("assembling the logo objects ...")
    studio(work, "assembled.3mf", (logo_files, [f for group in LOGO.values() for _stl, f in group]), filaments=len(FILAMENTS), extra=("--assemble",))
    split_assembly(os.path.join(work, "assembled.3mf"), os.path.join(work, "logo.3mf"))
    towers = rewrite(layouts, os.path.join(work, "container.3mf"), os.path.join(work, "MW02_all_plates.3mf"), stock, os.path.join(work, "logo.3mf"))
    print("slicing the project ...")
    cmd, result = studio(work, "MW02_all_plates_sliced.3mf", [os.path.join(work, "MW02_all_plates.3mf")], extra=("--slice", "0"))
    final = os.path.join(work, "MW02_all_plates_sliced.3mf")
    rows, bad = check(final, result, stock, towers)
    shutil.copyfile(final, OUT)
    write_table(rows, bad, subprocess.list2cmdline(cmd).replace(work, "<work>"))
    for r in rows:
        print("%2d  %-52s %8s g %8s  %s" % (r["plate"], r["name"], r["grams"], S.hm(r["seconds"] or 0), ", ".join(r["parts"])))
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
