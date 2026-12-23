# Validation and judge-review evidence

[Overview](README.md) · [Month-by-month roadmap](ROADMAP.md)

The thresholds below are **proposed ground-prototype acceptance targets**, not results. At kickoff, agree on the course, supervised lab conditions, speeds, allowed loads, component ratings and measurement methods. Freeze each test before evaluating it. Record both passing and failed runs.

## Proposed acceptance tests

| ID | When | Test setup | Proposed pass criterion | Evidence |
| --- | --- | --- | --- | --- |
| SIM-01 | M1 | One-command Gazebo launch on the review computer. Repeat from a new terminal and restart the stack between trials. | Three successful starts. The rover spawns on the terrain and the dashboard receives camera, LiDAR and odometry. | Launch logs, videos, versions and Git tag |
| SIM-02 | M1, M8 | Simulated waypoint route, obstacle insertion and center-drill sequence. | Goal reached within the configured tolerance when a route exists. The rover stops when the path is blocked and only replans onto a clear route. The drill retracts after a normal cycle and a cancel. | World, route plots, simulated timestamps and sample log marked synthetic |
| CAD-01 | M3 | CAD and drawing review for chassis, pod, suspension and drill opening. | Four mount points defined. Attachments, fasteners, service access and travel limits reviewed and documented. Change or mark unresolved any interference. | CAD revision, checked drawings and signed review notes |
| PWR-01 | M4, M6 | Protected bench bring-up and supervised peak-current tests. | Confirm regulator output, polarity and battery, BMS, conductor, fuse and driver margins. No unexplained protection trip or electronics reset over five agreed test duty cycles. | Schematic, voltage/current trace and thermal measurements |
| DRV-01 | M4–M6 | Run one pod on a fixture, then roll the assembled chassis on a level lane. | Both sides drive in the commanded direction and report the correct encoder sign. No visible derailment or mount shift in five repeated low-speed runs. | Encoder and current logs, video and inspection checklist |
| SAFE-01 | M6, M8, M10 | Test physical emergency stop and remote-link loss on a supervised course at the approved low speed. | Ten out of ten tests meet the supervisor-approved stop limits. Actuator motion stays inhibited until explicit reset. Record stop latency and distance separately. | Time-aligned video or sensor log, speed, distance, and reset state |
| SENS-01 | M7 | Compare real sensor poses against surveyed references. Run both cameras and LiDAR together. | Published transforms and frame directions match measured mounting geometry. Connected feeds remain usable during five runs. Document outages rather than hiding them. | Calibration files, transform diagram and timestamps |
| NAV-01 | M8, M11 | Ten fixed 5–10 m waypoint runs on a marked flat course at an approved supervised speed. | At least 8 of 10 reach the goal within 0.5 m without operator steering. Count operator takeover separately as a failed autonomous run. | Course layout, rosbag, goal error and supervisor notes |
| NAV-02 | M8, M11 | Ten controlled obstacle cases with an alternate route. Add separate fully blocked cases. | All cases stop inside the agreed safety envelope. Report successful replans separately. Fully blocked cases remain stopped and report no route. | Stop distance, scan trace, route revisions and timed video |
| DRILL-01 | M5, M9 | Guarded drill fixture with measured spindle RPM, feed and travel limits. | Five out of five commanded test cycles retract. Cancel and upper/lower limit checks pass separately. No chassis motion while drilling during integrated tests. | Position and RPM plots, guard checklist and stop/retract log |
| SAMPLE-01 | M9, M11 | Five trials at a fixed bench-approved depth on the same prepared simulant. Weigh the empty and filled cup. | Recover measurable simulant above the balance resolution in at least four trials. Report net mass and measured depth for each run. | Sample photos, scale readings, condition notes and spread of results |
| ENERGY-01 | M10 | Repeat an agreed drive, idle and drill duty cycle at representative payload. | Meet the runtime target agreed in M1 without crossing the battery, BMS, or regulator operating limits. The earlier three-hour runtime was an estimate to validate. | Battery voltage, current, watt-hours, temperature and elapsed time |
| DEMO-01 | M11–M12 | Fresh checkout on the demo computer plus the frozen lab course and sample fixture. | Another team member can follow the README to complete the demo. Capture a recorded fallback of the same tested build. | Release tag, full video, setup instructions and final test summary |

### Measurement definitions

- **Navigation success rate** = autonomous arrivals within the goal tolerance ÷ attempted runs.
- **Goal error** = distance between the target point and a surveyed final rover position.
- **Stop latency** = time from the declared stop trigger to motion below the agreed threshold. Also measure distance traveled during that interval.
- **Net sample mass** = filled cup mass minus empty cup mass. Log the balance resolution and any lost or spilled material.
- **Battery energy** = measured battery voltage × current integrated over time. Measure at the pack to capture conversion losses. Compare watt-hours used with the runtime target.
- **Test result:** mark **Pass**, **Fail**, **Not run**, or **Inconclusive**. A confusing log or invalid setup is not a pass.

## Risks and mitigations

| Risk | Early trigger | Response | Owner |
| --- | --- | --- | --- |
| Battery/controller mismatch | Full battery voltage or braking transients approach a device limit | Confirm the exact 29.2 V full-charge compatibility. Measure startup and braking conditions before approving the controller and battery/BMS. | Electrical |
| Track slips or derails | Encoder disagrees with surveyed distance or track walks laterally | Fix tracking and tension first. Reduce speed and calibrate again before changing the planner. | Mechanical |
| Supplier delay or budget change | Critical item misses its committed delivery or approved quote | Keep qualified alternatives, use fixtures and simulation to unblock work, and revise budget commitments before ordering. | Systems |
| Localization drift | Repeat runs exceed goal tolerance despite correct path commands | Revisit calibration and ground truth. Test improved sensor fusion only if the baseline fails a measured requirement. | Autonomy |
| Drill jams, cup stays empty or bit fails to retract | Feed rises slowly, current limit is hit, or sample mass approaches the scale resolution | Stop the test, review the guarded bench fixture and feed limits, and repeat isolated trials before chassis integration. | Mechanical and electrical |
| Unverified claims make the demo hard to defend | A planned feature is described as implemented or sample data has no provenance | Label each item as simulated, measured, or proposed. Attach evidence to every headline claim. | Systems and test |
| Stretch features delay integration | Solar, active legs, science analysis or ML consume core-test time | Keep them outside the main release until G3. Demonstrate proven modules or show their design and test plan separately. | Systems |

## What to bring to each judge review

| Review criterion | Evidence the team should show |
| --- | --- |
| Problem and need | One field scenario showing why the rover must move, stop and sample under limited operator attention. |
| Literature and gap | Verified LUPEX and rover navigation sources. Explain the specific integration challenge the team addressed. |
| Innovation and feasibility | Annotated CAD, system architecture, code trace from sensor to actuator, and a short demo of a repeatable verified behavior. |
| Stakeholders and data | Course supervisor/operator roles, source list, corpus or test-run metadata, and clear labels for simulation versus physical data. |
| Plan and outcomes | Monthly milestones, procurement status, test gates, and the latest evidence showing the current stage. |
| Presentation and Q&A | Named team responsibilities, measured limitations, failure recovery and a short live or recorded demo. |

The six review headings follow the supplied HackSprint example. Use the official scoring and submission requirements for the rover track.

## Suggested evidence layout

```text
docs/luna-roadmap/
data/test-runs/<test-id>/
  run-notes.md
  metrics.csv
  recordings.md
```

A run note should contain the date, test ID, target, hardware/BOM revision, Git commit, operator, course, lighting, surface, payload, battery state, file links, result and follow-up owner. Keep large rosbags or videos at stable linked locations if the repository is for code and documentation. Remove personal information from published camera footage and logs.
