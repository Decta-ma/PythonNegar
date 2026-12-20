import ctypes
import threading
import tkinter as tk

import customtkinter as ctk
import requests
import win32gui

from app import theme

API_URL = "https://shivanegar.ir/api/login"

WINDOW_WIDTH = 420      # اندازهٔ منطقی (CTk خودش با Scaling ضرب می‌کند)
WINDOW_HEIGHT = 500


# --------------------------------------------------------------------------
# ابزارهای پنجره
# --------------------------------------------------------------------------


def _get_word_rect(parent):
    """محدودهٔ پنجرهٔ Word به پیکسل واقعی: (left, top, right, bottom) یا None.

    اول hwnd ذخیره‌شده در برنامهٔ اصلی استفاده می‌شود (همان که word_dock ست کرده)،
    چون نیازی به COM ندارد و هیچ‌وقت خطا نمی‌دهد. COM فقط پشتیبان است.
    """

    hwnd = getattr(parent, "word_hwnd", None)

    if not hwnd:
        try:
            word_app = parent.engine.get_word_app(start_if_missing=False)
            hwnd = int(word_app.Hwnd)
        except Exception:
            hwnd = None

    if not hwnd:
        return None

    try:
        if not win32gui.IsWindow(hwnd):
            return None

        # مرز قابل‌مشاهده (بدون حاشیهٔ نامرئی ۸ پیکسلی ویندوز)
        try:
            from app.word_dock import get_word_rect

            x, y, width, height = get_word_rect(hwnd)
            return x, y, x + width, y + height
        except Exception:
            return win32gui.GetWindowRect(hwnd)

    except Exception:
        return None


def _center_on_word(window, parent):
    """وسط‌چین کردن مودال نسبت به پنجرهٔ Word؛ بدون هیچ استثنا."""

    try:
        window.update_idletasks()

        # اندازهٔ واقعی = اندازهٔ منطقی × Scaling
        scale = window._get_window_scaling()
        width = round(WINDOW_WIDTH * scale)
        height = round(WINDOW_HEIGHT * scale)

        rect = _get_word_rect(parent)

        if rect is None:
            # Word در دسترس نیست: وسط پنجرهٔ اصلی
            left = parent.winfo_rootx()
            top = parent.winfo_rooty()
            right = left + parent.winfo_width()
            bottom = top + parent.winfo_height()
        else:
            left, top, right, bottom = rect

        x = left + ((right - left) - width) // 2
        y = top + ((bottom - top) - height) // 2

        # فقط موقعیت؛ اگر اندازه هم داده شود، CTk دوباره آن را در Scaling ضرب می‌کند
        window.geometry(f"+{x}+{y}")

    except Exception:
        pass


def _hide_from_taskbar(window):
    """جلوگیری از ساخته شدن دکمه (آیکون پایتون) در تسک‌بار؛ فقط ویندوز.

    پنجره به سبک ToolWindow در می‌آید، پس نوار عنوانش کمی باریک‌تر می‌شود.
    """

    GWL_EXSTYLE = -20
    WS_EX_TOOLWINDOW = 0x00000080
    WS_EX_APPWINDOW = 0x00040000

    SWP_NOSIZE = 0x0001
    SWP_NOMOVE = 0x0002
    SWP_NOZORDER = 0x0004
    SWP_NOACTIVATE = 0x0010
    SWP_FRAMECHANGED = 0x0020

    try:
        window.update_idletasks()
        user32 = ctypes.windll.user32

        hwnd = user32.GetParent(window.winfo_id()) or window.winfo_id()

        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        style = (style & ~WS_EX_APPWINDOW) | WS_EX_TOOLWINDOW
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)

        user32.SetWindowPos(
            hwnd,
            0,
            0,
            0,
            0,
            0,
            SWP_NOSIZE
            | SWP_NOMOVE
            | SWP_NOZORDER
            | SWP_NOACTIVATE
            | SWP_FRAMECHANGED,
        )
    except Exception:
        pass


def _grab_when_ready(window, attempts=20):
    """مودال کردن پنجره بعد از دیده شدن آن (grab روی پنجرهٔ نمایش‌داده‌نشده خطا می‌دهد)."""

    try:
        if not window.winfo_exists():
            return

        window.grab_set()

    except tk.TclError:
        if attempts > 0:
            window.after(50, lambda: _grab_when_ready(window, attempts - 1))


# --------------------------------------------------------------------------
# پنجرهٔ ورود
# --------------------------------------------------------------------------


def show_login_window(parent):

    window = ctk.CTkToplevel(parent)
    window.withdraw()                      # تا ساخت کامل نشده و جابه‌جا نشده دیده نشود
    window.title("ورود به حساب کاربری")
    window.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
    window.resizable(False, False)
    window.configure(fg_color=theme.WHITE)

    window.transient(parent)

    # عنوان
    title = ctk.CTkLabel(
        window,
        text="مقاله‌نگار",
        font=ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=30,
            weight="bold",
        ),
        text_color=theme.PRIMARY,
    )
    title.pack(pady=(45, 10))

    # زیرعنوان
    subtitle = ctk.CTkLabel(
        window,
        text="ورود به حساب کاربری",
        font=ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=14,
        ),
        text_color=theme.MUTED_LIGHT,
    )
    subtitle.pack(pady=(0, 35))

    # شماره موبایل
    phone_entry = ctk.CTkEntry(
        window,
        width=310,
        height=48,
        corner_radius=9,
        border_width=1,
        border_color=theme.BORDER,
        fg_color=theme.GRAY_LIGHT,
        text_color=theme.TEXT_LIGHT,
        placeholder_text="شماره موبایل",
        placeholder_text_color=theme.MUTED_LIGHT,
        font=ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=13,
        ),
        justify="right",
    )
    phone_entry.pack(pady=10)

    # رمز عبور
    password_entry = ctk.CTkEntry(
        window,
        width=310,
        height=48,
        corner_radius=9,
        border_width=1,
        border_color=theme.BORDER,
        fg_color=theme.GRAY_LIGHT,
        text_color=theme.TEXT_LIGHT,
        placeholder_text="رمز عبور",
        placeholder_text_color=theme.MUTED_LIGHT,
        font=ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=13,
        ),
        show="*",
        justify="right",
    )
    password_entry.pack(pady=10)

    # پیام وضعیت
    status_label = ctk.CTkLabel(
        window,
        text="",
        font=ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=11,
        ),
        text_color="#DC5555",
    )
    status_label.pack(pady=8)

    def show_failure(message):
        """نمایش خطا و آزاد کردن دکمه ورود."""

        if not window.winfo_exists():
            return

        login_button.configure(
            state="normal",
            text="ورود به حساب",
        )

        status_label.configure(
            text=message,
            text_color="#DC5555",
        )

    def login():

        if login_button.cget("state") == "disabled":
            return

        mobile = phone_entry.get().strip()
        password = password_entry.get()

        if not mobile or not password:
            status_label.configure(
                text="شماره موبایل و رمز عبور را وارد کنید",
                text_color="#DC5555",
            )
            return

        if not mobile.isdigit() or len(mobile) != 11:
            status_label.configure(
                text="شماره موبایل معتبر نیست",
                text_color="#DC5555",
            )
            return

        login_button.configure(
            state="disabled",
            text="در حال ورود...",
        )

        status_label.configure(
            text="",
            text_color=theme.MUTED_LIGHT,
        )

        def send_request():

            try:
                response = requests.post(
                    API_URL,
                    json={
                        "mobile": mobile,
                        "password": password,
                    },
                    headers={
                        "Accept": "application/json",
                    },
                    timeout=20,
                )

                data = response.json()

                def handle_response():

                    if not window.winfo_exists():
                        return

                    login_button.configure(
                        state="normal",
                        text="ورود به حساب",
                    )

                    if response.ok and str(data.get("status")) == "1":

                        token = data.get("token")

                        if not token:
                            status_label.configure(
                                text="توکن ورود از سرور دریافت نشد",
                                text_color="#DC5555",
                            )
                            return

                        parent.auth_token = token
                        parent.auth_user = data.get("user")

                        parent.on_login_success()

                        window.destroy()

                    else:
                        status_label.configure(
                            text=data.get(
                                "message",
                                "ورود ناموفق بود",
                            ),
                            text_color="#DC5555",
                        )

                window.after(0, handle_response)

            except requests.exceptions.Timeout:
                window.after(
                    0,
                    lambda: show_failure("زمان اتصال به سرور به پایان رسید"),
                )

            except requests.exceptions.RequestException:
                window.after(
                    0,
                    lambda: show_failure("اتصال به سرور برقرار نشد"),
                )

            except ValueError:
                window.after(
                    0,
                    lambda: show_failure("پاسخ سرور معتبر نیست"),
                )

        threading.Thread(
            target=send_request,
            daemon=True,
        ).start()

    # دکمه ورود
    login_button = ctk.CTkButton(
        window,
        text="ورود به حساب",
        width=310,
        height=44,
        corner_radius=9,
        font=ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=14,
            weight="bold",
        ),
        fg_color=theme.PRIMARY,
        hover_color=theme.PRIMARY_HOVER,
        text_color=theme.WHITE,
        command=login,
    )
    login_button.pack(pady=(20, 10))

    # فوتر
    footer = ctk.CTkLabel(
        window,
        text="مقاله‌نگار | سامانه مدیریت و نگارش مقاله",
        font=ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=10,
        ),
        text_color=theme.MUTED_LIGHT,
    )
    footer.pack(
        side="bottom",
        pady=20,
    )

    window.bind("<Return>", lambda event: login())

    # ----------------------------------------------------------------------
    # همهٔ ویجت‌ها ساخته شده‌اند؛ حالا وسط‌چین، حذف از تسک‌بار و نمایش.
    # هر خطایی در این مرحله فقط نادیده گرفته می‌شود و محتوای مودال خالی نمی‌ماند.
    # ----------------------------------------------------------------------

    _center_on_word(window, parent)
    _hide_from_taskbar(window)

    window.deiconify()
    window.lift()

    # CustomTkinter حدود ۲۰۰ میلی‌ثانیه بعد آیکون پیش‌فرض را روی پنجره می‌گذارد؛
    # استایل تسک‌بار بعد از آن دوباره اعمال و موقعیت هم یک بار دیگر تنظیم می‌شود.
    window.after(300, lambda: _hide_from_taskbar(window) if window.winfo_exists() else None)
    window.after(320, lambda: _center_on_word(window, parent) if window.winfo_exists() else None)

    window.after(100, lambda: _grab_when_ready(window))
    window.after(150, lambda: window.winfo_exists() and phone_entry.focus_set())