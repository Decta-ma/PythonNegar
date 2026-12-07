
"""مدیریت پنل شناور PythonNegar و اتصال آن به Microsoft Word."""

import ctypes
import time
from ctypes import wintypes

import customtkinter as ctk
import win32con
import win32com.client
import win32gui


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

# DWM
DWMWA_EXTENDED_FRAME_BOUNDS = 9


# --------------------------------------------------
# محدوده واقعی پنجره Word
# --------------------------------------------------

class RECT(ctypes.Structure):
    _fields_ = [
        ("left", wintypes.LONG),
        ("top", wintypes.LONG),
        ("right", wintypes.LONG),
        ("bottom", wintypes.LONG),
    ]


def open_word_maximized():
    """اجرای Word در حالت Maximize."""

    word = win32com.client.Dispatch("Word.Application")
    word.Visible = True
    word.WindowState = WORD_MAXIMIZED

    return word


def get_word_hwnd():
    """دریافت HWND پنجره اصلی Word."""

    return win32gui.FindWindow(WORD_WINDOW_CLASS, None)


def get_word_rect(hwnd):
    """دریافت محدوده قابل مشاهده پنجره Word."""

    rect = RECT()

    result = ctypes.windll.dwmapi.DwmGetWindowAttribute(
        hwnd,
        DWMWA_EXTENDED_FRAME_BOUNDS,
        ctypes.byref(rect),
        ctypes.sizeof(rect),
    )

    if result != 0:
        left, top, right, bottom = win32gui.GetWindowRect(hwnd)
    else:
        left = rect.left
        top = rect.top
        right = rect.right
        bottom = rect.bottom

    return left, top, right - left, bottom - top


# --------------------------------------------------
# جایگیری پنل
# --------------------------------------------------

def place_panel(panel, hwnd):
    """تنظیم موقعیت و ابعاد پنل نسبت به Word."""

    x, y, width, height = get_word_rect(hwnd)

    panel_width = (
        EXPANDED_WIDTH if panel.expanded
        else COLLAPSED_WIDTH
    )

    panel_height = height - TOP_OFFSET - BOTTOM_OFFSET

    if panel_height <= 0:
        return

    panel.geometry(
        f"{panel_width}x{panel_height}"
        f"+{x + width - panel_width}"
        f"+{y + TOP_OFFSET}"
    )


# --------------------------------------------------
# باز و بسته کردن پنل
# --------------------------------------------------

def toggle_panel(panel, hwnd, button):
    """تغییر وضعیت پنل بین حالت باز و بسته."""

    panel.expanded = not panel.expanded

    if panel.expanded:
        panel.content_frame.pack(
            side="left",
            fill="both",
            expand=True,
        )

        button.configure(text="▶")

    else:
        panel.content_frame.pack_forget()
        button.configure(text="◀")

    place_panel(panel, hwnd)


# --------------------------------------------------
# اتصال پنل به Word
# --------------------------------------------------

def attach_to_word(panel, word_hwnd):
    """تنظیم پنجره Word به عنوان Owner پنل."""

    panel.update_idletasks()

    panel_hwnd = (
        win32gui.GetParent(panel.winfo_id())
        or panel.winfo_id()
    )

    win32gui.SetWindowLong(
        panel_hwnd,
        win32con.GWL_HWNDPARENT,
        word_hwnd,
    )


# --------------------------------------------------
# دنبال کردن وضعیت Word
# --------------------------------------------------

def follow_word(panel, word_hwnd):
    """هماهنگ کردن موقعیت و وضعیت پنل با Word."""

    if not win32gui.IsWindow(word_hwnd):
        panel.destroy()
        return

    if not win32gui.IsWindowVisible(word_hwnd):
        if panel.winfo_viewable():
            panel.withdraw()

    elif win32gui.IsIconic(word_hwnd):
        if panel.winfo_viewable():
            panel.withdraw()

    else:
        if not panel.winfo_viewable():
            panel.deiconify()

        place_panel(panel, word_hwnd)

    panel.after(
        POLL_INTERVAL,
        follow_word,
        panel,
        word_hwnd,
    )


# --------------------------------------------------
# ساخت رابط آزمایشی پنل
# --------------------------------------------------

def run_panel_test():
    """اجرای پنل برای آزمایش اتصال به Word."""

    open_word_maximized()
    time.sleep(2)

    hwnd = get_word_hwnd()

    if not hwnd:
        raise RuntimeError("پنجره Word پیدا نشد.")

    panel = ctk.CTk()
    panel.overrideredirect(True)

    panel.expanded = True

    panel.configure(fg_color="#0A1124")

    # نوار کنترلی عمودی
    panel.toggle_strip = ctk.CTkFrame(
        panel,
        width=COLLAPSED_WIDTH,
        corner_radius=0,
        fg_color="#101D3F",
    )

    panel.toggle_strip.pack(
        side="left",
        fill="y",
    )

    panel.toggle_strip.pack_propagate(False)

    toggle = ctk.CTkButton(
        panel.toggle_strip,
        text="▶",
        width=COLLAPSED_WIDTH,
        height=45,
        corner_radius=0,
        fg_color="transparent",
        hover_color="#2563EB",
        command=lambda: toggle_panel(
            panel,
            hwnd,
            toggle,
        ),
    )

    toggle.pack(
        side="top",
        fill="x",
    )

    # محتوای اصلی پنل
    panel.content_frame = ctk.CTkFrame(
        panel,
        corner_radius=0,
        fg_color="#0A1124",
    )

    panel.content_frame.pack(
        side="left",
        fill="both",
        expand=True,
    )

    # محتوای آزمایشی
    ctk.CTkLabel(
        panel.content_frame,
        text="مقاله‌نگار",
        font=("Tahoma", 22, "bold"),
    ).pack(pady=30)

    ctk.CTkLabel(
        panel.content_frame,
        text="دستیار قالب‌بندی و نگارش اسناد دانشگاهی",
        wraplength=270,
    ).pack(pady=10)

    ctk.CTkButton(
        panel.content_frame,
        text="Close",
        command=panel.destroy,
    ).pack(pady=20)

    # اتصال و نمایش
    place_panel(panel, hwnd)
    attach_to_word(panel, hwnd)

    follow_word(panel, hwnd)

    panel.mainloop()


if __name__ == "__main__":
    run_panel_test()
