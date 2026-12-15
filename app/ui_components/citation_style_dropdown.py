"""منوی کشویی مستقل برای انتخاب سبک ارجاع‌دهی."""

import tkinter as tk
import customtkinter as ctk
from .. import theme
import ctypes


def hide_from_taskbar(window):
    """جلوگیری از ساخته شدن دکمهٔ تسک‌بار برای پنجرهٔ شناور (فقط Windows)."""

    GWL_EXSTYLE = -20
    WS_EX_TOOLWINDOW = 0x00000080
    WS_EX_APPWINDOW = 0x00040000

    try:
        window.update_idletasks()
        user32 = ctypes.windll.user32

        hwnd = user32.GetParent(window.winfo_id()) or window.winfo_id()
        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        style = (style & ~WS_EX_APPWINDOW) | WS_EX_TOOLWINDOW

        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
    except Exception:
        pass


class CitationStyleDropdown:
    """نمایش سبک‌های ارجاع‌دهی در منوی کشویی با طراحی Liquid Glass روشن."""

    def __init__(self, app, anchor, items, on_select, scale=1.0):
        self.app = app
        self.anchor = anchor
        self.items = list(items)
        self.on_select = on_select
        self.scale = float(scale) if scale else 1.0

        self.is_open = False
        self._alive = False
        self._closing = False
        self._window = None
        self._scrollable_frame = None

        self._click_binding_id = None
        self._app_unmap_binding_id = None

        # اندازه‌های منو
        self.max_height = int(200 * self.scale)
        self.item_height = int(30 * self.scale)
        self.menu_width = int(200 * self.scale)
        self.corner_radius = int(14 * self.scale)

        # رنگ‌های هماهنگ با GlassDropdown
        self.background_color = theme.GRAY_LIGHT
        self.border_color = theme.BORDER
        self.text_color = theme.TEXT_LIGHT
        self.sub_text_color = theme.MUTED_LIGHT
        self.hover_color = theme.PRIMARY_LIGHT
        self.accent_color = theme.PRIMARY

        self.scrollbar_color = theme.SAGE
        self.scrollbar_hover_color = theme.PRIMARY_HOVER

    def open(self):
        """باز کردن منو در کنار کارت و داخل محدوده پنجره اصلی."""

        if self.is_open:
            if self._window and self._window.winfo_exists():
                self._window.lift()
            return

        self.app.update_idletasks()
        self.anchor.update_idletasks()

        # موقعیت کارت
        anchor_x = self.anchor.winfo_rootx()
        anchor_y = self.anchor.winfo_rooty()
        anchor_width = self.anchor.winfo_width()
        anchor_height = self.anchor.winfo_height()

        # محدوده پنجره اصلی
        app_x = self.app.winfo_rootx()
        app_y = self.app.winfo_rooty()
        app_width = self.app.winfo_width()
        app_height = self.app.winfo_height()

        margin = int(12 * self.scale)

        # محاسبه عرض منو
        width = min(
            self.menu_width,
            app_width - 2 * margin,
        )
        width = max(1, width)

        # محاسبه ارتفاع منو
        content_height = len(self.items) * self.item_height + int(16 * self.scale)

        available_height = app_height - 2 * margin

        height = min(
            self.max_height,
            content_height,
            available_height,
        )
        height = max(1, height)

        # قرارگیری منو در محدوده داخلی برنامه
        min_x = app_x + margin
        max_x = app_x + app_width - width - margin

        x = anchor_x + anchor_width - width
        x = max(min_x, min(x, max_x))

        # بررسی فضای پایین و بالای کارت
        below_y = anchor_y + anchor_height + margin
        above_y = anchor_y - height - margin

        min_y = app_y + margin
        max_y = app_y + app_height - height - margin

        if below_y <= max_y:
            y = below_y
        elif above_y >= min_y:
            y = above_y
        else:
            y = max(min_y, min(below_y, max_y))

        # ساخت پنجره
        self._window = ctk.CTkToplevel(self.app)
        self._window.withdraw()
        self._window.overrideredirect(True)
        self._window.transient(self.app)
        self._window.attributes("-topmost", True)

        # حذف گوشه‌های مستطیلی پنجره
        transparent_color = "#010203"

        self._window.configure(fg_color=transparent_color)
        self._window.attributes("-transparentcolor", transparent_color)

        self._window.configure(
            fg_color=self.background_color,
        )

        self._window.geometry(f"{width}x{height}+{x}+{y}")

        self._render(width, height)

        self._window.bind(
            "<Escape>",
            lambda event: self.close(),
        )

        self._alive = True
        self._closing = False
        self.is_open = True

        hide_from_taskbar(self._window)
        self._window.after(300, lambda: hide_from_taskbar(self._window))

        self._window.deiconify()
        self._window.lift()
        self._window.focus_force()

        # ثبت رویداد کلیک خارج از منو
        self._click_binding_id = self.app.bind(
            "<Button-1>",
            self._on_app_click,
            add="+",
        )

        # بستن منو هنگام مخفی شدن پنجره اصلی
        self._app_unmap_binding_id = self.app.bind(
            "<Unmap>",
            self._on_app_unmap,
            add="+",
        )

    def _render(self, width, height):
        """ساخت قاب اصلی و ناحیه اسکرول منو."""

        # قاب اصلی
        outer_frame = ctk.CTkFrame(
            self._window,
            fg_color=self.background_color,
            corner_radius=self.corner_radius,
            border_width=1,
            border_color=self.border_color,
        )

        outer_frame.pack(
            fill="both",
            expand=True,
            padx=1,
            pady=1,
        )

        # ناحیه قابل اسکرول
        self._scrollable_frame = ctk.CTkScrollableFrame(
            outer_frame,
            width=width - int(16 * self.scale),
            height=height - int(16 * self.scale),
            fg_color=self.background_color,
            corner_radius=max(0, self.corner_radius - 2),
            scrollbar_button_color=self.scrollbar_color,
            scrollbar_button_hover_color=self.scrollbar_hover_color,
            scrollbar_fg_color=self.background_color,
        )

        self._scrollable_frame.pack(
            fill="both",
            expand=True,
            padx=int(5 * self.scale),
            pady=int(5 * self.scale),
        )

        self._create_items()
        self._scrollable_frame.update_idletasks()

    def _create_items(self):
        """ساخت دکمه‌های انتخاب سبک ارجاع‌دهی."""

        for item in self.items:

            if isinstance(item, (tuple, list)):
                title = str(item[0])
                item_value = tuple(item)
            else:
                title = str(item)
                item_value = item

            button = ctk.CTkButton(
                self._scrollable_frame,
                text=title,
                font=ctk.CTkFont(
                    family="Vazirmatn",
                    size=max(6, int(9 * self.scale)),
                ),
                text_color=self.text_color,
                fg_color="transparent",
                hover_color=self.hover_color,
                corner_radius=int(8 * self.scale),
                height=self.item_height,
                anchor="e",
                border_spacing=8,
                command=lambda selected=item_value: self._select_item(selected),
            )

            button.pack(
                fill="x",
                padx=int(4 * self.scale),
                pady=int(2 * self.scale),
            )

    def _select_item(self, item):
        """ارسال گزینه انتخاب‌شده و بستن منو."""

        if not self._alive or self._closing:
            return

        try:
            self.on_select(item)
        finally:
            self.close()

    def close(self):
        """بستن پنجره و پاک‌سازی وضعیت منو."""

        if self._closing:
            return

        self._closing = True
        self._alive = False
        self.is_open = False

        self._destroy_window()

    def _destroy_window(self):
        """پاک‌سازی پنجره و رویدادهای ثبت‌شده."""

        self._alive = False
        self._closing = False
        self.is_open = False

        # حذف رویداد کلیک
        if self._click_binding_id:
            try:
                self.app.unbind(
                    "<Button-1>",
                    self._click_binding_id,
                )
            except tk.TclError:
                pass

            self._click_binding_id = None

        # حذف رویداد مخفی شدن پنجره
        if self._app_unmap_binding_id:
            try:
                self.app.unbind(
                    "<Unmap>",
                    self._app_unmap_binding_id,
                )
            except tk.TclError:
                pass

            self._app_unmap_binding_id = None

        if self._window is not None:
            try:
                self._window.destroy()
            except tk.TclError:
                pass

        self._window = None
        self._scrollable_frame = None

    def _on_app_click(self, event):
        """بستن منو هنگام کلیک خارج از منو و کارت."""

        if not self.is_open or self._window is None:
            return

        try:
            menu_x = self._window.winfo_rootx()
            menu_y = self._window.winfo_rooty()
            menu_width = self._window.winfo_width()
            menu_height = self._window.winfo_height()

            click_x = event.x_root
            click_y = event.y_root

            # کلیک داخل منو
            inside_menu = (
                menu_x <= click_x <= menu_x + menu_width
                and menu_y <= click_y <= menu_y + menu_height
            )

            # کلیک روی کارت بازکننده منو
            anchor_x = self.anchor.winfo_rootx()
            anchor_y = self.anchor.winfo_rooty()
            anchor_width = self.anchor.winfo_width()
            anchor_height = self.anchor.winfo_height()

            inside_anchor = (
                anchor_x <= click_x <= anchor_x + anchor_width
                and anchor_y <= click_y <= anchor_y + anchor_height
            )

            if not inside_menu and not inside_anchor:
                self.close()

        except tk.TclError:
            self.close()

    def _on_app_unmap(self, event):
        """بستن منو هنگام مخفی یا Minimize شدن پنجره اصلی."""

        if event.widget is not self.app:
            return

        if self.is_open:
            self._destroy_window()
