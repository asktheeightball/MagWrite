#!/usr/bin/env python3
"""MagWrite MW-02: dimensioned review drawing (SVG), drawn from the same numbers as the model.

Not a SolidCraft drawing sheet: an outline drawing generated from generate.py's derived values,
so it cannot drift from the CAD. 1 unit = 1 mm. Views: top (closed, lid removed), side (closed),
lid inner face (as seen open). Placeholder-driven dimensions are marked with *.
"""
import os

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
    rect(lx + 150, Vy(15), 30, 140, "sh")
    text(lx + 165, Vy(11), "strip", "dt")
    S.append(f'<circle cx="{lx+165}" cy="{Vy(137)}" r="{V["knob_d"]/2}" class="p"/>')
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
    text(lx, 300, "* depends on a registry value still marked ESTIMATE. Drawn from generate.py; 1 px = 1 mm.", "dt", "start")
    text(lx, 312, "Review drawing only. NOT released for production.", "dt", "start")
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 460" font-family="Consolas, monospace">'
           '<style>.o{fill:#efe6cf;stroke:#222;stroke-width:.7}.p{fill:#d9cfb4;stroke:#222;stroke-width:.5}'
           '.pi{fill:#cfe6d6;stroke:#222;stroke-width:.5}.va{fill:#f4d9b8;stroke:#222;stroke-width:.5;fill-opacity:.8}'
           '.sh{fill:#555;stroke:#222;stroke-width:.5;fill-opacity:.55}.d{stroke:#b04a10;stroke-width:.4;fill:none}'
           '.c{stroke:#b04a10;stroke-width:.4;stroke-dasharray:6 2 1 2}.t{font-size:5px;fill:#111}'
           '.dt{font-size:4.5px;fill:#8a3a0c}.h{font-size:6.5px;fill:#111;font-weight:bold}</style>'
           '<rect width="760" height="460" fill="#fff"/>' + "".join(S) + "</svg>")
    out = os.path.join(g.HERE, "renders", "14_dimensioned_drawing.svg")
    open(out, "w", encoding="utf-8").write(svg)
    print(out)


if __name__ == "__main__":
    main()
