"""رابط کاربری پنجره تنظیمات ویراستاری."""

import customtkinter as ctk
import win32gui

from .. import theme


def _add_settings_switch(app, parent, text, key, default=False):
    """ساخت یک گزینه روشن/خاموش در تنظیمات ویراستاری."""

    row = ctk.CTkFrame(
        parent,
        fg_color="transparent",
        height=42,
    )
    row.pack(fill="x", padx=8, pady=2)
    row.pack_propagate(False)

    label = ctk.CTkLabel(
        row,
        text=text,
        font=ctk.CTkFont(family="Vazirmatn", size=11),
        text_color=theme.TEXT_LIGHT,
        anchor="e",
    )
    label.pack(side="right", fill="both", expand=True, padx=8)

    switch = ctk.CTkSwitch(
        row,
        text="",
        width=42,
        button_color="#B8B8C8",
        button_hover_color="#A3A3B5",
        fg_color="#858697",
        progress_color=theme.PRIMARY,
        onvalue=True,
        offvalue=False,
    )
    switch.pack(side="left", padx=8)

    # مقدار ذخیره‌شده را بخوان.
    # اگر قبلاً مقداری ذخیره نشده بود، از مقدار پیش‌فرض استفاده کن.
    saved_value = app.editing_settings.get(key, default)

    if saved_value:
        switch.select()
    else:
        switch.deselect()

    # ذخیره مقدار جدید بلافاصله بعد از تغییر Switch
    def save_switch_value():
        app.editing_settings[key] = bool(switch.get())

    switch.configure(command=save_switch_value)

    # نگهداری کنترل برای استفاده از بخش‌های دیگر برنامه
    app.editing_settings_controls[key] = switch

    return switch


def show_editing_settings_modal(app):
    """نمایش پنجره تنظیمات ویراستاری."""

    # جلوگیری از باز شدن چند پنجره هم‌زمان
    if (
        hasattr(app, "editing_settings_window")
        and app.editing_settings_window
        and app.editing_settings_window.winfo_exists()
    ):
        app.editing_settings_window.lift()
        return

    modal = ctk.CTkToplevel(app)
    app.editing_settings_window = modal

    modal.title("تنظیمات ویراستاری")
    modal.geometry("460x590")
    modal.resizable(False, False)
    modal.configure(fg_color=theme.GRAY_LIGHT)

    modal.transient(app)
    modal.grab_set()

    # قرار گرفتن دقیق پنجره در مرکز Microsoft Word
    app.update_idletasks()
    modal.update_idletasks()

    try:
        word_hwnd = app.word_hwnd

        if not word_hwnd or not win32gui.IsWindow(word_hwnd):
            raise RuntimeError("پنجره Word در دسترس نیست.")

        left, top, right, bottom = win32gui.GetWindowRect(word_hwnd)

        word_width = right - left
        word_height = bottom - top

        x = left + (word_width - 460) // 2
        y = top + (word_height - 590) // 2

    except Exception:
        # در صورت در دسترس نبودن Word، مرکز پنل را در نظر بگیر.
        x = app.winfo_rootx() + (app.winfo_width() - 460) // 2
        y = app.winfo_rooty() + (app.winfo_height() - 590) // 2

    modal.geometry(f"460x590+{x}+{y}")

    # نگهداری کنترل‌های تنظیمات
    app.editing_settings_controls = {}

    # نگهداری مقدار تنظیمات در طول اجرای برنامه
    if not hasattr(app, "editing_settings"):
        app.editing_settings = {}

    # قاب اصلی
    main = ctk.CTkFrame(
        modal,
        fg_color=theme.WHITE,
        corner_radius=16,
        border_width=1,
        border_color=theme.BORDER,
    )
    main.pack(
        fill="both",
        expand=True,
        padx=10,
        pady=10,
    )

    # سربرگ
    header = ctk.CTkFrame(
        main,
        fg_color="transparent",
    )
    header.pack(fill="x", padx=16, pady=(12, 8))

    ctk.CTkButton(
        header,
        text="×",
        width=32,
        height=32,
        corner_radius=9,
        font=ctk.CTkFont(size=22),
        fg_color="transparent",
        hover_color=theme.PRIMARY_LIGHT,
        text_color=theme.MUTED_LIGHT,
        command=modal.destroy,
    ).pack(side="left")

    ctk.CTkLabel(
        header,
        text="تنظیمات ویراستاری",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=17,
            weight="bold",
        ),
        text_color=theme.TEXT_LIGHT,
    ).pack(side="right")

    # خط جداکننده
    ctk.CTkFrame(
        main,
        height=2,
        fg_color=theme.PRIMARY,
    ).pack(fill="x", padx=16, pady=(0, 12))

    # بخش ویراستار
    ctk.CTkLabel(
        main,
        text="ویراستار",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=12,
            weight="bold",
        ),
        text_color=theme.PRIMARY_HOVER,
    ).pack(anchor="e", padx=20, pady=(4, 8))

    _add_settings_switch(
        app,
        main,
        "اصلاح نیم‌فاصله در پانویس‌ها",
        "footnotes",
    )

    _add_settings_switch(
        app,
        main,
        "اصلاح نیم‌فاصله در سرصفحه و پاصفحه",
        "headers_footers",
    )

    _add_settings_switch(
        app,
        main,
        "اصلاح نیم‌فاصله در فیلدهای خاص",
        "special_fields",
    )

    _add_settings_switch(
        app,
        main,
        "ویرایش‌های نشانه‌گذاری‌شده به کاربر نمایش داده شود",
        "show_revisions",
        default=True,
    )

    # بخش تبدیل اعداد
    ctk.CTkFrame(
        main,
        height=2,
        fg_color=theme.BORDER,
    ).pack(fill="x", padx=16, pady=(14, 10))

    ctk.CTkLabel(
        main,
        text="تبدیل اعداد",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=12,
            weight="bold",
        ),
        text_color=theme.PRIMARY_HOVER,
    ).pack(anchor="e", padx=20, pady=(2, 8))

    _add_settings_switch(
        app,
        main,
        "جایگزین کردن کاراکتر عدد",
        "replace_number_character",
    )

    # بخش شعر
    ctk.CTkFrame(
        main,
        height=2,
        fg_color=theme.BORDER,
    ).pack(fill="x", padx=16, pady=(14, 10))

    ctk.CTkLabel(
        main,
        text="شعر",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=12,
            weight="bold",
        ),
        text_color=theme.PRIMARY_HOVER,
    ).pack(anchor="e", padx=20, pady=(2, 8))

    poetry_frame = ctk.CTkFrame(
        main,
        fg_color="transparent",
    )
    poetry_frame.pack(fill="x", padx=20, pady=8)

    ctk.CTkLabel(
        poetry_frame,
        text="شیوه نوشتن شعر",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=11,
        ),
        text_color=theme.MUTED_LIGHT,
    ).pack(anchor="e", pady=(0, 8))

    poetry_menu = ctk.CTkOptionMenu(
        poetry_frame,
        values=[
            "به صورت ستونی",
            "به صورت دو ستونی",
        ],
        height=38,
        corner_radius=8,
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=11,
        ),
        fg_color=theme.GRAY_LIGHT,
        button_color=theme.PRIMARY,
        button_hover_color=theme.PRIMARY_HOVER,
        text_color=theme.TEXT_LIGHT,
        dropdown_fg_color=theme.WHITE,
        dropdown_hover_color=theme.PRIMARY_LIGHT,
        dropdown_text_color=theme.TEXT_LIGHT,
        dynamic_resizing=False,
    )

    # مقدار ذخیره‌شده شیوه شعر
    saved_poetry_style = app.editing_settings.get(
        "poetry_style",
        "به صورت ستونی",
    )

    poetry_menu.set(saved_poetry_style)
    poetry_menu.pack(fill="x")

    # ذخیره مقدار جدید بلافاصله بعد از تغییر
    def save_poetry_style(value):
        app.editing_settings["poetry_style"] = value

    poetry_menu.configure(
        command=save_poetry_style,
    )

    app.editing_settings_controls["poetry_style"] = poetry_menu
