#!/usr/bin/env python3
"""Write the step files the SolidCraft MCP server runs (batch {path: ...}).

  scripts/full.json           every body, closed, with appearances. Run once on a new design.
  scripts/state_<name>.json   hide / move / open, then inspect.interference on what is shown.
                              Run after edit.checkpoint, screenshot, then edit.restore_checkpoint.
The build itself is driven through the MCP server, not solidcraft-cli.
"""
import generate as g
from registry import V

A = V["open_angle"]
SHUT_OPEN = [(["shutter_rear"], [61, 0, 0]), (["shutter_side"], [0, -57, 0])]
BANK = ["bank_carrier", "bank_pull", "PROXY_power_bank"]
ECHO = ["insert_echo", "PROXY_echo_mini"]
R4 = ["insert_r4", "PROXY_hiby_r4"]
PLUGS = g.PLUG_BODIES

def all_names():
    out = []
    for k in list(g.PRINTED) + list(g.PROXIES):
        out += g.names_of(k)
    return out


STATES = {
    "closed": dict(),
    "open": dict(angle=A),
    "open_door": dict(angle=A, door=V["door_open"]),
    "open_echo": dict(angle=A, door=V["door_open"], echo=True),
    "kb_removed": dict(angle=A, feet=True, moves=[(["PROXY_th40"], [0, -75, 50])]),
    "feet_out": dict(angle=A, feet=True),
    "closed_door_swing": dict(door=V["door_open"], hide=["PROXY_th40"]),
    "door_sweep_030": dict(door=30, hide=["PROXY_th40"]),
    "door_sweep_060": dict(door=60, hide=["PROXY_th40"]),
    "open_rear": dict(angle=A),
    "segmentation": dict(hide=[b for b in all_names() if b.startswith("PROXY_")], check=False, split=True),
    "ports_open": dict(angle=A, hide=PLUGS, moves=SHUT_OPEN),
    "closed_ports_open": dict(hide=PLUGS, moves=SHUT_OPEN),
    "battery_removed": dict(angle=A, feet=True, moves=[(BANK, [140, 0, 0])]),
    "internal": dict(hide=g.LID + ["deck_pi", "deck_bank", "base_rail"]),
    "exploded": dict(hide=PLUGS, check=False, moves=[
        (g.LID, [0, 0, 130]),
        (["lcd_bezel", "strip_plate", "knob", "button1", "button2", "button3", "audio_door", "door_latch",
          "button4", "dial_carrier", "door_bezel", "front_latch"], [0, 0, -45]),
        (["name_plate"], [0, 0, 60]), (g.RAIL_SET, [0, 60, -25]),
        (["guide_la", "guide_lb", "guide_ra", "guide_rb"], [0, 0, -25]),
        (["insert_r4", "PROXY_hiby_r4"], [0, 0, -22]), (["PROXY_lcd", "PROXY_dsi_ribbon"], [0, 0, -22]),
        (["deck_pi", "deck_bank", "base_rail"], [0, 0, 45]), (["PROXY_th40"], [0, -30, 70]),
        (BANK, [120, 0, 0]), (["shutter_rear", "io_rear"], [0, 45, 0]), (["shutter_side", "io_side"], [-45, 0, 0]),
        (["sd_hatch"], [0, 0, -30]), (["PROXY_pi2b", "PROXY_microsd"], [0, 0, 22]), (["accent_front"], [0, -20, 0]),
        (["lid_spine", "hinge_barrel_l", "hinge_barrel_r", "PROXY_hinge_l", "PROXY_hinge_r"], [0, 30, 0])]),
}
for a in (15, 30, 45, 60, 75, 90, 105, 120):
    STATES[f"sweep_{a:03d}"] = dict(angle=a)


def all_bodies():
    out = []
    for k in list(g.PRINTED) + list(g.PROXIES):
        out += g.names_of(k)
    return out


def full():
    cmds = []
    for k, f in list(g.PRINTED.items()) + list(g.PROXIES.items()):
        cmds += f()
    by_col = {}
    for b, col in g.COLOURS.items():
        by_col.setdefault((col, 0.45 if b == "audio_door" else 1.0), []).append(b)
    for (col, op), bodies in by_col.items():
        cmds.append(g.C("appearance.assign", bodies=bodies, color=col, opacity=op))
    return cmds


def state(angle=0.0, door=0.0, echo=False, hide=(), moves=(), check=True, feet=False, split=False):
    hidden = set(hide) | set(R4 if echo else ECHO)
    shown = [b for b in all_bodies() if b not in hidden]
    c = [g.C("browser.visibility", visible=False, items=sorted(hidden))]
    for bodies, t in moves:
        bs = [b for b in bodies if b in shown]
        if bs:
            c.append(g.C("solid.move", bodies=bs, translate=list(t), name=g.uid("st_move")))
    if feet:
        c.append(g.C("solid.move", bodies=g.RAIL_SET, translate=[0, V["rail_travel"], 0], name=g.uid("st_rail")))
    if split:
        c.append(g.C("solid.split_body", body="base", plane={"origin": [g.XS, 0, 0], "normal": [1, 0, 0]}))
    if door:
        c.append(g.C("solid.move", bodies=["audio_door"], axis=[0, 1, 0], angle=g.DOOR_SIGN * door,
                     origin=g.DOOR_PIVOT, name=g.uid("st_door")))
    if angle:
        c.append(g.C("solid.move", bodies=[b for b in g.LID if b in shown], axis=[-1, 0, 0], angle=angle,
                     origin=[0, g.AY, g.AZ], name=g.uid("st_lid")))
    if check:
        c.append(g.C("inspect.interference", bodies=shown))
    return c


if __name__ == "__main__":
    print(g.write("full", full()))
    for n, kw in STATES.items():
        g.write("state_" + n, state(**kw))
    print(len(STATES), "state files;", len(all_bodies()), "bodies")
