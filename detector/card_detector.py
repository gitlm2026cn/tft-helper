"""卡牌检测逻辑 — ROI 裁剪 + 按区域检测。

工作流程:
  1. _crop_roi():    将全屏截图按 config.ROI 裁剪为子区域
  2. detector.detect(): 在子区域上运行 YOLO（减少无关区域干扰）
  3. _offset_results(): 将子区域坐标还原为全屏坐标
"""

import numpy as np
from detector.model import TFTDetector
from config import ROI


def _crop_roi(image: np.ndarray, roi_key: str) -> tuple[np.ndarray | None, int, int]:
    """按 ROI 配置裁剪图像子区域。

    Args:
        image:   全屏截图 (H×W×3)
        roi_key: ROI 名称，如 "shop" / "board" / "bench"

    Returns:
        (裁剪图像, x偏移量, y偏移量) 或 (None, 0, 0) 若 ROI 不存在
    """
    r = ROI.get(roi_key)
    if r is None:
        return None, 0, 0
    h, w = image.shape[:2]
    # 将相对坐标 (0~1) 转为像素坐标，并裁剪到图像边界内
    x1 = max(0, int(r["x1"] * w))
    y1 = max(0, int(r["y1"] * h))
    x2 = min(w, int(r["x2"] * w))
    y2 = min(h, int(r["y2"] * h))
    # 防止 ROI 配置错误导致空切片（如 x1 >= x2）
    if x1 >= x2 or y1 >= y2:
        return None, 0, 0
    return image[y1:y2, x1:x2], x1, y1


def _offset_results(results: list[dict], ox: int, oy: int):
    """将子区域检测坐标偏移回全局屏幕坐标（原地修改）"""
    for r in results:
        r["x1"] += ox
        r["x2"] += ox
        r["y1"] += oy
        r["y2"] += oy
        r["center"] = (r["center"][0] + ox, r["center"][1] + oy)


def detect_shop(detector: TFTDetector, full_image: np.ndarray) -> list[dict]:
    """检测商店区域的卡牌"""
    shop_img, ox, oy = _crop_roi(full_image, "shop")
    if shop_img is None:
        return []
    results = detector.detect(shop_img)
    _offset_results(results, ox, oy)
    return results


def detect_board(detector: TFTDetector, full_image: np.ndarray) -> list[dict]:
    """检测棋盘区域的棋子"""
    board_img, ox, oy = _crop_roi(full_image, "board")
    if board_img is None:
        return []
    results = detector.detect(board_img)
    _offset_results(results, ox, oy)
    return results


def detect_bench(detector: TFTDetector, full_image: np.ndarray) -> list[dict]:
    """检测备战席"""
    bench_img, ox, oy = _crop_roi(full_image, "bench")
    if bench_img is None:
        return []
    results = detector.detect(bench_img)
    _offset_results(results, ox, oy)
    return results
