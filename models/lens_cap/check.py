"""Read-only checks of the saved lens cap design and its STL export; stdlib only.

Walks every driving parameter to both ends of its range and back, plus the
clamped corner cases, in one `solidcraft-cli run` on the saved design. Each
state is compared with an independent analytic volume and with frozen volumes
from the build123d source (`create()` at the same inputs). Never edits the design.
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
DESIGN = HERE / "lens_cap.solidcraft"
STL = ROOT / "exports/lens_cap/lens_cap.stl"
sys.path.insert(0, str(HERE.parent / "led_profiles"))
from export_stl import validate_stl  # noqa: E402

DEFAULTS = {"inner_dia": 51, "wall_thickness": 1.2, "height": 6,
            "top_thickness": 1.2, "chamfer_size": 0.6}
MIN_CHAMFER = 0.01  # SolidCraft refuses a zero-size chamfer.

# (changes applied in order, build123d source volume in mm3 for that state)
WALK = [
    ({}, 3552.543),
    ({"inner_dia": 20}, 823.936), ({"inner_dia": 100}, 11560.015), ({"inner_dia": 51}, 3552.543),
    ({"wall_thickness": 0.8}, 3183.057), ({"wall_thickness": 4}, 6502.946),
    ({"wall_thickness": 1.2}, 3552.543),
    ({"height": 3}, 2962.175), ({"height": 20}, 6307.594), ({"height": 6}, 3552.543),
    ({"top_thickness": 0.8}, 2735.415), ({"top_thickness": 4}, 9272.441),
    ({"top_thickness": 1.2}, 3552.543),
    ({"chamfer_size": 0}, 3632.121), ({"chamfer_size": 2}, 3473.174),
    ({"chamfer_size": 0.6}, 3552.543),
    # Clamps: top capped at height - 0.2, chamfers capped by wall and mouth depth.
    ({"height": 3, "top_thickness": 4}, 6304.692),
    ({"wall_thickness": 4, "chamfer_size": 2}, 7787.379),
    (dict(DEFAULTS), 3552.543),
]


def derived(v):
    r = v["inner_dia"] / 2
    big_r = r + v["wall_thickness"]
    top = min(v["top_thickness"], v["height"] - 0.2)
    c = v["chamfer_size"]
    base = max(MIN_CHAMFER, min(c, min(v["wall_thickness"], v["height"] - top) - 0.05))
    mouth = max(MIN_CHAMFER, min(c, v["wall_thickness"] / 2 - 0.05, v["height"] - top - 0.05))
    return r, big_r, top, base, mouth


def expected_volume(v):
    """Cylinder minus bore, minus three 45-degree chamfer rings (Pappus)."""
    r, big_r, top, base, mouth = derived(v)
    h = v["height"]
    solid = math.pi * (big_r**2 * h - r**2 * (h - top))

    def ring(c, centroid):
        return math.pi * c * c * centroid

    return (solid - ring(base, big_r - base / 3) - ring(mouth, big_r - mouth / 3)
            - ring(mouth, r + mouth / 3))


def check_state(design, reference):
    assert all(not p["error"] for p in design["params"]), design["params"]
    for f in design["timeline"]:
        assert not f["error"] and not f["warning"], f
    assert len(design["bodies"]) == 1
    body = design["bodies"][0]
    assert body["kernel"]["shells"] == 1 and body["faces"] == 8, body
    v = {p["name"]: p["value"] for p in design["params"]}
    estimate = expected_volume(v)
    assert abs(body["volume_mm3"] - estimate) < estimate * 1e-5, (v, body["volume_mm3"], estimate)
    # Source has no min_chamfer floor; its chamfer_size = 0 state is 0.025 mm3 fuller.
    assert abs(body["volume_mm3"] - reference) < 0.05, (v, body["volume_mm3"], reference)
    big_r = v["inner_dia"] / 2 + v["wall_thickness"]
    for side, sign in (("min", -1), ("max", 1)):
        want = (sign * big_r, sign * big_r, 0 if side == "min" else v["height"])
        assert all(abs(a - b) < 0.002 for a, b in zip(body["bbox"][side], want)), body["bbox"]
    assert all(abs(c) < 0.002 for c in body["center_of_mass"][:2])
    return body


def check_stl(volume):
    mesh = validate_stl(STL)
    assert abs(mesh["mesh_volume_mm3"] - volume) < volume * 0.002, mesh
    data = STL.read_bytes()
    vertices = set()
    for i in range(struct.unpack_from("<I", data, 80)[0]):
        values = struct.unpack_from("<12f", data, 84 + 50 * i)[3:]
        vertices.update(tuple(values[j:j + 3]) for j in (0, 3, 6))
    r, big_r, top, base, mouth = derived(DEFAULTS)
    h = DEFAULTS["height"]
    # Exported rings at the default: bed chamfer, bore floor, mouth lead-ins.
    # Planar levels may carry interior mesh vertices; edge-only levels may not.
    rings = {0: ((big_r - base,), True), base: ((big_r,), False), top: ((r,), True),
             h - mouth: ((r, big_r), False), h: ((r + mouth, big_r - mouth), True)}
    for z, (radii, planar) in rings.items():
        found = [math.hypot(x, y) for x, y, c in vertices if abs(c - z) < 1e-4]
        if not planar:
            assert all(any(abs(f - t) < 1e-3 for t in radii) for f in found), (z, radii)
        assert max(found) < max(radii) + 1e-3, (z, max(found))
        for t in radii:
            assert sum(abs(f - t) < 1e-3 for f in found) >= 12, (z, t)
    # Print pose and bore envelope: nothing inside the bore except the bed disc
    # and the cavity floor; nothing outside the outer wall; mouth up at z = height.
    for x, y, z in vertices:
        rho = math.hypot(x, y)
        assert -1e-4 < z < h + 1e-4 and rho < big_r + 1e-3, (x, y, z)
        if rho < r - 1e-3:
            assert abs(z) < 1e-4 or abs(z - top) < 1e-4, (x, y, z)
    return mesh


def main():
    commands = [{"command": "document.inspect", "params": {"measure": True}}]
    for changes, _ in WALK[1:]:
        for name, value in changes.items():
            commands.append({"command": "parameters.change",
                             "params": {"name": name, "expression": f"{value} mm"}})
        commands.append({"command": "document.inspect", "params": {"measure": True}})
    scratch = ROOT / ".codex-tmp"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="lens-cap-check-", dir=scratch) as directory:
        script = Path(directory) / "walk.json"
        script.write_text(json.dumps({"commands": commands}))
        result = subprocess.run(
            ["solidcraft-cli", "run", str(script), "--in", str(DESIGN), "--results"],
            capture_output=True, text=True, check=True,
        )
    results = json.loads(result.stdout)
    states = [r for r in results if isinstance(r, dict) and "timeline" in r]
    assert len(states) == len(WALK), len(states)
    for design, (_, reference) in zip(states, WALK):
        check_state(design, reference)
    original, restored = states[0]["bodies"][0], states[-1]["bodies"][0]
    assert abs(restored["volume_mm3"] - original["volume_mm3"]) < 0.01
    mesh = check_stl(original["volume_mm3"])
    print(f"PASS: saved design, {len(WALK) - 1} walk states incl. range endpoints and clamps;"
          " analytic and build123d-reference volumes, bbox, 8 faces, clean timeline")
    print(f"PASS: manifold STL, {mesh['triangles']} triangles, {mesh['mesh_volume_mm3']:.2f} mm3;"
          " bore 51.000, outer 53.400, chamfer rings at the defaults")


if __name__ == "__main__":
    main()
