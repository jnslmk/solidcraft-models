"""Read-only checks of the saved wire clamp design; stdlib only, takes minutes.

Run from the repository root:  python3 models/wire_clamp/check.py
Every SolidCraft step runs in a fresh `solidcraft-cli` process on the saved file,
so this also proves the design reloads. It never writes the design.

Covers: parameter walk over the wire range and back to the default (timeline
errors, sketch dof, one shell per body, derived dimensions against an independent
re-implementation of the Build123D source formulas, bounding boxes, volumes
against the Build123D reference), thread engagement by Boolean overlap of the
posed screw with the body (empty at the design phase, non-empty when the phase
is wrong), and the exported STLs (closed manifold, volume equals native).
"""

import json
import math
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DESIGN = HERE / "wire_clamp.solidcraft"
sys.path.insert(0, str(HERE.parent / "led_profiles"))
from export_stl import validate_stl  # noqa: E402

WIRES = (0.5, 2, 3, 4, 6, 1)  # ends on the default
# Build123D reference volumes (body, screw) from models/wire_clamp at these wires.
REFERENCE = {0.5: (592.056, 604.127), 1.0: (805.404, 694.825), 6.0: (14303.818, 7461.253)}
VOLUME_TOL = 0.025  # documented deviations: thread end finish, no mouth roll
ALLOWED_WARNINGS = ("closed cavity", "found by geometry", "2 separate pieces")  # intermediate states (wire legs join later; final bodies are single-shell, asserted below)


def source(w):
    """Independent re-implementation of build123d-models/models/wire_clamp/config.py."""
    free, pitch, depth, flat, clear = 0.4, 2.5, 0.75, 0.5, 0.4
    notch_w = 2 * w + 2 * free
    thread_d = max(8.0, math.ceil((notch_w + 2.4 + 2 * depth) / 0.5) * 0.5)
    f_root = thread_d / 2
    f_crest = f_root - depth
    m_crest = f_root - clear / 2
    m_root = m_crest - depth
    plunger_r = f_crest - 0.11
    channel_l = 2 * f_crest + 2 * (w + free)
    body_r = max(f_root + 1.5, channel_l / 2 + 0.4 + 1.0)
    window_h = w + 1
    lip = w / 2 + 0.7
    rib_h = max(0.35, 0.35 * w)
    base_t = max(1.2, rib_h + 0.8)
    channel_top = base_t + lip + window_h + 0.5
    window_z1 = base_t + lip + window_h
    step = max(f_root - f_crest, channel_l / 2 - f_root)
    closed = base_t + rib_h
    travel = window_z1 - closed
    engage = max(0.65 * thread_d, travel + pitch)
    z0 = channel_top + step
    body_h = z0 + engage + 0.4
    plunger_len = z0 - closed
    male_len = body_h - 1.0 - plunger_len - closed
    return dict(thread_d=thread_d, body_r=body_r, body_h=body_h, f_root_r=f_root,
                m_crest_r=m_crest, m_root_r=m_root, plunger_r=plunger_r,
                closed_z=closed, open_z=window_z1, thread_z0=z0, male_len=male_len,
                screw_h=plunger_len + male_len + 1.0 + 4.0, base_t=base_t,
                channel_top=channel_top)


def run_cli(commands, params=(), out=None, check=True):
    with TemporaryDirectory(prefix="wire-check-", dir=ROOT / ".codex-tmp") as d:
        script = Path(d) / "script.json"
        script.write_text(json.dumps({"commands": commands}))
        argv = ["solidcraft-cli", "run", str(script), "--in", str(DESIGN), "--results", "--quiet"]
        for p in params:
            argv += ["--param", p]
        return subprocess.run(argv, capture_output=True, text=True, check=check)


def check_state(s):
    p = {x["name"]: x["value"] for x in s["params"]}
    w = p["wire_d"]
    assert all(not x["error"] for x in s["params"]), "parameter error"
    for f in s["timeline"]:
        assert not f["error"], (w, f["name"], f["error"])
        if f["warning"]:
            assert any(a in f["warning"] for a in ALLOWED_WARNINGS), (w, f["name"], f["warning"])
    assert all(k["dof"] == 0 for k in s["sketches"]), (w, "sketch dof")
    e = source(w)
    for k, v in e.items():
        assert abs(p[k] - v) < 1e-6, (w, k, p[k], v)
    bodies = {b["name"]: b for b in s["bodies"]}
    assert set(bodies) == {"Body", "Screw", "Screw_assembled", "Wire_ref_A", "Wire_ref_B"}, set(bodies)
    for b in bodies.values():
        assert b["kernel"]["shells"] == 1, (w, b["name"])
    bb = bodies["Body"]["bbox"]
    assert abs(bb["max"][0] - e["body_r"]) < 0.002 and abs(bb["min"][0] + e["body_r"]) < 0.002
    assert abs(bb["min"][2]) < 0.002 and abs(bb["max"][2] - e["body_h"]) < 0.002
    sb = bodies["Screw"]["bbox"]
    assert abs(sb["min"][2]) < 0.002 and abs(sb["max"][2] - e["screw_h"]) < 0.002, (w, sb)
    ab = bodies["Screw_assembled"]["bbox"]
    assert abs(ab["max"][2] - ab["min"][2] - e["screw_h"]) < 0.002
    assert abs(bodies["Screw"]["volume_mm3"] - bodies["Screw_assembled"]["volume_mm3"]) < 0.01
    if w in REFERENCE:
        for name, ref in zip(("Body", "Screw"), REFERENCE[w]):
            v = bodies[name]["volume_mm3"]
            assert abs(v / ref - 1) < VOLUME_TOL, (w, name, v, ref)
    return bodies


def walk():
    cmds = [{"command": "document.inspect", "params": {"measure": True}}]
    for v in WIRES:
        cmds += [
            {"command": "parameters.change", "params": {"name": "wire_d", "expression": f"{v} mm"}},
            {"command": "document.inspect", "params": {"measure": True}},
        ]
    states = json.loads(run_cli(cmds).stdout)[::2]
    first = check_state(states[0])
    for s in states[1:]:
        check_state(s)
    last = check_state(states[-1])
    for n in ("Body", "Screw"):
        assert abs(last[n]["volume_mm3"] - first[n]["volume_mm3"]) < 0.01, "default not restored"
    print(f"PASS: reload and wire walk {WIRES}: no errors, sketches dof 0, derived dimensions, bboxes, volumes")
    return first


OVERLAP = [
    {"command": "solid.move", "params": {"bodies": ["Body"], "copy": True, "translate": [0, 0, 0], "body_names": ["BodyTmp"]}},
    {"command": "solid.combine", "params": {"target": "BodyTmp", "tools": ["Screw_assembled"], "operation": "intersect", "keep_tools": True}},
    {"command": "document.inspect", "params": {"measure": True}},
]


def overlap_volume(params):
    r = run_cli(OVERLAP, params, check=False)
    text = r.stdout + r.stderr
    if "intersection is empty" in text:
        return 0.0
    assert r.returncode == 0, text[-500:]
    last = json.loads(r.stdout)[-1]
    return next(b for b in last["bodies"] if b["name"] == "BodyTmp")["volume_mm3"]


def interference():
    for wire in (1, 6, 0.5):
        for frac in ((0, 0.25, 0.5, 0.75, 1) if wire == 1 else (0, 1)):
            v = overlap_volume([f"wire_d={wire} mm", f"asm_z=closed_z + travel*{frac}"])
            assert v < 1e-6, (wire, frac, v)
    print("PASS: screw posed on the body at 0/25/50/75/100 % of travel (1 mm) and at both ends (0.5, 6 mm): no overlap")
    assert overlap_volume(["wire_d=1 mm", "asm_turn=294.4 deg"]) > 0.01
    assert overlap_volume(["wire_d=1 mm", "asm_turn=353.6 deg"]) > 0.01
    assert overlap_volume(["wire_d=1 mm", "asm_turn=296 deg"]) == 0
    assert overlap_volume(["wire_d=1 mm", "asm_turn=352 deg"]) == 0
    assert overlap_volume(["wire_d=6 mm", "asm_turn=180 + 360*(asm_z - closed_z)/pitch + 100"]) > 1
    print("PASS: thread clearance: free turn window 295.2-352.8 deg (= +-0.2 mm axial); wrong phase collides")


def exports(first):
    for name, ref in (("body", "Body"), ("screw", "Screw")):
        mesh = validate_stl(ROOT / f"exports/wire_clamp/wire_clamp_{name}.stl")
        native = first[ref]["volume_mm3"]
        assert abs(mesh["mesh_volume_mm3"] / native - 1) < 0.001, (name, mesh["mesh_volume_mm3"], native)
    print("PASS: body and screw STL are one closed manifold shell each, volume within 0.1 % of native")


if __name__ == "__main__":
    (ROOT / ".codex-tmp").mkdir(exist_ok=True)
    first = walk()
    interference()
    exports(first)
