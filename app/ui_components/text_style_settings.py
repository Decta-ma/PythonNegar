"""پنجرهٔ «تنظیمات استایل متن»."""

from tkinter import font as tkfont
from tkinter import messagebox
import win32gui

import customtkinter as ctk
import pywintypes

from .. import theme
from ..text_format import style_settings
from ..text_format.constants import COLOR_KEEP, COLORS, SETTINGS_STYLES

_ERRORS = (ValueError, RuntimeError, pywintypes.com_error)

WIN_W = 420
WIN_H = 640


def _put(widget, text):
    """مقدار فیلد را عوض می‌کند (Entry و ComboBox رفتار متفاوتی دارند)."""
    if isinstance(widget, ctk.CTkEntry):
        widget.delete(0, "end")
        widget.insert(0, text)
    else:
        widget.set(text)


def show_text_style_settings(app):
    # جلوگیری از باز شدن چند پنجره
    old = getattr(app, "text_style_window", None)
    if old is not None and old.winfo_exists():
        old.focus()
        return

    try:
        app.engine.ensure_ready()
    except RuntimeError as error:
        messagebox.showerror("خطا", str(error))
        return

    refs = dict(SETTINGS_STYLES)
    ui_font = ctk.CTkFont(family="Vazirmatn", size=11)

    window = ctk.CTkToplevel(app)
    app.text_style_window = window
    window.title("تنظیمات استایل متن")
    window.resizable(False, False)
    window.configure(fg_color=theme.GRAY_LIGHT)
    window.transient(app)
    window.grab_set()

    # ارتفاع متناسب با صفحه
    height = min(WIN_H, window.winfo_screenheight() - 100)
    try:
     word_hwnd = app.word_hwnd

     if not word_hwnd or not win32gui.IsWindow(word_hwnd):
        raise RuntimeError("پنجره Word در دسترس نیست.")

     left, top, right, bottom = win32gui.GetWindowRect(word_hwnd)

     word_width = right - left
     word_height = bottom - top

     x = left + (word_width - WIN_W) // 2
     y = top + (word_height - height) // 2

    except Exception:
     x = app.winfo_rootx() + (app.winfo_width() - WIN_W) // 2
     y = app.winfo_rooty() + (app.winfo_height() - height) // 2

    window.geometry(f"{WIN_W}x{height}+{x}+{y}")

    def close_window():
        window.destroy()
        app.text_style_window = None

    window.protocol("WM_DELETE_WINDOW", close_window)

    # پنل اصلی
    panel = ctk.CTkFrame(
        window,
        fg_color=theme.WHITE,
        corner_radius=16,
        border_width=1,
        border_color=theme.BORDER,
    )
    panel.pack(fill="both", expand=True, padx=14, pady=14)

    # سربرگ
    ctk.CTkLabel(
        panel,
        text="تنظیمات استایل متن",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=15,
            weight="bold",
        ),
        text_color=theme.TEXT_LIGHT,
    ).pack(pady=(14, 4))

    # دکمه اعمال تنظیمات
    apply_button = ctk.CTkButton(
        panel,
        text="اعمال تنظیمات",
        height=44,
        corner_radius=10,
        font=ui_font,
        fg_color=theme.PRIMARY,
        hover_color=theme.PRIMARY_HOVER,
        text_color=theme.WHITE,
    )
    apply_button.pack(
        side="bottom",
        fill="x",
        padx=20,
        pady=(8, 16),
    )

    # ناحیه اسکرول
    scroll = ctk.CTkScrollableFrame(
        panel,
        fg_color="transparent",
        scrollbar_button_color=theme.SAGE,
        scrollbar_button_hover_color=theme.PRIMARY_HOVER,
    )
    scroll.pack(
        fill="both",
        expand=True,
        padx=4,
        pady=(0, 0),
    )

    # ابزارهای چیدمان
    def section(title):
        ctk.CTkLabel(
            scroll,
            text=title,
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=12,
                weight="bold",
            ),
            text_color=theme.PRIMARY,
        ).pack(
            anchor="e",
            padx=16,
            pady=(9, 3),
        )

    def labeled(title, widget):
        ctk.CTkLabel(
            scroll,
            text=title,
            font=ui_font,
            text_color=theme.MUTED_LIGHT,
        ).pack(
            anchor="e",
            padx=18,
            pady=(4, 0),
        )

        widget.pack(
            fill="x",
            padx=16,
            pady=(3, 0),
        )
        return widget

    def entry():
        return ctk.CTkEntry(
            scroll,
            height=38,
            font=ui_font,
            justify="right",
            fg_color=theme.GRAY_LIGHT,
            border_color=theme.BORDER,
            text_color=theme.TEXT_LIGHT,
        )

    def font_box():
        return ctk.CTkComboBox(
            scroll,
            values=fonts,
            height=38,
            font=ui_font,
            fg_color="#EEEEF4",
            border_color=theme.BORDER,
            button_color="#C5C5D5",
            button_hover_color="#B5B5C9",
            dropdown_fg_color="#F7F7FA",
            dropdown_hover_color="#E8E8F2",
            text_color=theme.TEXT_LIGHT,
            dropdown_text_color=theme.TEXT_LIGHT,
        )

    fonts = sorted(
        {name for name in tkfont.families(window) if not name.startswith("@")}
    )
    fields = {}

    # فرم
    section("انتخاب نوع قالب")

    style_box = labeled(
        "نوع قالب",
        ctk.CTkComboBox(
            scroll,
            values=list(refs),
            height=38,
            font=ui_font,
            state="readonly",
            command=lambda name: load_style(name),
            fg_color="#EEEEF4",
            border_color=theme.BORDER,
            button_color="#C5C5D5",
            button_hover_color="#B5B5C9",
            dropdown_fg_color="#F7F7FA",
            dropdown_hover_color="#E8E8F2",
            text_color=theme.TEXT_LIGHT,
            dropdown_text_color=theme.TEXT_LIGHT,
        ),
    )
    style_box.set("")

    section("تنظیم فونت")

    fields["fa_font"] = labeled("نوع فونت فارسی", font_box())
    fields["fa_size"] = labeled("اندازهٔ فونت فارسی", entry())
    fields["en_font"] = labeled("نوع فونت انگلیسی", font_box())
    fields["en_size"] = labeled("اندازهٔ فونت انگلیسی", entry())

    fields["color"] = labeled(
        "رنگ فونت",
        ctk.CTkOptionMenu(
            scroll,
            values=[*COLORS, COLOR_KEEP],
            height=38,
            font=ui_font,
            fg_color="#EEEEF4",
            button_color="#C5C5D5",
            button_hover_color="#B5B5C9",
            dropdown_fg_color="#F7F7FA",
            dropdown_hover_color="#E8E8F2",
            text_color=theme.TEXT_LIGHT,
            dropdown_text_color=theme.TEXT_LIGHT,
        ),
    )

    section("تنظیم فواصل")

    fields["line"] = labeled("فاصله بین سطرها", entry())
    fields["before"] = labeled("فاصله قبل از پاراگراف", entry())
    fields["after"] = labeled("فاصله بعد از پاراگراف", entry())

    # رویدادها
    def load_style(display_name):
        try:
            data = style_settings.read_style(app.engine, refs[display_name])
        except _ERRORS as error:
            messagebox.showerror("خطا", str(error), parent=window)
            return

        for key, widget in fields.items():
            _put(widget, data[key])

    def apply():
        ref = refs.get(style_box.get())

        if ref is None:
            messagebox.showerror(
                "خطا",
                "یک نوع قالب انتخاب کنید.",
                parent=window,
            )
            return

        values = {key: widget.get().strip() for key, widget in fields.items()}

        try:
            style_settings.apply_style_settings(app.engine, ref, values)
        except _ERRORS as error:
            messagebox.showerror("خطا", str(error), parent=window)
            return

        close_window()

    apply_button.configure(command=apply)
