"""Read-only native parameter walk and STL validation; run under README's CAD lock.

Checks the native design; does not generate it. Standard library only.
"""

import json
import math
import struct
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "led_profiles"))
from export_stl import validate_stl  # noqa: E402

RANGES = {
    "case_length": (78, 86, 78), "case_width": (56, 62, 56),
    "headroom": (2.4, 6.4, 2.4), "foot_height": (0.6, 1, 0.8), "lid_clearance": (0.25, 0.4, 0.3),
    "co2_width": (22, 22.6, 22),
    "perfboard_width": (26, 28, 26), "perfboard_length": (28.5, 29.5, 28.5),
    "perfboard_z": (12.5, 14, 13.4),
    "snap_engagement": (0.15, 0.25, 0.2), "pcb_clearance": (0.25, 0.4, 0.35),
    "pcb_top_gap": (0.15, 0.4, 0.25),
    "outer_corner_radius": (9, 10, 10), "print_edge_chamfer": (1, 1.5, 1.4),
}


def expected_volumes(p):
    """Independent box/triangle/cylinder integration of the native features.

    No CAD-reported volumes or feature success flags enter these expectations.
    """
    L, W, H = (p[n] for n in ("case_length", "case_width", "case_height"))
    w, clear, gap = p["wall"], p["pcb_clearance"], p["pcb_top_gap"]
    engagement = p["snap_engagement"]
    shield = p["perfboard_width"]
    controller_bottom = 6 + (shield - 25.6)/2
    r = p["outer_corner_radius"]
    corner = 4 - math.pi
    perimeter = 2*(L+W) - 2*corner*r

    def bevel(depth):
        return perimeter*depth**2/2 - math.pi*depth**3/3

    outside = L*W - corner*r*r
    inside = (L-2*w)*(W-2*w) - corner*(r-w)**2
    # The full-width shell begins at the top of the plinth. Its 45° slope
    # stops 0.2 mm outside the vertical plinth, whose first layer is relieved.
    inset, height = 1.8, p["foot_height"]
    sole = (L-2*inset)*(W-2*inset) - corner*(r-inset)**2
    base = outside*(H-height) - inside*(H-w) - bevel(inset-0.2)
    base += sole*height - (perimeter-2*math.pi*inset)*0.3**2/2 + math.pi*0.3**3/3
    # Grilles, rounded USB port and two blind trapezoidal seats at the rim.
    vent = 3.4*(H-14) - corner*1.6**2
    base -= w*(33*vent + 11.6*14 - corner*4**2)
    depth = engagement+0.3
    base -= 2*15.2*depth*(0.4+depth)
    # Straight shield groove and two blind-ended D1 grooves.
    slot = 1.6 + 2*clear
    base += 7.2*4.5*10.5 - slot*4.5*4.5
    base += 2*(7.2*7.8*(controller_bottom+4.5) - slot*(5+clear)*4.5)
    # Each MH saddle has an open notch for the pins. Remove only the part
    # of the 3.6 mm deep board pocket outside that notch.
    blank = (p["co2_width"]+w)*10.5 - 11.6*7
    pocket = (20+2*clear)*(7.75+clear) - 11.6*(4.25+clear)
    base += 2*(blank*5.6 - pocket*3.6)
    lid = outside*w - bevel(p["print_edge_chamfer"]) - bevel(0.5)
    bead = p["lid_clearance"] + engagement
    lid += 2*16*3*w + 2*14*(5*w + bead*(0.4+bead))
    lid += 5*4.5*(H-w-6-shield-gap)
    lid += 2*5*5*(H-w-controller_bottom-25.6-gap)
    return base, lid


DEFAULT_PARAMS = {name: values[2] for name, values in RANGES.items()} | {"wall": 2.4}
DEFAULT_PARAMS["case_height"] = 36.8


def check_state(design):
    assert all(not p["error"] for p in design["params"])
    issues = [(f["name"], f["error"], f["warning"]) for f in design["timeline"]
              if f["error"] or f["warning"]]
    assert not issues, ({p["name"]: p["value"] for p in design["params"]}, issues)
    assert len(design["sketches"]) == 4
    assert all(s["dof"] == 0 and s["status"] == "solved" for s in design["sketches"])
    bodies = {b["name"]: b for b in design["bodies"]}
    assert set(bodies) == {"Base", "Lid"}
    p = {p["name"]: p["value"] for p in design["params"]}
    # Outer slots end on the straight walls. No cuts into the corner arcs.
    assert p["case_width"]/2 - p["outer_corner_radius"] > 15 + 1.7
    assert p["case_length"]/2 - p["outer_corner_radius"] > 22.9 + 5.8
    assert p["wall"] - p["groove"] >= 1.7 - 0.002
    assert p["case_height"] - (p["stack_z"] + 7) > 5
    assert abs(p["case_height"] - (8.4 + p["perfboard_width"] + p["headroom"])) < 0.002
    assert abs(p["board_slot"] - (1.6 + 2*p["pcb_clearance"])) < 0.002
    assert abs(p["shield_front"] + 3.6 + 4.5 + p["perfboard_length"]/2) < 0.002
    assert abs(p["shield_x"] - (p["stack_x"] - p["perfboard_z"] - 0.8)) < 0.002
    for name, expected_volume in zip(("Base", "Lid"), expected_volumes(p)):
        b = bodies[name]
        assert b["kernel"]["shells"] == 1
        assert abs(b["volume_mm3"] - expected_volume) < expected_volume*0.00002, (name, p, b["volume_mm3"], expected_volume)
        dimensions = (p["case_length"], p["case_width"],
                      p["case_height"] if name == "Base" else lid_height(p))
        for axis, expected in enumerate(dimensions):
            assert abs(b["bbox"]["max"][axis] - b["bbox"]["min"][axis] - expected) < 0.002
        assert abs(b["bbox"]["min"][2]) < 0.002
    return bodies


def lid_height(p):
    # Extra headroom extends the stops past the 5 mm keys.
    projection = p["case_height"]-p["wall"]-6-(p["perfboard_width"]+25.6)/2-p["pcb_top_gap"]
    return p["wall"]+max(5, projection)


CASE_SKETCHES = [f"Rim {kind} {side} profile" for kind in ("key", "seat") for side in (-1, 1)]


def check_catches(p, sketches):
    """Measure the 45 degree entry/exit ramps and the land in assembly space."""
    by_name = {s["name"]: s for s in sketches}
    wall = p["case_width"]/2 - p["wall"]
    # No overlap between a reversed tab and the groove, even with end-guide play.
    assert 2*abs(p["key_x"]) > 7 + 7.6 + p["lid_clearance"]
    # The crest can move vertically by the 45° flank clearance before bearing.
    play = p["groove"] - p["snap_engagement"]
    assert abs(play - 0.3) < 0.002
    assert play + p["pcb_top_gap"] < 4.5
    for side in (-1, 1):
        for kind in ("key", "seat"):
            key = kind == "key"
            sketch = by_name[f"Rim {kind} {side} profile"]
            points = [q["world"] for q in sketch["points"] if q["id"] != "origin"]
            assert len(points) == (8 if key else 4)
            x = p["lid_x"]-15 if key else -15.6
            assert all(abs(q[0]-x) < 0.002 for q in points)
            actual = sorted((round(side*y-wall, 4), round(z-p["wall"] if key else p["case_height"]-z, 4))
                            for _, y, z in points)
            tip = p["snap_engagement"] + (0 if key else 0.3)
            root = -p["lid_clearance"] if key else -1
            expected = [(tip, 2.8), (tip, 3.2), (root, 2.8-tip+root), (root, 3.2+tip-root)]
            if key:
                expected.extend((y, z) for y in (root, root-p["wall"]) for z in (0, 5))
            for a, e in zip(actual, sorted(expected)):
                assert all(abs(i-j) < 0.002 for i, j in zip(a, e)), (kind, a, e)


def check_seats(name, triangles):
    """Probe the centered STLs at the board interfaces in the default assembly."""
    planes = [[t for t in triangles if t[i] == t[i+3] == t[i+6]] for i in range(3)]

    def face(point, axis=2, sign=-1):
        # Cast an axis-aligned ray from free space to the nearest planar face.
        i, j = (axis+1) % 3, (axis+2) % 3
        hits = []
        for t in planes[axis]:
            if (t[axis] - point[axis])*sign <= 0:
                continue
            x, y = point[i]-t[i], point[j]-t[j]
            a, b = t[i+3]-t[i], t[j+3]-t[j]
            c, d = t[i+6]-t[i], t[j+6]-t[j]
            det = a*d - b*c
            if det:
                u, v = (x*d-y*c)/det, (a*y-b*x)/det
                if min(u, v, 1-u-v) >= -1e-7:
                    hits.append(t[axis])
        assert hits, (name, point, axis)
        return min(hits) if sign > 0 else max(hits)

    def near(measured, expected):
        assert abs(measured-expected) < 0.002, (name, measured, expected)

    # X, Y, bottom Z, top Z of each bare board land.
    lands = [(11.8, -20.1, 8.4, 34.4), (25.2, -18.6, 8.6, 34.2),
             (25.2, 11.4, 8.6, 34.2), (-27, 4.5, 4.4, 6), (3.7, 20.5, 4.4, 6)]
    if name == "Lid":
        for x, y, _, top in lands[:3]:
            near(39.2 - face((x, -y, 45)) - top, 0.25)
        for side in (-1, 1):
            near(face((-8, side*24, 12)), 7.4)
            near(face((-8, side*28, 5.4), 1, -side), side*25.8)
            near(face((side*35, 0, 12)), 5.4)
            near(face((side*39, 0, 4), 0, -side), side*36.3)
        for x, y, *_ in lands[3:]:
            near(face((x, -y, 45)), 2.4)
    if name == "Base":
        for x, y, bottom, _ in lands:
            near(face((x, y, 45)), bottom)
        near(face((-18, -10, 45)), 2.4)
        # Bed contact and tangent height of the step below the 45° transition.
        bed = [t for t in planes[2] if abs(t[2]) < 0.002]
        for axis, extent in enumerate((36.9, 25.9)):
            near(max(abs(t[i]) for t in bed for i in range(axis, 9, 3)), extent)
        near(face((37.3, 0, -1), 2, 1), 0.8)
        for side in (-1, 1):
            # External planes of the integral foot and full-width skirt.
            near(face((side*41, 0, 0.5), 0, -side), side*37.2)
            near(face((0, side*30, 0.5), 1, -side), side*26.2)
            near(face((side*41, 0, 3), 0, -side), side*39)
            near(face((0, side*30, 3), 1, -side), side*28)
            for y in range(-15, 16, 5):
                near(face((side*37.8, y, 20)), 6)
                near(face((side*37.8, y, 20), 2, 1), 28.8)
            for x in range(-25, 11 if side < 0 else 26, 5):
                near(face((x, side*26.8, 20), 0, 1), x+1.7)
                near(face((x, side*26.8, 20), 0, -1), x-1.7)
            near(face((-8, 0, 33.8), 1, side), side*26.1)
            near(face((-8, 0, 36), 1, side), side*25.6)
            near(face((22.9, -26.8, 21.4), 0, side), 22.9+side*5.8)
            near(face((22.9, -26.8, 21.4), 2, side), 21.4+side*7)
            for x, y, bottom, _ in lands[:3]:
                near(face((x, y, bottom+2), 0, side), x+side*1.15)
            near(face((25.2, -3.6+15*side, 10), 1, side), -3.6+17.45*side)
            for x, end in [(-26.25, -28.25), (3.75, 4.95)]:
                y = 12.5+side*8
                near(face((x, y, 5), 1, side), 12.5+side*10.35)
                near(face((x, y, 5), 0, -1 if x < 0 else 1), end)
                near(face((x, y, 45)), 4.4)
                near(face((x, 12.5, 45)), 2.4)
                near(face((x, 12.5+side*11, 45)), 8)


def main():
    commands, inspections = [], []
    expected = {name: values[2] for name, values in RANGES.items()}
    def inspect():
        inspections.append((len(commands), expected.copy()))
        commands.append({"command": "document.inspect", "params": {"measure": True}})
        commands.extend({"command": "sketch.inspect", "params": {"sketch": n}} for n in CASE_SKETCHES)
    inspect()
    commands.append({"command": "edit.checkpoint"})
    for name, values in RANGES.items():
        for value in values:
            commands.append({"command": "parameters.change", "params": {"name": name, "expression": f"{value} mm"}})
            expected[name] = value
            inspect()
    scratch = ROOT / ".codex-tmp"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="room-sensor-check-", dir=scratch) as directory:
        script, output = Path(directory)/"walk.json", Path(directory)/"results.json"
        script.write_text(json.dumps({"commands": commands}))
        result = subprocess.run(["solidcraft-cli", "run", str(script), "--in", str(HERE/"room_ambient_sensor.sc"),
                                "--results", "--json-out", str(output)], capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
        results = json.loads(output.read_text())
    initial = {p["name"]: p["value"] for p in results[0]["params"]}
    assert all(abs(initial[name]-value) < 0.002 for name, value in DEFAULT_PARAMS.items())
    for index, state in inspections:
        design = results[index]
        values = {p["name"]: p["value"] for p in design["params"]}
        assert all(abs(values[k] - v) < 0.002 for k, v in state.items())
        check_state(design)
        check_catches(values,
                      results[index+1:index+1+len(CASE_SKETCHES)])
    original, restored = check_state(results[0]), check_state(results[inspections[-1][0]])
    for name in original:
        assert abs(original[name]["volume_mm3"] - restored[name]["volume_mm3"]) < 0.01
        path = ROOT/"exports/room_ambient_sensor"/f"{name.lower()}.stl"
        mesh = validate_stl(path)
        assert abs(mesh["mesh_volume_mm3"]-original[name]["volume_mm3"]) < original[name]["volume_mm3"]*0.0002
        data = path.read_bytes()
        points = [struct.unpack_from("<12f", data, 84+50*i)[3:] for i in range(mesh["triangles"])]
        check_seats(name, points)
        for axis in range(3):
            coords = [row[j] for row in points for j in range(axis, 9, 3)]
            extent = (DEFAULT_PARAMS["case_length"], DEFAULT_PARAMS["case_width"],
                        DEFAULT_PARAMS["case_height"] if name == "Base"
                        else lid_height(DEFAULT_PARAMS))[axis]
            assert abs(max(coords)-min(coords)-extent) < 0.002
            assert abs((max(coords)+min(coords))/2 if axis < 2 else min(coords)) < 0.002
    print(f"PASS: native reload; {len(RANGES)} endpoint walks restored; healthy timeline, constrained sketches, 2 solids")
    print("PASS: independent union volumes, board slots, lid gaps, rim detents and USB opening and centered manifold STL print poses")


if __name__ == "__main__":
    main()
