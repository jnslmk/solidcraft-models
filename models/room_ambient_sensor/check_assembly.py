"""Read-only native assembly walk; run under README's finite CAD-lock supervisor.

Standard library only. Edits exist only in the CLI's temporary session: no save,
export, generator, or full interference sweep. Photo-based hardware remains an
estimate; the separate conservative clearance proof is not a physical-fit claim.
"""

import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from check import CASE_SKETCHES, RANGES as CASE_RANGES, check_catches, expected_volumes, lid_height

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE / "room_ambient_sensor_assembly.sc"
TOL = 0.002
COMPONENTS = {
    "Enclosure base", "Enclosure lid", "Wemos D1 mini", "Connected perfboard",
    "DHT22 upright module", "SGP41 attached breakout", "MH-Z19B wired module",
    "Interconnection leads", "USB power cable",
}
RANGES = CASE_RANGES | {"dht_carrier_height": (37, 40, 40)}
IDENTITY = [[int(i == j) for j in range(4)] for i in range(4)]
LEADS = (
    # Shield row, pin height, longitudinal and transverse MH pin offsets, housing
    ("Red", -13.97, -3.81, -18.15, 1.27, 0),
    ("Brown", -13.97, -1.27, -18.15, -1.27, 0),
    ("Orange", -8.89, 1.27, 11.35, 0, 1),
    ("Yellow", -8.89, 3.81, 11.35, -2.54, 1),
)
WIRE_SKETCHES = [f"{color} {route}" for color, *_ in LEADS
                 for route in ("lateral lead route", "connector bend route")]


def near(actual, expected, label):
    assert abs(actual - expected) < TOL, (label, actual, expected)


def box(body, minimum, maximum):
    for side, expected in (("min", minimum), ("max", maximum)):
        for axis, value in enumerate(expected):
            near(body["bbox"][side][axis], value, (body["name"], side, axis))


def check_state(design, joints, tree, properties, expected):
    assert Path(design["path"]).resolve() == SOURCE.resolve()
    assert all(not p["error"] for p in design["params"])
    issues = [(f["name"], f["error"], f["warning"]) for f in design["timeline"]
              if f["error"] or f["warning"]]
    assert not issues, (expected, issues)
    assert len(design["sketches"]) == 12
    assert all(s["dof"] == 0 and s["status"] == "solved" for s in design["sketches"])
    params = {p["name"]: p["value"] for p in design["params"]}
    for name, value in expected.items():
        near(params[name], value, name)
    bodies = {b["name"]: b for b in design["bodies"]}
    assert len(bodies) == len(design["bodies"]) == 76
    assert all(not b.get("error") and b["kernel"]["shells"] == 1 for b in bodies.values())

    components = {c["name"]: c for c in tree["components"] if c["id"] != 0}
    assert len(tree["components"]) == 10 and set(components) == COMPONENTS
    assert tree["pending_moves"] == []
    root = next(c for c in tree["components"] if c["id"] == 0)
    assert root["bodies"] == []
    assert components["Enclosure base"]["bodies"] == ["Base"]
    assert components["Enclosure lid"]["bodies"] == ["Lid"]
    reference_names = [name for c in components.values()
                       if c["name"] not in {"Enclosure base", "Enclosure lid"}
                       for name in c["bodies"]]
    assert len(reference_names) == len(set(reference_names)) == 74
    assert set(reference_names) == set(bodies) - {"Base", "Lid"}
    occurrences = []
    for component in components.values():
        assert component["parent"] == 0
        assert len(component["occurrences"]) == 1
        occurrence = component["occurrences"][0]
        assert occurrence["parent"] == 0
        assert occurrence["grounded"] == (component["name"] == "Enclosure base")
        for actual_row, expected_row in zip(occurrence["transform"], IDENTITY):
            assert len(actual_row) == 4
            for actual, value in zip(actual_row, expected_row):
                near(actual, value, (component["name"], "placement"))
        assert len(occurrence["transform"]) == 4
        occurrences.append(occurrence["id"])
    assert len(set(occurrences)) == 9
    assert joints["errors"] == joints["conflicts"] == joints["floating"] == []
    assert len(joints["joints"]) == 8
    assert all(j["type"] == "rigid" and not j["suppressed"] for j in joints["joints"])
    assert {d["occurrence"] for d in joints["dof"]} == {0, *occurrences}
    assert all(d["dof"] == 0 for d in joints["dof"])
    assert components["Enclosure base"]["occurrences"][0]["id"] in joints["fixed"]
    assert all(j["a"] in occurrences and j["b"] in occurrences for j in joints["joints"])

    # Every occurrence transform above is identity, so authored bounds are world
    # bounds at every endpoint. Independently compare the full world-property
    # report at the initial/restored defaults, without integrating all curved
    # wire mass properties twice at every intermediate state.
    world = bodies
    if properties is not None:
        assert properties["coordinate_frame"] == "world"
        assert properties["body_count"] == 76 and properties["placement_count"] == 10
        assert properties["total"]["open_bodies_skipped"] == 0
        world = {b["name"]: b for b in properties["bodies"]}
        assert set(world) == set(bodies)
        for name, body in bodies.items():
            assert world[name]["closed"]
            box(world[name], body["bbox"]["min"], body["bbox"]["max"])
    for name, volume in zip(("Base", "Lid"), expected_volumes(params)):
        assert abs(world[name]["volume_mm3"] - volume) < volume * 0.00002
    L, W, H = (params[n] for n in ("case_length", "case_width", "case_height"))
    box(world["Base"], [-L/2, -W/2, 0], [L/2, W/2, H])
    box(world["Lid"], [-L/2, -W/2, H+2.4-lid_height(params)], [L/2, W/2, H+2.4])
    near(H, 8.4 + params["perfboard_width"] + params["headroom"], "rim height")

    x, z = params["stack_x"], params["stack_z"]
    width, length, elevation = (params[n] for n in
                                ("perfboard_width", "perfboard_length", "perfboard_z"))
    near(z, params["wall"] + 6 + width / 2, "support-derived stack height")
    box(world["Wemos blue PCB"],
        [x - 1.6, -3.6-params["wemos_length"] / 2, z - params["wemos_width"] / 2],
        [x, -3.6+params["wemos_length"] / 2, z + params["wemos_width"] / 2])
    box(world["Perfboard PCB"],
        [x - elevation - 1.6, -8.1 - length / 2, z - width / 2],
        [x - elevation, -8.1 + length / 2, z + width / 2])
    near(world["Perfboard PCB"]["bbox"]["min"][2], 8.4, "PCB support resting height")
    near(world["MH-Z19B green PCB"]["bbox"]["min"][2], 4.4, "MH PCB resting height")
    box(world["DHT upright carrier PCB"],
        [x - params["dht_start"] - params["dht_carrier_height"], -2.33, z - 9.27],
        [x - params["dht_start"], -0.73, z + 6.73])
    box(world["MH-Z19B green PCB"], [-27.9, 2.5, 4.4], [4.6, 22.5, 6])
    box(world["MH-Z19B gold chamber"], [-24.915, 2.75, 6], [1.615, 22.25, 13.4])
    box(world["MH-Z19B white terminal"], [4.6, 7.5, 6], [11.4, 17.5, 10])
    box(world["USB micro receptacle"], [21.4, -23.7, z-4], [24.4, -17.7, z+4])
    box(world["USB plug overmould"], [19.4, -41.1, z-5], [26.4, -27.1, z+5])
    # MH first. Each rigid stack part clears the seated MH throughout a
    # vertical insertion if their XY boxes miss or the stack part is above.
    stack = [n for c in ("Wemos D1 mini", "Connected perfboard",
                         "DHT22 upright module", "SGP41 attached breakout")
             for n in components[c]["bodies"]]
    mh = components["MH-Z19B wired module"]["bodies"].copy()
    for i in range(2):
        stack.append(f"Perfboard female jumper pair {i}")
        mh.append(f"MH female jumper pair {i}")
    for name in stack:
        a = world[name]["bbox"]
        for target in mh:
            b = world[target]["bbox"]
            assert (a["min"][2] >= b["max"][2] or
                    any(a["min"][i] >= b["max"][i] or a["max"][i] <= b["min"][i]
                        for i in (0, 1))), (name, target)
    # Leave space for both boards to move in their pockets.
    assert 7.5 - world["Perfboard PCB"]["bbox"]["max"][1] > 2*params["pcb_clearance"]
    assert world["SGP41 blue breakout PCB"]["bbox"]["min"][0] > 3.1+0.6
    for i in range(2):
        socket = world[f"Perfboard female jumper pair {i}"]["bbox"]
        assert socket["max"][1] < world["SGP41 blue breakout PCB"]["bbox"]["min"][1]
    near(world["MH side diffusion window"]["bbox"]["min"][1], 2.75, "side window")
    assert world["Perfboard PCB"]["bbox"]["min"][0] - world["SGP41 sensor package"]["bbox"]["max"][0] >= 3
    assert world["PCB antenna trace"]["bbox"]["min"][0] - world["MH-Z19B gold chamber"]["bbox"]["max"][0] > 21
    cable_names = set(components["USB power cable"]["bodies"])
    for name in reference_names:
        bounds = world[name]["bbox"]
        assert H - bounds["max"][2] >= 2.4 - TOL, name
        if name not in cable_names:
            assert bounds["min"][2] > params["wall"], name
            for axis, span in enumerate((L, W)):
                assert bounds["min"][axis] > -span/2 + params["wall"], name
                assert bounds["max"][axis] < span/2 - params["wall"], name
    # Sweep the plug along Y, with up to 0.4 mm lateral play and
    # 0.7 mm vertical lift (maximum pad gap plus latch play).
    for name in ("USB plug overmould", "USB power lead"):
        bounds = world[name]["bbox"]
        for corner in bounds.values():
            for height in bounds.values():
                dx = max(0, abs(corner[0]-22.9)+0.4-1.8)
                dz = max(0, abs(height[2]-z)+0.7-3)
                assert dx**2 + dz**2 < 4**2
    assert world["USB power lead"]["bbox"]["min"][1] < -W/2
    near(world["USB plug overmould"]["bbox"]["max"][1], -27.1, "plug shoulder")
    return world, [(j["id"], j["name"], j["a"], j["b"], j["type"])
                   for j in joints["joints"]]


def check_wires(p, sketches, world):
    """Keep actual spline endpoints attached to both their housings and bends."""
    by_name = {s["name"]: s for s in sketches}
    for color, source_y, offset, pin_x, pin_y, pair in LEADS:
        route = by_name[f"{color} lateral lead route"]
        curve = route["curves"][0]
        points = {q["id"]: q["world"] for q in route["points"]}
        path = [points[point] for point in curve["points"]]
        assert curve["control"] and curve["degree"] == 3
        bend = by_name[f"{color} connector bend route"]
        turn = bend["curves"][0]
        coords = {q["id"]: q["world"] for q in bend["points"]}
        if color == "Brown":
            # Shorter horizontal reach leaves room for the turn at the left wall.
            assert turn["type"] == "spline" and turn["control"]
            a, b, c, tip = [coords[q] for q in turn["points"]]
            near(b[2], a[2], "horizontal tangent")
            near(c[0], tip[0], "vertical tangent")
        else:
            assert turn["type"] == "arc" and turn["radius"] >= 3.09 - TOL
            a, tip = coords[turn["start"]], coords[turn["end"]]
        for actual, expected, label in (
                (path[0], [p["jumper_exit_x"], -3.6+source_y, p["stack_z"]+offset], "source"),
                (path[-1], a, "spline/bend continuity"),
                (tip, [-8.25+pin_x, 12.5+pin_y, 14.5], "MH terminal")):
            for axis in range(3):
                near(actual[axis], expected[axis], (color, label, axis))
        near(path[-2][1], tip[1], "tangent to drop")
        near(path[1][1], path[0][1], "tangent to shield")
        # A control spline is contained in the convex hull of its control points.
        for point in path:
            r = p["outer_corner_radius"]
            dx = max(0, abs(point[0]) - (p["case_length"]/2-r))
            dy = max(0, abs(point[1]) - (p["case_width"]/2-r))
            assert dx**2 + dy**2 < (r-p["wall"]-0.6)**2, (color, point)
        insulation = world[f"{color} jumper insulation"]["bbox"]
        assert insulation["max"][2] < p["case_height"]-5
        near(insulation["min"][0], -p["case_length"]/2+3.4, "left wire lane")
        assert insulation["min"][0] < world["DHT upright carrier PCB"]["bbox"]["min"][0]-3
        source = world[f"Perfboard female jumper pair {pair}"]["bbox"]
        near(path[0][0], source["min"][0], (color, "housing exit face"))
        target = world[f"MH female jumper pair {pair}"]["bbox"]
        near(tip[2], target["max"][2], (color, "MH housing top"))
        for point, housing in ((path[0], source), (tip, target)):
            for axis in range(3):
                assert housing["min"][axis]-TOL <= point[axis] <= housing["max"][axis]+TOL


def check_desk_load(design):
    """Illustrative front-edge tipping check. Assumed forces, no slip or warping."""
    bodies = {b["name"]: b for b in design["bodies"]}
    p = {q["name"]: q["value"] for q in design["params"]}
    # A light shell with a deliberately forward mass bias. All mounted
    # electronics are inside the front edge, so omit their restoring moment.
    front = -p["case_width"]/2 + p["foot_inset"] + 0.3
    for name in ("Base", "Lid"):
        assert bodies[name]["center_of_mass"][1] > -2
    for name, b in bodies.items():
        if name not in ("Base", "Lid") and not name.startswith("USB p"):
            assert b["bbox"]["min"][1] > front
    lead = bodies["USB power lead"]
    x, _, z = lead["center_of_mass"]
    assert abs(x) < p["case_length"]/2 - p["outer_corner_radius"]
    restoring = 0.035 * 9.81 * (-2 - front)
    tipping = 0.1 * (front - lead["bbox"]["min"][1]) + 0.1 * z
    assert restoring > tipping, (restoring, tipping)


def main():
    commands = []
    inspections = []
    expected = {name: values[2] for name, values in RANGES.items()}
    expectations = []

    def inspect(full=False):
        inspections.append((len(commands), full))
        commands.extend([
            {"command": "document.inspect", "params": {"measure": True}},
            {"command": "joint.list", "params": {}},
            {"command": "component.list", "params": {}},
        ])
        expectations.append(expected.copy())
        commands.extend({"command": "sketch.inspect", "params": {"sketch": name}}
                        for name in CASE_SKETCHES + WIRE_SKETCHES)
        if full:
            commands.append({"command": "component.properties", "params": {"component": "root"}})

    inspect(full=True)
    commands.append({"command": "edit.checkpoint"})
    for name, values in RANGES.items():
        for value in values:
            commands.append({"command": "parameters.change", "params": {
                "name": name, "expression": f"{value} mm"}})
            expected[name] = value
            inspect(full=name == next(reversed(RANGES)) and value == values[-1])
    scratch = ROOT / ".codex-tmp"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="room-sensor-assembly-check-", dir=scratch) as directory:
        script = Path(directory) / "walk.json"
        output = Path(directory) / "results.json"
        script.write_text(json.dumps({"commands": commands}))
        result = subprocess.run([
            "solidcraft-cli", "run", str(script), "--in", str(SOURCE),
            "--results", "--json-out", str(output),
        ], capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
        results = json.loads(output.read_text())
    assert len(results) == len(commands)
    original = None
    for (index, full), expectation in zip(inspections, expectations):
        sketch_end = index + 3 + len(CASE_SKETCHES) + len(WIRE_SKETCHES)
        properties = results[sketch_end] if full else None
        design, joints, tree = results[index:index+3]
        world, topology = check_state(design, joints, tree, properties, expectation)
        check_desk_load(design)
        params = {p["name"]: p["value"] for p in results[index]["params"]}
        check_catches(params, results[index+3:index+3+len(CASE_SKETCHES)])
        check_wires(params, results[index+3+len(CASE_SKETCHES):sketch_end], world)
        if original is None:
            original, original_topology = world, topology
        assert topology == original_topology
    assert original is not None
    for name, body in original.items():
        box(world[name], body["bbox"]["min"], body["bbox"]["max"])
        assert abs(world[name]["volume_mm3"] - body["volume_mm3"]) < 0.01, name
    print("PASS: native assembly reload; 2 printable + 74 reference bodies; 9 components; grounded base and 8 stable rigid joints")
    print(f"PASS: {len(RANGES)} parameter endpoint walks restored; rim detents and rounded USB access, independent volumes, PCB headroom and connected left-routed wires")


if __name__ == "__main__":
    main()
