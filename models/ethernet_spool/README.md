# Parametric Ethernet cable spool

Open `spool.sc` in SolidCraft. The file contains the base, middle divider, twist-lock cover and loose retaining clip. The model was built in SolidCraft 0.70.0 from sketches, extrusions, revolutions, patterns and edge features. It has no mesh dependencies.

The dimensions come from [AlexMu’s 20 m cable spool](https://www.printables.com/model/27496-cable-spool-ethernet-cable/files), listed as Creative Commons Public Domain. The new surfaces are analytic reconstructions. The feed ramp, lug ends, keyway clearances and small transitions differ locally from the tessellated reference. Cable capacity depends on cable diameter and winding.

## Editing the model

Use the starred entries in **Parameters**. Dimensions are in millimetres. Ranges were checked one at a time with the other inputs at default. The other parameters are formulas that connect the parts. Keep the four lock stations and their angular spacing fixed.

| Input | Default | Tested range | Controls |
| --- | ---: | ---: | --- |
| FlangeDia | 180 | 160–210 | All three plates and the clip’s outer curvature |
| Plate | 2 | 1.9–2.4 | Plate thickness, bevels, locking lands and clip opening |
| Bay | 7.2 | 6–10 | Clear height on each side of the divider |
| Rim | 10 | 9–12 | Rim width and clip reach |
| Spokes | 6 | 5–8, integers | Window count and angular spacing on every plate |
| Spoke | 10 | 9–12 | Spoke width |
| WebRadius | 32.5 | 31–35 | Inner edge of the windows |
| Round | 5 | 4–6 | Window corner radius |
| Hub | 24 | 23–26 | Drum radius, cable passages and mating bores |
| Lug | 1 | 0.9–1.2 | Radial key projection and ramp height |
| Fit | 0.05 | 0.05–0.30 | Radial clearance on the divider and cover |
| ClipWall | 1.6 | 1.5–2 | Spring arm thickness |
| ClipLength | 24 | 21–27 | Span along the rim |
| ClipBore | 6 | 5–7 | Hole through the back of the clip |

For example, set **FlangeDia** to 160, **Bay** to 10 and **Spokes** to 8. The divider moves to Z 12, the cover to Z 24.005 and the clip opening grows to 26 mm. Diameter changes alone leave the hub size unchanged.

## Twist lock

The base is grounded. The divider sits at `Seat = Plate + Bay`. The cover sits at `2 × Seat + Fit / 10`, a small axial offset within the available play. The clip is parked beside the assembly. At default the clip spans 20.4 mm internally and the hub is 20.4 mm tall.

With the hub up, slide the keyed divider down to the shoulder. Keep the cover’s print face down. Start with the cover 36° counterclockwise from the saved pose, align the four openings with the lugs, then lower the cover and turn clockwise to the stop. Reverse to remove. Drive **Twist lock** in SolidCraft from 0° (locked) to 36° (release). The joint models rotation while seated. Lifting the cover is a separate physical action.

## Printing

Use the four individual STLs at 100% in their exported orientations, flat at Z 0 with +Z up. PETG is assumed. The saved design shows the stacked assembly. For new exports, isolate each body and lower it to the bed without rotating it.

The original 0.05 mm radial clearance is tight for FDM. Print the three 64 mm hub samples first. The divider should seat, the cover should turn without forcing and resist a straight pull until released. If it binds, increase **Fit** and re-export the mating parts. Check the physical fit again after changing dimensions. The nominal assembly and clip have not been printed or load-tested.

## Verification

The default design has 63 timeline features, including 22 fully constrained sketches. Reload checks found four closed bodies and no feature warnings, errors or joint conflicts. The joint was driven to 0°, 18°, 36° and back to 0°. Each of the 14 driving inputs was checked at both listed endpoints and returned to default.

Each full-size print mesh is a single watertight volume. The collision check sampled 101 poses per insertion, ending 0.001 mm above the divider shoulder, and 361 cover positions through 36°. The closest sampled gaps on the exported cover were 0.045 mm during entry and 0.005 mm while turning. A 0.1 mm lift when locked and 1° clockwise overtravel each intersected the base.

The largest sampled vertex-to-surface distances in either direction between the print meshes and the original STLs were 0.459 mm on the base, 0.276 mm on the cover, 0.221 mm on the divider and 0.005 mm on the clip. These are sample comparisons, not manufacturing tolerances. The largest difference occurs at a lug transition.
