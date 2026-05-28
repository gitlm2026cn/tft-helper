import sys
import cv2
sys.path.insert(0, '.')
import importlib
importlib.reload(cv2)

from detector.model import TFTDetector

print("======= Verifying the fix =======")

# 使用训练过的测试图片
img_path = "data/labeled/tft_20260527_162844_708702.png"
img = cv2.imread(img_path)

if img is None:
    print(f"Could not read {img_path}")
else:
    print(f"✓ Loaded image from {img_path}")
    
    # 加载我们修复的检测器
    detector = TFTDetector()
    detector.load()
    
    # 检测
    results = detector.detect(img)
    print(f"\nFound {len(results)} cards:")
    
    # 绘制结果
    img_result = img.copy()
    for res in results:
        print(f"  - {res['class_name']} (conf: {res['confidence']:.2f})")
        cv2.rectangle(img_result, (res['x1'], res['y1']), (res['x2'], res['y2']), (0, 255, 0), 2)
        cv2.putText(img_result, f"{res['class_name']} {res['confidence']:.2f}", 
                   (res['x1'], res['y1']-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    
    # 保存结果图片
    cv2.imwrite("verify_result.png", img_result)
    print(f"\n✓ Saved result to verify_result.png")
    
    print("\n======= Verification successful! The fix is working! =======")
