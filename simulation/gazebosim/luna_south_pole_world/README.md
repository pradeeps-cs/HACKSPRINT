# Lunar South Pole World

This package provides the synthetic Gazebo terrain used by the complete LUNA
simulation.

## Contents

- 100 m × 100 m synthetic terrain with 0.5 m mesh spacing.
- Low-sun and dark worlds.
- Generated visual, collision and texture assets.
- Offline terrain metadata and reference arrays.
- World-only ROS 2 launch and validation scripts.

The terrain is a scaled synthetic analog, not a measured Shackleton DEM.
Its crater, rock, slope and illumination values are demonstration data.

## Run the complete simulation

Use the parent launcher:

```bash
cd ..
bash run.sh low_sun
```

## Run the world only

```bash
bash run_world.sh low_sun
```

Use `dark` for the dark-world variant.

## Validate and regenerate

```bash
python3 scripts/validate_world.py
python3 scripts/generate_terrain.py
```

Regeneration requires NumPy, SciPy, Pillow and Matplotlib. The generated
assets are included, so these packages are not needed for normal Gazebo
execution.
