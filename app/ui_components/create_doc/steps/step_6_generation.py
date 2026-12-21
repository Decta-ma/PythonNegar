"""مرحله ششم: ساخت سند."""

import customtkinter as ctk

from .base_step import BaseStep
from .... import theme


class GenerationStep(BaseStep):

    def build(self):
        self.grid_columnconfigure(0, weight=1)

        # محتوای اصلی مرحله
        ctk.CTkLabel(
            self,
            text="آماده ساخت سند هستید",
            font=(theme.FONT_FAMILY, 20, "bold"),
            text_color=theme.PRIMARY,
        ).grid(
            row=0,
            column=0,
            pady=(35, 15),
        )

        ctk.CTkLabel(
            self,
            text="با انتخاب دکمه «ساخت سند»، فایل Word ایجاد خواهد شد.",
            font=(theme.FONT_FAMILY, 13),
            text_color=theme.TEXT_LIGHT,
        ).grid(
            row=1,
            column=0,
            pady=10,
        )

        ctk.CTkLabel(
            self,
            text=(
                "محل ذخیره: Documents\\نگارها\\آزادنگار"
                if getattr(self.wizard, "university_key", "yazd") == "azad"
                else "محل ذخیره: Documents\\نگارها\\یزدنگار"
            ),
            font=(theme.FONT_FAMILY, 12),
            text_color=theme.MUTED_LIGHT,
        ).grid(
            row=2,
            column=0,
            pady=10,
        )

        # لودر؛ در ابتدا مخفی است
        self.loading_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        self.loader = ctk.CTkProgressBar(
            self.loading_frame,
            width=180,
            mode="indeterminate",
            progress_color=theme.PRIMARY,
        )
        self.loader.pack(pady=(0, 12))

        self.status_label = ctk.CTkLabel(
            self.loading_frame,
            text="در حال ساخت سند...",
            font=(theme.FONT_FAMILY, 14, "bold"),
            text_color=theme.TEXT_LIGHT,
        )
        self.status_label.pack()

    def show_loading(self):
        self.loading_frame.grid(
            row=3,
            column=0,
            pady=25,
        )
        self.loader.start()

        # رسم فوری لودر، پیش از شروع کار سنگین ساخت سند
        self.update_idletasks()

    def hide_loading(self):
        self.loader.stop()
        self.loading_frame.grid_remove()

    def start_generation(self):
        self.generation_step.show_loading()
        self.next_button.configure(state="disabled")  # جلوگیری از کلیک دوباره

        # ۵۰ میلی‌ثانیه بعد، وقتی لودر رسم شد
        self.after(50, self._run_generation)

    def _run_generation(self):
        try:
            ...  # ساخت سند (همان کد فعلی‌ات)
        finally:
            self.generation_step.hide_loading()
            self.next_button.configure(state="normal")
