"""پنجره ورود خودکار منابع."""

import customtkinter as ctk
from tkinter import filedialog


class ImportSourceDialog:
    """نمایش پنجره انتخاب فایل منابع."""

    def __init__(self, parent, on_import=None):
        self.parent = parent
        self.on_import = on_import
        self.file_path = None

        self.window = ctk.CTkToplevel(parent)
        self.window.title("وارد کردن منابع")
        self.window.geometry("400x500")
        self.window.resizable(False, False)

        self.window.transient(parent)

        self._center_window()

        self.window.protocol(
            "WM_DELETE_WINDOW",
            self.close,
        )

        self.window.grab_set()

        self._build_ui()

    def _center_window(self):
        """قرار دادن پنجره در مرکز صفحه."""

        self.window.update_idletasks()

        width = self.window.winfo_width()
        height = self.window.winfo_height()

        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()

        x = (screen_width - width) // 2
        y = (screen_height - height) // 2

        self.window.geometry(
            f"{width}x{height}+{x}+{y}"
        )

    def _build_ui(self):
        """ساخت رابط کاربری پنجره."""

        main = ctk.CTkFrame(
            self.window,
            fg_color="transparent",
        )
        main.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=18,
        )

        title = ctk.CTkLabel(
            main,
            text="وارد کردن منابع",
            font=ctk.CTkFont(
                size=18,
                weight="bold",
            ),
        )
        title.pack(pady=(5, 20))

        drop_area = ctk.CTkFrame(
            main,
            height=150,
            corner_radius=12,
            border_width=2,
            border_color="#1689FF",
            fg_color="transparent",
            cursor="hand2",
        )
        drop_area.pack(
            fill="x",
            padx=15,
            pady=10,
        )
        drop_area.pack_propagate(False)

        icon = ctk.CTkLabel(
            drop_area,
            text="↓",
            font=ctk.CTkFont(
                size=46,
            ),
            text_color="#1689FF",
            cursor="hand2",
        )
        icon.pack(pady=(15, 0))

        text = ctk.CTkLabel(
            drop_area,
            text="فایل‌های خود را انتخاب نمایید\nیا در اینجا رها کنید",
            font=ctk.CTkFont(
                size=14,
            ),
            text_color="#1689FF",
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
            text_color="gray",
            wraplength=330,
        )
        self.file_label.pack(
            pady=(18, 10),
        )

        buttons = ctk.CTkFrame(
            main,
            fg_color="transparent",
        )
        buttons.pack(
            side="bottom",
            fill="x",
            padx=0,
            pady=(20, 0),
        )

        buttons.grid_columnconfigure(
            (0, 1),
            weight=1,
        )

        ctk.CTkButton(
            buttons,
            text="لغو",
            fg_color="#F59E0B",
            hover_color="#D97706",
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
            fg_color="#1689FF",
            hover_color="#0F6FCC",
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
            text_color="white",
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