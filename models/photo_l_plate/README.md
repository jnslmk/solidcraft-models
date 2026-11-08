# Photo L plate

Flat L-shaped plate recreated from the supplied paper template on a centimetre cutting mat. `photo_l_plate.solidcraft` is the authoritative editable design. No mounting holes were visible, so none were added.

Thickness is specified by the user; all other dimensions are approximate photo-derived values, not measured mating dimensions. Confirm them against the original before relying on a close fit. The paper's slightly irregular edges are represented by straight perpendicular arms, a clipped outer elbow and a circular inner elbow.

## Editable parameters

Open the Parameters table in SolidCraft; the six driving parameters are favourites. Lengths are in mm.

| Parameter | Default | Checked range | Meaning |
|---|---:|---:|---|
| `width` | 50 | 40–70 | Overall short-arm extent |
| `height` | 85 | 70–120 | Overall long-arm extent |
| `arm` | 17 | 12–22 | Common width of both arms |
| `thickness` | 3 | 2–6 | Extrusion along Z+ |
| `clip` | 5 | 2–8 | Equal setbacks of the outer 45° clip |
| `inside_radius` | 5 | 2–8 | Inner elbow radius |

The sketch's points use parameter expressions and are fully constrained. The rounded elbow is a separate native fillet feature. The XY bounding rectangle is centred on the origin; the lower face is at Z=0. No fixed mating interface or printed clearance has been established.

## Printing

Material: PETG, nominal density 1.27 g/cm³. Print broad face down, as modeled, Z+ up. No support is needed for this flat outline. No print-fit allowance is added; actual accuracy depends on printer calibration, material shrinkage and first-layer expansion.

STL deliverable: `exports/photo_l_plate/photo_l_plate.stl` (repository-root-relative, generated/untracked).

## Verification

Verified with SolidCraft CLI 0.26.1 in an isolated headless session; no desktop document was replaced.

- Single closed solid, bounds 50 × 85 × 3 mm; fully constrained sketch and no timeline errors or warnings.
- Each driving parameter walked individually through both range endpoints and back to default. At every state, bounds and volume matched the independent expression below (volume relative tolerance 0.01%, bounds tolerance 0.00001 mm).
- Top and isometric views inspected for the clipped outer corner, rounded inner elbow and constant thickness.
- Native design saved and reopened; geometry and timeline checked again.
- Exported binary STL: 142 triangles, bounds 50 × 85 × 3 mm, enclosed volume 5996.6903 mm³. Native solid volume 5996.6057 mm³; analytic expectation 5996.5951 mm³. STL volume differs from analytic volume by less than 0.002%.

Independent expected volume:

`(arm * (height + width - arm) - clip^2 / 2 + inside_radius^2 * (1 - pi / 4)) * thickness`

These numerical checks validate the CAD and export, not the accuracy of dimensions inferred from the photograph or physical printed fit.
