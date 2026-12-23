#!/usr/bin/env python3
"""Train and export the proof-of-concept rover subsystem classifier."""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from ultralytics import YOLO


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "classification"
MODELS = ROOT / "models"


def prepare() -> None:
    if not (DATA / "train").exists() or not (DATA / "val").exists():
        subprocess.run(
            [sys.executable, str(ROOT / "prepare_dataset.py")],
            check=True,
        )


def main() -> None:
    prepare()
    model = YOLO("yolo11n-cls.pt")
    model.train(
        data=str(DATA),
        epochs=40,
        imgsz=224,
        batch=16,
        device="cpu",
        workers=0,
        seed=42,
        patience=10,
        project=str(ROOT / "runs"),
        name="rover_subsystem_classifier",
        exist_ok=True,
    )
    onnx = model.export(format="onnx", imgsz=224, simplify=True)
    MODELS.mkdir(parents=True, exist_ok=True)
    shutil.copy2(model.trainer.best, MODELS / "best.pt")
    shutil.copy2(onnx, MODELS / "best.onnx")
    print(f"Copied trained weights to {MODELS}")


if __name__ == "__main__":
    main()
