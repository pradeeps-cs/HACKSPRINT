# Detailed 12-month roadmap

[Overview](README.md) · [Validation and review checklist](VALIDATION.md)

## Scope and roles

**Core delivery:** Four LUPEX-style track pods with independent left and right drive, a college-built frame and center drill, front and rear cameras, LiDAR and IMU, a protected power system, a web dashboard, waypoint navigation and a labeled sample of regolith simulant. A physical drill-cycle demonstration means the prototype collects visible simulant into a cup and retracts on command. It establishes no measurement of lunar water.

**Stretch work:** Active leg adjustment, solar deployment and charging, science instrumentation, or an ML depth-hazard advisory. The CAD may show these features earlier. They enter the physical demo only after the core rover passes its release tests.

| Role | Owns |
| --- | --- |
| Systems lead | Requirements, interfaces, procurement decisions, review gates and integration schedule |
| Mechanical lead | Track, frame, suspension, drill, sample cup, fabrication drawings and guards |
| Electrical and firmware lead | Battery, protection, power rails, harness, encoder firmware, motor drivers and emergency stop |
| Autonomy and simulation lead | Gazebo, ROS 2, calibration, odometry, obstacle map, planning and drill supervisor |
| Web and test lead | Dashboard, data capture, automated checks, test demonstrations and report evidence |

A small team can combine roles. Assign one named owner and one reviewer per release gate. Keep every hardware or software change tied to a commit, CAD revision or BOM revision.

## Year at a glance

| Gate | Deadline | Decision |
| --- | --- | --- |
| G1 · Design ready | End of Month 3 | Confirm the design and compatibility evidence before ordering or fabricating custom parts. |
| G2 · Manual rover ready | End of Month 6 | Demonstrate a guarded rolling chassis, reliable stop behavior and verified power rails before supervised autonomy. |
| G3 · Integrated rover ready | End of Month 9 | Complete a supervised drive-to-site, stop, drill, collect and retract cycle on the lab course. |
| G4 · Review release | End of Month 12 | Publish the recorded demonstration, final build package and measured results. Name each outstanding limitation. |

## Q1 — Requirements, simulation and design

### Month 1 — Define the mission and reproduce the simulator

- **Week 1:** Agree on the lab mission. Define terrain class, operating area, target runtime, max speed, expected incline, sample method and team roles. Draw the rover’s stop boundary and specify what counts as a successful demonstration.
- **Week 2:** Start the supplied Gazebo package on the review computer. Record ROS 2 and Gazebo versions, launch logs and the exact Git revision. Check camera, LiDAR, odometry, IMU and joint feedback.
- **Week 3:** Record manual drive, waypoint drive, obstacle response and a simulated drill/retract. Label simulated telemetry and sample results in the footage.
- **Week 4:** Finish the mission block diagram and assign interface owners. Open one issue for each failed or unverified behavior.
- **Output:** Requirements and evidence baseline. Course map, launch procedure, demo recording, and reproducible issues.
- **Owner:** Systems and autonomy.

### Month 2 — Refine the mechanical and electrical design

- **Week 1:** Measure the planned track spans, motor space, center-drill bay and battery tray. Check that all four track pods fit at full suspension travel. Review the stability of the drill and sensor mast.
- **Week 2:** Compare candidate motors and belt ratios using expected rover mass, speed, slopes and drivetrain losses. Check motor rated and stall current, shaft and gearbox loads, belt pitch, bearings and tensioning range.
- **Week 3:** Complete the power budget and wiring diagram. Verify the proposed 25.6 V pack’s 29.2 V full-charge compatibility, transient headroom, branch protection, stop circuit, conductor sizing and DC–DC converter ratings.
- **Week 4:** Freeze camera and LiDAR positions, cable entry, connectors and the ROS topic contract. Decide whether to keep the existing Gazebo contact model for software testing or develop a validated track-contact model as a separate task.
- **Output:** CAD revision with fit checks, electrical schematic, motor and battery selection sheets, and interface diagram.
- **Owner:** Mechanical and electrical.

### Month 3 — Design review, quotes and fixtures

- **Week 1:** Have a college lab supervisor review the drill guard, drive isolation, battery mounting, connectors and fault response. Confirm the planned fabrication process and available tools.
- **Week 2:** Obtain current vendor quotes for exact SKUs and compare lead times. Verify India shipping for imports. Identify substitutes and update subtotal, unpriced items, shipping, tax and contingency separately.
- **Week 3:** Prepare manufacturing drawings for the frame, pods, suspension brackets and guarded drill fixture. Create a bench checklist for every actuator and power rail.
- **Week 4:** At **G1**, approve the critical BOM items only after checking motor current, full-pack voltage, mounting compatibility and vendor lead time. Place long-lead orders after approval.
- **Output:** Reviewed drawings, priced procurement list, safety review notes and approved G1 decision.
- **Owner:** Systems with lab, mechanical and electrical leads.

## Q2 — Bench tests and rolling chassis

### Month 4 — Test power and one track module

- **Week 1:** Build and check the isolated low-voltage electronics harness. Label conductors and connectors. Verify stop/reset logic with motors disconnected.
- **Week 2:** Use a protected bench supply to test one drive motor, controller, encoder and track pod. Measure unloaded and representative loads plus startup current. Check speed agreement, tension, noise and temperature.
- **Week 3:** Add the matching battery/BMS and charger only after confirming ratings. Test protected power rails and stall prevention with the lab supervisor. Check that an actuator stop leaves the operator informed.
- **Week 4:** Fit one pod to its leg and damper and check clearance across intended travel. Record dimensions and fixes before building the other three pods.
- **Output:** One tested drive pod, power and fault log, motor sizing revision and repeatable bench setup.
- **Owner:** Mechanical and electrical.

### Month 5 — Fabricate the frame and drill fixture

- **Week 1:** Build the open-frame chassis, mount battery and controller trays, and mark the center drill and sensor datums.
- **Week 2:** Assemble four pods and fit suspension. Check left/right polarity and encoder sign. Rotate each track by hand to look for rub, poor tension and interference.
- **Week 3:** Build the college drill fixture and collection cup separately. Add travel limits and a stop procedure. Characterize spindle and feed current during guarded bench trials in approved simulant.
- **Week 4:** Connect the controller and motor harness to the chassis with the drill isolated. Run short supervised movement tests with drive limits.
- **Output:** Rolling chassis assembly, guarded drill fixture, inspection photos and initial current measurements.
- **Owner:** Mechanical and electrical.

### Month 6 — Manual control release

- **Week 1:** Mount the front depth camera, rear camera, LiDAR, IMU and cliff sensors. Record sensor mounting positions, coordinate frames and cable routing.
- **Week 2:** Integrate Jetson/ROS 2, the microcontroller and the dashboard. Show side-by-side camera views and LiDAR, confirm timestamps, and record an entire manual test run.
- **Week 3:** Test stop/reset, disconnect, stale telemetry, low-voltage warning, turning and track retention under supervision. Log temperatures and compare them with confirmed component limits.
- **Week 4:** At **G2**, accept the manual rover only after wheel/track polarity, emergency stop, sensor-freshness behavior and power rails meet the validation checklist. Keep the drill isolated until its bench gate passes.
- **Output:** Named manual-drive software tag, rolling demo recording and hardware stop test log.
- **Owner:** Electrical, autonomy and web/test.

## Q3 — Autonomy and integrated sampling

### Month 7 — Calibrate sensors and localize on a test course

- **Week 1:** Measure track spacing and distance-per-encoder-count. Record straight runs and turns to estimate how track slip affects odometry.
- **Week 2:** Align LiDAR, IMU and cameras to the rover frame. Check static alignment against objects at known positions. Calibrate cliff-sensor behavior on a protected drop-off jig.
- **Week 3:** Collect sequences on a surveyed lab course. Compare odometry with measured landmarks, and document drift rather than treating simulation pose as physical ground truth.
- **Week 4:** Update the local obstacle map from physical scans. Keep sensor faults visible in the dashboard. Use calibrated odometry plus mapped obstacles as the baseline and scope an EKF or SLAM only if the baseline shows a measurable gap.
- **Output:** Calibration files, sensor frame diagram, labeled runs and a short drift/error report.
- **Owner:** Autonomy and electrical.

### Month 8 — Prove supervised waypoint navigation

- **Week 1:** Transfer the A* route planner and footprint inflation to a measured test course. Keep planning cost and forward speed limits configurable and versioned.
- **Week 2:** Run matched straight, turning and obstructed routes. Log goal position error, completion, stops, elapsed time and operator interventions.
- **Week 3:** Introduce controlled obstacles on a fixed course. Verify stop behavior before permitting a replan. Check that the rover remains stopped when no safe detour exists.
- **Week 4:** Run regressions for link loss, stale odometry, invalid scan and blocked start/goal. Release supervised autonomy only after safety cases pass.
- **Output:** Manual-versus-auto comparison, raw rosbags, route overlay, obstacle test video and software tag.
- **Owner:** Autonomy and web/test.

### Month 9 — Integrate the center drill and collect a sample

- **Week 1:** Mount the guarded drill fixture in the center bay. Recheck stability, cable routing and rover clearance along the feed stroke.
- **Week 2:** Verify spindle RPM, measured feed, travel limits and retract behavior. Enforce the rule that drive is stopped during a drill cycle. Keep the physical depth target tied to the bench fixture rather than the simulation’s nominal stroke.
- **Week 3:** Run supervised **Drill Here** and **drive-to-site then drill**. Collect simulant into a marked cup. Record collection mass, time, feed depth, spindle current, and whether retraction completed.
- **Week 4:** At **G3**, complete an end-to-end mission and repeat the cancel/retract and timeout cases. Separate measured sample properties from synthetic simulation fields in the dashboard and report.
- **Output:** Integrated prototype demo, sample photos, feed/RPM plots, and repeatability results.
- **Owner:** Mechanical, electrical and autonomy.

## Q4 — Reliability, evaluation and judging

### Month 10 — Reliability and recovery

- **Week 1:** Run multiple consecutive course and drill cycles. Inspect belts, mounts and guides for changes. Keep a fault log with reproduction steps and fixes.
- **Week 2:** Measure battery energy, net runtime and peak draw across the agreed test mission. Run a thermal check at the highest approved sustained load.
- **Week 3:** Tune one failing subsystem at a time and rerun its baseline comparison. Check connectors, driver resets, sensor timestamps, belt tension and sample-cup transfer.
- **Week 4:** Freeze the core demo configuration. Review stretch work only when it has completed its own tests without changing the qualified core.
- **Output:** Runtime plot, thermal log, inspection checklist, and before/after reliability report.
- **Owner:** Systems and web/test, with all subsystem leads.

### Month 11 — Validation and review rehearsal

- **Week 1:** Run the frozen validation matrix using the agreed repetitions, route layout and test conditions. Record failure cases as well as passes.
- **Week 2:** Compare the physical results with the simulation. Explain differences caused by slip, sensor alignment and drill load. Summarize any targets not reached and the remaining mitigation.
- **Week 3:** Assemble the 20-section review narrative around the actual rover problem, mechanism design, decision logic, procurement, tests, and evidence. Verify citations and assign a speaking role to each contributor.
- **Week 4:** Rehearse a live demonstration and a recorded fallback. Practice Q&A on choice of tracks, motor sizing, battery chemistry, mapping, A* versus Dijkstra, safety interlocks and the limits of sample analysis.
- **Output:** Signed-off test matrix, figures, rehearsal results and draft review report.
- **Owner:** Systems and all leads.

### Month 12 — Release the prototype

- **Week 1:** Close release blockers. Verify the demo starts from a fresh checkout or packaged copy and document each manual calibration step.
- **Week 2:** Record the final course and sampling video, with timestamps, test conditions and measured results. Demonstrate one failure case and its recovery.
- **Week 3:** Publish the versioned simulation, ROS code, final CAD, hardware BOM, wiring and assembly notes, test reports, and evidence index. Preserve original supplier and research citations.
- **Week 4:** At **G4**, present the ground prototype, compare targets with results and explicitly mark deferred capabilities. Capture follow-up work for the next revision.
- **Output:** Reproducible release, final evidence package and demonstration.
- **Owner:** Systems and web/test, with each lead owning their evidence.

## Monthly operating rhythm

Start each month by agreeing on the exit test and the person who will record it. Review one integrated run and the risk register weekly. Track actual spend and committed spend separately. At each gate, record **Pass**, **Conditional**, or **Hold**, the supporting evidence, and the next person responsible. Development can continue on independent work when a gate is held. See the [validation plan](VALIDATION.md) for the test definitions and suggested evidence layout.
