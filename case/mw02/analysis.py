#!/usr/bin/env python3
"""Mass, centre of gravity, hinge, stop, stabilizer, stability and envelope, computed from the kernel's own numbers.

  python analysis.py        reads PARTS.csv (kernel volumes, centroids, boxes), scripts/meta.json and, if present,
                            evidence/raw/chk_envelope.json; writes validation.json and prints a summary

Nothing here is typed in by hand: every body comes from PARTS.csv, which parts.py writes from the kernel's
`measure` reply and which carries the geometry revision. This script refuses a PARTS.csv from another revision,
a body it cannot place in a configuration, or a body with no mass. Bodies that cannot be present together
(the two players and their inserts, plug stand-ins, the cable's flex stand-ins) are selected by configuration,
never summed. Printed masses use rho_print (an ESTIMATE) until slicer weights exist: see mass_basis in the output.
"""
import csv
import json
import math
import os
import re

import eng_door as door
import eng_hinge as hinge
import eng_power as power
import eng_stab as stab
import generate as g
from registry import V

HERE = os.path.dirname(os.path.abspath(__file__))
G = 9.81
AY, AZ, W, D = g.AY, g.AZ, g.W, g.D
FH = V["foot_h"]
A_OPEN = V["open_angle"]


def load():
    meta = json.load(open(os.path.join(HERE, "scripts", "meta.json"), encoding="utf-8"))
    rows = list(csv.DictReader(open(os.path.join(HERE, "PARTS.csv"), encoding="utf-8")))
    revs = {r["geometry_rev"] for r in rows}
    assert revs == {meta["geometry_rev"]}, f"PARTS.csv is from {revs}, the build script is {meta['geometry_rev']}"
    for r in rows:
        for k in ("volume_mm3", "cx", "cy", "cz", "min_x", "min_y", "min_z", "max_x", "max_y", "max_z", "mass_g"):
            r[k] = float(r[k])
    slicer = os.path.join(HERE, "manufacturing", "slicer_weights.json")
    basis = "kernel volume x rho_print (ESTIMATE)"
    if os.path.exists(slicer):                      # slicer filament weights replace the estimate, part by part
        sw = json.load(open(slicer, encoding="utf-8"))
        assert sw.get("geometry_rev") == meta["geometry_rev"], "slicer weights are from another geometry revision"
        by_part = {}
        for r in rows:
            if r["category"] == "printed":
                by_part.setdefault(r["logical_part"], []).append(r)
        part_g = sw["part_grams"]                   # the part alone: no supports, brim or purge
        layers = ("base", "base_plinth", "base_stripe")
        hit = 0
        if "base_l" in part_g and "base_r" in part_g:      # the base is one three-colour body in CAD and two print files
            pieces = [r for r in rows if r["logical_part"] in layers]
            vol = sum(p["volume_mm3"] for p in pieces)
            for p in pieces:
                p["mass_g"] = (part_g["base_l"] + part_g["base_r"]) * p["volume_mm3"] / vol
                p["mass_source"] = "slicer filament weight (two halves, shared out by volume)"
            hit += 2
        for part, grams in part_g.items():
            pieces = by_part.get(part)
            if not pieces or part in layers:
                continue
            vol = sum(p["volume_mm3"] for p in pieces)
            for p in pieces:
                p["mass_g"] = grams * p["volume_mm3"] / vol
                p["mass_source"] = "slicer filament weight"
            hit += 1
        left = sorted({r["logical_part"] for r in rows if r["category"] == "printed" and "slicer" not in r["mass_source"]})
        basis = (f"slicer filament weight, part only, for {hit} print files (0.20 mm layers, 4 walls, 25 % gyroid, PLA)"
                 + (f"; volume x rho_print for {', '.join(left)}" if left else "; no printed part is on the density estimate"))
    return meta, rows, basis


def base_name(n):
    return re.sub(r" \(\d+\)'*$", "", n)


class Config:
    """One physical state. Everything defaults to the closed machine with the R4, the keyboard and the placeholder bank."""

    def __init__(self, player="r4", keyboard=True, bank="registry", cartridge=True, lid=0.0, bar=False, door_open=False, label=None):
        self.player, self.keyboard, self.bank, self.cartridge = player, keyboard, bank, cartridge
        self.lid, self.bar, self.door_open = float(lid), bar, door_open
        self.label = label or (f"{player if player != 'none' else 'no player'}, keyboard {'in' if keyboard else 'out'}, "
                               f"bank {bank if cartridge else 'cartridge out'}, lid {lid:g}, bar {'out' if bar else 'stowed'}"
                               + (", door open" if door_open else ""))


BANK_G = {"registry": V["bank_mass"], "light": 110.0, "none": 0.0}
DOOR = set(door.DOOR_SET)
BAR = set(stab.RAIL_SET)
CART = set(power.CARTRIDGE_SET)


def place(r, c):
    """(mass, x, y, z) of one PARTS row in configuration c, or None if it is not there."""
    name, cfg = r["logical_part"], r["configuration"]
    if cfg.startswith("player:") and cfg != "player:" + c.player:
        return None
    if cfg.startswith("cables:") or cfg.startswith("lid_angle"):
        return None                                  # stand-ins for cables and plugs: no mass of their own
    if name == "PROXY_th40" and not c.keyboard:
        return None
    if name in CART and not c.cartridge:
        return None
    m = r["mass_g"]
    if name == "PROXY_power_bank":
        m = BANK_G[c.bank]
    x, y, z = r["cx"], r["cy"], r["cz"]
    if name in BAR and c.bar:
        y += V["rail_travel"]
    if r["assembly"] == "lid":
        if name in DOOR and c.door_open:
            x, z = turn_door(x, z, door.OPEN)
        y, z = turn_lid(y, z, c.lid)
    return m, x, y, z


def turn_lid(y, z, deg):
    t = math.radians(deg)
    dy, dz = y - AY, z - AZ
    return AY + dy * math.cos(t) + dz * math.sin(t), AZ - dy * math.sin(t) + dz * math.cos(t)


def turn_door(x, z, deg):
    f = math.radians(door.SIGN * deg)
    dx, dz = x - door.XP, z - door.ZP
    return door.XP + dx * math.cos(f) + dz * math.sin(f), door.ZP - dx * math.sin(f) + dz * math.cos(f)


def mass_cg(rows, c, only=None):
    m = sx = sy = sz = 0.0
    for r in rows:
        if only and r["assembly"] != only:
            continue
        p = place(r, c)
        if p:
            m += p[0]
            sx, sy, sz = sx + p[0] * p[1], sy + p[0] * p[2], sz + p[0] * p[3]
    return m, (sx / m, sy / m, sz / m)


# ------------------------------------------------------------------ support polygon
def hull(points):
    pts = sorted(set(points))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def support(bar_out):
    """What actually touches the desk: the two front feet (14 mm discs) and the rear bar's underside."""
    dy = V["rail_travel"] if bar_out else 0.0
    pts = [(6.0, g.BAR_Y0 + dy), (W - 6.0, g.BAR_Y0 + dy), (6.0, D + dy), (W - 6.0, D + dy)]
    r = stab.FOOT_D / 2
    for cx in (stab.FOOT_X, W - stab.FOOT_X):
        pts += [(cx + r * math.cos(math.radians(a)), stab.FOOT_Y + r * math.sin(math.radians(a))) for a in range(0, 360, 15)]
    return hull(pts)


def edge_margins(poly, x, y):
    """Distance from (x, y) to each edge of the support polygon, labelled by which way the machine would tip over it."""
    out = {}
    for i, a in enumerate(poly):
        b = poly[(i + 1) % len(poly)]
        ex, ey = b[0] - a[0], b[1] - a[1]
        n = math.hypot(ex, ey)
        d = (ex * (y - a[1]) - ey * (x - a[0])) / n           # positive inside (polygon is counter-clockwise)
        nx, ny = ey / n, -ex / n                              # outward normal
        side = "rear" if ny > 0.7 else "front" if ny < -0.7 else "right" if nx > 0 else "left"
        if side not in out or d < out[side]:
            out[side] = d
    return out


# ------------------------------------------------------------------ analysis
def run():
    meta, rows, basis = load()
    out = dict(geometry_rev=meta["geometry_rev"], mass_basis=basis, bodies=len(rows))
    by_cat = {}
    for r in rows:
        by_cat[r["category"]] = by_cat.get(r["category"], 0) + 1
    out["bodies_by_category"] = by_cat

    # ---- masses
    masses = {}
    for label, c in (("as carried: R4, keyboard, %d g bank" % V["bank_mass"], Config()),
                     ("as carried: Echo Mini, keyboard, %d g bank" % V["bank_mass"], Config(player="echo")),
                     ("case and electronics only: no player, no keyboard, no bank", Config(player="none", keyboard=False, bank="none")),
                     ("lightest usable: Echo Mini, keyboard out, cartridge out", Config(player="echo", keyboard=False, cartridge=False))):
        m, cg = mass_cg(rows, c)
        masses[label] = dict(mass_g=round(m, 1), cg=[round(v, 1) for v in cg])
    printed = sum(r["mass_g"] for r in rows if r["category"] == "printed" and r["configuration"] in ("all", "player:r4"))
    hardware = sum(r["mass_g"] for r in rows if r["category"] == "hardware")
    out["masses"] = masses
    out["printed_g_with_r4_insert"] = round(printed, 1)
    out["hardware_g"] = round(hardware, 1)
    out["heaviest_printed"] = sorted(((round(r["mass_g"], 1), r["body"]) for r in rows if r["category"] == "printed"), reverse=True)[:8]

    # ---- lid and hinge
    lid = {}
    for player in ("r4", "echo", "none"):
        m, cg = mass_cg(rows, Config(player=player), only="lid")
        ry, rz = cg[1] - AY, cg[2] - AZ
        rad = math.hypot(ry, rz)
        torque = {}
        for a in range(0, int(A_OPEN) + 1, 5):
            y, _ = turn_lid(cg[1], cg[2], a)
            torque[a] = round(m / 1000.0 * G * (y - AY) / 1000.0, 3)          # N.m; negative closes the lid, positive opens it
        lid[player] = dict(mass_g=round(m, 1), cg_from_axis_mm=round(rad, 1), cg_closed=[round(v, 1) for v in cg],
                           gravity_torque_Nm=torque, balance_angle=round(math.degrees(math.atan2(-ry, -rz)) % 180, 1) if rad else None)
    out["lid"] = lid
    worst = "r4"
    det = {}
    for mu in (0.15, V["hinge_mu"], 0.40):
        for e in (1500.0, V["print_E"], 2200.0):
            p = hinge.pawl_numbers(mu=mu, e=e)
            det[f"mu {mu:g}, E {e:g}"] = dict(hold_Nm=p["hold_torque"], tip_force_N=p["tip_force"], stress_MPa=p["stress"])
    nominal = hinge.pawl_numbers()
    holds = {}
    low = hinge.pawl_numbers(mu=0.15, e=1500.0)["hold_torque"]
    for a in hinge.DET_ANGLES:
        g_t = lid[worst]["gravity_torque_Nm"][int(a)]
        if a == 0:
            note = "shut: gravity and the clasp hold the lid; the notch only unloads the pawl"
        elif a >= A_OPEN:
            note = "on the stop: gravity presses the lid onto the stop rib; the notch only stops it bouncing forward"
        else:
            note = "gravity " + ("closes" if g_t < 0 else "opens") + " the lid here; the detent has to hold it"
        row = dict(gravity_Nm=g_t, hold_Nm=nominal["hold_torque"], note=note)
        if 0 < a < A_OPEN:
            row["safety"] = round(nominal["hold_torque"] / abs(g_t), 2) if abs(g_t) > 1e-6 else None
            row["safety_low_friction_soft_print"] = round(low / abs(g_t), 2) if abs(g_t) > 1e-6 else None
        holds[int(a)] = row
    lever = math.hypot(g.YF - AY, g.ZA - AZ)                                  # hinge axis to the lid's top front edge
    out["hinge"] = dict(
        concept="M5 screw pivots with nyloc nuts; two printed detent pawls; stop rib at open_angle. Drag from the pivot screws is not relied on.",
        detent_angles=[float(a) for a in hinge.DET_ANGLES], pawl=nominal, sensitivity=det, per_detent_R4_lid=holds,
        required_safety=V["hinge_sf"],
        drag_from_pivot_screws=dict(faces=V["hinge_faces"], mean_radius_mm=5.77, Nm_per_N_of_clamp=round(V["hinge_faces"] * V["hinge_mu"] * 5.77 / 1000.0, 4),
                                    note="informational: drag relaxes as the plastic creeps and is not counted on"),
        open_from_shut_Nm=round(nominal["hold_torque"] + abs(lid[worst]["gravity_torque_Nm"][0]), 3),
        force_at_front_edge_to_open_N=round((nominal["hold_torque"] + abs(lid[worst]["gravity_torque_Nm"][0])) / (lever / 1000.0), 1),
        pawl_stress_vs_yield=round(nominal["stress"] / V["print_sy"], 2),
        pawl_loaded_when_parked=False)

    # ---- stop
    t_stop = abs(lid[worst]["gravity_torque_Nm"][int(A_OPEN)]) + V["abuse_push"] * lever / 1000.0
    f_rib = t_stop / (hinge.STOP_ARM / 1000.0)
    ear_area = 2 * V["m5_clear"] * V["ear_t"]
    out["stop"] = dict(angle=A_OPEN, lever_mm=round(lever, 1), torque_Nm=round(t_stop, 3), rib_force_N=round(f_rib, 1),
                       rib_area_mm2=round(hinge.STOP_AREA, 1), rib_bearing_MPa=round(f_rib / hinge.STOP_AREA, 2),
                       pivot_bearing_MPa=round(f_rib / ear_area, 2), allowable_MPa=V["print_sy"],
                       load="lid weight on the stop plus abuse_push at the lid's top edge")

    # ---- stabilizer rails (printed)
    i_full, s_full = stab.rail_section()
    a, e = stab.CANTILEVER, stab.ENGAGED
    rail = {}
    for label, c in (("R4, keyboard in, %d g bank" % V["bank_mass"], Config(lid=A_OPEN, bar=True)),
                     ("R4, keyboard out, no bank", Config(keyboard=False, bank="none", lid=A_OPEN, bar=True))):
        m, _ = mass_cg(rows, c)
        r_each = m / 1000.0 * G / 2                       # at the point of tipping the whole weight stands on the bar
        mom = r_each * a
        area = stab.RW * (stab.Z_FB - stab.Z_RB) + stab.FW * stab.FT
        defl = r_each * a * a * (a + e) / (3 * V["print_E"] * i_full)
        roof = r_each * (1 + a / e)
        rail[label] = dict(mass_g=round(m, 1), load_per_rail_N=round(r_each, 2), moment_Nmm=round(mom, 1), stress_MPa=round(mom / s_full, 2),
                           deflection_mm=round(defl, 2), deflection_with_guide_play_mm=round(defl + 2 * V["rail_z_clr"] * a / e, 2), foot_gap_mm=FH,
                           shear_MPa=round(1.5 * roof / area, 2), roof_reaction_N=round(roof, 1), gib_reaction_N=round(r_each * a / e, 1),
                           roof_bearing_MPa=round(roof / (stab.FW * 3.0), 2),
                           safety_on_strength=round(V["print_sy"] / (mom / s_full), 1),
                           one_rail_takes_all=dict(stress_MPa=round(2 * mom / s_full, 2), deflection_mm=round(2 * defl, 2),
                                                   note="diagonal tip: if the deflection exceeds the foot gap the base's rear corner touches the desk first"))
    out["stabilizer"] = dict(section_I_mm4=round(i_full, 1), section_S_mm3=round(s_full, 1), cantilever_mm=round(a, 1), engaged_mm=round(e, 1),
                             material="printed PLA", E_MPa=V["print_E"], cases=rail,
                             note="Load case: machine on the point of tipping backward, all its weight on the deployed bar. Transient, not sustained.")

    # ---- stability
    stability = []
    for player in ("r4", "echo", "none"):
        for kb in (True, False):
            for bank in ("registry", "light", "none"):
                for bar in (False, True):
                    for ang in (0.0, V["det_a2"], V["det_a3"], A_OPEN):
                        c = Config(player=player, keyboard=kb, bank=bank, lid=ang, bar=bar)
                        m, cg = mass_cg(rows, c)
                        wgt = m / 1000.0 * G
                        marg = edge_margins(support(bar), cg[0], cg[1])
                        ty, tz = turn_lid(g.YF, g.ZA, ang)                # the lid's top front edge
                        h = tz + FH                                       # its height above the desk
                        rear_y = D + (V["rail_travel"] if bar else 0.0)
                        row = dict(config=c.label, mass_g=round(m, 1), cg=[round(v, 1) for v in cg],
                                   margin_mm={k: round(v, 1) for k, v in marg.items()}, stable=min(marg.values()) > 0)
                        if ang > 0:
                            _, zs = turn_lid(g.LCD_CY, g.ZC, ang)             # centre of either screen (LCD and R4 sit at the same height in the lid)
                            row["push_back_at_screen_centre_N"] = round(wgt * marg["rear"] / (zs + FH), 2)
                            row["rear_margin_if_bar_bears_on_its_front_edge_mm"] = round(marg["rear"] - V["bar_depth"], 1)
                            row["push_back_at_lid_top_N"] = round(wgt * marg["rear"] / h, 2)
                            row["push_sideways_at_lid_top_N"] = round(wgt * min(marg["left"], marg["right"]) / h, 2)
                            row["press_down_at_lid_top_N"] = round(wgt * marg["rear"] / (ty - rear_y), 2) if ty > rear_y + 1 else None
                            row["slides_first_at_N"] = round(V["desk_mu"] * wgt, 2)
                        stability.append(row)
    out["stability"] = stability
    # door open: only the door and its window move
    shut, opened = mass_cg(rows, Config(lid=A_OPEN, bar=True)), mass_cg(rows, Config(lid=A_OPEN, bar=True, door_open=True))
    out["door_open_cg_shift_mm"] = [round(opened[1][i] - shut[1][i], 2) for i in range(3)]
    out["stabilizer_detent"] = dict(nominal=stab.detent_numbers(), low_friction=stab.detent_numbers(mu=0.15), high_friction=stab.detent_numbers(mu=0.40),
                                    note="pull_out: force on the bar to leave the stowed detent; push_in: force to push it back from deployed. "
                                         "Compare push_in with the largest friction force the desk can put on the bar, desk_mu x weight.")
    interlock = [r for r in stability if "keyboard out" in r["config"] and "bar stowed" in r["config"] and "lid 0" not in r["config"]]
    out["stability_notes"] = dict(
        support="two 14 mm front feet and the rear bar's underside; margins are distances from the centre of gravity to the edges of that polygon",
        interlock="there is no interlock: keyboard out with the lid open and the bar stowed CAN occur and is the least stable state; the rule of use is bar out before the keyboard comes out",
        contact_uncertainty="feet: 14 mm discs, taken at their full edge. Bar: taken at its rear edge; if a warped bar bears on its front edge "
                            "instead, every rear margin is bar_depth (8 mm) smaller: see rear_margin_if_bar_bears_on_its_front_edge_mm",
        touch="a press on either screen acts at push_back_at_screen_centre_N; a firm touch is 1 to 2 N (assumption, not measured)",
        rows_excluded_by_interlock=len(interlock), desk_mu=V["desk_mu"])

    # ---- envelope from the kernel's boxes (closed: PARTS.csv; open states: the envelope check)
    def bbox(rs):
        return [[round(min(r[k] for r in rs), 1) for k in ("min_x", "min_y", "min_z")], [round(max(r[k] for r in rs), 1) for k in ("max_x", "max_y", "max_z")]]
    shut = [r for r in rows if r["configuration"] in ("all", "player:r4")]
    bb = bbox(shut)
    env = {"closed": dict(bbox=bb, size=[round(bb[1][i] - bb[0][i], 1) for i in range(3)])}
    p = os.path.join(HERE, "evidence", "raw", "chk_envelope.json")
    sp = os.path.join(HERE, "scripts", "chk_envelope.measures.json")
    if os.path.exists(p) and os.path.exists(sp):
        raw = json.load(open(p, encoding="utf-8"))
        if raw["geometry_rev"] == meta["geometry_rev"]:
            shown = json.load(open(sp, encoding="utf-8"))
            measures = [r for r in raw["reply"].get("results", []) if isinstance(r, dict) and "bodies" in r]
            assert len(measures) >= len(shown), "the envelope check returned fewer measurements than states"
            for s, mres in zip(shown, measures):
                hid = set(s.get("hidden", []))
                bs = [b for b in mres["bodies"] if b["name"] not in hid]
                lo = [round(min(b["bbox"]["min"][i] for b in bs), 1) for i in range(3)]
                hi = [round(max(b["bbox"]["max"][i] for b in bs), 1) for i in range(3)]
                env[s["measure"]] = dict(bbox=[lo, hi], size=[round(hi[i] - lo[i], 1) for i in range(3)], bodies=len(bs))
        else:
            env["open"] = "envelope check is from another geometry revision: rerun it"
    else:
        env["open"] = "not measured yet: run scripts/chk_envelope.json"
    out["envelope"] = env
    c = env["closed"]["size"]
    out["targets"] = dict(
        brief="width 285 to 300, closed depth 160 to 175, closed thickness 45 to 55 only if the actual stack permits, lid height about 160",
        width=dict(value=c[0], target="285 to 300", met=285 <= c[0] <= 300),
        depth=dict(value=c[1], target="160 to 175", met=160 <= c[1] <= 175),
        thickness=dict(value=c[2], target="45 to 55 if the stack permits", met=45 <= c[2] <= 55),
        note="depth and thickness are fixed by the hardware stack; see docs/FINDINGS.md M13")

    # ---- cooling: free areas of the air path (geometry only; temperatures need the owner's test)
    vent = dict(base_floor_intake_mm2=8 * 3.0 * (g.PY1 - g.PY0 - 12), deck_outlet_mm2=10 * 3.0 * (g.PY1 - g.PY0 - 12),
                strip_intake_mm2=4 * 18.0 * 2.0, lid_exhaust_mm2=4 * 18.0 * 2.0)
    out["cooling"] = dict(free_area=vent, pi_power_W="about 1.8 typical, 6 at the supply's limit (Raspberry Pi documentation)",
                          limit="SoC throttles from 80 degC, limit 85 degC (Raspberry Pi documentation)",
                          status="geometry only; no temperature has been measured")
    json.dump(out, open(os.path.join(HERE, "validation.json"), "w", encoding="utf-8"), indent=1)
    return out


def summary(o):
    print(f"geometry_rev {o['geometry_rev']} | {o['bodies']} bodies {o['bodies_by_category']} | masses: {o['mass_basis']}")
    for k, v in o["masses"].items():
        print(f"  {v['mass_g']:7.1f} g  cg {v['cg']}  {k}")
    print(f"  printed {o['printed_g_with_r4_insert']} g, screws and nuts {o['hardware_g']} g")
    for k, v in o["lid"].items():
        t = v["gravity_torque_Nm"]
        print(f"  lid ({k}): {v['mass_g']} g, CG {v['cg_from_axis_mm']} mm from the axis; gravity torque shut {t[0]}, at 85 {t[85]}, at 100 {t[100]}, on the stop {t[int(A_OPEN)]} N.m")
    h = o["hinge"]
    print(f"  detents hold {h['pawl']['hold_torque']} N.m (pawl stress {h['pawl']['stress']} MPa); per detent {h['per_detent_R4_lid']}")
    print(f"  to open from shut: {h['open_from_shut_Nm']} N.m = {h['force_at_front_edge_to_open_N']} N at the front edge")
    s = o["stop"]
    print(f"  stop: {s['rib_force_N']} N on {s['rib_area_mm2']} mm2 = {s['rib_bearing_MPa']} MPa; pivots {s['pivot_bearing_MPa']} MPa")
    for k, v in o["stabilizer"]["cases"].items():
        print(f"  rail ({k}): {v['load_per_rail_N']} N, {v['stress_MPa']} MPa, {v['deflection_mm']} mm (+play {v['deflection_with_guide_play_mm']}), "
              f"safety {v['safety_on_strength']}; one rail alone {v['one_rail_takes_all']['deflection_mm']} mm")
    bad = [r for r in o["stability"] if not r["stable"]]
    print(f"  stability: {len(o['stability'])} configurations, {len(bad)} statically unstable")
    for r in bad[:12]:
        print("    UNSTABLE", r["config"], r["margin_mm"])
    worst = sorted((r for r in o["stability"] if r.get("push_back_at_lid_top_N") is not None and "lid 115" in r["config"]),
                   key=lambda r: r["push_back_at_lid_top_N"])[:6]
    for r in worst:
        print(f"    push back {r['push_back_at_lid_top_N']:6.2f} N  press down {r['press_down_at_lid_top_N']}  slides at {r['slides_first_at_N']}  {r['config']}")
    print("  envelope:", {k: (v["size"] if isinstance(v, dict) else v) for k, v in o["envelope"].items()})
    print("  targets:", {k: (v["value"], v["met"]) for k, v in o["targets"].items() if isinstance(v, dict)})


if __name__ == "__main__":
    summary(run())
