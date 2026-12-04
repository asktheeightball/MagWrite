#!/usr/bin/env python3
"""Slice the print-frame STLs with Bambu Studio's command line, one part per run, and collect weights, times and warnings.

  python slice.py [ID ...] [--src DIR] [--out DIR] [--timeout S] [--bed-type NAME] [--keep-work]

  no ID         every <src>/<id>.stl whose id is in manufacture.PARTS, plus cp* and optional_* (PETG, supports from the plate)
  ID ...        only these; an id that is not in PARTS is sliced as PETG with supports from the plate. The JSON files are
                merged: parts sliced earlier stay in them
  --src DIR     the STLs, already in print orientation      (default manufacturing/print; plate_fit.json is one folder up)
  --out DIR     the sliced projects                         (default manufacturing/sliced)
  --timeout S   hard limit per part in seconds              (default 900; the whole process tree is killed)
  --bed-type T  plate the filament is checked against       (default "Textured PEI Plate")
  --keep-work   keep <out>/_work/<id>/ (flattened profiles, result.json, console text) instead of deleting it

Writes <out>/<id>.3mf (model, settings and Metadata/plate_1.gcode), <out>/../slicer_results.json and
<out>/../slicer_weights.json, and prints a table. Exit status 0 only if every part sliced.

How Bambu Studio 02.09.02.62 behaves from the command line, found by running it on this machine:
- It reads full configurations only. The stock profiles are chains: "inherits" names the parent and "include" names
  templates (start G-code, per-extruder filament defaults). Flattened here as parent, then templates, then own keys.
- The process goes in as a user preset that inherits the stock one and lists the keys it changes, the form the program
  uses for a modified preset. The kept 3mf then names the stock process as the parent and the overrides as differences.
- The default plate is the Cool Plate and PETG has no temperature for it: without --curr-bed-type the run ends with -61.
- 100 % infill is refused with gyroid (-18, "invalid parameter value"), so a 100 % part gets rectilinear ("zig-zag").
- It prints nothing to stdout or stderr, whatever --debug says. Its errors and warnings are in result.json in the output
  folder. A rejected flag ends with exit code -2 and no result.json at all.
- --arrange 1 centres the part and may turn it about Z: a part too big for the arranger's margins (wider when supports
  are on) is turned 45 or 90 degrees to fit, or refused with -50, and it also turns some small parts for reasons of its
  own (the round feet, by 45 degrees). A turn is noted in the entry; tipping or scaling would be an error.
- "grams" is all the filament of the job as the program reports it: the part, its supports, a brim if the profile's
  automatic brim decides on one, and what it counts of the start sequence's purge ("start_purge_grams", 0.33 g, the same
  for every part). "part_grams" and "support_grams" are summed here from the G-code, feature by feature.
- "layers" is the program's count and includes the layers that hold only support, printed at heights of their own.
  "object_layers" counts the layers the part is in. "layer_height" and "first_layer" are measured on those.
- "seconds" and "time" are the program's total for the job, about 7 minutes of start sequence included; "model_seconds"
  is the printing alone.
- A wall too thin to print (0.4 mm and under, in a test) is left out and no warning is given. The one trace visible here
  is a part whose last layer ("printed_height") is below the top of its STL, and that is put in the entry's notes. A thin
  wall lower down goes unnoticed: "warnings": [] does not mean every wall printed.
Every entry is checked against the G-code's own settings block: an override that did not arrive there is an error.
"warnings" holds Bambu Studio's own text and nothing else; what this script noticed is in "notes".
"""
import collections
import ctypes
import decimal
import io
import json
import math
import os
import re
import shutil
import signal
import struct
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
import zipfile

import manufacture
from manufacture import PARTS, S_NONE, S_PLATE

HERE = os.path.dirname(os.path.abspath(__file__))
EXE = os.environ.get("BAMBU_STUDIO") or r"C:\Program Files\Bambu Studio\bambu-studio.exe"
PRINTER = "Bambu Lab X1 Carbon 0.4 nozzle"
PROCESS = "0.20mm Standard @BBL X1C"
FILAMENTS = ("Bambu PETG Basic @BBL X1C", "Generic PETG", "Bambu PLA Basic @BBL X1C")      # first one that exists; the owner prints in PETG (2026-12-02)
BED_TYPE = "Textured PEI Plate"
TIMEOUT = 900

# changes on top of the stock process; brim stays on the profile's default
OVERRIDES = {
    # first layer at 30 mm/s (stock: walls 50, fill 105): on 2026-12-04 the owner's plate 5 tore its first layer up in PETG
    "every part": {"wall_loops": "4", "sparse_infill_density": "25%", "sparse_infill_pattern": "gyroid",
                   "initial_layer_speed": "30", "initial_layer_infill_speed": "30"},
    # (normal supports with support_expansion -1.0 were used until 2026-12-02: they fused to the base halves)
    "supports " + S_PLATE: {"enable_support": "1", "support_type": "tree(auto)", "support_on_build_plate_only": "1"},   # tree only: the owner's first print (base halves, 2026-12-02) could not be freed of normal supports
    "supports " + S_NONE: {"enable_support": "0"},
    "audio_door": {"sparse_infill_density": "100%", "sparse_infill_pattern": "zig-zag"},
}
COLOUR_Z = (6.0, 8.0)                       # the base changes colour at these heights
COLOUR_PARTS = ("base_l", "base_r")
EXTRA = ("cp", "optional_")                 # files that are not in PARTS but are sliced all the same
NOT_PART = ("Custom", "Support", "Support interface", "Support transition", "Brim", "Skirt", "Prime tower", "Flush")
E_WORD = re.compile(rb" E(-?\d*\.?\d+)")


# ---------------------------------------------------------------- stock profiles, flattened
def exe_version(path):
    """File version of the program, written the way Bambu Studio writes it (02.09.02.62); None if it cannot be read."""
    try:
        api = ctypes.windll.version
        n = api.GetFileVersionInfoSizeW(path, None)
        buf = ctypes.create_string_buffer(n)
        ptr, size = ctypes.c_void_p(), ctypes.c_uint()
        if not n or not api.GetFileVersionInfoW(path, 0, n, buf) or not api.VerQueryValueW(buf, "\\", ctypes.byref(ptr), ctypes.byref(size)):
            return None
        ms, ls = struct.unpack_from("<II", ctypes.string_at(ptr.value, size.value), 8)
        return "%02d.%02d.%02d.%02d" % (ms >> 16, ms & 0xFFFF, ls >> 16, ls & 0xFFFF)
    except Exception:
        return None


def profile_root():
    """The BBL profile folder: the one installed with the program, or the copy the GUI keeps under %APPDATA% if that is newer."""
    best = None
    for base in (os.path.join(os.path.dirname(EXE), "resources", "profiles"), os.path.join(os.environ.get("APPDATA", ""), "BambuStudio", "system")):
        try:
            version = json.load(open(os.path.join(base, "BBL.json"), encoding="utf-8"))["version"]
        except (OSError, ValueError, KeyError):
            continue
        key = tuple(int(n) for n in re.findall(r"\d+", version))
        if os.path.isdir(os.path.join(base, "BBL")) and (best is None or key > best[0]):
            best = (key, version, os.path.join(base, "BBL"))
    if best is None:
        raise SystemExit("no BBL profiles found beside %s or under %%APPDATA%%\\BambuStudio\\system" % EXE)
    return best[2], best[1]


class Profiles:
    """Stock profiles by name. A profile's file is named after it; reading the whole folder is the fallback."""

    def __init__(self, root):
        self.root, self.seen, self.all = root, {}, {}

    def read(self, path):
        try:
            d = json.load(open(path, encoding="utf-8"))
        except (OSError, ValueError):
            return None
        return d if isinstance(d, dict) else None

    def has(self, kind, name):
        return self.find(kind, name) is not None

    def find(self, kind, name):
        if (kind, name) not in self.seen:
            d = self.read(os.path.join(self.root, kind, name + ".json"))
            if d is None or d.get("name") != name:
                if kind not in self.all:
                    self.all[kind] = {}
                    for folder, _dirs, files in os.walk(os.path.join(self.root, kind)):
                        for f in sorted(files):
                            e = self.read(os.path.join(folder, f)) if f.endswith(".json") else None
                            if e and e.get("name"):
                                self.all[kind].setdefault(e["name"], e)
                d = self.all[kind].get(name)
            self.seen[kind, name] = d
        return self.seen[kind, name]

    def flat(self, kind, name, chain=()):
        """One full configuration: the parent chain, then the templates named in "include", then the profile's own keys."""
        d = self.find(kind, name)
        if d is None or name in chain:
            raise SystemExit("%s profile %r %s (%s)" % (kind, name, "inherits from itself" if d else "not found", self.root))
        out = self.flat(kind, d["inherits"], chain + (name,)) if d.get("inherits") else {}
        for inc in d.get("include") or []:
            out.update({k: v for k, v in self.flat(kind, inc, chain + (name,)).items()
                        if k not in ("type", "name", "from", "instantiation", "setting_id", "filament_id", "description")})
        out.update({k: v for k, v in d.items() if k not in ("inherits", "include")})
        out["inherits"] = ""
        return out


def process_for(stock, changes):
    """The stock process with the changes, as a user preset that inherits it and says which keys differ."""
    cfg = dict(stock)
    cfg.update(changes)
    differ = sorted(k for k, v in changes.items() if stock.get(k) != v)
    if differ:
        solid = cfg["sparse_infill_density"] == "100%"
        cfg.pop("setting_id", None)         # the stock preset's id; this one is not that preset
        cfg.update({                        # a name with letters, digits, spaces and dashes only: it may end up as a file name in the GUI
            "name": "MW02 %.2fmm %s walls %s %s %s" % (float(cfg["layer_height"]), cfg["wall_loops"], cfg["sparse_infill_density"].rstrip("%"),
                                                       "solid" if solid else cfg["sparse_infill_pattern"],
                                                       "supports-from-plate" if cfg["enable_support"] == "1" else "no-supports"),
            "from": "User", "inherits": stock["name"], "different_settings_to_system": [";".join(differ)]})
    return cfg


def changes_for(pid, support):
    out = dict(OVERRIDES["every part"])
    out.update(OVERRIDES["supports " + support])
    out.update(OVERRIDES.get(pid, {}))
    return out


# ---------------------------------------------------------------- one run of Bambu Studio
def command(work, pid, stl, bed):
    """The command line for one part. The 3mf name is relative: Bambu Studio puts it in --outputdir."""
    return [EXE, "--orient", "0", "--arrange", "1", "--curr-bed-type", bed,
            "--load-settings", os.path.join(work, "machine.json") + ";" + os.path.join(work, "process.json"),
            "--load-filaments", os.path.join(work, "filament.json"), "--slice", "0", "--debug", "2",
            "--outputdir", work, "--export-3mf", pid + ".3mf", stl]


def kill_tree(p):
    """Stop the program and everything it started. taskkill takes the children; kill() is there if taskkill fails."""
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        else:
            os.killpg(p.pid, signal.SIGKILL)
    except (OSError, subprocess.SubprocessError):
        pass
    if p.poll() is None:
        try:
            p.kill()
        except OSError:
            pass
    try:
        p.wait(30)
    except subprocess.TimeoutExpired:
        pass


def remove_tree(path):
    """Delete a work folder. A process that was just killed can hold its files a moment longer, so try for a few seconds."""
    for _ in range(40):
        shutil.rmtree(path, ignore_errors=True)
        if not os.path.exists(path):
            return
        time.sleep(0.25)


def run(cmd, work, timeout):
    """Run with a hard time limit. Returns (exit code or None after a timeout, console text, seconds)."""
    log = os.path.join(work, "console.txt")
    t0 = time.time()
    with open(log, "wb") as fh:
        p = subprocess.Popen(cmd, cwd=work, stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT, start_new_session=os.name != "nt")
        try:
            code = p.wait(timeout)
        except subprocess.TimeoutExpired:
            kill_tree(p)
            code = None
        except BaseException:               # Ctrl+C: do not leave a slicer running
            kill_tree(p)
            raise
    if code is not None and code > 0x7FFFFFFF:
        code -= 1 << 32                     # Windows hands a negative exit code back unsigned
    return code, open(log, "rb").read().decode("utf-8", "replace"), time.time() - t0


def clock(text):
    """'1d 2h 3m 4s' -> seconds."""
    return sum(int(n) * {"d": 86400, "h": 3600, "m": 60, "s": 1}[u] for n, u in re.findall(r"(\d+)\s*([dhms])", text))


def hm(seconds):
    m = int(round(seconds / 60.0))
    return "%dh%02dm" % (m // 60, m % 60) if m >= 60 else "%dm" % m


def scan_gcode(data):
    """One pass over a Bambu Studio G-code: header block, settings block, layer table and filament per feature.

    Extrusion is relative (M83). A retraction is paid back by the next positive E before anything counts as printed, so
    each feature is charged with what it laid down and nothing else. A "; FEATURE:" line is written only when the feature
    changes, not at every layer, so a layer belongs to the part if part material is laid down in it, whatever it says."""
    head, cfg, used, layers = [], {}, collections.defaultdict(float), []
    block, feat, part, rel, owed = None, "Custom", False, None, 0.0
    for ln in io.BytesIO(data):
        c = ln[:1]
        if c == b"G":
            if ln[2:3] == b" " and ln[1:2] in (b"1", b"2", b"3", b"0"):
                m = E_WORD.search(ln.split(b";", 1)[0])
                if m:
                    e = float(m.group(1))
                    if e < 0:
                        owed -= e
                    else:
                        back = min(owed, e)
                        owed -= back
                        if e > back:
                            used[feat] += e - back
                            if part and layers:
                                layers[-1][1] += e - back
        elif c == b";":
            if ln.startswith(b"; FEATURE: "):
                feat = ln[11:].strip().decode("ascii", "replace")
                part = feat not in NOT_PART
            elif ln.startswith(b"; CHANGE_LAYER"):
                layers.append([None, 0.0])
            elif ln.startswith(b"; Z_HEIGHT: "):
                if layers and layers[-1][0] is None:
                    layers[-1][0] = float(ln[12:])
            elif block:
                if b"_BLOCK_END" in ln:
                    block = None
                elif block == "HEADER":
                    head.append(ln.decode("utf-8", "replace"))
                else:
                    k, sep, v = ln[2:].decode("utf-8", "replace").partition(" = ")
                    if sep:
                        cfg[k.strip()] = v.strip()
            elif ln.startswith(b"; HEADER_BLOCK_START"):
                block = "HEADER"
            elif ln.startswith(b"; CONFIG_BLOCK_START"):
                block = "CONFIG"
        elif c == b"M":
            if ln.startswith(b"M83"):
                rel = True
            elif ln.startswith(b"M82"):
                rel = False
    head = "".join(head)

    def num(pattern, cast=float):
        m = re.search(pattern, head)
        return cast(m.group(1)) if m else None

    def total(pattern):                      # one number per filament, comma separated
        m = re.search(pattern, head)
        return sum(float(v) for v in m.group(1).split(",")) if m else None

    return {
        "version": num(r"BambuStudio (\S+)", str), "seconds": num(r"total estimated time:\s*([^;\r\n]+)", clock),
        "model_seconds": num(r"model printing time:\s*([^;\r\n]+)", clock), "layers": num(r"total layer number:\s*(\d+)", int),
        "mm": total(r"total filament length \[mm\]\s*:\s*([\d.,]+)"), "grams": total(r"total filament weight \[g\]\s*:\s*([\d.,]+)"),
        "density": num(r"filament_density:\s*([\d.]+)"), "diameter": num(r"filament_diameter:\s*([\d.]+)"),
        # a layer is the part's if it holds more part filament than a retraction's rounding can leave behind (5 microns of it)
        "cfg": cfg, "used": dict(used), "relative": rel, "rows": [(z, mm > 0.005) for z, mm in layers if z is not None],
    }


def stl_facts(path):
    """(size of a binary STL or None, the geometry revision manufacture.write_stl put in its header or None)."""
    data = open(path, "rb").read()
    m = re.search(rb" rev (\S+)", data[:80].split(b"\0")[0])
    rev = m.group(1).decode("ascii", "replace") if m else None
    n = struct.unpack_from("<I", data, 80)[0] if len(data) >= 84 else 0
    if not n or len(data) != 84 + 50 * n:
        return None, rev
    lo, hi = [math.inf] * 3, [-math.inf] * 3
    for t in struct.iter_unpack("<12fH", data[84:]):
        for i in range(3):
            lo[i] = min(lo[i], t[3 + i], t[6 + i], t[9 + i])
            hi[i] = max(hi[i], t[3 + i], t[6 + i], t[9 + i])
    return [hi[i] - lo[i] for i in range(3)], rev


def same(a, b):
    """Setting values as the G-code prints them against what was asked for: '25%' is '25%', '0.20' is '0.2'."""
    try:
        return abs(float(str(a).rstrip("%")) - float(str(b).rstrip("%"))) < 1e-9 and str(a).endswith("%") == str(b).endswith("%")
    except ValueError:
        return str(a).strip().strip('"') == str(b).strip().strip('"')


def slice_part(pid, stl, support, ctx):
    """Slice one STL. Returns its entry for slicer_results.json; never raises for something the slicer did."""
    rec = {"ok": False, "grams": None, "metres": None, "time": None, "seconds": None, "layers": None, "layer_height": None, "first_layer": None,
           "supports": None, "warnings": [], "error": None, "part_grams": None, "support_grams": None, "model_seconds": None, "object_layers": None,
           "printed_height": None, "support_setting": support, "notes": []}
    target = os.path.join(ctx["out"], pid + ".3mf")
    if os.path.exists(target):
        os.remove(target)                   # it is being sliced again: a failure must not leave the old one looking current
    if not stl or not os.path.isfile(stl):
        rec["error"] = "no file %s" % os.path.join(ctx["src"], pid + ".stl")
        return rec
    if pid not in PARTS:
        rec["notes"].append("not in manufacture.PARTS: PETG, supports %s" % support)
    try:
        size, rev = stl_facts(stl)
    except (OSError, struct.error) as e:
        rec["error"] = "could not read %s: %s" % (stl, e)
        return rec
    if rev and ctx["rev"] and rev != ctx["rev"]:
        rec["notes"].append("the STL header says geometry revision %s, plate_fit.json says %s" % (rev, ctx["rev"]))
    work = os.path.join(ctx["out"], "_work", pid)
    remove_tree(work)
    os.makedirs(work)
    changes = changes_for(pid, support)
    for kind, cfg in (("machine", ctx["machine"]), ("process", process_for(ctx["process"], changes)), ("filament", ctx["filament"])):
        with open(os.path.join(work, kind + ".json"), "w", encoding="utf-8") as fh:
            json.dump(cfg, fh, indent=1)
    try:
        code, console, took = run(command(work, pid, stl, ctx["bed"]), work, ctx["timeout"])
    except OSError as e:
        rec["error"] = "could not start %s: %s" % (EXE, e)
        return rec
    rec["slicing_seconds"] = round(took, 1)
    try:
        result = json.load(open(os.path.join(work, "result.json"), encoding="utf-8"))
    except (OSError, ValueError):
        result = {}
    plates = result.get("sliced_plates") or []
    for plate in plates:
        rec["warnings"] += [w.strip() for w in str(plate.get("warning_message") or "").splitlines() if w.strip()]
    rec["warnings"] += ["console: " + ln.strip() for ln in console.splitlines() if ln.strip()][-40:]
    made = os.path.join(work, pid + ".3mf")
    if code is None:
        rec["error"] = "timeout: no result after %d s, process tree killed" % ctx["timeout"]
    elif code != 0 or result.get("return_code", 0) != 0:
        text = str(result.get("error_string") or "").strip()
        rec["error"] = "Bambu Studio returned %s: %s" % (result.get("return_code", code), text or "no result.json was written (a rejected command line ends like this)")
    elif not os.path.isfile(made):
        rec["error"] = "Bambu Studio returned 0 but wrote no %s.3mf" % pid
    else:
        try:
            read_project(made, pid, rec, changes, size, plates, ctx)
        except (OSError, ValueError, KeyError, zipfile.BadZipFile, ET.ParseError) as e:
            rec["error"] = "could not read the sliced project: %s: %s" % (type(e).__name__, e)
        if os.path.isfile(made):
            os.replace(made, target)        # kept even when it failed a check here: the error says why
    rec["ok"] = rec["error"] is None
    if not ctx["keep"]:
        remove_tree(work)
    return rec


def read_project(path, pid, rec, changes, size, plates, ctx):
    """Fill the entry from the G-code inside the sliced 3mf, and check that it is the job that was asked for."""
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if re.fullmatch(r"Metadata/plate_\d+\.gcode", n)]
        if len(names) != 1:
            raise ValueError("expected one Metadata/plate_N.gcode in the 3mf, found %s" % (names or "none"))
        g = scan_gcode(z.read(names[0]))
        if "Metadata/slice_info.config" in z.namelist():
            for w in ET.fromstring(z.read("Metadata/slice_info.config")).iter("warning"):
                rec["warnings"].append("%s (level %s, code %s)" % (w.get("msg"), w.get("level"), w.get("error_code")))
        placed = re.findall(rb'<item\b[^>]*\btransform="([^"]+)"', z.read("3D/3dmodel.model")) if "3D/3dmodel.model" in z.namelist() else []
    missing = [k for k in ("seconds", "layers", "mm", "grams", "density", "diameter") if g[k] is None]
    if missing or not g["rows"]:
        raise ValueError("the G-code header has no %s" % ", ".join(missing or ["layers"]))
    if g["version"]:
        ctx["versions"].add(g["version"])
    tops = [z for z, part in g["rows"] if part]                                # top of every layer the part itself is in
    if not tops:
        raise ValueError("no layer of the G-code prints the part")
    steps = collections.Counter(round(b - a, 4) for a, b in zip(tops, tops[1:]))
    support_mm = sum(v for k, v in g["used"].items() if k.startswith("Support"))
    part_mm = sum(v for k, v in g["used"].items() if k not in NOT_PART)
    per_mm = math.pi * g["diameter"] ** 2 / 4 * g["density"] / 1000.0          # grams per mm of filament
    rec.update({
        "grams": round(g["grams"], 2), "metres": round(g["mm"] / 1000.0, 3), "time": hm(g["seconds"]), "seconds": int(g["seconds"]),
        "layers": g["layers"], "layer_height": steps.most_common(1)[0][0] if steps else float(g["cfg"].get("layer_height", tops[0])),
        "first_layer": round(tops[0], 4), "supports": support_mm > 0.005, "model_seconds": g["model_seconds"],
        "object_layers": len(tops), "printed_height": round(tops[-1], 4)})
    if g["relative"]:
        rec["part_grams"], rec["support_grams"] = round(part_mm * per_mm, 2), round(support_mm * per_mm, 2)
        # What is left of the header's total once every feature is taken off is what it counts of the start sequence. That is
        # the same for every part (109.71 mm on this printer, to 0.01 mm over twenty test jobs), which checks the sums above.
        rest = g["mm"] - sum(v for k, v in g["used"].items() if k != "Custom")
        ctx["start"][pid] = (rest, per_mm)
        if not -1.0 <= rest <= g["used"].get("Custom", 0.0) + 1.0:
            rec["notes"].append("filament summed per feature does not add up to the header (%.1f mm apart): part_grams is unreliable" % rest)
    else:
        rec["notes"].append("the G-code is not in relative extrusion: part_grams and support_grams not worked out")
    if len(g["rows"]) != g["layers"]:
        rec["notes"].append("header says %d layers, the G-code changes layer %d times" % (g["layers"], len(g["rows"])))
    if len(tops) != g["layers"]:
        rec["notes"].append("%d of the %d layers hold only support, at heights of their own" % (g["layers"] - len(tops), g["layers"]))
    if len(steps) > 1:
        rec["notes"].append("layer heights vary: %s" % ", ".join("%g mm x %d" % kv for kv in steps.most_common(4)))
    for k, want in (("layer_height", rec["layer_height"]), ("initial_layer_print_height", rec["first_layer"])):
        if k in g["cfg"] and want is not None and abs(float(g["cfg"][k]) - want) > 1e-4:
            rec["notes"].append("%s is %s in the settings but %g in the G-code" % (k, g["cfg"][k], want))
    if rec["supports"] != (changes["enable_support"] == "1"):
        rec["notes"].append("supports were enabled but the slicer found nothing to support" if not rec["supports"] else "supports printed although disabled")
    if pid in COLOUR_PARTS:                 # where the colour changes land in this G-code; gcode_layer counts support layers too
        rec["colour_change"] = {"%.1f" % z: {"on_layer_boundary": any(abs(t - z) < 1e-4 for t in tops),
                                             "gcode_layer": next((i + 1 for i, (t, _p) in enumerate(g["rows"]) if abs(t - z) < 1e-4), None)} for z in COLOUR_Z}
    # is it the job that was asked for?
    wrong = ["%s is %s, not %s" % (k, g["cfg"].get(k, "missing"), v) for k, v in sorted(changes.items()) if not same(g["cfg"].get(k, ""), v)]
    if g["cfg"].get("curr_bed_type", ctx["bed"]) != ctx["bed"]:
        wrong.append("curr_bed_type is %s, not %s" % (g["cfg"]["curr_bed_type"], ctx["bed"]))
    # The arranger centres the part and may turn it about Z when it does not fit as it lies. It must not tip it over or scale it.
    if len(placed) > 1:
        wrong.append("%d objects on the plate, not 1" % len(placed))
    elif not placed or len(placed[0].split()) != 12:
        rec["notes"].append("the 3mf does not say how the part was placed: not checked for a turn by the arranger")
    else:
        m = [float(v) for v in placed[0].split()]           # 3MF: three rows of the rotation, then the translation
        if abs(m[8] - 1) > 1e-6 or max(abs(m[2]), abs(m[5]), abs(m[6]), abs(m[7])) > 1e-6 or abs(math.hypot(m[0], m[1]) - 1) > 1e-6:
            wrong.append("Bambu Studio tipped or scaled the part: transform %s" % placed[0].decode("ascii", "replace"))
        elif abs(math.degrees(math.atan2(m[1], m[0]))) > 0.01:
            rec["notes"].append("turned %.4g degrees about Z by the arranger (its own choice of placement; the part is not tipped or scaled)"
                                % math.degrees(math.atan2(m[1], m[0])))
    for h in [o["bbox"]["height"] for p in plates for o in p.get("objects", []) if "height" in o.get("bbox", {})] if size else []:
        if abs(h - size[2]) > 0.05:
            wrong.append("the STL is %.2f tall, Bambu Studio's object is %.2f" % (size[2], h))
    if size and abs(tops[-1] - size[2]) > rec["layer_height"] * 1.01:     # the header's max_z_height is the model's, not the print's
        rec["notes"].append("the STL is %.2f tall but the part's last layer is at %.2f: the slicer printed nothing of it above that "
                            "(it drops walls too thin to print and says nothing)" % (size[2], tops[-1]))
    if wrong:
        rec["error"] = "sliced, but not as asked: " + "; ".join(wrong)


# ---------------------------------------------------------------- the two JSON files
def colour_change(stock):
    """Are the base's colour changes on layer boundaries? Worked out from the flattened stock process."""
    D = decimal.Decimal
    h, h0 = D(str(stock["layer_height"])), D(str(stock["initial_layer_print_height"]))
    rows = []
    for z in COLOUR_Z:
        n = (D(str(z)) - h0) / h            # layers above the first one, if z is a boundary
        if n >= 0 and n == n.to_integral_value():
            rows.append({"z": z, "on_layer_boundary": True, "layers_below": int(n) + 1, "first_layer_above": int(n) + 2})
        else:
            k = int(n.to_integral_value(rounding=decimal.ROUND_FLOOR)) + 2 if n >= 0 else 1
            rows.append({"z": z, "on_layer_boundary": False, "inside_layer": k, "layer_from_to": [float(h0 + h * (k - 2)) if k > 1 else 0.0, float(h0 + h * (k - 1))]})
    return {"layer_height": float(h), "first_layer": float(h0), "adaptive_layer_height": str(stock.get("adaptive_layer_height", "0")) == "1",
            "source": "flattened process profile %s" % stock["name"], "heights": rows}


def load(path):
    try:
        d = json.load(open(path, encoding="utf-8"))
        return d if isinstance(d, dict) else None
    except (OSError, ValueError):
        return None


def save(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
        fh.write("\n")
    for attempt in range(40):                   # on Windows another process (a scanner, an indexer) may hold the old file for a moment
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if attempt == 39:
                raise
            time.sleep(0.25)


def write_results(folder, head, parts):
    order = [p for p in PARTS if p in parts] + sorted(p for p in parts if p not in PARTS)
    doc = dict(head)
    doc["colour_change"] = dict(head["colour_change"])
    checked = {p: parts[p]["colour_change"] for p in order if parts[p].get("colour_change")}
    if checked:
        doc["colour_change"]["in_gcode"] = checked
    doc["parts"] = {p: parts[p] for p in order}
    save(os.path.join(folder, "slicer_results.json"), doc)
    good = [p for p in order if parts[p]["ok"]]
    save(os.path.join(folder, "slicer_weights.json"), {
        "geometry_rev": head["geometry_rev"], "grams": {p: parts[p]["grams"] for p in good},
        "part_grams": {p: parts[p]["part_grams"] for p in good if parts[p].get("part_grams") is not None}})


def main(argv):
    ids, opt = [], {"--src": os.path.join(HERE, "manufacturing", "print"), "--out": os.path.join(HERE, "manufacturing", "sliced"),
                    "--timeout": str(TIMEOUT), "--bed-type": BED_TYPE}
    keep, i = False, 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print(__doc__)
            return 0
        if a == "--keep-work":
            keep = True
        elif a in opt:
            if i + 1 == len(argv):
                raise SystemExit("%s needs a value" % a)
            opt[a] = argv[i + 1]
            i += 1
        elif a.startswith("-"):
            raise SystemExit("unknown option %s\n\n  python slice.py [ID ...] [--src DIR] [--out DIR] [--timeout S] [--bed-type NAME] [--keep-work]" % a)
        else:
            a = a[:-4] if a.lower().endswith(".stl") else a
            if a not in ids:
                ids.append(a)
        i += 1
    src, out = os.path.abspath(opt["--src"]), os.path.abspath(opt["--out"])
    folder = os.path.dirname(out)
    if not opt["--timeout"].isdigit() or int(opt["--timeout"]) < 1:
        raise SystemExit("--timeout wants whole seconds, not %r" % opt["--timeout"])
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")            # a warning may hold a character the console cannot show
    if not os.path.isfile(EXE):
        raise SystemExit("Bambu Studio is not at %s (set BAMBU_STUDIO to its bambu-studio.exe)" % EXE)
    if not os.path.isdir(src):
        raise SystemExit("no folder %s" % src)

    have = {f[:-4]: os.path.join(src, f) for f in sorted(os.listdir(src)) if f.lower().endswith(".stl")}
    if ids:
        todo = ids
    else:
        todo = [p for p in PARTS if p in have] + sorted(s for s in have if s not in PARTS and s.startswith(EXTRA))
        skipped = sorted(s for s in have if s not in todo)
        if skipped:
            print("not sliced, neither a part nor cp*/optional_*: " + ", ".join(skipped))
        if not todo:
            raise SystemExit("nothing to slice in %s" % src)
    strange = sorted({PARTS[p][4] for p in todo if p in PARTS and "supports " + PARTS[p][4] not in OVERRIDES})
    if strange:
        raise SystemExit("manufacture.PARTS asks for supports %s: OVERRIDES in slice.py has no settings for that" % ", ".join(map(repr, strange)))

    root, bundle = profile_root()
    prof = Profiles(root)
    filament = next((f for f in FILAMENTS if prof.has("filament", f)), None)
    if filament is None:
        raise SystemExit("none of the filament profiles %s under %s" % (", ".join(FILAMENTS), root))
    fit = load(os.path.join(os.path.dirname(src), "plate_fit.json")) or {}
    stock = prof.flat("process", PROCESS)
    version = exe_version(EXE)
    ctx = {"src": src, "out": out, "timeout": int(opt["--timeout"]), "bed": opt["--bed-type"], "keep": keep, "rev": fit.get("geometry_rev"),
           "machine": prof.flat("machine", PRINTER), "process": stock, "filament": prof.flat("filament", filament), "versions": set(), "start": {}}
    head = {
        "geometry_rev": fit.get("geometry_rev"), "slicer": "Bambu Studio %s" % (version or "version unknown"), "printer": PRINTER, "process": PROCESS,
        "filament": filament, "overrides": OVERRIDES, "bed_type": ctx["bed"], "profiles": "BBL %s, %s" % (bundle, root),
        "command": subprocess.list2cmdline(command("<work>", "<id>", os.path.join("<src>", "<id>.stl"), ctx["bed"])),
        "colour_change": colour_change(stock)}
    same_job = ("geometry_rev", "slicer", "printer", "process", "filament", "overrides", "bed_type")
    parts = {}
    old = load(os.path.join(folder, "slicer_results.json")) if ids else None
    if old and isinstance(old.get("parts"), dict):
        changed = [k for k in same_job if old.get(k) != head[k] and (k != "slicer" or version)]
        if changed:
            print("slicer_results.json was made with another %s: its %d parts are dropped, not merged" % (", ".join(changed), len(old["parts"])))
        else:
            parts = old["parts"]
            head["start_purge_grams"] = old.get("start_purge_grams")
    os.makedirs(out, exist_ok=True)
    head["no_stl"] = [p for p in PARTS if p not in have]
    if not ids:
        if head["no_stl"]:
            print("%d parts of manufacture.PARTS have no STL in %s: %s" % (len(head["no_stl"]), src, ", ".join(head["no_stl"])))
        stray = sorted(f for f in os.listdir(out) if f.lower().endswith(".3mf") and f[:-4] not in todo)
        if stray:
            print("left in %s by earlier runs and not part of this one: %s" % (out, ", ".join(stray)))

    print("%s, %s, %s, %s, bed %s" % (head["slicer"], PRINTER, PROCESS, filament, ctx["bed"]))
    done, usual = [], None
    try:
        for n, pid in enumerate(todo, 1):
            support = PARTS[pid][4] if pid in PARTS else S_PLATE
            print("[%d/%d] %s ..." % (n, len(todo), pid), end=" ", flush=True)
            rec = slice_part(pid, have.get(pid), support, ctx)
            done.append((pid, rec))
            if pid in PARTS or pid in have:
                parts[pid] = rec            # a mistyped id is reported below but not kept in the files
            else:
                parts.pop(pid, None)
            print("%.2f g, %s, sliced in %.0f s" % (rec["grams"], rec["time"], rec["slicing_seconds"]) if rec["ok"] else "FAILED: %s" % rec["error"], flush=True)
            if len(ctx["versions"]) == 1 and head["slicer"] != "Bambu Studio %s" % min(ctx["versions"]):
                head["slicer"] = "Bambu Studio %s" % min(ctx["versions"])      # what the G-code itself says made it
            if ctx["start"]:
                usual = sorted(ctx["start"].values())[len(ctx["start"]) // 2]
                head["start_purge_grams"] = round(usual[0] * usual[1], 2)
            write_results(folder, head, parts)
        odd = [p for p, (rest, _g) in ctx["start"].items() if abs(rest - usual[0]) > 0.5 and p in parts]
        for p in odd:
            parts[p]["notes"].append("the start sequence comes to %.1f mm of filament here and %.1f mm in the other parts: part_grams is unreliable"
                                     % (ctx["start"][p][0], usual[0]))
        if odd:
            write_results(folder, head, parts)
    except KeyboardInterrupt:
        print("\ninterrupted: results so far are written")
    finally:
        if not keep:
            remove_tree(os.path.join(out, "_work"))

    print("\n%-18s %-4s %9s %8s %7s %9s" % ("id", "ok", "grams", "time", "layers", "warnings"))
    for pid, r in done:
        print("%-18s %-4s %9s %8s %7s %9d" % (pid, "yes" if r["ok"] else "NO", "%.2f" % r["grams"] if r["grams"] is not None else "-", r["time"] or "-",
                                             r["layers"] if r["layers"] is not None else "-", len(r["warnings"])))
    good = [r for _pid, r in done if r["ok"]]
    print("%d of %d sliced, %.2f g, %s" % (len(good), len(todo), sum(r["grams"] for r in good), hm(sum(r["seconds"] for r in good))))
    for pid, r in done:
        for w in ([] if r["ok"] else ["ERROR " + r["error"]]) + ["warning " + w for w in r["warnings"]] + ["note " + w for w in r["notes"]]:
            print("  %s: %s" % (pid, w))
    print("results: %s" % os.path.join(folder, "slicer_results.json"))
    return 0 if len(good) == len(todo) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
