
import customtkinter as ctk
from tkinter import messagebox

import win32gui

from .. import theme
from ..dedication_service import (
    get_categories,
    get_dedications,
)


def show_dedication_dialog(parent):
    # بررسی اتصال به Word و ذخیره محل نشانگر
        # بررسی اتصال به Word و یافتن محل تقدیم‌نامه
    try:
        doc = parent.engine.ensure_ready()
        document_path = doc.FullName

        content_controls = doc.SelectContentControlsByTag(
            "_field_Dedication_Fa"
        )

        content_control = (
            content_controls.Item(1)
            if content_controls.Count > 0
            else None
        )

        if content_control is not None:
            saved_range = content_control.Range.Duplicate
        else:
            saved_range = parent.engine.word.Selection.Range.Duplicate

    except Exception as error:
        messagebox.showerror(
            "خطای اتصال به Word",
            str(error),
            parent=parent,
        )
        return

    window = ctk.CTkToplevel(parent)
    window.title("درج متن تقدیم")
    window.geometry("520x620")
    window.resizable(False, False)
    window.configure(fg_color=theme.GRAY_LIGHT)
    window.transient(parent)
    window.grab_set()

    # قرارگیری در مرکز پنجره Word
    parent.update_idletasks()
    window.update_idletasks()

    window_width = 520
    window_height = 620

    try:
        word_hwnd = parent.word_hwnd

        if not word_hwnd or not win32gui.IsWindow(word_hwnd):
            raise RuntimeError("پنجره Word در دسترس نیست.")

        left, top, right, bottom = win32gui.GetWindowRect(word_hwnd)

        x = left + ((right - left) - window_width) // 2
        y = top + ((bottom - top) - window_height) // 2

    except Exception:
        x = parent.winfo_rootx() + (
            parent.winfo_width() - window_width
        ) // 2

        y = parent.winfo_rooty() + (
            parent.winfo_height() - window_height
        ) // 2

    window.geometry(
        f"{window_width}x{window_height}+{x}+{y}"
    )

    # عنوان پنجره
    ctk.CTkLabel(
        window,
        text="درج متن تقدیم",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=22,
            weight="bold",
        ),
        text_color=theme.TEXT_LIGHT,
    ).pack(
        anchor="e",
        padx=25,
        pady=(25, 5),
    )

    ctk.CTkLabel(
        window,
        text="دسته‌بندی و متن موردنظر خود را انتخاب کنید.",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=11,
        ),
        text_color=theme.MUTED_LIGHT,
    ).pack(
        anchor="e",
        padx=25,
        pady=(0, 22),
    )

    # عنوان دسته‌بندی
    ctk.CTkLabel(
        window,
        text="دسته‌بندی متن تقدیم",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=12,
            weight="bold",
        ),
        text_color=theme.TEXT_LIGHT,
    ).pack(
        anchor="e",
        padx=25,
        pady=(0, 8),
    )

    # دریافت دسته‌بندی‌ها
    try:
        categories = get_categories()

    except Exception as error:
        window.destroy()

        messagebox.showerror(
            "خطا در دریافت اطلاعات",
            str(error),
            parent=parent,
        )
        return

    if not categories:
        window.destroy()

        messagebox.showwarning(
            "اطلاعات",
            "هیچ متن تقدیمی در فایل CSV پیدا نشد.",
            parent=parent,
        )
        return

    category_menu = ctk.CTkOptionMenu(
        window,
        values=categories,
        height=42,
        corner_radius=9,
        fg_color=theme.WHITE,
        button_color=theme.PRIMARY,
        button_hover_color=theme.PRIMARY_HOVER,
        text_color=theme.TEXT_LIGHT,
        dropdown_fg_color=theme.WHITE,
        dropdown_text_color=theme.TEXT_LIGHT,
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=12,
        ),
        dropdown_font=ctk.CTkFont(
            family="Vazirmatn",
            size=12,
        ),
        anchor="e",
    )

    category_menu.pack(
        fill="x",
        padx=25,
    )

    # عنوان لیست متن‌ها
    ctk.CTkLabel(
        window,
        text="متن‌های تقدیم",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=12,
            weight="bold",
        ),
        text_color=theme.TEXT_LIGHT,
    ).pack(
        anchor="e",
        padx=25,
        pady=(20, 8),
    )

    # محفظه متن‌ها
    dedication_frame = ctk.CTkScrollableFrame(
        window,
        fg_color=theme.WHITE,
        corner_radius=10,
        border_width=1,
        border_color=theme.BORDER,
    )

    dedication_frame.pack(
        fill="both",
        expand=True,
        padx=25,
        pady=(0, 10),
    )

    selected_index = ctk.IntVar(value=-1)
    current_dedications = []

    status_label = ctk.CTkLabel(
        window,
        text="ابتدا یک متن را انتخاب کنید.",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=10,
        ),
        text_color=theme.MUTED_LIGHT,
    )

    status_label.pack(
        anchor="e",
        padx=25,
        pady=(0, 5),
    )

    def load_category(category):
        nonlocal current_dedications

        # حذف ویجت‌های قبلی
        for widget in dedication_frame.winfo_children():
            widget.destroy()

        current_dedications = []
        selected_index.set(-1)

        try:
            current_dedications = get_dedications(category)

        except Exception as error:
            messagebox.showerror(
                "خطا",
                str(error),
                parent=window,
            )
            return

        if not current_dedications:
            ctk.CTkLabel(
                dedication_frame,
                text="متنی برای این دسته‌بندی وجود ندارد.",
                font=ctk.CTkFont(
                    family="Vazirmatn",
                    size=11,
                ),
                text_color=theme.MUTED_LIGHT,
            ).pack(pady=20)

            status_label.configure(
                text="متنی برای انتخاب وجود ندارد.",
                text_color=theme.MUTED_LIGHT,
            )
            return

        for index, dedication in enumerate(current_dedications):

            # محفظه هر متن
            row = ctk.CTkFrame(
                dedication_frame,
                fg_color="transparent",
            )

            row.pack(
                fill="x",
                padx=10,
                pady=8,
            )

            # دکمه انتخاب
            radio = ctk.CTkRadioButton(
                row,
                text="",
                variable=selected_index,
                value=index,
                width=24,
                height=24,
                fg_color=theme.PRIMARY,
                hover_color=theme.PRIMARY_HOVER,
                border_color=theme.BORDER,
                radiobutton_width=18,
                radiobutton_height=18,
                command=lambda: status_label.configure(
                    text="متن انتخاب شد.",
                    text_color=theme.SUCCESS,
                ),
            )

            radio.pack(
                side="right",
                padx=(5, 8),
                pady=3,
            )

            # متن تقدیم
            label = ctk.CTkLabel(
                row,
                text=dedication,
                font=ctk.CTkFont(
                    family="Vazirmatn",
                    size=11,
                ),
                text_color=theme.TEXT_LIGHT,
                wraplength=400,
                justify="right",
                anchor="e",
            )

            label.pack(
                side="right",
                fill="x",
                expand=True,
                padx=(5, 0),
            )

            # کلیک روی متن نیز آن را انتخاب می‌کند
            label.bind(
                "<Button-1>",
                lambda event, i=index: (
                    selected_index.set(i),
                    status_label.configure(
                        text="متن انتخاب شد.",
                        text_color=theme.SUCCESS,
                    ),
                ),
            )

            if index < len(current_dedications) - 1:
                ctk.CTkFrame(
                    dedication_frame,
                    height=1,
                    fg_color=theme.BORDER,
                ).pack(
                    fill="x",
                    padx=10,
                )

        status_label.configure(
            text=f"{len(current_dedications)} متن پیدا شد.",
            text_color=theme.MUTED_LIGHT,
        )

    category_menu.configure(command=load_category)

    def insert_dedication():
        index = selected_index.get()

        if index < 0 or index >= len(current_dedications):
            messagebox.showwarning(
                "انتخاب متن",
                "لطفاً ابتدا یک متن تقدیم انتخاب کنید.",
                parent=window,
            )
            return

        text = current_dedications[index]

        try:
            # بررسی اینکه سند فعال همچنان همان سند قبلی باشد
            active_doc = parent.engine.ensure_ready()

            if active_doc.FullName != document_path:
                raise RuntimeError(
                    "سند فعال Word تغییر کرده است. "
                    "پنجره را ببندید و دوباره باز کنید."
                )

            if content_control is not None:
                # جایگزینی متن داخل Content Control
                was_locked = content_control.LockContents

                try:
                    content_control.LockContents = False
                    content_control.Range.Text = text
                finally:
                    content_control.LockContents = was_locked

                target_range = content_control.Range.Duplicate

            else:
                # درج در محل نشانگر ذخیره‌شده
                saved_range.Text = text
                target_range = saved_range

            target_range.ParagraphFormat.Alignment = 2
            target_range.Collapse(0)
            target_range.Select()

        except Exception as error:
            messagebox.showerror(
                "خطا در درج متن",
                str(error),
                parent=window,
            )

    # دکمه درج
    insert_button = ctk.CTkButton(
        window,
        text="درج متن تقدیم",
        height=44,
        corner_radius=9,
        fg_color=theme.PRIMARY,
        hover_color=theme.PRIMARY_HOVER,
        text_color=theme.WHITE,
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=12,
            weight="bold",
        ),
        command=insert_dedication,
    )

    insert_button.pack(
        fill="x",
        padx=25,
        pady=(5, 22),
    )

    # بارگذاری اولین دسته‌بندی
    category_menu.set(categories[0])
    load_category(categories[0])
