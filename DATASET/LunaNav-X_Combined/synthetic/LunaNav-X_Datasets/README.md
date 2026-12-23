# LunaNav-X: synthetic datasets for three NumPy MLPs

This is a newly generated engineering/learning dataset for the three documented
LunaNav-X (LunaBot) models. It is **not** a copy of the original training
examples, actual lunar observations, hardware logs, or validated production data.
It is suitable for practising feature extraction, rule-based labeling, MLP
training, evaluation and advisory software integration.

## Contents

Each model folder has train.csv, validation.csv, test.csv and matching .npz
files. There are **1,800 training + 300 validation + 300 test = 2,400 samples per
model**, or 7,200 total across all three. The CSV and NPZ are two representations
of the same samples, not additional examples.

| Folder | Inputs | Regression target | Classification target |
| --- | --- | --- | --- |
| depth_terrain_hazard | 8 depth features | hazard score (0–1, high = more hazardous) | CLEAR, CAUTION, HAZARD |
| mission_site_ranker | 8 normalized site factors | site score (0–1, high = desirable) | PREFERRED, REVIEW |
| system_health | 6 normalized health factors | health score (0–1, high = healthier) | SAFE, REVIEW |

Depth NPZ files additionally include each corresponding 32×48 synthetic float32
depth image in meters (key depth_m). Invalid entries include 0, 15 and NaN.
The CSV contains extracted features; it intentionally does not flatten pixels.

Other files:
- dataset_metadata.json: feature ordering, split sizes, category counts,
  train-only means/scales, seed and repository reference.
- generate_datasets.py: regenerates all files, with editable feature and label rules.
- validate_datasets.py: checks CSV/NPZ agreement, shape, finite features,
  score ranges, labels, disjoint IDs and content, and depth extraction.

## Feature definitions

Depth validity = finite and 0.15 through 12 meters inclusive. Valid and invalid
fractions use total pixels; near fraction is fraction of valid pixels below
1.5 m. The center is the middle half in each image dimension. Gradients are
absolute differences between adjacent valid pixels, taking their combined median.
Roughness is the median absolute center-minus-local-median residual across
fully valid 3×3 windows. Empty median/mean/std fallback is zero; inspect validity
alongside any fallback. Synthetic depth scenes are simple mathematical arrays,
not ray-traced terrain.

Site inputs in documented order: science value, distance cost, terrain risk,
slope risk, thermal margin, battery reserve, communications margin, uncertainty.
All are dimensionless 0–1. Higher means more science/margin/reserve, or more
cost/risk/uncertainty depending on the feature.

Health inputs in documented order: battery margin, thermal margin,
communication margin, localization quality, sensor freshness, tilt risk.
All are 0–1. High is favorable except tilt risk.

## Synthetic labels (this package only)

The full equations are in generate_datasets.py.
- Hazard: maximum of invalid/near fractions, near-center penalty, gradient,
  roughness and depth standard deviation penalties, clipped to [0,1].
  CLEAR <0.30; CAUTION 0.30–<0.65; HAZARD >=0.65.
- Site rank: weighted mean of science value, margins and inverse costs/risks.
  PREFERRED >=0.65; otherwise REVIEW.
- Health: weighted margin score capped by weakest critical margin +0.25.
  SAFE >=0.70; otherwise REVIEW. SAFE is just a synthetic label, not authorization to move.

Scores are deterministic hand-written rule targets. Evaluation on the held-out
simulated draws measures learning of those rules, not real lunar performance.
Validation/test seeds are independent of training but use the same generators.
An independent terrain/session dataset and human-reviewed labels are needed to
test generalization.

## Load in Python

Install NumPy if necessary, then:

```python
import numpy as np

with np.load("depth_terrain_hazard/train.npz", allow_pickle=False) as d:
    X = d["X"]          # shape (1800, 8)
    y = d["y_score"]    # regression targets
    labels = d["y_label"]
    frame = d["depth_m"][0]   # shape (32, 48)
    features = d["feature_names"]
print(X.shape, y.shape, features)
```

Use the same keys for the other two models. X is unstandardized (the site/health
features are already dimensionless 0–1). To train a NEW baseline MLP, optionally
standardize all splits using only the training mean/scale in metadata. Do not
use these values in an existing model that expects its own fitted normalization.

Regenerate and test:

```bash
python3 generate_datasets.py
python3 validate_datasets.py
```

## Repository provenance

Source: https://github.com/pradeeps-cs/HACKSPRINT (HEAD inspected:
d76c93eb12740388949b05881e24f3c8fe01e78a). See
https://github.com/pradeeps-cs/HACKSPRINT/blob/d76c93eb12740388949b05881e24f3c8fe01e78a/docs/RESEARCH_AND_DATA.md
for documented feature ordering, valid depth range, labels, deterministic
synthetic baseline and 1,800 training examples per model.
The documented original LUNA_AI training source and weights were not present
in the inspected Git tree. Exact original seed, labeling rules, preprocessing
formulas and thresholds could not be verified. The implementation here uses
explicit replacement rules and is not guaranteed to match original weights.
The separate YOLO subsystem image classifier is not included, as it is a
different model and dataset. None of the three generated datasets establishes
the presence of lunar water, ice, or minerals. Keep AI advisory only.
