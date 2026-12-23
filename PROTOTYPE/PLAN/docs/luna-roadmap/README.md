# LUNA rover one-year development plan

Build and demonstrate a lab-scale tracked rover that can navigate a marked test course, stop when obstructed, and collect a regolith-simulant sample with a center drill. The project progresses from a reproducible simulation to a ground prototype with recorded test evidence.

![One-year LUNA roadmap with twelve months, five workstreams and four review gates](images/luna_one_year_roadmap.png)

- [Detailed month-by-month roadmap](ROADMAP.md) explains the build sequence, owners, dependencies and release decisions.
- [Test and review plan](VALIDATION.md) defines the proposed pass criteria, evidence to capture and risks to track.

## Starting point

| Area | Available now | What the year must establish |
| --- | --- | --- |
| Simulation | Gazebo, ROS 2 and web dashboard package with camera and LiDAR views, waypoint navigation, and a center-drill sequence | Repeated live runs and logged performance. The present simulation still uses wheel contact physics beneath its track visuals. |
| Mechanical design | Tracked CAD assembly with four top-mounted motors, articulated legs, suspension, center sampling hardware and a hinged solar concept | Fabrication tolerances, motor and belt sizing, physical clearances, and load testing |
| Hardware selection | Prototype electronics BOM, front RealSense D455, rear Logitech C270, LiDAR, IMU, and candidate battery and power hardware | Availability, final procurement cost, motor and controller compatibility, and actual runtime |
| Intelligence | Rule-based mapping, A* waypoint planning, Dijkstra sample-site selection and a drill state machine. Separate repository baselines use synthetic training data. | Physical sensor calibration and robust autonomy on a test course. Any ML advisory must earn its place through validation. |

Month 1 begins when the team agrees to start. Owners in the plan are roles to assign at kickoff. The dates and metrics are proposed targets. Record actual results separately.

**Release at the end of Month 12:** A working ground prototype, versioned code and CAD, a current BOM, lab test logs, a recorded demonstration, and a report showing what passed, what failed and what was deferred.
