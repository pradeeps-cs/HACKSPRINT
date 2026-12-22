from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np


WEIGHTS_PATH = Path(__file__).resolve().parents[1] / "models" / "weights.json"


def _sigmoid(value: np.ndarray) -> np.ndarray:
    return np.where(
        value >= 0,
        1.0 / (1.0 + np.exp(-value)),
        np.exp(value) / (1.0 + np.exp(value)),
    )


class MLPClassifier:
    def __init__(self, weights: dict[str, Any]) -> None:
        self.input_mean = np.asarray(weights["input_mean"], dtype=float)
        self.input_scale = np.asarray(weights["input_scale"], dtype=float)
        self.w1 = np.asarray(weights["w1"], dtype=float)
        self.b1 = np.asarray(weights["b1"], dtype=float)
        self.w2 = np.asarray(weights["w2"], dtype=float)
        self.b2 = np.asarray(weights["b2"], dtype=float)
        self.threshold = float(weights["threshold"])

        if (
            self.input_mean.shape != self.input_scale.shape
            or self.w1.shape[0] != self.input_mean.size
            or self.w2.shape[0] != self.b1.size
            or self.w2.shape[1] != 1
        ):
            raise ValueError("Invalid MLP weight dimensions")

    def predict_proba(self, features: Any) -> float:
        x = np.asarray(features, dtype=float)
        if x.ndim != 1 or x.shape[0] != self.input_mean.size:
            raise ValueError(
                f"Expected {self.input_mean.size} features, got {x.shape}"
            )
        if not np.isfinite(x).all():
            raise ValueError("Features must be finite")

        normalized = (x - self.input_mean) / self.input_scale
        hidden = np.tanh(normalized @ self.w1 + self.b1)
        output = float(_sigmoid(hidden @ self.w2 + self.b2).item())
        return max(0.0, min(1.0, output))


def load_weights(name: str, path: Path = WEIGHTS_PATH) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise RuntimeError(f"AI weights are unavailable: {path}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"AI weights are invalid JSON: {path}") from exc

    try:
        return data[name]
    except KeyError as exc:
        raise RuntimeError(f"AI weights are missing model '{name}'") from exc


class DepthTerrainHazardModel:
    """Depth-camera terrain classifier for advisory hazard perception."""

    def __init__(self, weights_path: Path = WEIGHTS_PATH) -> None:
        self.model = MLPClassifier(load_weights("terrain", weights_path))

    def predict(self, depth_image: Any) -> dict[str, Any]:
        depth = np.asarray(depth_image, dtype=float)
        if depth.ndim != 2 or depth.size == 0:
            raise ValueError("Depth image must be a non-empty 2D array")

        valid = np.isfinite(depth) & (depth >= 0.15) & (depth <= 12.0)
        valid_values = depth[valid]
        if valid_values.size == 0:
            return {
                "hazard_score": 1.0,
                "safe_to_drive": False,
                "label": "NO_DEPTH",
                "features": {
                    "valid_fraction": 0.0,
                    "mean_depth_m": 0.0,
                    "depth_std_m": 0.0,
                    "center_depth_m": 0.0,
                    "slope": 0.0,
                    "roughness_m": 0.0,
                    "near_fraction": 0.0,
                    "invalid_fraction": 1.0,
                },
            }

        y, x = np.indices(depth.shape)
        center = (
            (x >= depth.shape[1] * 0.35)
            & (x <= depth.shape[1] * 0.65)
            & (y >= depth.shape[0] * 0.35)
            & (y <= depth.shape[0] * 0.65)
        )
        center_values = depth[valid & center]
        if center_values.size == 0:
            center_values = valid_values

        gy, gx = np.gradient(np.where(valid, depth, np.nanmedian(valid_values)))
        slope = float(np.nanmedian(np.hypot(gx, gy)))
        roughness = float(np.nanmedian(np.abs(np.diff(valid_values))))
        near_fraction = float(np.mean(valid_values < 1.5))
        invalid_fraction = float(1.0 - np.mean(valid))
        features = np.asarray(
            [
                np.mean(valid),
                np.mean(valid_values),
                np.std(valid_values),
                np.median(center_values),
                slope,
                roughness,
                near_fraction,
                invalid_fraction,
            ],
            dtype=float,
        )
        score = self.model.predict_proba(features)
        label = "HAZARD" if score >= 0.70 else "CAUTION" if score >= 0.45 else "CLEAR"
        return {
            "hazard_score": round(score, 4),
            "safe_to_drive": score < self.model.threshold,
            "label": label,
            "features": {
                "valid_fraction": round(float(features[0]), 4),
                "mean_depth_m": round(float(features[1]), 4),
                "depth_std_m": round(float(features[2]), 4),
                "center_depth_m": round(float(features[3]), 4),
                "slope": round(float(features[4]), 4),
                "roughness_m": round(float(features[5]), 4),
                "near_fraction": round(float(features[6]), 4),
                "invalid_fraction": round(float(features[7]), 4),
            },
        }


class MissionSiteRanker:
    """Rank candidate sampling sites from science and operational features."""

    def __init__(self, weights_path: Path = WEIGHTS_PATH) -> None:
        self.model = MLPClassifier(load_weights("site", weights_path))

    def rank(self, features: Any) -> dict[str, Any]:
        score = self.model.predict_proba(features)
        return {
            "score": round(score, 4),
            "recommendation": "PREFERRED" if score >= 0.65 else "REVIEW",
            "safe_to_sample": score >= self.model.threshold,
        }


class SystemHealthModel:
    """Predict whether power, thermal, comms and navigation margins are safe."""

    def __init__(self, weights_path: Path = WEIGHTS_PATH) -> None:
        self.model = MLPClassifier(load_weights("health", weights_path))

    def predict(self, features: Any) -> dict[str, Any]:
        score = self.model.predict_proba(features)
        return {
            "health_score": round(score, 4),
            "safe_to_operate": score >= self.model.threshold,
            "status": "SAFE" if score >= 0.65 else "REVIEW",
        }
