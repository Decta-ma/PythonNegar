"""کامپوننت‌های مشترک فرم‌های PythonNegar."""

import customtkinter as ctk
from .. import theme


class FormEntry(ctk.CTkFrame):
    """فیلد متنی همراه با برچسب."""

    def __init__(
        self,
        master,
        label,
        width=260,
        height=42,
        placeholder_text="",
        textvariable=None,
        **kwargs,
    ):
        super().__init__(
            master,
            width=width,
            fg_color="transparent",
            **kwargs,
        )

        self.grid_columnconfigure(0, weight=1)

        self.label = ctk.CTkLabel(
            self,
            text=label,
            font=(theme.FONT_FAMILY, 13, "bold"),
            text_color=theme.TEXT_LIGHT,
            anchor="e",
        )
        self.label.grid(
            row=0,
            column=0,
            sticky="e",
            pady=(0, 8),
        )

        self.entry = ctk.CTkEntry(
            self,
            height=height,
            placeholder_text=placeholder_text,
            textvariable=textvariable,
            font=(theme.FONT_FAMILY, 13),
            fg_color=theme.WHITE,
            border_color=theme.BORDER,
            text_color=theme.TEXT_LIGHT,
            placeholder_text_color=theme.MUTED_LIGHT,
            corner_radius=9,
            justify="right",
        )
        self.entry.grid(
            row=1,
            column=0,
            sticky="ew",
        )

    def get(self):
        return self.entry.get()

    def insert(self, index, value):
        self.entry.insert(index, value)

    def delete(self, first, last=None):
        self.entry.delete(first, last)


class FormSelect(ctk.CTkFrame):
    """منوی انتخابی همراه با برچسب."""

    def __init__(
        self,
        master,
        label,
        values,
        width=260,
        height=42,
        variable=None,
        **kwargs,
    ):
        super().__init__(
            master,
            width=width,
            fg_color="transparent",
            **kwargs,
        )

        self.grid_columnconfigure(0, weight=1)

        self.label = ctk.CTkLabel(
            self,
            text=label,
            font=(theme.FONT_FAMILY, 13, "bold"),
            text_color=theme.TEXT_LIGHT,
            anchor="e",
        )
        self.label.grid(
            row=0,
            column=0,
            sticky="e",
            pady=(0, 8),
        )

        self.select = ctk.CTkOptionMenu(
            self,
            values=values,
            variable=variable,
            width=width,
            height=height,
            font=(theme.FONT_FAMILY, 13),
            dropdown_font=(theme.FONT_FAMILY, 13),
            fg_color=theme.PRIMARY,
            button_color=theme.PRIMARY,
            button_hover_color=theme.PRIMARY_HOVER,
            dropdown_fg_color=theme.WHITE,
            dropdown_text_color=theme.TEXT_LIGHT,
            dropdown_hover_color=theme.PRIMARY_LIGHT,
            text_color=theme.WHITE,
            corner_radius=9,
            anchor="e",
        )
        self.select.grid(
            row=1,
            column=0,
            sticky="ew",
        )
        
        self.select.configure(width=width)

    def get(self):
        return self.select.get()

    def set(self, value):
        self.select.set(value)