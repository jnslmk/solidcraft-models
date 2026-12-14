"""Read-only checks of the saved Stella part designs; never a generator.

For each part design (core, offset core, counter-clamp) it reloads the saved file in an
independent `solidcraft-cli` session, compares the default state with the FreeCAD source,
walks every documented parameter to both range ends and back, and checks in each state:
timeline health, zero-dof sketches, one closed single-shell body, the bounding box from the
driving parameters, and the mating interfaces measured on the actual faces (M3 insert pilots
or clearance holes, saddle seat, clamp arch). Nothing is saved.

    python3 models/stella/check.py [core|offset|clamp ...]
"""

import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = 1 / math.sqrt(3)          # sin 35.26 deg
B = math.sqrt(2 / 3)          # cos 35.26 deg
TOL = 2e-3                    # mm, positions and sizes

# (low, high, default) of every documented parameter; the walk visits low, high, default in turn.
RANGES = {
    "core": {
        "BaseTriangleHeight": (9, 11.5, 10.355151557367279),
        "ProfileEndShift": (16, 20, 19),
        "SaddleLength": (11, 14, 12),
        "BossFaceSetback": (0, 1, 0.35),
        "FastenerBossDepth": (6, 9, 8),
        "InsertPilotDiameter": (3.6, 4.2, 3.8),
        "BossFilletRadius": (8, 10, 10),
        "BedChamferSize": (0.2, 0.6, 0.4),
    },
    "offset": {
        "BaseTriangleHeight": (12, 18, 16),
        "SaddleLength": (10, 16, 12),
        "BedContactReach": (20, 27, 25),
        "BossFaceSetback": (0, 1, 0.35),
        "FastenerBossDepth": (6, 9, 8),
        "InsertPilotDiameter": (3.6, 4.2, 3.8),
        "BossFilletRadius": (8, 10, 10),
        "BedChamferSize": (0.2, 0.6, 0.4),
    },
    "clamp": {
        "ProfileRadius": (12.5, 13.5, 13.05),
        "NominalPreload": (0, 0.3, 0.1),
        "OuterArchRadius": (16.15, 19, 17.15),
        "BossHeight": (5, 8, 6),
        "ClampLength": (8, 16, 12),
        "ScrewClearance": (0.1, 0.5, 0.25),
        "CornerFilletRadius": (0.5, 2, 1),
        "BedChamferSize": (0.2, 0.8, 0.4),
    },
}
PARTS = {
    "core": ("stella_core.solidcraft", "StellaCore"),
    "offset": ("stella_offset_core.solidcraft", "StellaOffsetCore"),
    "clamp": ("stella_profile_clamp.solidcraft", "StellaProfileClamp"),
}
# FreeCAD source (Tip) volumes; rolled back to the feature before its FDM chamfer, the port matches them.
SOURCE = {
    "core": {"roll_to": "SixInsertPilots", "volume": 79050.42760348211},
    "offset": {"roll_to": "SixInsertPilots", "volume": 133764.85981575036},
    # source clamp minus the port's two R1 corner fillets, 2 * L * r^2 * (1 - pi/4)
    "clamp": {"roll_to": "CounterboredM3Clearance", "volume": 3544.049594896139 - 24 * (1 - math.pi / 4)},
}


def add(*a):
    return [sum(c) for c in zip(*a)]


def mul(k, v):
    return [k * c for c in v]


def rotz(v, deg):
    t = math.radians(deg)
    return [v[0] * math.cos(t) - v[1] * math.sin(t), v[0] * math.sin(t) + v[1] * math.cos(t), v[2]]


def dist_to_line(p, origin, axis):
    d = [p[i] - origin[i] for i in range(3)]
    n = math.sqrt(sum(a * a for a in axis))
    u = [a / n for a in axis]
    t = sum(d[i] * u[i] for i in range(3))
    return math.sqrt(max(0.0, sum(c * c for c in d) - t * t))


def parallel(a, b):
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    return abs(abs(sum(a[i] * b[i] for i in range(3))) / (na * nb) - 1) < 1e-6


# ---------------------------------------------------------------- part models (derived values and probes)
def core_frame(v, variant):
    pfz = 72.570627623861 + (v["SaddleLength"] - v["ProfileEndShift"]) * B if variant == "core" else 68.0
    sy = 68.953501237544 - v["ProfileEndShift"] * A + (30.75 * B if variant == "offset" else 0)
    soh = pfz - 69.633053288417 + v["ProfileEndShift"] * B
    return {"O": [0, sy, soh], "ey": [0, B, A], "et": [0, A, -B]}


def core_values(v, variant):
    v = dict(v)
    if variant == "offset":
        v["ProfileEndShift"] = 28
    return v


def core_probes(v, variant, body):
    v = core_values(v, variant)
    f = core_frame(v, variant)
    probes = []
    for k in range(3):
        for sx in (1, -1):
            x = sx * 40.17 / 2
            axis_pt = add(f["O"], [-x, 0, 0], mul(15.55, f["ey"]), mul(v["SaddleLength"] / 2, f["et"]))
            wall = add(axis_pt, mul(-2.0, f["ey"]), [v["InsertPilotDiameter"] / 2, 0, 0])
            probes.append(("pilot", rotz(wall, 120 * k), {"origin": rotz(axis_pt, 120 * k), "axis": rotz(f["ey"], 120 * k),
                                                          "diameter": v["InsertPilotDiameter"]}))
        seat_axis = add(f["O"], mul(13.05, f["ey"]), mul(v["SaddleLength"] / 2, f["et"]))
        seat = add(seat_axis, mul(-13.0, f["ey"]))
        probes.append(("seat", rotz(seat, 120 * k), {"origin": rotz(seat_axis, 120 * k), "axis": rotz(f["et"], 120 * k),
                                                     "diameter": 26.0}))
    return [{"type": "face", "body": body, "point": [round(c, 6) for c in p]} for _, p, _ in probes], probes


def core_bbox(v, variant):
    v = core_values(v, variant)
    f = core_frame(v, variant)
    pts = []
    for k in range(3):
        for sx in (1, -1):
            for t in (0, v["SaddleLength"]):
                pts.append(rotz(add(f["O"], [sx * 26.085, 0, 0], mul(15.55, f["ey"]), mul(t, f["et"])), 120 * k))
    top = f["O"][2] + 15.55 * A
    return {"xmax": max(p[0] for p in pts), "ymax": max(p[1] for p in pts), "ymin": min(p[1] for p in pts),
            "zmin": 0.0, "zmax": top}


def clamp_derived(v):
    d = dict(v)
    d["InnerArchRadius"] = v["ProfileRadius"] - v["NominalPreload"]
    d["ArchCenterOffset"] = 21.45 - 20.8
    d["S"] = 20.085 + 6
    d["ClearanceDiameter"] = 3 + v["ScrewClearance"]
    return d


def segment(r, dist):
    """Area of the part of a disc of radius r beyond a chord at signed distance dist from its centre."""
    return r * r * math.acos(dist / r) - dist * math.sqrt(r * r - dist * dist)


def clamp_volume(v):
    d = clamp_derived(v)
    ri, ro, c, h, s, ln = d["InnerArchRadius"], d["OuterArchRadius"], d["ArchCenterOffset"], d["BossHeight"], d["S"], d["ClampLength"]
    area = 2 * s * h + segment(ro, h - c) - segment(ri, -c)
    vol = area * ln
    vol -= 2 * (math.pi * (d["ClearanceDiameter"] / 2) ** 2 * (h - 3.2) + math.pi * 3 ** 2 * 3.2)
    r = d["CornerFilletRadius"]
    vol -= 2 * ln * r * r * (1 - math.pi / 4)
    # bed chamfer (d x d, right-angle edges): outer arch, both boss tops, both corner fillets, both boss ends (Pappus)
    ch = d["BedChamferSize"]
    tri = ch * ch / 2
    xo = math.sqrt(ro * ro - (h - c) ** 2)
    phi = math.pi - 2 * math.asin((h - c) / ro)
    vol -= tri * (phi * (ro - ch / 3))
    vol -= 2 * tri * ((s - r - xo) + math.pi / 2 * (r - ch / 3) + (h - r))
    return vol


def clamp_probes(v, body):
    d = clamp_derived(v)
    probes = []
    for sx in (1, -1):
        axis_pt = [sx * 20.085, 1.0, d["ClampLength"] / 2]
        probes.append(("clearance", [sx * 20.085 + d["ClearanceDiameter"] / 2, 1.0, d["ClampLength"] / 2],
                       {"origin": axis_pt, "axis": [0, 1, 0], "diameter": d["ClearanceDiameter"]}))
        probes.append(("counterbore", [sx * 20.085 + 3, d["BossHeight"] - 1.0, d["ClampLength"] / 2],
                       {"origin": axis_pt, "axis": [0, 1, 0], "diameter": 6.0}))
    apex = [0, d["ArchCenterOffset"] + d["InnerArchRadius"], d["ClampLength"] / 2]
    probes.append(("arch", apex, {"origin": [0, d["ArchCenterOffset"], 0], "axis": [0, 0, 1],
                                  "diameter": 2 * d["InnerArchRadius"]}))
    return [{"type": "face", "body": body, "point": [round(c, 6) for c in p]} for _, p, _ in probes], probes


# ---------------------------------------------------------------- running and checking
def run(design, commands):
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "walk.json"
        out = Path(tmp) / "out.json"
        script.write_text(json.dumps({"commands": commands}))
        done = subprocess.run(["solidcraft-cli", "run", str(script), "--in", str(design), "--results",
                               "--json-out", str(out)], capture_output=True, text=True)
        if done.returncode:
            raise SystemExit(f"{design.name}: solidcraft-cli failed: {done.stderr.strip()}")
        return json.loads(out.read_text())


def check_part(name):
    filename, body = PARTS[name]
    design = HERE / filename
    ranges = RANGES[name]
    states = [dict((k, r[2]) for k, r in ranges.items())]
    for pname, (lo, hi, default) in ranges.items():
        for value in (lo, hi, default):
            s = dict(states[-1])
            s[pname] = value
            states.append(s)

    commands, marks = [], []
    for i, s in enumerate(states):
        if i:
            changed = [k for k in s if s[k] != states[i - 1][k]]
            for k in changed:
                commands.append({"command": "parameters.change", "params": {"name": k, "expression": f"{s[k]} mm"}})
        items, probes = (clamp_probes(s, body) if name == "clamp" else core_probes(s, name, body))
        marks.append((len(commands), probes))
        commands.append({"command": "document.inspect", "params": {"measure": True}})
        commands += [{"command": "inspect.measure", "params": {"items": [it]}} for it in items]
    commands.append({"command": "timeline.roll_to", "params": {"feature": SOURCE[name]["roll_to"]}})
    commands.append({"command": "document.inspect", "params": {"measure": True}})
    results = run(design, commands)

    volumes, failures = [], []
    for (index, probes), s in zip(marks, states):
        doc = results[index]
        label = ", ".join(f"{k}={s[k]:g}" for k in ranges if s[k] != ranges[k][2]) or "default"
        errs = []
        for f in doc["timeline"]:
            if f["error"] or f["warning"]:
                errs.append(f"{f['name']}: {f['error'] or f['warning']}")
        errs += [f"sketch {sk['name']} dof {sk['dof']} {sk['status']}" for sk in doc["sketches"]
                 if sk["dof"] != 0 or sk["status"] != "solved"]
        errs += [f"param {p['name']}: {p['error']}" for p in doc["params"] if p["error"]]
        bodies = doc["bodies"]
        if len(bodies) != 1 or not bodies[0]["closed"] or bodies[0]["kernel"]["shells"] != 1:
            errs.append(f"bodies {[(b['name'], b['closed'], b['kernel']['shells']) for b in bodies]}")
        b = bodies[0]
        lo, hi = b["bbox"]["min"], b["bbox"]["max"]
        if name == "clamp":
            d = clamp_derived(s)
            exp = {"xmax": d["S"], "xmin": -d["S"], "ymin": 0.0, "ymax": d["ArchCenterOffset"] + d["OuterArchRadius"],
                   "zmin": 0.0, "zmax": d["ClampLength"]}
            got = {"xmax": hi[0], "xmin": lo[0], "ymin": lo[1], "ymax": hi[1], "zmin": lo[2], "zmax": hi[2]}
            ev = clamp_volume(s)
            if abs(b["volume_mm3"] - ev) > 2e-4 * ev:
                errs.append(f"volume {b['volume_mm3']:.3f} != analytic {ev:.3f}")
        else:
            exp = core_bbox(s, name)
            got = {"xmax": hi[0], "ymax": hi[1], "ymin": lo[1], "zmin": lo[2], "zmax": hi[2]}
            exp.pop("ymin")
            got.pop("ymin")
            if abs(lo[0] + hi[0]) > TOL:
                errs.append("bbox not symmetric in x")
        for k, e in exp.items():
            if abs(got[k] - e) > TOL:
                errs.append(f"bbox {k} {got[k]:.4f} != {e:.4f}")
        for j, (kind, point, want) in enumerate(probes):
            m = results[index + 1 + j]
            item = m["items"][0]
            if item.get("round") != "cylinder" or abs(item["diameter"] - want["diameter"]) > TOL:
                errs.append(f"{kind} at {[round(c, 2) for c in point]}: {item.get('round')} d={item.get('diameter')}"
                            f" != {want['diameter']:.3f}")
                continue
            if not parallel(item["axis"], want["axis"]) or dist_to_line(item["center"], want["origin"], want["axis"]) > TOL:
                errs.append(f"{kind} axis {item['axis']} through {item['center']} off the expected axis")
        volumes.append((label, b["volume_mm3"]))
        print(f"  {'FAIL' if errs else 'ok  '} {label}: V={b['volume_mm3']:.3f} mm3, bbox {[round(c, 3) for c in lo]}..{[round(c, 3) for c in hi]}")
        for e in errs:
            print(f"       {e}")
        failures += errs

    if abs(volumes[0][1] - volumes[-1][1]) > 1e-6 * volumes[0][1]:
        failures.append("the walk did not return to the default volume")
    rolled = results[-1]["bodies"][0]["volume_mm3"]
    src = SOURCE[name]["volume"]
    dev = (rolled - src) / src
    print(f"  rolled back to {SOURCE[name]['roll_to']}: V={rolled:.3f} mm3, source {src:.3f} mm3 ({dev:+.5%})")
    if abs(dev) > 1e-4:
        failures.append(f"volume before the FDM chamfer deviates {dev:+.5%} from the source")
    if name != "clamp":
        pd = [v for l, v in volumes if l.startswith("InsertPilotDiameter")]
        # through pilots: the volume change scales with d^2 over the same pilot lengths
        k_lo = (pd[0] - volumes[0][1]) / (3.8 ** 2 - 3.6 ** 2)
        k_hi = (volumes[0][1] - pd[1]) / (4.2 ** 2 - 3.8 ** 2)
        length = k_lo / (math.pi / 4)
        print(f"  insert pilots: total through length {length:.2f} mm (6 pilots), d^2 consistency {k_hi / k_lo - 1:+.3%}")
        if abs(k_hi / k_lo - 1) > 0.01:
            failures.append("pilot volume does not scale with the pilot diameter squared")
    return failures


def main():
    names = sys.argv[1:] or list(PARTS)
    failed = False
    for name in names:
        print(f"== {name}: {PARTS[name][0]}")
        failures = check_part(name)
        print(f"  {'FAILED: ' + str(len(failures)) + ' problems' if failures else 'all checks passed'}")
        failed |= bool(failures)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
