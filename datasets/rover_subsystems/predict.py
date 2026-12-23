#!/usr/bin/env python3
"""Run the trained rover subsystem classifier on an image."""
from __future__ import annotations

import argparse
from pathlib import Path

from ultralytics import YOLO


ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "models" / "best.pt"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("image", type=Path)
    args = parser.parse_args()
    model = YOLO(str(MODEL))
    results = model.predict(source=str(args.image), imgsz=224, verbose=False)
    for result in results:
        for index in result.probs.top5:
            print(
                f"{result.names[index]} "
                f"{float(result.probs.data[index]):.4f}"
            )


if __name__ == "__main__":
    main()
