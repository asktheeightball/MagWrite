#!/usr/bin/env python3
"""MagWrite MW-02: dimensioned review drawing (SVG), drawn from the same numbers as the model.

Not a SolidCraft drawing sheet: an outline drawing generated from generate.py's derived values,
so it cannot drift from the CAD. 1 unit = 1 mm. Views: top (closed, lid removed), side (closed),
lid inner face (as seen open). Placeholder-driven dimensions are marked with *.
"""
import json
import math
import os

import eng_cable as cab
import eng_hinge as hinge
import eng_stab as stab
import generate as g
from registry import V

S = []


def rect(x, y, w, h, cls="p"):
    S.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" class="{cls}"/>')


def text(x, y, t, cls="t", anchor="middle"):
    S.append(f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}">{t}</text>')


def hdim(x0, x1, y, label):
    S.append(f'<path d="M{x0:.1f} {y:.1f} H{x1:.1f} M{x0:.1f} {y-3:.1f} v6 M{x1:.1f} {y-3:.1f} v6" class="d"/>')
    text((x0 + x1) / 2, y - 2, label, "dt")


def vdim(x, y0, y1, label):
    S.append(f'<path d="M{x:.1f} {y0:.1f} V{y1:.1f} M{x-3:.1f} {y0:.1f} h6 M{x-3:.1f} {y1:.1f} h6" class="d"/>')
    S.append(f'<text x="{x-2:.1f}" y="{(y0+y1)/2:.1f}" class="dt" text-anchor="middle" '
             f'transform="rotate(-90 {x-2:.1f} {(y0+y1)/2:.1f})">{label}</text>')


def main():
    W, D = g.W, g.D
    # ---- view 1: top, lid removed. Page y grows downward, so rear (Y=D) is drawn at the top.
    ox, oy = 40, 60
    Y = lambda y: oy + (D - y)
    text(ox + W / 2, oy - 34, "TOP, LID REMOVED (rear at top)", "h")
    rect(ox, oy, W, D, "o")
    rect(ox + g.KX0, Y(g.KY1), g.KX1 - g.KX0, g.KY1 - g.KY0)
    text(ox + W / 2, Y((g.KY0 + g.KY1) / 2), "TH40 pocket 260 x 99")
    rect(ox + g.PX0, Y(g.PY1), V["pi_l"], V["pi_w"], "pi")
    text(ox + (g.PX0 + g.PX1) / 2, Y((g.PY0 + g.PY1) / 2), "Pi 2B 85 x 56")
    rect(ox + g.BKX0, Y(g.BKY1), g.BKX1 - g.BKX0, g.BKY1 - g.RY0)
    text(ox + (g.BKX0 + g.BKX1) / 2, Y((g.RY0 + g.BKY1) / 2), f"bank bay {g.BKX1-g.BKX0:.0f} x {g.BKY1-g.RY0:.1f} x {g.DECK_Z0-g.FLOOR:.1f} *")
    rect(ox + g.RW0, Y(D), g.RW1 - g.RW0, 4, "sh")
    text(ox + (g.RW0 + g.RW1) / 2, Y(D) - 4, "POWER / AUX", "dt")
    rect(ox, Y(g.SW1), 4, g.SW1 - g.SW0, "sh")
    text(ox - 4, Y((g.SW0 + g.SW1) / 2), "DATA / NETWORK", "dt", "end")
    hdim(ox, ox + W, oy + D + 16, f"{W:.0f}")
    vdim(ox + W + 18, oy, oy + D, f"{D:.0f}")
    hdim(ox + g.KX0, ox + g.KX1, Y(g.KY0) + 8, f"{g.KX1-g.KX0:.0f}")
    S.append(f'<path d="M{ox} {Y(g.AY):.1f} H{ox+W}" class="c"/>')
    text(ox + W + 4, Y(g.AY) + 2, f"hinge axis, {D-g.AY:.0f} from rear", "dt", "start")
    # ---- view 2: side, closed (front to the left)
    sx, sy = 40, 330
    Zp = lambda z: sy + (g.ZA - z)
    text(sx + D / 2, sy - 14, "SIDE, CLOSED (front at left)", "h")
    S.append(f'<path d="M{sx} {Zp(0):.1f} H{sx+D} V{Zp(g.ZC):.1f} H{sx+V["ramp_y"]:.1f} L{sx+g.KY0:.1f} {Zp(V["lip_h"]):.1f} H{sx} Z" class="o"/>')
    S.append(f'<path d="M{sx} {Zp(V["lip_h"]+0.5):.1f} H{sx+g.KY0:.1f} L{sx+V["ramp_y"]:.1f} {Zp(g.ZC):.1f} H{sx+g.LY1:.1f} V{Zp(g.ZL):.1f} H{sx} Z" class="p"/>')
    S.append(f'<circle cx="{sx+g.AY:.1f}" cy="{Zp(g.AZ):.1f}" r="{V["hinge_r"]}" class="p"/>')
    rect(sx + g.KY0 + 1, Zp(g.FLOOR + V["kb_h"]), V["kb_d"], V["kb_h"], "pi")
    text(sx + 52, Zp(20), "TH40 35 high")
    vdim(sx - 10, Zp(g.ZL), Zp(0), f"{g.ZL:.0f} (LCD side)")
    vdim(sx - 26, Zp(g.ZA), Zp(0), f"{g.ZA:.0f} (audio side)")
    vdim(sx + D + 12, Zp(g.ZC), Zp(0), f"{g.ZC:.0f} base")
    hdim(sx, sx + D, Zp(0) + 16, f"{D:.0f}")
    text(sx + D / 2, Zp(0) + 30, f"stack: floor {g.FLOOR:.0f} + keyboard {V['kb_h']:.0f} + gap {V['close_gap']:.0f} + lid {V['lid_t_lcd']:.0f} / {V['lid_t_audio']:.0f}", "dt")
    # ---- view 3: lid inner face as seen when open (hinge at the bottom)
    lx, ly = 400, 60
    L = g.AY
    Vy = lambda y: ly + y           # closed Y=0 (lid top edge) is at the top of the picture
    text(lx + W / 2, ly - 34, "LID, INNER FACE AS SEEN OPEN (hinge at bottom)", "h")
    rect(lx, ly, W, L, "o")
    rect(lx + 6, Vy(14), 140, 124, "sh")
    gx0, gy0 = g.LCD_CX - V["lens_w"] / 2, g.LCD_CY - V["lens_h"] / 2
    rect(lx + gx0, Vy(gy0), V["lens_w"], V["lens_h"], "pi")
    vx0 = g.LCD_CX - V["va_w"] / 2
    rect(lx + vx0, Vy(gy0 + V["va_off_top"]), V["va_w"], V["va_h"], "va")
    text(lx + g.LCD_CX, Vy(g.LCD_CY), "LCD visible area 109.0 x 65.8")
    text(lx + g.LCD_CX, Vy(gy0) - 3, "glass 120.7 x 77.2, graphite bezel 140 x 124", "dt")
    rect(lx + g.XS, Vy(g.FY0), g.DOOR_GAP_X - g.XS, g.FY1 - g.FY0, "sh")
    text(lx + g.SX, Vy(g.FY0) - 3, "strip", "dt")
    S.append(f'<circle cx="{lx+g.SX}" cy="{Vy(g.DIAL_Y)}" r="{V["knob_d"]/2}" class="p"/>')
    rect(lx + g.BAY_X0, Vy(g.BAY_Y0), V["bay_w"], V["bay_h"], "p")
    cx, cy = (g.BAY_X0 + g.BAY_X1) / 2, (g.BAY_Y0 + g.BAY_Y1) / 2
    rect(lx + cx - V["r4_w"] / 2, Vy(cy - V["r4_l"] / 2), V["r4_w"], V["r4_l"], "pi")
    rect(lx + cx - V["echo_l"] / 2, Vy(cy - V["echo_w"] / 2), V["echo_l"], V["echo_w"], "va")
    text(lx + cx, Vy(cy) - 34, "R4 68.3 x 129.6")
    text(lx + cx, Vy(cy) + 3, "Echo Mini 80 x 54.5")
    text(lx + cx, Vy(g.BAY_Y0) - 3, f"common bay {V['bay_w']:.0f} x {V['bay_h']:.0f} x {V['bay_d']:.0f} deep", "dt")
    hdim(lx, lx + W, ly + L + 16, f"{W:.0f}")
    vdim(lx + W + 18, ly, ly + L, f"{L:.0f} to hinge axis")
    hdim(lx + g.BAY_X0, lx + g.BAY_X1, Vy(g.BAY_Y1) + 10, f"{V['bay_w']:.0f}")
    # ---- view 4: side, open on the stop, bar out (front at left). Outline of the lid turned about the hinge axis.
    qx, qy = 400, 560
    A = math.radians(V["open_angle"])
    FH = V["foot_h"]
    Zq = lambda z: qy - z
    text(qx + 150, qy - 232, f"SIDE, OPEN {V['open_angle']:.0f} deg ON THE STOP, BAR OUT (front at left)", "h")
    S.append(f'<path d="M{qx} {Zq(0):.1f} H{qx+D} V{Zq(g.ZC):.1f} H{qx+V["ramp_y"]:.1f} L{qx+g.KY0:.1f} {Zq(V["lip_h"]):.1f} H{qx} Z" class="o"/>')

    def turn(y, z):
        dy, dz = y - g.AY, z - g.AZ
        return qx + g.AY + dy * math.cos(A) + dz * math.sin(A), Zq(g.AZ - dy * math.sin(A) + dz * math.cos(A))
    lid = [turn(0, g.ZC), turn(g.LY1, g.ZC), turn(g.LY1, g.ZA), turn(0, g.ZA)]
    S.append('<path d="M' + " L".join(f"{x:.1f} {y:.1f}" for x, y in lid) + ' Z" class="p"/>')
    S.append(f'<circle cx="{qx+g.AY:.1f}" cy="{Zq(g.AZ):.1f}" r="{V["hinge_r"]}" class="p"/>')
    bar0 = qx + g.BAR_Y0 + V["rail_travel"]
    rect(bar0, Zq(g.BAR_Z1), V["bar_depth"], g.BAR_Z1 + FH, "sh")
    rect(qx + stab.RAIL_Y0 + V["rail_travel"], Zq(stab.Z_FT), V["rail_len"], stab.Z_FT - stab.Z_RB, "sh")
    rect(qx + 5, Zq(0), 14, FH, "sh")
    S.append(f'<path d="M{qx-20} {Zq(-FH):.1f} H{qx+D+90}" class="c"/>')
    text(qx + D + 92, Zq(-FH) + 2, "desk", "dt", "start")
    top = min(y for _, y in lid)
    rear = max(max(x for x, _ in lid), bar0 + V["bar_depth"])
    vdim(qx - 10, top, Zq(-FH), f"{Zq(-FH) - top:.0f} open height (outline)")
    hdim(qx, rear, Zq(-FH) + 16, f"{rear - qx:.0f} open depth (outline)")
    hdim(qx + D, bar0 + V["bar_depth"], Zq(-FH) + 30, f"bar out {V['rail_travel']:.0f}")
    text(qx + g.AY + 12, Zq(g.AZ) + 2, f"hinge axis: {g.AZ + FH:.0f} above the desk; detents at " + ", ".join(f"{a:.0f}" for a in hinge.DET_ANGLES[1:]), "dt", "start")
    env = None
    vp = os.path.join(g.HERE, "validation.json")
    if os.path.exists(vp):
        e = json.load(open(vp, encoding="utf-8")).get("envelope", {})
        env = {k: v["size"] for k, v in e.items() if isinstance(v, dict)}
    y0 = qy + 36
    if env:
        text(qx, y0, "Envelope from the CAD kernel's bounding boxes (W x D x H, mm), validation.json:", "dt", "start")
        for i, (k, v) in enumerate(env.items()):
            text(qx, y0 + 9 * (i + 1), f"  {k}: {v[0]:.1f} x {v[1]:.1f} x {v[2]:.1f}", "dt", "start")
    # ---- notes column
    nx, ny = 40, 470
    notes = [f"Parting plane Z {g.ZC:.0f}; hinge axis Y {g.AY:.0f}, Z {g.AZ:.0f}; feet {FH:.0f} under Z 0.",
             f"Lid: {V['lid_t_lcd']:.0f} thick. Opens to {V['open_angle']:.0f} deg onto a stop rib {hinge.STOP_ARM:.2f} behind the axis.",
             f"Stabilizer: printed T rails {V['rail_w']:.1f} wide x {stab.Z_FT - stab.Z_RB:.1f} deep, travel {V['rail_travel']:.0f}.",
             f"Cable guide slot {V['ffc_slot']:.1f} wide, static bend R {V['ffc_guide_r']:.0f}; free span {cab.cg.CABLE:.2f} across the axis.",
             f"Fasteners: M3 only (ISO 10642 / ISO 7380), pilot {V['m3_pilot']:.1f}, clearance {V['m3_clear']:.1f}; two M5 x {V['m5_len']:.0f} hinge pivots.",
             "Dimensions are nominal CAD values. Tolerances: FDM, +/- 0.3 unless a coupon says otherwise.",
             "Engineering release candidate. NOT validated physically: see RELEASE_GATES.md."]
    text(nx, ny, "NOTES", "h", "start")
    for i, t in enumerate(notes):
        text(nx, ny + 10 * (i + 1), t, "dt", "start")
    text(lx, 300, "* depends on a registry value still marked ESTIMATE. Drawn from generate.py and the eng modules; 1 unit = 1 mm.", "dt", "start")
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 640" font-family="Consolas, monospace">'
           '<style>.o{fill:#efe6cf;stroke:#222;stroke-width:.7}.p{fill:#d9cfb4;stroke:#222;stroke-width:.5}'
           '.pi{fill:#cfe6d6;stroke:#222;stroke-width:.5}.va{fill:#f4d9b8;stroke:#222;stroke-width:.5;fill-opacity:.8}'
           '.sh{fill:#555;stroke:#222;stroke-width:.5;fill-opacity:.55}.d{stroke:#b04a10;stroke-width:.4;fill:none}'
           '.c{stroke:#b04a10;stroke-width:.4;stroke-dasharray:6 2 1 2}.t{font-size:5px;fill:#111}'
           '.dt{font-size:4.5px;fill:#8a3a0c}.h{font-size:6.5px;fill:#111;font-weight:bold}</style>'
           '<rect width="800" height="640" fill="#fff"/>' + "".join(S) + "</svg>")
    os.makedirs(os.path.join(g.HERE, "renders", "final"), exist_ok=True)
    out = os.path.join(g.HERE, "renders", "final", "24_dimensioned_drawing.svg")
    open(out, "w", encoding="utf-8").write(svg)
    print(out)


if __name__ == "__main__":
    main()
