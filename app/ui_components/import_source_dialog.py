"""پنجره ورود خودکار منابع."""

import customtkinter as ctk
import win32gui
from tkinter import filedialog

from .. import theme


class ImportSourceDialog:
    """نمایش پنجره انتخاب فایل منابع."""

    def __init__(self, parent, on_import=None):
        self.parent = parent
        self.on_import = on_import
        self.file_path = None

        self.window = ctk.CTkToplevel(parent)
        self.window.title("وارد کردن منابع")
        self.window.geometry("420x480")
        self.window.resizable(False, False)
        self.window.configure(fg_color=theme.GRAY_LIGHT)

        self.window.transient(parent)

        self._center_window()

        self.window.protocol(
            "WM_DELETE_WINDOW",
            self.close,
        )

        self.window.grab_set()

        self._build_ui()

    def _center_window(self):
        """قرار دادن پنجره در مرکز Microsoft Word."""

        self.window.update_idletasks()

        width = self.window.winfo_width()
        height = self.window.winfo_height()

        try:
            word_hwnd = getattr(self.parent, "word_hwnd", None)

            if not word_hwnd or not win32gui.IsWindow(word_hwnd):
                raise RuntimeError("پنجره Word در دسترس نیست.")

            left, top, right, bottom = win32gui.GetWindowRect(word_hwnd)

            word_width = right - left
            word_height = bottom - top

            x = left + (word_width - width) // 2
            y = top + (word_height - height) // 2

        except Exception:
            # در صورت در دسترس نبودن Word، مرکز پنجره والد
            self.parent.update_idletasks()

            x = (
                self.parent.winfo_rootx()
                + (self.parent.winfo_width() - width) // 2
            )

            y = (
                self.parent.winfo_rooty()
                + (self.parent.winfo_height() - height) // 2
            )

        self.window.geometry(
            f"{width}x{height}+{x}+{y}"
        )

    def _build_ui(self):
        """ساخت رابط کاربری پنجره."""

        main = ctk.CTkFrame(
            self.window,
            fg_color=theme.WHITE,
            corner_radius=16,
            border_width=1,
            border_color=theme.BORDER,
        )

        main.pack(
            fill="both",
            expand=True,
            padx=14,
            pady=14,
        )

        title = ctk.CTkLabel(
            main,
            text="وارد کردن منابع",
            font=("Vazirmatn", 18, "bold"),
            text_color=theme.TEXT_LIGHT,
        )

        title.pack(pady=(22, 8))

        description = ctk.CTkLabel(
            main,
            text="فایل منابع کتابخانه Word خود را انتخاب کنید.",
            font=("Vazirmatn", 10),
            text_color=theme.MUTED_LIGHT,
        )

        description.pack(pady=(0, 18))

        drop_area = ctk.CTkFrame(
            main,
            height=165,
            corner_radius=12,
            border_width=2,
            border_color=theme.PRIMARY,
            fg_color=theme.PRIMARY_LIGHT,
            cursor="hand2",
        )

        drop_area.pack(
            fill="x",
            padx=18,
            pady=5,
        )

        drop_area.pack_propagate(False)

        icon = ctk.CTkLabel(
            drop_area,
            text="↓",
            font=("Vazirmatn", 44, "bold"),
            text_color=theme.PRIMARY,
            cursor="hand2",
        )

        icon.pack(pady=(20, 2))

        text = ctk.CTkLabel(
            drop_area,
            text="برای انتخاب فایل کلیک کنید\nفایل XML منابع را انتخاب نمایید",
            font=("Vazirmatn", 12),
            text_color=theme.PRIMARY,
            justify="center",
            cursor="hand2",
        )

        text.pack(pady=5)

        # کلیک روی هر قسمت از محدوده، فایل را انتخاب می‌کند.
        drop_area.bind(
            "<Button-1>",
            self._choose_file,
        )

        icon.bind(
            "<Button-1>",
            self._choose_file,
        )

        text.bind(
            "<Button-1>",
            self._choose_file,
        )

        self.file_label = ctk.CTkLabel(
            main,
            text="هیچ فایلی انتخاب نشده است",
            font=("Vazirmatn", 10),
            text_color=theme.MUTED_LIGHT,
            wraplength=320,
            justify="center",
        )

        self.file_label.pack(
            fill="x",
            padx=20,
            pady=(18, 8),
        )

        buttons = ctk.CTkFrame(
            main,
            fg_color="transparent",
        )

        buttons.pack(
            side="bottom",
            fill="x",
            padx=18,
            pady=(15, 18),
        )

        buttons.grid_columnconfigure(
            (0, 1),
            weight=1,
        )

        ctk.CTkButton(
            buttons,
            text="لغو",
            height=38,
            corner_radius=8,
            font=("Vazirmatn", 11),
            fg_color=theme.GRAY_LIGHT,
            hover_color=theme.BORDER,
            text_color=theme.TEXT_LIGHT,
            command=self.close,
        ).grid(
            row=0,
            column=0,
            padx=5,
            sticky="ew",
        )

        ctk.CTkButton(
            buttons,
            text="وارد کردن منابع",
            height=38,
            corner_radius=8,
            font=("Vazirmatn", 11, "bold"),
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            text_color=theme.WHITE,
            command=self._import,
        ).grid(
            row=0,
            column=1,
            padx=5,
            sticky="ew",
        )

    def _choose_file(self, _event=None):
        """انتخاب فایل منابع از کامپیوتر."""

        path = filedialog.askopenfilename(
            parent=self.window,
            title="انتخاب فایل منابع",
            filetypes=[
                (
                    "Word Bibliography Sources",
                    "*.xml",
                ),
                (
                    "همه فایل‌ها",
                    "*.*",
                ),
            ],
        )

        if not path:
            return

        self.file_path = path

        self.file_label.configure(
            text=path,
            text_color=theme.TEXT_LIGHT,
        )

    def _import(self):
        """تأیید و وارد کردن فایل."""

        if not self.file_path:
            return

        if self.on_import:
            self.on_import(self.file_path)

        self.close()

    def close(self):
        """بستن کامل پنجره."""

        try:
            self.window.grab_release()
        except Exception:
            pass

        try:
            self.window.destroy()
        except Exception:
            pass