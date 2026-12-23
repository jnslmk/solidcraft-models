# FeTAp 791-1 with trial 5 USB board

[phone.sc](phone.sc) is the editable SolidCraft 0.69.1 fit study. The burgundy exterior is a photo-based reconstruction. Internal hardware uses simplified fit envelopes. Use the existing phone for the conversion. No replacement housings or production drilling template are implied.

## References and registration

- The [Museumsstiftung specimen 4.0.32797](https://onlinesammlung.museumsstiftung.de/detail/collection/97f064bd-9e65-4b0a-8da9-39c7777dca2f) gives 230 W × 120 H × 165 D mm overall. The receiver supplies the width and height in this reconstruction. These dimensions exclude the flexible lead. The new bezel projects 2 mm beyond that depth.
- The [merged electronics](https://github.com/jnslmk/rotary-phone-usb/tree/386ff3c2ed5e4d240ad305913121cc4f8a31e8e0/hardware) supply the KiCad outline, trial 5 pins and holes, and generated board-3d.html placed courtyards, pad positions and nominal heights. The Python and Three.js viewer includes routing and pad detail. The CAD uses named mechanical bodies and features for fit, with 141 package envelopes, 15 test points and eight separate top land rings. Copper routing, solder, vias, thread forms, switch internals and loose peripheral wiring are omitted.
- With bells on the right, KiCad (x, y) maps to (x, −y) in mm. Positive Z faces the components. Rear shelf edge Y = 0. The pads touch Z = 0. The lower shell starts at Z = 0.5 and its inner floor remains at Z = 3. All parts stay in assembly pose. The two supplied photographs locate the bells to the right of the chamfer, the two pockets across the rear and the dial ahead of the board. The photo of the lid suggests a depth to width ratio near 0.8. The 202 × 165 base and 80 mm dial aperture are estimates. No internal heights follow from the museum dimensions.
- Measured inputs are the 43.2 mm ear pitch and 5 mm released / 11 mm pressed underside gaps. Trial centres (67.1, 21), (110.3, 21), Ø3.8, centre (89, 35.25) Ø2.2, and 20 × 5.5 slot starting (79.5, 48) are in KiCad coordinates. The eight isolated GU1 lands are Ø2.4 over Ø1.4 drills. These are board design values. The donor pins and holes may vary.

## Exterior study

The [museum photograph](https://onlinesammlung.museumsstiftung.de/detail/collection/f1577d32-77f9-4a77-b048-5558e8656ff9) and a [burgundy example](https://i.etsystatic.com/28261567/r/il/2f169d/7887150324/il_fullxfull.7887150324_mr8p.jpg) informed the arch, taper, dial graphics, stop, front grille and handset lead. The plain burgundy finish follows the supplied interior photos. The 310 mm crown radius, 142 mm palm cut, 230 mm waist radii, 25-turn cord pose and ten vent slots are visual estimates. The cord extends about 31 mm beyond the left end of the handset. Its ends are illustrative, with no strain-relief or flex analysis.

The timeline retains the original fit envelopes up to **Retire envelope bodies**. Later features replace the grip and dial centre and refine the existing shell and wheel. The transparent wheel is static. Its digits and card markings are raised graphic proxies. The card has blank write-in strips. Small legends, the true card printing and fine molding textures are omitted.

### Lower housing

The [underside photograph](https://kleine-technikwelt.de/media/images/fetap-791-1-ruckseite.jpg) informed the four feet, recessed screw heads, parallel grooves, grille and identification plate. The stamp is abbreviated. Foot and screw locations, grooves and radii are visual estimates. Screw heads have no modeled shanks or fastening bosses.

The **Lower shell profile** sets the front return. Its nominal slope starts at Z = 12 and recedes 8.5 mm toward the floor. A 6 mm round blends it into the front face. The 2.5 mm wall rolls into the floor with a 4.5 mm outer radius. The lip meets the cover at Z = 23.15. The former flat plate and separate rear apron are retired in the timeline. The bore follows the same port parameters in the new rear wall. Local decorative recesses thin the floor, so use this as a visual and clearance study only.

## Editing and fit

Drive the **Press** slider from 0 to 6 mm. The file opens pressed. The slider approximates the measured stroke as pure translation, without a pivot arc. Only the crossbar, follower and two lifters move in CAD. The inspection viewer also raises the receiver schematically. Hide Handset, Cord, both Caps and their shoulders to inspect the uncovered seats. The fixed outlines use fully constrained vertices. Edit the named features to refine the provisional shell and component geometry.

| Driver | Default | Exercised range | Meaning |
| --- | ---: | ---: | --- |
| deck | 14 | 13–14.5 mm | Board top above base bottom. Posts, hanger and plug follow. |
| portX | 32 | 31–33 mm | Rear centre from the extended left PCB edge, 44 mm from outside left at default |
| portD | 12 | 11.5–13.5 mm | Trial bore for an estimated Ø11.4 barrel |

Keep **deck** at 14 mm for the saved cable route. At 14.5 mm the horizontal lead touches the J1 plug envelope. The 15 mm endpoint in the CAD parameter comment is a rebuild stress test only. It produces 0.5 mm of overlap between the lead and plug. Reroute the lead before using a higher board position.

The rear wall is assumed flat over 180 × 17 mm, 2.5 mm thick, with centre Z = 13 mm. [Adafruit 6153](https://www.adafruit.com/product/6153) allows an 11–13.5 mm hole through up to 7 mm. The modeled barrel has 0.30 mm radial play and the nut envelope clears the cover by 2.25 mm. These numbers do not account for ribs or tool access. Leave the hole provisional. The 3 mm cable envelope runs along the left side to the six-position JST PH J1, avoiding the antenna. Its straight segments total about 108 mm of a nominal 175 mm harness. Slack storage, bend radii, strain relief and mating clearances need physical verification.

## Inspection results

Reloaded 251 closed bodies and 24 solved sketches with zero free dimensions. No timeline errors or warnings. Walked each parameter to both endpoints and back. The default assembly had zero detected interferences and no unchecked pairs. Driving Press in 1 mm steps from released through pressed found no moving-body clashes. The board measures 132.5 × 82 × 1.6 mm with 44 round drills and a slot. Volume 13,803.777 mm³ agrees with perimeter area less all openings within 0.001 mm³. Nominal stud play is 0.20 mm radial on both ears.

| Location | Model result in mm | Interpretation |
| --- | --- | --- |
| Hanger | 3.50 over SW1, 3.75 over C7 released | 17 packages inside the larger 37–141 by 24–43 trial sweep. No connector or probe pads there. Keep 1 mm reserve. |
| ESP32 | 3.10 high against 3.20 provisional limit | Only 0.10 margin. The modeled pocket floor is 40 above the board, an optimistic seat estimate that omits low ribs. Apply the lower limit in both low regions until verified. |
| Dial | Lower face 23.30 above PCB at J7 and 23.67 at J8 | Estimated 21 deep cylinder normal to the 2 in 7 slope. Shortest 3D gaps to bare headers 15.68 and 16.03 respectively. J3 is closest at 13.00. No peripheral plugs included except J1. |
| Bells | 16.31 from board to nearest gong, 5.70 from released bar, 0.54 from front gong to lower shell | Positions and diameters estimated. Check clapper motion separately. |

Existing molded plastic, metal gongs, FR-4 and connector bodies are reference geometry. The STL is a multi-body inspection export in working orientation, unsuitable for printing as one piece. Any future PETG fit coupons need separate print poses and calibrated print allowances. The preserved square board edges and flat mating faces represent the existing interfaces. No physical closure, electrical or fabrication test has been performed.
