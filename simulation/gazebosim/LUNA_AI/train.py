#!/usr/bin/env python3
"""Train deterministic synthetic baseline weights for the LUNA AI package."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "models" / "weights.json"


def sigmoid(value: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-value))


def train(x: np.ndarray, y: np.ndarray, hidden: int, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    mean = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale < 1e-8] = 1.0
    xn = (x - mean) / scale
    w1 = rng.normal(0, 0.15, (x.shape[1], hidden))
    b1 = np.zeros(hidden)
    w2 = rng.normal(0, 0.15, (hidden, 1))
    b2 = np.zeros(1)

    for _ in range(4500):
        h = np.tanh(xn @ w1 + b1)
        p = sigmoid(h @ w2 + b2)
        error = p - y[:, None]
        dw2 = h.T @ error / len(x)
        db2 = error.mean(axis=0)
        dh = (error @ w2.T) * (1.0 - h * h)
        dw1 = xn.T @ dh / len(x)
        db1 = dh.mean(axis=0)
        w1 -= 0.25 * dw1
        b1 -= 0.25 * db1
        w2 -= 0.25 * dw2
        b2 -= 0.25 * db2

    return {
        "input_mean": mean.tolist(),
        "input_scale": scale.tolist(),
        "w1": w1.tolist(),
        "b1": b1.tolist(),
        "w2": w2.tolist(),
        "b2": b2.tolist(),
        "threshold": 0.50,
    }


def main() -> None:
    rng = np.random.default_rng(42)

    terrain = rng.random((1800, 8))
    terrain_labels = (
        0.35 * terrain[:, 2]
        + 0.25 * terrain[:, 4]
        + 0.20 * terrain[:, 5]
        + 0.15 * terrain[:, 6]
        + 0.10 * terrain[:, 7]
        + 0.10 * (1.0 - terrain[:, 0])
        > 0.45
    ).astype(float)

    site = rng.random((1800, 8))
    site_labels = (
        0.30 * site[:, 0]
        + 0.20 * site[:, 4]
        + 0.15 * site[:, 5]
        + 0.15 * site[:, 6]
        - 0.20 * site[:, 1]
        - 0.30 * site[:, 2]
        - 0.20 * site[:, 3]
        - 0.10 * site[:, 7]
        > -0.15
    ).astype(float)

    health = rng.random((1800, 6))
    health_labels = (
        0.25 * health[:, 0]
        + 0.20 * health[:, 1]
        + 0.20 * health[:, 2]
        + 0.15 * health[:, 3]
        + 0.15 * health[:, 4]
        - 0.10 * health[:, 5]
        > 0.50
    ).astype(float)

    weights = {
        "terrain": train(terrain, terrain_labels, 10, 17),
        "site": train(site, site_labels, 8, 29),
        "health": train(health, health_labels, 8, 41),
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(weights, indent=2), encoding="utf-8")
    print(f"Wrote synthetic baseline weights to {OUTPUT}")


if __name__ == "__main__":
    main()
