"""
金铲铲半自动助手 — 全局配置
=============================
修改本文件即可调整参数，无需改动其他代码。
"""

import os
import sys


def _get_base_path() -> str:
    """获取应用根目录，兼容 pyinstaller 打包和直接运行。

    pyinstaller 打包后 sys.frozen=True，exe 所在目录即根目录；
    直接运行时，以本 config.py 所在目录为根目录。
    """
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


_BASE = _get_base_path()

# ── ADB 连接配置 ──────────────────────────────────
# MuMu 模拟器默认 ADB 地址；自定义端口请在模拟器设置中确认
MUMU_ADB_HOST = "127.0.0.1"
MUMU_ADB_PORT = 5555
# ADB 可执行文件路径（MuMu 自带的 adb.exe 兼容性最好）
ADB_PATH = r"C:\Program Files\Netease\MuMu\nx_main\adb.exe"

# ── 检测区域 ROI（相对坐标，0~1） ─────────────────
# x1/y1 = 左上角，x2/y2 = 右下角
# shop:  屏幕底部的商店卡牌区
# board: 棋盘中央棋子区
# bench: 备战席替换区
# 调整方法: 运行 roi_debug.py 可视化 → 修改此处 → 重试
ROI = {
    "shop":  {"x1": 0.05, "y1": 0.78, "x2": 0.95, "y2": 0.96},
    "board": {"x1": 0.10, "y1": 0.30, "x2": 0.90, "y2": 0.72},
    "bench": {"x1": 0.10, "y1": 0.72, "x2": 0.90, "y2": 0.82},
}

# ── 卡池数据（TFT S14 赛季标准卡池） ──────────────
# total_per_champ: 该费用等级每张卡的总数量
# champ_count:     该费用等级的英雄总数
# 赛季更新时需要同步修改 CHAMPION_COST 和 CLASS_NAMES
POOL_COUNT = {
    1: {"total_per_champ": 30, "champ_count": 13},
    2: {"total_per_champ": 25, "champ_count": 13},
    3: {"total_per_champ": 18, "champ_count": 13},
    4: {"total_per_champ": 10, "champ_count": 12},
    5: {"total_per_champ": 9,  "champ_count": 8},
}

# 每个英雄的费用等级，必须与 CLASS_NAMES 一一对应
CHAMPION_COST = {
    "辛吉德": 1, "薇古丝": 1, "德莱厄斯": 1, "婕拉": 1, "莫甘娜": 1,
    "卡蜜尔": 2, "雷欧娜": 2, "阿卡丽": 2, "崔斯特": 2, "泽丽": 2,
    "斯维因": 3, "洛里斯": 3, "普朗克": 3, "伊泽瑞尔": 3, "图奇": 3,
    "盖伦": 4, "安蓓萨": 4, "库奇": 4, "希尔科": 4, "蔚": 4,
    "杰斯": 5, "金克丝": 5, "凯特琳": 5, "玛尔扎哈": 5, "莫德凯撒": 5,
}

# ── YOLO 模型与推理参数 ────────────────────────────
# 模型路径（相对路径自动转为基于应用根目录的绝对路径）
MODEL_PATH = os.path.join(_BASE, "models", "tft_yolo.pt")
# 置信度阈值：低于此值的检测结果被丢弃（0.15 适合卡牌密集场景）
CONFIDENCE_THRESHOLD = 0.15
# NMS IOU 阈值：两个框重叠超过此值则保留置信度更高的
IOU_THRESHOLD = 0.45

# ── 数据目录（采集 → 标注 → 训练） ─────────────────
RAW_DATA_DIR = os.path.join(_BASE, "data", "raw")        # collect.py 输出
LABELED_DATA_DIR = os.path.join(_BASE, "data", "labeled")  # label.py 输出 → train.py 输入

# ── YOLO 类别名称（S14 赛季 25 个英雄，索引 0~24） ──
CLASS_NAMES = [
    "辛吉德", "薇古丝", "德莱厄斯", "婕拉", "莫甘娜",
    "卡蜜尔", "雷欧娜", "阿卡丽", "崔斯特", "泽丽",
    "斯维因", "洛里斯", "普朗克", "伊泽瑞尔", "图奇",
    "盖伦", "安蓓萨", "库奇", "希尔科", "蔚",
    "杰斯", "金克丝", "凯特琳", "玛尔扎哈", "莫德凯撒",
]

# ── 浮窗 UI 参数 ──────────────────────────────────
OVERLAY_WIDTH = 320
OVERLAY_HEIGHT = 600
OVERLAY_ALPHA = 0.85          # 透明度: 1.0=不透明, 0.0=完全透明
OVERLAY_TOPMOST = True        # 始终置顶
