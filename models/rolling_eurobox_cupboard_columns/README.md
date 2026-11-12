# Rolling Eurobox and Toolbox Pro cupboard

Authoritative editable source: `rolling_cupboard_columns.solidcraft`. This two-column derivative was made by copying the [original single-column rolling model](../rolling_eurobox_cupboard/README.md) and editing the copy in place; the original `models/rolling_eurobox_cupboard/rolling_cupboard.solidcraft` is unchanged. No generator is required. The dense-packing revision has **153 bodies and 343 geometric timeline features**, including **54 timber parts**, with no sketches.

Front is **Y−**, Z is up, and the floor is Z=0. All containers have their **400 mm sides running front-to-back along Y**, across two equally narrow bays. Toolbox cupboard occurrences are rotated **+90° about Z** from their unchanged standalone source orientation; their latches and front grip consequently face **X+**, not the cupboard front. These are purchased-container references in timber furniture, not printable enclosure designs.

## Layout and construction

- Default timber frame: **688 mm wide × 448 mm deep**, **1479 mm total height**. Frame width is `bay_w + tool_bay_w + 72`; exterior straps and caster motion are not included in this timber-frame width.
- **Left:** eleven crates, bottom-to-top **four 120 mm and seven 75 mm** boxes, on eleven pairs of 20 × 20 mm runners.
- **Right:** eight closed Toolbox Pro cases, bottom-to-top **175, 175, 175, 120, 120, 120, 120, 120 mm**: three TB 4316 and five TB 4311. See [the independent toolbox references](../auer_toolbox_pro/README.md) for published dimensions and approximation limits.
- Each toolbox rests on its **shell bottom, not its feet**, on two wall-flush longitudinal rails: **8 × 20 mm left** and **20 × 20 mm right**. The lowest pair is `frame_d − 48` long (**400 mm** by default), fitting between the bottom front/rear frame rails; the other fourteen rails are `frame_d` long (**448 mm**). The 16 `Tool_ledger_XX_Left/Right` bodies support the eight cases. Rail tops meet the modeled shell bottom at `tool_bottom + tool_foot_h` (**15 mm** above the foot bottoms); rail undersides are at `tool_bottom − 5`.
- Six posts form two bays, with top/bottom rings and middle rails. The four original caster assemblies are relocated to the frame; the original side and rear X straps follow its width. Their simplified geometry is retained, not structurally redesigned.
- Default X centres are **−166 mm** for the left column and **166 mm** for the toolboxes; the divider and toolbox Y centre are **0 mm**. Centres follow `crate_cx = −(tool_bay_w + 24)/2` and `tool_cx = (bay_w + 24)/2`.

## Editable dimensions and clearances

Dimensions are in millimetres. Purchased container sizes and section sizes are fixed interfaces, not fit knobs.

| Parameter | Default | Intended range / meaning |
|---|---:|---|
| `bay_w` | 308 | 304–308; clear left-bay width |
| `tool_bay_w` | 308 | 304–308; clear toolbox-bay width |
| `frame_d` | 448 | 440–460; frame depth |
| `head_gap` | 18 | 18–19; crate top to next runner underside; does not change frame height |
| `tool_gap` | 3 | 3–4; case top to next rail underside minus the fixed 15 mm foot height |
| `tool_runner_w` | 8 | Fixed left-toolbox-rail width; not a fit knob |
| `frame_post_h` | 1300 | Fixed frame-post height; not a packing/fit knob |

At default widths, nominal container-to-post clearance is **4 mm per side** in each bay; at minimum widths it is **2 mm per side**. This is envelope clearance, not a physical-fit guarantee. The frame height is independent of both gap parameters: `post_h = frame_post_h` and `top_z = base_z + rail_h + frame_post_h`, fixing the top-ring underside at **Z=1435 mm** and overall height at **1479 mm**. `head_gap` changes only the crate stack; `tool_gap` changes only the toolbox stack.

For toolbox index `i = 0…7`, counted from the bottom:

```text
tool_bottom(i) = 135 + sum(previous toolbox heights) + i × (tool_gap + 20)
```

At defaults, each crate/case top is **18 mm** below the next support underside: `head_gap` for crates and `tool_gap + 15` for toolboxes. The last crate top is **Z=1408 mm**, leaving **27 mm** to the fixed top-ring underside; the last case top is **Z=1421 mm**, leaving **14 mm**. At maximum gaps (`head_gap=19`, `tool_gap=4`), those tops are **Z=1418 / 1428 mm**, leaving **17 / 7 mm** respectively. The full frame remains **1479 mm** high throughout the documented ranges.

All 16 toolbox rails are flush to their bay walls: left X starts at `tool_cx − tool_bay_w/2`, with width **8 mm**; right X starts at `tool_cx + tool_bay_w/2 − 20`, with width **20 mm**. Both are **20 mm high**. Their nominal shell-bottom bearing widths are **4 mm left / 16 mm right** at the default 308 mm bay, increasing to **6 / 18 mm** at 304 mm. The modeled feet have strict lateral gaps to the rails of **4 mm left / 21 mm right** at defaults and **2 / 19 mm** at minimum bay width: there is **no foot contact**. Rails span Y=±`frame_d/2`, except the lowest pair's 24 mm end insets.

The global `tool_foot_l/w/h/end/front/rear` values are **30/23/15/20/37/8 mm**; each `Tool_XX_foot_h` references the global height. These are fixed photo-derived nominals, adjustable after remeasurement, not validated functional ranges. Approximate **2–3 mm photographic uncertainty** is not a manufacturer's tolerance. Common foot geometry across both height variants remains an assumption unless the photographed sample's product identity and both variants are confirmed; see [photo provenance](../../docs/auer-toolbox-pro-research.md#user-ruler-photographs--2026-11-12).

**Cases must slide out closed before their lids are opened.** No in-cupboard lid-open or raised-handle clearance is provided. Side-facing latches and grips may require withdrawing the case for access. The full individual closed heights, not reduced coupled-stack heights, determine the rail spacing.

## Construction limitations

The toolbox feet are approximate photo-derived envelopes, not replicas of the moulded bayonet hooks, cavities or ribs; the remaining shell, hinge and catch details are visual approximations. The rails target the **actual modeled shell-bottom face at `tool_bottom + 15`**, not its foot bottoms or a bounding-box proxy. The **4 mm default left bearing** is small relative to the photographs' **2–3 mm reading uncertainty**: check actual underside contact, ribs and loaded sliding/bayonet clearance on the real boxes before cutting timber. This is not a product bearing guarantee, construction approval or load approval.

The rails meet the divider and outboard front/rear post faces; the lowest pair also meets the bottom-ring faces. **No floating offset mounts, spacers or brackets are required by this layout.** Contact with frame faces is not an engineered attachment: fasteners, timber joints and support/load capacity are not designed or modeled, and no structural capacity or load rating is promised.

The original caster, bracing and anti-tip limitations remain: caster product ratings do not establish a cupboard rating; strap anchorage/tensioning, timber joints and mounting hardware are not designed. Relocating the original casters and widening the bracing is not a stability calculation. A tall rolling cupboard can tip when loaded cases are withdrawn; brakes and drawn X straps are not an anti-tip system. No safe extension, loaded braking performance or structural capacity is established. **This model is not construction approval.** Refer to the [original model documentation](../rolling_eurobox_cupboard/README.md) for retained stock, caster sources and component assumptions; its single-column timber procurement quantities do not apply to this wider derivative.

## Toolbox rail stock

For product quantities, links and prices, see the [Hornbach shopping list](BOM.md).

At the default 448 mm frame depth, each side needs **seven 448 mm pieces and one 400 mm piece = 3536 mm**. These quantities cover **only the 16 toolbox rails**, not the whole cupboard, hardware or shipping. Prices are the **2026-11-12** listing observations, not a fresh price check. The additional pair of crate runners is **not included** in this rail cost:

| Side | Selected stock | Purchase | Cost |
|---|---|---|---:|
| Left | [8 × 20 × 1000 mm planed beech, article 12712059](https://www.hornbach.de/p/holzleiste-buche-gehobelt-8-x-20-x-1000-mm/12712059/) | 4 × 1 m at €7.50; **Woodsellers online marketplace**, not HORNBACH store stock | €30.00 |
| Right | [20 × 20 × 2000 mm KONSTA pine, article 5485724](https://www.hornbach.de/p/konsta-quadratstab-kiefer-roh-2000-x-20-x-20-mm/5485724/) | 2 × 2 m at €5.35; sold by HORNBACH | €10.70 |
| **Total** | | | **€40.70** |

For the left stock, cut two 448 mm pieces from each of three lengths and one 448 mm plus one 400 mm piece from the fourth. The two right lengths supply **four 448 mm pieces**, then **three 448 mm plus one 400 mm piece**. With **3 mm kerf and up to 20 mm total end trim per length**, the latter cut needs at most **1744 + 12 + 20 = 1776 mm**, below 2000 mm. The cheaper 8 × 8 mm beech option was not selected because of its smaller vertical section; 10 × 20 mm oak would restrict the bay to at least 306 mm and was not selected. See [stock research and limitations](../../docs/auer-toolbox-pro-research.md#wall-flush-shell-bottom-support-and-stock--2026-11-12).

## Checks and exports

**Dense-packing revision verified — 2026-11-13, SolidCraft CLI 0.40.1:** saved-native reload and **9 standalone states / 12 cupboard states** passed, including both gap endpoints and restoration to defaults. The checks confirm the taller-first order, 11 crates / 8 cases, fixed 1479 mm frame, 18 mm default rail clearances, actual bearing faces and foot clearance. All **121 functional bodies** had zero solid interferences; all **244 candidate pairs** were checked. The native design has **153 bodies / 343 geometric features**. Front and isometric views were inspected; assembly and timber-only STLs were regenerated and their envelopes agree within **0.001 mm**. The revised design is saved and remains open in SolidCraft. The results below are historical.

`check.py` is the permanent **read-only** checker of the saved native models, not a generator. Run from the repository root under the workstation heavy-verification lock:

```sh
timeout --signal=TERM --kill-after=10s 15m flock -w 60 "${XDG_RUNTIME_DIR:-/tmp}/omp-heavy-verification-${UID}.lock" uv run --no-project models/rolling_eurobox_cupboard_columns/check.py
```

**Historical shell-bottom rail verification, 2026-11-12, before dense packing, SolidCraft CLI 0.40.1:** the saved-native checker passed **9 standalone states and 12 cupboard states**, checking the actual shell underside faces, side-flush rails, bottom bearing, foot clearance and then-documented parameter endpoints. All 14 then-current rails met both corresponding front/rear post faces. Exact interference checking found **zero overlaps among 109 functional bodies**, with all **222 candidate pairs** checked. The expected rail-only volume reduction was **741,120 mm³**; body/feature counts were unchanged. Front/isometric views were inspected in the connected desktop. That design was saved; assembly and timber-only STLs were regenerated and their envelopes matched within **0.001 mm**. These results do not verify the dense-packing revision or current exports. Physical bearing and fastener/load capacity remain unverified.

**Historical verification: the following 2026-11-12 results predate both the wall-flush, shell-bottom-bearing rail revision and dense packing.** With SolidCraft CLI 0.40.1, after saving and reloading all three native designs, `check.py` passed **9 standalone toolbox states and 12 cupboard states**, including the then-documented parameter endpoints and restoration to defaults. It checked actual bottom-face areas and asymmetric centres, independent case volumes/centres of mass, the then-current foot-bearing rail contact, clearances and clean timelines. The cupboard remained **141 bodies / 310 features**, and each standalone **7 / 22**.

In that historical revision, all **109 functional bodies** had zero solid interferences; all **192 candidate pairs** were checked. Isometric/front cupboard and isometric/underside toolbox views were inspected. All four STL files were regenerated; their envelopes agreed with that saved geometry within **0.001 mm** (maximum observed error **0.000245 mm**, using `finest` tessellation for the curved assembly). These results do not verify the latest rail geometry or current exports, physical bearing, attachments or structural safety.

**The older results below also predate the 2026-11-12 underside-photo and latest shell-bottom rail revisions.**

Verified on 2026-10-29 with SolidCraft CLI 0.26.1: the saved-native checker passed **9 standalone toolbox states and 12 cupboard states**, exercising the documented parameter endpoints and returning to defaults. All seven toolbox orientations, independent body volumes, direct rail contacts, modeled foot bearing and clean timelines matched expectations. The **109 functional bodies** (50 timber parts, 10 crates and 49 toolbox parts) had zero solid interferences; all 222 candidate pairs were checked. Isometric and front views of the revised desktop design were inspected. Assembly and timber-only STL exports were regenerated and their envelopes match the saved geometry within **0.001 mm**. Native geometry checks cannot establish physical fit or structural safety.

Assembly and `timber_only` STL exports are under `exports/rolling_eurobox_cupboard_columns/`; standalone toolbox exports are under `exports/auer_toolbox_pro/`. These are assembly-layout references, not furniture-print instructions. Native `.solidcraft` sources remain authoritative.
