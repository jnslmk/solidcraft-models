"""Read-only checks for levoit_adapter.sc: parameter walk, independent volumes, interfaces, STL rings.

Usage (from the repository root):
    python3 models/solder_fume_levoit_adapter/check.py            # walk + check existing STLs
    python3 models/solder_fume_levoit_adapter/check.py --export   # also (re)write the two STLs first

This never edits the design. --export writes only exports/solder_fume_levoit_adapter/*.stl.
"""

import argparse
import json
import math
import struct
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DESIGN = HERE / "levoit_adapter.sc"
EXPORTS = ROOT / "exports" / "solder_fume_levoit_adapter"
sys.path.insert(0, str(HERE.parent / "led_profiles"))
from export_stl import validate_stl  # noqa: E402

# name: (low, high, default); every value in mm.
RANGES = {
    "inlet_id": (155, 170, 163),
    "end_width": (30, 40, 36),
    "land_reach": (11.5, 15.5, 13.5),
    "land_t": (1, 1.6, 1.2),
    "skin": (0.85, 1.2, 0.88),
    "plug_clearance": (0.8, 2, 1),
    "plug_depth": (4, 14, 8),
    "plug_wall": (1.6, 3, 2),
    "plug_lead_in": (0.5, 1.5, 1),
    "hose_lead_in": (0.8, 1.4, 1.2),
    "rim_chamfer": (0.4, 0.8, 0.6),
    "rod_clearance": (0.3, 1, 0.6),
    "nut_clearance": (0.2, 0.8, 0.4),
    "rod_lead_in": (1, 2, 1.5),
    "hub_r": (12, 15, 13),
    "hub_roof": (5, 8, 6),
    "rib_t": (1.8, 3, 1.9),
    "cap_plate": (1.8, 3, 2),
    "recess_h": (23, 28, 24),
    "boss_wall": (7.5, 10, 8),
    "boss_roof": (5, 8, 6),
    "cap_rib_t": (2, 3, 2.4),
    "cap_rib_h": (16, 20, 19),
    "bed_edge_break": (0.3, 0.5, 0.4),
}
BED = 256.0  # Elegoo Centauri Carbon build plate, mm
REBIND = "was found by geometry, not exact history; check it"
WING_NUT = (39.0, 20.0)  # DIN 315 M8: wing span, height
WASHER_T = 1.6  # ISO 7089 M8


def frustum(r1, r2, h):
    return math.pi * h * (r1 * r1 + r1 * r2 + r2 * r2) / 3


def ring_outer(r, c):
    """Volume removed by a 45 deg chamfer c on an outer circular edge of radius r."""
    return 2 * math.pi * (r - c / 3) * c * c / 2


def ring_inner(r, c):
    return 2 * math.pi * (r + c / 3) * c * c / 2


def simpson(f, a, b, n=64):
    h = (b - a) / n
    return h / 3 * (f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n)))


def integrate(f, cuts):
    """Integrate a function that is smooth between the given breakpoints. Each piece is sampled just
    inside its ends, so a step at a breakpoint (a hole or slot starting there) counts on its own side."""
    pts, eps = sorted(set(cuts)), 1e-9
    return sum(simpson(f, lo + eps, hi - eps) for lo, hi in zip(pts, pts[1:]) if hi - lo > 2 * eps)


def slab(rho, w):
    """Area of the half-slab |x| <= w, y >= 0 inside the circle rho (rho >= w)."""
    return w * math.sqrt(rho * rho - w * w) + rho * rho * math.asin(w / rho)


def rect_disk(x0, x1, y0, y1, r):
    """Area of the rectangle [x0,x1] x [y0,y1] inside the circle r about the origin."""
    lo, hi = max(x0, -r), min(x1, r)
    if hi <= lo:
        return 0.0

    def f(x):
        s = math.sqrt(max(r * r - x * x, 0.0))
        return max(0.0, min(y1, s) - max(y0, -s))

    cuts = [lo, hi]
    for y in (y0, y1):
        if abs(y) < r:
            cuts += [c for c in (-math.sqrt(r * r - y * y), math.sqrt(r * r - y * y)) if lo < c < hi]
    return integrate(f, cuts)


def hub_and_ribs(v):
    """Volume the three ribs and the hub add inside the diffuser, after the rod hole, lead-in and nut slot.

    At height z each rib is a half-slab of half-width w from max(z_a - z, 0) out to the diffuser wall
    R_i(z); the part buried in the wall adds nothing. Inside rho_c = 2w/sqrt(3) the three slabs cover
    the whole disk and outside it they are disjoint, so each slice area is exact; only the z integral
    is numeric.
    """
    sh, br, pir = v["spigot_h"], v["bore_r"], v["plug_ir"]
    k = (pir - br) / (v["z_cone"] - sh)
    za, zc, zs, zh, hr = v["z_a"], v["z_hub_cyl"], v["z_slot"], v["z_hub"], v["hub_r"]
    w = v["rib_t"] / 2
    rc = 2 * w / math.sqrt(3)
    hole, li = v["hole_r"], v["rod_lead_in"]
    y_end = v["nut_af"] / math.sqrt(3) + v["nut_clearance"]

    def area(z):
        ri = min(pir, br + k * (z - sh))
        hub = hr if z >= zc else (z - za if z >= za + 1 else 0.0)
        inner = max(hub, max(za - z, 0.0))
        out = math.pi * hub * hub
        if inner < ri:
            if inner < rc:
                out += math.pi * (rc * rc - inner * inner)
                inner = rc
            out += 3 * (slab(ri, w) - slab(inner, w))
        if z >= zc:
            r = hole + max(0.0, z - (zh - li))
            out -= math.pi * r * r
        sw, yf, fw = v["slot_w"] / 2, v["slot_flat"], v["slot_w"] / 2 + 2.5
        if z >= zs:  # the flat on the slot side of the hub, from the slot floor up
            out -= rect_disk(-fw, fw, -(hr + 1), -yf, hr)
        if zs <= z <= zs + v["slot_h"]:  # the slot, less what the flat already took and the rod hole
            out -= (rect_disk(-sw, sw, -(hr + 1), y_end, hr) - rect_disk(-sw, sw, -(hr + 1), -yf, hr)
                    - math.pi * hole * hole)
        return out

    lo = max(sh, (za - br + k * sh) / (1 + k))  # rib underside meets the diffuser wall
    cuts = [lo, v["z_cone"], za - rc, za, za + 1, za + rc, zc, zs, zs + v["slot_h"], zh - li, zh]
    return integrate(area, [c for c in cuts if lo <= c <= zh])


def cap_extras(v):
    """Ribs, boss, wing-nut recess and rod hole of the end cap."""
    cp, t, h, pir = v["cap_plate"], v["cap_rib_t"], v["cap_rib_h"], v["plug_ir"]
    r0, rtr, rh, bw, roof = v["cap_rib_r0"], v["recess_top_r"], v["recess_h"], v["boss_wall"], v["boss_roof"]
    w = t / 2
    # One radial rib box, minus what the plug ring and the boss already hold.
    rib = (pir + 0.2 - r0) * t * h
    rib -= ((pir + 0.2) * t - slab(pir, w)) * min(h, v["plug_depth"])

    def in_boss(z):
        out = rtr + rh + bw - z
        return integrate(lambda y: max(0.0, math.sqrt(out * out - y * y) - r0), [-w, w]) if out > r0 else 0.0

    rib -= integrate(in_boss, [cp, min(cp + h, rtr + rh + bw - r0), cp + h])
    boss = frustum(rtr + rh + bw - cp, rtr + bw - roof, rh + roof - cp)
    recess = frustum(rtr + rh, rtr, rh)
    return 6 * rib + boss - recess - math.pi * v["hole_r"] ** 2 * roof - ring_inner(v["hole_r"], v["rod_lead_in"])


def expected(v):
    ho, sh = v["hose_od"] / 2, v["spigot_h"]
    br, po, pir = v["bore_r"], v["plug_od"] / 2, v["plug_ir"]
    h = v["z_cone"] - sh
    t, skin = v["land_t"], v["skin"]
    seat = v["inlet_id"] / 2 + v["land_reach"]
    rise = (seat - pir - skin) / (1 - (pir - br) / h)
    neck = seat - rise
    adapter = (math.pi * (ho**2 - br**2) * sh
               + frustum(br + skin, neck, h - rise) + frustum(neck, seat, rise)
               - frustum(br, pir, h) + math.pi * (po**2 - pir**2) * v["plug_depth"]
               + math.pi * (seat**2 - pir**2) * t
               - ring_outer(ho, v["hose_lead_in"]) - ring_inner(br, 0.5)
               - ring_outer(po, v["plug_lead_in"]) + hub_and_ribs(v))
    r_out = seat + v["rim_chamfer"]
    cap = (math.pi * r_out**2 * v["cap_plate"] + math.pi * (po * po - pir * pir) * v["plug_depth"]
           - ring_outer(po, v["plug_lead_in"])
           - ring_outer(r_out, v["rim_chamfer"]) - ring_outer(r_out, v["bed_edge_break"])
           + cap_extras(v))
    return adapter, cap


def interfaces(v, label):
    """Fit and printability rules the geometry must keep at every walked state."""
    sh, br, pir, zp = v["spigot_h"], v["bore_r"], v["plug_ir"], v["z_plug"]
    k = (pir - br) / (v["z_cone"] - sh)
    # Both lands overlap the same gasket band; the plug centres in the inlet; the flange fits the bed.
    assert abs(v["r_out"] - v["rim_chamfer"] - v["seat"]) < 1e-6, label
    assert v["r_out"] < v["filter_od"] / 2, label
    assert v["cap_plate"] > v["rim_chamfer"] + v["bed_edge_break"], label
    assert abs(v["plug_od"] - (v["inlet_id"] - v["plug_clearance"])) < 1e-9, label
    assert 2 * v["r_out"] < BED - 2, label
    # Ribs: their 45 deg underside meets the diffuser above the spigot, and their buried edge stays inside
    # the wall (the plug wall at the top, the thin wall near the spigot at the bottom).
    # Below the spigot top the rib box stops flat, so a rib whose underside reaches the wall lower ends in a
    # ledge. Require the ribs to start on the diffuser.
    z_entry = (v["z_a"] - br - v["rib_embed"] + k * sh) / (1 + k)
    assert z_entry >= sh, (label, z_entry)
    assert v["rib_embed"] < min(v["skin"], v["plug_wall"] - max(0, v["plug_lead_in"] - 1)), label
    assert 0 < k < 1 and 0 < v["rise"] < v["z_cone"] - sh, label
    assert abs(v["neck"] - br - k * (v["z_cone"] - sh - v["rise"]) - v["skin"]) < 1e-6
    assert abs(v["seat"] - v["neck"] - v["rise"]) < 1e-6
    # Photo estimate: foam starts 3 mm beyond the inlet and extends at least 14 mm.
    reach = v["seat"] - v["inlet_id"] / 2
    assert abs(reach - v["land_reach"]) < 1e-6 and 8.5 <= reach - 3 <= 14, label
    assert abs(v["z_land"] - v["z_cone"] - v["land_t"]) < 1e-6, label
    assert abs(zp - v["z_cone"] - v["land_t"] - v["plug_depth"]) < 1e-6
    # Hub: the slot leaves an end wall; the flat on its mouth side clears the nut's corners and both
    # neighbouring ribs, so the slot roof is a bridge between full side walls.
    assert v["hub_r"] - (v["nut_af"] / math.sqrt(3) + v["nut_clearance"]) >= 4, label
    assert v["slot_flat"] > v["nut_af"] / math.sqrt(3) + 0.3, label
    fw, w = v["slot_w"] / 2 + 2.5, v["rib_t"] / 2
    a_rib = (v["slot_flat"] - w * math.cos(math.radians(30))) / math.sin(math.radians(30))  # 210/330 deg rib
    assert a_rib * math.cos(math.radians(30)) - w * math.sin(math.radians(30)) > fw, label
    assert v["z_hub_cyl"] - v["z_a"] == v["hub_r"], label
    # Cap: the washer seats on the recess ceiling; the DIN 315 wing nut fits under it, clear of the bed;
    # the recess cut trims the buried rib roots; the boss top keeps a ring round the lead-in.
    assert v["recess_top_r"] >= v["washer_d"] / 2 + 0.5, label
    span, height = WING_NUT
    tips_z = v["recess_h"] - WASHER_T - height
    assert tips_z > 1 and v["recess_top_r"] + v["recess_h"] - tips_z > span / 2 + 5, (label, tips_z)
    rib_top = v["cap_plate"] + v["cap_rib_h"]
    boss_r = v["recess_top_r"] + v["recess_h"] + v["boss_wall"] - rib_top
    assert rib_top < v["recess_h"] and math.hypot(v["cap_rib_r0"], v["cap_rib_t"] / 2) < boss_r, label
    assert abs(boss_r - v["cap_rib_r0"] - 1) < 1e-6, label
    assert v["plug_od"] / 2 - v["plug_lead_in"] > v["plug_ir"] + 0.2 + 0.2, label  # lead-in clears the rib ends
    assert v["recess_top_r"] + v["boss_wall"] - v["boss_roof"] > v["hole_r"] + v["rod_lead_in"] + 2, label


def check_state(design, label, allow_rebinding):
    """Walked states may re-find chamfer edges by geometry; the volume check then proves the result."""
    for p in design["params"]:
        assert not p["error"], (label, p)
    for f in design["timeline"]:
        assert not f["error"], (label, f)
        if f["warning"]:
            assert allow_rebinding and all(REBIND in part for part in f["warning"].split("; edge ")), (label, f)
    bodies = {b["name"]: b for b in design["bodies"]}
    assert set(bodies) == {"Adapter", "End cap"}, (label, list(bodies))
    v = {p["name"]: p["value"] for p in design["params"]}
    exp_a, exp_c = expected(v)
    adapter, cap = bodies["Adapter"], bodies["End cap"]
    for body, exp in ((adapter, exp_a), (cap, exp_c)):
        assert body["closed"] and body["kernel"]["shells"] == 1, (label, body["name"])
        err = (body["volume_mm3"] - exp) / exp
        assert abs(err) < 2e-4, (label, body["name"], body["volume_mm3"], exp, err)
    r_out = v["r_out"]
    assert all(abs(a - b) < 0.01 for a, b in zip(adapter["bbox"]["min"], (-v["seat"], -v["seat"], 0)))
    assert all(abs(a - b) < 0.01 for a, b in zip(adapter["bbox"]["max"], (v["seat"], v["seat"], v["z_plug"])))
    cap_top = max(v["cap_plate"] + v["plug_depth"], v["cap_plate"] + v["cap_rib_h"], v["recess_h"] + v["boss_roof"])
    assert all(abs(a - b) < 0.01 for a, b in zip(cap["bbox"]["min"], (v["cap_x"] - r_out, -r_out, 0)))
    assert all(abs(a - b) < 0.01 for a, b in zip(cap["bbox"]["max"], (v["cap_x"] + r_out, r_out, cap_top)))
    interfaces(v, label)
    return adapter, cap, v


def walk():
    inspect = {"command": "document.inspect", "params": {"measure": True, "sketches": False}}
    commands, labels = [inspect], ["default"]
    for name, values in RANGES.items():
        for value in values:
            commands += [
                {"command": "parameters.change", "params": {"name": name, "expression": f"{value} mm"}},
                inspect,
            ]
            labels.append(f"{name}={value}")
    scratch = ROOT / ".codex-tmp"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="levoit-check-", dir=scratch) as directory:
        script = Path(directory) / "walk.json"
        script.write_text(json.dumps({"commands": commands}))
        result = subprocess.run(
            ["solidcraft-cli", "run", str(script), "--in", str(DESIGN), "--results"],
            capture_output=True, text=True, check=True,
        )
    states = json.loads(result.stdout)[0::2]  # every document.inspect
    assert len(states) == len(labels)
    results = [check_state(s, label, 0 < i < len(labels) - 1)
               for i, (s, label) in enumerate(zip(states, labels))]
    (a0, c0, _), (a1, c1, _) = results[0][:3], results[-1][:3]
    assert abs(a0["volume_mm3"] - a1["volume_mm3"]) < 0.01 and abs(c0["volume_mm3"] - c1["volume_mm3"]) < 0.01
    print(f"PASS: reload + {len(labels) - 1} endpoint/default states for {len(RANGES)} parameters;"
          " no errors (walked states may re-find chamfer edges by geometry), volumes within 0.02%"
          " of the independent model, land overlaps foam, ribs inside the wall, nut slot walls,"
          " wing nut fits the recess, bed fit")
    return results[0]


def export():
    EXPORTS.mkdir(parents=True, exist_ok=True)
    commands = [
        {"command": "file.export", "params": {"path": str(EXPORTS / "levoit_adapter.stl"),
                                              "bodies": ["Adapter"], "quality": "fine"}},
        {"command": "file.export", "params": {"path": str(EXPORTS / "levoit_end_cap.stl"),
                                              "bodies": ["End cap"], "quality": "fine"}},
    ]
    with TemporaryDirectory(prefix="levoit-export-", dir=ROOT / ".codex-tmp") as directory:
        script = Path(directory) / "export.json"
        script.write_text(json.dumps({"commands": commands}))
        subprocess.run(["solidcraft-cli", "run", str(script), "--in", str(DESIGN), "--quiet"], check=True)


def stl_vertices(path):
    data = path.read_bytes()
    out = set()
    for i in range(struct.unpack_from("<I", data, 80)[0]):
        values = struct.unpack_from("<12f", data, 84 + 50 * i)[3:]
        out.update(tuple(values[j:j + 3]) for j in (0, 3, 6))
    return out


def has_ring(vertices, z, radius, x0=0.0, tol=0.01, minimum=24):
    hits = sum(1 for x, y, zz in vertices if abs(zz - z) < 0.005 and abs(math.hypot(x - x0, y) - radius) < tol)
    return hits >= minimum


def check_stls(state):
    adapter, cap, v = state
    for name, body in (("levoit_adapter.stl", adapter), ("levoit_end_cap.stl", cap)):
        mesh = validate_stl(EXPORTS / name)
        err = (mesh["mesh_volume_mm3"] - body["volume_mm3"]) / body["volume_mm3"]
        assert abs(err) < 1e-3, (name, mesh["mesh_volume_mm3"], body["volume_mm3"])
    va = stl_vertices(EXPORTS / "levoit_adapter.stl")
    ho, br, po = v["hose_od"] / 2, v["bore_r"], v["plug_od"] / 2
    rings = [
        (0, ho - v["hose_lead_in"]),                         # 94.6 mm tip
        (v["hose_lead_in"], ho), (v["spigot_h"], ho),        # 97 mm straight land, 28.8 mm long
        (0, br + 0.5), (v["spigot_h"], br),                  # 91 mm bore
        (v["z_land"], po), (v["z_land"], v["seat"]), (v["z_cone"], v["seat"]),
        (v["spigot_h"], br + v["skin"]), (v["z_cone"] - v["rise"], v["neck"]),

        (v["z_plug"], po - v["plug_lead_in"]),               # plug tip
        (v["z_plug"], v["plug_ir"]),                         # diffuser exit at the plug tip
        (v["z_hub"], v["hole_r"] + v["rod_lead_in"]),        # rod lead-in on the hub top
        (v["z_hub_cyl"], v["hole_r"]),                       # blind rod hole floor (rod stop)
    ]
    for z, r in rings:
        assert has_ring(va, z, r), ("adapter ring", z, r)
    vc = stl_vertices(EXPORTS / "levoit_end_cap.stl")
    x0, top = v["cap_x"], v["cap_plate"] + v["plug_depth"]
    boss_top = v["recess_h"] + v["boss_roof"]
    # Both outer corners of each full-height rib should meet the plug at 60° intervals.
    tips = [(x - x0, y) for x, y, z in vc if abs(z - v["cap_plate"] - v["cap_rib_h"]) < 0.005]
    for i in range(6):
        angle = math.tau * i / 6
        c, s = math.cos(angle), math.sin(angle)
        for side in (-1, 1):
            t = side * v["cap_rib_t"] / 2
            r = v["plug_ir"] + 0.2
            point = (r * c - t * s, r * s + t * c)
            assert any(math.dist(point, tip) < 0.01 for tip in tips), (i, point)
    for z, r in ((0, v["r_out"] - v["bed_edge_break"]), (v["cap_plate"], v["seat"]),
                 (v["cap_plate"], po), (v["cap_plate"], v["plug_ir"]), (top, po - v["plug_lead_in"]),
                 (0, v["recess_top_r"] + v["recess_h"]),        # wing-nut recess mouth
                 (v["recess_h"], v["recess_top_r"]),            # washer seat
                 (boss_top, v["hole_r"] + v["rod_lead_in"])):   # rod lead-in on the boss
        assert has_ring(vc, z, r, x0), ("cap ring", z, r)
    print("PASS: two STLs closed, manifold, one shell, volume within 0.1% of native;"
          " 97/94.6/91 mm spigot, 28.8 mm land, 162 mm plug, rod hole and stop, wing-nut recess rings")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", action="store_true", help="rewrite the two STLs before checking")
    args = parser.parse_args()
    state = walk()
    if args.export:
        export()
    check_stls(state)


if __name__ == "__main__":
    main()
