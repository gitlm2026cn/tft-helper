"""
金铲铲半自动助手 — 主入口
YOLO 识别卡牌 → 浮窗展示 → 手动操作
"""

import threading
import queue

from capture.screen_capture import connect_adb, capture_screen
from detector.model import TFTDetector
from detector.card_detector import detect_shop, detect_board, detect_bench
from tracker.card_tracker import CardTracker
from ui.overlay import OverlayPanel
from ui.control import ControlPanel


class TFTApp:
    """应用主控 — 协调 ADB 截图 → YOLO 检测 → UI 展示的完整流水线。

    线程模型:
      - 主线程:  tkinter 事件循环（ControlPanel + OverlayPanel）
      - 检测线程: _detect_loop() — 每 0.5s 截图检测，结果放入队列
      - UI 回调:  _process_queue() — tkinter after() 定时消费队列更新控件
    """

    def __init__(self):
        self.detector = TFTDetector()
        self.tracker = CardTracker()
        self.overlay: OverlayPanel | None = None
        self.running = False                # 暂停/继续开关
        self._stop_event = threading.Event() # 退出信号
        self._thread: threading.Thread | None = None
        self._update_queue = queue.Queue(maxsize=10)  # 检测结果队列
        # 全局去重：跨区域（商店/棋盘/备战席）统一去重
        # 卡牌从商店买入后移到备战席不应重复计数
        self._last_seen_names: set[str] = set()

    def start(self):
        """启动应用：连接 ADB → 加载模型 → 启动检测线程 → 进入 UI 主循环"""
        if not connect_adb():
            print("[错误] 无法连接 MuMu，请确保模拟器已启动")
            return

        self.detector.load()

        self.overlay = OverlayPanel()

        self.running = False
        self._thread = threading.Thread(target=self._detect_loop, daemon=False)
        self._thread.start()

        control = ControlPanel(
            on_start=self.resume,
            on_stop=self.pause,
            on_roi=self.open_roi_editor,
        )
        self.overlay.after(100, self._init_overlay)
        self.overlay.after(50, self._process_queue)
        control.mainloop()
        self.stop()

    def _init_overlay(self):
        if self.overlay:
            self.overlay.update_status("已就绪")

    def _process_queue(self):
        """定时消费检测队列，在主线程中更新 UI（避免 tkinter 线程安全问题）"""
        while not self._update_queue.empty():
            try:
                msg = self._update_queue.get_nowait()
                if not self.overlay or not self.overlay.winfo_exists():
                    return  # overlay 已销毁，停止调度
                if msg["type"] == "shop":
                    self.overlay.update_shop(msg["data"])
                elif msg["type"] == "pool":
                    self.overlay.update_pool(msg["data"])
                elif msg["type"] == "status":
                    self.overlay.update_status(msg["data"])
            except Exception:
                pass
        if not self._stop_event.is_set():
            self.overlay.after(50, self._process_queue)

    def pause(self):
        self.running = False
        self._update_queue.put({"type": "status", "data": "已暂停"})

    def resume(self):
        self.running = True
        self._update_queue.put({"type": "status", "data": "检测中..."})

    def open_roi_editor(self):
        print("[ROI] 请在 config.py 中手动调整 ROI 坐标")

    def stop(self):
        """优雅退出：通知线程停止并等待"""
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=5)
        print("[系统] 已退出")

    def _detect_loop(self):
        while not self._stop_event.is_set():
            if not self.running:
                self._stop_event.wait(0.5)
                continue
            try:
                img = capture_screen()

                # ── 检测商店、棋盘、备战席 ──
                shop = detect_shop(self.detector, img)
                board = detect_board(self.detector, img)
                bench = detect_bench(self.detector, img)

                # ── 全局去重：汇总三区域后一次性对比上一帧 ──
                # 必须取并集而非逐个调用，否则 _last_seen_names 会被覆盖
                all_current = (
                    {d["class_name"] for d in shop} |
                    {d["class_name"] for d in board} |
                    {d["class_name"] for d in bench}
                )
                new_cards = all_current - self._last_seen_names
                for name in new_cards:
                    self.tracker.record(name)
                self._last_seen_names = all_current

                # ── 推送 UI 更新 ──
                if not self._update_queue.full():
                    self._update_queue.put({"type": "shop", "data": shop})
                    self._update_queue.put({"type": "pool", "data": self.tracker.cost_summary()})
                    self._update_queue.put({"type": "status", "data": f"检测中... 商店{len(shop)} 棋盘{len(board)} 席{len(bench)}"})
            except Exception as e:
                if not self._update_queue.full():
                    self._update_queue.put({"type": "status", "data": f"错误: {e}"})
            # 用 Event.wait 替代 time.sleep，退出时可立即响应
            self._stop_event.wait(0.5)


def main():
    app = TFTApp()
    app.start()


if __name__ == "__main__":
    main()
