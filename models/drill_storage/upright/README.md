# Drill storage — upright wood, metal and stone holders

SolidCraft port of the upright `wood`, `metal` and `stone` sets of the
Build123D family `build123d-models/models/drill_storage`. Each holder is a
1×1 Gridfinity unit. The family overview is in [../README.md](../README.md).

| Design (authoritative source) | Set | Longest tool `max_len` | `cover_h` | Smooth assembled height |
|---|---|---|---|---|
| `drill_storage_wood.solidcraft` | Wood twist drills 2–10 mm + countersink | 121 mm | 109 mm | 19U (133 mm) |
| `drill_storage_metal.solidcraft` | HSS drills 1–10 mm, step drill, tap | 132 mm | 116 mm | 20U (140 mm) |
| `drill_storage_stone.solidcraft` | Masonry drills 3–12 mm | 150 mm | 137 mm | 23U (161 mm) |

Each design contains five separate printable bodies, all in print pose on
`z = 0` with Z+ as the build direction. The bodies are spaced along +X by
`layout_pitch`:

| Body | STL suffix | Material | Print pose |
|---|---|---|---|
| `Base` | `_base` | ASA | Foot down, cavity up, 36 mm tall |
| `Insert` | `_insert` | TPU | Top face down, 8 mm tall, all bores through |
| `Cover` | `_cover` | PETG | Roof down, open mouth up |
| `StackLid` | `_cover_stackable_lid_body` | PETG | Flat socket floor down, open mouth up |
| `StackLips` | `_cover_stackable_stacking_lips` | PETG | Socket mouth down, joint face and pins up |

The designs assign materials `ASA` (1.07 g/cm³), `TPU` (1.21 g/cm³) and `PETG`
(1.27 g/cm³). `Cover` is the smooth cover and needs no glue.
`StackLid` and `StackLips` make up the alternate stackable cover. Print the two
parts separately and glue them; the source documents the gluing steps under
"Separate printable stacking lips".

## Generator

`gen.py` **creates** a new design from scratch. It does not edit an existing
design. Run it as follows:

```sh
python3 gen.py wood /path/build_wood.json
solidcraft-cli run /path/build_wood.json --save drill_storage_wood.solidcraft
```

The saved `.solidcraft` files are the editable source. Change a saved design
through its parameters, not by regenerating it. Regenerate only to change a
set's frozen bore layout. `sets.json` holds each set's bore and hex-socket
positions, legend rows, label and `max_len`. These values were copied from the
output of the source `sets.py`, because the source packs them with an
optimiser that this port does not reproduce.

For all three sets, the current generator produces the same command script as
the one that built the saved designs, plus the six material commands. A fresh
wood rebuild matched the saved wood design body for body.

## Driving parameters

All lengths are in mm. Each default comes from the source `config.py` or
`box.py`. Each range below was rebuilt with no timeline error, five closed
bodies and every sketch at dof 0, and the model was then returned to its
default.

| Parameter | Default | Verified range | Effect |
|---|---|---|---|
| `max_len` | 121 / 132 / 150 | 80 – 200 | Longest tool. Sets `cover_h = ceil((guide_floor + max_len + tip_clear + cap_h)/7)·7 − foot_top`: 67 mm at 80, 186 mm at 200 |
| `label` | `'Wood'` / `'Metal'` / `'Stone'` | Any short string (tested with `'Test'`) | Engraved label on both covers |
| `guide_fit` | 0.49 | 0.30 – 0.70 for metal and stone; **0.30 – 0.65 for wood** | Diametral clearance of the ASA guide bores |
| `land_fit` | −0.05 | −0.15 – 0.05 | Press fit of the TPU grip land |
| `relief_fit` | 0.32 | 0.20 – 0.45 | Clearance of the TPU relief above the land |
| `slip` | 0.4 | 0.3 – 0.5 | Diametral slip of the collar in the cover. Also sets the insert width |
| `stack_fit` | 0.22 | 0.10 – 0.35 | Clearance of the stacking-lip socket |
| `layout_pitch` | 50 | 45 – 80 | X spacing of the printed bodies only |

The wood upper limit for `guide_fit` comes from the frozen layout. At 0.70,
the mouth chamfers of the 10 mm and 9 mm bores meet, and `GuideMouths` fails
with an extrude error at (6.34, 10.85, 29.2). A layout from `sets.json` stays
valid only for the fits it was packed with.

## Fixed interfaces

- **Gridfinity foot** on the base: 41.5 mm pad (`gf_grid` 42 − `gf_tol` 0.5)
  with R4 corners. The profile is 0.7 chamfer + 1.8 straight + 1.9 chamfer,
  4.4 mm in total, with 7 mm height units.
- **Base → cover**: body and cover are both 41.5 mm wide. The collar is
  39.2 mm wide, R3.5, 12 mm tall, from `foot_top` = 24 to 36. It fits a cover
  bore of 39.6 mm with 0.4 mm slip. The cover bead snaps into the collar groove
  at `snap_z` = 6 mm.
- **Base → insert**: 36.0 mm cavity, floor at z = 29.2 mm. The insert is
  35.68 mm wide with a 0.32 mm slip and stands 1.2 mm proud. A 0.6 mm bead
  engages a groove, and a 2.4 × 0.8 mm key rib sits on the +X face.
- **Bore fits**: the ASA guide has +0.49 clearance over 23.2 mm. The TPU has a
  +0.32 relief and a 3.5 mm land at −0.05.
- **Stackable cover**: the lid body has the same outside as the smooth cover,
  41.5 mm wide and `cover_h` tall. The lips are 42 × 42 mm, R4.25, and contain
  a 4.4 mm-deep Gridfinity foot socket with 0.22 mm clearance. This leaves a
  0.14 mm nominal mouth wall per side. The lips are 4.7 mm tall including the
  0.3 mm locating pins.
- **Stack pitch**: the next holder's foot seats at `foot_top + cover_h`. That
  is 133 / 140 / 161 mm, which is 19U / 20U / 23U. These are the source's
  quantised heights, and the lips top out 4.4 mm higher. This pitch is derived
  from the verified body heights and the socket depth. The stack was not
  assembled in SolidCraft.

## Comparison with the source

Each body was compared with the source STEP exports. The reference volumes
come from build123d.

| Set | Base | Insert | Cover | StackLid | StackLips |
|---|---|---|---|---|---|
| wood | −0.77 mm³ (−0.002 %) | −0.57 (−0.008 %) | +45.6 (+0.26 %) | +12.3 (+0.07 %) | 0.00 |
| metal | −1.43 (−0.004 %) | −1.41 (−0.019 %) | +32.6 (+0.17 %) | −0.69 (−0.004 %) | 0.00 |
| stone | −0.44 (−0.001 %) | 0.00 | +32.9 (+0.15 %) | −0.40 (−0.002 %) | 0.00 |

All bounding boxes match the source after removing the layout offset. A
boolean difference against the source located the remaining deviations:

- **Smooth cover roof edge**: about +35 mm³. This is an intentional change.
  The source rounds the roof with an R2.5 pillow fillet, and that roof is the
  bed face. The port uses a 45° chamfer of `top_ch` = 1.5 mm instead, so the
  part prints without supports and follows the repo's FDM edge rule.
  `top_ch` ≤ `cap_fillet` keeps the 0.95 mm cover wall.
- **Engraved text**: up to about 7 mm³ per glyph on covers and lids, and below
  1 mm³ scattered over the base wall legend. The port uses DejaVu Sans and
  DejaVu Sans Bold, which is what build123d resolved, but glyph outlines differ
  slightly between kernels.
- **Hex-socket ends** in the insert: about 0.4–0.6 mm³ of extra cut per socket
  end.
- **Stacking lips**: volume, area, bbox, centre of mass and face count match
  the source exactly. The boolean difference itself is degenerate because the
  faces coincide.

The Gridfinity foot, collar, cavity, groove, key and socket geometry showed no
deviation in the boolean difference.

## Verification

- The saved files were reloaded in an independent `solidcraft-cli eval`
  session. Each had five closed bodies with the materials above, no timeline
  errors or warnings, and every sketch solved at dof 0 (46 / 46 / 40 sketches).
- STL exports are in `exports/drill_storage/upright/`, one file per body. All
  are watertight with no open edges. Their volumes are within ±0.06 % of the
  CAD bodies, and every Z range matches the CAD from 0 to the body height.
- Not tested physically: grip of the TPU land, snap effort, slicing and
  durability of the 0.14 mm lip mouth walls, strength of the glued lip joint,
  and clearance to neighbouring cells. The source lists these as pending print
  trials, and they stay pending here.
