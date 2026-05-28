import sys
import cv2
sys.path.insert(0, '.')
from config import ROI, MODEL_PATH, CONFIDENCE_THRESHOLD, IOU_THRESHOLD
from detector.model import TFTDetector
from capture.screen_capture import capture_screen, connect_adb
import os

print("======= TFT 检测调试工具 =======")

# 连接 ADB
if not connect_adb():
    print("ADB 连接失败！")
    sys.exit(1)

print("\n正在截取屏幕...")
img = capture_screen()
print(f"屏幕尺寸: {img.shape}")

# 保存原始截图
cv2.imwrite("debug_original_screenshot.png", img)
print("原始截图已保存为: debug_original_screenshot.png")

# 显示 ROI 区域
h, w = img.shape[:2]
shop_roi = ROI['shop']
print(f"\n当前商店 ROI: {shop_roi}")
x1 = int(shop_roi["x1"] * w)
y1 = int(shop_roi["y1"] * h)
x2 = int(shop_roi["x2"] * w)
y2 = int(shop_roi["y2"] * h)

# 绘制 ROI 区域
img_roi = img.copy()
cv2.rectangle(img_roi, (x1, y1), (x2, y2), (0, 255, 0), 3)
cv2.imwrite("debug_roi_visualization.png", img_roi)
print("ROI 可视化已保存为: debug_roi_visualization.png")

# 裁剪商店区域并保存
shop_img = img[y1:y2, x1:x2]
cv2.imwrite("debug_shop_region.png", shop_img)
print("商店区域已保存为: debug_shop_region.png")

# 加载模型并检测
print("\n加载检测模型...")
detector = TFTDetector()
detector.load()

print("\n1. 使用 ROI 区域进行检测:")
results_roi = detector.detect(shop_img)
print(f"   ROI 区域检测到 {len(results_roi)} 张卡牌")

# 在 ROI 图上绘制检测框
img_roi_result = shop_img.copy()
for res in results_roi:
    cv2.rectangle(img_roi_result, (res['x1'], res['y1']), (res['x2'], res['y2']), (0, 0, 255), 2)
    cv2.putText(img_roi_result, f"{res['class_name']} {res['confidence']:.2f}", 
                (res['x1'], res['y1']-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    print(f"   - {res['class_name']}: 置信度 {res['confidence']:.2f}")
cv2.imwrite("debug_roi_detection_result.png", img_roi_result)

print("\n2. 使用全图进行检测 (不裁剪):")
results_full = detector.detect(img)
print(f"   全图检测到 {len(results_full)} 张卡牌")

# 在全图上绘制检测框
img_full_result = img.copy()
for res in results_full:
    cv2.rectangle(img_full_result, (res['x1'], res['y1']), (res['x2'], res['y2']), (255, 0, 0), 2)
    cv2.putText(img_full_result, f"{res['class_name']} {res['confidence']:.2f}", 
                (res['x1'], res['y1']-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
    print(f"   - {res['class_name']}: 置信度 {res['confidence']:.2f}")
cv2.imwrite("debug_full_detection_result.png", img_full_result)

print("\n======= 调试完成 =======")
print("\n生成的调试文件:")
print("  - debug_original_screenshot.png: 原始截图")
print("  - debug_roi_visualization.png: ROI 区域可视化")
print("  - debug_shop_region.png: 裁剪后的商店区域")
print("  - debug_roi_detection_result.png: ROI 区域检测结果")
print("  - debug_full_detection_result.png: 全图检测结果")
print("\n请检查这些图片，找出问题所在！")
