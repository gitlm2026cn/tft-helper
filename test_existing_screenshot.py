import sys
import cv2
sys.path.insert(0, '.')
from config import ROI, MODEL_PATH, CONFIDENCE_THRESHOLD, CLASS_NAMES
from detector.model import TFTDetector

# 暂时禁用 ultralytics 的补丁！
import importlib
import ultralytics.utils.patches
importlib.reload(cv2)

print("======= Testing with existing screenshot =======")

# 使用训练数据中的实际截图
img_path = "data/labeled/tft_20260527_162844_708702.png"
img = cv2.imread(img_path)

if img is None:
    print(f"Could not read {img_path}")
else:
    print(f"✓ Read screenshot {img_path}, shape: {img.shape}")
    
    # 显示 ROI 区域
    h, w = img.shape[:2]
    shop_roi = ROI['shop']
    print(f"\nCurrent ROI for shop: {shop_roi}")
    
    x1 = int(shop_roi["x1"] * w)
    y1 = int(shop_roi["y1"] * h)
    x2 = int(shop_roi["x2"] * w)
    y2 = int(shop_roi["y2"] * h)
    
    # 绘制 ROI
    img_roi_vis = img.copy()
    cv2.rectangle(img_roi_vis, (x1, y1), (x2, y2), (0, 255, 0), 3)
    cv2.imwrite("test_roi_visualization.png", img_roi_vis)
    
    # 裁剪 ROI 区域
    shop_img = img[y1:y2, x1:x2]
    cv2.imwrite("test_shop_region.png", shop_img)
    
    # 加载模型
    print("\nLoading detector model...")
    detector = TFTDetector()
    detector.load()
    
    # 检测 ROI
    print("\n1. Detection on ROI region:")
    results_roi = detector.detect(shop_img)
    print(f"   Found {len(results_roi)} cards in ROI")
    img_roi_result = shop_img.copy()
    for res in results_roi:
        cv2.rectangle(img_roi_result, (res['x1'], res['y1']), (res['x2'], res['y2']), (0, 0, 255), 2)
        cv2.putText(img_roi_result, f"{res['class_name']} {res['confidence']:.2f}", 
                    (res['x1'], res['y1']-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        print(f"   - {res['class_name']}, confidence {res['confidence']:.2f}")
    cv2.imwrite("test_roi_detection_result.png", img_roi_result)
    
    # 全图检测
    print("\n2. Detection on full image:")
    results_full = detector.detect(img)
    print(f"   Found {len(results_full)} cards in full image")
    img_full_result = img.copy()
    for res in results_full:
        cv2.rectangle(img_full_result, (res['x1'], res['y1']), (res['x2'], res['y2']), (255, 0, 0), 2)
        cv2.putText(img_full_result, f"{res['class_name']} {res['confidence']:.2f}", 
                    (res['x1'], res['y1']-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        print(f"   - {res['class_name']}, confidence {res['confidence']:.2f}")
    cv2.imwrite("test_full_detection_result.png", img_full_result)
    
    # 降低置信度再试一次
    print("\n3. Lower confidence threshold test (0.2):")
    orig_conf = detector.confidence
    detector.confidence = 0.2
    results_low = detector.detect(img)
    print(f"   Found {len(results_low)} cards with lower threshold")
    for res in results_low:
        print(f"   - {res['class_name']}, confidence {res['confidence']:.2f}")
    detector.confidence = orig_conf
    
    print("\n======= Done! Check generated images =======")
