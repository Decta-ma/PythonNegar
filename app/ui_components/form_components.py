"""فیلد متنی فرم با Placeholder، اعتبارسنجی (خالی نبودن و زبان) و تعویض کیبورد."""

import ctypes
import unicodedata

import customtkinter as ctk

try:
    from .. import theme
    from ..rtl_cursor import enable_rtl_cursor
except ImportError:
    from app import theme
    from app.rtl_cursor import enable_rtl_cursor


# رنگ خطا؛ بهتر است DANGER = "#DC2626" را به theme.py هم اضافه کنی.
ERROR_COLOR = theme.ERROR_COLOR

# مدت نمایش خطای موقت (وقتی کاراکتر نامجاز تایپ یا paste می‌شود)
FLASH_MS = 1600

LANGUAGE_FA = "fa"
LANGUAGE_EN = "en"

MESSAGES = {
    "required": "این فیلد نباید خالی باشد",
    LANGUAGE_FA: "این فیلد را باید فارسی بنویسید",
    LANGUAGE_EN: "این فیلد را باید انگلیسی بنویسید",
}


# ----------------------------------------------------------------------
# تعویض زبان کیبورد
# ----------------------------------------------------------------------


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


# ----------------------------------------------------------------------
# تشخیص زبان
# ----------------------------------------------------------------------


def _is_latin_letter(char):
    """حرف لاتین (شامل حروف لاتین با علامت)."""

    return unicodedata.name(char, "").startswith("LATIN")


def _is_persian_script(char):
    """حروف و ارقام فارسی/عربی، شکل‌های ارائه‌ای و نیم‌فاصله."""

    code = ord(char)

    return (
        0x0600 <= code <= 0x06FF
        or 0x0750 <= code <= 0x077F
        or 0x08A0 <= code <= 0x08FF
        or 0xFB50 <= code <= 0xFDFF
        or 0xFE70 <= code <= 0xFEFF
        or code == 0x200C
    )


def has_wrong_language(text, language):
    """True اگر متن کاراکتری از زبان نامجاز این فیلد داشته باشد.

    فیلد فارسی: حروف لاتین مجاز نیست (ارقام، فاصله و علائم آزادند).
    فیلد انگلیسی: حروف، ارقام و نیم‌فاصلهٔ فارسی/عربی مجاز نیست.
    """

    if language == LANGUAGE_FA:
        return any(_is_latin_letter(char) for char in text)

    if language == LANGUAGE_EN:
        return any(_is_persian_script(char) for char in text)

    return False


# ----------------------------------------------------------------------
# فیلد
# ----------------------------------------------------------------------


class FormEntry(ctk.CTkFrame):
    """فیلد متنی با Placeholder و اعتبارسنجی.

    CTkEntry هنگام استفاده از textvariable، placeholder_text را نشان نمی‌دهد؛
    به همین دلیل placeholder همیشه با یک لیبل روی Entry ساخته می‌شود تا در
    هر دو حالت (با و بدون textvariable) رفتار یکسانی داشته باشد.

    language: "fa" | "en" | None
        فیلد فارسی از تایپ حروف لاتین و فیلد انگلیسی از تایپ حروف فارسی
        جلوگیری می‌کند (تایپ و paste).
    required: اگر True باشد، validate() فیلد خالی را نمی‌پذیرد.
    keyboard_language: "fa" | "en" | None
        با ورود به فیلد، زبان کیبورد ویندوز تغییر می‌کند.

    خطا به‌جای placeholder و با رنگ قرمز نمایش داده می‌شود. اگر فیلد متن
    داشته باشد (placeholder دیده نمی‌شود)، فقط کادر فیلد قرمز می‌شود.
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
        language=None,
        required=True,
        **kwargs,
    ):
        super().__init__(
            master,
            width=width,
            fg_color="transparent",
            **kwargs,
        )

        self.grid_columnconfigure(0, weight=1)

        self.language = language
        self.required = required

        self._textvariable = textvariable
        self._trace_id = None
        self._error = None
        self._flash_job = None

        if not placeholder_text:
            placeholder_text = label

        self._placeholder = placeholder_text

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

        # جلوگیری از تایپ و paste حروف زبان نامجاز
        # (language خودِ FormEntry است و به CTkEntry داده نمی‌شود)
        entry_options = {}

        if language in (LANGUAGE_FA, LANGUAGE_EN):
            entry_options["validate"] = "key"
            entry_options["validatecommand"] = (
                self.register(self._allow_edit),
                "%P",
                "%d",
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
            **entry_options,
        )

        self.entry.grid(
            row=1 if show_label else 0,
            column=0,
            sticky="ew",
        )

        if language == LANGUAGE_FA:
            enable_rtl_cursor(self.entry)

        if keyboard_language:
            self.entry.bind(
                "<FocusIn>",
                lambda event: switch_keyboard_language(keyboard_language),
                add="+",
            )

        # placeholder دستی؛ متن خطا هم در همین لیبل و با رنگ قرمز نمایش داده می‌شود
        self._hint = ctk.CTkLabel(
            self.entry,
            text=placeholder_text,
            text_color=theme.MUTED_LIGHT,
            fg_color="transparent",
            font=(theme.FONT_FAMILY, 12),
        )

        # کلیک روی متن placeholder باید فوکوس را به فیلد بدهد
        self._hint.bind("<Button-1>", lambda event: self.entry.focus_set())

        self._last_value = self._current_value()

        if textvariable is not None:
            self._trace_id = textvariable.trace_add("write", self._on_change)
        else:
            self.entry.bind("<KeyRelease>", self._on_change, add="+")

        self._refresh_hint()

    # ------------------------------------------------------------------
    # اعتبارسنجی هنگام ویرایش
    # ------------------------------------------------------------------

    def _allow_edit(self, proposed, action):
        """تصمیم Tk برای هر ویرایش؛ False یعنی ویرایش رد شود."""

        # فقط درج واقعی (تایپ و paste، یعنی action == "1") بررسی می‌شود.
        # حذف ("0") همیشه مجاز است. تغییر مقدار از بیرون با textvariable ("-1")
        # هم نباید رد شود؛ چون اگر Tk آن را رد‌شده ببیند، اعتبارسنجی فیلد را برای
        # همیشه خاموش می‌کند.
        if action != "1":
            return True

        if has_wrong_language(proposed, self.language):
            self._set_error(MESSAGES[self.language], persistent=False)
            return False

        return True

    def validate(self):
        """بررسی نهایی فیلد (خالی نبودن و زبان). True یعنی معتبر است."""

        value = self._current_value().strip()

        if self.required and not value:
            self._set_error(MESSAGES["required"], persistent=True)
            return False

        if self.language and has_wrong_language(value, self.language):
            self._set_error(MESSAGES[self.language], persistent=True)
            return False

        self._clear_error()
        return True

    # ------------------------------------------------------------------
    # نمایش و پاک کردن خطا
    # ------------------------------------------------------------------

    def _cancel_flash(self):
        if self._flash_job is not None:
            try:
                self.after_cancel(self._flash_job)
            except Exception:
                pass

            self._flash_job = None

    def _set_error(self, message, persistent):
        self._cancel_flash()
        self._error = message

        try:
            self.entry.configure(border_color=ERROR_COLOR)
        except Exception:
            return

        self._refresh_hint()

        if not persistent:
            self._flash_job = self.after(FLASH_MS, self._clear_error)

    def _clear_error(self):
        self._cancel_flash()

        if self._error is None:
            return

        self._error = None

        try:
            self.entry.configure(border_color=theme.BORDER)
        except Exception:
            return

        self._refresh_hint()

    # ------------------------------------------------------------------

    def _current_value(self):
        # با textvariable، مقدار را از خود متغیر می‌خوانیم؛ چون هنگام اجرای trace
        # متن Entry هنوز به‌روز نشده است.
        if self._textvariable is not None:
            return self._textvariable.get()

        return self.entry.get()

    def _on_change(self, *args):
        """با تغییر واقعی مقدار، خطای قبلی پاک می‌شود."""

        value = self._current_value()

        # KeyRelease برای کلیدی که رد شده هم می‌آید؛ فقط تغییر واقعی مهم است
        if value != self._last_value:
            self._last_value = value
            self._clear_error()

        self._refresh_hint()

    def _refresh_hint(self, *args):
        """نمایش placeholder (یا متن خطا) فقط وقتی فیلد خالی است."""

        try:
            if not self.entry.winfo_exists():
                return

            if self._current_value():
                self._hint.place_forget()
                return

            if self._error:
                self._hint.configure(text=self._error, text_color=ERROR_COLOR)
            else:
                self._hint.configure(
                    text=self._placeholder,
                    text_color=theme.MUTED_LIGHT,
                )

            self._hint.place(relx=1.0, x=-12, rely=0.5, anchor="e")
            self._hint.lift()

        except Exception:
            # ویجت در حال حذف شدن است
            pass

    def destroy(self):
        """حذف trace و کار زمان‌بندی‌شده، تا بعد از بسته شدن فرم اجرا نشوند."""

        self._cancel_flash()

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

    def focus(self):
        self.entry.focus_set()

    def insert(self, index, value):
        self.entry.insert(index, value)
        self._on_change()

    def delete(self, first, last=None):
        self.entry.delete(first, last)
        self._on_change()


def validate_fields(fields):
    """همهٔ فیلدها را بررسی می‌کند و روی اولین فیلد نامعتبر فوکوس می‌دهد.

    True فقط وقتی برمی‌گردد که همهٔ فیلدها معتبر باشند.
    """

    first_invalid = None

    for field in fields:
        if not field.validate() and first_invalid is None:
            first_invalid = field

    if first_invalid is not None:
        first_invalid.focus()
        return False

    return True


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
        command=None,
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
            command=command,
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
