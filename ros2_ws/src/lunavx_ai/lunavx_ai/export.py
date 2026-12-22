import argparse

from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export a trained LunaNav-X model."
    )
    parser.add_argument("--weights", required=True)
    parser.add_argument(
        "--format",
        choices=("onnx", "engine", "torchscript"),
        default="onnx",
    )
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--half", action="store_true")
    parser.add_argument("--simplify", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    model = YOLO(args.weights)
    model.export(
        format=args.format,
        imgsz=args.imgsz,
        half=args.half,
        simplify=args.simplify,
    )


if __name__ == "__main__":
    main()
