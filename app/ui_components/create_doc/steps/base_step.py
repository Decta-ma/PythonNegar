import customtkinter as ctk


class BaseStep(ctk.CTkFrame):
    """کلاس پایه برای تمام مراحل ساخت سند."""

    def __init__(self, master, wizard):
        super().__init__(
            master,
            fg_color="transparent",
        )

        self.wizard = wizard

        self.grid_columnconfigure(0, weight=1)

    def build(self):
        """ساخت محتوای مرحله."""
        raise NotImplementedError(
            "هر مرحله باید متد build را پیاده‌سازی کند."
        )