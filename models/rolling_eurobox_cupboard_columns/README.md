# Rolling Eurobox and Toolbox Pro cupboard

Editable source: `rolling_cupboard_columns.solidcraft`. This two-column version leaves the [original single-column model](../rolling_eurobox_cupboard/README.md) unchanged. The saved design has 153 bodies, 343 geometric features and 54 timber parts, with no sketches.

## Layout

All dimensions are in mm. Front is Y−, up is Z+, floor is Z=0.

- Frame: **688 wide × 448 deep × 1479 high**, including casters and pads. Straps and caster swivel travel extend beyond the timber footprint.
- Six 24 × 44 × 1300 posts form two 308-wide clear bays.
- Left bay, bottom upward: four 120-high crates, then seven 75-high crates.
- Right bay: three 175-high TB 4316 cases, then five 120-high TB 4311 cases. See the [toolbox references](../auer_toolbox_pro/README.md).
- All containers run 400 front-to-back and 300 across. Toolbox latches and grips face right (X+). Withdraw cases closed before opening lids or raising handles.

The bottom-ring top/post bottom is Z=135. The top-ring underside is Z=1435. Bay centres are X=−166 and +166; the divider and container depth centres are at zero.

## Runner layout and fit

The [A4 runner elevation](../../exports/rolling_eurobox_cupboard_columns/runner_spacing_A4.pdf) shows all **38 runners**, their top heights, top-to-top pitches and clear vertical gaps. Heights use the bottom-ring top as zero; add 135 for floor heights.

| Support | Quantity and section | Length | Nominal bearing / foot clearance per side |
|---|---|---|---|
| Crate runners | 11 pairs, 20 × 20 | 448 | 6 / 4, both sides |
| Toolbox left rails | 8, 8 × 20 | 400 lowest; 448 others | 4 / 4 |
| Toolbox right rails | 8, 20 × 20 | 400 lowest; 448 others | 16 / 21 |

All rails are flush to their bay walls and 20 high. The lowest toolbox pair is inset 24 at each end to fit between the bottom-ring rails. Other ends are flush with the frame. No spacers are required by this layout; attachments still need designing.

Crate runner tops bear 12 above the lowest feet. Toolbox rails support the shell bottom 15 above the feet; the feet have no rail contact. Each container top has 18 clearance to the next rail underside. The final crate/case tops are Z=1408/1421, leaving 27/14 below the top ring.

**Check real containers before cutting.** The toolbox's 4 mm left bearing is small against the 2–3 mm uncertainty in the [ruler photographs](../../docs/auer-toolbox-pro-research.md#user-ruler-photographs--2026-11-12). Check underside ribs, foot hooks and loaded sliding. The model approximates moulded details; fit has not been verified physically. A common foot layout for both toolbox heights remains an assumption. Fixed foot nominals `tool_foot_l/w/h/end/front/rear` are 30/23/15/20/37/8; each `Tool_XX_foot_h` references the global height. Photo uncertainty is not a manufacturer's tolerance.

## Parameters

| Parameter | Default | Allowed range / meaning |
|---|---:|---|
| `bay_w` | 308 | 304–308, clear crate-bay width |
| `tool_bay_w` | 308 | 304–308, clear toolbox-bay width |
| `frame_d` | 448 | 440–460, frame depth |
| `head_gap` | 18 | 18–19, crate top to next runner underside |
| `tool_gap` | 3 | 3–4; actual case-top clearance is this value + 15 |
| `tool_runner_w` | 8 | Fixed left toolbox rail width |
| `frame_post_h` | 1300 | Fixed post height |

Container and stock sizes are fixed interfaces. Width follows `bay_w + tool_bay_w + 72`; column centres follow `crate_cx = −(tool_bay_w + 24)/2` and `tool_cx = (bay_w + 24)/2`. Post clearance is 4 per side at 308-wide bays, 2 at 304. At 304 the toolbox bearing becomes 6 left / 18 right, and foot clearance becomes 2 / 19.

For toolbox index `i = 0…7`, foot-bottom height is:

```text
tool_bottom(i) = 135 + sum(previous toolbox heights) + i × (tool_gap + 20)
```

Changing gaps does not change the 1479 frame height. At maximum gaps, the final crate/case tops are Z=1418/1428, leaving 17/7 below the top ring.

## Before building

Joints, runner fixings, caster mounts, bracing anchors and anti-tip restraint are not designed. No working load, safe drawer extension or loaded braking performance is established. Brakes and X straps do not prevent tipping with an extended loaded box; caster ratings do not establish cupboard capacity.

The [shopping list](BOM.md) specifies 20 × 4 steel, but CAD straps are 20 × 2. Revise crossing offsets and attachments before construction. Timber is spruce/pine, with beech left toolbox rails and plywood caster pads. The [original documentation](../rolling_eurobox_cupboard/README.md) records caster assumptions; its timber quantities do not apply here.

## Assembly guide and exports

Under `exports/rolling_eurobox_cupboard_columns/`:

- `assembly_instructions_A4.pdf`: four drawing-led A4 sheets with dimensions, cut lists and essential fit/safety notes.
- `runner_spacing_A4.pdf`: one-page runner layout for the workshop.
- Five current SVG sheets, plus assembly and `timber_only` STL exports.

Side views show the full ring depth: 24 mm front rail + 400 mm side rail + 24 mm rear rail.

Print PDFs at 100%; written dimensions govern. Regenerate the documents with:

```sh
uv run --no-project models/rolling_eurobox_cupboard_columns/assembly_instructions.py
```

The script reads native parameters, timber features and placement moves, checks the cut list and runner relationships, and refuses a changed default layout. It does not edit or regenerate the CAD design. Exports are untracked; the native source remains authoritative.

### Native CAD view edition

The separate four-page [native-view A4 guide](../../exports/rolling_eurobox_cupboard_columns/native_cad/assembly_instructions_A4.pdf)
uses SolidCraft's own hidden-line-removed vector DXF exports for the isometric,
plan, front, side and cropped runner details. Dimensions and labels are PDF/SVG
overlays from the saved design, not native SolidCraft drawing dimensions.
The original edition is retained; this edition writes only to `exports/rolling_eurobox_cupboard_columns/native_cad/`,
including its own runner sheet, five SVG sheets, seven DXF views and export provenance.

Regenerate under the workstation CAD lock with a finite process-group lifetime:

```sh
timeout --signal=TERM --kill-after=10s 15m flock -w 60 "${XDG_RUNTIME_DIR:-/tmp}/omp-heavy-verification-${UID}.lock" uv run --no-project models/rolling_eurobox_cupboard_columns/assembly_instructions.py --native
```

`native_views.py` exports from an independent CLI session without saving the design
or touching the desktop session. The exports use orthographic cameras, millimetres
and 0.01 mm curve chord tolerance; the generator checks frame projection extents
within 0.01 mm and verifies the source file hash remains unchanged.
Print at 100%; written dimensions govern. Physical fit and structural safety remain unverified.

Check the axonometric base-corner occlusion:

```sh
uv run --no-project models/rolling_eurobox_cupboard_columns/check_illustration.py
```


## Geometry checks

Recorded verification, 2026-11-13, SolidCraft CLI 0.40.1: saved-native reload and 9 standalone / 12 cupboard states passed, including gap endpoints and return to defaults. All 121 functional bodies had zero solid interferences across 244 candidate pairs. Front/isometric views were inspected; STL envelopes matched within 0.001 mm. These checks do not establish physical fit or structural safety.

`check.py` checks the saved native designs without changing the source. Run from the repository root under the workstation CAD lock:

```sh
timeout --signal=TERM --kill-after=10s 15m flock -w 60 "${XDG_RUNTIME_DIR:-/tmp}/omp-heavy-verification-${UID}.lock" uv run --no-project models/rolling_eurobox_cupboard_columns/check.py
```
