"""简易标注工具 — 鼠标框选 → YOLO 格式标签"""

import os
import sys
import time
import cv2
from pathlib import Path
from config import RAW_DATA_DIR, LABELED_DATA_DIR, CLASS_NAMES


class LabelTool:
    def __init__(self, class_names: list[str]):
        self.class_names = class_names
        self.current_class_id = 0
        self.drawing = False
        self.start_x = self.start_y = 0
        self.boxes: list[tuple] = []  # (cls_id, x1, y1, x2, y2)
        self.img = None
        self.display = None
        self.window = "Label Tool"
        # 两位数字快捷键：0.5s 内按两个数字 → 类别 10~24
        self._digit_first = -1
        self._digit_first_ts = 0.0

    def _mouse_callback(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            self.drawing = True
            self.start_x, self.start_y = x, y
        elif event == cv2.EVENT_LBUTTONUP:
            self.drawing = False
            x1, y1 = min(self.start_x, x), min(self.start_y, y)
            x2, y2 = max(self.start_x, x), max(self.start_y, y)
            if x2 - x1 > 5 and y2 - y1 > 5:
                self.boxes.append((self.current_class_id, x1, y1, x2, y2))
                print(f"  框: [{self.current_class_id}] {self.class_names[self.current_class_id]} @ ({x1},{y1})-({x2},{y2})")
            self._refresh()

    def _refresh(self):
        self.display = self.img.copy()
        for cls_id, x1, y1, x2, y2 in self.boxes:
            cv2.rectangle(self.display, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(self.display, self.class_names[cls_id],
                        (x1, y1 - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        h = self.display.shape[0]
        cv2.putText(self.display,
                    f"[{self.current_class_id}] {self.class_names[self.current_class_id]} | S保存 N/Q跳过 Z撤销 Esc退出",
                    (10, h - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)

    def label_image(self, img_path: str):
        self.img = cv2.imread(img_path)
        if self.img is None:
            print(f"无法读取: {img_path}")
            return
        self.boxes = []
        cv2.namedWindow(self.window)
        cv2.setMouseCallback(self.window, self._mouse_callback)
        self._refresh()

        while True:
            cv2.imshow(self.window, self.display)
            key = cv2.waitKey(20) & 0xFF
            if key == 27:  # Esc: 退出整个标注流程
                cv2.destroyAllWindows()
                print("\n已退出标注")
                sys.exit(0)
            elif key == ord('s'):
                self._save_label(img_path)
                break
            elif key in (ord('n'), ord('q')):  # N/Q: 跳过当前图片
                break
            elif key == ord('z') and self.boxes:
                print(f"  撤销: {self.boxes.pop()}")
                self._refresh()
            elif ord('0') <= key <= ord('9'):
                digit = key - 48  # ASCII '0' = 48
                now = time.time()
                # 如果在 0.5s 内按了第二个数字 → 两位数类别（10~24）
                if self._digit_first >= 0 and (now - self._digit_first_ts) < 0.5:
                    cid = self._digit_first * 10 + digit
                    if cid < len(self.class_names):
                        self.current_class_id = cid
                        print(f"  切换到: [{cid}] {self.class_names[cid]}")
                    self._digit_first = -1
                else:
                    # 单个数字 → 立即切换到对应类别（0~9）
                    cid = digit
                    if cid < len(self.class_names):
                        self.current_class_id = cid
                        print(f"  切换到: [{cid}] {self.class_names[cid]}")
                    # 记录此数字，等待可能的第二个数字
                    self._digit_first = digit
                    self._digit_first_ts = now
                self._refresh()
        cv2.destroyAllWindows()

    def _save_label(self, img_path: str):
        stem = Path(img_path).stem
        label_path = os.path.join(LABELED_DATA_DIR, f"{stem}.txt")
        img_dst = os.path.join(LABELED_DATA_DIR, f"{stem}.png")
        try:
            os.makedirs(LABELED_DATA_DIR, exist_ok=True)
            if not cv2.imwrite(img_dst, self.img):
                print(f"  [错误] 无法写入图片: {img_dst}")
                return
            h, w = self.img.shape[:2]
            with open(label_path, "w") as f:
                for cls_id, x1, y1, x2, y2 in self.boxes:
                    cx = ((x1 + x2) / 2) / w
                    cy = ((y1 + y2) / 2) / h
                    bw = (x2 - x1) / w
                    bh = (y2 - y1) / h
                    f.write(f"{cls_id} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}\n")
            print(f"  已保存: {label_path} ({len(self.boxes)} 框)")
        except OSError as e:
            print(f"  [错误] 保存失败: {e}")


def main():
    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    images = sorted(Path(RAW_DATA_DIR).glob("*.png"))
    if not images:
        print(f"没有截图! 请先运行 collect.py，截图放在 {RAW_DATA_DIR}/")
        return
    print(f"找到 {len(images)} 张截图")
    tool = LabelTool(CLASS_NAMES)
    for img_path in images:
        tool.label_image(str(img_path))


if __name__ == "__main__":
    main()
