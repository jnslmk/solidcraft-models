# drill_storage — upright ALLEN, BITS, BITS-double and DREMEL boxes

SolidCraft port of the Build123D `drill_storage` sub-variants `allen`, `hex.bits`, `hex.bits_double` and `dremel`
(1x1 / 1x2 Gridfinity upright boxes: rigid base + compliant insert + translucent cover). The wood/metal/stone
drill sets live in `../upright/`; the family README is `../README.md`. Same Gridfinity foot, cover bore (39.6 mm),
collar (39.2 mm) and cartridge (35.68 mm) as the family, so covers/bases interchange within a footprint.

The native `.solidcraft` files are authoritative. `gen/` holds the scripts that **created** them
(they build a command script and run it with `solidcraft-cli run … --save`; they never edit an existing design).
After editing a design, do not regenerate it unless the layout itself changes.

| design | footprint | bodies (print pose, z=0 bed) |
| --- | --- | --- |
| `drill_storage_allen.solidcraft` | 1x1, 8 hex keys 1.5–8 mm x 50 mm | Base, Insert, Cover, LidBody, StackLips |
| `drill_storage_bits.solidcraft` | 1x1, 16 hex 1/4" bits x 25 mm (4x4 grid) | Base, Insert, Cover, LidBody, StackLips |
| `drill_storage_bits_double.solidcraft` | 1x2, 36 labelled bits (4x9) | Base, Insert, Cover (the source has no stackable cover) |
| `drill_storage_dremel.solidcraft` | 1x2, 55 shank bores 1–3.1 mm | Base, Insert, Cover, LidBody, StackLips |

Materials: Base ASA (black), Insert TPU (black), Cover / LidBody / StackLips PETG (translucent).
Print poses: Base foot down, cavity up; Insert flat side down (grip lands at the bed), bores up; Cover and LidBody
roof (bed side) down, mouth up; StackLips socket mouth down, joint face up. All bodies are laid out along +X in one design
(`x_base 0`, `x_insert 50`, `x_cover 100`, `x_lid 150`, `x_lips 200` mm — parameters) with each body
standing on z=0. Stackable cover = LidBody + StackLips, glued (keyed crush cones + glue vents, as in the source).

Exports (STL, one file per body, at layout positions): `exports/drill_storage/upright_other/drill_storage_<variant>_<body>.stl`.

## Driving parameters (all in the design's parameter list; defaults)

| parameter | default | note / verified range |
| --- | --- | --- |
| `bit_len` | allen 50, bits 25, bits_double 25, dremel 50 mm | longest tool; drives cover height (quantised to 7 mm units). Verified: allen 40/60 → cover 38/59 mm; bits 20/40 → 24/45; bits_double 20/40 → 24/45; dremel 40/60 → 32/53 |
| `hole_depth` (allen, bits, bits_double) | 21 / 15 / 15 mm | guide-bore depth below the rim; `guide_floor = base_total − hole_depth`. allen verified 15 (cover 52) and 24 (cover 45) |
| `body_top` / `collar_h` | 18 / 12 mm (dremel 24 / 12) | seat shoulder; base_total 30 (dremel 36) |
| `hex_af`, `guide_af`, `land_fit`, `relief_fit`, `land_h`, `guide_ch`, `cart_ch` | 6.5 mm, see file, −0.05, 0.32, 3.5, … | fits; `guide_af` allen 6.99 (hex_af+0.49), bits 6.55 |
| `snap_protrusion` | allen 0.45, bits/bits_double 0.35, dremel 0.38 mm | cover bead (bits eased as in the source) |
| `stack_fit`, `joint_*` | 0.22, 0.4/−0.1/0.3 mm | stackable lid/lips joint |
| `x_insert … x_lips` | 50…200 mm | layout only |

Fixed (changing them breaks covers/bases already printed): `pad` 41.5, `inner_w` 39.6, `collar_w` 39.2, `cart_w` 35.68, `cavity_w` 36,
snap/groove profiles. The socket coordinates are frozen from the source (allen: 3x3 minus one at 12.4 mm pitch; bits: 4x4
at 8.468 mm; bits_double: 8.468 x 8.426 mm; dremel: 6 columns x ≤10 rows, 55 bores, 7 mm pitch with the source's
small-bore compensation). They are not parameter-driven beyond `hex_pitch` / `pitch_*`. Labels (cover text, allen
size legend, bits_double 36 wall labels) are engraved sketch text at fitted sizes taken from the source's `label_fit`
(numbers frozen as parameters); changing `bit_len` does not refit them.

## Verification (run)

Reference = the Build123D parts exported by the source (volumes via STL/STEP).

| part | source mm³ | port mm³ | bbox z (source = port) |
| --- | --- | --- | --- |
| allen Base / Insert / Cover / Lid / Lips | 33973 / 7833 / 8153 / 8353 / 1147 | 33982 / 7834 / 8165 / 8366 / 1147 | 30 / 8 / 45 / 45 / 4.7 |
| bits Base / Insert / Cover / Lid / Lips | 33966 / 5391 / 5029 / 5237 / 1147 | 33965 / 5391 / 5028 / 5237 / 1147 | 30 / 8 / 24 / 24 / 4.7 |
| bits_double Base / Insert / Cover | 66940 / 11309 / 8555 | 66990 / 11309 / 8562 | 30 / 8 / 24 |
| dremel Base / Insert / Cover / Lid / Lips | 85476 / 18926 / 16805 / 13189 / 2362 | 85481 / 19014 / 16799 / 13183 / 2362 | 36 / 8 / 46 / 32 / 4.7 |

XY bboxes match (41.5 square or 41.5 x 83.5 outer, insert 35.68 / 77.68 plus the 0.8 mm key rib on +X for allen/bits/bits_double).
Every body is one closed solid, 0 timeline errors, all sketches dof 0. Parameter endpoints above evaluated with
`solidcraft-cli eval --param` (design file untouched, so the default state is the saved file; its default evaluation was
repeated). The STLs were written from the saved files in independent CLI sessions; their mesh volumes/bboxes agree with the kernel
volumes within ≤0.05 % (tessellation).

Timeline warnings (benign): `FootB_chamfer_low` (bits_double, dremel) — the second foot's first piece is created
as its own body and then merged by the body join that follows; the final Base is a single solid.

## Deviations from the source / limits

- Dremel Insert is +0.46 % (+88 mm³) larger than the source; cause not isolated (source also logs "chamfer skipped" while building).
- Allen Cover/Lid +0.15 %; the other differences are ≤0.1 %. Mouth/lead-in cones are lofts/cones built from SolidCraft features, not the source's exact solids.
- Cover text uses Liberation Sans (Bold on bits_double walls), not the source's font; the engraved glyphs and label wall differ in detail.
- Cover roof edge keeps the source's R2.5 pillow fillet on the bed side (not the repo's default chamfer); LidBody uses the 45° bevel as the source. Rim chamfers (0.4 mm) are kept; the collar groove, seat, snap and key faces are mating and left square.
- bits_double has no stackable cover (none in the source).
- Not verified: physical fits (guide, TPU land, snap, glue joint), FDM printing, slicer supports-off check, hex vertex clearance against real bits.
- The `.solidcraft` files are large (3–30 MB) because the 55/36/16 sockets are many features; the dremel design takes minutes to rebuild.
