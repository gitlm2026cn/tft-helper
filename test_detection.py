import sys
import cv2
sys.path.insert(0, '.')
from detector.model import TFTDetector
from detector.card_detector import detect_shop
from config import ROI

print("正在测试图像检测功能...")

# 加载模型
detector = TFTDetector()
detector.load()

# 读取测试图片
image_path = "test_screenshot.png"
img = cv2.imread(image_path)

if img is None:
    print(f"无法读取图片: {image_path}")
    print("尝试读取roi_debug.png...")
    img = cv2.imread("roi_debug.png")

if img is not None:
    print("图片读取成功！")
    print(f"图片尺寸: {img.shape}")

    # 检测商店卡牌
    print("\n开始检测...")
    results = detect_shop(detector, img)
    
    if results:
        print(f"检测到 {len(results)} 张卡牌:")
        for idx, card in enumerate(results, 1):
            print(f"  {idx}. {card['class_name']} (置信度: {card['confidence']:.2f})")
    else:
        print("未检测到任何卡牌")
    
    print("\n图像检测测试完成！")
else:
    print("无法读取测试图片，无法继续检测测试")
