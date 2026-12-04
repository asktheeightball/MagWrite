#!/usr/bin/env python3
"""Pictures for docs/BUILD_GUIDE.md.

  python guide_images.py            every picture into docs/build/
  python guide_images.py 05 wiring  only those

Reads the parts as the kernel exported them, in their assembled places (the export folder of manufacture.py), and the
plate thumbnails Bambu Studio put into manufacturing/MW02_all_plates.3mf. Needs numpy and matplotlib. The Pi, the
screen and the keyboard are drawn as plain blocks: stand-ins, not models.
"""
import json
import os
import struct
import sys
import zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import manufacture as man

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "docs", "build")
REV = json.load(open(os.path.join(HERE, "scripts", "meta.json"), encoding="utf-8"))["geometry_rev"]
SRC = os.path.join(man.TEMP, "export_" + REV)

IVORY, NEW, ORANGE, AMBER, DARK, GREEN, GREY = (0.89, 0.85, 0.74), (0.90, 0.42, 0.12), (0.82, 0.38, 0.10), (0.85, 0.55, 0.15), (0.17, 0.17, 0.19), (0.13, 0.42, 0.22), (0.62, 0.62, 0.64)
HINGE_Y, HINGE_Z, OPEN_DEG = 174.0, 55.5, 110.0        # the lid's pivot, read off the hinge barrels; opening angle of the pictures

BASE = ["base_l", "base_r"]
UNDER = ["base_keel", "foot_l", "foot_r", "foot_rl", "foot_rr"]
SHELL = ["lid_display", "lid_audio"]
HINGE = ["lid_spine", "hinge_barrel_l", "hinge_barrel_r", "hinge_ear_l", "hinge_ear_r", "front_latch"]
CTRL = ["switch_tray", "dial_carrier", "key_strip", "button4"]
AUDIO = ["audio_door", "door_latch", "door_bezel", "insert_r4"]
REAL = {"door_latch": ORANGE, "button4": ORANGE, "kb_latch_l": ORANGE, "kb_latch_r": ORANGE, "bank_pull": ORANGE, "audio_door": AMBER}

_cache = {}


def stl(name):
    if name not in _cache:
        d = open(os.path.join(SRC, name + ".stl"), "rb").read()
        n = struct.unpack_from("<I", d, 80)[0]
        a = np.frombuffer(d, dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]), count=n, offset=84)
        _cache[name] = a["v"].reshape(n, 3, 3).astype(float)
    return _cache[name]


def box(x0, x1, y0, y1, z0, z1):
    p = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    t = []
    for i in range(4):
        a, b = p[i], p[(i + 1) % 4]
        t += [[(*a, z0), (*b, z0), (*b, z1)], [(*a, z0), (*b, z1), (*a, z1)]]
    t += [[(*p[0], z1), (*p[1], z1), (*p[2], z1)], [(*p[0], z1), (*p[2], z1), (*p[3], z1)], [(*p[0], z0), (*p[2], z0), (*p[1], z0)], [(*p[0], z0), (*p[3], z0), (*p[2], z0)]]
    return np.array(t, float)


STANDINS = {
    "pi": (np.concatenate([box(16, 101, 107, 163, 8.0, 9.6), box(16, 37, 110, 160, 9.6, 24.0)]), GREEN),
    "screen": (box(14, 176, 12, 141, 49.3, 52.0), DARK),
    "keyboard": (np.concatenate([box(18, 278, 0, 101, 3.2, 26.0)] + [box(22 + 21.2 * i, 41 + 21.2 * i, 5 + 24 * j, 24 + 24 * j, 26.0, 33.0) for i in range(12) for j in range(4)]), DARK),
}


def flip(t):                                  # half a turn about X: underside (or the lid's inside) up, left stays left
    return t * np.array([1.0, -1.0, -1.0])


def opened(t):                                # the lid swung open about its hinge
    a = np.radians(-OPEN_DEG)
    y, z = t[..., 1] - HINGE_Y, t[..., 2] - HINGE_Z
    return np.stack([t[..., 0], HINGE_Y + y * np.cos(a) - z * np.sin(a), HINGE_Z + y * np.sin(a) + z * np.cos(a)], -1)


def scene(items):
    """items: (name, colour, transform or None, shift or None) -> triangles, colours, {name: centre}"""
    T, C, mid = [], [], {}
    for name, col, tf, shift in items:
        t = STANDINS[name][0] if name in STANDINS else stl(name)
        if shift is not None:
            t = t + np.array(shift, float)
        if tf is not None:
            t = tf(t)
        T.append(t)
        C.append(np.tile(np.array(col, float), (len(t), 1)))
        p = t.reshape(-1, 3)
        mid[name] = (p.min(0) + p.max(0)) / 2
    return np.concatenate(T), np.concatenate(C), mid


def render(out, items, labels=(), title="", az=-30.0, el=52.0, width=1150, note=""):
    T, C, mid = scene(items)
    a, e = np.radians(az), np.radians(-el)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
    R = Rx @ Rz
    P = T @ R.T                                                 # screen x, screen y (up), depth toward the viewer
    mn, mx = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
    S = 2.0 * width / (mx[0] - mn[0] + 1e-9) * 0.56             # supersampled twice; the model takes 56 % of the width
    padx, pady = int(0.22 * 2 * width), 60
    Wp, Hp = int((mx[0] - mn[0]) * S) + 2 * padx, int((mx[1] - mn[1]) * S) + 2 * pady
    Wp, Hp = Wp // 2 * 2, Hp // 2 * 2

    def project(p):
        return np.stack([(p[..., 0] - mn[0]) * S + padx, (mx[1] - p[..., 1]) * S + pady], -1)

    zb = np.full((Hp, Wp), -1e9)
    img = np.ones((Hp, Wp, 3)) * np.array([0.955, 0.955, 0.965])
    L = np.array([-0.35, 0.70, 0.62]); L /= np.linalg.norm(L)
    N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    ln = np.linalg.norm(N, axis=1)
    keep = (ln > 1e-12) & (N[:, 2] > 0)
    P, C, N = P[keep], C[keep], N[keep] / ln[keep, None]
    Sxy = project(P)
    shade = 0.40 + 0.60 * np.clip(N @ L, 0, None)
    for s, tri, col, sh in zip(Sxy, P, C, shade):
        x0, x1 = int(max(s[:, 0].min(), 0)), int(min(s[:, 0].max() + 1, Wp - 1))
        y0, y1 = int(max(s[:, 1].min(), 0)), int(min(s[:, 1].max() + 1, Hp - 1))
        if x1 < x0 or y1 < y0:
            continue
        d = (s[1, 1] - s[2, 1]) * (s[0, 0] - s[2, 0]) + (s[2, 0] - s[1, 0]) * (s[0, 1] - s[2, 1])
        if abs(d) < 1e-12:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        u = ((s[1, 1] - s[2, 1]) * (xs - s[2, 0]) + (s[2, 0] - s[1, 0]) * (ys - s[2, 1])) / d
        v = ((s[2, 1] - s[0, 1]) * (xs - s[2, 0]) + (s[0, 0] - s[2, 0]) * (ys - s[2, 1])) / d
        w = 1 - u - v
        z = u * tri[0, 2] + v * tri[1, 2] + w * tri[2, 2]
        m = (u >= -1e-6) & (v >= -1e-6) & (w >= -1e-6) & (z > zb[y0:y1 + 1, x0:x1 + 1])
        zb[y0:y1 + 1, x0:x1 + 1][m] = z[m]
        img[y0:y1 + 1, x0:x1 + 1][m] = col * sh
    gy, gx = np.gradient(np.where(zb < -1e8, zb.max() - 400, zb))            # dark lines where the depth steps
    edge = np.clip((np.hypot(gx, gy) - 0.25) * 1.2, 0, 1)[..., None]
    img = img * (1 - 0.6 * edge)
    img = img.reshape(Hp // 2, 2, Wp // 2, 2, 3).mean((1, 3))
    h, w_ = img.shape[:2]
    top = 46 if title else 0
    bot = 30 if note else 0
    fig = plt.figure(figsize=(w_ / 100, (h + top + bot) / 100), dpi=100)
    ax = fig.add_axes([0, bot / (h + top + bot), 1, h / (h + top + bot)])
    ax.imshow(np.clip(img, 0, 1)); ax.set_xlim(0, w_); ax.set_ylim(h, 0); ax.axis("off")
    pts = []
    for text, target in labels:                                             # target: a part's name or a point (x, y, z) after the transforms
        p3 = mid[target] if isinstance(target, str) else np.array(target, float)
        pts.append((text, project((p3 @ R.T)[None])[0] / 2))
    for side in (0, 1):                                                     # labels down the left and the right margin, in the order of their targets
        col = sorted([q for q in pts if (q[1][0] > w_ / 2) == bool(side)], key=lambda q: q[1][1])
        ys_ = [q[1][1] for q in col]
        for i in range(1, len(ys_)):
            ys_[i] = max(ys_[i], ys_[i - 1] + 34)
        if ys_ and ys_[-1] > h - 20:
            ys_ = [y - (ys_[-1] - (h - 20)) for y in ys_]
        for (text, p), y in zip(col, ys_):
            tx = w_ - 12 if side else 12
            ax.annotate(text, xy=(p[0], p[1]), xytext=(tx, y), ha="right" if side else "left", va="center", fontsize=11.5, family="DejaVu Sans",
                        arrowprops=dict(arrowstyle="-", color="#333333", lw=0.9, shrinkA=2, shrinkB=0),
                        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#888888", lw=0.6))
            ax.plot([p[0]], [p[1]], "o", ms=4, color="#222222")
    if title:
        fig.text(0.012, 1 - 0.35 * top / (h + top + bot), title, ha="left", va="center", fontsize=15, weight="bold")
    if note:
        fig.text(0.012, 0.4 * bot / (h + top + bot), note, ha="left", va="center", fontsize=10.5, color="#444444")
    fig.savefig(os.path.join(OUT, out), facecolor="#f4f4f6")
    plt.close(fig)
    print(out, (w_, h + top + bot), len(P), "triangles drawn")


def old(names, tf=None):
    return [(n, IVORY, tf, None) for n in names]


def new(names, tf=None, shift=None):
    return [(n, NEW, tf, shift) for n in names]


KEY = "Orange: the parts added in this step."
BASE_DONE = BASE + UNDER + ["kb_latch_l", "kb_latch_r", "io_rear", "io_side", "deck_pi", "deck_bank", "base_rail", "hinge_pawl_l", "hinge_pawl_r"]


def step01():
    render("step01_base.png", old(BASE, flip) + new(["base_keel"], flip, (0, 0, -22)) + new(UNDER[1:], flip, (0, 0, -14)),
           [("base_keel: 6 x M3 x 10\nfrom inside the base", "base_keel"), ("foot_l", "foot_l"), ("foot_r", "foot_r"), ("foot_rl (rear)", "foot_rl"), ("foot_rr (rear)", "foot_rr"),
            ("base_l", (60, -60, -2)), ("base_r", (236, -60, -2))],
           "Step 1: base halves, keel and feet (seen from underneath)", note=KEY + " Keel and feet are drawn lifted off the base.")


def step02():
    render("step02_turn_buttons.png", old(BASE + UNDER) + new(["kb_latch_l", "kb_latch_r"]),
           [("kb_latch_l: black M3 x 16\nbutton head", "kb_latch_l"), ("kb_latch_r: black M3 x 16\nbutton head", "kb_latch_r"), ("keyboard pocket", (148, 50, 3.2))],
           "Step 2: keyboard turn buttons", note=KEY)


def step03():
    render("step03_pi.png", old(BASE + UNDER + ["kb_latch_l", "kb_latch_r"]) + [("pi", GREEN, None, None)] + new(["io_rear", "io_side"]),
           [("io_side: drops in its slots", "io_side"), ("io_rear: drops in its slots", "io_rear"), ("Raspberry Pi on four posts\n(block stand-in)", (70, 135, 9.6)),
            ("nut into the hatch boss\nbefore the Pi goes in", (105, 139, 8.0))],
           "Step 3: Pi and port panels", az=-150.0, note=KEY + " Seen from the rear left corner.")


def step04():
    render("step04_decks.png", old(BASE + UNDER + ["kb_latch_l", "kb_latch_r", "io_rear", "io_side"]) + new(["deck_pi", "deck_bank"]),
           [("deck_pi: cable and wires\ncome up through its opening", "deck_pi"), ("deck_bank", "deck_bank")],
           "Step 4: decks", az=-150.0, note=KEY + " Seen from the rear left corner. Front tongues go in first.")


def step05():
    render("step05_rear_rail.png", old(BASE_DONE[:-3]) + new(["base_rail", "hinge_pawl_l", "hinge_pawl_r"]),
           [("base_rail: 4 x M3 x 16\nfrom above", "base_rail"), ("hinge_pawl_l: M3 x 10", "hinge_pawl_l"), ("hinge_pawl_r: M3 x 10", "hinge_pawl_r")],
           "Step 5: rear rail and click fingers", az=-150.0, note=KEY + " Seen from the rear left corner.")


def step06():
    render("step06_lid_shell.png", old(SHELL, flip) + new(HINGE, flip),
           [("lid_display", (60, -60, -47)), ("lid_audio", (245, -30, -47)), ("lid_spine", "lid_spine"), ("hinge_barrel_l", "hinge_barrel_l"), ("hinge_barrel_r", "hinge_barrel_r"),
            ("hinge_ear_l: 2 x M3 x 16\nthrough the lid's side", "hinge_ear_l"), ("hinge_ear_r: 2 x M3 x 16\nthrough the lid's side", "hinge_ear_r"),
            ("front_latch (clasp):\n2 x M3 x 10 and nuts", "front_latch")],
           "Step 6: lid shell (lying on its back, inside up, hinge edge nearest)", note=KEY)


def inserts():
    pts = [(20.0, 9.5), (138.0, 9.5), (20.0, 143.5), (138.0, 143.5), (155.65, 8.8), (175.65, 144.2)]
    render("step06a_inserts.png", old(["lid_display"], flip),
           [(f"insert {k + 1}", (x, -y, -49.0)) for k, (x, y) in enumerate(pts)] + [("screen cavity", (77, -76, -60))],
           "Step 6, first: six heat-set inserts in lid_display (inside up)", note="Each dot is a 4.0 mm hole in the ledge the fascia sits on. Melt the insert in flush with the ledge.")


def step07():
    render("step07a_cable_guide.png", old(BASE_DONE) + new(["ffc_cover"]),
           [("ffc_cover: 2 x M3 x 10,\nover cable and wires", "ffc_cover"), ("hinge tower: flange nut\ngoes in hex end first", (12, 174, 55.5)), ("hinge tower", (284, 174, 55.5))],
           "Step 7a: cable guide cover on the rear rail", az=-150.0, note=KEY + " Seen from the rear left corner.")
    render("step07b_hinge.png", old(BASE_DONE + ["ffc_cover"]) + new(SHELL + HINGE, opened),
           [("M5 x 25 through this side", (4, 174, 55.5)), ("M5 x 25 through this side", (292, 174, 55.5)), ("cable and wires go through\nthe window into the lid", (109, 172, 60))],
           "Step 7b: lid onto its hinge", el=44.0, note="Orange: the lid shell from step 6.")


def step08():
    render("step08_controls.png", old(SHELL + HINGE, flip) + new(CTRL, flip),
           [("switch_tray: 2 x M3 x 10", "switch_tray"), ("dial_carrier (encoder):\n2 x M3 x 10", "dial_carrier"), ("key_strip", "key_strip"), ("button4 (orange key)", "button4")],
           "Step 8: controls (lid inside up)", note=KEY + " key_strip and button4 lie in the fascia, which goes on in step 9.")


def step09():
    render("step09_fascia.png", old(SHELL + HINGE + CTRL, flip) + [("screen", DARK, flip, None)] + new(["lcd_bezel", "knob"], flip),
           [("lcd_bezel (fascia): 6 x M3 x 10", (60, -130, -47.5)), ("knob", "knob"), ("screen (block stand-in)", (95, -76, -49.3))],
           "Step 9: screen and fascia (lid inside up)", note=KEY)


def step10():
    lid = SHELL + HINGE + CTRL + ["lcd_bezel", "knob"]
    render("step10_name_plate.png", old(BASE_DONE + ["ffc_cover"]) + old(lid, opened) + [("screen", DARK, opened, None)] + new(["name_plate"]),
           [("name_plate: M3 x 16 left,\nM3 x 10 right", "name_plate")],
           "Step 10: name plate, over the Pi's header and the folded cable", el=44.0, note=KEY)


def step11():
    render("step11_audio.png", old(SHELL + HINGE + CTRL + ["lcd_bezel", "knob"], flip) + [("screen", DARK, flip, None)] + new(AUDIO, flip),
           [("audio_door: hinge pin is a\nlength of 1.75 mm filament", "audio_door"), ("door_latch", "door_latch"), ("door_bezel: 2 x M3 x 10", (240, -147, -48.5)),
            ("insert_r4 (or another cartridge)\nclicks in behind the door", (240, -40, -52))],
           "Step 11: audio side (lid inside up)", note=KEY)


def everything(tf_lid):
    lid = SHELL + HINGE + CTRL + ["lcd_bezel", "knob"] + AUDIO
    base = BASE_DONE + ["ffc_cover", "name_plate", "bank_carrier", "bank_pull"]
    return [(n, REAL.get(n, IVORY), None, None) for n in base] + [(n, REAL.get(n, IVORY), tf_lid, None) for n in lid] + [("screen", DARK, tf_lid, None), ("keyboard", DARK, None, None)]


def step12():
    lid = SHELL + HINGE + CTRL + ["lcd_bezel", "knob"] + AUDIO
    render("step12_finish.png", old(BASE_DONE + ["ffc_cover", "name_plate"]) + old(lid, opened) + [("screen", DARK, opened, None)] + new(["bank_carrier", "bank_pull"], None, (45, 0, 0)) + [("keyboard", DARK, None, (0, 0, 45))],
           [("bank_carrier with the power bank:\nslides in from the right", "bank_carrier"), ("keyboard (block stand-in):\ndown into the pocket, then turn the buttons", (148, 20, 78)),
            ("microSD hatch is underneath:\nM3 x 10 into its nut", (105, 139, 0))],
           "Step 12: power bank, microSD hatch, keyboard", el=42.0, note=KEY + " Keyboard and power bank cartridge are drawn pulled out.")


def hero():
    render("finished_open.png", everything(opened), title="", el=40.0, az=-32.0)


def plates():
    z = zipfile.ZipFile(os.path.join(man.OUT, "MW02_all_plates.3mf"))
    names = {1: "1  lid_display +12", 2: "2  base_r", 3: "3  base_l", 4: "4  lid_audio +7", 5: "5  bank_carrier +6", 6: "6  lcd_bezel, name_plate", 7: "7  lid_spine, door_bezel", 8: "8  orange parts", 9: "9  audio_door (amber)"}
    fig, axs = plt.subplots(3, 3, figsize=(11.5, 11.5), dpi=100)
    for i, ax in zip(names, axs.ravel()):
        ax.imshow(plt.imread(z.open(f"Metadata/plate_{i}.png"), format="png")); ax.axis("off"); ax.set_title("Plate " + names[i], fontsize=13, pad=2)
    fig.subplots_adjust(0.01, 0.01, 0.99, 0.96, 0.02, 0.08)
    fig.savefig(os.path.join(OUT, "plates.png"), facecolor="white"); plt.close(fig); print("plates.png")


WIRES = [(9, "1  ground link (switches, LED, encoder GND)", "#6b7780"), (1, "2  encoder +  (3.3 V)", "#c0392b"), (11, "3  encoder A / CLK  (GPIO17)", "#2471a3"), (13, "4  encoder B / DT  (GPIO27)", "#2471a3"),
         (15, "5  encoder push / SW  (GPIO22)", "#2471a3"), (29, "6  key 1  (GPIO5)", "#1e8449"), (31, "7  key 2  (GPIO6)", "#1e8449"), (33, "8  key 3  (GPIO13)", "#1e8449"),
         (5, "9  orange key  (GPIO3)", "#d35400"), (37, "10  LED through its resistor  (GPIO26)", "#8e44ad")]


def wiring():
    fig = plt.figure(figsize=(9.5, 8.6), dpi=110); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_xlim(0, 9.5); ax.set_ylim(0, 8.6)
    ax.text(0.25, 8.25, "Pi header: where the ten wires go", fontsize=15, weight="bold", va="center")
    ax.text(0.25, 7.9, "Header seen from above, pin 1 at the end nearest the microSD card. All ten wires are on the odd row.", fontsize=10.5, color="#444444", va="center")
    used = {p: c for p, _, c in WIRES}
    y = lambda row: 7.3 - row * 0.34
    ax.add_patch(plt.Rectangle((5.95, y(19) - 0.22), 1.0, 0.34 * 19 + 0.44, fc="#1b1b1b", ec="none"))
    for row in range(20):
        for k, x in ((0, 6.2), (1, 6.7)):
            pin = 2 * row + 1 + k
            ax.add_patch(plt.Circle((x, y(row)), 0.11, fc=used.get(pin, "#c9a227") if k == 0 else "#c9a227", ec="white" if pin in used else "none", lw=1.4))
            ax.text(5.8 if k == 0 else 7.1, y(row), str(pin), fontsize=8.5, ha="right" if k == 0 else "left", va="center", color="#333333" if pin in used else "#999999")
    for i, (pin, text, col) in enumerate(sorted(WIRES, key=lambda w: w[0])):
        ty = 7.3 - i * 0.66
        ax.plot([4.75, 5.35, 6.09], [ty, y((pin - 1) // 2), y((pin - 1) // 2)], color=col, lw=2.2, solid_capstyle="round")
        ax.text(4.65, ty, f"pin {pin}:  wire {text}", fontsize=10.5, ha="right", va="center", color=col)
    ax.text(7.45, y(0), "odd row | even row", fontsize=9, color="#777777", va="center")
    ax.text(7.45, y(19), "pins 39, 40", fontsize=9, color="#777777", va="center")
    fig.savefig(os.path.join(OUT, "wiring.png"), facecolor="white"); plt.close(fig); print("wiring.png")


ALL = dict(hero=hero, plates=plates, wiring=wiring, inserts=inserts, **{f"{i:02d}": globals()[f"step{i:02d}"] for i in range(1, 13)})

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for k in (sys.argv[1:] or list(ALL)):
        ALL[k]()
