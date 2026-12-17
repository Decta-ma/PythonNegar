"""کامپوننت‌های مشترک فرم‌های PythonNegar."""

import customtkinter as ctk
from .. import theme


class FormEntry(ctk.CTkFrame):
    """فیلد متنی با Placeholder."""

    def __init__(
        self,
        master,
        label,
        width=260,
        height=42,
        placeholder_text="",
        textvariable=None,
        show_label=True,
        **kwargs,
    ):
        super().__init__(
            master,
            width=width,
            fg_color="transparent",
            **kwargs,
        )

        self.grid_columnconfigure(0, weight=1)

        if not placeholder_text:
            placeholder_text = label

        if show_label:
            self.label = ctk.CTkLabel(
                self,
                text=label,
                font=(theme.FONT_FAMILY, 10, "bold"),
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
            font=(theme.FONT_FAMILY, 10),
            fg_color=theme.WHITE,
            border_color=theme.BORDER,
            text_color=theme.TEXT_LIGHT,
            placeholder_text_color=theme.MUTED_LIGHT,
            corner_radius=9,
            justify="right",
        )

        self.entry.grid(
            row=1 if show_label else 0,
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
    """منوی انتخابی با متن راهنمای داخل منو."""

    def __init__(
        self,
        master,
        label,
        values,
        width=260,
        height=42,
        variable=None,
        placeholder_text="",
        show_label=False,
        **kwargs,
    ):
        super().__init__(
            master,
            width=width,
            fg_color="transparent",
            **kwargs,
        )

        self.grid_columnconfigure(0, weight=1)

        if variable is None:
            variable = ctk.StringVar()

        self.variable = variable

        if not placeholder_text:
            placeholder_text = label

        # مقدار اولیه منو
        if not self.variable.get():
            self.variable.set(placeholder_text)

        if show_label:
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
            variable=self.variable,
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
            row=1 if show_label else 0,
            column=0,
            sticky="ew",
        )

        self.select.configure(width=width)

        # اطمینان از نمایش مقدار اولیه
        self.select.set(self.variable.get())

    def get(self):
        return self.select.get()

    def set(self, value):
        self.select.set(value)