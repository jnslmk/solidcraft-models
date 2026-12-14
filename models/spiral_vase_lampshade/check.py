"""Read-only regression check of the saved shade; never a generator, never writes the design.

    python3 models/spiral_vase_lampshade/check.py            # reload + default state (~5 min)
    python3 models/spiral_vase_lampshade/check.py --walk     # also the three range states, in parallel

Reloads `spiral_vase_lampshade.solidcraft` in an independent `solidcraft-cli`
session and asserts: every sketch at dof 0, no timeline error or warning, one
closed body, volume and bounding box against values integrated independently
from the build123d source's own field functions (`wave.outer_point` /
`wave.inner_point`, 1440 x 801 samples, plus the collar by Pappus), and the
crest-curvature margin `crest_margin >= 0`.

The expected volumes are NOT the source's OCC B-rep volume: OCC reports
102,362 mm3 for the source's ruled loft, while that same part's own STL
integrates to 73,283 mm3 and the field integral gives 73,321 mm3. See README.

`--walk` drives every favourite parameter to one end of its checked range at
once (s1 low, s2 high), then s3 with the waves turned off, each followed by a
return to the default, and checks each state the same way.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
DESIGN = HERE / "spiral_vase_lampshade.solidcraft"

DEFAULT = {
    "base_dia": "83 mm", "max_dia": "115.5 mm", "mouth_dia": "84 mm", "height": "185.8 mm",
    "bulge_at": "0.477", "lobes": "6", "wave_depth": "0.44", "twist_turns": "-0.19",
    "wave_cycles": "1", "pinch": "1", "env_phase": "-90 deg", "wall": "0.8 mm",
    "collar_h": "6.5 mm", "collar_wall": "2.4 mm",
}
STATES = {
    "s1_low": {
        "base_dia": "70 mm", "max_dia": "90 mm", "mouth_dia": "60 mm", "height": "140 mm",
        "bulge_at": "0.3", "lobes": "4", "wave_depth": "0.3", "twist_turns": "-0.5",
        "wave_cycles": "0", "pinch": "0", "env_phase": "-180 deg", "wall": "0.6 mm",
        "collar_h": "4 mm", "collar_wall": "1.6 mm",
    },
    "s2_high": {
        "base_dia": "100 mm", "max_dia": "140 mm", "mouth_dia": "110 mm", "height": "240 mm",
        "bulge_at": "0.7", "lobes": "8", "wave_depth": "0.45", "twist_turns": "0.5",
        "wave_cycles": "2", "pinch": "1", "env_phase": "180 deg", "wall": "1.6 mm",
        "collar_h": "12 mm", "collar_wall": "4 mm",
    },
    "s3_no_waves": {"wave_depth": "0"},
}
# Independent expectations (field integral of the source's wave.py; see docstring).
# (volume mm3, |x| max, |y| max, height)
EXPECT = {
    "default": (73321.2, 71.004, 74.567, 185.8),
    "s1_low": (26231.8, 55.850, 55.850, 140.0),
    "s2_high": (265819.1, 100.277, 100.277, 240.0),
    "s3_no_waves": (48003.3, 57.750, 57.750, 185.8),
}
VOL_TOL = 0.003  # relative: smooth 50-section loft vs the field (measured -0.015 % at default)
BBOX_TOL = 0.05  # mm


def check_state(name: str, state: dict) -> str:
    vol, xm, ym, h = EXPECT[name]
    sketches = state["sketches"]
    assert all(s.get("dof") == 0 for s in sketches), [s for s in sketches if s.get("dof")]
    bad = [f for f in state["timeline"] if f.get("error") or f.get("warning")]
    assert not bad, bad
    params = {p["name"]: p for p in state["params"]}
    assert all(not p.get("error") for p in params.values())
    assert params["crest_margin"]["value"] >= 0, params["crest_margin"]
    bodies = state["bodies"]
    assert len(bodies) == 1 and bodies[0]["closed"] and bodies[0]["kernel"]["shells"] == 1, bodies
    b = bodies[0]
    assert abs(b["volume_mm3"] / vol - 1) < VOL_TOL, (b["volume_mm3"], vol)
    lo, hi = b["bbox"]["min"], b["bbox"]["max"]
    assert abs(lo[2]) < BBOX_TOL and abs(hi[2] - h) < BBOX_TOL, (lo, hi)
    assert abs(max(-lo[0], hi[0]) - xm) < BBOX_TOL and abs(max(-lo[1], hi[1]) - ym) < BBOX_TOL, (lo, hi)
    return (f"{name:12s} V={b['volume_mm3']:10.1f} (exp {vol:.1f}, {100 * (b['volume_mm3'] / vol - 1):+.3f} %)"
            f" bbox x±{hi[0]:.3f} y±{hi[1]:.3f} z {lo[2]:.3f}..{hi[2]:.3f}"
            f" crest_margin={params['crest_margin']['value']:.3f}")


def run(commands: list) -> list:
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "s.json"
        script.write_text(json.dumps({"commands": commands}))
        out = subprocess.run(["solidcraft-cli", "run", str(script), "--in", str(DESIGN), "--results"],
                             check=True, capture_output=True, text=True).stdout
    data = json.loads(out)
    data = data["results"] if isinstance(data, dict) else data  # CLI prints a bare list in this release
    return [r for r in data if isinstance(r, dict) and "bodies" in r]


INSPECT = {"command": "document.inspect", "params": {"measure": True, "sketches": False, "timeline": "summary"}}


def main() -> None:
    jobs = {"reload": [INSPECT]}
    if "--walk" in sys.argv:
        for name, values in STATES.items():
            jobs[name] = [{"command": "parameters.change", "params": {"changes": values}}, INSPECT,
                          {"command": "parameters.change", "params": {"changes": DEFAULT}}, INSPECT]
    # Independent CLI sessions, run side by side: each is a full reload of the saved design.
    with ThreadPoolExecutor(len(jobs)) as pool:
        results = dict(zip(jobs, pool.map(run, jobs.values())))
    print(check_state("default", results.pop("reload")[0]))
    for name, (a, back) in results.items():
        print(check_state(name, a))
        print(check_state("default", back), "(after", name + ")")
    print("OK")


if __name__ == "__main__":
    main()
