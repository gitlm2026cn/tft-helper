"""半透明信息浮窗 — 显示检测结果和卡池统计"""

import customtkinter as ctk
from config import OVERLAY_WIDTH, OVERLAY_HEIGHT, OVERLAY_ALPHA, OVERLAY_TOPMOST


class OverlayPanel(ctk.CTkToplevel):
    """置顶半透明浮窗"""

    def __init__(self):
        super().__init__()
        self.title("金铲铲助手")
        self.geometry(f"{OVERLAY_WIDTH}x{OVERLAY_HEIGHT}+100+100")
        self.attributes("-topmost", OVERLAY_TOPMOST)
        self.attributes("-alpha", OVERLAY_ALPHA)
        self.overrideredirect(True)

        self._drag_x = 0
        self._drag_y = 0
        self.bind("<Button-1>", self._start_drag)
        self.bind("<B1-Motion>", self._do_drag)

        # 标题
        ctk.CTkLabel(
            self, text="♟ 金铲铲助手", font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#1f1f1f", corner_radius=8,
        ).pack(fill="x", padx=6, pady=(6, 2))

        # 状态
        self.status_label = ctk.CTkLabel(
            self, text="等待检测...", font=ctk.CTkFont(size=11), text_color="#888")
        self.status_label.pack(pady=2)

        # 商店
        ctk.CTkLabel(self, text="🏪 商店", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=10, pady=(8, 2))
        self.shop_text = ctk.CTkTextbox(self, height=80, font=ctk.CTkFont(size=11))
        self.shop_text.pack(fill="x", padx=10, pady=2)

        # 卡池
        ctk.CTkLabel(self, text="📊 卡池统计", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=10, pady=(8, 2))
        self.pool_text = ctk.CTkTextbox(self, height=300, font=ctk.CTkFont(size=10))
        self.pool_text.pack(fill="both", expand=True, padx=10, pady=(2, 6))

        # 关闭
        ctk.CTkButton(self, text="✕", width=30, height=24, command=self.withdraw, fg_color="#333").place(x=OVERLAY_WIDTH - 36, y=10)

    def _start_drag(self, event):
        self._drag_x, self._drag_y = event.x, event.y

    def _do_drag(self, event):
        self.geometry(f"+{self.winfo_x() + event.x - self._drag_x}+{self.winfo_y() + event.y - self._drag_y}")

    def update_status(self, text: str):
        self.status_label.configure(text=text)

    def update_shop(self, detections: list[dict]):
        self.shop_text.delete("1.0", "end")
        if not detections:
            self.shop_text.insert("1.0", "未检测到卡牌")
            return
        for d in detections:
            self.shop_text.insert("end", f"● {d['class_name']}  ({d['confidence']:.0%})\n")

    def update_pool(self, summary: dict):
        self.pool_text.delete("1.0", "end")
        for cost in [1, 2, 3, 4, 5]:
            s = summary.get(cost)
            if s is None:
                continue
            self.pool_text.insert("end", f"━━  {cost}费  ━━\n")
            self.pool_text.insert("end", f"总池:{s['total_pool']}  已出:{s['seen']}  剩余:{s['remaining']}\n")
            line = "  ".join(f"{n}:{c}" for n, c in s.get("champs", {}).items())
            self.pool_text.insert("end", line + "\n\n")


