import os
import json
import threading
import tkinter as tk
import requests
import customtkinter as ctk
import win32gui

from . import theme
from tkinter import messagebox
from pathlib import Path
from urllib.parse import quote, unquote

APP_CONFIGS = {
    "shivanegar": {
        "university_id": 3,
        "title": "مدیریت مقاله‌های شیوانگار",
        "description": "مشاهده و مدیریت مقاله‌های ثبت‌شده در شیوانگار",
        "articles_name": "مقاله‌های شیوانگار",
    },
    "maghalenegar": {
        "university_id": 4,
        "title": "مدیریت مقاله‌های مقاله‌نگار",
        "description": "مشاهده و مدیریت مقاله‌های ثبت‌شده در مقاله‌نگار",
        "articles_name": "مقاله‌های مقاله‌نگار",
    },
    "yazdnegar": {
        "university_id": 5,
        "title": "مدیریت مقاله‌های یزدنگار",
        "description": "مشاهده و مدیریت مقاله‌های ثبت‌شده در یزدنگار",
        "articles_name": "مقاله‌های یزدنگار",
    },
    "azadnegar": {
        "university_id": 6,
        "title": "مدیریت مقاله‌های آزادنگار",
        "description": "مشاهده و مدیریت مقاله‌های ثبت‌شده در آزادنگار",
        "articles_name": "مقاله‌های آزادنگار",
    },
}


DOCUMENT_API = "https://shivanegar.ir/api/get-document"
ARCHIVE_API = "https://shivanegar.ir/api/archive-document"
FILES_URL = "https://shivanegar.ir/"


SAVE_DIR = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "PyNegar" / "Articles"


# ==================================================
# اندازهٔ پنجره (منطقی؛ CTk خودش با Scaling ضرب می‌کند)
# ==================================================

WINDOW_WIDTH = 750
WINDOW_HEIGHT = 650  # فضای بیشتر برای نمایش فهرست مقاله‌ها
MIN_WINDOW_WIDTH = 560
MIN_WINDOW_HEIGHT = 560

HEADER_PADDING = 8  # فاصلهٔ بالا و پایین عنوان داخل قاب عنوان
SUMMARY_BOX_HEIGHT = 44  # قبلاً ۷۲


# ==================================================
# رنگ‌ها - هماهنگ با تم جدید PythonNegar
# ==================================================

BG = theme.GRAY_LIGHT
PANEL = theme.WHITE
CARD = theme.GRAY_LIGHT

BLUE = theme.PRIMARY
BLUE_HOVER = theme.PRIMARY_HOVER

TEXT = theme.TEXT_LIGHT
MUTED = theme.MUTED_LIGHT
LINE = theme.BORDER


# ==================================================
# توابع کمکی
# ==================================================


def parse_config(config):
    if isinstance(config, dict):
        return config

    if isinstance(config, str):
        try:
            return json.loads(config)
        except (ValueError, TypeError):
            return {}

    return {}


def get_authors(config):
    config = parse_config(config)

    author_keys = [
        "_variable_field_Author_Fa",
        "_variable_field_Author_En",
        "author",
        "authors",
    ]

    for key in author_keys:
        value = config.get(key)

        if value:
            if isinstance(value, list):
                return "، ".join(str(item) for item in value)

            return str(value).strip()

    for key, value in config.items():
        if "author" in key.lower() and value:
            if isinstance(value, list):
                return "، ".join(str(item) for item in value)

            return str(value).strip()

    return "ثبت نشده"


def is_archived(value):
    return str(value).strip().lower() in ("1", "true", "yes")


def format_date(value):
    if not value:
        return "نامشخص"

    return str(value).replace("T", " ")[:16]


def normalize_article(article):
    return {
        "id": article.get("id"),
        "title": article.get("name") or "بدون عنوان",
        "journal": article.get("type", "نامشخص"),
        "date": format_date(article.get("updated_at") or article.get("created_at")),
        "authors": get_authors(article.get("config")),
        "code": str(article.get("id", "-")),
        "archived": is_archived(article.get("archive", 0)),
        "original": article,
    }


def version_path(path):
    return path.with_name(path.name + ".ver")


def backup_path(path):
    """اولین نام آزاد برای نگه‌داشتن نسخهٔ قبلی."""
    number = 1
    while True:
        candidate = path.with_name(f"{path.name}.{number}.bak")
        if not candidate.exists():
            return candidate
        number += 1


def read_version(path):
    try:
        return version_path(path).read_text(encoding="utf-8")
    except OSError:
        return None


def write_version(path, version):
    try:
        version_path(path).write_text(version, encoding="utf-8")
    except OSError:
        pass  # دفعهٔ بعد دوباره پرسیده می‌شود


# ==================================================
# وسط‌چین کردن و مودال کردن پنجره
# ==================================================


def _get_word_bounds(parent):
    """محدودهٔ پنجرهٔ Word به پیکسل واقعی (left, top, right, bottom) یا None."""

    hwnd = getattr(parent, "word_hwnd", None)

    if not hwnd:
        return None

    try:
        if not win32gui.IsWindow(hwnd):
            return None

        # مرز قابل‌مشاهده (بدون حاشیهٔ نامرئی ویندوز)
        try:
            from .word_dock import get_word_rect

            x, y, width, height = get_word_rect(hwnd)
            return x, y, x + width, y + height
        except Exception:
            return win32gui.GetWindowRect(hwnd)

    except Exception:
        return None


def _center_on_word(window, parent):
    """وسط‌چین کردن پنجره نسبت به Word؛ بدون هیچ استثنا."""

    try:
        window.update_idletasks()

        # اندازهٔ واقعی = اندازهٔ منطقی × Scaling
        scale = window._get_window_scaling()
        width = round(WINDOW_WIDTH * scale)
        height = round(WINDOW_HEIGHT * scale)

        bounds = _get_word_bounds(parent)

        if bounds is None:
            # در صورت در دسترس نبودن Word، وسط‌چین نسبت به پنجره اصلی
            left = parent.winfo_rootx()
            top = parent.winfo_rooty()
            right = left + parent.winfo_width()
            bottom = top + parent.winfo_height()
        else:
            left, top, right, bottom = bounds

        x = left + ((right - left) - width) // 2
        y = top + ((bottom - top) - height) // 2

        # فقط موقعیت؛ اگر اندازه هم داده شود، CTk دوباره آن را در Scaling ضرب می‌کند
        window.geometry(f"+{x}+{y}")

    except Exception:
        pass


def _grab_when_ready(window, attempts=20):
    """مودال کردن پنجره بعد از دیده شدن آن (grab روی پنجرهٔ نمایش‌داده‌نشده خطا می‌دهد)."""

    try:
        if not window.winfo_exists():
            return

        window.grab_set()
        window.focus_force()

    except tk.TclError:
        if attempts > 0:
            window.after(50, lambda: _grab_when_ready(window, attempts - 1))


# ==================================================
# پنجره مدیریت مقاله‌ها
# ==================================================


def is_file_locked(path):
    """اگر فایل توسط Word یا برنامهٔ دیگری باز باشد True برمی‌گرداند."""
    try:
        with open(path, "r+b"):
            return False
    except OSError:
        return True

    
def ask_new_version(parent):
    """
    True  -> دانلود نسخهٔ جدید
    False -> باز کردن فایل فعلی روی سیستم
    None  -> انصراف
    """
    result = {"value": None}

    dialog = ctk.CTkToplevel(parent)
    dialog.title("نسخهٔ جدید")
    dialog.geometry("460x200")
    dialog.resizable(False, False)
    dialog.configure(fg_color=PANEL)
    dialog.transient(parent)

    def choose(value):
        result["value"] = value
        dialog.destroy()

    ctk.CTkLabel(
        dialog,
        text="نسخهٔ سرور تغییر کرده است. دانلود شود؟",
        font=("Vazirmatn", 12),
        text_color=TEXT,
        justify="right",
        anchor="e",
    ).pack(fill="x", padx=24, pady=(20, 6))

    line = ctk.CTkFrame(dialog, fg_color="transparent")
    line.pack(fill="x", padx=24, pady=(0, 8))

    # ترتیب pack از راست به چپ است، پس برچسب اول راست‌ترین است
    ctk.CTkLabel(
        line,
        text="فایل فعلی با پسوند",
        font=("Vazirmatn", 12),
        text_color=TEXT,
    ).pack(side="right")

    ctk.CTkLabel(
        line,
        text=" bak ",
        font=("Segoe UI", 12, "bold"),
        text_color=TEXT,
    ).pack(side="right")

    ctk.CTkLabel(
        line,
        text="نگه داشته می‌شود.",
        font=("Vazirmatn", 12),
        text_color=TEXT,
    ).pack(side="right")


    hint = ctk.CTkFrame(dialog, fg_color="transparent")
    hint.pack(fill="x", padx=24, pady=(0, 16))

    # برچسب اول راست‌ترین است؛ پس عبارت کلیدی اول و بقیه‌ی جمله بعد از آن
    ctk.CTkLabel(
        hint,
        text="باز کردن فایل فعلی",
        font=("Vazirmatn", 10, "bold"),
        text_color=MUTED,
    ).pack(side="right")

    ctk.CTkLabel(
        hint,
        text="همان فایل موجود روی سیستم را باز می‌کند.",
        font=("Vazirmatn", 10),
        text_color=MUTED,
    ).pack(side="right", padx=(0, 4))
    

    buttons = ctk.CTkFrame(dialog, fg_color="transparent")
    buttons.pack(fill="x", padx=24, pady=(0, 20))

    # ترتیب از راست به چپ: دانلود، باز کردن فعلی، انصراف
    ctk.CTkButton(
        buttons,
        text="دانلود",
        width=110,
        height=34,
        corner_radius=8,
        fg_color=BLUE,
        hover_color=BLUE_HOVER,
        font=("Vazirmatn", 11, "bold"),
        command=lambda: choose(True),
    ).pack(side="right", padx=(6, 0))

    ctk.CTkButton(
        buttons,
        text="باز کردن فایل فعلی",
        width=140,
        height=34,
        corner_radius=8,
        fg_color="#334766",
        hover_color=BLUE_HOVER,
        font=("Vazirmatn", 11),
        command=lambda: choose(False),
    ).pack(side="right", padx=6)

    ctk.CTkButton(
        buttons,
        text="انصراف",
        width=90,
        height=34,
        corner_radius=8,
        fg_color="#7C2D3A",
        hover_color="#9F3547",
        font=("Vazirmatn", 11),
        command=lambda: choose(None),
    ).pack(side="right", padx=6)

    dialog.protocol("WM_DELETE_WINDOW", lambda: choose(None))

    dialog.update_idletasks()
    x = parent.winfo_rootx() + (parent.winfo_width() - dialog.winfo_width()) // 2
    y = parent.winfo_rooty() + (parent.winfo_height() - dialog.winfo_height()) // 2
    dialog.geometry(f"+{x}+{y}")

    dialog.grab_set()
    dialog.focus_force()
    dialog.wait_window()

    return result["value"]

def show_current_articles(parent, app_name):
    # بررسی نام برنامه
    if app_name not in APP_CONFIGS:
        messagebox.showerror(
            "خطا",
            "تنظیمات این برنامه پیدا نشد.",
            parent=parent,
        )
        return

    app_config = APP_CONFIGS[app_name]

    university_id = app_config["university_id"]

    api_url = "https://shivanegar.ir/api/get-data/article/" f"{university_id}"

    articles_name = app_config["articles_name"]

    current_label = f"{articles_name} جاری"
    archived_label = f"{articles_name} بایگانی‌شده"
    total_label = f"مجموع {articles_name}"

    window = ctk.CTkToplevel(parent)
    window.title(app_config["title"])
    window.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
    window.minsize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)

    # وابسته کردن مودال به پنجره اصلی
    window.transient(parent)

    # وسط‌چین کردن نسبت به پنجره Word
    _center_on_word(window, parent)

    # جلوگیری از تعامل با سایر بخش‌های برنامه
    window.after(100, lambda: _grab_when_ready(window))

    articles = []
    current_tab = {"value": "جاری"}

    # ==================================================
    # Header
    # ==================================================

    header = ctk.CTkFrame(
        window,
        fg_color=PANEL,
        corner_radius=14,
    )
    header.pack(fill="x", padx=20, pady=(12, 8))

    header.grid_columnconfigure(0, weight=1)

    ctk.CTkLabel(
        header,
        text=app_config["title"],
        font=("Vazirmatn", 18, "bold"),
        text_color=TEXT,
        anchor="e",
    ).grid(
        row=0,
        column=1,
        padx=(10, 16),
        pady=HEADER_PADDING,
        sticky="e",
    )

    search_entry = ctk.CTkEntry(
        header,
        height=34,
        corner_radius=9,
        placeholder_text=f"جست‌وجو در {articles_name} بر اساس عنوان یا نویسنده...",
        justify="right",
        font=("Vazirmatn", 11),
        fg_color=BG,
        border_color=LINE,
    )
    search_entry.grid(
        row=0,
        column=0,
        padx=(10, 0),
        pady=6,
        sticky="ew",
    )

    # ==================================================
    # Summary
    # ==================================================

    summary = ctk.CTkFrame(
        window,
        fg_color="transparent",
    )
    summary.pack(fill="x", padx=20, pady=(0, 8))

    summary.grid_columnconfigure((0, 1, 2), weight=1)

    summary_boxes = []
    tab_var = tk.StringVar(value="جاری")

    def select_tab():
        current_tab["value"] = tab_var.get()
        render_articles(search_entry.get())

    summary_items = [
        (current_label, "#60A5FA", "جاری"),
        (archived_label, "#A78BFA", "بایگانی"),
        (total_label, "#34D399", None),
    ]

    for index, (label, color, tab_value) in enumerate(summary_items):

        box = ctk.CTkFrame(
            summary,
            fg_color=PANEL,
            corner_radius=11,
            height=SUMMARY_BOX_HEIGHT,
        )

        box.grid(
            row=0,
            column=2 - index,
            padx=4,
            sticky="ew",
        )

        # ارتفاع ثابت (فرزندها با pack چیده می‌شوند)
        box.pack_propagate(False)

        number_label = ctk.CTkLabel(
            box,
            text="0",
            font=("Vazirmatn", 19, "bold"),
            text_color=color,
        )
        summary_boxes.append(number_label)

        if tab_value is not None:
            # عدد در سمت چپ و رادیوباتن در سمت راست کارت قرار می‌گیرد.
            number_label.pack(
                side="left",
                padx=(10, 4),
            )

            radio = ctk.CTkRadioButton(
                box,
                text="",
                variable=tab_var,
                value=tab_value,
                command=select_tab,
                width=14,
                height=14,
                fg_color=BLUE,
                hover_color=BLUE_HOVER,
                border_color=LINE,
            )
            radio.pack(side="right", padx=(4, 10))

            label_widget = ctk.CTkLabel(
                box,
                text=label,
                font=("Vazirmatn", 10),
                text_color=MUTED,
                anchor="e",
                justify="right",
                wraplength=150,
                cursor="hand2",
            )
            label_widget.pack(
                side="right",
                fill="x",
                expand=True,
                padx=(4, 0),
            )
            label_widget.bind(
                "<Button-1>", lambda _event, button=radio: button.invoke()
            )
        else:
            number_label.pack(
                side="left",
                padx=(4,0),
            )
            ctk.CTkLabel(
                box,
                text=label,
                font=("Vazirmatn", 10),
                text_color=MUTED,
                anchor="e",
                justify="right",
                wraplength=150,
            ).pack(
                side="right",
                padx=(0, 8),
                fill="x",
                expand=True,
            )

    # ==================================================
    # Articles List
    # ==================================================

    articles_frame = ctk.CTkScrollableFrame(
        window,
        fg_color="transparent",
        scrollbar_button_color="#334766",
        scrollbar_button_hover_color=BLUE,
    )

    articles_frame.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=(0, 12),
    )

    # ==================================================
    # Helpers
    # ==================================================

    def get_current_articles():
        return [article for article in articles if not article["archived"]]

    def get_archived_articles():
        return [article for article in articles if article["archived"]]

    def update_summary():

        summary_boxes[0].configure(text=str(len(get_current_articles())))

        summary_boxes[1].configure(text=str(len(get_archived_articles())))

        summary_boxes[2].configure(text=str(len(articles)))

    def get_local_path(file_name, document_id):

        safe_name = os.path.basename(unquote(str(file_name)))

        if not safe_name or safe_name in (".", ".."):
            raise ValueError("نام فایل دریافتی معتبر نیست.")

        return SAVE_DIR / str(int(document_id)) / safe_name

    def show_error(message):

        def display():

            if window.winfo_exists():
                messagebox.showerror(
                    "خطا",
                    message,
                    parent=window,
                )

        try:
            window.after(0, display)
        except Exception:
            pass

    # ==================================================
    # Open Local File
    # ==================================================

    def open_local_file(path):

        try:
            if not path.is_file():
                raise FileNotFoundError("فایل پیدا نشد.")

            parent.engine.open_document(str(path))

        except Exception as error:
            show_error(f"امکان باز کردن فایل وجود ندارد:\n{error}")

    # ==================================================
    # Download File
    # ==================================================

    def download_file(file_name, document_id, version, state):

        temp_path = None

        try:
            local_path = get_local_path(file_name, document_id)

            local_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            file_url = f"{FILES_URL}" f"{quote(str(file_name).lstrip('/'), safe='/')}"

            response = requests.get(
                file_url,
                stream=True,
                timeout=(20, 180),
            )

            response.raise_for_status()

            content_type = response.headers.get(
                "Content-Type",
                "",
            ).lower()

            if "text/html" in content_type or "application/json" in content_type:
                raise ValueError("سرور به‌جای فایل، پاسخ دیگری برگرداند.")

            temp_path = local_path.with_name(local_path.name + ".part")

            with open(temp_path, "wb") as file:
                for chunk in response.iter_content(chunk_size=1024 * 64):
                    if chunk:
                        file.write(chunk)

            if not temp_path.exists() or temp_path.stat().st_size == 0:
                raise ValueError("فایل دانلودشده خالی است.")

            if local_path.is_file():  # ویرایش‌های محلی از بین نرود
                os.replace(local_path, backup_path(local_path))

            os.replace(temp_path, local_path)
            write_version(local_path, version)

            window.after(
                0,
                lambda: open_local_file(local_path) if window.winfo_exists() else None,
            )
        except PermissionError as error:
            show_error(str(error))

        except Exception as error:
            show_error(f"دانلود فایل ناموفق بود:\n{error}")

        finally:

            if temp_path and temp_path.exists():
                try:
                    temp_path.unlink()
                except OSError:
                    pass

            state["busy"] = False

    # ==================================================
    # Get Document Information
    # ==================================================

    def fetch_document(article, state):

        document_id = article.get("id")

        if not document_id:
            show_error("شناسه مقاله معتبر نیست.")
            return

        if state["busy"]:
            return

        state["busy"] = True

        def worker():

            try:
                response = parent.api_request(
                    "GET",
                    f"{DOCUMENT_API}/{document_id}",
                    timeout=30,
                )

                if response.status_code == 401:
                    state["busy"] = False
                    return

                response.raise_for_status()

                result = response.json()

                if str(result.get("status")) != "1":
                    raise ValueError(
                        result.get(
                            "message",
                            "اطلاعات مقاله دریافت نشد.",
                        )
                    )

                document = result.get("document") or {}

                file_name = document.get("file")

                if not file_name:
                    raise ValueError("فیلد file در اطلاعات مقاله وجود ندارد.")

                local_path = get_local_path(file_name, document_id)
                version = str(document.get("updated_at") or "")
                if not version:
                    raise ValueError("تاریخ نسخهٔ مقاله از سرور دریافت نشد.")
                def continue_open():

                    if not window.winfo_exists():
                        state["busy"] = False
                        return

                    exists = local_path.is_file()

                    if exists and read_version(local_path) == version:
                        open_local_file(local_path)
                        state["busy"] = False
                        return

                    if exists:
                        answer = ask_new_version(window)
                    else:
                        answer = messagebox.askyesno(
                            "دانلود مقاله",
                            "فایل این مقاله روی سیستم شما وجود ندارد.\n\n"
                            "آیا مایل به دانلود آن هستید؟",
                            parent=window,
                        )
                    if answer:
                        if local_path.is_file() and is_file_locked(local_path):
                            show_error(
                                "فایل در Word یا برنامهٔ دیگری باز است.\n"
                                "لطفاً آن را ببندید و دوباره تلاش کنید."
                            )
                            state["busy"] = False
                            return

                        threading.Thread(
                            target=download_file,
                            args=(file_name, document_id, version, state),
                            daemon=True,
                        ).start()
                        return

                    if exists and answer is False:
                        open_local_file(local_path)
                    state["busy"] = False

                window.after(0, continue_open)

            except Exception as error:

                show_error(f"دریافت اطلاعات مقاله ناموفق بود:\n{error}")

                state["busy"] = False

        threading.Thread(
            target=worker,
            daemon=True,
        ).start()

    # ==================================================
    # Toggle Archive Article
    # ==================================================

    def archive_article(article, button):

        document_id = article.get("id")

        if not document_id:
            show_error("شناسه مقاله معتبر نیست.")
            return

        old_status = article["archived"]

        action = "از بایگانی خارج شود" if old_status else "بایگانی شود"

        answer = messagebox.askyesno(
            "تغییر وضعیت مقاله",
            f"آیا می‌خواهید مقاله «{article['title']}» {action}؟",
            parent=window,
        )

        if not answer:
            return

        button.configure(
            state="disabled",
            text="در حال تغییر...",
        )

        def worker():

            try:
                response = parent.api_request(
                    "POST",
                    f"{ARCHIVE_API}/{document_id}",
                    timeout=30,
                )

                if response.status_code == 401:
                    window.after(
                        0,
                        lambda: (
                            button.configure(
                                state="normal",
                                text="خروج از بایگانی" if old_status else "بایگانی",
                            )
                            if button.winfo_exists()
                            else None
                        ),
                    )
                    return

                response.raise_for_status()

                result = response.json()

                if str(result.get("status")) != "1":
                    raise ValueError(
                        result.get(
                            "message",
                            "تغییر وضعیت مقاله انجام نشد.",
                        )
                    )

                new_status = is_archived(result.get("archive"))

                def update_ui():

                    if not window.winfo_exists():
                        return

                    article["archived"] = new_status

                    update_summary()
                    render_articles(search_entry.get())

                    messagebox.showinfo(
                        "تغییر وضعیت مقاله",
                        result.get(
                            "message",
                            "وضعیت مقاله تغییر کرد.",
                        ),
                        parent=window,
                    )

                window.after(0, update_ui)

            except Exception as error:

                show_error(f"تغییر وضعیت مقاله ناموفق بود:\n{error}")

                try:
                    window.after(
                        0,
                        lambda: (
                            button.configure(
                                state="normal",
                                text=("خروج از بایگانی" if old_status else "بایگانی"),
                            )
                            if button.winfo_exists()
                            else None
                        ),
                    )
                except Exception:
                    pass

        threading.Thread(
            target=worker,
            daemon=True,
        ).start()

    # ==================================================
    # Render Articles
    # ==================================================

    def render_articles(keyword=""):

        if not window.winfo_exists():
            return

        for widget in articles_frame.winfo_children():
            widget.destroy()

        source = (
            get_current_articles()
            if current_tab["value"] == "جاری"
            else get_archived_articles()
        )

        keyword = keyword.strip().lower()

        filtered = [
            article
            for article in source
            if keyword in article["title"].lower()
            or keyword in article["authors"].lower()
        ]

        if not filtered:

            ctk.CTkLabel(
                articles_frame,
                text=f"موردی در {articles_name} برای نمایش پیدا نشد.",
                font=("Vazirmatn", 12),
                text_color=MUTED,
            ).pack(pady=45)

            return

        for article in filtered:

            card = ctk.CTkFrame(
                articles_frame,
                fg_color=CARD,
                corner_radius=12,
                border_width=1,
                border_color=LINE,
            )

            card.pack(
                fill="x",
                padx=5,
                pady=5,
            )

            click_state = {"busy": False}

            content = ctk.CTkFrame(
                card,
                fg_color="transparent",
            )

            content.pack(
                side="right",
                fill="both",
                expand=True,
                padx=16,
                pady=12,
            )

            title = ctk.CTkLabel(
                content,
                text=article["title"],
                font=("Vazirmatn", 13, "bold"),
                text_color=TEXT,
                anchor="e",
                justify="right",
                wraplength=650,
            )

            title.pack(
                anchor="e",
                fill="x",
            )

            authors = ctk.CTkLabel(
                content,
                text=f"نویسندگان: {article['authors']}",
                font=("Vazirmatn", 10),
                text_color="#93C5FD",
                anchor="e",
                justify="right",
                wraplength=650,
            )

            authors.pack(
                anchor="e",
                pady=(5, 2),
            )

            details = ctk.CTkLabel(
                content,
                text=(
                    f"کد مقاله: {article['code']}"
                    f"     |     آخرین ویرایش: {article['date']}"
                ),
                font=("Vazirmatn", 9),
                text_color="#71839F",
                anchor="e",
            )

            details.pack(
                anchor="e",
                pady=(3, 0),
            )

            # دکمه‌های عملیات
            actions_frame = ctk.CTkFrame(
                card,
                fg_color="transparent",
            )
            actions_frame.pack(
                side="left",
                padx=(12, 0),
                pady=12,
            )

            # دکمه بایگانی
            action_button = ctk.CTkButton(
                actions_frame,
                text=("خروج از بایگانی" if article["archived"] else "بایگانی"),
                width=120 if article["archived"] else 85,
                height=32,
                corner_radius=8,
                font=("Vazirmatn", 10, "bold"),
                fg_color=("#166534" if article["archived"] else "#7C2D3A"),
                hover_color=("#15803D" if article["archived"] else "#9F3547"),
                text_color="#FFFFFF",
                command=lambda a=article, b=None: None,
            )

            action_button.configure(
                command=lambda a=article, b=action_button: archive_article(
                    a,
                    b,
                )
            )

            action_button.pack(side="left")

            # کلیک روی مقاله برای باز کردن فایل

            def open_article(
                event=None,
                selected=article,
                state=click_state,
            ):
                fetch_document(selected, state)

            for widget in (card, content, title, authors, details):

                widget.bind(
                    "<Button-1>",
                    open_article,
                )

                widget.configure(
                    cursor="hand2",
                )

    def search_articles(event=None):
        render_articles(search_entry.get())

    search_entry.bind(
        "<KeyRelease>",
        search_articles,
    )

    # ==================================================
    # API
    # ==================================================

    def retry_loading():

        for widget in articles_frame.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            articles_frame,
            text=f"در حال دریافت {articles_name} از سرور...",
            font=("Vazirmatn", 12),
            text_color=MUTED,
        ).pack(pady=45)

        threading.Thread(
            target=load_articles,
            daemon=True,
        ).start()

    def show_error_page(message):

        if not window.winfo_exists():
            return

        for widget in articles_frame.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            articles_frame,
            text=message,
            font=("Vazirmatn", 11),
            text_color="#F87171",
            justify="center",
            wraplength=600,
        ).pack(pady=35)

        ctk.CTkButton(
            articles_frame,
            text="تلاش مجدد",
            width=130,
            height=36,
            corner_radius=8,
            fg_color=BLUE,
            hover_color=BLUE_HOVER,
            font=("Vazirmatn", 11),
            command=retry_loading,
        ).pack(pady=5)

    def load_articles():

        try:
            response = parent.api_request(
                "GET",
                api_url,
                timeout=30,
            )

            if response.status_code == 401:
                return

            response.raise_for_status()

            data = response.json()

            if str(data.get("status")) != "1":
                raise ValueError(
                    data.get(
                        "message",
                        "دریافت مقاله‌ها ناموفق بود.",
                    )
                )

            documents = data.get("documents") or []
            shared_documents = data.get("shares") or []

            unique_documents = {}

            for document in documents + shared_documents:

                if not isinstance(document, dict):
                    continue

                document_id = document.get("id")

                if document_id is not None:
                    unique_documents[str(document_id)] = document

            loaded_articles = [
                normalize_article(document) for document in unique_documents.values()
            ]

            loaded_articles.sort(
                key=lambda article: article["date"],
                reverse=True,
            )

            def update_ui():

                if not window.winfo_exists():
                    return

                articles.clear()
                articles.extend(loaded_articles)

                update_summary()
                render_articles(search_entry.get())

            window.after(0, update_ui)

        except requests.exceptions.Timeout:

            window.after(
                0,
                lambda: show_error_page("زمان دریافت اطلاعات از سرور به پایان رسید."),
            )

        except requests.exceptions.RequestException as error:
            msg = f"خطا در ارتباط با سرور:\n{error}"
            window.after(0, lambda m=msg: show_error_page(m))

        except (ValueError, TypeError) as error:
            msg = f"پاسخ دریافتی از سرور معتبر نیست:\n{error}"
            window.after(0, lambda m=msg: show_error_page(m))

        except Exception as error:
            msg = f"خطا در دریافت مقاله‌ها:\n{error}"
            window.after(0, lambda m=msg: show_error_page(m))

    # ==================================================
    # Start
    # ==================================================

    update_summary()

    ctk.CTkLabel(
        articles_frame,
        text=f"در حال دریافت {articles_name} از سرور...",
        font=("Vazirmatn", 12),
        text_color=MUTED,
    ).pack(pady=45)

    threading.Thread(
        target=load_articles,
        daemon=True,
    ).start()

    def close_window():
        try:
            window.grab_release()
        except Exception:
            pass

        window.destroy()

    window.protocol("WM_DELETE_WINDOW", close_window)
