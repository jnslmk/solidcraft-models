"""Read-only checks of the saved round snap box design; stdlib + solidcraft-cli only.

Never generates or edits the design. It runs one solidcraft-cli script against the
saved file (nothing is saved) that

1. walks every driving parameter to both ends of its documented range and back,
   checking each state against an independent Pappus/annulus volume estimate,
   the bounding boxes, a clean timeline and dof-0 sketches;
2. seats a copy of the lid on the body (the closed assembly) at the default and
   at the joint-parameter endpoints, and checks the flush outside radius, the
   shoulder seat, the radial joint clearance and the insertion interference
   profile (approach / bead crossing / seated);

then validates the exported STLs. Run from the repository root:

    python3 models/round_snap_box/check.py
"""

import json
import math
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DESIGN = HERE / "round_snap_box.solidcraft"
sys.path.insert(0, str(HERE.parent / "led_profiles"))
from export_stl import validate_stl  # noqa: E402

# name: (min, max, default), mm
RANGES = {
    "inner_dia": (20, 200, 78),
    "inner_height": (8, 120, 20),
    "body_wall": (2.3, 5.0, 2.4),
    "lid_wall": (1.0, 1.3, 1.2),
    "clearance": (0.22, 0.28, 0.25),
    "bead": (0.26, 0.32, 0.30),
}
FIXED = dict(floor_t=2.4, lip_h=8.0, bead_drop=3.0, snap=1.0, ring_chamfer=0.8,
             lead_in=0.4, min_rim=0.4, min_wall=0.8, layout_space=20.0)
# Exact source (build123d) volumes at the default; STEP xor against the source
# was 0 mm3 at the default and all twelve range endpoints when this was ported.
SOURCE_DEFAULT = {"Box": 22016.532, "Lid": 8855.093}
SOURCE_INTERFERENCE = {0.0: 5.67, 1.0: 34.55, 2.0: 5.67}  # mm3 by offset above seated


def derived(v):
    d = dict(FIXED, **v)
    d["inner_r"] = d["inner_dia"] / 2
    d["out_r"] = d["inner_r"] + d["body_wall"]
    d["lid_inner_r"] = d["out_r"] - d["lid_wall"]
    d["lip_r"] = d["lid_inner_r"] - d["clearance"]
    d["lip_wall"] = d["lip_r"] - d["inner_r"]
    d["rim_z"] = d["floor_t"] + d["inner_height"]
    d["shoulder_z"] = d["rim_z"] - d["lip_h"]
    d["rim_lead_in"] = max(0.0, min(d["lead_in"], (d["lip_wall"] - d["min_rim"]) / 2))
    d["mouth_lead_in"] = max(0.0, min(d["lead_in"], d["lid_wall"] - d["min_wall"]))
    d["lid_total"] = d["lip_h"] + d["lid_wall"]
    d["lid_x"] = d["inner_dia"] + 2 * d["body_wall"] + d["layout_space"]
    return d


def ring(r_centroid, area):
    return 2 * math.pi * r_centroid * area


def expected(d):
    """Independent revolved-section volumes (Pappus), not read from the design."""
    pi, b = math.pi, d["bead"]
    half_disc = pi * b * b / 2
    tri = lambda c: c * c / 2  # 45 deg chamfer section
    box = pi * (d["out_r"] ** 2 * d["shoulder_z"] + d["lip_r"] ** 2 * d["lip_h"]
                - d["inner_r"] ** 2 * d["inner_height"])
    box += ring(d["lip_r"] + 4 * b / (3 * pi), half_disc)
    box -= ring(d["out_r"] - d["ring_chamfer"] / 3, tri(d["ring_chamfer"]))
    box -= ring(d["lip_r"] - d["rim_lead_in"] / 3, tri(d["rim_lead_in"]))
    box -= ring(d["inner_r"] + d["rim_lead_in"] / 3, tri(d["rim_lead_in"]))
    lid = pi * (d["out_r"] ** 2 * d["lid_total"] - d["lid_inner_r"] ** 2 * d["lip_h"])
    lid += ring(d["lid_inner_r"] - 4 * b / (3 * pi), half_disc)
    lid -= ring(d["lid_inner_r"] + d["mouth_lead_in"] / 3, tri(d["mouth_lead_in"]))
    lid -= ring(d["out_r"] - d["ring_chamfer"] / 3, tri(d["ring_chamfer"]))
    return {"Box": box, "Lid": lid}


def check_state(design, v, label):
    assert all(s["dof"] == 0 and s["status"] == "solved" for s in design["sketches"]), label
    assert not any(p["error"] for p in design["params"]), label
    for f in design["timeline"]:
        assert not f["error"] and not f["warning"], (label, f["name"], f["error"], f["warning"])
    bodies = {b["name"]: b for b in design["bodies"]}
    assert set(bodies) == {"Box", "Lid"}, (label, list(bodies))
    d = derived(v)
    assert d["lip_wall"] >= d["min_wall"] - 1e-9, (label, "lip wall", d["lip_wall"])
    assert d["lip_wall"] - 2 * d["rim_lead_in"] >= d["min_rim"] - 1e-9, label
    exp = expected(d)
    boxes = {
        "Box": ((-d["out_r"], -d["out_r"], 0), (d["out_r"], d["out_r"], d["rim_z"])),
        "Lid": ((d["lid_x"] - d["out_r"], -d["out_r"], 0),
                (d["lid_x"] + d["out_r"], d["out_r"], d["lid_total"])),
    }
    for name, body in bodies.items():
        assert body["kernel"]["shells"] == 1, (label, name)
        assert abs(body["volume_mm3"] - exp[name]) < exp[name] * 2e-5, (
            label, name, body["volume_mm3"], exp[name])
        for got, want in zip(body["bbox"]["min"] + body["bbox"]["max"], boxes[name][0] + boxes[name][1]):
            assert abs(got - want) < 0.002, (label, name, body["bbox"], boxes[name])
    return {n: b["volume_mm3"] for n, b in bodies.items()}


def face(body, x, z):
    return {"type": "face", "body": body, "point": [x, 0, z]}


def assembly_commands(d):
    """Measure the seated lid copy at offsets 0, snap, 2 mm above seated."""
    z_gap = d["shoulder_z"] + 2  # clear of both beads
    cmds = [
        {"command": "inspect.measure", "params": {"summary": True}},
        {"command": "inspect.measure", "params": {"items": [face("Box", d["lip_r"], z_gap), face("LidSeated", d["lid_inner_r"], z_gap)]}},
        {"command": "inspect.measure", "params": {"items": [face("Box", d["out_r"], d["shoulder_z"] / 2), face("LidSeated", d["out_r"], d["shoulder_z"] + 4)]}},
    ]
    for delta in (0, 1, 2):
        cmds += [
            {"command": "parameters.change", "params": {"name": "seat_delta", "expression": f"{delta} mm"}},
            {"command": "inspect.interference", "params": {"bodies": ["Box", "LidSeated"]}},
        ]
    cmds.append({"command": "parameters.change", "params": {"name": "seat_delta", "expression": "0 mm"}})
    return cmds


def check_assembly(results, d, label, default):
    summary, gap, flush = results[0], results[1], results[2]
    seated = {b["name"]: b for b in summary["bodies"]}["LidSeated"]
    # Flush exterior: same outside radius, coaxial; skirt lands on the shoulder.
    assert abs(seated["bbox"]["max"][0] - d["out_r"]) < 0.002 and abs(seated["bbox"]["min"][0] + d["out_r"]) < 0.002, label
    assert abs(seated["bbox"]["min"][2] - d["shoulder_z"]) < 0.002, label
    assert abs(seated["bbox"]["max"][2] - (d["rim_z"] + d["lid_wall"])) < 0.002, label
    radii = [i["radius"] for i in flush["items"]]
    assert all(abs(r - d["out_r"]) < 1e-6 for r in radii) and flush["center_distance"] < 1e-6, (label, radii)
    assert abs(gap["distance_mm"] - d["clearance"]) < 1e-4, (label, gap["distance_mm"])
    vols = {}
    for delta, res in zip((0, 1, 2), results[4:9:2]):
        found = res["interferences"]
        assert res["unchecked"] == [] and len(found) <= 1, (label, delta, found)
        vols[delta] = found[0]["volume_mm3"] if found else 0.0
        if delta == 0:
            assert found, (label, "no seated retention interference")
            box = found[0]["bbox"]
            assert box["max"][2] - box["min"][2] < d["bead_drop"], label
            assert abs(box["max"][0] - (d["lip_r"] + d["bead"])) < 0.01, (label, box)
    assert vols[1] > vols[0] and vols[1] > vols[2], (label, vols)
    ratio = vols[1] / vols[0]
    if default:
        assert ratio >= 2.0, (label, vols)
        for delta, want in SOURCE_INTERFERENCE.items():
            assert abs(vols[int(delta)] - want) < 0.01, (label, delta, vols)
    print(f"  {label}: gap {gap['distance_mm']:.3f} mm, flush r {d['out_r']:.2f} mm, "
          f"interference mm3 seated/peak/approach {vols[0]:.2f}/{vols[1]:.2f}/{vols[2]:.2f} ({ratio:.1f}x)")


def main():
    commands = [{"command": "document.inspect", "params": {"measure": True, "sketches": False}}]
    states = [("default", dict((k, r[2]) for k, r in RANGES.items()))]
    for name, (lo, hi, default) in RANGES.items():
        for value in (lo, hi, default):
            commands += [
                {"command": "parameters.change", "params": {"name": name, "expression": f"{value} mm"}},
                {"command": "document.inspect", "params": {"measure": True, "sketches": False}},
            ]
            states.append((f"{name}={value}", dict(states[0][1], **{name: value})))
    walk_len = len(commands)
    commands += [
        {"command": "parameters.add", "params": {"name": "seat_delta", "expression": "0 mm"}},
        {"command": "solid.move", "params": {
            "bodies": ["Lid"], "copy": True, "axis": [1, 0, 0], "angle": "180 deg",
            "origin": ["lid_x", 0, 0], "translate": ["-lid_x", 0, "rim_z + lid_wall + seat_delta"],
            "body_name": "LidSeated", "name": "SeatLidCheck"}},
    ]
    asm_cases = [("default", {})] + [
        (f"{n}={x}", {n: x}) for n in ("clearance", "bead") for x in RANGES[n][:2]]
    asm_slices = []
    for label, change in asm_cases:
        v = dict(states[0][1], **change)
        for n, x in change.items():
            commands.append({"command": "parameters.change", "params": {"name": n, "expression": f"{x} mm"}})
        start = len(commands)
        commands += assembly_commands(derived(v))
        asm_slices.append((label, v, start, len(commands)))
        for n in change:
            commands.append({"command": "parameters.change", "params": {"name": n, "expression": f"{RANGES[n][2]} mm"}})

    scratch = ROOT / ".codex-tmp"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="round-snap-box-check-", dir=scratch) as directory:
        script = Path(directory) / "walk.json"
        script.write_text(json.dumps({"commands": commands}))
        run = subprocess.run(["solidcraft-cli", "run", str(script), "--in", str(DESIGN), "--results"],
                             capture_output=True, text=True, check=True)
    results = json.loads(run.stdout)
    walk = results[:walk_len]
    inspects = [walk[0]] + walk[2::2]
    vols = [check_state(r, v, label) for r, (label, v) in zip(inspects, states)]
    for name, want in SOURCE_DEFAULT.items():
        assert abs(vols[0][name] - want) < 0.01, (name, vols[0][name])
    assert vols[-1] == vols[0] or all(abs(vols[-1][n] - vols[0][n]) < 0.01 for n in vols[0])
    print(f"PASS: {len(states)} states (6 parameters to both range ends and back): clean timeline, "
          "dof-0 sketches, two single-shell bodies, volumes within 2e-5 of the analytic estimate, bboxes")
    print("PASS: closed assembly (lid copy seated on the body):")
    for label, v, start, end in asm_slices:
        check_assembly(results[start:end], derived(v), label, label == "default")

    exports = ROOT / "exports/round_snap_box"
    for name, stem in (("Box", "round_snap_box_body"), ("Lid", "round_snap_box_lid")):
        mesh = validate_stl(exports / f"{stem}.stl")
        assert abs(mesh["mesh_volume_mm3"] - vols[0][name]) < vols[0][name] * 2e-3, (name, mesh)
        print(f"PASS: {stem}.stl closed manifold shell, {mesh['triangles']} triangles, "
              f"{mesh['mesh_volume_mm3']:.1f} mm3 vs native {vols[0][name]:.1f} mm3")


if __name__ == "__main__":
    main()
