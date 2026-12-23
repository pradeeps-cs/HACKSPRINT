#!/usr/bin/env python3
"""Create a deterministic labeled classifier dataset from official JAXA references."""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "images" / "source"
OUTPUT = ROOT / "classification"
MANIFEST = ROOT / "source_manifest.json"
LABELS = ROOT / "labels.csv"
SEED = 42
VARIANTS = 15
TRAIN_VARIANTS = 12
SIZE = (224, 224)


def augment(image: Image.Image, rng: random.Random, index: int) -> Image.Image:
    image = image.convert("RGB")
    if rng.random() < 0.5:
        image = ImageOps.mirror(image)
    angle = rng.uniform(-8.0, 8.0)
    image = image.rotate(angle, resample=Image.Resampling.BICUBIC, fillcolor="white")
    image = ImageEnhance.Brightness(image).enhance(rng.uniform(0.85, 1.15))
    image = ImageEnhance.Contrast(image).enhance(rng.uniform(0.90, 1.10))
    image = ImageEnhance.Sharpness(image).enhance(rng.uniform(0.85, 1.15))
    return image.resize(SIZE, Image.Resampling.LANCZOS)


def main() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rng = random.Random(SEED)
    rows: list[dict[str, str]] = []

    for split in ("train", "val"):
        for class_name in manifest["classes"]:
            (OUTPUT / split / class_name).mkdir(parents=True, exist_ok=True)

    for image_record in manifest["images"]:
        source_path = SOURCE / image_record["file"]
        source_image = Image.open(source_path)
        source_url = image_record["source_url"]

        for annotation in image_record["annotations"]:
            class_name = annotation["class"]
            box = annotation["box"]
            crop = source_image.crop(tuple(box))
            for index in range(VARIANTS):
                split = "train" if index < TRAIN_VARIANTS else "val"
                variant = augment(crop, rng, index)
                file_name = f"{class_name}_{index:02d}_{source_path.stem}.jpg"
                destination = OUTPUT / split / class_name / file_name
                variant.save(destination, quality=95)
                rows.append(
                    {
                        "file": str(destination.relative_to(ROOT)).replace("\\", "/"),
                        "split": split,
                        "class": class_name,
                        "source_file": image_record["file"],
                        "source_url": source_url,
                        "crop_box": json.dumps(box),
                        "augmentation": f"seed={SEED};variant={index}",
                    }
                )

    with LABELS.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"Created {len(rows)} labeled images in {OUTPUT}")
    print(f"Wrote labels to {LABELS}")


if __name__ == "__main__":
    main()
