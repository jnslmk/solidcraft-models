# Solder fume filter housing

A split inline holder for a nominal **121 × 121 × 30 mm** square filter. Print one screw-side hose adapter, one nut-side hose adapter, and one filter frame. The adapters face outward in the assembled housing.

## Fit and assembly

- The frame opening is 121.8 × 121.8 mm, leaving 0.4 mm clearance per side on the nominal cartridge. The frame is 26 mm deep to compress the cartridge's factory foam. With the adapters seated flush, a cartridge measuring 30 mm including foam needs 4 mm of available compression. Check that the rigid cartridge fits within 26 mm and that the foam can compress enough for the adapters to seat.
- The standard hose adapters have 97 mm outside diameter spigots and 91 mm bores. Their straight hose lands are 28.8 mm long and the lead-in brings each tip to 94.6 mm outside diameter.
- The alternate nut-side adapter has a 98.0 mm inside diameter for the measured 96.5 mm mating part. That gives 1.5 mm of diametral clearance in CAD. The inside and outside taper directly between the square flange and the round neck. The neck has a 0.8 mm entry chamfer and a 2.5 mm wall along the straight bore.
- Four 3.4 mm through holes on a 136 mm square take M3 screws. Insert four standard M3 hex nuts into the exterior of the nut-side adapter. Each recess measures 5.8 mm across flats and 2.6 mm deep, leaving 2.4 mm of flange below the nut. The nominal nuts measure 5.5 mm across flats and up to 2.4 mm thick. [Bossard M3 nut dimensions](https://media.distrelec.com/Web/Downloads/_t/ds/1241613_eng_tds.pdf#page=1)
- Feed the screws from the screw-side adapter with washers under the heads. The housing stack is 36 mm before any flange gaskets and washers. Use M3 × 40 mm screws as a starting size and check engagement with the assembled stack.
- The flat adapter flange has a 112 mm square opening. Seat the factory foam against this land and check for continuous contact around the filter rim. Seal the adapter-to-frame seams from the outside if needed. Gaskets inserted between the flanges increase the cartridge gap by their compressed thickness.

## Print

Use PETG. Print the adapters flange down and the frame flat, in the native orientation with the bed at Z=0. The taller adapter stands 87 mm high on a 150 × 150 mm flange. The parts slice with supports disabled.

The native source is [filter_housing.solidcraft](filter_housing.solidcraft). Print the screw-side adapter, the frame, and one of the two nut-side versions. The exports directory is local and ignored by Git.

- [Screw-side adapter](../../exports/solder_fume_filter_housing/hose_adapter.stl)
- [Nut-side adapter](../../exports/solder_fume_filter_housing/hose_adapter_nut_side.stl)
- [Nut-side adapter with 98 mm female fit](../../exports/solder_fume_filter_housing/hose_adapter_nut_side_socket_98.stl)
- [Filter frame](../../exports/solder_fume_filter_housing/filter_frame.stl)

## Editable edge treatment and fastener fit

| Parameter | Default | Checked range | Purpose |
| --- | ---: | ---: | --- |
| `outer_corner_radius` | 4 mm | 3–5 mm | Round the outside vertical corners of the adapters and frame. |
| `bed_edge_break` | 0.4 mm | 0.3–0.5 mm | Chamfer the outside bed perimeter at 45° to give the first layer edge clearance. |
| `hose_lead_in` | 1.2 mm | 0.8–1.4 mm | Ease hose insertion at the spigot tip. |
| `m3_clearance` | 3.4 mm | 3.3–3.6 mm | Through-hole diameter in all three parts. |
| `m3_nut_flats` | 5.8 mm | 5.7–5.9 mm | Clearance across the nut recess flats. |
| `m3_nut_depth` | 2.6 mm | 2.5–2.8 mm | Nut recess depth from the exterior flange face. |
| `socket_clearance` | 0 mm | 0–0.6 mm | Optional diameter increase above the 98.0 mm socket. |

The fillets precede the bed chamfers. All adapters share the same flange, gasket land and 136 mm bolt pattern. The nut recesses open upward on both nut-side versions.

## Verification

The saved model reloads as four closed solids with ten fully constrained sketches. All seven adjustable parameters in the table passed individual endpoint rebuilds and returned to their defaults. Native volumes matched analytic predictions within 0.005%. The original inner-loft cut reports a temporary closed cavity in the timeline before the flange and spigot cuts open the passage.

All four STLs are watertight. Mesh checks confirmed the 26 mm frame depth, screw-hole centres, bore diameters, hex recess dimensions, and the continuous inner taper of the female socket. OrcaSlicer sliced all four parts at 0.20 mm for the Centauri Carbon with supports disabled and no warnings. Physical fit, seal, and fume capture remain untested.
