# drill_storage / sideways_and_bin

Port of the Build123D `drill_storage` **sideways wood**, **sideways metal** and the parametric **bin** (base + lid).
Native `.solidcraft` designs are authoritative; STLs in `exports/drill_storage/sideways_and_bin/` are untracked deliverables.
Material PETG (ASA for the guide base, TPU for the grip cartridge, as in the source); dimensions in mm.

## Parts

| File | Role | Print pose | Source reference | Port | Δ vol |
|---|---|---|---|---|---|
| `sideways_wood_base` | single-foot ASA guide base with broad collar, 3 cells | assembly pose, z=0 foot plane | 26258.9 mm³ | 26259.1 | +0.001 % |
| `sideways_wood_insert` | keyed TPU grip cartridge | z=0 | 5735.8 | 5735.8 | 0.000 % |
| `sideways_wood_cover` | foot-bearing side-removable PETG cover | z=0 | 29763.8 | 29764.2 | +0.001 % |
| `sideways_metal_base` / `_insert` / `_cover` | same, 4 cells | z=0 | 26255.8 / 5869.4 / 44236.7 | 26255.3 / 5869.4 / 44237.7 | ≤0.003 % |
| `bin_base` | Gridfinity-footed PETG bin, 1×2 cells, 5 u high | foot down, z=0 | 11177.3 | 11178.8 | +0.014 % |
| `bin_lid` | snap-in lid, socket-down | z=0 | 5665.2 | 5686.0 | +0.37 % |

Bounding boxes equal the source (sideways base/cover 42 × 46.25|84 × 39.4; insert 39.65 × 28.4 × 7.68; bin 41.5 × 83.5 × 35; lid height 6.5).

## Driving parameters (all editable user parameters)

**bin_base** — `grid_x` (1, verified 1–3), `grid_y` (2, 1–3), `height_u` (5, 2–20; 7 mm units), `wall_thickness` (1, 1–4), `bottom_thickness` (0, 0–4; 0 = wall), `dividers_x`/`dividers_y` (0, 0–8), `magnets` (0/1; 4 pockets per cell via config rule), `magnet_diameter` (6.15), `magnet_depth` (2.2), `magnet_fit` (0.22), plus fixed Gridfinity constants (`pad`, `grid`, `corner_r`, `foot_*`), `rim_ch`, `mouth_ch`, snap-groove parameters.
**bin_lid** — `grid_x`, `grid_y` (1–3), `wall_thickness` (1–4), `lid_height` (6.5–14 verified at 14; source minimum 6.5), `plug_fit` (0.22), snap-bead parameters.
**sideways_*** — fit/clearance parameters: base `guide_fit` (0.49; checked 0.3–0.7), `collar_clear` (0.22; 0.1–0.4), `detent_*`, `collar_*`; cover `collar_clear`, `seam`, `wall`, `roof`, `detent_bead`; insert `insert_fit` (0.2; 0.1–0.3), `hex_land_fit`, `land_fit`, `relief_fit`. Tool diameter/position tables (`tD_*`, `tX_*`, `tZ_*`) are parameters too. Cell count, `height_u`=5 are fixed by the source layout (each model carries `cells`, `height_u` as parameters but the tool-position tables are frozen for 3 / 4 cells; do not change them).

## Verification performed

- Volume/bbox vs source STEP exports (Build123D `.venv`): table above. Sideways parts boolean symmetric difference to source STEP: base 5–6 mm³, wood cover 6 mm³, metal cover 19 mm³ (≈0.04 %), i.e. glyph/tessellation level.
- Sideways base ∩ cover: 0 mm³ interference for wood and metal (port and source); min distance 0.0 in both (seam faces touch, as in the source).
- Reload in independent `solidcraft-cli` sessions: all 10 saved designs open, 0 timeline errors/warnings at defaults, every sketch dof 0 (hex tool sketches in the inserts constrained horizontal; they were dof 1–2 before).
- Parameter endpoints (rebuilt and returned to default, volumes compared with the source where it has the parameter):
  - bin base: 3×3 33196 (source 3×3 with non-half-grid layout 33177.5), `height_u` 2/20: 6139.0/36377.9 (source 6137.5/36376.3), `wall_thickness` 4: 41405 (41401), `bottom_thickness` 4: 19143.7 (19142.1), dividers 2/3: 18341.8 (18340.3), magnets on: 12554.7 (12553.2). Informational "suppressed and not copied" notice for `FootCavS1` when the floor is above the foot band is intentional (config rule).
  - lid: 3×3 24576 (source 24533, +0.18 %), `lid_height` 14 + wall 4: 31512 (31491), wall 4: 5625.5 (5604.6).
  - sideways: guide_fit, collar_clear, insert_fit endpoints rebuild with no errors, monotone volumes.
- STLs re-measured from the files: volumes within 0.05 % of the saved designs.

## Deviations from the source (honest limits)

- **Bin options not ported**: half-grid feet (`half_grid_*`, so grid sizes are whole cells), label tabs, scooped floor, `ultra_light_*` toggles (ultra-light hollow feet are always on). `grid_x`/`grid_y` use whole cells; the source allows 0.5 steps.
- **Lid** is the single finished socket-down lid. The source additionally splits the receiver ridge into separate glue-on "stacking lips"; that split is not ported. The skirt mouth lead-in is a tapered cut instead of a loft and the snap bead is built from three tapered joins instead of a swept ring (+0.37 % volume).
- Sideways tool maps (rear-face tool/label glyphs) use SolidCraft's text, so glyph outlines differ slightly from the source font.
- Edge finishing is as in the source (rim/bed chamfers, 0.25 mm front radius, 0.4 mm `edge_ch`); no extra edges were changed, sealing/mating faces stay square.
- Not tested: physical fit of the collar slide, detent force, TPU cartridge grip, lid snap and stacking with real printed parts; insert-in-pocket assembly pose was compared by geometry equality to the source, not by a separate interference check.
- Generators (scratch, not tracked): `.codex-tmp/drill_storage_sideways_and_bin/gen/` (`gen_bin.py`, `gen_lid.py`, `gen_insert.py`, `gen_side.py`, `gen_cover.py`).
