# Rover subsystem labeled dataset

This dataset contains official JAXA LUPEX reference renders, labeled for a
proof-of-concept rover-subsystem classifier.

The images are not live lunar rover photographs or sensor captures. They are
concept/reference graphics used to teach the visual categories and to test the
training pipeline.

## Classes

- `power`
- `communication`
- `mobility`
- `regolith_handling`
- `thermal`
- `navigation`
- `rover_structure`
- `science_instruments`

## Files

- `source_manifest.json`: source URLs, JAXA credit, crop boxes and class names.
- `images/source/`: official JAXA source images.
- `labels.csv`: generated file-level labels and provenance.
- `classification/train/`: training images.
- `classification/val/`: validation images.
- `prepare_dataset.py`: deterministic crop and augmentation script.
- `train.py`: YOLO11n classification training and ONNX export.
- `predict.py`: run the trained model on an image.
- `models/best.pt`: trained proof-of-concept weights.
- `models/best.onnx`: ONNX export.

## Recreate the dataset

```bash
cd datasets/rover_subsystems
python3 prepare_dataset.py
```

The script uses only the official source images and deterministic augmentation.
The augmentation is for pipeline testing, not a substitute for independent
real-world rover images.

## Train

```bash
pip install -r requirements.txt
python3 train.py
```

The training script uses CPU by default. The model is intentionally small and
should not be used as a flight or mission-decision model.

The proof-of-concept run used 132 training images and 33 validation images
across eight classes. The validation images are augmented variants of the
same official source renders, so the observed 100% top-1 validation accuracy
is not independent evidence of real-world performance.

## Predict

```bash
python3 predict.py path/to/image.jpg
```

## Attribution and use

The source images are copyrighted by JAXA. Keep the JAXA credit and follow
the JAXA site policy. The repository uses the images for academic research and
education; commercial, publication or other use may require JAXA permission.
