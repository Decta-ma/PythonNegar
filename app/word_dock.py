"""مدیریت پنل PythonNegar و اتصال پنجرهٔ آن به Microsoft Word."""

import ctypes
from ctypes import wintypes

import win32con
import win32gui
import win32com.client
import win32api

# --------------------------------------------------
# تنظیمات پنل
# --------------------------------------------------
# همهٔ مقادیر «منطقی» هستند (برای DPI برابر ۹۶) و هنگام جایگیری
# با Scale مانیتور ضرب می‌شوند.

COLLAPSED_WIDTH = 52
# دکمهٔ باز و بسته (مقادیر منطقی؛ CTk خودش با DPI مقیاسشان می‌کند)
TOGGLE_OPEN_SIZE = (26, 26)  # حالت باز: عرض، ارتفاع
TOGGLE_OPEN_X = 14  # فاصله از لبهٔ چپ پنل
TOGGLE_OPEN_Y = 24  # فاصله از بالا؛ برای هم‌ترازی با عنوان تنظیم کن

TOGGLE_CLOSED_SIZE = (20, 28)  # حالت جمع
TOGGLE_CLOSED_Y = 8

EXPANDED_RATIO = 0.22  # سهم عرض پنل از عرض Word
EXPANDED_MIN_WIDTH = 280
EXPANDED_MAX_WIDTH = 400
MAX_WIDTH_RATIO = 0.5  # پنل هیچ‌وقت بیشتر از نیمی از Word نشود

MIN_PANEL_HEIGHT = 200  # زیر این ارتفاع پنل نمایش داده نمی‌شود

PANEL_GAP = 8
CORNER_RADIUS = 12

# فقط برای fallback وقتی ناحیهٔ سند پیدا نشد
TOP_OFFSET = 15
BOTTOM_OFFSET = 20

# --------------------------------------------------
# ثابت‌های Word و ویندوز
# --------------------------------------------------

WORD_WINDOW_CLASS = "OpusApp"
WORD_MAXIMIZED = 1

# کلاس پنجرهٔ ناحیهٔ سند در Word
DOCUMENT_CLASSES = ("_WwF", "_WwG")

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


def get_scale(hwnd):
    """ضریب DPI مانیتوری که پنجره روی آن است (۱٫۰ = ۹۶ DPI)."""
    try:
        return ctypes.windll.user32.GetDpiForWindow(hwnd) / 96
    except Exception:
        return 1.0


def get_work_area(hwnd):
    """محدودهٔ قابل استفادهٔ مانیتوری که Word روی آن است."""
    monitor = win32api.MonitorFromWindow(hwnd, win32con.MONITOR_DEFAULTTONEAREST)
    return win32api.GetMonitorInfo(monitor)["Work"]


def get_panel_width(panel, word_width, scale):
    """محاسبه عرض کل پنل شامل نوار ابزار ثابت و بخش محتوایی."""

    toolbar_width = round(COLLAPSED_WIDTH * scale)

    if not panel.expanded:
        return toolbar_width

    # عرض بخش محتوایی
    content_width = word_width * EXPANDED_RATIO

    content_width = max(
        content_width,
        EXPANDED_MIN_WIDTH * scale,
    )

    content_width = min(
        content_width,
        EXPANDED_MAX_WIDTH * scale,
    )

    # محدودیت مجموع عرض پنل نسبت به Word
    max_total_width = word_width * MAX_WIDTH_RATIO

    content_width = min(
        content_width,
        max_total_width - toolbar_width,
    )

    # فاصله میان نوار ابزار و پنل محتوا
    total_width = content_width + toolbar_width + round(PANEL_GAP * scale)

    return round(total_width)


def get_document_area(hwnd):
    """بالا و پایین ناحیهٔ سند Word (مختصات صفحه) یا None اگر پیدا نشد."""
    rects = []

    def callback(child_hwnd, _):
        try:
            if (
                win32gui.IsWindowVisible(child_hwnd)
                and win32gui.GetClassName(child_hwnd) in DOCUMENT_CLASSES
            ):
                rects.append(win32gui.GetWindowRect(child_hwnd))
        except Exception:
            pass
        return True

    win32gui.EnumChildWindows(hwnd, callback, None)

    if not rects:
        return None

    top = min(r[1] for r in rects)
    bottom = max(r[3] for r in rects)
    return top, bottom


def get_panel_hwnd(panel):
    """HWND پنجرهٔ اصلی (top-level) پنل، نه پنجرهٔ داخلی Tk."""
    child = panel.winfo_id()
    return win32gui.GetParent(child) or child


def place_panel(panel, hwnd):
    if not win32gui.IsWindow(hwnd):
        return

    x, y, width, height = get_word_rect(hwnd)
    scale = get_scale(hwnd)
    gap = round(PANEL_GAP * scale)

    work_left, work_top, work_right, work_bottom = get_work_area(hwnd)

    # بالا و پایین از ناحیهٔ سند، با fallback مقیاس‌شده
    area = get_document_area(hwnd)
    if area:
        area_top, area_bottom = area
    else:
        area_top = y + round(TOP_OFFSET * scale)
        area_bottom = y + height - round(BOTTOM_OFFSET * scale)

    # هیچ‌وقت از محدودهٔ مانیتور بیرون نزن
    area_top = max(area_top, work_top)
    area_bottom = min(area_bottom, work_bottom)
    right_edge = min(x + width, work_right)

    panel_width = get_panel_width(panel, width, scale)
    panel_y = area_top + gap
    panel_height = (area_bottom - area_top) - 2 * gap
    panel_x = right_edge - panel_width - gap

    # پنجرهٔ Word خیلی کوچک شده: پنل جایی ندارد
    if panel_height < MIN_PANEL_HEIGHT * scale or panel_x < work_left:
        return

    target = (panel_x, panel_y, panel_width, panel_height)

    panel_hwnd = get_panel_hwnd(panel)
    left, top, right, bottom = win32gui.GetWindowRect(panel_hwnd)

    if (left, top, right - left, bottom - top) == target:
        return

    win32gui.SetWindowPos(
        panel_hwnd,
        0,
        panel_x,
        panel_y,
        panel_width,
        panel_height,
        win32con.SWP_NOZORDER | win32con.SWP_NOACTIVATE,
    )

    round_panel_corners(panel_hwnd, panel_width, panel_height, scale)



def toggle_panel(panel, hwnd):
    """باز و بسته کردن بخش محتوایی؛ نوار ابزار همیشه ثابت می‌ماند."""

    panel.expanded = not panel.expanded

    if panel.expanded:
        panel.content_frame.pack(
            side="left",
            fill="both",
            expand=True,
        )
    else:
        panel.content_frame.pack_forget()

    place_panel(panel, hwnd)

def attach_to_word(panel, word_hwnd):
    """قرار دادن Word به‌عنوان Owner پنل؛ بدون SetParent."""
    panel.update_idletasks()

    win32gui.SetWindowLong(
        get_panel_hwnd(panel),
        win32con.GWL_HWNDPARENT,
        word_hwnd,
    )


def follow_word(panel, word_hwnd):
    """همگام‌سازی پنل با Word و بستن برنامه هنگام بسته‌شدن Word."""

    try:
        if not panel.winfo_exists():
            return

        # اگر پنجره اصلی Word دیگر وجود ندارد، برنامه را ببند.
        if not win32gui.IsWindow(word_hwnd):
            panel.destroy()
            return

        # اگر Word مخفی یا Minimize شده، پنل هم مخفی شود.
        if not win32gui.IsWindowVisible(word_hwnd) or win32gui.IsIconic(word_hwnd):
            if panel.winfo_viewable():
                panel.withdraw()

        else:
            if not panel.winfo_viewable():
                panel.deiconify()

            place_panel(panel, word_hwnd)

    except Exception:
        pass

    # ادامه پایش تا زمانی که پنل وجود دارد.
    try:
        if panel.winfo_exists():
            panel.after(POLL_INTERVAL, follow_word, panel, word_hwnd)
    except Exception:
        pass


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


def round_panel_corners(panel_hwnd, width, height, scale):
    """اعمال گوشه‌های گرد با SetWindowRgn."""
    radius = round(CORNER_RADIUS * scale)

    region = win32gui.CreateRoundRectRgn(
        0, 0, width + 1, height + 1, radius * 2, radius * 2
    )
    win32gui.SetWindowRgn(panel_hwnd, region, True)


def bind_wraplength(label, padding=24):
    """متن لیبل را با عرض والدش خودکار بشکن."""

    def on_resize(event):
        label.configure(wraplength=max(event.width - padding, 50))

    label.master.bind("<Configure>", on_resize, add="+")
