# Round snap box

`round_snap_box.solidcraft` is the editable, authoritative native design: a round,
flush-closing box with a snap-on lid, ported from the Build123D `round_snap_box`
model. Default usable interior is **78 mm diameter x 20 mm deep**. Two separate
named printable bodies sit side by side in one design, both in print pose:

- `Box` - floor on the bed (z = 0), mouth up, centred on the origin.
- `Lid` - already flipped, mouth up, centred at `x = lid_x` (default 102.8 mm).

Material **PETG**, 0.4 mm nozzle. Exports (untracked):
`exports/round_snap_box/round_snap_box_body.stl` and `..._lid.stl`.

## Joint

Closed, body and lid share one outside radius `out_r = inner_dia/2 + body_wall`
(41.4 mm), so the box is one flush cylinder. The body wall is spent as

    body_wall = lip_wall + clearance + lid_wall      (2.4 = 0.95 + 0.25 + 1.2)

The upper 8 mm of the body steps in to a recessed lip (`lip_r` = 39.95 mm) that
leaves a shoulder; the lid skirt drops over the lip and lands on the shoulder. An
external bead on the lip (3 mm below the rim) and a matching internal bead in the
lid bore make a detent: the lid climbs over the crossing peak, then drops to a
low-interference seated position 1 mm lower.

## Driving parameters

| Parameter | Default | Range (verified, both ends and back) | Effect |
| --- | --- | --- | --- |
| `inner_dia` | 78 mm | 20 - 200 mm | interior diameter, whole joint follows |
| `inner_height` | 20 mm | 8 - 120 mm | interior depth from the floor |
| `body_wall` | 2.4 mm | 2.3 - 5.0 mm | outside radius; extra wall goes to the lower body, lip width follows |
| `lid_wall` | 1.2 mm | 1.0 - 1.3 mm | lid skirt and top thickness |
| `clearance` | 0.25 mm | 0.22 - 0.28 mm | radial gap, lip to lid bore |
| `bead` | 0.30 mm | 0.26 - 0.32 mm | radial protrusion of each bead |

Ranges are the source website ranges, except `inner_height`, whose source minimum
is 5 mm: with the fixed 8 mm lip the shoulder would sit below the floor under
~5.6 mm, and the port was only verified from 8 mm up. Ranges are valid with the
other parameters at default; opposing corners (e.g. bead 0.32 with clearance
0.22) can leave the source's strain envelope, a gap the source also documents.

Fixed named constants (editable, not website parameters): `floor_t` 2.4,
`lip_h` 8, `bead_drop` 3, `snap` 1, `ring_chamfer` 0.8, `lead_in` 0.4,
`min_rim` 0.4, `min_wall` 0.8, `layout_space` 20. Everything else
(`out_r`, `lip_r`, `lip_wall`, `rim_z`, `shoulder_z`, lead-in sizes, `lid_x`) is
an expression derived from these; only the two bead profile sketches
(`BoxBeadSection`, `LidBeadSection`) are sketches, both fully constrained
(dof 0) and dimensioned by expression (`bead`, `lip_r`/`lid_inner_r`, `bead_z`).

## Interfaces, tolerances, finishing

- Fixed mating interfaces: lip outside radius, lid bore radius, shoulder plane,
  bead profiles. Radial clearance 0.25 mm per side (0.5 mm diametral); retention
  barrier equals `bead` (0.30 mm); seated interference is 0.05 mm radial.
- FDM finishing (as the source): 0.8 mm 45 deg chamfer on the box bottom ring
  and lid top ring (bed contact, elephant's-foot relief); lead-in chamfers on
  the lip's outer and inner top edges (capped so >= 0.4 mm flat rim stays) and
  on the lid mouth. The shoulder, bore, lip and bead faces stay square/round
  because they are sealing/seating/mating faces. The exterior has no vertical
  edges to fillet.
- Print: box floor-down, lid mouth-up as laid out; no supports needed except
  that the bead sections overhang slightly (about 0.3 mm, sub-nozzle).
  Slice the exported STLs with supports off to confirm.

## Verification (see `check.py`)

`python3 models/round_snap_box/check.py` reads the saved design in an independent
`solidcraft-cli` session and never edits it. It walks all six parameters to both
range ends and back (19 states): clean timeline, dof-0 sketches, two single-shell
bodies, volumes within 2e-5 of an analytic Pappus estimate, exact bounding
boxes. It then seats a lid copy on the body (default and clearance/bead range
ends) and checks the flush outside radius (equal radii, coaxial), shoulder seat,
radial joint clearance (measured distance equals `clearance` in all states) and
the insertion interference profile. Default: seated / peak (at +1 mm) /
approach (+2 mm) = 5.67 / 34.55 / 5.67 mm3, ratio 6.1x, matching the source's
sweep exactly. It finally validates the STLs as closed manifold shells.

Source comparison (STEP xor against the Build123D parts, saved in
`.codex-tmp/round_snap_box/`): xor 0 mm3 at the default and at every range
endpoint of all six parameters (inner_height at 8/120). Default volumes:
Box 22016.53 mm3 (source 22016.532), Lid 8855.09 mm3 (source 8855.093);
bounding boxes Box 82.8 x 82.8 x 22.4 mm, Lid 82.8 x 82.8 x 9.2 mm.

## Limits

- Retention, snap force, strain (source: 0.88% momentary, 0.13% sustained at
  default for PETG) and fit are geometric estimates; nothing is print-tested.
  Printer flow variance can erase a 0.3 mm barrier; tune `clearance`/`bead`.
- The STLs are fine-tessellated (about 125k and 69k triangles) and differ from
  the native volume by 0.003% / 0.025% (mesh chord error).
- Native design only; the Build123D source is untouched and is not a second
  definition inside this repository.
