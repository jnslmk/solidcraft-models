# Wormlight

A flexible PVC exhaust hose closed by two printed endcaps.

## Files

| File | What it is |
|---|---|
| `endcap.sc` | Printed wall connector. **Mount** adds mounting bars with M3 insert holes and a U cutout. **Plain** has the hose intake and screw flanges. Both are available with Ø135 mm and Ø140 mm intakes. |
| `hose.sc` | Reference model of the hose. Not printed. |
| `wormlight_assembly.sc` | Bottom endcap (Mount) + hose + top endcap (Plain), linked to the two files above. |

## Wall connector

| Parameter | Default | Meaning |
|---|---|---|
| `cutout_r` | 22 mm | Radius of each of the three screw flanges, up from 16 mm |
| `screw_inset` | 12 mm | Radial spacing from the intake wall to each screw center, up from 8.5 mm |
| `hose_engagement` | 30 mm | Intake height above the 5 mm flange, up from 15 mm. Checked range 28–34 mm. |
| `clamp_band_width` | 12 mm | Flat width of the clamp seat. Checked range 10–13 mm. |
| `clamp_relief` | 0.75 mm | Radial depth of the clamp seat. Checked range 0.6–0.9 mm. |

The three Ø4.5 mm holes retain Ø9 mm countersinks. The screw centers are 3.5 mm farther out, so use the revised pattern when marking the wall. The nominal clearance from the countersink edge to the cylindrical intake wall is 7.5 mm, or 4.5 mm to the flange-root fillet along the screw centerline.

The clamp seat has 45° shoulders and a 3 mm tip land including the lead-in chamfer. The remaining wall at the seat is 4.25 mm thick at the default depth. Print in PETG with the wall-contact face on the bed at z = 0. Clamp retention and printed fit depend on the actual hose and clamp.

## Hose (`hose.sc`)

Modeled after a white PVC exhaust hose sold as "Ø 150 mm, 6 m" (wire-spiral reinforced foil). The listing gave no measured dimensions, so wall, wire, and pitch are visual estimates.

| Parameter | Default | Meaning |
|---|---|---|
| `hose_id` | 150 mm | Bore, nominal size from the listing |
| `hose_t` | 0.8 mm | Foil wall |
| `wire_d` | 2 mm | Spiral rib on the outside |
| `hose_pitch` | 25 mm | Spiral pitch, stretched |
| `hose_len` | 1000 mm | Cut length between the endcaps (sold as 6 m) |

Outside diameter at the rib: `hose_id + 2*hose_t + 1.5*wire_d` = 154.6 mm by default. Checked at `hose_len` 500 mm and `hose_id` 140 mm.

## Assembly (`wormlight_assembly.sc`)

- The bottom endcap is grounded at the origin, in its print pose.
- The hose slides over the endcap ring and sits on the flap tops (z = 5 mm). It overlaps the ring by 30 mm, covering the clamp seat.
- The top endcap is flipped and seated the same way at the other hose end.
- Two rigid joints use the endcap ring top face and the hose end face with an offset of `-hose_engagement`. Match the assembly parameter to the endcap if you change the engagement. When `hose_len` changes, the top endcap follows after Update Links.

## Open interface issue

The assembly uses Ø140 mm endcaps and a nominal Ø150 mm hose bore, leaving a 5 mm radial gap at the intake lands. The default Ø135 mm print configuration would leave 7.5 mm with the same reference hose. Measure the actual hose bore and clamp band before printing to select the intake diameter and seat width.
