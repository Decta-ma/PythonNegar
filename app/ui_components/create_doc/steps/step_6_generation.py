
"""مرحله ششم: ساخت سند."""

import customtkinter as ctk

from .base_step import BaseStep
from .... import theme


class GenerationStep(BaseStep):

    def build(self):
        self.grid_columnconfigure(0, weight=1)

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
