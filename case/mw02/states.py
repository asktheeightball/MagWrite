#!/usr/bin/env python3
"""Check scripts for the SolidCraft MCP server: static states and sampled motions, each one self-undoing.

  python states.py     writes scripts/chk_<name>.json and scripts/chk_<name>.states.json for every check below,
                       plus scripts/paint.json (colours for bodies the kernel split and renamed)

Needs evidence/bodies.json (written by `evidence.py ingest` of the build reply): the kernel's actual body names.
Every check: show everything, hide what the state excludes, move, inspect.interference on what is shown, ... ,
then a full measure of the last state (its bounding boxes are the envelope evidence), then undo every move.
The .states.json file says, for each interference result in order, which state it is (evidence.py uses it).
"""
import json
import os
import re

import assembly as asm
import eng_cable as cab
import eng_dock as dock
import eng_door as door
import eng_hinge as hinge
import eng_io as io
import eng_power as power
import eng_stab as stab
import generate as g
from registry import V

HERE = g.HERE
ACTUAL = json.load(open(os.path.join(HERE, "evidence", "bodies.json"), encoding="utf-8"))["bodies"]
C = g.C
A = V["open_angle"]


def expand(names):
    """Logical names -> the kernel's names (a split body is 'name', 'name (1)', ...)."""
    out = []
    for n in names:
        out += [a for a in ACTUAL if a == n or re.fullmatch(re.escape(n) + r" \(\d+\)'*", a)]
    return out


ALL = expand(asm.all_bodies())
LID = expand(asm.lid_bodies())
R4 = expand(["insert_r4", "PROXY_hiby_r4"])
ECHO = expand(["insert_echo", "PROXY_echo_mini"])
FLEX = {a: f"PROXY_ffc_flex_{a:03d}" for a in cab.FLEX_ANGLES}
PLUGS = expand(io.PLUG_SET)
LEAD = expand(["PROXY_ra_microusb"])                    # the internal power lead's plug, in the Pi's socket
DOOR = expand(door.DOOR_SET)
BAR = expand(stab.RAIL_SET)
CART = expand(power.CARTRIDGE_SET)
KB = expand(["PROXY_th40"])


class Script:
    def __init__(self, name):
        self.name, self.do, self.undo, self.states, self.hidden, self.measures, self.clears = name, [], [], [], set(), [], []

    def show(self, player="r4", lid_angle=0.0, plugs=False, hide=()):
        hidden = set(expand(hide))
        hidden |= set(ECHO if player == "r4" else R4 if player == "echo" else R4 + ECHO)
        hidden |= {b for a, b in FLEX.items() if abs(a - lid_angle) > 0.01}
        hidden |= set(LEAD) if plugs else set(PLUGS)
        self.hidden = hidden
        self.do.append(C("browser.visibility", visible=True, items=ALL))
        self.do.append(C("browser.visibility", visible=False, items=sorted(hidden)))

    def move(self, bodies, translate=None, axis=None, angle=None, origin=None, tag="m"):
        if not bodies:
            return
        n = f"{self.name}_{tag}{len(self.do)}"
        if translate:
            self.do.append(C("solid.move", bodies=bodies, translate=list(translate), name=n))
            self.undo.insert(0, C("solid.move", bodies=bodies, translate=[-x for x in translate], name=n + "_back"))
        else:
            self.do.append(C("solid.move", bodies=bodies, axis=list(axis), angle=angle, origin=list(origin), name=n))
            self.undo.insert(0, C("solid.move", bodies=bodies, axis=list(axis), angle=-angle, origin=list(origin), name=n + "_back"))

    def lid(self, angle):
        self.move(LID, axis=[-1, 0, 0], angle=angle, origin=[0, g.AY, g.AZ], tag="lid")

    def door(self, angle):
        self.move(DOOR, axis=[0, 1, 0], angle=door.SIGN * angle, origin=door.PIVOT, tag="door")

    def latches(self, angle):
        for nm, s in dock.LATCH_SET.items():
            self.move(expand(s["bodies"]), axis=[0, 0, 1], angle=s["sign"] * angle, origin=s["origin"], tag="latch")

    def check(self, label, **info):
        shown = [b for b in ALL if b not in self.hidden]
        self.do.append(C("inspect.interference", bodies=shown))
        self.states.append(dict(name=label, **info))

    def measure(self, label):
        """Kernel measurement of every body in the state as it stands: its boxes are the envelope evidence."""
        self.do.append(C("inspect.measure"))
        self.measures.append(dict(measure=label, hidden=sorted(self.hidden)))

    def clear(self, label, bodies, against, need, limit=6.0, contact=()):
        """Smallest distance between two groups of bodies, by the kernel. need: the least the design allows (mm)."""
        a, b = expand(bodies), [x for x in expand(against) if x not in expand(bodies)]
        self.do.append(C("inspect.clearance", bodies=a, against=b, clearance=limit))
        self.clears.append(dict(label=label, need=need, limit=limit, contact=list(contact), n_bodies=len(a), n_against=len(b)))

    def finish(self):
        cmds = self.do + self.undo
        if self.clears:
            json.dump(self.clears, open(os.path.join(HERE, "scripts", f"chk_{self.name}.clearances.json"), "w"), indent=1)
        if self.measures:
            json.dump(self.measures, open(os.path.join(HERE, "scripts", f"chk_{self.name}.measures.json"), "w"), indent=1)
        cmds += [C("browser.visibility", visible=True, items=ALL), C("browser.visibility", visible=False, items=sorted(set(ECHO) | set(PLUGS)
                 | {b for a, b in FLEX.items() if a != 0}))]
        g.write("chk_" + self.name, cmds)
        json.dump(self.states, open(os.path.join(HERE, "scripts", f"chk_{self.name}.states.json"), "w"), indent=1)
        return len(self.states)


def static_states():
    """One file, many states: each is set up from closed, checked, and undone before the next."""
    table = [
        ("closed", dict()),
        ("closed, Echo Mini", dict(player="echo")),
        ("closed, no player", dict(player="none")),
        ("closed, shutters open, cables in", dict(shutters=True, plugs=True)),
        ("closed, bar out", dict(bar=True)),
        (f"open {A:g}, bar out", dict(lid=A, bar=True)),
        (f"open {A:g}, bar stowed", dict(lid=A)),
        (f"open {A:g}, bar out, door open, R4", dict(lid=A, bar=True, door=door.OPEN)),
        (f"open {A:g}, bar out, door open, Echo Mini", dict(lid=A, bar=True, door=door.OPEN, player="echo")),
        (f"open {A:g}, bar out, door open, bay empty", dict(lid=A, bar=True, door=door.OPEN, player="none")),
        (f"open {A:g}, bar out, latches open, keyboard out", dict(lid=A, bar=True, latch=dock.OPEN_DEG, kb=(0, -80, 60))),
        (f"open {A:g}, bar out, cartridge out", dict(lid=A, bar=True, cart=190.0)),
        (f"open {A:g}, bar out, shutters open, cables in", dict(lid=A, bar=True, shutters=True, plugs=True)),
        ("open 60, bar out", dict(lid=60.0, bar=True)),
    ]
    files = []
    for i in range(0, len(table), 5):
        s = Script(f"static{i // 5 + 1}")
        for label, st in table[i:i + 5]:
            n0 = len(s.undo)
            s.show(player=st.get("player", "r4"), lid_angle=st.get("lid", 0.0), plugs=st.get("plugs", False), hide=["PROXY_th40"] if st.get("kb") is False else ())
            if st.get("bar"):
                s.move(BAR, translate=[0, V["rail_travel"], 0], tag="bar")
            if st.get("shutters"):
                s.move(expand(["shutter_rear"]), translate=[io.TR_REAR, 0, 0], tag="shr")
                s.move(expand(["shutter_side"]), translate=[0, -io.TR_SIDE, 0], tag="shs")
            if st.get("cart"):
                s.move(CART, translate=[st["cart"], 0, 0], tag="cart")
            if st.get("latch"):
                s.latches(st["latch"])
            if st.get("kb"):
                s.move(KB, translate=list(st["kb"]), tag="kb")
            if st.get("door"):
                s.door(st["door"])
            if st.get("lid"):
                s.lid(st["lid"])
            s.check(label, lid_angle=st.get("lid", 0.0), transit=st.get("lid", 0.0) not in hinge.DET_ANGLES)
            back = s.undo[:len(s.undo) - n0]            # undo this state's moves now, so the next starts from closed
            s.do += back
            del s.undo[:len(s.undo) - n0]
        files.append((s.name, s.finish()))
    return files


def sweeps():
    files = []
    # lid: every 5 degrees to 1 degree past the stop; the cable's flex stand-ins are checked separately at their own angles
    s = Script("sweep_lid")
    s.show(lid_angle=-1)
    s.move(BAR, translate=[0, V["rail_travel"], 0], tag="bar")
    step, a = 5.0, 0.0
    while a < A - 1e-6:
        d = min(step, A - a)
        a += d
        s.lid(d)
        s.check(f"lid {a:g}", lid_angle=a, transit=a not in hinge.DET_ANGLES)
    s.lid(1.0)
    s.check(f"lid {A + 1:g} (1 deg past the stop: the stop rib, and the pawls 1 deg out of their notch, must be the only overlaps)",
            lid_angle=A + 1, transit=True)
    files.append((s.name, s.finish()))
    # cable flex stand-ins, each at its own lid angle
    s = Script("cable_flex")
    for a in cab.FLEX_ANGLES:
        n0 = len(s.undo)
        s.show(lid_angle=a)
        if a:
            s.lid(float(a))
        s.check(f"cable at lid {a}", lid_angle=float(a), transit=float(a) not in hinge.DET_ANGLES)
        back = s.undo[:len(s.undo) - n0]
        s.do += back
        del s.undo[:len(s.undo) - n0]
    files.append((s.name, s.finish()))
    # audio door: every 10 degrees to its stop, lid open, with each player and empty
    for player in ("r4", "echo"):
        s = Script(f"sweep_door_{player}")
        s.show(player=player, lid_angle=A)
        s.lid(A)
        for k in range(9):                            # to the design opening, 90 deg
            s.move(DOOR, axis=_lid_axis(), angle=door.SIGN * 10.0, origin=_lid_point(door.PIVOT), tag="door")
            s.check(f"door {10 * (k + 1)}, {player}", lid_angle=A)
        files.append((s.name, s.finish()))
    # stabilizer bar, shutters, cartridge: sampled along their travel
    s = Script("sweep_slides")
    s.show(plugs=False)
    for k in range(5):
        s.move(BAR, translate=[0, V["rail_travel"] / 5, 0], tag="bar")
        s.check(f"bar {V['rail_travel'] / 5 * (k + 1):g} mm", transit=k < 4)
    for k in range(4):
        s.move(expand(["shutter_rear"]), translate=[io.TR_REAR / 4, 0, 0], tag="shr")
        s.move(expand(["shutter_side"]), translate=[0, -io.TR_SIDE / 4, 0], tag="shs")
        s.check(f"shutters {25 * (k + 1)} % open", transit=k < 3)
    for k in range(8):
        s.move(CART, translate=[25.0, 0, 0], tag="cart")
        s.check(f"cartridge {25 * (k + 1)} mm out", transit=True)
    files.append((s.name, s.finish()))
    # keyboard: latches in steps, then the keyboard straight up and out
    s = Script("sweep_keyboard")
    s.show(lid_angle=A)
    s.move(BAR, translate=[0, V["rail_travel"], 0], tag="bar")
    s.lid(A)
    for k in range(4):
        s.latches(dock.OPEN_DEG / 4)
        s.check(f"lid open, bar out, latches {dock.OPEN_DEG / 4 * (k + 1):g} deg", lid_angle=A)
    for k in range(5):
        s.move(KB, translate=[0, 0, 8.0], tag="kb")
        s.check(f"lid open, keyboard lifted {8 * (k + 1)} mm", lid_angle=A)
    files.append((s.name, s.finish()))
    # interlock: with the bar stowed the latch must be stopped before it lets the keyboard go
    s = Script("interlock")
    s.show()
    n = dock.interlock_numbers()
    s.latches(n["blocked_at_deg"] - 2.0)
    s.check("bar stowed, latches 2 deg short of the block: free", blocked_at=n["blocked_at_deg"])
    s.latches(4.0)
    s.check("bar stowed, latches 2 deg past the block: must hit the rail", expect="overlap latch blocker / rail")
    files.append((s.name, s.finish()))
    return files


def audio_and_keys():
    """Player lifted out of its insert, insert tipped out of the bay (both players), and the four keys pressed."""
    import math
    import eng_bay as bay
    import eng_ctrl as ctrl
    t = math.radians(A)
    out = [0.0, -math.sin(t), -math.cos(t)]                    # "out of the bay" (the lid's own -Z) as the base sees it at open_angle
    files = []
    for player, body, ins in (("r4", "PROXY_hiby_r4", "insert_r4"), ("echo", "PROXY_echo_mini", "insert_echo")):
        s = Script(f"sweep_audio_{player}")
        s.show(player=player, lid_angle=A)
        s.move(BAR, translate=[0, V["rail_travel"], 0], tag="bar")
        s.lid(A)
        s.move(DOOR, axis=_lid_axis(), angle=door.SIGN * door.OPEN, origin=_lid_point(door.PIVOT), tag="door")
        s.check(f"{player}: door open {door.OPEN:g}", lid_angle=A)
        for k in range(5):
            s.move(expand([body]), translate=[6.0 * v for v in out], tag="player")
            s.check(f"{player}: player lifted {6 * (k + 1)} mm out of its insert", lid_angle=A)
        s.move(expand([body]), translate=[60.0 * v for v in out], tag="player")       # well clear before the insert moves
        # the insert comes out as it does in the hand: tab pressed, far end tipped out about the two lugs until it is over
        # the lid's face, then drawn off the lugs, then lifted away
        pivot = _lid_point([0.0, bay.BY1, bay.PIVOT_Z])
        steps = 4
        for k in range(steps):
            s.move(expand([ins]), axis=[1, 0, 0], angle=bay.TIP_MAX / steps, origin=pivot, tag="insert")
            s.check(f"{player}: insert tipped {bay.TIP_MAX / steps * (k + 1):g} deg about its lugs (tab pressed)", lid_angle=A)
        along = math.radians(180.0 - A + bay.TIP_MAX)                                # the tipped insert's own length, away from the hinge
        s.move(expand([ins]), translate=[0.0, 3.0 * math.cos(along), 3.0 * math.sin(along)], tag="insert")
        s.check(f"{player}: insert drawn 3 mm off its lugs", lid_angle=A)
        s.move(expand([ins]), translate=[40.0 * v for v in out], tag="insert")
        s.check(f"{player}: insert lifted 40 mm clear", lid_angle=A)
        files.append((s.name, s.finish()))
    s = Script("keys")
    s.show()
    s.move(expand(["button1", "button2", "button3", "button4"]), translate=[0, 0, 0.3], tag="keys")
    s.check("all four keys pressed 0.3 mm (0.1 free play + 0.2 of switch travel)", expect="keys pressed")
    files.append((s.name, s.finish()))
    return files


def envelope():
    """Closed and open envelopes from the kernel's own bounding boxes (finding N01)."""
    s = Script("envelope")
    for label, st in (("closed", dict()), ("open, bar stowed", dict(lid=A)), ("open, bar out", dict(lid=A, bar=True)),
                      ("open, bar out, door open", dict(lid=A, bar=True, door=door.OPEN))):
        n0 = len(s.undo)
        s.show(lid_angle=st.get("lid", 0.0))
        if st.get("bar"):
            s.move(BAR, translate=[0, V["rail_travel"], 0], tag="bar")
        if st.get("door"):
            s.door(st["door"])
        if st.get("lid"):
            s.lid(st["lid"])
        s.measure(label)
        back = s.undo[:len(s.undo) - n0]
        s.do += back
        del s.undo[:len(s.undo) - n0]
    return [(s.name, s.finish())]


def clearances():
    """Critical minimum clearances, each measured by the kernel in the state where it matters."""
    base = ["base", "base_plinth", "base_stripe"]
    lid_printed = [b for b in asm.lid_bodies() if not b.startswith(("PROXY_", "HW_"))]
    screws = [b for b in asm.all_bodies() if b.startswith(("HW_scr_", "HW_nut_", "HW_hinge_"))]
    bought = ["PROXY_th40", "PROXY_pi2b", "PROXY_lcd", "PROXY_hiby_r4", "PROXY_power_bank", "PROXY_microsd", "PROXY_ctrl_board", "PROXY_encoder"]
    s = Script("clearance")
    s.show()
    # ---- shut, everything in
    shells = ["lid_display", "lid_audio", "lid_spine", "front_latch"]
    s.clear("keycaps to everything on the shut lid's face (bezel, strip, dial, keys, door, LCD)", ["PROXY_th40"],
            [b for b in asm.lid_bodies() if b not in shells], V["close_gap"] - 0.7)
    s.clear("keyboard to the shut lid's skirt (sideways)", ["PROXY_th40"], shells, 0.5)
    s.clear("keyboard to its latches, decks and name plate", ["PROXY_th40"], ["kb_latch_l", "kb_latch_r", "deck_pi", "deck_bank", "name_plate"], 0.25)
    s.clear("LCD to bezel, lid and strip (it touches only its two carrier bars; its cable plugs into it)", ["PROXY_lcd"],
            ["lid_display", "lcd_bezel", "strip_plate", "PROXY_ffc_aux_lid", "ffc_clamp"], 0.25)
    s.clear("R4 to door, window pads and insert", ["PROXY_hiby_r4"], ["audio_door", "door_window", "insert_r4", "lid_audio", "door_bezel"], 0.15)
    s.clear("Pi to base, deck posts, panels (it stands on four standoffs and under four posts)", ["PROXY_pi2b"],
            base + ["deck_pi", "io_rear", "io_side", "sd_hatch", "usb_dock", "PROXY_ffc_base", "PROXY_ra_microusb"], 0.15,
            contact=["base", "PROXY_ra_microusb", "PROXY_ffc_base"])      # standoffs under it; the power plug and the display cable are plugged into it
    s.clear("power bank to cartridge and deck", ["PROXY_power_bank"], ["bank_carrier", "deck_bank", "PROXY_usb_a_socket"] + base, 0.3)
    s.clear("shutters to their tracks, grooves and panels", ["shutter_rear", "shutter_side"], ["track_rear", "track_side", "io_rear", "io_side"] + base, 0.15)
    s.clear("stabilizer rails to gibs and floor slots, stowed", ["rail_l", "rail_r"], ["rail_gib_lo", "rail_gib_li", "rail_gib_ro", "rail_gib_ri"] + base, 0.15,
            contact=["rail_gib_li", "rail_gib_ri"])             # the detent bump sits in its notch
    s.clear("screws and nuts to bought hardware", screws, bought, 0.15,
            contact=["PROXY_lcd", "PROXY_ctrl_board"])          # the LCD's own pillar screws, the control board's two screws. Keel screw heads sit 0.2 under the keyboard
    s.clear("shut lid to name plate, decks, rear rail and cable post", ["name_plate", "deck_pi", "deck_bank", "base_rail", "ffc_cover"], lid_printed, 0.5)
    s.clear("cable in the guide to guide walls and cover", ["PROXY_ffc_base"], ["base_rail", "ffc_cover", "name_plate", "deck_pi", "deck_bank"], 0.0,
            contact=["name_plate", "deck_pi"])                  # held between the name plate's rib and the deck
    # ---- Echo Mini in place of the R4
    s.show(player="echo")
    s.clear("Echo Mini to door, window pads and insert", ["PROXY_echo_mini"], ["audio_door", "door_window", "insert_echo", "lid_audio", "door_bezel"], 0.15)
    # ---- shutters open, every native plug in
    s.show(plugs=True)
    s.move(expand(["shutter_rear"]), translate=[io.TR_REAR, 0, 0], tag="shr")
    s.move(expand(["shutter_side"]), translate=[0, -io.TR_SIDE, 0], tag="shs")
    s.clear("native plugs to openings, track plates and each other", io.PLUG_SET,
            ["io_rear", "io_side", "track_rear", "track_side", "shutter_rear", "shutter_side", "PROXY_nano_receiver"] + base + io.PLUG_SET, 0.5)
    back = list(s.undo)
    s.do += back
    s.undo.clear()
    # ---- bar out
    s.show()
    s.move(BAR, translate=[0, V["rail_travel"], 0], tag="bar")
    s.clear("stabilizer rails to gibs and floor slots, deployed", ["rail_l", "rail_r"], ["rail_gib_lo", "rail_gib_li", "rail_gib_ro", "rail_gib_ri"] + base, 0.15,
            contact=["rail_gib_li", "rail_gib_ri"])             # the stop lug stands 0.3 from the inner gib; contact there is the stop
    s.do += list(s.undo)
    s.undo.clear()
    # ---- the flexing cable at each modelled lid angle
    for a in cab.FLEX_ANGLES:
        s.show(lid_angle=a)
        if a:
            s.lid(float(a))
        s.clear(f"flexing cable to hinge, chamber and guide, lid {a}", [FLEX[a]], ["lid_spine", "lid_display", "base_rail", "ffc_cover", "ffc_clamp", "hinge_barrel_l"], 0.2)
        s.do += list(s.undo)
        s.undo.clear()
    return [(s.name, s.finish() or len(s.clears))]


def _lid_axis():
    """Door hinge axis (lid frame: +Y) as the base sees it with the lid at open_angle."""
    return [0, _rot(1.0, 0.0)[0], _rot(1.0, 0.0)[1]]


def _rot(y, z):
    import math
    t = math.radians(A)
    return (y * math.cos(t) + z * math.sin(t), -y * math.sin(t) + z * math.cos(t))


def _lid_point(p):
    y, z = _rot(p[1] - g.AY, p[2] - g.AZ)
    return [p[0], g.AY + y, g.AZ + z]


def paint():
    col = asm.colours()
    cmds = []
    for a in ACTUAL:
        base = re.sub(r" \(\d+\)'*$", "", a)
        if a != base and base in col:
            cmds.append(C("appearance.assign", bodies=[a], color=col[base], opacity=1.0))
    cmds.append(C("browser.visibility", visible=False, items=sorted(set(ECHO) | set(PLUGS) | {b for a, b in FLEX.items() if a != 0})))
    g.write("paint", cmds)


if __name__ == "__main__":
    paint()
    for name, n in static_states() + sweeps() + envelope() + clearances() + audio_and_keys():
        print(f"chk_{name}: {n} checks")
