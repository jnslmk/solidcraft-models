# Spiral vase lampshade, "waves"

`spiral_vase_lampshade.solidcraft` is the editable, authoritative native design.
It is a 185.8 mm vase-mode lampshade on an 83 mm collar. Six petals twist up an
ovoid body, pinch to nothing at half height and come back inverted. The shell is
0.8 mm thick and prints as one spiralised perimeter, with no supports and no seam.

It is ported from the build123d model
`build123d-models/models/spiral_vase_lampshade` (`config.py`, `wave.py`,
`__init__.py`). That model is after JH's "Waves" Designer Lamp (Printables
1261597, CC-BY). Only the shade is reproduced: there is no base, thread or LED
mount.

## How it is built (native timeline)

1. **Parameters**: 14 favourite drivers (the source's sliders), the fixed `fade_in`,
   and derived `body_h`, `ch`, `z_hold`, `r_bore` and `crest_margin`. Each
   of the 50 body sections also has two derived parameters, `sRii` (wave-free
   radius) and `sAii` (signed wave amplitude). Both are expressions over the
   drivers at the section's height fraction `t = i/49`.
2. **`Collar`**: a revolve of a closed 7-line profile (`CollarProfile`, YZ plane,
   every vertex an expression). It is an exact 83 mm register, 6.5 mm tall and 2.4 mm
   thick. The bore is held for 70 % of the height and then opens to the shell
   wall. Both bottom edges have the 0.4 mm elephant's-foot chamfer.
3. **`Section00` to `Section49`**: XY sketches at `collar_h + body_h * t`. Each
   holds two periodic 144-point fit splines:
   - the outer curve of the source field
     `r = R(t) (1 + a(t) cos(lobes (θ + 360° twist_turns t)))`;
   - its in-plane inward normal offset by `wall`, in closed form.

   Every fit point is an expression, so all sections follow the parameters.
   Every sketch is at dof 0.
4. **`Body`**: one `solid.loft` through the 50 annular sections, joined to `Collar`.
   The result is a single closed body.

`build_script.py` is the generator that **creates** this design from scratch. It
does not edit an existing design. It exists because the 50 × 288 point expressions
cannot reasonably be typed by hand. Do not regenerate over the saved design to
change sizes; edit its parameters instead. Regenerate only to change the
construction resolution.

### Routes tried

| Route | Result |
|---|---|
| `sketch.equation_curve` sections (formula per curve, compact) | Each section chooses its own point count. That gives mismatched loft sections (478 faces at 5 sections). The join to the collar is refused by the kernel ("Bad CurveCusp"), and the build is slow (3 min 45 s at 5 sections). Rejected. |
| Outer loft + `solid.shell` | Its wall is normal to the 3D surface, not in-plane like the source's. Not built. |
| **Fit-point spline sections, equal count and angles, smooth loft + join** | Clean, single body, no warnings. **Chosen.** |

`solid.loft` takes at most 50 sections. The port therefore uses 49 body intervals
where the source uses 80. SolidCraft's loft is a smooth interpolating loft, while
the source uses a ruled loft. The smooth loft follows the field more closely
than the source's ruled loft does (see below) and shows no horizontal banding.

## Comparison with the source

The reference is built from the source's `create_shade(DEFAULT)` and is kept in
`.codex-tmp/spiral_vase_lampshade/`.

| Quantity | Source (build123d) | Port | Δ |
|---|---:|---:|---:|
| Volume, mesh-integrated STL | 73 283 mm³ | 73 271 mm³ (exported STL) / 73 310 mm³ (B-rep) | −0.02 % (STL vs ref STL), +0.04 % (B-rep vs ref STL) |
| Volume, independent field integral¹ | 73 321 mm³ | 73 310 mm³ | −0.015 % |
| Bounding box | ±70.996 × ±74.552 × 0–185.8 | ±71.000 × ±74.564 × 0–185.8 (STL ±70.998 × ±74.563) | ≤ 0.012 mm |
| Outer surface vs field, 11 sections, max | 0.04–0.24 mm | 0.02–0.09 mm | port closer |
| Outer port vs source at same z, rms / max | — | 0.005–0.051 / ≤ 0.215 mm | |
| In-plane wall (sliced, z 10–185 mm) | 0.73–0.91 mm | 0.77–0.84 mm | nominal 0.8 |
| Collar wall at z = 3 mm | 2.39–2.41 mm | 2.39–2.41 mm | |
| Max outer overhang from vertical | 49.0° (p99.9) | 51.0° (max) | budget 56.3° |
| Max inner overhang | 43.8° (p99.9) | 45.3° | |

¹ The field integral uses the source's own `wave.outer_point` and `wave.inner_point`
with 1440 angles × 801 heights, plus the collar computed by Pappus's theorem.

**The source's stated volume is wrong.** OpenCASCADE reports 102 362 mm³ for the
source's ruled-loft B-rep, and the source README's "~98 cm³ ≈ 124 g" follows from
that figure. Three independent values disagree with it: the source's own STL
(73 283 mm³), the field integral (73 321 mm³) and this port (73 310 mm³). The
real part is about **73.3 cm³, about 93 g of PETG**.

## Driving parameters

All 14 are favourites. The checked ranges were walked **together**: all at the low
end in one state, all at the high end in another, plus `wave_depth = 0`, and
back to the default each time. Each state was compared with an independent
field-integral volume and bounding box.

| Parameter | Default | Checked range | Meaning |
|---|---:|---:|---|
| `base_dia` | 83 mm | 70–100 mm | Collar register (interface to JH's base) |
| `max_dia` | 115.5 mm | 90–140 mm | Wave-free profile at its widest |
| `mouth_dia` | 84 mm | 60–110 mm | Wave-free profile at the mouth |
| `height` | 185.8 mm | 140–240 mm | Bed to mouth |
| `bulge_at` | 0.477 | 0.3–0.7 | Widest point, fraction of body height |
| `lobes` | 6 | 4–8, whole number | Crests around the section |
| `wave_depth` | 0.44 | 0–0.45 | Crest height, fraction of local radius |
| `twist_turns` | −0.19 | −0.5…0.5 | Turns of the pattern over the body |
| `wave_cycles` | 1 | 0–2 | Times the depth breathes up the body |
| `pinch` | 1 | 0–1 | 0 = constant flute, 1 = lobes pinch and invert |
| `env_phase` | −90° | −180…180° | Envelope phase (the source's −π/2 rad) |
| `wall` | 0.8 mm | 0.6–1.6 mm | In-plane shell wall (what vase mode prints) |
| `collar_h` | 6.5 mm | 4–12 mm | Collar height |
| `collar_wall` | 2.4 mm | 1.6–4 mm | Collar wall, ≥ `wall`, ≤ `base_dia/4` |

- **`crest_margin`** (derived, default 1.69 mm) must stay **≥ 0**. It is the source's
  `Shade.of` clamp: half the tightest crest's curvature radius minus `wall`. A
  negative value means the inner offset can cross itself. SolidCraft cannot clamp
  parameters the way `Shade.of` does, so check this value after changing `lobes`,
  `wave_depth`, `wall` or the diameters.
- **`lobes` must be a whole number.** A fractional value breaks the periodic section
  curves.
- **`fade_in`** (0.1) is fixed, as in the source. It is what makes the body leave
  the collar as a true 83 mm circle.
- Each parameter change rebuilds 50 sections, a loft and a join. That takes about
  1.5–4 min, depending on machine load.

## Interfaces, tolerances and print

- **Collar register.** 83.0 mm OD exact (revolved circle). The bore is 78.2 mm. The collar is a
  flat-bottomed foot with no thread. To use it on JH's base, glue it into their
  `Lampshade-Attachment`, or use it as an 83 mm locating spigot. The fit against
  the real base is **not print-tested**.
- **Print pose.** The design is already in print pose: collar on the bed at z = 0, mouth up (Z+). It
  cannot print the other way round.
- **Slicer.** Use spiral vase mode, a 0.4 mm nozzle and 0.2 mm layers. Set the
  **external perimeter width to 0.6 mm**, solid bottom layers to **33** (the
  6.5 mm collar becomes a foot) and infill to 0. Material is PETG by default;
  PLA also works. Print in a translucent or white material.
- **Overhang.** The overhang limit is `atan(0.6/2/0.2)` = 56.3°. The port leans at
  most 51.0° outward and 45.3° inward.
- **Wall.** The 0.8 mm wall is measured in the section plane, which is what the
  slicer's single perimeter follows. Measured normal to the leaning surface, the
  wall is about 0.8 × cos(lean), down to about 0.5 mm at the steepest band. This
  is the same as in the source.
- **FDM edge finishing.** The collar's two bottom edges carry 0.4 mm chamfers
  (elephant's foot, capped at `collar_wall/4`). The part has no vertical corners.
  - The mouth rim stays square. It is a single 0.6–0.8 mm vase-mode bead, so a
    chamfer would be smaller than one extrusion and cannot be printed.
  - The collar-to-shell step on the inside is a 39° self-supporting cone.
  - On the outside, the body leaves the collar tangentially, so there is no edge
    there.

## Known limits and deviations

- The loft resolution is 49 intervals (the source has 80), fixed by `solid.loft`'s
  50-section limit. Section heights are fractions of `body_h`, so they scale with
  the parameters. The section count cannot be changed without regenerating.
- The surface is the source's field, not JH's mesh. The source itself is a 4.45 mm
  rms parametric approximation of JH's lamp; see its README.
- The in-plane wall was measured by slicing the exported mesh at 180 points per
  section. The method resolves about ±0.05 mm.
- Check combinations outside the checked ranges with `crest_margin` and a rebuild
  before printing. Only the two corner states and the default were verified; not
  every single-parameter endpoint was run on its own.
- No physical print has been made. The fit on the base, translucency and print time
  are untested.

## Checks

Run `python3 models/spiral_vase_lampshade/check.py --walk`. It is read-only and
uses independent `solidcraft-cli` sessions. It reloads the saved design, then
asserts dof 0 for every sketch, no timeline error or warning, one closed single-shell
body, `crest_margin ≥ 0`, and volume and bounding box against the field integrals
for the default and the three walk states. After each state it returns to the
default and checks again.

Re-verified in the final pass: the saved design reloads in an independent `solidcraft-cli`
session with the default and all three walk states passing (default −0.015 %; s1 +0.001 %;
s2 −0.142 % with `crest_margin` 0.138; s3 0.000 %). The radial-ray wall in the exported STL at
z = 100 mm is 0.82 median / 0.85 max, same as the source STL (0.82 / 0.91); at z = 30 and 170 the
lean makes radial cuts thicker than the 0.8 mm in-plane wall, identically in both meshes.
The checker handles the CLI's bare-list JSON output (fixed in this pass).

Exports, not tracked, are written to `exports/spiral_vase_lampshade/`:
`spiral_vase_lampshade.stl` (fine quality) and `.step`.
