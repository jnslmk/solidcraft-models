# AUER Toolbox Pro layout references

Authoritative editable sources: `tb_4311.solidcraft` and `tb_4316.solidcraft`. Each native design has **7 bodies and 22 geometric timeline features**, using expression-driven primitives rather than sketches. These are independent, approximate references for purchased boxes, not imported manufacturer CAD, printable replacement parts or enclosure-print designs. Their resting pose has its lowest surface at **Z=0**.

## Published dimensions

All dimensions are in millimetres. The F4 appearance is a **dark-grey case with a light-grey lid**.

| Native source | Product | Published exterior L × W × H | Published inlet | Published usable interior height |
|---|---|---:|---:|---:|
| `tb_4311.solidcraft` | TB 4311 F4 | 400 × 300 × 120 | 394 × 248 | 77 |
| `tb_4316.solidcraft` | TB 4316 F4 | 400 × 300 × 175 | 394 × 248 | 132 |

The inlet is not a guaranteed rectangular interior volume. Floor footprint, wall draft and local intrusions are not dimensioned by these catalogue values. Product codes do not directly encode the exterior heights.

Height is adjustable between the **two discrete product settings, 120 and 175 mm**; intermediate heights are not purchased-product variants supported by this model. Other published purchased dimensions remain fixed. No generator is needed: edit the native source directly.

## Approximation boundary

The original visual geometry represents the case, feet, recessed lid, folded U-shaped carry handle, front grip relief, front-corner latches and rear hinges. These local shapes and their positions are approximations, not measured mould geometry. The front grip relief does not represent an optional attached front handle.

The 2026-11-12 underside-photo revision uses four **30 × 23 × 15 mm bearing envelopes**, not detailed replicas of the moulded hooks, cavities or ribs. In the native pose, X is the 400 mm length, Y the 300 mm depth and front is Y−. Pads span X **[−180, −150] / [150, 180]**, front Y **[−113, −90]** and rear Y **[119, 142]**; centres are X **±165**, front Y **−101.5**, rear Y **130.5**. These rounded photo-derived estimates have roughly **2–3 mm reading uncertainty**, not manufacturer tolerances. Applying one common foot geometry to both height variants is an assumption: the photographed sample's exact product identity is not established.

The native `tb_foot_l/w/h/end/front/rear` values are **30/23/15/20/37/8 mm** respectively; end/front/rear are exterior-edge setbacks. They are fixed estimated nominals, adjustable after remeasurement, not validated functional ranges. The shell starts at Z=15 instead of the superseded Z=10; the **23 mm floor elevation, 20 mm lid thickness, 10 mm lid recess and published overall heights remain unchanged**. The foot joins overlap the shell by 1 mm. The model does not reproduce exact bayonet coupling, seals, spring mechanisms or logo geometry, or establish functional catches, a working hinge, physical fit or compatibility with mating hardware. Measure real products before designing close-fitting parts or load-bearing supports.

The folded handle and closed lid remain within the nominal purchased envelope. No raised-handle or open-lid clearance is established.

## Sources and deliverables

See [the product research](../../docs/auer-toolbox-pro-research.md) for published values, first-party visual references and their limitations. Official selected products: [TB 4311 F4](https://www.auer-packaging.com/en/Tool-boxes-Pro/TB-4311-F4.html) and [TB 4316 F4](https://www.auer-packaging.com/en/Tool-boxes-Pro/TB-4316-F4.html).

**Verified 2026-11-12, SolidCraft CLI 0.40.1:** saved-native reload and all **9 toolbox states** passed the updated cupboard checker, including both discrete heights and restoration. Actual four-foot bottom-face areas/centres, independent case volumes/centres of mass, exterior bounds and clean timelines matched the photo-envelope interpretation. Isometric and underside views were inspected. Both standalone STLs were regenerated and their envelopes match the saved geometry exactly at the checked precision; all four toolbox/cupboard exports agree within **0.001 mm**. This is CAD verification, not physical fit or load approval.

STL references are under `exports/auer_toolbox_pro/` at the repository root. They are visual/layout exports, not a recommendation to print replacement boxes. The native `.solidcraft` files remain authoritative. **Historical checks, 2026-10-29 (before the underside-photo revision):** the [two-column cupboard checker](../rolling_eurobox_cupboard_columns/check.py) passed 9 saved-native toolbox states, including both discrete height settings and restoration. Exterior bounds, inlet dimensions, usable height and independently calculated body volumes matched; timelines were clean. Both isometric views and an interior section were inspected, and STL envelopes matched within 0.001 mm. These results do not validate the revised feet or establish that existing exports match them. Physical fit and printability are not validated.
