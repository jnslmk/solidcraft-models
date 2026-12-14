# Wire clamp: printed body and thumbscrew

Editable source: [`wire_clamp.solidcraft`](wire_clamp.solidcraft) (native, authoritative).
Printable exports: [`../../exports/wire_clamp/`](../../exports/wire_clamp/) (generated, untracked).
Read-only checks: [`check.py`](check.py).

A screw clamp for thin wire (default **1 mm**, range 0.5–6 mm). Two printed parts: a cylindrical **body** with a window, a cord channel with a ribbed floor and a coarse internal thread, and a **thumbscrew** (lobed knob, threaded shank, round plunger with ridged face). The wire runs in through the window, down past one end of the plunger, flat along the ribs under it and out the other side; tightening the knob pins it under the plunger with four bends in it. It is a port of the Build123D model `build123d-models/models/wire_clamp` (itself a reconstruction of Printables 591325); the Build123D code and its README are the specification for every number below.

## What is in the design

| Body | Role | Pose | Printed |
|---|---|---|---|
| `Body` | clamp body | print pose, base on Z=0, bore mouth up, centred on the origin | yes |
| `Screw` | thumbscrew | print pose, knob flat on Z=0, plunger up; moved `plate_dx` (= 2·body_r + 3 mm) along +X so both parts sit on one plate | yes |
| `Screw_assembled` | copy of `Screw`, upright, turned into the body's thread, plunger ridge tips at `asm_z` | assembly pose | **no** (reference) |
| `Wire_ref_A`, `Wire_ref_B` | two strands of a looped wire on the path the clamp puts them on | assembly pose | **no** (reference) |

Export `Body` and `Screw` for printing (separately, or both as one plate). Never export the reference bodies. `Screw_assembled` and the wire are copies made by `solid.move … copy` and follow the parameters; they are a visual and interference aid, not a second definition of the screw.

## Driving parameter

| Parameter | Default | Verified range | Meaning |
|---|---:|---|---|
| `wire_d` | 1 mm | 0.5 – 6 mm (endpoints, 2, 3, 4 and return to default) | wire diameter; sizes window, slot, notch, ribs, floor, body Ø, thread Ø and every height |

Everything else is a derived or fixed named parameter (see `parameters` in the file). Following the source, the **thread profile is not scaled with the wire** (the nozzle owns it, the wire owns the diameter):

| Fixed (nozzle-owned) | Value | | Fixed (wall/break) | Value |
|---|---:|---|---|---:|
| `pitch` | 2.5 mm | | `wall` over thread root | 1.5 mm |
| `t_depth` (45° flank, radial) | 0.75 mm | | `wall_y` at channel ends | 1.0 mm |
| `t_flat` (crest and root flat) | 0.5 mm | | `lip_ch` sill/lintel break | 0.4 mm |
| `t_clear` (diametral, male in female) | 0.4 mm | | knob/plunger chamfers | 0.5 mm |
| `thread_d_min` | 8 mm | | `ring_h` plunger ridges | 0.3 mm |
| `engage_ratio` (female length / Ø) | 0.65 | | `slide_fit` plunger slack | 0.22 mm |

Derived highlights at the default: thread Ø 8.0 mm (steps up in 0.5 mm increments once two strands no longer fit, about 2.9 mm wire), body Ø 12.1 × 11.4 mm, channel 6.5 × 9.3 mm, window 5.6 × 2.0 mm, notch 2.8 mm, plunger Ø 6.28 mm, screw 13.85 mm long.

`asm_z` (default `closed_z + wire_d`, plunger tips on the wire) and `asm_turn` (180° + 360°·(`asm_z` − `closed_z`)/`pitch`) pose only the reference copy; any `asm_z` between `closed_z` and `open_z` is a valid thread-engaged pose.

## Material, print pose and settings

- **PETG** by project default (the source was sized for ABS; it prints in PETG or PLA unchanged).
- Body: print as saved, base on the bed. Screw: print as saved, **knob down, plunger up** (the first layer is the 12 mm knob; the ridged plunger face is a top feature). Supports off: every inside slope is ≤ 45° (thread flanks, fade cones, step cone, flare breaks); the window top is a short bridge as in the source.
- Suggested starting point from the source: 0.4 mm nozzle, 0.2 mm layers, ≥ 4 perimeters over the thread.
- Edge finishing (AGENTS.md rule): 0.8 mm chamfers on the body's bottom and top rims (source), 0.5 mm chamfers on both knob rims, 0.79 mm rolls on the ten knob tips, 0.4 mm corner radii on the notch outline, 0.4 mm 45° breaks at sill and lintel, 0.5 mm nose chamfer on the plunger. Threads, window sides and the ridged plunger face stay as designed.

## Threads: how they are built

SolidCraft's `solid.thread` only offers standard forms; this thread (45° flanks, 0.5 mm flats, 2.5 mm pitch, 0.4 mm diametral clearance) is not one of them. The route that works and stays parametric: `solid.coil` sweeps a **sketched trapezoid** (fully constrained by expressions in the thread parameters) along a helix, `solid.revolve … intersect` trims the coil to a 45° "fade" envelope at both ends (in place of bd_warehouse's fade/chamfer end finishes), and `solid.combine … join` fuses it to the shank (male) or the bore wall (female). Both coils are right-handed, the same trapezoid, and the helix phase is the same as the source's, so both halves are one helix family and the screw can be driven with the source's rule `asm_turn`.

No imported mesh or STEP geometry is used anywhere.

## Verified fit (default wire, `wire_d = 1`)

- By construction (parameters, not measured on the mesh): male thread Ø 7.6 / root Ø 6.1; female thread Ø 8.0 / crest Ø 6.5, i.e. 0.2 mm radial gap at crest and root and 0.2 mm axial gap on each 45° flank (same trapezoid). The turn-window test below confirms the axial figure.
- The screw copy was posed at 0 %, 25 %, 50 %, 75 % and 100 % of the plunger travel (`closed_z` … `open_z`), each turned by `asm_turn`: Boolean intersection with the body is **empty** at every position, also at the endpoints 0.5 mm and 6 mm wire.
- The rule is sensitive: with the screw turned off phase by 100° (6 mm wire) the overlap is 22.8 mm³; at 1 mm wire the interference-free turn window is **295.2° – 352.8°** around the design value 324° (measured between 294.4°/296° and 352°/353.6°), i.e. exactly the ±0.2 mm axial clearance (±28.8° of turn).
- At open (`open_z`) the screw is still held by 2.5 mm = one pitch of thread (source `open_engagement`).
- Wire references and the plunger ridge tip contact in the clamped pose were **not** separately measured by `check.py`; treat them as schematic (see Deviations 4).

## Comparison with the Build123D source

| | source | SolidCraft | |
|---|---:|---:|---|
| body volume, 1 mm | 805.40 mm³ | 810.85 mm³ | +0.7 % |
| body volume, 0.5 mm | 592.06 | 596.64 | +0.8 % |
| body volume, 6 mm | 14 303.8 | 14 224.19 (see Deviations: no mouth roll) | −0.6 % |
| screw volume, 1 / 0.5 / 6 mm | 694.82 / 604.13 / 7461.25 | 705.91 / 615.22 / 7487.72 | +1.6 / +1.8 / +0.4 % |
| body bbox 1 mm | Ø12.1 × 11.4 | Ø12.1 × 11.4 | exact |
| screw bbox 1 mm | 11.659 × 12.1 × 13.85 | 11.659 × 12.1 × 13.85 | exact |

`check.py` verifies thread_d, body_r, body_h, thread radii, plunger_r, closed_z, open_z, thread_z0, male_len, screw height, base_t and channel_top against an independent re-implementation of the source formulas at 0.5, 2, 3, 4, 6 and 1 mm, and the Body/Screw bounding boxes against them. Other derived values (knob lobe sizes, channel sizes) and the ref_body/ref_screw STL geometry were not compared point by point. The 1 mm bbox figures above are from the saved design's measurement; the source bbox figures come from the source README/ref values, not a mesh overlay.

## Deviations from the source and limits

1. **Thread end finish**: 45° cone trims at both thread ends instead of bd_warehouse's fade/clip; this is why volumes differ by 0.7–1.8 %. It keeps the ≤ 45° overhang rule.
2. **Channel profile**: built from a rounded-rectangle notch pocket, a 45° roof wedge, a cone step, and a flare tool (box with 45° breaks) instead of the source's lofted section stack; the rounded corners where the notch outline meets the round bore (source: 0.4 mm 2D fillet at the notch/bore crossing) are **not** rounded. These are internal edges.
3. **No window-mouth roll**. The source rolls the two window openings in the outer wall with a fillet ladder. A SolidCraft edge fillet there built at 0.5 and 1 mm wire but failed from about 2 mm (edge re-binding / fillet larger than the neighbouring faces), so it was removed rather than leave a model that errors across its range. The window mouth edges are therefore sharp.
4. **Wire reference** is straight cylinders with spherical knuckles on the source's path, not swept with bend radii (a swept round wire thicker than the bend radius fails). Schematic only, as in the source.
5. `Screw_assembled`/`Wire_ref_*` are bodies in the same file (marked non-printed above), not components with joints; the screw's engagement is verified with `asm_turn` and Boolean overlap tests rather than a screw joint.
6. The source's physical argument for the thread (hand torque, shear margin) is not re-implemented here; `engage_ratio` keeps its value.
7. Not print-tested. Printed-thread fit (0.4 mm diametral, 0.2 mm axial per flank) and ABS→PETG shrink behaviour are assumptions inherited from the source.

## Checks

```sh
python3 models/wire_clamp/check.py
```

Last full run (all four PASS lines) after the fixes below. Runs read-only on the saved design in fresh `solidcraft-cli` processes: parameter walk over the wire range, no timeline errors, derived dimensions against an independent re-implementation of the source formulas, volumes against the Build123D reference, interference at the clamped and open poses, and STL manifold/volume checks of the exports. It takes about 6 minutes. Timeline warnings tolerated by the check are intermediate-state notes only: `BoreCut` "closed cavity" (opened by later features) and `WireLegOut` "2 separate pieces" (the wire strands are single-shell in the final state, asserted per body). The plate STL/STEP (`wire_clamp_plate.*`) are convenience exports and are **not** covered by `check.py`; body and screw STLs are (closed manifold, one shell, volume within 0.1 % of native: 810.79 vs 810.85 and 705.85 vs 705.91 mm³).
