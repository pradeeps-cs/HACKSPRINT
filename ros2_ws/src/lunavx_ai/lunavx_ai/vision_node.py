from __future__ import annotations

import rclpy
from cv_bridge import CvBridge, CvBridgeError
from lunavx_msgs.msg import TerrainHazard
from rclpy.node import Node
from sensor_msgs.msg import Image

from .model import LunaVXPerceptionModel


class LunaVXVisionNode(Node):
    def __init__(self) -> None:
        super().__init__("lunavx_vision")

        self.declare_parameter("model_path", "best.onnx")
        self.declare_parameter("camera_topic", "/camera/image_raw")
        self.declare_parameter("output_topic", "/lunavx/terrain_hazards")
        self.declare_parameter("confidence", 0.25)
        self.declare_parameter("iou", 0.45)
        self.declare_parameter("image_size", 640)
        self.declare_parameter("hazard_threshold", 0.70)

        model_path = str(self.get_parameter("model_path").value)
        confidence = float(self.get_parameter("confidence").value)
        iou = float(self.get_parameter("iou").value)
        image_size = int(self.get_parameter("image_size").value)
        hazard_threshold = float(
            self.get_parameter("hazard_threshold").value
        )
        camera_topic = str(self.get_parameter("camera_topic").value)
        output_topic = str(self.get_parameter("output_topic").value)

        self.model = LunaVXPerceptionModel(
            model_path,
            confidence=confidence,
            iou=iou,
            image_size=image_size,
            hazard_threshold=hazard_threshold,
        )
        self.bridge = CvBridge()
        self.publisher = self.create_publisher(
            TerrainHazard,
            output_topic,
            10,
        )
        self.subscription = self.create_subscription(
            Image,
            camera_topic,
            self._image_callback,
            10,
        )
        self.get_logger().info(
            f"Using LunaNav-X model {model_path} on {camera_topic}"
        )

    def _image_callback(self, message: Image) -> None:
        try:
            image = self.bridge.imgmsg_to_cv2(
                message,
                desired_encoding="bgr8",
            )
            report = self.model.predict(image)
            detections = report["detections"]

            output = TerrainHazard()
            output.header = message.header
            output.labels = [item["label"] for item in detections]
            output.confidences = [
                item["confidence"] for item in detections
            ]
            output.risk_scores = [item["risk"] for item in detections]
            output.mask_area_ratios = [
                item["mask_area_ratio"] for item in detections
            ]
            output.boxes_xyxy = [
                coordinate
                for item in detections
                for coordinate in item["bbox"]
            ]
            output.hazard_score = report["hazard_score"]
            output.safe_to_drive = report["safe_to_drive"]
            self.publisher.publish(output)
        except (
            CvBridgeError,
            KeyError,
            RuntimeError,
            TypeError,
            ValueError,
        ) as exc:
            self.get_logger().error(f"Terrain perception failed: {exc}")


def main(args: list[str] | None = None) -> None:
    rclpy.init(args=args)
    node = LunaVXVisionNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
