import sys
import cv2
sys.path.insert(0, '.')

# 先重新加载 cv2
import importlib
importlib.reload(cv2)

from ultralytics import YOLO

print("======= Testing best.pt directly =======")

model = YOLO("models/tft_yolo/weights/best.pt")
print(f"Model loaded! Classes: {model.names}")

img_path = "data/labeled/tft_20260527_162844_708702.png"
img = cv2.imread(img_path)
print(f"Image loaded, shape: {img.shape}")

# 尝试不同的置信度
for conf in [0.1, 0.2, 0.3, 0.5]:
    print(f"\n--- Testing confidence {conf} ---")
    results = model(img, conf=conf, verbose=True)
    for r in results:
        print(f"Found {len(r.boxes)} boxes")
        for box in r.boxes:
            cls_id = int(box.cls[0])
            conf_val = float(box.conf[0])
            name = model.names[cls_id]
            print(f"  {name} (conf: {conf_val:.2f})")

print("\n======= Done =======")
