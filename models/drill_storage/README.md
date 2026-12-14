# Drill storage

Gridfinity holders for drill bits and other bit sets, one holder per tool set.
This is a SolidCraft port of the Build123D family
`build123d-models/models/drill_storage`.

Each holder is made of individually printed parts:

| Part | Material | Job |
|---|---|---|
| Base / guide | **ASA** | Rigid Gridfinity foot and guide bores that keep the tools upright. It never grips. |
| Insert / cartridge | **TPU** | Grips each tool on a short press-fit land. It clicks into the base and is keyed so it fits only one way. |
| Cover | **PETG** | Labelled cover that snaps over the base collar. The smooth cover needs no supports or glue. |
| Stackable cover (optional) | **PETG** | Lid body plus separately printed stacking lips, glued together. Its top receives another holder's full 4.4 mm foot. |

## Shared Gridfinity numbers

- Grid pitch 42 mm, foot pad 41.5 mm (0.5 mm clearance), corner radius R4.
- Foot profile: 0.7 mm 45° chamfer, 1.8 mm straight, 1.9 mm 45° chamfer,
  4.4 mm in total. Height unit 7 mm (1U).
- The stacking socket is 4.4 mm deep, so an upper holder's foot seats fully.
  Socket clearance is 0.22 mm. The lips widen to the full 42 mm pitch, which
  leaves about 0.14 mm mouth wall per side. The source treats these walls as an
  experimental exception that is not yet print-proven.
- Assembled cover heights are quantised to whole 7 mm units, so stacks keep a
  whole-unit pitch.

## Print poses

All parts are modelled in print pose with the build plate at `z = 0` and Z+ as
the build direction:

- Base: foot down.
- TPU insert: top face down.
- Smooth cover: roof down, mouth up.
- Stackable lid body: flat socket floor down.
- Stacking lips: socket mouth down, joint face up.

## Subfamilies

| Directory | Contents |
|---|---|
| [`upright/`](upright/README.md) | Upright wood, metal and stone drill holders. Each design holds base, insert, smooth cover and stackable cover as separate bodies. |
| [`upright_other/`](upright_other/) | Upright allen, dremel and hex holders. |
| [`sideways_and_bin/`](sideways_and_bin/) | Sideways wood and metal holders, and the general-purpose bin with its stackable lid. |

STL exports go to `exports/drill_storage/<subfamily>/`. These exports are
generated and untracked.
