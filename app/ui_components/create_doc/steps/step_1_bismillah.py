
"""مرحله اول ساخت سند: انتخاب فونت و کاراکتر بسم‌الله."""

import customtkinter as ctk

from .base_step import BaseStep
from .... import theme
from ...form_components import FormSelect


BISMILLAH_TEMPLATES = [
    "قالب نوع اول",
    "قالب نوع دوم",
    "قالب نوع سوم",
]

BISMILLAH_FONTS = {
    "قالب نوع اول": "Besmellah 1",
    "قالب نوع دوم": "Besmellah 2",
    "قالب نوع سوم": "Besmellah 3",
}

BISMILLAH_CHARACTERS = [
    "R", "y", "Q", "G", "N", "i", "k",
    "B", "F", "L", "M", "X", "P", "Z",
    "U", "Y", "S", "J", "E", "D", "f",
]


class BismillahStep(BaseStep):
    """انتخاب فونت و کاراکتر بسم‌الله."""

    def build(self):
        self.grid_columnconfigure(0, weight=1)

        self.template_select = FormSelect(
            self,
            label="قالب بسم‌الله",
            values=BISMILLAH_TEMPLATES,
            variable=self.wizard.bismillah_template,
            width=600,
            height=42,
            show_label=False,
            command=self._update_preview,
        )
        self.template_select.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 20),
        )

        self.character_select = FormSelect(
            self,
            label="نشان بسم‌الله",
            values=BISMILLAH_CHARACTERS,
            variable=self.wizard.bismillah_char,
            width=600,
            height=42,
            show_label=False,
            command=self._update_preview,
        )
        self.character_select.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 20),
        )

        self.preview_label = ctk.CTkLabel(
            self,
            text=self.wizard.bismillah_char.get(),
            font=(
                BISMILLAH_FONTS[self.wizard.bismillah_template.get()],
                192,
            ),
            text_color=theme.TEXT_LIGHT,
        )
        self.preview_label.grid(
            row=2,
            column=0,
            sticky="nsew",
            pady=(0,5),
        )

        self.hint_label = ctk.CTkLabel(
            self,
            text="پیش‌نمایش بسم‌الله",
            font=(theme.FONT_FAMILY, 12),
            text_color=theme.MUTED_LIGHT,
        )
        self.hint_label.grid(row=3, column=0)

    def _update_preview(self, _value=None):
        """به‌روزرسانی پیش‌نمایش با تغییر فونت یا کاراکتر."""

        font_name = BISMILLAH_FONTS[
            self.wizard.bismillah_template.get()
        ]

        self.preview_label.configure(
            text=self.wizard.bismillah_char.get(),
            font=(font_name, 192),
        )
