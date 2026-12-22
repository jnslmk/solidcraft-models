# Room ambient sensor enclosure

**78 × 56 × 39.2 mm closed, including the inset foot.** This warm off-white PETG case is for a stationary indoor desk sensor. The controller assembly drops in on edge. The separate MH-Z19B lies across the rear with its white terminal facing right. Both parts print exterior down.

| Measure | Rounded predecessor | Inset foot |
|---|---:|---:|
| Closed size, mm | 108 × 74 × 44.4 | 78 × 56 × 39.2 |
| Rectangular footprint, mm² | 7,992 | 4,368 |
| Bounding volume, cm³ | 354.84 | 171.23 |
| Combined CAD solid volume, cm³ | 63.86 | 36.62 |
| Projected vent area, mm² | 3,653 | 2,486 |

The closed envelope excludes the projecting plug and cable. Its volume falls **51.7%** and desk area falls **45.3%**. The comparison uses the rounded drop-in design, with saved file hashes starting `0c087d9743cc` and `4f108bb74f2a`. These are practical limits for this reference layout. The hand-built stack and jumper positions still need measurement.

## Files

- Edit and print from [room_ambient_sensor.sc](room_ambient_sensor.sc). It contains two native bodies, with the lid inverted beside the base.
- Inspect [room_ambient_sensor_assembly.sc](room_ambient_sensor_assembly.sc) with the lid hidden to see the electronics. It has a grounded base and eight as-built rigid joints. The enclosure is an independent snapshot. Apply edits to both documents before assessing fit.
- The [base STL](../../exports/room_ambient_sensor/base.stl) and [lid STL](../../exports/room_ambient_sensor/lid.stl) are untracked. Export each body separately at fine quality. Center each in XY and retain Z minimum zero. The native lid center is at X = case length + 20 mm. Print the matched pair.

## What limits the size

Use the USB side as the front (−Y), with X to the right and Z up. The original controller, perfboard, DHT22 carrier and SGP41 keep their relative positions and the −90° turn about Y. Their common datum is [26, −3.6, 21.4] mm. Rotating this stack flat would put its roughly 57 mm span upright before floor and lid allowances. Keeping the MH in its previous side bay would add a 24.4 mm saddle beside that span, before wiring or walls. Turning just the MH −90° about Z uses the space behind the DHT instead.

- **Length, 78 mm.** The 40 mm DHT carrier reaches X = −29. Four 1.2 mm leads turn around it at X = −35, leaving 1 mm to the left inner wall. On the right, the port ends at X = 28.7, just 0.3 mm before the R10 corner starts. A shorter shell would put the opening on the curve or crowd the wire turn.
- **Depth, 56 mm.** The front controller support reaches Y = −23.5 and the receptacle reaches −23.7. The rear saddle reaches +24.7. Inner walls are at ±25.6. The shield ends 1.35 mm ahead of the white terminal at defaults, or 0.65 mm after taking up both 0.35 mm pocket clearances. At the 29.5 mm shield limit that residual drops to 0.15 mm. Verify this corner before printing for a longer board.
- **Height, 39.2 mm.** A 2.4 mm floor, 6 mm support, 26 mm shield, 2.4 mm headroom and 2.4 mm lid set the height. The lowest jumper exits at Z = 17.59 above the MH housings at 14.5, allowing a 3.09 mm quarter turn. Lowering the stack tightens this bend. The rim follows changes in shield width and headroom.
- **Desk contact.** The sole occupies the first 0.8 mm of the floor. A 1.8 mm inset follows the rounded footprint. A 0.3 mm bed bevel leaves a continuous 73.8 × 51.8 mm R7.9 contact face. A 0.2 mm ledge and 1.6 mm 45° slope carry the wall out to full width. There is no separate pad, hollow bridge or extra height.

## Hardware and fit assumptions

See the [controller and DHT research](../../docs/room-sensor-board-research.md) and [gas sensor research](../../docs/room-sensor-gas-research.md) for sources, photos and remaining uncertainties. The rigid reference volumes match the rounded design. The wire routes changed.

| Hardware | Reference used, mm | Check on the actual unit |
|---|---|---|
| Wemos D1 mini | 34.2 × 25.6 × 1.6 PCB | Confirm mini format, header heights, USB variant and solder tails. |
| Attached prototype shield | 28.5 × 26 × 1.6, pitch 2.54 | Photographic estimate. Check edge lands and spacing to the D1. |
| DHT22 | 25 × 15.1 × 7.7 body on 40 × 16 carrier | Carrier length, header and grille position depend on the breakout. |
| SGP41 | 13 × 10.5 carrier, 2.44 × 2.44 × 0.85 package | The sensing face toward the shield is inferred. |
| MH-Z19B | 32.5 × 20 PCB, 39.30 ±0.30 overall with white terminal | Pins, solder, unused socket and upright jumper housings need separate space. |

**Wiring is the largest uncertainty.** The inherited second perfboard jumper housing passed through the SGP41 board. The fit study places that estimated housing on free 2.54 mm grid holes at local Y = −8.89 and local X = +1.27 and +3.81, beside the first pair at Y = −13.97. No sensor moves relative to its board. Verify the real exits, pin mapping and slack before using this layout. These positions are mechanical assumptions, not instructions to rewire or desolder the unit. A different fixed exit may require revising the route or enlarging the case.

All four leads turn around the left end. The short pair runs to the left MH pins, and the upper pair continues across to the right pins. Approximate centerline runs between housings are 74, 74, 103 and 102 mm. The brown drop uses a smooth spline to leave space for the horizontal turn. Measured cable shape, insulation stiffness and service slack take priority over these illustrative runs. Keep spare wire off the lid stops and diffusion windows.

### Supports, port and closure

- The D1 seats at Z = 8.6 in two blind-ended slots. A third, open slot holds the shield at 8.4. The 4.5 mm deep slots are 2.30 mm wide for 1.6 mm boards. Three short solid lid stops leave 0.25 mm above the bare lands. Adding 0.30 mm latch play gives 0.55 mm possible lift before loading the closure, well below slot depth. Check solder on both edges.
- Two saddles locate the MH in a 33.2 × 20.7 mm pocket at Z = 4.4. The 3.6 mm lips and 11.6 mm reliefs clear the pins and terminal. Modeled pin tails clear the floor by 1.5 mm. The lid does not retain this module. Keep it upright with slack leads. Inversion, carrying by the cable or stiff wiring can unseat it.
- The R4 port measures 11.6 × 14 mm centered at X = 22.9 and Z = 21.4. A 7 × 10 × 14 mm overmould and Ø4 lead clear the rounded corners, including 0.4 mm lateral travel and 0.7 mm vertical lift. The receptacle is 1.9 mm inside the inner wall. Check the actual plug shoulder and leave room for a relaxed external bend. There is no strain relief.
- The lid has a 1.4 mm print bevel and a 0.5 mm underside reveal with 1.9 mm bearing land. The mating walls follow R10 outside and R7.6 inside. Leave board seats, stop faces and latch lands square. The two 14 × 2.4 × 5 mm tabs and 15.2 mm blind seats center at X = −8, 3 mm down from the rim. Reversing the lid separates the tab and groove centers by 16 mm, so the beads miss the seats even with guide play.
- Each 45° bead projects 0.50 mm across a 0.30 mm guide gap. The wall spreads 0.20 mm at peak insertion and release. A 0.50 mm groove leaves 1.90 mm wall stock and 0.30 mm seated clearance. The wall supplies the compliance. Test the empty lid first.

### Compliance and stability estimates

The shorter rim will probably feel firmer even with less engagement. A fixed-ended rectangular strip model with a point load at the tab center gives peak surface strain of about **0.26%** for 0.20 mm travel, versus 0.17% for the previous 0.30 mm travel. Using the full header above the vents gives about **1.9×** the old force at equal modulus. For reproduction, take the distances from the load to the tangent ends as a = 21 and b = 37 mm (previously 32 and 52), thickness t = 2.4 and header height h = 8 mm (previously 9). With L = a + b, strain is 1.5 t L δ / (a² b) and force scales with h t³ L³ δ / (a b)³. The broad bead, grooves, flexible corners, printed layers and vent webs depart from this idealization. This estimate cannot predict release force or fatigue life. Try 0.15 mm engagement if tight and regenerate both parts.

For a provisional cable test, assume a flat desk, a light 35 g shell with its center biased 2 mm forward and no restoring weight from electronics. The front contact edge at Y = −25.9 gives **8.21 N·mm** restoring moment. Applying 0.10 N outward at Z = 21.4 and 0.10 N downward at Y = −70.1 produces **6.56 N·mm** about that edge. The cable line at X = 22.9 is within the straight part of the footprint. That load stays inside the support area. A larger tug can tip or slide the unit. Test the actual cable on the intended desk and check all corners for rocking after cooling.

### Air exchange

Seven vertical vents at each end, eight at the front and eleven at the rear use 5 mm pitch, 3.4 × 22.8 mm openings, R1.6 ends and 1.6 mm webs. Projected free area decreases by about 32%. The DHT grille faces the front slots. The nearest modeled lead clears its body by about 3.45 mm. The SGP sensing face has 3.65 mm toward the shield at defaults. Both MH windows have a clear 3 mm outward path in the model. A jumper curves close beside the upper window, so keep it off the face. The metal chamber is over 21 mm from the modeled antenna along X.

Allow about 10 mm outside the vents. Air the prints before loading gas sensors. Keep adhesives, solvent residue and direct sunlight away. Compare enclosed and open-air readings after warm-up under typical Wi-Fi load. Check temperature bias from the nearby chamber, VOC baseline, air exchange and RF reception on actual hardware.

## Editable parameters

All lengths are in mm. Ranges were checked independently at both endpoints and back to the default. Combined extremes require another fit check. Keep wall, floor and lid thickness at 2.4. The native `case_height` now follows `headroom` and `perfboard_width`.

| Parameter | Default | Range | Drives |
|---|---:|---:|---|
| `case_length` | 78 | 78–86 | Shell, sole, guides and left wire lane |
| `case_width` | 56 | 56–62 | Shell, sole, rim seats and port wall |
| `headroom` | 2.4 | 2.4–6.4 | Base height, stop lengths and vents |
| `foot_height` | 0.8 | 0.6–1.0 | Upright part of inset within the floor |
| `snap_engagement` | 0.20 | 0.15–0.25 | Radial overlap on each wall |
| `lid_clearance` | 0.30 | 0.25–0.40 | Guide gap and bead projection |
| `pcb_clearance` | 0.35 | 0.25–0.40 | Per-side PCB fit |
| `pcb_top_gap` | 0.25 | 0.15–0.40 | Vertical stop clearance |
| `co2_width` | 22 | 22–22.6 | Saddle span before adding wall thickness |
| `perfboard_width` | 26 | 26–28 | Installed height, stack center and USB height |
| `perfboard_length` | 28.5 | 28.5–29.5 | Shield slot and lid stop position |
| `perfboard_z` | 13.4 | 12.5–14 | Spacing within the intact stack |
| `outer_corner_radius` | 10 | 9–10 | Shared outer corners, interior and sole |
| `print_edge_chamfer` | 1.4 | 1–1.5 | Lid bed bevel |
| `dht_carrier_height` | 40 | 37–40 | Assembly-only carrier estimate |

## Printing and service

1. Print both parts in unfilled warm off-white PETG as exported, with a 0.4 mm nozzle, 0.20 mm layers, three walls, 15% infill and supports off. Remove strings in the grooves. Check the bed face on a flat surface.
2. With USB facing you, align both tabs left of center. Try the empty lid, pressing over the tabs until the seam is even all around. Release one side at a time with a thin plastic pick in the seam. Stop if the rim whitens, cracks or stays bowed.
3. With power unplugged, lower the MH into the rear pocket with its white terminal pointing right. Lower the intact stack vertically into all three slots. If already wired, guide the modules together with the MH leading and the slack loop clear of the walls. Confirm that pins clear the floor and the MH rests flat.
4. Route the leads, check the three top lands, close the lid and insert USB. Support the case while connecting. Confirm that neither board rocks or lifts. For removal, unplug first, open upright, free the wire loop and lift by the board edges. Lift the stack before the MH or guide them out together. Never pull on the sensors or wires.

## Verification

SolidCraft 0.51.2 reloaded both native files without timeline errors or warnings. The print design has 75 features and four fully constrained sketches. The populated model has 304 features and 12 fully constrained sketches, two enclosure solids and 74 reference bodies.

- Base volume 25,868.446 mm³, lid 10,747.892 mm³. The checks integrate the rounded shell, sole, slopes, openings, grooves, saddles, tabs and stops independently. Linear tolerance is 0.002 mm, native volume tolerance 0.002% and STL volume tolerance 0.02%. These are numerical checks, separate from printed allowances.
- The centered STLs have one connected, closed, outward-oriented manifold each. Bounds are 78 × 56 × 36.8 mm and 78 × 56 × 7.4 mm. In assembly coordinates, mesh subtraction in each direction gave zero difference for the base and under 0.001 mm³ for the lid.
- A separate default fit check compared the installed case meshes against 66 rigid reference bounding boxes and eight curved wire meshes. It checked vertical insertion and removal, longitudinal plug travel, wire interference and sampled lid closure. Only the two beads overlapped the rim during closing. Both clear when seated. The study treats soldered components as a fixed subassembly and does not simulate wire flex or prove hand access.
- OrcaSlicer with the Elegoo Centauri Carbon 0.4 mm standard profile and generic PETG reported no warnings and zero support material. Estimated model mass was 37.7 g, total filament 38.2 g and time 1 h 32 min. Layer review covered the foot transition, detent ramps, blind groove roofs, vent ends and USB roof. Check bridging and printed fit on a first pair.

Run the read-only native and STL checks from the repository root with both exports present. They leave the saved designs unchanged.

```sh
timeout --foreground 60m flock -w 60 "${XDG_RUNTIME_DIR:-/tmp}/omp-heavy-verification-${UID}.lock" \
  sh -c 'python3 models/room_ambient_sensor/check.py && python3 models/room_ambient_sensor/check_assembly.py'
```
