# Lens cap

Editable source: [`lens_cap.solidcraft`](lens_cap.solidcraft).
Printable export: [`../../exports/lens_cap/lens_cap.stl`](../../exports/lens_cap/lens_cap.stl) (generated, untracked).

A push-on camera lens cap: a closed disc with a thin ring wall. It has no snap or thread. Friction holds it on the outside of the lens barrel, so the wall is deliberately thin and flexes onto the barrel. This is a native SolidCraft port of the build123d `lens_cap` model. At the defaults it matches the source exactly.

## Fit

`inner_dia` is the bore. Set it to the barrel's **measured outside diameter**. The model adds no clearance: an FDM bore prints a few tenths under nominal, and the thin wall takes up the rest. If a printed cap is too tight to push on, raise `inner_dia` by 0.2 mm at a time instead of thinning the wall. The default 51 mm bore and this no-clearance rule come from the source. Neither has been tested in a physical print.

| Interface (defaults) | mm |
|---|---:|
| Bore (`inner_dia`), no clearance | 51.0 |
| Outside diameter | 53.4 |
| Wall: 3 perimeters at a 0.4 mm nozzle | 1.2 |
| Overall height | 6.0 |
| Closed disc / bore depth | 1.2 / 4.8 |
| Bed-side chamfer (elephant-foot relief) | 0.6 |
| Mouth lead-in chamfers, bore and outside | 0.55 |

## Printing

The part is saved in print pose, ready to print in **PETG** with **no supports**. The body carries a PETG material at 1.27 g/cm³, so the solid weighs about 4.5 g. The closed face is down on the bed at z = 0 and the open mouth faces up (+Z). The disc is therefore a solid first layer, not a bridge across the cavity. The chamfer on the bed-side outer edge is elephant-foot relief. The 45° lead-in chamfers on the mouth, on both the bore and the outside, keep the rim from catching as the cap goes onto the barrel. They are capped at half the wall thickness, so the two chamfers never meet in a knife edge.

The bore wall and the concave floor corner stay square: the bore is the friction surface, and the floor corner is internal and does not touch the bed.

## Editable design

The timeline has no sketches. It consists of an outer `Cap blank` cylinder, a `Bore` cylinder cut from `top_eff` upward, a `Bed chamfer` and a `Mouth lead-in` chamfer (bore and outer mouth edges). All sizes are parameter expressions. The design imports no mesh or solid.

| Driving parameter | Default | Range (checked endpoints) |
|---|---:|---:|
| `inner_dia` | 51 | 20–100 |
| `wall_thickness` | 1.2 | 0.8–4 |
| `height` | 6 | 3–20 |
| `top_thickness` | 1.2 | 0.8–4 |
| `chamfer_size` | 0.6 | 0–2 |

These are the source website's slider ranges. SolidCraft does not enforce them. The derived parameters reproduce the source's `create()` clamps, so every combination inside the ranges builds a valid solid:

- `top_eff = min(top_thickness, height - 0.2 mm)`: the disc cannot fill the whole height.
- `outer_dia = inner_dia + 2 * wall_thickness`.
- `base_chamfer = min(chamfer_size, min(wall_thickness, height - top_eff) - 0.05 mm)`.
- `mouth_chamfer = min(chamfer_size, wall_thickness / 2 - 0.05 mm, height - top_eff - 0.05 mm)`.
- Both chamfers are floored at `min_chamfer = 0.01 mm` (fixed).

## Differences from the source

- **`chamfer_size = 0`.** SolidCraft refuses a zero-size chamfer: the feature errors, although the remaining geometry is correct. Expressions cannot drive suppression, so both chamfers are floored at 0.01 mm. With the source, `chamfer_size = 0` gives a cap with five square-edged faces. Here it gives eight faces with 0.01 mm bevels. The volume difference is 0.025 mm³, which is irrelevant for printing.
- There is no other deviation. The default geometry is identical to the source (see Verification).

## Verification

- **Against the source.** At the defaults, the saved design and the build123d `create()` both measure 3552.543 mm³ and 6089.746 mm² with an identical centre of mass. The exact STEP comparison (`compare_step.py`) gives a 0 mm³ symmetric difference. Both are 53.4 × 53.4 × 6 mm, z 0–6, with 8 faces.
- **Parameter walk.** `check.py` runs 18 states on the saved file in an independent `solidcraft-cli` session. It walks each parameter to both endpoints and back, then tests the clamp cases `height = 3, top_thickness = 4` and `wall_thickness = 4, chamfer_size = 2`, then restores the defaults. Each state must have a clean timeline with no errors or warnings, one solid shell with 8 faces, and a bbox centred at ±R with z from 0 to `height`. Each state's volume must match two independent values: an analytic Pappus volume to within 1e-5, and the frozen build123d volume for the same inputs to within 0.05 mm³.
- **STL.** The STL is exported from the saved file. It is one closed, consistently oriented, manifold shell with 12,864 triangles and a volume of 3551.31 mm³, within 0.04% of the native solid (chord error). Its rings confirm the bore at 51.000 mm, the outside at 53.400 mm and every chamfer level. No vertex lies inside the bore except on the bed disc and the cavity floor.

These are digital checks only. No physical print or fit test has been made. Run the read-only checks from the repository root:

```sh
timeout 10m python3 models/lens_cap/check.py
```

The checks need an installed `solidcraft-cli` and the Python standard library, and they reuse `models/led_profiles/export_stl.py` for STL validation. Re-export the STL after editing the design:

```sh
solidcraft-cli run --in models/lens_cap/lens_cap.solidcraft --out exports/lens_cap/lens_cap.stl
```
