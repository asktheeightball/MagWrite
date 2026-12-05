#!/usr/bin/env python3
"""Extra check files for the SolidCraft MCP server, each one batch that puts the design back itself.

  scripts/check_sweep.json   lid opened in 15 degree steps to 120, interference after each step
  scripts/check_door.json    audio door at 30, 60, 85 and 95 against the lid parts round it
  scripts/check_mass.json    volume and centre of every printed body whose shape Option 3 changed
"""
import generate as g
import mcp_scripts as m

HIDE = ["insert_echo", "PROXY_echo_mini"]
shown = [b for b in m.all_bodies() if b not in HIDE]
lid = [b for b in g.LID if b in shown]


def sweep():
    c = [g.C("browser.visibility", visible=False, items=HIDE)]
    for a in range(15, 121, 15):
        c.append(g.C("solid.move", bodies=lid, axis=[-1, 0, 0], angle=15, origin=[0, g.AY, g.AZ], name=f"sw_{a}"))
        c.append(g.C("inspect.interference", bodies=shown))
    c.append(g.C("solid.move", bodies=lid, axis=[-1, 0, 0], angle=-120, origin=[0, g.AY, g.AZ], name="sw_back"))
    return c


def door():
    near = ["audio_door", "lid_audio", "lid_display", "strip_plate", "door_bezel", "door_latch", "insert_r4",
            "PROXY_hiby_r4", "lcd_bezel", "button1", "button2", "button3", "button4", "knob"]
    c, at = [], 0
    for a in (30, 60, 85, 95):
        c.append(g.C("solid.move", bodies=["audio_door"], axis=[0, 1, 0], angle=g.DOOR_SIGN * (a - at), origin=g.DOOR_PIVOT, name=f"dr_{a}"))
        c.append(g.C("inspect.interference", bodies=near))
        at = a
    c.append(g.C("solid.move", bodies=["audio_door"], axis=[0, 1, 0], angle=-g.DOOR_SIGN * at, origin=g.DOOR_PIVOT, name="dr_back"))
    return c


MASS = ["base", "base_plinth", "base_stripe", "base_stripe (1)", "name_plate", "lid_display", "lid_audio", "lid_spine",
        "hinge_barrel_l", "hinge_barrel_r", "lcd_bezel", "strip_plate", "dial_carrier", "knob", "front_latch",
        "door_bezel", "audio_door", "insert_r4"]


def mass():
    return [g.C("inspect.center_of_mass", bodies=[b]) for b in MASS]


def split_test():
    """Cut the three colour layers of the base on the print seam and measure the pieces, then fail on
    purpose so the batch rolls itself back. The reply carries the bounding boxes of both halves."""
    plane = {"origin": [g.XS, 0, 0], "normal": [1, 0, 0]}
    c = [g.C("solid.split_body", body=b, plane=plane) for b in ("base", "base_plinth", "base_stripe")]
    c.append(g.C("inspect.measure", summary=True, within={"min": [-5, -5, -1], "max": [g.W + 5, g.D + 5, g.AZ + 12]},
                 mode="inside"))
    c.append(g.C("inspect.center_of_mass", bodies=["__rollback__"]))
    return c


if __name__ == "__main__":
    for n, f in (("check_sweep", sweep), ("check_door", door), ("check_mass", mass), ("check_split", split_test)):
        print(g.write(n, f()))

# ---------------------------------------------------------------- service states with their own undo
def service(name, angle=0.0, door=0.0, echo=False, hide=(), moves=(), check=True, feet=False, **_):
    """scripts/s3_<name>.json sets the state and checks it; s3_<name>_undo.json puts everything back."""
    hidden = set(hide) | set(m.R4 if echo else m.ECHO)
    vis = [b for b in m.all_bodies() if b not in hidden]
    do = [g.C("browser.visibility", visible=True, items=m.all_bodies()),
          g.C("browser.visibility", visible=False, items=sorted(hidden))]
    undo = []
    mv = list(moves) + ([(g.RAIL_SET, [0, V["rail_travel"], 0])] if feet else [])
    for i, (bodies, t) in enumerate(mv):
        bs = [b for b in bodies if b in vis]
        if bs:
            do.append(g.C("solid.move", bodies=bs, translate=list(t), name=f"{name}_mv{i}"))
            undo.insert(0, g.C("solid.move", bodies=bs, translate=[-x for x in t], name=f"{name}_mv{i}_back"))
    if door:
        do.append(g.C("solid.move", bodies=["audio_door"], axis=[0, 1, 0], angle=g.DOOR_SIGN * door, origin=g.DOOR_PIVOT, name=name + "_door"))
        undo.insert(0, g.C("solid.move", bodies=["audio_door"], axis=[0, 1, 0], angle=-g.DOOR_SIGN * door, origin=g.DOOR_PIVOT, name=name + "_door_back"))
    if angle:
        ld = [b for b in g.LID if b in m.all_bodies()]      # hidden lid parts turn too, so nothing is left behind
        do.append(g.C("solid.move", bodies=ld, axis=[-1, 0, 0], angle=angle, origin=[0, g.AY, g.AZ], name=name + "_lid"))
        undo.insert(0, g.C("solid.move", bodies=ld, axis=[-1, 0, 0], angle=-angle, origin=[0, g.AY, g.AZ], name=name + "_lid_back"))
    if check:
        do.append(g.C("inspect.interference", bodies=vis))
    undo.append(g.C("browser.visibility", visible=True, items=m.all_bodies()))
    undo.append(g.C("browser.visibility", visible=False, items=m.ECHO))
    g.write("s3_" + name, do)
    g.write("s3_" + name + "_undo", undo)


from registry import V
for n in ("feet_out", "open_door", "open_echo", "kb_removed", "ports_open", "closed_ports_open", "battery_removed", "internal", "exploded"):
    kw = dict(m.STATES[n])
    if n == "internal":
        kw["hide"] = list(kw["hide"]) + ["name_plate"]          # it roofs the Pi/bank boundary in a top view
    if n == "exploded":
        kw["moves"] = [(b, [1.7 * x for x in t]) for b, t in kw["moves"]]
    service(n, **kw)
