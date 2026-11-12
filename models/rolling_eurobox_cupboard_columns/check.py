"""Read-only saved-native checks; run under the finite CAD lock in README."""

import json
import math
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
TOL = 0.00001
TOOL_HEIGHTS = (175,) * 3 + (120,) * 5
CRATE_HEIGHTS = (120,) * 4 + (75,) * 7


def close(actual, expected, tolerance=TOL):
    assert math.isclose(actual, expected, abs_tol=tolerance, rel_tol=0), (actual, expected)


def clean(design):
    assert all(not f.get("error") and not f.get("warning") for f in design["timeline"])
    assert all(not p.get("error") for p in design["params"])
    assert not design["sketches"]
    names = [body["name"] for body in design["bodies"]]
    assert len(names) == len(set(names)), "duplicate body names"
    assert all(body["closed"] and body["volume_mm3"] > 0 for body in design["bodies"])


def bounds(body, low, high):
    for key, expected in (("min", low), ("max", high)):
        for actual, target in zip(body["bbox"][key], expected):
            close(actual, target)


def box(body, low, high):
    bounds(body, low, high)
    close(body["volume_mm3"], math.prod(b - a for a, b in zip(low, high)), 0.01)
    assert body["kernel"]["shells"] == 1


def overlap(a, b, axis):
    return min(a["bbox"]["max"][axis], b["bbox"]["max"][axis]) - max(
        a["bbox"]["min"][axis], b["bbox"]["min"][axis]
    )


def separate(a, b):
    # ponytail: bbox separation proves no clash; intersecting hollow parts need CAD checks.
    assert any(overlap(a, b, axis) <= TOL for axis in range(3)), (a["name"], b["name"])


def check_toolbox(design, prefix, height, origin=(0, 0, 0), rotated=False):
    clean(design)
    assert height in (120, 175)
    p = {item["name"]: item["value"] for item in design["params"]}
    b = {item["name"]: item for item in design["bodies"]}
    suffixes = {"Case", "Lid", "Handle", "Latch_1", "Latch_2", "Hinge_1", "Hinge_2"}
    assert {name for name in b if name.startswith(prefix)} == {prefix + s for s in suffixes}
    if prefix == "tb_":
        assert len(b) == 7
    for name, value in (
        ("height", height), ("length", 400), ("depth", 300),
        ("inlet_l", 394), ("inlet_d", 248), ("lid_h", 20), ("floor_z", 23),
        ("foot_h", 15), ("recess", 10),
    ):
        close(p[prefix + name], value)
    if prefix == "tb_":
        for name, value in (("l", 30), ("w", 23), ("end", 20), ("front", 37), ("rear", 8)):
            close(p["tb_foot_" + name], value)
    close(p[prefix + "height"] - p[prefix + "lid_h"] - p[prefix + "floor_z"], height - 43)
    # Independent signed volumes/centroids: shell, cavity, photo-derived foot rows,
    # front grip cut/bridge, latch pockets and case portions of the hinge pockets.
    # The 1 mm foot join overlap is already inside the shell, not extra foot volume.
    case_pieces = (
        (400 * 300 * (height - 35), (0, 0, (height - 5) / 2)),
        (-394 * 248 * (height - 43), (0, 0, (height + 3) / 2)),
        (2 * 30 * 23 * 15, (0, -101.5, 7.5)),
        (2 * 30 * 23 * 15, (0, 130.5, 7.5)),
        (-260 * 20 * 32, (0, -140, 34)),
        (260 * 8 * 10, (0, -146, 45)),
        (-2 * 40 * 6 * 26, (0, -147, height - 33)),
        (-2 * 42 * 7 * 10, (0, 146.5, height - 25)),
    )
    case_volume = sum(volume for volume, _ in case_pieces)
    case_center = tuple(
        sum(volume * center[axis] for volume, center in case_pieces) / case_volume
        for axis in range(3)
    )
    if rotated:
        case_center = (-case_center[1], case_center[0], case_center[2])
    # Actual measured COM catches front/rear symmetry or a mirrored foot layout;
    # matching named parameter values alone would not prove that geometry changed.
    for actual, target, offset in zip(b[prefix + "Case"]["center_of_mass"], case_center, origin):
        close(actual, target + offset)
    # Query real joined-body faces: whole-case bounds cannot locate individual pads.
    foot_centers = [(x, y, 0) for x in (-165, 165) for y in (-101.5, 130.5)]
    if rotated:
        foot_centers = [(-y, x, z) for x, y, z in foot_centers]
    foot_centers = sorted(tuple(c + o for c, o in zip(center, origin)) for center in foot_centers)
    bottom_faces = [
        face for face in design["case_faces"][prefix + "Case"]
        if face.get("plane_normal") is not None
        and math.isclose(face["plane_normal"][2], -1, abs_tol=TOL, rel_tol=0)
        and math.isclose(face["centroid"][2], origin[2], abs_tol=TOL, rel_tol=0)
    ]
    assert len(bottom_faces) == 4, (prefix, bottom_faces)
    # Round only the sort key so tiny CAD noise cannot swap equal-X foot rows.
    bottom_faces.sort(key=lambda face: tuple(round(v, 3) for v in face["centroid"]))
    for face, center in zip(bottom_faces, foot_centers, strict=True):
        assert face["exact"]
        close(face["area"], 30 * 23, 0.01)
        for actual, target in zip(face["plane_normal"], (0, 0, -1), strict=True):
            close(actual, target)
        for actual, target in zip(face["centroid"], center, strict=True):
            close(actual, target)
    underside_faces = [
        face for face in design["case_faces"][prefix + "Case"]
        if face.get("plane_normal") is not None
        and math.isclose(face["plane_normal"][2], -1, abs_tol=TOL, rel_tol=0)
        and math.isclose(face["centroid"][2], origin[2] + 15, abs_tol=TOL, rel_tol=0)
    ]
    assert len(underside_faces) == 1, (prefix, underside_faces)
    underside = underside_faces[0]
    assert underside["exact"]
    underside_area = 400 * 300 - 4 * 30 * 23
    close(underside["area"], underside_area, 0.01)
    for axis in range(2):
        center = (400 * 300 * origin[axis] - 30 * 23 * sum(
            foot[axis] for foot in foot_centers
        )) / underside_area
        close(underside["centroid"][axis], center)
    for actual, target in zip(underside["plane_normal"], (0, 0, -1), strict=True):
        close(actual, target)
    volumes = {"Case": case_volume, "Lid": 1333648, "Handle": 77568,
               "Latch_1": 4560, "Latch_2": 4560, "Hinge_1": 2880, "Hinge_2": 2880}
    local_bounds = {
        "Case": ((-200, -150, 0), (200, 150, height - 20)),
        "Lid": ((-200, -150, height - 20), (200, 150, height)),
        "Handle": ((-180, -120, height - 8), (180, 120, height - 2)),
        "Latch_1": ((-188, -150, height - 45), (-150, -145, height - 21)),
        "Latch_2": ((150, -150, height - 45), (188, -145, height - 21)),
        "Hinge_1": ((-155, 144, height - 29), (-115, 150, height - 17)),
        "Hinge_2": ((115, 144, height - 29), (155, 150, height - 17)),
    }
    for suffix, volume in volumes.items():
        body = b[prefix + suffix]
        close(body["volume_mm3"], volume, 0.01)
        assert body["kernel"]["shells"] == 1
        low, high = local_bounds[suffix]
        if rotated:
            low, high = (-high[1], low[0], low[2]), (-low[1], high[0], high[2])
        bounds(body, tuple(a + o for a, o in zip(low, origin)),
               tuple(a + o for a, o in zip(high, origin)))


def check_cupboard(design):
    clean(design)
    b = {item["name"]: item for item in design["bodies"]}
    p = {item["name"]: item["value"] for item in design["params"]}
    assert len(b) == 153
    assert "shelf_t" not in p
    assert not any(name.startswith("Tool_shelf_") for name in b), "plywood shelves remain"
    bay, tool_bay, depth = p["bay_w"], p["tool_bay_w"], p["frame_d"]
    gap, tool_gap = p["head_gap"], p["tool_gap"]
    assert 304 <= bay <= 308 and 304 <= tool_bay <= 308 and 440 <= depth <= 460
    assert 18 <= gap <= 19 and 3 <= tool_gap <= 4
    width = bay + tool_bay + 72
    crate_cx, tool_cx, divider = -(tool_bay + 24) / 2, (bay + 24) / 2, (bay - tool_bay) / 2
    top = 1435
    for name, value in (
        ("frame_w", width), ("crate_cx", crate_cx), ("tool_cx", tool_cx),
        ("divider_x", divider), ("top_z", top), ("overall_h", top + 44),
        ("frame_post_h", 1300), ("post_h", 1300), ("base_z", 91), ("first_z", 143),
        ("post_w", 24), ("post_d", 44), ("rail_h", 44), ("runner", 20),
        ("slide_drop", 12), ("low_h", 120), ("high_h", 75),
        ("caster_h", 73), ("pad_t", 18),
        ("tool_runner_w", 8),
        ("tool_foot_l", 30), ("tool_foot_w", 23), ("tool_foot_h", 15),
        ("tool_foot_end", 20), ("tool_foot_front", 37), ("tool_foot_rear", 8),
    ):
        close(p[name], value)

    timber_names = set()
    frame = []
    for level, z in (("Bottom", 91), ("Top", top)):
        for face, sy in (("Front", -1), ("Rear", 1)):
            name = f"{level}_{face}_rail"
            y = -depth / 2 if sy < 0 else depth / 2 - 24
            box(b[name], (-width / 2, y, z), (width / 2, y + 24, z + 44))
            timber_names.add(name)
            frame.append(b[name])
        for side, x in (("Left", -width / 2), ("Middle", divider - 12), ("Right", width / 2 - 24)):
            name = f"{level}_{side}_rail"
            box(b[name], (x, -depth / 2 + 24, z), (x + 24, depth / 2 - 24, z + 44))
            timber_names.add(name)
            frame.append(b[name])
    for side, x in (("Left", -width / 2), ("Middle", divider - 12), ("Right", width / 2 - 24)):
        for face, y in (("Front", -depth / 2), ("Rear", depth / 2 - 44)):
            name = f"{side}_{face}_post"
            box(b[name], (x, y, 135), (x + 24, y + 44, top))
            timber_names.add(name)
            frame.append(b[name])

    crates, runners = [], []
    z = 143
    for i, height in enumerate(CRATE_HEIGHTS, 1):
        crate = b[f"Crate_{i:02}_{height:03}"]
        bounds(crate, (crate_cx - 150, -200, z), (crate_cx + 150, 200, z + height))
        volume = 280 * 380 * (height - 20) - 270 * 370 * (height - 25)
        volume += (300 * 400 - 270 * 370) * 8 + (260 * 360 - 250 * 350) * 12 - 250 * 350
        close(crate["volume_mm3"], volume, 0.01)
        assert crate["kernel"]["shells"] == 1
        left, right = [b[f"Runner_{i:02}_{side}"] for side in ("Left", "Right")]
        for runner, x in ((left, crate_cx - bay / 2), (right, crate_cx + bay / 2 - 20)):
            box(runner, (x, -depth / 2, z - 8), (x + 20, depth / 2, z + 12))
            timber_names.add(runner["name"])
            assert overlap(crate, runner, 0) > 0 and overlap(crate, runner, 1) >= 400 - TOL
        opening = right["bbox"]["min"][0] - left["bbox"]["max"][0]
        close(opening, bay - 40)
        assert (opening - 260) / 2 >= 2 - TOL, "crate foot clearance"
        assert (280 - opening) / 2 >= 6 - TOL, "crate bearing overlap"
        if i < len(CRATE_HEIGHTS):
            next_bottom = b[f"Runner_{i + 1:02}_Left"]["bbox"]["min"][2]
            close(next_bottom - (z + height), gap)
        else:
            close(z + height, 1408 + (len(CRATE_HEIGHTS) - 1) * (gap - 18))
            close(top - (z + height), 27 - (len(CRATE_HEIGHTS) - 1) * (gap - 18))
        for member in frame:
            separate(crate, member)
        if crates:
            separate(crates[-1], crate)
        crates.append(crate)
        runners.extend((left, right))
        z += height + gap + 8

    tool_parts, ledgers = [], []
    bottom_contacts = set()
    tool_z = 135
    for i, height in enumerate(TOOL_HEIGHTS, 1):
        prefix = f"Tool_{i:02}_"
        check_toolbox(design, prefix, height, (tool_cx, 0, tool_z), rotated=True)
        case = b[prefix + "Case"]
        for side, x, rail_width in (
            ("Left", tool_cx - tool_bay / 2, p["tool_runner_w"]),
            ("Right", tool_cx + tool_bay / 2 - 20, 20),
        ):
            ledger = b[f"Tool_ledger_{i:02}_{side}"]
            rail_half_depth = depth / 2 - (24 if i == 1 else 0)
            box(ledger, (x, -rail_half_depth, tool_z - 5),
                (x + rail_width, rail_half_depth, tool_z + 15))
            timber_names.add(ledger["name"])
            rail_low, rail_high = ledger["bbox"]["min"], ledger["bbox"]["max"]
            close(rail_high[2], tool_z + 15)
            bearing = overlap(case, ledger, 0)
            if side == "Left":
                close(rail_low[0], tool_cx - tool_bay / 2)
                assert bearing >= 4 - TOL, "toolbox shell bearing overlap"
                assert tool_cx - 142 - rail_high[0] >= 2 - TOL, "rear foot clearance"
            else:
                close(rail_high[0], tool_cx + tool_bay / 2)
                assert bearing >= 16 - TOL, "toolbox shell bearing overlap"
                assert rail_low[0] - (tool_cx + 113) >= 19 - TOL, "front foot clearance"
            close(bearing, rail_width - (tool_bay - 300) / 2)
            close(overlap(case, ledger, 1), min(400, 2 * rail_half_depth))
            # Exact underside and pad faces above prove contact despite overlapping case bounds.
            bottom_contacts.add((case["name"], ledger["name"]))
            if i > 1:
                close(ledger["bbox"]["min"][2] - b[f"Tool_{i - 1:02}_Lid"]["bbox"]["max"][2],
                      tool_gap + 15)
            ledgers.append(ledger)
        tool_parts.extend(body for name, body in b.items() if name.startswith(prefix))
        tool_z += height + tool_gap + 20
    last_tool_top = b[f"Tool_{len(TOOL_HEIGHTS):02}_Lid"]["bbox"]["max"][2]
    close(last_tool_top, 1421 + (len(TOOL_HEIGHTS) - 1) * (tool_gap - 3))
    close(top - last_tool_top, 14 - (len(TOOL_HEIGHTS) - 1) * (tool_gap - 3))
    assert len(crates) == 11 and len(runners) == 22
    assert len(tool_parts) == 56 and len(ledgers) == 16
    assert len(timber_names) == 54
    assert timber_names == {name for name in b if name.endswith(("_rail", "_post"))
                            or name.startswith(("Runner_", "Tool_ledger_"))}
    for part in tool_parts:
        for other in frame + crates + runners + ledgers:
            if (part["name"], other["name"]) not in bottom_contacts:
                separate(part, other)

    for side, sx in (("Left", -1), ("Right", 1)):
        for face, sy in (("Front", -1), ("Rear", 1)):
            prefix = f"{side}_{face}"
            cx, cy = sx * (width / 2 - 40), sy * (depth / 2 - 40)
            for suffix, size, low, high in (("caster_pad", 80, 73, 91), ("caster_plate", 60, 70, 73)):
                box(b[f"{prefix}_{suffix}"], (cx - size / 2, cy - size / 2, low),
                    (cx + size / 2, cy + size / 2, high))


def inspect_saved(path, walk, case_names):
    commands, snapshots = [], []
    steps = [None] + [(name, value) for name, values in walk for value in values]
    for step in steps:
        if step is not None:
            name, value = step
            commands.append({
                "command": "parameters.change",
                "params": {"name": name, "expression": f"{value} mm"},
            })
        snapshots.append(len(commands))
        commands.append({"command": "document.inspect", "params": {"measure": True}})
        commands.extend({"command": "model.faces", "params": {"body": name}} for name in case_names)
    with TemporaryDirectory(prefix="rolling-columns-check-") as directory:
        script = Path(directory) / "check.json"
        script.write_text(json.dumps({"commands": commands}))
        result = subprocess.run(
            ["solidcraft-cli", "run", str(script), "--in", str(path), "--results"],
            capture_output=True, text=True, check=True,
        )
    results = json.loads(result.stdout)
    assert len(results) == len(commands)
    states = []
    for index in snapshots:
        state = results[index]
        state["case_faces"] = {
            name: results[index + 1 + offset]["faces"]
            for offset, name in enumerate(case_names)
        }
        states.append(state)
    return states


def main():
    total = 0
    for filename, default in (("tb_4311.solidcraft", 120), ("tb_4316.solidcraft", 175)):
        heights = (120, 175, 120) + ((175,) if default == 175 else ())
        states = inspect_saved(
            HERE.parent / "auer_toolbox_pro" / filename, (("tb_height", heights),), ("tb_Case",),
        )
        for state, height in zip(states, (default,) + heights, strict=True):
            check_toolbox(state, "tb_", height)
        total += len(states)
    states = inspect_saved(HERE / "rolling_cupboard_columns.solidcraft", (
        ("bay_w", (304, 308)), ("tool_bay_w", (304, 308)),
        ("frame_d", (440, 460, 448)), ("head_gap", (19, 18)), ("tool_gap", (4, 3)),
    ), tuple(f"Tool_{i:02}_Case" for i in range(1, len(TOOL_HEIGHTS) + 1)))
    defaults = {"bay_w": 308, "tool_bay_w": 308, "frame_d": 448, "head_gap": 18, "tool_gap": 3}
    for state in (states[0], states[-1]):
        p = {item["name"]: item["value"] for item in state["params"]}
        for name, value in defaults.items():
            close(p[name], value)
    for state in states:
        check_cupboard(state)
    print(f"PASS saved native models: {total} toolbox states, {len(states)} cupboard states; "
          "8 toolboxes, 11 crates, 54 timber parts, fixed frame, support clearances and clean timelines")


if __name__ == "__main__":
    main()
