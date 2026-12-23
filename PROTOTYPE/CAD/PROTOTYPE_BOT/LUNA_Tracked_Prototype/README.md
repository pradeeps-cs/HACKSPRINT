# LUNA tracked prototype mechanisms

The assembly adapts the open aluminum-frame prototype to four LUPEX-style triangular belt pods. Each pod has a top-mounted drive motor. The CAD shows the external hardware in a single proposed operating pose, including the partly opened solar array. The isometric concept sheet is for visual reference. Use the CAD for the modeled geometry and dimensions.

## Open the CAD

| File | Use |
| --- | --- |
| `LUNA_Tracked_Prototype.FCStd` | Self-contained FreeCAD assembly. Expand the rover assembly to select the left and right track pods, legs, chassis, and payload groups. |
| `LUNA_Tracked_Prototype.step` | STEP assembly for import into SolidWorks, FreeCAD, and other STEP-capable CAD tools. Import it as an assembly to keep the component hierarchy. |
| `parts/*.step` | Separate solid part definitions. The assembly reuses the same track and leg designs at four corners. |
| `LUNA_Tracked_Concept.png` | Exterior concept sheet with a main view and top and rear insets. |
| `LUNA_Tracked_CAD_Preview.png` | Isometric render of the actual solids in the assembly. |
| `assembly_manifest.json` | Component file names and placements in millimeters. |

The FreeCAD assembly uses linked parts and static placements. There are no motion mates. To get a native SolidWorks assembly, import the STEP in SolidWorks and save it there.

The STEP and FreeCAD assemblies reopened with **15 subassemblies**, **326 placed components**, and **86 unique solid part files**.

## Mechanisms and the exterior parts that identify them

| No. | Mechanism | What it does | What to look for on the rover |
| ---: | --- | --- | --- |
| 1 | Crawler drive | Each top motor drives the upper sprocket through a short secondary timing belt. The sprocket moves the triangular track around two lower rollers. | Four motors, four secondary belt covers, and four treaded triangular belts. |
| 2 | Articulated leg | Pivoting links position the crawler pod relative to the chassis. The proposed linear actuator moves the linkage. | Paired aluminum links, through-pins, and the actuator barrel and rod. |
| 3 | Suspension | A spring and damper let the pod move over a bump and reduce oscillation after the impact. | Coil-over units mounted between the frame and the leg knee. |
| 4 | Steering | The left and right track groups turn at different speeds. Running the sides in opposite travel directions turns the rover in place. | Two left drives and two right drives. The same crawler motors perform steering. |
| 5 | Drilling | The spindle rotates the centered auger. A feed screw and guide rails let the carriage move vertically. | Drill tower, exposed guide rails, feed motor, spindle and center auger. |
| 6 | Sample collection | Material brought upward by the auger enters the proposed intake and moves down the chute into a removable cup. | Intake collar, angled transfer chute, drawer housing and cup. |
| 7 | Solar deployment | Two panel leaves pivot at the base and at the fold seam. The CAD shows a partly deployed pose. | Two visible photovoltaic leaves, hinge barrels, pins, stanchions and restraint latches. |
| 8 | Thermal management | Heat spreads from the electronics enclosure to exterior fins. In the ground prototype these fins exchange heat with the air. | Fin plates on the enclosure sides and an under-deck heat spreader. |
| 9 | Navigation and control | Sensors report surroundings and rover orientation. The controller sends drive commands and reports status. | Front LiDAR mast, front depth and rear RGB cameras, four cliff ToFs, IMU enclosure and controller box. |
| 10 | Scientific analysis | A sealed instrument bay reserves space to inspect a collected sample. The analytical method and instrument internals are open design choices. | Rear-side instrument housing, inspection window and removable lid. |
| 11 | Communications | The communications hardware carries telemetry to the operator and receives commands. | Rear whip antenna and the associated electronics enclosure. |

The estimated overall envelope is **1,673 × 1,530 × 1,746 mm** in the modeled pose. Motor and electronics shapes are mounting envelopes. The files show the physical layout and part breakdown. Belt tooth pitch, bearing and shaft fits, articulated joint travel, sample flow, solar actuation, heat rejection, science performance and structural strength require separate engineering checks before fabrication.

## Regenerate the assembly

Run `python build_prototype.py` with CadQuery 2.7 to export the STEP assembly, its part files and manifest. Run `build_freecad.py` with the FreeCAD 1.0 Python modules to generate the self-contained FreeCAD document.
