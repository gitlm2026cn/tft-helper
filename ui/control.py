"""控制面板"""

from typing import Callable
import customtkinter as ctk


class ControlPanel(ctk.CTk):
    def __init__(self, on_start: Callable[[], None], on_stop: Callable[[], None], on_roi: Callable[[], None]):
        super().__init__()
        self.title("金铲铲助手 - 控制台")
        self.geometry("280x200")
        self.resizable(False, False)

        self._on_start = on_start
        self._on_stop = on_stop
        self._on_roi = on_roi

        ctk.CTkLabel(self, text="金铲铲半自动助手", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(12, 4))
        ctk.CTkLabel(self, text="YOLO 卡牌识别 + 记牌", font=ctk.CTkFont(size=11), text_color="#666").pack()

        self.btn_start = ctk.CTkButton(self, text="▶ 开始检测", command=self._start, fg_color="#2e7d32")
        self.btn_start.pack(pady=(14, 4), padx=20, fill="x")

        self.btn_stop = ctk.CTkButton(self, text="⏸ 暂停", command=self._stop, fg_color="#555", state="disabled")
        self.btn_stop.pack(pady=2, padx=20, fill="x")

        ctk.CTkButton(self, text="📐 调整 ROI", command=self._on_roi, fg_color="#333").pack(pady=2, padx=20, fill="x")

        ctk.CTkLabel(self, text="YOLO 识别 · 浮窗辅助 · 手动操作", font=ctk.CTkFont(size=9), text_color="#444").pack(pady=(8, 0))

    def _start(self):
        self.btn_start.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        self._on_start()

    def _stop(self):
        self.btn_start.configure(state="normal")
        self.btn_stop.configure(state="disabled")
        self._on_stop()
