"""کامپوننت‌های مشترک فرم‌های PythonNegar."""

import customtkinter as ctk
from .. import theme
import ctypes


def switch_keyboard_language(language):
    """تغییر زبان کیبورد ویندوز."""

    layouts = {
        "fa": "00000429",
        "en": "00000409",
    }

    layout_id = layouts.get(language)

    if not layout_id:
        return

    try:
        user32 = ctypes.WinDLL("user32", use_last_error=True)

        keyboard_layout = user32.LoadKeyboardLayoutW(
            layout_id,
            0x00000001,
        )

        if keyboard_layout:
            user32.ActivateKeyboardLayout(
                keyboard_layout,
                0,
            )

    except (AttributeError, OSError):
        pass


class FormEntry(ctk.CTkFrame):
    """فیلد متنی با Placeholder.

    CTkEntry هنگام استفاده از textvariable، placeholder_text را نشان نمی‌دهد؛
    به همین دلیل placeholder همیشه با یک لیبل روی Entry ساخته می‌شود تا در
    هر دو حالت (با و بدون textvariable) رفتار یکسانی داشته باشد.
    """

    def __init__(
        self,
        master,
        label,
        width=260,
        height=42,
        placeholder_text="",
        textvariable=None,
        show_label=False,
        keyboard_language=None,
        **kwargs,
    ):
        super().__init__(
            master,
            width=width,
            fg_color="transparent",
            **kwargs,
        )

        self.grid_columnconfigure(0, weight=1)

        self._textvariable = textvariable
        self._trace_id = None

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

        # placeholder_text عمداً به CTkEntry داده نمی‌شود (لیبل دستی جایگزین است)
        self.entry = ctk.CTkEntry(
            self,
            height=height,
            textvariable=textvariable,
            font=(theme.FONT_FAMILY, 12),
            fg_color=theme.WHITE,
            border_color=theme.BORDER,
            text_color=theme.TEXT_LIGHT,
            corner_radius=9,
            justify="right",
        )

        self.entry.grid(
            row=1 if show_label else 0,
            column=0,
            sticky="ew",
        )

        if keyboard_language:
            self.entry.bind(
                "<FocusIn>",
                lambda event: switch_keyboard_language(keyboard_language),
                add="+",
            )

        # placeholder دستی روی فیلد
        self._hint = ctk.CTkLabel(
            self.entry,
            text=placeholder_text,
            text_color=theme.MUTED_LIGHT,
            fg_color="transparent",
            font=(theme.FONT_FAMILY, 10),
        )

        # کلیک روی متن placeholder باید فوکوس را به فیلد بدهد
        self._hint.bind("<Button-1>", lambda event: self.entry.focus_set())

        if textvariable is not None:
            self._trace_id = textvariable.trace_add("write", self._refresh_hint)
        else:
            self.entry.bind("<KeyRelease>", self._refresh_hint, add="+")

        self._refresh_hint()

    # ------------------------------------------------------------------

    def _current_value(self):
        # با textvariable، مقدار را از خود متغیر می‌خوانیم؛ چون هنگام اجرای trace
        # متن Entry هنوز به‌روز نشده است.
        if self._textvariable is not None:
            return self._textvariable.get()

        return self.entry.get()

    def _refresh_hint(self, *args):
        """نمایش placeholder فقط وقتی فیلد خالی است."""

        try:
            if not self.entry.winfo_exists():
                return

            if self._current_value():
                self._hint.place_forget()
            else:
                self._hint.place(relx=1.0, x=-12, rely=0.5, anchor="e")
                self._hint.lift()

        except Exception:
            # ویجت در حال حذف شدن است
            pass

    def destroy(self):
        """حذف trace از متغیر، تا بعد از بسته شدن فرم روی ویجت حذف‌شده اجرا نشود."""

        if self._textvariable is not None and self._trace_id is not None:
            try:
                self._textvariable.trace_remove("write", self._trace_id)
            except Exception:
                pass

            self._trace_id = None

        super().destroy()

    # ------------------------------------------------------------------

    def get(self):
        return self.entry.get()

    def insert(self, index, value):
        self.entry.insert(index, value)
        self._refresh_hint()

    def delete(self, first, last=None):
        self.entry.delete(first, last)
        self._refresh_hint()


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
