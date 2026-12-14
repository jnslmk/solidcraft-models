# Solder fume Levoit filter adapter

This adapter connects the ~100 mm flexible duct on the **outlet** of the S&P TD-250/100 SILENT fan to the open end of a cylindrical Levoit replacement cartridge. A ribbed end cap closes the other end. Air enters the cartridge core and leaves through the media. A short plug on each part centres it in the cartridge's inlet lip, and a flat flange presses on the end face. An M8 threaded rod down the core pulls the two parts together. The cartridge replaces the 121 × 121 × 30 mm H13 panel in [solder_fume_filter_housing](../solder_fume_filter_housing/README.md), which restricts the fan too much.

## Which cartridge

The brief named the Core 300-RF (Core 300/300S). The cartridge on hand measures a **163 mm inlet ID** with a **36 mm** wide end face. That gives **163 + 2 × 36 = 235 mm OD**, which doesn't match a Core 300-RF but does match the **Levoit Core 400S** cartridge. From the inlet outwards, the end face has a rigid white inner lip, a grey foam gasket ring and a rigid white outer rim.

| Cartridge | OD | Core / inlet ID | Height | Sources |
| --- | ---: | ---: | ---: | --- |
| Core 300-RF | 191–192 mm | 113–114 mm | 146–149 mm (Levoit lists 160 mm, probably with handle) | [KOMA HFLV300](https://www.mediamarkt.de/de/product/_koma-hflv300-filter-147343355.html), [PETOX](https://www.amazon.com/Replacement-Filter-LEVOIT-Purifier-Core300-RF/dp/B0BJ6NNRXJ), [Lowe's](https://www.lowes.com/pd/Levoit-8-in-W-x-6-3-in-H-x-8-in-L-Core-300-rf-Non-HEPA-Air-Purifier-Filter/5014545389) |
| Core 400S-RF | 235–236 mm | ~164 mm | 248–252 mm | [Kohl's (Levoit)](https://www.kohls.com/product/prd-6853537/levoit-levoit-core-400s-replacement-filter.jsp), [Janitorial Depot](https://www.janitorialdepot.com.au/products/air-purifier-filter-for-levoit-core-400s), [Bluesky BS778](https://blueskyfilter.en.made-in-china.com/product/SOItcpdUnzWP/China-High-Performance-Latest-Cartridge-Air-Filter-Compatible-for-Levoit-Core-400s-RF-Air-Purifier-Activated-Carbon-Filter.html) |

The two measured values drive the design: `inlet_id` and `end_width`, from which `filter_od` is derived. The listed OD and height agree with each other within 2 mm. Only one listing gives an ID, and it agrees with the measured value. Levoit's manual says to fit the genuine filter "with the handle facing up" ([ManualsLib](https://www.manualslib.com/guide/3187123/levoit-core-300-true-hepa-air-purifier-manual.html)), so one end of a genuine filter may be closed. Some aftermarket filters are open at both ends.

## Flow direction

The Levoit cartridge is designed for outside→in flow. Mounting it on the fan outlet reverses the flow, so the carbon layer sees the air before the HEPA layer, and the pre-filter mesh ends up on the clean side. Below 137 Pa, the media and pleats should cope with the reversed load. Two drawbacks remain: flux residue collects in the fan, and a leak at a seal pushes unfiltered fumes into the room. The alternative was a shroud upstream of the fan that keeps Levoit's flow direction. For this 235 mm cartridge it needs an enclosure about 265 mm wide. That is wider than the Centauri Carbon's 256 mm build plate, so the enclosure would have to print in segments, and it takes about 3× the plastic. The outlet mount was chosen.

## Fit and assembly

- **Hose side** — identical to the filter housing and hood spigots: 97 mm OD and 91 mm bore, with a 28.8 mm straight clamp land. A 1.2 mm lead-in brings the tip to 94.6 mm OD. Clamp the hose with a hose clamp.
- **Centring** — a 162 mm plug goes 8 mm into the 163 mm inlet lip, leaving 1 mm diametral clearance, and has a 1 mm entry chamfer. The plug only locates the part. It must bear on the rigid lip, not on the pleats or carbon. Check how far the lip reaches into the core, and set `plug_depth` short of the media.
- **Seal** — the adapter has an integral Ø190 mm shoulder. Its flat land runs from radius 81 to 95 mm. The photo suggests a 3 mm rigid lip followed by 14–15 mm of foam. That gives about 10.5 mm of radial foam contact when centred. The outer white rim remains exposed. Check that the foam stands proud of the rigid lip and compresses evenly before the lip bottoms out.
- **Transition** — the 91 mm bore opens to 158 mm over 71 mm (25.3° half-angle), then continues at constant diameter through the pilot without a step.
- **Tie rod** — an M8 rod runs along the axis of the core. It takes up 0.24 % of the 163 mm core.
  - **Adapter end:** the rod screws into an M8 nut (ISO 4032, 13 mm across flats) held in a slot in a central hub. It stops on the floor of a blind hole 2 mm past the nut, so the nut's full height is engaged.
  - **Hub** — three 1.9 mm radial ribs transfer the pull into the diffuser and its thickened shoulder. The 500 N clamp load is a design target. Deflection, layer strength and long-term creep under load remain untested.
  - **Cap end:** the rod passes through the cap. A washer (ISO 7089, 16 mm) and an M8 wing nut (DIN 315, 39 mm span, 20 mm tall) sit in a cone-shaped recess under the cap. The cap still stands flat on the table.
- **End cap** — the 2 mm plate has a Ø191.2 mm rim. The 0.6 mm top chamfer leaves a Ø190 mm flat sealing face matching the adapter. Six ribs, each 2.4 mm thick and 19 mm tall, connect the centring plug to the conical boss along their full height. This assumes the far end is open with the same inlet and foam band. Check both ends before printing. A closed end needs a different cap interface.

### Rod and hardware

| Item | Size |
| --- | --- |
| Threaded rod | M8, DIN 976-1, **cut to 253 mm** |
| Hex nut | M8, ISO 4032 (DIN 934), captured in the adapter hub |
| Washer | M8, ISO 7089 (DIN 125), 16 mm OD |
| Wing nut | M8, DIN 315 |

The 253 mm rod stops against the blind floor 7.9 mm behind the adapter sealing face. With the new 2 mm cap plate, its lower tip sits H + 9.9 mm − 253 mm above the table, where H is the clamped distance between gasket faces. For H = 246–252 mm (248–252 mm cartridge and up to 2 mm total compression), the tip clears the table by 2.9–8.9 mm. The washer underside is 22.4 mm above the table, leaving at least 13.5 mm of rod below the washer. Nominal wing tips clear the table by 2.4 mm.

### Assembly

1. Push the hex nut sideways into the hub slot, flats up and down. The slot opens between two ribs, on the flat side of the hub, and you reach it through the plug opening.
2. Screw the rod into the hub from the plug side until it stops, about 15 mm in.
3. Stand the adapter on its spigot, with the rod pointing up. Lower the cartridge over the rod until its lip sits on the plug.
4. Lower the cap, plug down, onto the cartridge. Guide the rod into the boss before the plug enters the lip. Seat the plug without forcing it.
5. Put the washer and wing nut on the rod in the recess. Tighten only until the foam seals evenly. Stop if the plate bows, the lip bottoms out or the rod touches the table. Recheck after the first day for creep.
6. Turn the stack over so it stands on the cap, then clamp the hose to the spigot.

At 137 Pa the air in the core pushes the parts apart with about 2.9 N, which the rod holds easily. The rod's tension, not the adapter's weight, keeps the foam compressed.

## Print

Print the one-piece adapter spigot down, with the shoulder and plug up. Print the end cap separately, plate down. Centre each part at Z = 0 with supports disabled. Separate Jayo PLA Filter Housing projects are available for the [adapter](../../exports/solder_fume_levoit_adapter/levoit_adapter_190_PLA.3mf) and [end cap](../../exports/solder_fume_levoit_adapter/levoit_end_cap_190_PLA.3mf).

OrcaSlicer 2.5.0-dev estimates for the Elegoo Centauri Carbon 0.4 nozzle use 0.20 mm layers, two walls and 15% infill. All four current slices reported zero warnings.

| Part and pose | Filter Housing / Jayo PLA | Standard / Generic PETG |
| --- | ---: | ---: |
| Adapter Ø190 × 110.2 mm, spigot down | 140.40 g · 3h 14m 21s | 143.39 g · 4h 08m 46s |
| Previous one-piece adapter | 330.42 g · 5h 46m 08s (re-sliced) | 337.53 g · 8h 55m |
| End cap Ø191.2 × 30 mm, plate down | 91.32 g · 2h 10m 09s | 93.38 g · 2h 38m 28s |
| Previous Ø237 mm end cap | 132.45 g · 2h 56m 31s | 134 g · 3h 37m (prior slice) |

To reproduce, flatten inherited settings parent first, applying each child last. Use the Elegoo machine and process profiles, and include OrcaFilamentLibrary for the SUNLU PLA+ parent of Jayo. Run once per STL and profile with separate output directories.

```sh
orca-slicer --load-settings "machine.json;process.json" --load-filaments filament.json --slice 0 --outputdir "$out" "$stl"
```

- **Body** — the 0.88 mm radial wall follows the diffuser until a 45° flare carries the sealing land. The shoulder prints without a bridge.
- **Ribs and hub:** the ribs rise inward at 45° from the diffuser wall to the axis. The hub's underside is a 45° cone that starts inside the rib junction, so neither needs support.
- **Nut slot:** its roof is a 13.4 mm bridge. The flat on the hub's slot side keeps full side walls under that bridge all the way to the slot mouth. Without the flat, OrcaSlicer reported a floating cantilever there.
- The PLA preset uses an 8 mm outer brim.

**End cap:** the recess under the cap is a 45° cone and its ceiling is a small ring-shaped bridge. The boss outside is also a 45° cone.

Edge finishing:
- **Adapter:** the spigot tip has its 1.2 mm lead-in outside and a 0.5 mm break inside. Each plug tip has a 1 mm lead-in.
- **Cap:** the plate has a 0.6 mm top break and a 0.4 mm bed chamfer.
- **Rod holes:** both have a 1.5 mm 45° lead-in.
- **No fillets needed:** the outsides are round.
- **Left square on purpose:** the sealing land and the plug root stay square. The recess mouth meets the bed at an obtuse 135° edge, which needs no chamfer.

[Editable SolidCraft design](levoit_adapter.sc) · [Adapter STL](../../exports/solder_fume_levoit_adapter/levoit_adapter.stl) · [End cap STL](../../exports/solder_fume_levoit_adapter/levoit_end_cap.stl) · [Checks](check.py)

## Parameters

Favourites are marked ★. The hose parameters keep the names and values from `filter_housing.solidcraft`. Change them in both designs together.

| Parameter | Default | Checked range | Purpose |
| --- | ---: | ---: | --- |
| `inlet_id` ★ | 163 mm | 155–170 mm | Measured inlet lip ID; the plug centres in it. |
| `end_width` ★ | 36 mm | 30–40 mm | Measured end-face width; `filter_od = inlet_id + 2 × end_width`. |
| `plug_clearance` ★ | 1 mm | 0.8–2 mm | Diametral plug clearance in `inlet_id`. |
| `plug_depth` ★ | 8 mm | 4–14 mm | Plug length into the lip; keep it short of the media. |
| `plug_wall` | 2 mm | 1.6–3 mm | Plug wall at the tip; sets the diffuser exit. |
| `plug_lead_in` | 1 mm | 0.5–1.5 mm | Plug tip entry chamfer. |
| `land_t` | 1.2 mm | 1–1.6 mm | Integrated shoulder thickness. |
| `land_reach` | 13.5 mm | 11.5–15.5 mm | Radial reach beyond the inlet. The high endpoint exceeds 150 g in PLA. |
| `skin` | 0.88 mm | 0.85–1.2 mm | Radial diffuser wall. |
| `rod_clearance` | 0.6 mm | 0.3–1 mm | Diametral clearance of both rod holes. |
| `nut_clearance` | 0.4 mm | 0.2–0.8 mm | Nut slot clearance on width and height. |
| `rod_lead_in` | 1.5 mm | 1–2 mm | 45° entry funnel on each rod hole. |
| `hub_r` | 13 mm | 12–15 mm | Adapter hub radius. |
| `hub_roof` | 6 mm | 5–8 mm | Hub material above the nut; carries the rod load. |
| `rib_t` | 1.9 mm | 1.8–3 mm | Adapter rib thickness. |
| `cap_plate` | 2 mm | 1.8–3 mm | End-cap plate thickness. |
| `recess_h` | 24 mm | 23–28 mm | Wing-nut recess height; below 23 mm the wing tips touch the table. |
| `boss_wall` | 8 mm | 7.5–10 mm | Horizontal wall of the cap boss around the recess. |
| `boss_roof` | 6 mm | 5–8 mm | Cap material above the recess; the washer bears on it. |
| `cap_rib_t` | 2.4 mm | 2–3 mm | End-cap rib thickness. |
| `cap_rib_h` | 19 mm | 16–20 mm | End-cap rib height above the plate. |
| `hose_lead_in` | 1.2 mm | 0.8–1.4 mm | Spigot tip chamfer (to 94.6 mm). |
| `rim_chamfer` | 0.6 mm | 0.4–0.8 mm | Outer edge break. |
| `bed_edge_break` | 0.4 mm | 0.3–0.5 mm | End-cap bed perimeter chamfer. |
| `rod_d`, `nut_af`, `nut_h`, `washer_d` | 8, 13, 6.5, 16 mm | fixed | M8 hardware; change them together for another size. |
| `rib_embed` | 0.35 mm | fixed | How far the ribs run into the diffuser wall. |
| `hose_od`, `wall`, `spigot_h` | 97, 3, 30 mm | fixed | Shared hose interface. |

The 45° shoulder reaches its outer radius `seat = inlet_id/2 + land_reach` at `z_cone`, 71 mm above the spigot. The derived `rise` and `neck` locate the intersection with the diffuser wall. Adding `land_t` gives the gasket plane `z_land`. The hub top remains 1 mm below the plug tip. The cap sits at `cap_x` for display.

All features use native expressions and primitives, with no free sketches. Each range is checked individually. The cap follows the same sealing radius as the adapter. Its outer radius is `r_out = seat + rim_chamfer`. The rib origin `cap_rib_r0` is 1 mm inside the boss at the rib top. The final recess cut clears the buried roots.

## Verification

`python3 models/solder_fume_levoit_adapter/check.py [--export]` reloads the saved design with `solidcraft-cli`. It exercises 24 adjustable parameters individually at both endpoints and back to nominal (72 changes). The two closed bodies must match independent volumes within 0.02%. The calculation subtracts the bore and diffuser from the stepped shell, integrates hub and rib sections through the conical and cylindrical regions, and accounts for the annular sealing land. It also checks cap overlaps, bounds, 45° ramp, rib burial, hardware clearances, nominal foam overlap and exposed plug length. Geometry-based chamfer rebinding is allowed during the walk only.

With `--export`, the checker writes both STLs and verifies manifold connectivity, volume within 0.1%, and vertex rings at the spigot, shoulder, pilot, seal, rod stop and cap interfaces. Section and isometric views supplement these checks.

**Untested:**
- Physical fit on the real cartridge: how far the rigid lip reaches, and whether the far end is open.
- Whether the cartridge's end caps and pleat pack take the rod's axial load without distorting.
- Far-end gasket location, foam compression, seal quality, cap deflection and long-term PLA creep under clamping load.
- The printed nut slot fit, and finding the cap hole with the rod tip during assembly.
