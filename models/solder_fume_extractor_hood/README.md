# Solder fume extractor hood

A round pickup hood for a nominal 100 mm flexible hose and a LogiLink AA0184 microphone arm. The hood has a 160 mm clear inlet, a smooth taper to a 91 mm bore, and a side-entry mount outside the air passage. With the inlet facing down, the arm's stud runs horizontally into the mount. The overall size in print orientation is 193 × 166 × 82 mm.

## Fit and assembly

- Slide the hose over the 97 mm outside diameter spigot and secure it with a hose clamp sized to the actual hose. The straight clamp land is 28.8 mm long and the chamfer brings the tip to 94.6 mm diameter. These dimensions match the spigots on the [inline filter housing](../solder_fume_filter_housing/README.md).
- Screw the arm stud directly into the printed side thread by hand. The thread is centred 14 mm above the inlet plane and has a 1 mm entry chamfer and 22 mm of modeled thread length. The blind pilot extends 24 mm from the outer face. Check that the arm seats without bottoming or binding before attaching the hose.
- The printed thread targets a right-hand 3/8″-16 stud. It uses a 1.5875 mm pitch and a 60° profile, with a 10.0 mm root diameter for 0.475 mm of nominal diametral print allowance. LogiLink specifies a 3/8″ mount and a 1.5 kg load limit, and leaves pitch and projection unspecified. [LogiLink AA0184 datasheet](https://www.2direct.de/media/pdf/e7/34/b0/aa0184.pdf#page=3)
- Attach the hood to the arm before clamping the hose. Leave a slack loop and support the rest of the hose independently so its weight and spring force stay off the arm. Check that the adjusted joints hold position with the hose attached.

## Print

Print one part in PETG with the inlet down and the spigot up, as modeled. Use 0.16 mm layers for the thread. The mount has a 1 mm chamfer along its exposed top edges, and the spigot has a 0.5 mm chamfer at the inside lip. The mouth and mount share a flat bed plane with 0.4 mm relief on the outside edge. The inner inlet edge stays square to preserve the full opening and the rim thickness.

[Editable SolidCraft design](extractor_hood.solidcraft) · [Print STL](../../exports/solder_fume_extractor_hood/extractor_hood.stl)

## Adjustable dimensions

| Parameter | Default | Checked range | Purpose |
| --- | ---: | ---: | --- |
| `inlet_diameter` | 160 mm | 150–166 mm | Clear inlet and corresponding mount position. |
| `taper_height` | 48 mm | 44–56 mm | Transition length between the inlet and the hose spigot. |

The saved design reloads as one closed solid with two fully constrained sketches. Both adjustable dimensions passed endpoint rebuilds with the modeled thread. The meshed thread pitch measures 1.588 mm. The mesher reported narrow triangles at thread transitions, and the exported STL passed the watertightness and dimension checks. OrcaSlicer sliced it on the Centauri Carbon at 0.16 mm with supports disabled and no warnings. Estimated filament use is 107 g of PETG. Physical fit, loaded arm stability, and fume capture remain untested.
