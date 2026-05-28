"""截图采集工具 — 定时自动保存截图用于标注"""

import os
import time
from datetime import datetime

import cv2

from capture.screen_capture import connect_adb, capture_screen
from config import RAW_DATA_DIR


def collect(interval: float = 2.0, max_count: int = 0):
    """interval: 间隔秒数, max_count: 0=无限"""
    if not connect_adb():
        print("请先启动 MuMu 模拟器!")
        return

    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    print(f"开始采集 → {RAW_DATA_DIR}/")
    print(f"间隔 {interval}s，Ctrl+C 停止")

    count = 0
    try:
        while max_count == 0 or count < max_count:
            try:
                img = capture_screen()
            except Exception as e:
                print(f"[警告] 截图失败 ({e})，等待重试...")
                time.sleep(interval)
                continue
            ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            path = os.path.join(RAW_DATA_DIR, f"tft_{ts}.png")
            if not cv2.imwrite(path, img):
                print(f"[警告] 写入失败: {path}")
            count += 1
            print(f"[{count}] {path}")
            time.sleep(interval)
    except KeyboardInterrupt:
        print(f"\n已停止，共 {count} 张")


if __name__ == "__main__":
    collect(interval=2.0)
