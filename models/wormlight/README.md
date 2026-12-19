# Wormlight

A flexible PVC exhaust hose closed by two printed endcaps.

## Files

| File | What it is |
|---|---|
| `endcap.sc` | Printed endcap. Configurations: **Mount** (mounting bars with M3 insert holes, U cutout) and **Plain** (ring and flaps only). |
| `hose.sc` | Reference model of the hose. Not printed. |
| `wormlight_assembly.sc` | Bottom endcap (Mount) + hose + top endcap (Plain), linked to the two files above. |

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
- The hose slides over the endcap ring and sits on the flap tops (z = 5 mm). It overlaps the ring by 15 mm, which covers the radial M3 insert holes at z = 12 mm.
- The top endcap is flipped and seated the same way at the other hose end.
- Two rigid joints use face origins: the endcap ring top face and the hose end face, offset -15 mm. When `hose_len` changes, the top endcap follows after Update Links (tested at 500 mm).

## Open interface issue

The endcap ring is Ø140 mm (`d_outter`) and the nominal hose bore is Ø150 mm, which leaves a 5 mm radial gap. Measure the real hose before printing. Then set `d_outter` in `endcap.sc` or `hose_id` in `hose.sc` to match.
