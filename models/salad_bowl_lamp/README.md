# Salad-bowl pendant lamp

SolidCraft port of the Build123D `salad_bowl_lamp`. A 201 mm stainless salad bowl is hung upside down from a flex, and a printed grille of concentric rings on a four-arm cross drops into its mouth. The grille is held by an exact taper seat and, optionally, disc magnets. The native `.solidcraft` files are authoritative; STL/STEP in `exports/salad_bowl_lamp/` are untracked deliverables.

| File | Role |
| --- | --- |
| `salad_bowl_lamp_shade.solidcraft` | The printed grille (rings, hub, 4 arms, outer band with notch and optional magnet pockets). |
| `salad_bowl_lamp_fit_test.solidcraft` | The outer band alone (about 29 g). **Print it first.** Same band construction as the shade. Default `magnet_count` is 8 in the export. |
| `salad_bowl_lamp_bowl_reference.solidcraft` | The bought bowl as a spherical-cap mock, in lamp pose. **Not printed.** It is a reference for fit checks and previews, and has no bulge or hole. It is exported as STEP only. |
| `check.py` | Read-only checks of the saved designs: defaults, STL volumes, and with `--walk` every parameter endpoint. |

## Driving parameters (all live in the native design)

| Parameter | Default | Range | Meaning |
| --- | --- | --- | --- |
| `bowl_d` | 201 mm | 180–230 | Bowl mouth diameter as measured. |
| `bowl_h` | 95 mm | 80–100, and below `bowl_d/2` | Bowl depth. With `bowl_d` it fixes the spherical-cap radius (100.66 mm). |
| `bowl_wall` | 0.8 mm | 0.5–1.5 | Steel thickness. The band's seat is the inside sphere, so it follows this. |
| `bead_w` | 4 mm | 2–5 | Width of the bulge just inside the mouth. |
| `bead_h` | 1 mm | 0.5–2 | Bulge height. Notch depth is `bead_h` plus 0.3 mm. |
| `band_h` | 22.4 mm | 16–30 | Height of the band, rings and arms. |
| `wall` | 2 mm | 2–3 | Wall of the rings, arms and band. It grows automatically to fit the magnet backing and the notch skirt (`wall_e`). |
| `rim_inset` | 0 mm | 0–3 | Reveal: how far the underside sits above the rim plane. |
| `magnet_d` | 5 mm | 4–8 | Disc magnet diameter. The pocket is 0.3 mm oversize on the diameter. |
| `magnet_t` | 1 mm | 0.5–1.5 | Magnet thickness, equal to pocket depth. |
| `magnet_count` | 0 (shade), 8 (fit test export) | 0–24 | Whole number of pockets. 0 parks the pocket tool; the "cut removes no material" warning is expected then. |
| `eye_d` | 55 mm | 40–80 | Centre eye (lampholder clearance). Shade only. |
| `ring_count` | 5 | 3–8 | Number of circles including band and hub. Ring diameters re-space from `eye_d` and the band. Shade only. |

The fit test has the first eleven only. Derived values (`bowl_r` = 100.659 mm, `r_in`, `notch`, `notch_top` = 4.5 mm, `wall_e`, ring radii, gap 15.55 mm) are named parameters too and follow the drivers.

## Interfaces and geometry

- **Taper seat.** The band's outer face is the bowl's inner sphere with no clearance, so the part seats itself and the magnets sit on bare steel. Outer radius at the underside is 99.20 mm. The inner face is the same sphere `wall` smaller, so the pockets bored along sphere radii meet the back face square. This face stays square on purpose, as it is the sealing/seating land.
- **Bulge-relief notch.** The lowest 5.8 mm of the band's outer face is cut back 1.3 mm (`bead_h` + 0.3 mm), at full depth over the 4 mm bulge plus 0.5 mm margin, then ramped at 45° onto the sphere. The ramp keeps the print support-free. The 0.70 mm skirt below the notch has a small 0.23 mm chamfer. The notch is cut into the envelope, so the arms are notched with it. `bead_h = 0` removes it. It assumes the bulge is a lump, not a closed ring.
- **Magnet pockets.** Teardrop (pointed up, so no sagging bridge), 0.3 mm oversize on the diameter, mid-band at 11.2 mm, bored along sphere radii, 1.0 mm backing at default.
- **Cross.** Four arms end half a millimetre inside the hub wall, so the eye stays a clean circle.
- **Print pose.** The underside is on z = 0 and Z+ is the build direction, with no supports and no rafts. The band narrows as it rises, so every layer sits inside the one below. Assembly pose and print pose are identical (the lamp is inverted, rim plane at the bottom).
- **Material.** White **PLA**, as in the source. This deviates from the repo's PETG default. Nothing flexes or carries load beyond the magnets, and PLA's dimensional tightness suits the pocket allowance. Use a brim, a 0.4 mm nozzle, 0.2 mm layers, and mostly perimeters.
- **Tolerances.** Magnet pocket +0.3 mm diametral (FREE in PLA). Notch clearance 0.3 mm radial, which is deliberate because the bulge is hand-measured on a spun bowl. The measurements are untested on a physical print. Test the bowl with a fridge magnet first, because 18/10 stainless may not hold magnets.

## Verification (headless `solidcraft-cli`, independent sessions on the saved files)

Measured with `python3 models/salad_bowl_lamp/check.py --walk`, which gave 139 ok and 0 failures.

| State | SolidCraft volume (mm³) | Build123D source (mm³) |
| --- | --- | --- |
| shade, `magnet_count=0` | within 0.1 % | 94876.0 |
| shade, `magnet_count=8` | within 0.1 % | 94676.2 |
| fit test, 8 magnets | within 0.1 % | 23227.6 |

- **Bounding boxes.** The bbox is z 0 to 22.4 and outer radius 99.20 mm for all three printed variants. The bowl reference has a 201.00 mm mouth.
- **State.** Every state checked has no timeline errors or warnings (apart from the expected parked-pocket warning at `magnet_count = 0`), all sketches at dof 0 and solved, one body and one shell.
- **Range endpoints.** Every driving parameter was walked low, high and back to the default. Each endpoint volume was compared with the Build123D source and agrees within 0.7 %. The worst observed is 0.58 % (fit test, `bowl_h = 80`).
- **STL exports.** The STL tessellated volumes are 0.2–0.4 % under the saved designs, which is expected chord error for curved faces.

## Deviations from the source

- The kernel and the skirt chamfer construction differ, so agreement is to a fraction of a percent and not exact. The source's own edge treatment (0.23 mm skirt chamfer, 45° notch ramp) is kept and nothing is added.
- The bowl reference is a simplified spherical cap, not a model of the real bowl. It has no bulge and no 42 mm drilled hole, and it is for fit visualisation only.
- The source's slider clamping (`Lamp.of`) is replaced by documented parameter ranges plus the derived `wall_e` expression. Out-of-range combinations are not clamped automatically, so stay within the ranges above.
- The source's hardware notes still apply: an E27 holder, a bulb that fits inside the dome, and the fit test printed before the shade.
