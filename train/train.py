"""YOLO 训练脚本"""

from ultralytics import YOLO
from pathlib import Path
import shutil


def train():
    try:
        model = YOLO("yolov8n.pt")
    except Exception as e:
        print(f"错误: 无法加载 yolov8n.pt 预训练模型: {e}")
        print("请检查网络连接，或手动下载 yolov8n.pt 放到项目根目录")
        return

    dataset_yaml = Path(__file__).parent / "dataset.yaml"
    if not dataset_yaml.exists():
        print(f"错误: 数据集配置不存在: {dataset_yaml}")
        return

    output_dir = Path(__file__).parent.parent / "models"

    results = model.train(
        data=str(dataset_yaml),
        epochs=100,
        imgsz=640,
        batch=8,
        name="tft_yolo",
        exist_ok=True,
        project=str(output_dir),
        device="auto",
        workers=0,
    )

    # 打印关键训练指标（训练中断时 results_dict 可能为 None）
    if results is not None and hasattr(results, 'results_dict') and results.results_dict:
        print(f"\n训练完成!")
        print(f"  mAP50:    {results.results_dict.get('metrics/mAP50(B)', 'N/A')}")
        print(f"  mAP50-95: {results.results_dict.get('metrics/mAP50-95(B)', 'N/A')}")
        print(f"  Precision: {results.results_dict.get('metrics/precision(B)', 'N/A')}")
        print(f"  Recall:    {results.results_dict.get('metrics/recall(B)', 'N/A')}")
    else:
        print("\n训练未正常完成（可能被中断）")

    best_pt = output_dir / "tft_yolo" / "weights" / "best.pt"
    target = Path(__file__).parent.parent / "models" / "tft_yolo.pt"
    if best_pt.exists():
        shutil.copy(best_pt, target)
        print(f"模型已导出: {target}")


if __name__ == "__main__":
    train()
