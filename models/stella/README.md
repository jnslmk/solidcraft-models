# Stella octangula LED sculpture

Native SolidCraft port of the FreeCAD Stella models
(`freecad-models/led_profiles/stella/`: `StellaCore.FCStd`, `StellaOffsetCore.FCStd`,
`StellaProfileClamp.FCStd`, `StellaOctangula.FCStd`). The sculpture is a stella octangula:
two interpenetrating tetrahedra built from twelve 1.5 m LED aluminium profiles. Eight printed
vertex cores carry the profile ends in integrated saddles, and 24 counter-clamps hold the
profiles with two M3 screws each, into heat-set inserts in the cores.

The native `.solidcraft` files are authoritative. Exports in `exports/stella/` are derived.

| File | Contents | Count in the assembly |
|---|---|---|
| `stella_core.solidcraft` | Base vertex core: organic triangular web, three saddles, six M3 insert bosses | 4 |
| `stella_offset_core.solidcraft` | Offset vertex core: the same saddles moved out by the 30.75 mm crossing offset | 4 |
| `stella_profile_clamp.solidcraft` | Counter-clamp: arch over the profile, two counterbored M3 clearance holes | 24 |
| `stella_lamp_simplified.solidcraft` | Non-printed stand-in for one 1.5 m LED lamp (profile, diffuser, endcaps, glands, cable stubs) | 12 |
| `stella_octangula.solidcraft` | Assembly: the four designs above as linked components | 44 occurrences |
| `check.py` | Read-only checks of the three printed parts (see Verification) | |

Material: PETG (not set on the bodies; SolidCraft's library has no PETG entry, so mass
properties use the default density of 1.29 g/cm³).

## Parameters

Each part has its own named, commented parameters. The source VarSet values are the defaults.
"Range" is the range that `check.py` walks (both ends and back to the default). Every other
parameter is either fixed by a mating interface, derived, or a reference value. The parameter
comments in each design list them all.

### Cores (`stella_core`, `stella_offset_core`)

| Parameter | Core default | Core range | Offset default | Offset range | Meaning |
|---|---|---|---|---|---|
| `BaseTriangleHeight` | 10.355 mm | 9–11.5 | 16 mm | 12–18 | Web thickness from print face to web underside |
| `ProfileEndShift` | 19 mm | 16–20 | 28 mm (fixed) | — | Saddle shift along the profile toward the vertex |
| `SaddleLength` | 12 mm | 11–14 | 12 mm | 10–16 | Saddle length along the profile (= clamp `ClampLength`) |
| `BedContactReach` | — | — | 25 mm | 20–27 | Flat print-face run from the web neck to each saddle |
| `BossFaceSetback` | 0.35 mm | 0–1 | 0.35 mm | 0–1 | Lower boss shoulder setback |
| `FastenerBossDepth` | 8 mm | 6–9 | 8 mm | 6–9 | Insert boss depth |
| `InsertPilotDiameter` | 3.8 mm | 3.6–4.2 | 3.8 mm | 3.6–4.2 | Through pilot for M3 × 4 × 5 mm heat inserts (start value, not a verified fit) |
| `BossFilletRadius` | 10 mm | 8–10 | 10 mm | 8–10 | Fillet at the outer boss roots |
| `BedChamferSize` | 0.4 mm | 0.2–0.6 | 0.4 mm | 0.2–0.6 | Port addition: elephant-foot chamfer on the bed perimeter |
| `AcceptedEdgeOffset` | — | — | 30.75 mm (fixed) | — | Crossing offset between the two tetrahedra's profiles |

### Counter-clamp (`stella_profile_clamp`)

| Parameter | Default | Range | Meaning |
|---|---|---|---|
| `ProfileRadius` | 13.05 mm | 12.5–13.5 | Measured profile/diffuser half-round radius |
| `NominalPreload` | 0.1 mm | 0–0.3 | Radial arch interference (inner arch = `ProfileRadius − NominalPreload`) |
| `OuterArchRadius` | 17.15 mm | 16.15–19 | Outer arch radius |
| `BossHeight` | 6 mm | 5–8 | Boss thickness from mating plane to screw-head face |
| `ClampLength` | 12 mm | 8–16 | Length along the profile (= core `SaddleLength`) |
| `ScrewClearance` | 0.25 mm | 0.1–0.5 | Diametral M3 clearance (bore 3.25 mm) |
| `CornerFilletRadius` | 1 mm | 0.5–2 | Port addition: fillet on the two exposed outer boss corners |
| `BedChamferSize` | 0.4 mm | 0.2–0.8 | Port addition: elephant-foot chamfer at the build plate |

`ScrewHeadPocketDiameter` (6 mm) and `ScrewHeadPocketDepth` (3.2 mm) keep the source values
and are not range-checked.

### Assembly

`stella_octangula.solidcraft` records the source `StellaAssemblyParams` as reference parameters:
`TetrahedronSide` 1603.33 mm, `ClampInsertion` 45 mm, `CrossingOffset` 30.75 mm,
`ProfileLength` 1500 mm, 24 clamps, two M3 screws per clamp. The occurrence placements are the
source's fixed link placements. They do **not** follow these parameters, or changed part
parameters. After changing a saddle or clamp interface, regenerate the placements and check them.

## Interfaces (fixed)

- **Saddle seat:** R13 seat for the 13.05 mm profile radius (0.05 mm under). The seat axis is
  13.05 mm from the saddle-section origin.
- **Clamp mating plane:** 15.55 mm from the saddle-section origin (`ClampTopY`). The clamp's
  boss faces sit on it.
- **M3 axes:** two per saddle, 40.17 mm apart (clamp `MatingScrewY` 20.085 mm), at mid saddle
  length, normal to the mating plane. In the cores they are through pilots for the heat inserts.
  In the clamp they are 3.25 mm clearance bores with Ø6 × 3.2 mm counterbores.
- **Square bosses:** 12 mm on both parts.
- **Crossing offset:** 30.75 mm between the profiles of the two tetrahedra at an offset vertex.
- Saddle length = clamp length = 12 mm. Change both together.

## Print poses

All parts are modelled in print pose: build plate at z = 0, Z+ is the build direction.

- **Cores:** the flat print face of the web is on the bed. The saddles and bosses open upward.
  Base core bbox ±80.253 × −61.395..77.609 × 0..21.713 mm. Offset core bbox
  ±97.497 × −71.35..97.52 × 0..30.207 mm.
- **Clamp:** stands on one end face. The arch section is in XY and the length runs along Z
  (bbox ±26.085 × 0..17.8 × 0..12 mm). The mating plane is y = 0.

The source STLs (`print/*.stl`) are in the FreeCAD assembly frame, not on the bed. The port
moves each part rigidly onto the bed. The assembly composes the source link placements with
the inverse of that move.

## Differences from the source

- **FDM edge finishing (port additions):** a 0.4 mm bed chamfer on all three parts, and R1
  fillets on the clamp's two exposed vertical boss corners. The saddle seats, clamp arch, boss
  mating faces and M3 bores stay square because they are mating or clamping surfaces. Without
  these features (timeline rolled back), the port matches the FreeCAD volumes within 0.0005 %.
- **Simplified lamp:** the stand-in lamp has the source profile's outer envelope: a flat top at
  16.8 mm, vertical sides, and a bottom arc of R13.05 about the profile axis. The profile is
  filled solid, but the source extrusion is hollow. The diffuser section is exact. The endcaps
  and glands are boxes and cylinders sized from the source bounding boxes. The lamp is for
  placement and clearance checks only, not for fabrication.
- The assembly is a single rigid group (dof 0), not a mechanism. Its placements are frozen
  from the source, as described above.

## Verification

- `python3 models/stella/check.py [core|offset|clamp]` reloads each saved design in an
  independent `solidcraft-cli` session. It walks every ranged parameter to both ends and back.
  In each state, it checks: timeline without errors or warnings, every sketch at dof 0, one
  closed single-shell body, bbox against the parameter formulas, and the M3 pilots/bores, saddle
  seats and clamp arch measured on the actual faces (diameter, axis direction and position
  within 0.002 mm). It also checks that the pilot volume scales with d², and compares the
  volume before the FDM chamfer with the FreeCAD source. All three parts pass: core −0.00046 %,
  offset core and clamp within 1e-7. The six through pilots total 90.9 mm in length.
- Exported STLs match the bboxes of the source print STLs exactly, after the move to the bed.
  STL volumes are within 0.05 % of the B-rep.
- **Assembly** (checked on the saved file):
  - All four links resolve. There are 44 occurrences and 128 bodies, no floating parts, no
    conflicts, and dof 0.
  - Placements match the source within 5e-13.
  - All 48 clamp bores are coaxial with 48 distinct core pilot axes (offset < 1e-12 mm), and
    the clamp and core mating planes coincide.
  - `contact.check` over the whole assembly finds no core–lamp, lamp–lamp, core–clamp or
    clamp–clamp overlap. The only overlaps are clamp–lamp, at every clamp, as described in the
    finding below. The same contacts occur with the source's own profile and diffuser STEP
    bodies in place of the stand-in lamp.

## Open findings and unvalidated fabrication

- **Clamp crown interference (inherited from the source):** in the source assembly the clamp
  arch centre is 0.65 mm above the clamp mating plane. That puts it 3.15 mm above the profile
  axis, which is 1.25 mm below the diffuser's arc centre. The R12.95 arch therefore reaches
  1.35 mm into the diffuser crown (and about 0.17 mm into the aluminium side walls). That is
  more than the 0.1 mm "light clamp" stated by the source. The port keeps the source geometry
  and placements. Check this on a printed clamp before fabrication.
- As in the source README, the following are **not validated**: PETG heat-insert fit
  (`InsertPilotDiameter` is a calibration start value), clamping force, screw length (choose it
  after a physical stack-up check), and sustained load. Print test parts first.
- Inspect the exported STLs in the slicer with supports off before printing.
