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
    "R",
    "y",
    "Q",
    "G",
    "N",
    "i",
    "k",
    "B",
    "F",
    "L",
    "M",
    "X",
    "P",
    "Z",
    "U",
    "Y",
    "S",
    "J",
    "E",
    "D",
    "f",
]


class BismillahStep(BaseStep):
    """انتخاب فونت و کاراکتر بسم‌الله."""

    def build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_rowconfigure(1, weight=1)

        # انتخاب قالب فونت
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
            columnspan=2,
            sticky="ew",
            pady=(0, 20),
        )

        # پیش‌نمایش بزرگ بسم‌الله
        self.preview_frame = ctk.CTkFrame(
            self,
            fg_color=theme.WHITE,
            corner_radius=12,
            border_width=1,
            border_color=theme.CARD_BORDER,
        )
        self.preview_frame.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=(0, 12),
        )

        self.preview_frame.grid_columnconfigure(0, weight=1)
        self.preview_frame.grid_rowconfigure(0, weight=1)

        self.preview_label = ctk.CTkLabel(
            self.preview_frame,
            text=self.wizard.bismillah_char.get(),
            font=(
                BISMILLAH_FONTS[self.wizard.bismillah_template.get()],
                192,
            ),
            text_color=theme.TEXT_LIGHT,
        )
        self.preview_label.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=10,
            pady=10,
        )

        self.hint_label = ctk.CTkLabel(
            self.preview_frame,
            text="پیش‌نمایش بسم‌الله",
            font=(theme.FONT_FAMILY, 12),
            text_color=theme.MUTED_LIGHT,
        )
        self.hint_label.grid(
            row=1,
            column=0,
            pady=(0, 12),
        )

        # ستون انتخاب کاراکترها
        self.character_frame = ctk.CTkScrollableFrame(
            self,
            width=150,
            height=360,
            fg_color="transparent",
            corner_radius=10,
        )
        self.character_frame.grid(
            row=1,
            column=1,
            sticky="ns",
        )

        self.character_buttons = []

        for character in BISMILLAH_CHARACTERS:
            button = ctk.CTkButton(
                self.character_frame,
                text=character,
                font=(
                    BISMILLAH_FONTS[self.wizard.bismillah_template.get()],
                    32,
                ),
                width=110,
                height=68,
                corner_radius=10,
                border_width=1,
                border_color=theme.BORDER,
                fg_color=theme.PRIMARY_LIGHT,
                hover_color=theme.GRAY,
                text_color=theme.TEXT_LIGHT,
                command=lambda char=character: self._select_character(char),
            )
            button.pack(
                fill="x",
                padx=5,
                pady=4,
            )

            self.character_buttons.append((character, button))

        self._update_character_selection()

    def _select_character(self, character):
        """انتخاب کاراکتر بسم‌الله."""

        self.wizard.bismillah_char.set(character)
        self._update_preview()

    def _update_preview(self, _value=None):
        """به‌روزرسانی پیش‌نمایش با تغییر فونت یا کاراکتر."""

        font_name = BISMILLAH_FONTS[self.wizard.bismillah_template.get()]

        self.preview_label.configure(
            text=self.wizard.bismillah_char.get(),
            font=(font_name, 192),
        )

        # تغییر فونت تمام گزینه‌های انتخاب
        for character, button in self.character_buttons:
            button.configure(
                font=(font_name, 32),
            )

        self._update_character_selection()

    def _update_character_selection(self):
        """مشخص کردن کاراکتر انتخاب‌شده."""

        selected_character = self.wizard.bismillah_char.get()

        for character, button in self.character_buttons:
            if character == selected_character:
                button.configure(
                    border_color=theme.PRIMARY,
                    border_width=2,
                    fg_color=theme.PRIMARY_LIGHT,
                )
            else:
                button.configure(
                    border_color=theme.BORDER,
                    border_width=1,
                    fg_color=theme.WHITE,
                )
