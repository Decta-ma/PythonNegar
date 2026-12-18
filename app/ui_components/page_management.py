
import customtkinter as ctk
from tkinter import messagebox

import win32gui

from .. import theme
from .dedication_page import (
    apply_dedication_page,
    has_dedication_page,
)
from ..error_logger import log_exception


# ---------------------------------------------------------
# اطلاعات صفحات
# ---------------------------------------------------------

REQUIRED_PAGES = [
    "شناسنامه فارسی",
    "به نام خدا",
    "صورت جلسه دفاع",
    "تعهد رعایت حقوق معنوی دانشگاه",
    "منشور اخلاقی پژوهش",
    "چکیده فارسی",
    "فهرست مطالب",
    "منابع و مآخذ",
    "چکیده انگلیسی",
    "شناسنامه انگلیسی",
]

OPTIONAL_PAGES = [
    "تقدیم",
    "قدردانی",
    "پیشگفتار",
    "فهرست شکل‌ها/نمودارها",
    "فهرست جدول‌ها",
    "فهرست نمادها/معادله‌ها",
    "ضمائم",
    "پی‌نوشت‌ها",
]

# صفحات اختیاری که هنوز به Word متصل نشده‌اند
DEFAULT_OPTIONAL_PAGES = set()

INITIAL_CHAPTER_COUNT = 5
MIN_CHAPTERS = 1
MAX_CHAPTERS = 9

CHAPTER_NAMES = [
    "اول",
    "دوم",
    "سوم",
    "چهارم",
    "پنجم",
    "ششم",
    "هفتم",
    "هشتم",
    "نهم",
]


# ---------------------------------------------------------
# تنظیمات ظاهری
# ---------------------------------------------------------

BG_COLOR = theme.GRAY_LIGHT
CARD_COLOR = theme.WHITE
PRIMARY_COLOR = theme.PRIMARY
PRIMARY_HOVER = theme.PRIMARY_HOVER
TEXT_COLOR = theme.TEXT_LIGHT
MUTED_COLOR = theme.MUTED_LIGHT
BORDER_COLOR = theme.BORDER
SUCCESS_COLOR = theme.SUCCESS
FONT = theme.FONT_FAMILY


def font(size=12, weight="normal"):
    return (FONT, size, weight)


# ---------------------------------------------------------
# پنجره مدیریت صفحات
# ---------------------------------------------------------

def show_page_management(parent):

    window = ctk.CTkToplevel(parent)
    window.title("مدیریت صفحات پایان‌نامه")
    window.geometry("560x760")
    window.minsize(500, 620)
    window.configure(fg_color=BG_COLOR)
    window.transient(parent)
    window.resizable(True, True)

    # -----------------------------------------------------
    # ثبت خطاهای callback
    # -----------------------------------------------------

    def handle_callback_exception(exc, value, traceback):

        error = value.with_traceback(traceback)

        log_exception(
            "خطای پیش‌بینی‌نشده در رابط کاربری مدیریت صفحات",
            error,
        )

        messagebox.showerror(
            "خطای برنامه",
            f"یک خطای پیش‌بینی‌نشده رخ داد:\n{value}",
            parent=window,
        )

    window.report_callback_exception = handle_callback_exception

    # -----------------------------------------------------
    # بررسی وضعیت واقعی صفحه تقدیم
    # -----------------------------------------------------

    try:
        dedication_exists = has_dedication_page(parent)

    except Exception as error:

        log_exception(
            "خطا هنگام بازکردن پنجره مدیریت صفحات",
            error,
        )

        messagebox.showerror(
            "خطا",
            f"امکان بررسی صفحات سند وجود ندارد:\n{error}",
            parent=window,
        )

        window.destroy()
        return

    window.grab_set()

    # -----------------------------------------------------
    # وسط‌چین کردن پنجره
    # -----------------------------------------------------

    def center_window():

        try:
            hwnd = getattr(parent, "word_hwnd", None)

            if hwnd and win32gui.IsWindow(hwnd):

                left, top, right, bottom = win32gui.GetWindowRect(hwnd)

                x = left + ((right - left) - 560) // 2
                y = top + ((bottom - top) - 760) // 2

                window.geometry(f"560x760+{x}+{y}")
                return

        except Exception as error:
            log_exception(
                "خطا در وسط‌چین کردن پنجره روی Word",
                error,
            )

        try:
            window.update_idletasks()

            x = parent.winfo_rootx() + (
                parent.winfo_width() - 560
            ) // 2

            y = parent.winfo_rooty() + (
                parent.winfo_height() - 760
            ) // 2

            window.geometry(f"560x760+{x}+{y}")

        except Exception as error:
            log_exception(
                "خطا در وسط‌چین کردن پنجره روی برنامه",
                error,
            )

    window.after(100, center_window)

    # -----------------------------------------------------
    # وضعیت برنامه
    # -----------------------------------------------------

    optional_vars = {}

    initial_optional_state = {
        page: page in DEFAULT_OPTIONAL_PAGES
        for page in OPTIONAL_PAGES
    }

    # وضعیت تقدیم از سند Word خوانده می‌شود
    initial_optional_state["تقدیم"] = dedication_exists

    initial_chapter_count = INITIAL_CHAPTER_COUNT
    chapter_count = INITIAL_CHAPTER_COUNT

    chapter_rows = []

    # -----------------------------------------------------
    # ابزارهای ساخت رابط کاربری
    # -----------------------------------------------------

    def create_card(parent_frame, padding=16):

        card = ctk.CTkFrame(
            parent_frame,
            fg_color=CARD_COLOR,
            corner_radius=14,
            border_width=1,
            border_color=BORDER_COLOR,
        )

        card.pack(
            fill="x",
            padx=2,
            pady=7,
        )

        content = ctk.CTkFrame(
            card,
            fg_color="transparent",
        )

        content.pack(
            fill="x",
            padx=padding,
            pady=padding,
        )

        return card, content

    def create_section_title(
        parent_frame,
        title,
        description=None,
    ):

        title_frame = ctk.CTkFrame(
            parent_frame,
            fg_color="transparent",
        )

        title_frame.pack(
            fill="x",
            pady=(0, 12),
        )

        ctk.CTkLabel(
            title_frame,
            text=title,
            font=font(15, "bold"),
            text_color=TEXT_COLOR,
            anchor="e",
        ).pack(fill="x")

        if description:

            ctk.CTkLabel(
                title_frame,
                text=description,
                font=font(10),
                text_color=MUTED_COLOR,
                anchor="e",
                justify="right",
                wraplength=460,
            ).pack(
                fill="x",
                pady=(4, 0),
            )

    # -----------------------------------------------------
    # هدر
    # -----------------------------------------------------

    header = ctk.CTkFrame(
        window,
        fg_color="transparent",
    )

    header.pack(
        fill="x",
        padx=24,
        pady=(22, 12),
    )

    ctk.CTkLabel(
        header,
        text="مدیریت صفحات پایان‌نامه",
        font=font(21, "bold"),
        text_color=TEXT_COLOR,
        anchor="e",
    ).pack(fill="x")

    ctk.CTkLabel(
        header,
        text="صفحات موردنیاز و فصل‌های سند خود را مدیریت کنید",
        font=font(11),
        text_color=MUTED_COLOR,
        anchor="e",
    ).pack(
        fill="x",
        pady=(5, 0),
    )

    # -----------------------------------------------------
    # ناحیه اسکرول
    # -----------------------------------------------------

    content_frame = ctk.CTkScrollableFrame(
        window,
        fg_color="transparent",
        corner_radius=0,
        scrollbar_button_color="#C9C9D3",
        scrollbar_button_hover_color=PRIMARY_COLOR,
    )

    content_frame.pack(
        fill="both",
        expand=True,
        padx=18,
        pady=(0, 8),
    )

    # -----------------------------------------------------
    # صفحات الزامی
    # -----------------------------------------------------

    required_card, required_content = create_card(content_frame)

    create_section_title(
        required_content,
        "صفحات الزامی",
        "این صفحات برای ساختار پایان‌نامه ضروری هستند.",
    )

    required_list = ctk.CTkFrame(
        required_content,
        fg_color="transparent",
    )

    required_list.pack(fill="x")

    for page in REQUIRED_PAGES:

        row = ctk.CTkFrame(
            required_list,
            fg_color="#F8F8FC",
            corner_radius=9,
        )

        row.pack(
            fill="x",
            pady=3,
        )

        row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            row,
            text=page,
            font=font(11),
            text_color=TEXT_COLOR,
            anchor="e",
            justify="right",
            wraplength=390,
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(8, 10),
            pady=9,
        )

        ctk.CTkLabel(
            row,
            text="الزامی",
            font=font(9, "bold"),
            text_color=SUCCESS_COLOR,
            fg_color="#E9F7F0",
            corner_radius=6,
            padx=8,
            pady=4,
        ).grid(
            row=0,
            column=1,
            padx=(8, 0),
            pady=5,
        )

    # -----------------------------------------------------
    # صفحات اختیاری
    # -----------------------------------------------------

    optional_card, optional_content = create_card(content_frame)

    create_section_title(
        optional_content,
        "صفحات اختیاری",
        "با فعال یا غیرفعال کردن هر مورد، حضور آن را در سند مشخص کنید.",
    )

    optional_list = ctk.CTkFrame(
        optional_content,
        fg_color="transparent",
    )

    optional_list.pack(fill="x")

    def get_optional_changes():

        changes = []

        for page in OPTIONAL_PAGES:

            current = bool(optional_vars[page].get())
            previous = initial_optional_state[page]

            if current != previous:
                changes.append(page)

        return changes

    def update_status():

        if not optional_vars:
            return

        optional_changes = get_optional_changes()

        chapter_changed = (
            chapter_count != initial_chapter_count
        )

        if not optional_changes and not chapter_changed:

            status_label.configure(
                text="تغییری اعمال نشده است.",
                text_color=MUTED_COLOR,
            )

            return

        changes_count = len(optional_changes)

        if chapter_changed:
            changes_count += 1

        status_label.configure(
            text=f"{changes_count} تغییر برای اعمال آماده است.",
            text_color=PRIMARY_COLOR,
        )

    def refresh_optional_state():
        update_status()

    for page in OPTIONAL_PAGES:

        row = ctk.CTkFrame(
            optional_list,
            fg_color="#F8F8FC",
            corner_radius=9,
        )

        row.pack(
            fill="x",
            pady=3,
        )

        row.grid_columnconfigure(1, weight=1)

        variable = ctk.BooleanVar(
            value=initial_optional_state[page]
        )

        optional_vars[page] = variable

        switch = ctk.CTkSwitch(
            row,
            text="",
            variable=variable,
            width=42,
            height=22,
            switch_width=36,
            switch_height=19,
            progress_color=PRIMARY_COLOR,
            button_color="#FFFFFF",
            button_hover_color="#EEEEF5",
            fg_color="#D5D5DE",
            command=refresh_optional_state,
        )

        switch.grid(
            row=0,
            column=0,
            sticky="w",
            padx=(12, 4),
            pady=9,
        )

        label = ctk.CTkLabel(
            row,
            text=page,
            font=font(11),
            text_color=TEXT_COLOR,
            anchor="e",
            justify="right",
            wraplength=390,
        )

        label.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(8, 12),
            pady=8,
        )

        def toggle_from_label(event, var=variable):

            var.set(not var.get())
            refresh_optional_state()

        label.bind(
            "<Button-1>",
            toggle_from_label,
        )

    # -----------------------------------------------------
    # مدیریت فصل‌ها
    # -----------------------------------------------------

    chapter_card, chapter_content = create_card(content_frame)

    create_section_title(
        chapter_content,
        "مدیریت فصل‌ها",
        "تعداد فصل‌های پایان‌نامه را مشخص کنید. حداقل ۱ و حداکثر ۹ فصل.",
    )

    chapter_header = ctk.CTkFrame(
        chapter_content,
        fg_color="#F0F0FF",
        corner_radius=10,
    )

    chapter_header.pack(
        fill="x",
        pady=(0, 12),
    )

    for column in range(3):
        chapter_header.grid_columnconfigure(
            column,
            weight=1,
        )

    chapter_count_label = ctk.CTkLabel(
        chapter_header,
        text=f"{chapter_count} فصل",
        font=font(13, "bold"),
        text_color=PRIMARY_COLOR,
    )

    chapter_count_label.grid(
        row=0,
        column=1,
        pady=10,
    )

    def create_chapter_button(parent_frame, text, command):

        return ctk.CTkButton(
            parent_frame,
            text=text,
            width=38,
            height=34,
            corner_radius=9,
            font=font(19, "bold"),
            fg_color=PRIMARY_COLOR,
            hover_color=PRIMARY_HOVER,
            command=command,
        )

    chapter_list = ctk.CTkFrame(
        chapter_content,
        fg_color="transparent",
    )

    chapter_list.pack(fill="x")

    def refresh_chapters():

        for widget in chapter_list.winfo_children():
            widget.destroy()

        chapter_rows.clear()

        for index in range(chapter_count):

            chapter_name = CHAPTER_NAMES[index]

            if index < initial_chapter_count:
                state_text = "ساخته شده"
                state_color = SUCCESS_COLOR
                state_bg = "#E9F7F0"
            else:
                state_text = "جدید"
                state_color = PRIMARY_COLOR
                state_bg = "#F0F0FF"

            row = ctk.CTkFrame(
                chapter_list,
                fg_color="#F8F8FC",
                corner_radius=9,
            )

            row.pack(
                fill="x",
                pady=3,
            )

            row.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row,
                text=f"فصل {chapter_name}",
                font=font(11, "bold"),
                text_color=TEXT_COLOR,
                anchor="e",
            ).grid(
                row=0,
                column=0,
                sticky="ew",
                padx=12,
                pady=11,
            )

            ctk.CTkLabel(
                row,
                text=state_text,
                font=font(9),
                text_color=state_color,
                fg_color=state_bg,
                corner_radius=6,
                padx=8,
                pady=4,
            ).grid(
                row=0,
                column=1,
                padx=10,
                pady=6,
            )

            chapter_rows.append(row)

        chapter_count_label.configure(
            text=f"{chapter_count} فصل"
        )

        add_button.configure(
            state=(
                "disabled"
                if chapter_count >= MAX_CHAPTERS
                else "normal"
            )
        )

        remove_button.configure(
            state=(
                "disabled"
                if chapter_count <= MIN_CHAPTERS
                else "normal"
            )
        )

        update_status()

    def add_chapter():

        nonlocal chapter_count

        if chapter_count >= MAX_CHAPTERS:
            return

        chapter_count += 1
        refresh_chapters()

    def remove_chapter():

        nonlocal chapter_count

        if chapter_count <= MIN_CHAPTERS:
            return

        chapter_count -= 1
        refresh_chapters()

    add_button = create_chapter_button(
        chapter_header,
        "+",
        add_chapter,
    )

    add_button.grid(
        row=0,
        column=2,
        padx=8,
        pady=7,
        sticky="e",
    )

    remove_button = create_chapter_button(
        chapter_header,
        "−",
        remove_chapter,
    )

    remove_button.grid(
        row=0,
        column=0,
        padx=8,
        pady=7,
        sticky="w",
    )

    # -----------------------------------------------------
    # وضعیت تغییرات
    # -----------------------------------------------------

    status_label = ctk.CTkLabel(
        window,
        text="تغییری اعمال نشده است.",
        font=font(10),
        text_color=MUTED_COLOR,
        anchor="e",
    )

    status_label.pack(
        fill="x",
        padx=25,
        pady=(4, 8),
    )

    # -----------------------------------------------------
    # اعمال تغییرات
    # -----------------------------------------------------

    def apply_changes():

        optional_changes = get_optional_changes()

        chapter_changed = (
            chapter_count != initial_chapter_count
        )

        if not optional_changes and not chapter_changed:

            messagebox.showinfo(
                "مدیریت صفحات",
                "هیچ تغییری برای اعمال وجود ندارد.",
                parent=window,
            )

            return

        # ---------------------------------------------
        # اعمال صفحه تقدیم
        # ---------------------------------------------

        if "تقدیم" in optional_changes:

            enabled = bool(optional_vars["تقدیم"].get())

            try:

                result = apply_dedication_page(
                    parent,
                    enabled,
                )

                # فقط بعد از موفقیت وضعیت مبنا تغییر کند
                initial_optional_state["تقدیم"] = enabled

                if result:

                    message = (
                        "صفحه تقدیم با موفقیت اضافه شد."
                        if enabled
                        else "صفحه تقدیم با موفقیت حذف شد."
                    )

                else:

                    message = (
                        "صفحه تقدیم از قبل در سند وجود داشت."
                        if enabled
                        else "صفحه تقدیمی برای حذف پیدا نشد."
                    )

                messagebox.showinfo(
                    "مدیریت صفحات",
                    message,
                    parent=window,
                )

            except Exception as error:

                # خطای عملیات در فایل dedication_page ثبت شده است.
                optional_vars["تقدیم"].set(
                    initial_optional_state["تقدیم"]
                )

                update_status()

                messagebox.showerror(
                    "خطا",
                    str(error),
                    parent=window,
                )

                return

        # ---------------------------------------------
        # تغییرات پیاده‌سازی‌نشده
        # ---------------------------------------------

        remaining_changes = [
            page
            for page in optional_changes
            if page != "تقدیم"
        ]

        if remaining_changes or chapter_changed:

            details = []

            if remaining_changes:

                details.append(
                    "صفحات زیر هنوز پیاده‌سازی نشده‌اند:\n"
                    + "\n".join(
                        f"• {page}"
                        for page in remaining_changes
                    )
                )

            if chapter_changed:

                details.append(
                    "تغییر تعداد فصل‌ها هنوز پیاده‌سازی نشده است."
                )

            messagebox.showinfo(
                "تغییرات باقی‌مانده",
                "\n\n".join(details),
                parent=window,
            )

        update_status()

    # -----------------------------------------------------
    # دکمه‌های پایین پنجره
    # -----------------------------------------------------

    footer = ctk.CTkFrame(
        window,
        fg_color="transparent",
    )

    footer.pack(
        fill="x",
        padx=20,
        pady=(0, 18),
    )

    footer.grid_columnconfigure(0, weight=1)
    footer.grid_columnconfigure(1, weight=1)

    close_button = ctk.CTkButton(
        footer,
        text="بستن",
        height=42,
        corner_radius=10,
        font=font(11, "bold"),
        fg_color="#EDEDF2",
        hover_color="#DFDFE8",
        text_color=TEXT_COLOR,
        command=window.destroy,
    )

    close_button.grid(
        row=0,
        column=0,
        sticky="ew",
        padx=(0, 5),
    )

    apply_button = ctk.CTkButton(
        footer,
        text="اعمال تغییرات",
        height=42,
        corner_radius=10,
        font=font(11, "bold"),
        fg_color=PRIMARY_COLOR,
        hover_color=PRIMARY_HOVER,
        command=apply_changes,
    )

    apply_button.grid(
        row=0,
        column=1,
        sticky="ew",
        padx=(5, 0),
    )

    # -----------------------------------------------------
    # راه‌اندازی اولیه
    # -----------------------------------------------------

    refresh_chapters()
    update_status()

    window.bind(
        "<Escape>",
        lambda event: window.destroy(),
    )

    return window
