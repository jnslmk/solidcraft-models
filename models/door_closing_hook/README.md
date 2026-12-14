# Door closing hook

Flat L-shaped hook plate, 10 mm thick, with one mounting hole. `door_closing_hook.solidcraft` is the authoritative editable design.

This model was first built as a 3 mm plate recreated from a photographed paper template on a cutting mat (it was called `photo_l_plate`). The current version is 10 mm thick and has a hole, a small ramp and rounded outer corners. The original photo-derived dimensions are approximate, not measured mating dimensions: confirm them on the real door before relying on a close fit.

## Shape

| Feature | Value |
|---|---|
| Overall size | 50 × 85 × 10 mm (X × Y × Z), centred on the origin in XY, lower face at Z = 0 |
| Arm width | 17 mm, both arms |
| Outer elbow | 5 mm clipped corner at 45° |
| Inner elbow | 5 mm radius |
| Outer corners | 2 mm radius on the four outer corners of the arm ends |
| Mounting hole | Ø 4 mm, through the plate, in the long arm at X = −16 mm, Y = −32.5 mm |
| Hole chamfer | 1 mm × 45° on the top rim of the hole |
| Ramp | The top of the short arm falls by 1 mm (10 mm to 9 mm) towards its free end |

Volume 19 656.4 mm³ (SolidCraft measure, 2026-12-14).

## Editable parameters

Open the Parameters table in SolidCraft. Lengths are in mm.

| Parameter | Value | Meaning |
|---|---:|---|
| `width` | 50 | Overall short-arm extent |
| `height` | 85 | Overall long-arm extent |
| `arm` | 17 | Common width of both arms |
| `thickness` | 10 | Extrusion along Z+ |
| `clip` | 5 | Equal setbacks of the outer 45° clip |
| `inside_radius` | 5 | Inner elbow radius |
| `d4` | 4 | Hole diameter |
| `d5` | 10 | Hole centre distance from the end of the long arm |
| `d8` | 1 | Ramp height |

## Printing

Material: PETG. Print broad face down, as modelled, Z+ up. No printer fit allowance is added and nothing has been print-tested.

STL: `exports/door_closing_hook/door_closing_hook.stl` (repository-root-relative, generated and untracked).
