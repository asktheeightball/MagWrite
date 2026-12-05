#!/usr/bin/env python3
"""Keep raw SolidCraft replies and judge them.

  python evidence.py ingest <reply file> <name>     copy a kernel reply into evidence/raw/<name>.json and summarise it
  python evidence.py report                         re-judge everything in evidence/raw/ and write evidence/checks.json

A reply file is what the MCP client saved (a JSON list of content blocks) or the bare reply JSON.
Every overlap the kernel reports is classified by ALLOW below; anything that matches no rule is UNEXPLAINED and
fails the check. Nothing is ignored silently: allowed overlaps are counted and listed by rule.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "evidence", "raw")


def _meta():
    return json.load(open(os.path.join(HERE, "scripts", "meta.json"), encoding="utf-8"))


def load_reply(path):
    data = json.load(open(path, encoding="utf-8"))
    if isinstance(data, list) and data and isinstance(data[0], dict) and "text" in data[0]:
        text = data[0]["text"]
        try:
            return json.loads(text)
        except json.JSONDecodeError:                 # an error reply: message, then the JSON body
            return json.loads(text[text.index("{"):])
    return data


def cat(body):
    return "proxy" if body.startswith("PROXY_") else "hardware" if body.startswith("HW_") else "printed"


def _base(n):
    """Kernel piece name -> logical body ('base_stripe (2)' -> 'base'; the three colour layers of the base are one part)."""
    n = re.sub(r" \(\d+\)'*$", "", n)
    return "base" if n in ("base_plinth", "base_stripe") else n


_FAST = None


def _thread(a, b, v):
    """A type P screw overlaps the part it threads into by the thread depth: 3.0 screw in a 2.7 pilot."""
    global _FAST
    if _FAST is None:
        _FAST = {"HW_scr_" + f["id"]: f for f in _meta()["fasteners"] if f["type"] == "P"}
    for s, o in ((a, b), (b, a)):
        f = _FAST.get(s)
        if f and _base(o) == f["into"]:
            return v <= 1.5 * f["engage"] + 0.5              # annulus 1.34 mm2 per mm of thread, plus a margin
    return False


# sprung detents: the bump overlaps its partner while it rides between notches (in reality the finger bends away)
DETENT_PAIRS = [("hinge_pawl_", "hinge_barrel_", 3.0), ("rail_guide_", "rail_", 4.0), ("shutter_rear", "track_rear", 3.0),
                ("shutter_side", "track_side", 3.0), ("bank_carrier", "base", 6.0), ("insert_", "lid_audio", 12.0)]


def _detent(a, b, v, st):
    if not st.get("transit"):
        return False
    for p, q, cap in DETENT_PAIRS:
        for s, o in ((a, b), (b, a)):
            if s.startswith(p) and _base(o).startswith(q) and v <= cap:
                return True
    return False


# (rule name, test(a, b, volume, state) -> bool, why it is intended)
ALLOW = [
    ("thread forming", lambda a, b, v, st: _thread(a, b, v),
     "M3 screw modelled at 3.0 mm in the 2.7 mm pilot hole it cuts its own thread in"),
    ("switch travel", lambda a, b, v, st: st.get("expect") == "keys pressed" and v <= 3.0
     and any(x.startswith(("button", "key_strip")) for x in (a, b)) and any(x.startswith("PROXY_tact") for x in (a, b)),
     "a key cap pressed into its switch's plunger: the stand-in for the switch does not move, the real plunger does"),
    ("detent in transit", _detent,
     "a sprung detent bump between its notches: the model does not bend the finger, the print does"),
    ("designed stop", lambda a, b, v, st: st.get("lid_angle", 0) > st.get("open_angle", 999) and v <= 40.0
     and {a, b} & {"base_rail"} and any(x in (a, b) for x in ("lid_spine", "hinge_barrel_l", "hinge_barrel_r")),
     "stop rib driven past open_angle on purpose, to show that the stop engages"),
    ("interlock demonstration", lambda a, b, v, st: st.get("expect") == "overlap latch blocker / rail"
     and any(x.startswith("kb_block_") for x in (a, b)) and any(x.startswith("rail_") for x in (a, b)),
     "latch blocker driven into the stowed rail on purpose, to show that the interlock blocks it"),
]


def classify(pair, state):
    a, b, v = pair["a"], pair["b"], pair.get("volume_mm3", 0.0)
    for name, test, why in ALLOW:
        if test(a, b, v, state):
            return name
    return "UNEXPLAINED"


def interference_results(reply):
    return [r for r in reply.get("results", []) if isinstance(r, dict) and "interferences" in r and "pairs_candidate" in r]


def judge(reply, states=None):
    """One row per inspect.interference result in the reply. `states` gives lid_angle etc. per result, in order."""
    rows = []
    meta = _meta()
    for i, r in enumerate(interference_results(reply)):
        st = dict(open_angle=meta.get("open_angle", 115.0))
        if states and i < len(states):
            st.update(states[i])
        by_rule, bad = {}, []
        for p in r["interferences"]:
            rule = classify(p, st)
            by_rule[rule] = by_rule.get(rule, 0) + 1
            if rule == "UNEXPLAINED":
                bad.append(dict(a=p["a"], b=p["b"], volume_mm3=round(p["volume_mm3"], 3),
                                bbox=[[round(x, 1) for x in p["bbox"]["min"]], [round(x, 1) for x in p["bbox"]["max"]]]))
        unchecked = [dict(a=u.get("a"), b=u.get("b"), reason=(u.get("reason") or "")[:90]) for u in r.get("unchecked", [])]
        rows.append(dict(state=st.get("name", f"result {i}"), checked=r.get("checked"), reported=len(r["interferences"]), by_rule=by_rule,
                         unexplained=bad, unchecked=unchecked, truncated=r.get("truncated", False), budget_exceeded=r.get("budget_exceeded", False),
                         passed=not bad and not unchecked and not r.get("truncated") and not r.get("budget_exceeded")))
    return rows


def build_summary(reply):
    res = reply.get("results", [])
    created, warnings = [], []
    for r in res:
        if not isinstance(r, dict):
            continue
        created += r.get("created_bodies", []) or []
        if r.get("warning"):
            warnings.append((r.get("name"), r["warning"]))
    out = dict(ok=reply.get("ok"), completed=reply.get("completed"), created=len(created))
    if reply.get("failed"):
        out["failed"] = reply["failed"]
    odd = [w for w in warnings if "doesn't touch `base_stripe`" not in w[1]]
    out["warnings"] = len(warnings)
    out["warnings_other_than_stripe_islands"] = odd
    out["multi_piece_names"] = sorted(b for b in created if " (" in b)
    return out, created


def ingest(src, name):
    reply = load_reply(src)
    os.makedirs(RAW, exist_ok=True)
    meta = _meta()
    wrapped = dict(geometry_rev=meta["geometry_rev"], name=name, reply=reply)
    json.dump(wrapped, open(os.path.join(RAW, name + ".json"), "w", encoding="utf-8"))
    out, created = build_summary(reply)
    if created and out["created"] > 20:              # a build: remember what the kernel actually named the bodies
        json.dump(dict(geometry_rev=meta["geometry_rev"], bodies=created), open(os.path.join(HERE, "evidence", "bodies.json"), "w"), indent=1)
        expected = set(meta["bodies"])
        got = set(created)
        out["missing_bodies"] = sorted(expected - got)
        out["unexpected_bodies"] = sorted(b for b in got - expected if not re.sub(r" \(\d+\)'*$", "", b) in expected)
    rows = judge(reply)
    print(json.dumps(out, indent=1, default=str))
    for row in rows:
        print(json.dumps({k: row[k] for k in ("state", "checked", "reported", "by_rule", "unexplained", "unchecked", "passed")}))
    return reply


def clearance_report():
    """evidence/clearances.json: for each clearance check, the smallest distance the kernel found, and whether it meets the need."""
    p = os.path.join(RAW, "chk_clearance.json")
    sp = os.path.join(HERE, "scripts", "chk_clearance.clearances.json")
    if not (os.path.exists(p) and os.path.exists(sp)):
        return []
    w = json.load(open(p, encoding="utf-8"))
    spec = json.load(open(sp, encoding="utf-8"))
    res = [r for r in w["reply"].get("results", []) if isinstance(r, dict) and "near" in r and "overlaps" in r]
    assert len(res) == len(spec), f"{len(res)} clearance results for {len(spec)} checks"
    out = []
    for s, r in zip(spec, res):
        near = [n for n in r["near"] if n["a"] not in s["contact"] and n["b"] not in s["contact"]
                and _base(n["a"]) not in s["contact"] and _base(n["b"]) not in s["contact"]]
        touching = [n for n in r["near"] if n not in near]
        over = [o for o in r["overlaps"] if not _thread(o["a"], o["b"], o["volume_mm3"])]
        m = min(near, key=lambda n: n["distance_mm"]) if near else None
        row = dict(check=s["label"], need_mm=s["need"], searched_within_mm=s["limit"],
                   min_mm=round(m["distance_mm"], 3) if m else None, pair=[m["a"], m["b"]] if m else None,
                   at=[round(x, 1) for x in m["from"]] if m else None,
                   intended_contacts=sorted({_base(n["a"]) + " / " + _base(n["b"]) for n in touching if n["distance_mm"] < 0.05}),
                   overlaps=[dict(a=o["a"], b=o["b"], volume_mm3=round(o["volume_mm3"], 3)) for o in over],
                   unchecked=len(r.get("unchecked", [])), truncated=r.get("truncated", False), pairs=r.get("pairs_checked"))
        row["passed"] = (m is None or m["distance_mm"] >= s["need"] - 1e-6) and not over and not row["truncated"]
        out.append(row)
    json.dump(dict(geometry_rev=w["geometry_rev"], rows=out), open(os.path.join(HERE, "evidence", "clearances.json"), "w"), indent=1)
    print(f"{len(out)} clearance checks; {sum(1 for r in out if r['passed'])} passed (geometry_rev {w['geometry_rev']})")
    for r in out:
        d = "more than %g" % r["searched_within_mm"] if r["min_mm"] is None else "%.2f" % r["min_mm"]
        print(f"  {'ok  ' if r['passed'] else 'FAIL'} {d:>12} mm (need {r['need_mm']:g})  {r['check']}" + (f"  [{r['pair'][0]} / {r['pair'][1]}]" if r["pair"] else "")
              + (f"  OVERLAPS {r['overlaps'][:2]}" if r["overlaps"] else ""))
    return out


def report():
    """Re-judge every raw reply against the current allow-list, using the state table each check script saved."""
    out = []
    for f in sorted(os.listdir(RAW)):
        if not f.startswith("chk_") or f == "chk_clearance.json":
            continue
        w = json.load(open(os.path.join(RAW, f), encoding="utf-8"))
        sp = os.path.join(HERE, "scripts", w["name"] + ".states.json")
        states = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else None
        for row in judge(w["reply"], states):
            row.update(check=w["name"], geometry_rev=w["geometry_rev"])
            out.append(row)
    rev = _meta()["geometry_rev"]
    stale = sorted({r["check"] for r in out if r["geometry_rev"] != rev})
    json.dump(dict(geometry_rev=rev, stale_checks=stale, rows=out), open(os.path.join(HERE, "evidence", "checks.json"), "w"), indent=1)
    clearance_report()
    print(f"{len(out)} interference results; {sum(1 for r in out if r['passed'])} passed; stale (other revision): {stale or 'none'}")
    for r in out:
        if not r["passed"]:
            print("FAIL", r["check"], r["state"], r["unexplained"][:3], r["unchecked"][:2])
    return out


if __name__ == "__main__":
    if sys.argv[1] == "ingest":
        ingest(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "report":
        report()
