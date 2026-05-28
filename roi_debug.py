"""ROI 调试工具 - 可视化检测区域"""

import cv2
from capture.screen_capture import capture_screen
from config import ROI

def draw_roi_debug():
    try:
        img = capture_screen()
    except Exception as e:
        print(f"[错误] 截图失败: {e}")
        print("请确保模拟器已启动且 ADB 连接正常")
        return

    h, w = img.shape[:2]
    print(f"\n屏幕分辨率: {w}x{h}\n")
    print("当前 ROI 配置：")
    print("=" * 50)
    
    colors = {
        "shop": (0, 255, 0),    # 绿色
        "board": (255, 0, 0),   # 蓝色
        "bench": (0, 0, 255),   # 红色
    }
    
    for name, roi in ROI.items():
        x1 = int(roi["x1"] * w)
        y1 = int(roi["y1"] * h)
        x2 = int(roi["x2"] * w)
        y2 = int(roi["y2"] * h)
        
        print(f"\n{name.upper()}:")
        print(f"  相对坐标: x1={roi['x1']:.2f}, y1={roi['y1']:.2f}, x2={roi['x2']:.2f}, y2={roi['y2']:.2f}")
        print(f"  像素坐标: ({x1}, {y1}) -> ({x2}, {y2})")
        print(f"  区域大小: {x2-x1} x {y2-y1}")
        
        cv2.rectangle(img, (x1, y1), (x2, y2), colors.get(name, (255, 255, 0)), 2)
        cv2.putText(img, name.upper(), (x1+5, y1+20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, colors.get(name, (255, 255, 0)), 2)
    
    print("\n" + "=" * 50)
    print("提示：绿色=商店区域，蓝色=棋盘区域，红色=备战席")
    print("请根据实际卡牌位置调整 config.py 中的 ROI 值\n")
    
    if not cv2.imwrite("roi_debug.png", img):
        print("[警告] 无法写入 roi_debug.png")
    cv2.imshow("ROI Debug", img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    
    print("\n要调整 ROI，请修改 config.py 中的 ROI 字典：")
    print("ROI = {")
    for name in ["shop", "board", "bench"]:
        print(f'    "{name}": {{"x1": 0.xx, "y1": 0.xx, "x2": 0.xx, "y2": 0.xx}},')
    print("}")

if __name__ == "__main__":
    draw_roi_debug()
