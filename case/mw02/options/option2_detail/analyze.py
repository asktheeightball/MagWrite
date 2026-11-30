#!/usr/bin/env python3
"""MagWrite MW-02: mass, centre of gravity, tipping and hinge torque, and plate fit.

Input: MEASURED below is the SolidCraft MCP reply to inspect.center_of_mass and measure
on the closed assembly (scripts/full.json), transcribed 2026-11-30: (volume mm3, centre, bbox size).
Re-run those two calls and update this table whenever registry.py changes.
(Revision 4, the one-slab lid and the slide-out rear bar: every changed body re-measured; knob, buttons and guides not.)
Masses of bought parts come from registry.py; printed parts are volume x rho_print (an ESTIMATE).
Open-state centres are the closed ones rotated about the hinge axis (a rigid move, so exact).
"""
import json
import math
import os

import generate as g
from registry import V, REG

MEASURED = {
    "base": (373357.3, (144.0, 96.5, 12.4), (296.0, 183.0, 56.0)),
    "base_rail": (44201.5, (150.0, 174.8, 33.5), (251.4, 16.8, 11.0)),
    "deck_pi": (12195.4, (68.5, 134.4, 28.8), (107.4, 60.4, 2.5)),
    "deck_bank": (25730.4, (207.5, 135.5, 28.8), (170.4, 60.4, 2.5)),
    "io_rear": (2784.4, (66.6, 164.5, 15.7), (66.4, 2.0, 24.1)),
    "io_side": (1269.1, (13.0, 135.3, 13.2), (2.0, 56.9, 24.1)),
    "shutter_rear": (2955.6, (66.5, 180.6, 16.0), (62.0, 3.8, 23.4)),
    "shutter_side": (2721.6, (2.4, 134.9, 16.0), (3.8, 57.0, 23.4)),
    "bank_carrier": (37890.8, (214.0, 140.6, 9.9), (173.5, 69.5, 24.0)),
    "bank_pull": (320.0, (295.5, 141.0, 15.0), (1.0, 32.0, 10.0)),
    "sd_hatch": (1465.7, (104.8, 134.5, 1.9), (21.4, 20.4, 8.2)),
    "accent_front": (472.0, (148.0, 0.5, 7.0), (236.0, 1.0, 2.0)),
    "lid_display": (249595.6, (66.4, 89.9, 55.8), (148.0, 165.0, 52.5)),
    "lid_audio": (260382.1, (228.6, 81.3, 56.1), (148.0, 165.0, 52.5)),
    "lid_spine": (62819.9, (148.9, 173.2, 47.9), (251.0, 18.0, 16.0)),
    "lcd_bezel": (32128.6, (76.9, 78.8, 41.8), (141.9, 142.4, 2.5)),
    "strip_plate": (13662.4, (167.3, 76.7, 42.0), (38.2, 142.4, 4.5)),
    "knob": (2513.3, (165.0, 137.0, 37.0), (20.0, 20.0, 8.0)),
    "button1": (230.4, (165.0, 55.0, 40.2), (16.0, 9.0, 1.6)),
    "button2": (230.4, (165.0, 75.0, 40.2), (16.0, 9.0, 1.6)),
    "button3": (230.4, (165.0, 95.0, 40.2), (16.0, 9.0, 1.6)),
    "audio_door": (39618.0, (233.0, 76.5, 42.0), (93.0, 142.0, 3.0)),
    "door_latch": (739.2, (284.5, 75.0, 41.9), (8.0, 28.0, 3.3)),
    "accent_brand": (160.0, (40.0, 150.0, 40.5), (40.0, 4.0, 1.0)),
    "insert_r4": (41958.1, (231.4, 82.1, 58.4), (85.4, 134.4, 20.8)),
    "insert_echo": (147070.5, (232.7, 82.6, 57.0), (85.4, 134.4, 20.8)),
    "latch_rail": (3540.4, (285.1, 76.8, 42.0), (10.1, 142.4, 3.0)),
    "lid_tie": (6830.3, (148.3, 130.2, 67.8), (99.4, 43.4, 1.6)),
    "hinge_ear_l": (2270.4, (12.0, 166.7, 49.0), (5.6, 30.7, 15.8)),
    "hinge_ear_r": (2270.4, (284.0, 166.7, 49.0), (5.6, 30.7, 15.8)),
    "rear_bar": (13102.6, (148.0, 179.0, -1.1), (284.0, 8.0, 5.8)),
    "rail_l": (5124.0, (14.0, 122.5, -1.7), (18.0, 105.0, 3.6)),
    "rail_r": (5124.0, (282.0, 122.5, -1.7), (18.0, 105.0, 3.6)),
    "PROXY_th40": (834270.0, (148.0, 52.5, 20.0), None),
    "PROXY_pi2b": (23201.2, (41.1, 134.5, 13.8), None),
    "PROXY_lcd": (79991.0, (77.0, 75.0, 47.4), None),
    "PROXY_hiby_r4": (163756.1, (233.0, 76.5, 54.1), None),
    "PROXY_echo_mini": (63220.0, (233.0, 76.5, 52.1), None),
    "PROXY_power_bank": (145600.0, (196.0, 140.7, 13.2), None),
    "PROXY_hinge_l": (904.8, (23.2, 175.0, 48.0), None),
    "PROXY_hinge_r": (904.8, (272.8, 175.0, 48.0), None),
}
MASS = {"PROXY_th40": V["kb_mass"], "PROXY_pi2b": V["pi_mass"], "PROXY_lcd": V["lcd_mass"],
        "PROXY_hiby_r4": V["r4_mass"], "PROXY_echo_mini": V["echo_mass"], "PROXY_power_bank": V["bank_mass"],
        "PROXY_hinge_l": 25.0, "PROXY_hinge_r": 25.0}
PLATE = 256.0
ECHO = {"insert_echo", "PROXY_echo_mini"}
LID = set(g.LID)


def mass(n):
    return MASS[n] if n.startswith("PROXY_") else MEASURED[n][0] / 1000.0 * V["rho_print"]


def opened(c, angle):
    """Rotate a closed-state point about the hinge axis by the opening angle."""
    a = math.radians(angle)
    y, z = c[1] - g.AY, c[2] - g.AZ
    return (c[0], g.AY + y * math.cos(a) + z * math.sin(a), g.AZ - y * math.sin(a) + z * math.cos(a))


def cg(names, angle=0.0):
    m = sum(mass(n) for n in names)
    pts = [(mass(n), opened(MEASURED[n][1], angle) if (n in LID and angle) else MEASURED[n][1]) for n in names]
    return m, [sum(w * p[i] for w, p in pts) / m for i in range(3)]


def main():
    A = V["open_angle"]
    everything = [n for n in MEASURED if n not in ECHO]
    lid = [n for n in everything if n in LID]
    out = {"derived": g.DERIVED}
    m_lid, c0 = cg(lid)
    _, c1 = cg(lid, A)
    gacc = 9.81
    out["lid"] = dict(mass_g=round(m_lid), cg_closed=[round(x, 1) for x in c0], cg_open=[round(x, 1) for x in c1],
                      hinge_torque_closed_Nm=round(m_lid / 1000 * gacc * (g.AY - c0[1]) / 1000, 2),
                      hinge_torque_open_Nm=round(m_lid / 1000 * gacc * (c1[1] - g.AY) / 1000, 2))
    # printed friction hinge: each side clamps one lid ear between two base leaves and the spine end
    ro, ri, faces, sides = V["hinge_r"] - 0.2, (V["hinge_pin_d"] + 0.3) / 2, 3, 2
    r_eff = 2.0 / 3.0 * (ro ** 3 - ri ** 3) / (ro ** 2 - ri ** 2)
    t_need = 1.5 * out["lid"]["hinge_torque_closed_Nm"]
    clamp = t_need / (sides * faces * V["hinge_mu"] * r_eff / 1000)
    area = math.pi * (ro ** 2 - ri ** 2)
    out["hinge"] = dict(type="printed friction hinge, M5 screw + nyloc nut + spring washer per side",
                        friction_faces_per_side=faces, effective_radius_mm=round(r_eff, 2),
                        target_holding_torque_Nm=round(t_need, 2), clamp_force_per_screw_N=round(clamp),
                        face_pressure_MPa=round(clamp / area, 2), open_stop_deg=round(g.STOP, 1))
    # tipping about the rear feet line with the lid open; touch force applied square to the R4 screen centre
    push = opened(MEASURED["PROXY_hiby_r4"][1], A)
    th = math.radians(A - 90)
    lines = {"stowed": g.SUPPORT_Y, "deployed": g.SUPPORT_Y + V["rail_travel"]}
    bank = {"PROXY_power_bank", "bank_carrier", "bank_pull"}
    cases = {"all installed": set(), "keyboard out": {"PROXY_th40"}, "keyboard and bank out": {"PROXY_th40"} | bank,
             "bank out, keyboard in": bank}
    stab = {}
    for label, skip in cases.items():
        m, c = cg([n for n in everything if n not in skip], A)
        row = dict(mass_g=round(m), cg_y=round(c[1], 1))
        for k, foot_y in lines.items():
            arm = ((push[2] + V["foot_h"]) * math.cos(th) + (push[1] - foot_y) * math.sin(th)) / 1000
            margin = foot_y - c[1]
            if k == "deployed":   # the bar and its rails have moved back with the support line
                mb = sum(mass(n) for n in ("rear_bar", "rail_l", "rail_r"))
                c = list(c); c[1] += mb * V["rail_travel"] / m
                margin = foot_y - c[1]
            row[k] = dict(margin_mm=round(margin, 1), touch_force_to_tip_N=round(m / 1000 * gacc * margin / 1000 / arm, 1))
        stab[label] = row
    out["stability_open"] = dict(angle=A, rear_support_y=lines, push_point=[round(x, 1) for x in push], cases=stab)
    top = opened((0, 0, g.ZA), A)
    out["open_envelope"] = dict(height_mm=round(opened((0, 0, g.ZC), A)[2] + V["foot_h"], 1),
                                closed_height_mm=[g.ZL + V["foot_h"], g.ZA + V["foot_h"]],
                                feet_reach_behind_base_mm=V["rail_travel"],
                                rear_overhang_mm=round(top[1] - g.D, 1))
    m_all, _ = cg(everything)
    out["mass_closed_g"] = round(m_all)
    out["mass_printed_g"] = round(sum(mass(n) for n in everything if not n.startswith("PROXY_")))
    parts = []
    for n, (vol, c, bb) in MEASURED.items():
        if bb is None:
            continue
        s = sorted(bb, reverse=True)
        parts.append(dict(part=n, bbox=list(bb), volume_cm3=round(vol / 1000, 1), mass_g=round(mass(n)),
                          fits_plate=s[0] <= PLATE - 6 and s[1] <= PLATE - 6))
    out["printed_parts"] = parts
    out["registry_counts"] = {s: sum(1 for r in REG if r[2] == s) for s in ("MFR", "3P", "MEAS", "EST", "CLR", "DES")}
    json.dump(out, open(os.path.join(g.HERE, "validation.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps({k: out[k] for k in out if k not in ("printed_parts", "derived")}, indent=1))
    for p in parts:
        print(f"  {'ok ' if p['fits_plate'] else 'BIG'} {p['part']:13s} {p['bbox']}  {p['mass_g']} g")


if __name__ == "__main__":
    main()
