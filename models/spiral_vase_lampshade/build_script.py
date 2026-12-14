#!/usr/bin/env python3
"""Generator: writes the SolidCraft command script that CREATES the native shade.

    python3 models/spiral_vase_lampshade/build_script.py --out build.json
    solidcraft-cli run build.json --save spiral_vase_lampshade.solidcraft

It creates a design from scratch; it does not edit one. The saved
`spiral_vase_lampshade.solidcraft` is the authoritative source -- change the
shade through its parameters there, not by editing this file, and do not
regenerate over it unless the construction itself (section count, sampling)
must change. The generator exists because the body is 50 near-identical lofted
sections, each a pair of 144-point fit splines, which is tedious and
error-prone to type by hand. Defaults (49 intervals, 144 facets) are what the
saved design was built with.

Everything geometric in the emitted script is an expression over the 14 driving
parameters (the source's sliders), so the native design stays parametric: the
section heights, the silhouette, the wave field and the in-plane wall offset are
re-evaluated by SolidCraft whenever a parameter changes. Only the normalised
height fraction t_i = i/N of each section is a literal, which is the loft's
construction resolution (as `z_sections` is in the source).

The field is the source's `wave.outer_radius`:

    r(theta, t) = R(t) * (1 + a(t) * cos(lobes * (theta + 360 deg * twist_turns * t)))
    a(t)        = wave_depth * fade(t) * ((1 - pinch) + pinch * cos(360 deg * wave_cycles * t + env_phase))

and the inner wall is the source's `wave.inner_point`: the outer section curve
offset by `wall` along its in-plane normal, written in closed form so both curves
of a section are sampled at the same angles.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

# name, expression, unit, comment, favourite
PARAMS = [
    ("base_dia", "83 mm", "mm", "Base register diameter (interface to JH's base). Range 70-100 mm checked; source slider 40-300.", True),
    ("max_dia", "115.5 mm", "mm", "Wave-free profile at its widest. Range 90-140 mm checked; source slider 40-400.", True),
    ("mouth_dia", "84 mm", "mm", "Wave-free profile at the mouth. Range 60-110 mm checked; source slider 20-400.", True),
    ("height", "185.8 mm", "mm", "Overall height, bed to mouth. Range 140-240 mm checked; source slider 60-400.", True),
    ("bulge_at", "0.477", "", "Widest point as a fraction of body height. Range 0.3-0.7 checked; source slider 0.15-0.85.", True),
    ("lobes", "6", "", "Crests round the section, whole number. Range 4-8 checked; source slider 2-16.", True),
    ("wave_depth", "0.44", "", "Crest height as a fraction of the local radius. Range 0-0.45; keep crest_margin >= 0.", True),
    ("twist_turns", "-0.19", "", "Turns of the wave pattern over the body. Range -0.5..0.5 checked; source slider -1..1.", True),
    ("wave_cycles", "1", "", "Times the wave depth breathes up the body. Range 0-2 checked; source slider 0-8.", True),
    ("pinch", "1", "", "0 = constant-depth flute, 1 = lobes pinch to nothing and invert. Range 0-1.", True),
    ("env_phase", "-90 deg", "deg", "Where the envelope nodes sit (-90 deg puts a node at the collar). Range -180..180 deg.", True),
    ("wall", "0.8 mm", "mm", "Shell thickness, in the plane of each section (what a vase-mode perimeter follows). Range 0.6-1.6 mm checked.", True),
    ("collar_h", "6.5 mm", "mm", "Base collar height. Range 4-12 mm checked.", True),
    ("collar_wall", "2.4 mm", "mm", "Base collar wall, >= wall and <= base_dia/4. Range 1.6-4 mm checked.", True),
    # derived / fixed construction values
    ("fade_in", "0.1", "", "Fixed (not a slider): fraction of the body over which the waves fade in, so the body leaves the collar as a true circle.", False),
    ("body_h", "height - collar_h", "mm", "Derived: height of the wavy body above the collar.", False),
    ("ch", "min(0.4 mm, collar_wall / 4, collar_h / 3)", "mm", "Derived: elephant's-foot chamfer on both bottom edges of the collar.", False),
    ("z_hold", "0.7 * collar_h", "mm", "Derived: top of the full-thickness collar; above it the bore opens to the shell wall.", False),
    ("r_bore", "base_dia / 2 - collar_wall", "mm", "Derived: collar bore radius.", False),
    ("crest_margin",
     "0.5 * min(base_dia, max_dia, mouth_dia) / 2 * (1 + wave_depth)^2 / (1 + wave_depth + wave_depth * lobes^2) - wall",
     "mm",
     "Derived check (source Shade.of clamp): half the tightest crest's curvature radius minus the wall. Must stay >= 0 or the inner offset can cross itself.",
     False),
]


def ss(u: str) -> str:
    """Raised-cosine smoothstep of a unitless expression already clamped to [0, 1]."""
    return f"(1 - cos(180 * {u})) / 2"


def clamp01(u: str) -> str:
    return f"min(max({u}, 0), 1)"


def section_params(i: int, t: float) -> list[tuple]:
    tt = f"{t:.10g}"
    sil = (
        f"base_dia / 2 + (max_dia - base_dia) / 2 * {ss(clamp01(f'{tt} / bulge_at'))}"
        f" + (mouth_dia - max_dia) / 2 * {ss(clamp01(f'({tt} - bulge_at) / (1 - bulge_at)'))}"
    )
    amp = (
        f"wave_depth * {ss(clamp01(f'{tt} / fade_in'))}"
        f" * ((1 - pinch) + pinch * cos(360 * wave_cycles * {tt} + env_phase))"
    )
    return [
        (f"sR{i:02d}", sil, "mm", f"Derived: wave-free radius of body section {i} (t = {tt}).", False),
        (f"sA{i:02d}", amp, "", f"Derived: signed relative wave amplitude of body section {i} (t = {tt}).", False),
    ]


def section_points(i: int, t: float, facets: int) -> tuple[list, list]:
    """Outer and inner sample points of body section i, as expression pairs.

    Both curves are sampled at the same `facets` angles (as the source does), so
    every section of the loft has the same number of spline spans and span k of
    one section always faces span k of the next.
    """
    tt = f"{t:.10g}"
    r = f"sR{i:02d}"
    a = f"sA{i:02d}"
    outer, inner = [], []
    for j in range(facets):
        th = f"{360 * j / facets:.10g}"
        ang = f"lobes * ({th} + 360 * twist_turns * {tt})"
        u = f"(1 + {a} * cos({ang}))"
        v = f"(-{a} * lobes * sin({ang}))"
        n = f"sqrt({u}^2 + {v}^2)"
        outer.append([f"{r} * {u} * cos({th})", f"{r} * {u} * sin({th})"])
        inner.append([
            f"{r} * {u} * cos({th}) - wall * ({v} * sin({th}) + {u} * cos({th})) / {n}",
            f"{r} * {u} * sin({th}) + wall * ({v} * cos({th}) - {u} * sin({th})) / {n}",
        ])
    return outer, inner


def build(n_sections: int, facets: int, join: bool = True) -> list[dict]:
    cmds: list[dict] = []

    # Fit-point splines, not sketch.equation_curve: equation curves pick their own
    # point count per section, which gives the loft mismatched section curves
    # (478 faces at 5 sections) and a boolean the kernel refuses ("Bad
    # CurveCusp") when the body is joined to the collar. Equal-count fit splines
    # sampled at the same angles loft and join cleanly.
    def cmd(command: str, **params) -> None:
        cmds.append({"command": command, "params": params})

    ts = [i / n_sections for i in range(n_sections + 1)]
    for name, expr, unit, comment, fav in PARAMS + [p for i, t in enumerate(ts) for p in section_params(i, t)]:
        cmd("parameters.add", name=name, expression=expr, unit=unit, comment=comment, favorite=fav)

    # Collar: one revolved profile, exact circles, both bottom edges chamfered.
    # Sketch on YZ: sketch x = world Y (radius), sketch y = world Z.
    cmd("sketch.create", plane="YZ", name="CollarProfile")
    cmd(
        "sketch.line",
        points=[
            ["r_bore + ch", "0"],
            ["base_dia / 2 - ch", "0"],
            ["base_dia / 2", "ch"],
            ["base_dia / 2", "collar_h"],
            ["base_dia / 2 - wall", "collar_h"],
            ["r_bore", "z_hold"],
            ["r_bore", "ch"],
        ],
        closed=True,
    )
    cmd("sketch.finish")
    cmd("solid.revolve", sketch="CollarProfile", axis="Z", name="Collar", body_name="Shade")

    # Body: one annular section per t_i, outer field curve + in-plane inner offset.
    for i, t in enumerate(ts):
        outer, inner = section_points(i, t, facets)
        cmd("sketch.create", plane="XY", offset=f"collar_h + body_h * {t:.10g}", name=f"Section{i:02d}")
        cmd("sketch.spline.fit_point", points=outer, periodic=True)
        cmd("sketch.spline.fit_point", points=inner, periodic=True)
        cmd("sketch.finish")
    cmd(
        "solid.loft",
        sections=[{"sketch": f"Section{i:02d}", "profiles": [{"loops": [{"curves": ["s1"], "outer": True}, {"curves": ["s2"]}]}]} for i in range(len(ts))],
        **({"operation": "join", "targets": ["Shade"]} if join else {"operation": "new", "body_name": "BodyLoft"}),
        name="Body",
    )
    # 51 section/profile sketches would clutter the view; they stay editable.
    cmd("browser.visibility", visible=False, folder="sketches")
    return cmds


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sections", type=int, default=49, help="body intervals N (N+1 sections, at most 49)")
    ap.add_argument("--facets", type=int, default=144, help="sample points round each section curve")
    ap.add_argument("--no-join", action="store_true", help="loft as a separate body (diagnostics)")
    ap.add_argument("--out", type=Path, default=Path("build.json"))
    args = ap.parse_args()
    if not 2 <= args.sections <= 49:
        raise SystemExit("solid.loft takes 2..50 sections: --sections must be 2..49")
    args.out.write_text(json.dumps({"commands": build(args.sections, args.facets, not args.no_join)}, indent=1))
    print(f"wrote {args.out} ({args.sections + 1} body sections)")


if __name__ == "__main__":
    main()
