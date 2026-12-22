from __future__ import annotations

from dataclasses import dataclass
from typing import Any


CLASS_RISK = {
    "boulder": 0.95,
    "crater_rim": 0.90,
    "steep_slope": 0.85,
    "safe_soil": 0.05,
    "fiducial": 0.00,
}


@dataclass(frozen=True)
class Detection:
    label: str
    confidence: float
    risk: float
    bbox: tuple[float, float, float, float]
    mask_area_ratio: float


class LunaVXPerceptionModel:
    """YOLO11 segmentation wrapper for LunaNav-X terrain perception."""

    def __init__(
        self,
        model_path: str,
        *,
        confidence: float = 0.25,
        iou: float = 0.45,
        image_size: int = 640,
        hazard_threshold: float = 0.70,
    ) -> None:
        try:
            from ultralytics import YOLO
        except ImportError as exc:
            raise RuntimeError(
                "Ultralytics is required. Install it with "
                "`pip install ultralytics`."
            ) from exc

        self.model = YOLO(model_path)
        self.confidence = confidence
        self.iou = iou
        self.image_size = image_size
        self.hazard_threshold = hazard_threshold

    def predict(self, image: Any) -> dict[str, Any]:
        results = self.model.predict(
            source=image,
            conf=self.confidence,
            iou=self.iou,
            imgsz=self.image_size,
            verbose=False,
        )
        if not results:
            raise RuntimeError("YOLO returned no result.")

        result = results[0]
        detections = self._detections(result)
        hazards = [d for d in detections if d.risk >= self.hazard_threshold]
        overall_hazard_score = max(
            (d.risk * d.confidence for d in hazards),
            default=0.0,
        )

        return {
            "detections": [
                {
                    "label": d.label,
                    "confidence": round(d.confidence, 4),
                    "risk": round(d.risk, 4),
                    "bbox": [round(value, 2) for value in d.bbox],
                    "mask_area_ratio": round(d.mask_area_ratio, 4),
                }
                for d in detections
            ],
            "hazard_score": round(overall_hazard_score, 4),
            "safe_to_drive": not hazards,
        }

    @staticmethod
    def _detections(result: Any) -> list[Detection]:
        if result.boxes is None:
            return []

        boxes = result.boxes
        names = result.names
        mask_data = result.masks.data if result.masks is not None else None
        detections: list[Detection] = []

        for index, (class_id, confidence, bbox) in enumerate(
            zip(boxes.cls, boxes.conf, boxes.xyxy)
        ):
            label = str(names[int(class_id.item())])
            mask_ratio = 0.0
            if mask_data is not None:
                mask = mask_data[index]
                mask_ratio = float(mask.sum().item() / mask.numel())

            detections.append(
                Detection(
                    label=label,
                    confidence=float(confidence.item()),
                    risk=CLASS_RISK.get(label, 0.50),
                    bbox=tuple(float(value.item()) for value in bbox),
                    mask_area_ratio=mask_ratio,
                )
            )

        return detections
