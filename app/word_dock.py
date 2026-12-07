"""مدیریت پنل PythonNegar و اتصال پنجرهٔ آن به Microsoft Word."""

import ctypes
from ctypes import wintypes

import win32con
import win32gui
import win32com.client


# --------------------------------------------------
# تنظیمات پنل
# --------------------------------------------------

TOP_OFFSET = 75
BOTTOM_OFFSET = 25

COLLAPSED_WIDTH = 30
EXPANDED_WIDTH = 320

WORD_WINDOW_CLASS = "OpusApp"
WORD_MAXIMIZED = 1

POLL_INTERVAL = 100
DWMWA_EXTENDED_FRAME_BOUNDS = 9


class RECT(ctypes.Structure):
    _fields_ = [
        ("left", wintypes.LONG),
        ("top", wintypes.LONG),
        ("right", wintypes.LONG),
        ("bottom", wintypes.LONG),
    ]


def open_word_maximized(word=None):
    """اجرای Word یا استفاده از نمونهٔ موجود و Maximize کردن آن."""
    if word is None:
        try:
            word = win32com.client.GetActiveObject("Word.Application")
        except Exception:
            word = win32com.client.Dispatch("Word.Application")

    word.Visible = True
    word.WindowState = WORD_MAXIMIZED
    return word


def get_word_hwnd():
    """دریافت HWND پنجرهٔ اصلی Word."""
    return win32gui.FindWindow(WORD_WINDOW_CLASS, None)


def get_word_rect(hwnd):
    """دریافت محدودهٔ قابل مشاهدهٔ پنجرهٔ Word با fallback."""
    rect = RECT()

    try:
        result = ctypes.windll.dwmapi.DwmGetWindowAttribute(
            hwnd,
            DWMWA_EXTENDED_FRAME_BOUNDS,
            ctypes.byref(rect),
            ctypes.sizeof(rect),
        )
    except (AttributeError, OSError):
        result = -1

    if result != 0:
        left, top, right, bottom = win32gui.GetWindowRect(hwnd)
    else:
        left = rect.left
        top = rect.top
        right = rect.right
        bottom = rect.bottom

    return left, top, right - left, bottom - top


def place_panel(panel, hwnd):
    """تنظیم موقعیت و ابعاد پنل نسبت به پنجرهٔ Word."""
    if not win32gui.IsWindow(hwnd):
        return

    x, y, width, height = get_word_rect(hwnd)
    panel_width = EXPANDED_WIDTH if panel.expanded else COLLAPSED_WIDTH
    panel_height = height - TOP_OFFSET - BOTTOM_OFFSET

    if panel_height <= 0:
        return

    panel.geometry(
        f"{panel_width}x{panel_height}"
        f"+{x + width - panel_width}"
        f"+{y + TOP_OFFSET}"
    )


def toggle_panel(panel, hwnd):
    """باز و بسته کردن پنل و تنظیم دوبارهٔ اندازهٔ آن."""
    panel.expanded = not panel.expanded

    if panel.expanded:
        panel.content_frame.pack(side="left", fill="both", expand=True)
        panel.toggle_button.configure(text="◀")
    else:
        panel.content_frame.pack_forget()
        panel.toggle_button.configure(text="▶")

    place_panel(panel, hwnd)


def attach_to_word(panel, word_hwnd):
    """قرار دادن پنجرهٔ Word به‌عنوان Owner پنل؛ بدون SetParent."""
    panel.update_idletasks()
    panel_hwnd = panel.winfo_id()

    # در ویندوز ۶۴ بیتی، SetWindowLongPtr در دسترس است؛
    # pywin32 نیز SetWindowLong را برای HWND پشتیبانی می‌کند.
    win32gui.SetWindowLong(
        panel_hwnd,
        win32con.GWL_HWNDPARENT,
        word_hwnd,
    )


def follow_word(panel, word_hwnd):
    """همگام‌سازی موقعیت پنل با Word و مدیریت minimize/restore."""
    try:
        if not panel.winfo_exists():
            return
    except Exception:
        return

    if not win32gui.IsWindow(word_hwnd):
        panel.destroy()
        return

    if not win32gui.IsWindowVisible(word_hwnd) or win32gui.IsIconic(word_hwnd):
        if panel.winfo_viewable():
            panel.withdraw()
    else:
        if not panel.winfo_viewable():
            panel.deiconify()
        place_panel(panel, word_hwnd)

    panel.after(POLL_INTERVAL, follow_word, panel, word_hwnd)


def start_docking(panel, word):
    """آماده‌سازی Word، اتصال پنل و شروع پایش پنجره."""
    open_word_maximized(word)

    def try_attach():
        if not panel.winfo_exists():
            return

        hwnd = get_word_hwnd()
        if not hwnd:
            panel.after(250, try_attach)
            return

        panel.word_hwnd = hwnd
        place_panel(panel, hwnd)
        attach_to_word(panel, hwnd)
        follow_word(panel, hwnd)

    panel.after(500, try_attach)
