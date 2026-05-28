"""YOLO 模型加载 & 推理"""

from pathlib import Path
import numpy as np
from ultralytics import YOLO
from config import MODEL_PATH, CONFIDENCE_THRESHOLD, IOU_THRESHOLD, CLASS_NAMES


class TFTDetector:
    """金铲铲卡牌检测器"""

    def __init__(self, model_path: str | None = None):
        self.model_path = model_path or MODEL_PATH
        self.model: YOLO | None = None

    def load(self) -> bool:
        if not Path(self.model_path).exists():
            print(f"[检测器] 模型不存在: {self.model_path}")
            print("[检测器] 请先采集标注数据后运行 train/train.py")
            return False
        self.model = YOLO(self.model_path)
        print(f"[检测器] 已加载: {self.model_path}")
        return True

    def is_loaded(self) -> bool:
        return self.model is not None

    def detect(self, image: np.ndarray) -> list[dict]:
        """对单帧图像执行 YOLO 推理。

        Args:
            image: BGR 格式 numpy 数组 (H×W×3)

        Returns:
            dict 列表，每个 dict 包含:
              - class_id:   类别索引 (0~24)
              - class_name: 英雄名
              - confidence: 置信度 (0~1)
              - x1,y1,x2,y2: 边界框左上/右下角像素坐标
              - center:     边界框中心点 (cx, cy)
        """
        if not self.is_loaded():
            print("[检测器] 警告: 模型未加载，请先调用 load()")
            return []
        results = self.model(image, conf=CONFIDENCE_THRESHOLD, iou=IOU_THRESHOLD, verbose=False)
        detections = []
        for r in results:
            boxes = r.boxes
            if boxes is None:
                continue
            for box in boxes:
                cls_id = int(box.cls[0])      # 类别索引
                conf = float(box.conf[0])     # 置信度
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())  # 像素坐标
                cx, cy = (x1 + x2) // 2, (y1 + y2) // 2          # 中心点
                detections.append({
                    "class_id": cls_id,
                    "class_name": CLASS_NAMES[cls_id] if cls_id < len(CLASS_NAMES) else f"cls_{cls_id}",
                    "confidence": conf,
                    "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                    "center": (cx, cy),
                })
        return detections
