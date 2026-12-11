"""ذخیره مقاله‌ی ساخته‌شده روی سرور، در پس‌زمینه."""

import logging
import threading
import tkinter as tk
from tkinter import messagebox

import requests

from ..api.client import save_document
from .config_builder import build_config
from ..shared.doc_variables import set_doc_variable
from .wizard import build_article_info

log = logging.getLogger(__name__)

SERVER_ID_VARIABLE = "_variable_server_DocumentID"  # همان نام در C#


def run_in_ui(app, fn):
    """از thread پس‌زمینه، fn را روی thread اصلی tkinter اجرا می‌کند."""
    try:
        app.after(0, fn)
    except (RuntimeError, tk.TclError):
        pass  # برنامه بسته شده است


def upload_article(app, tab, form, file_path, doc):
    """سند ساخته‌شده را با کانفیگ به سرور می‌فرستد، بدون قفل شدن پنجره."""
    info = build_article_info(form)
    name = info.title_en or info.title_fa
    config = build_config(info, name)

    def on_success(result):
        try:
            set_doc_variable(doc, SERVER_ID_VARIABLE, result.get("id"))
            doc.Save()
        except Exception as exc:
            log.warning("ثبت شناسهٔ سرور در سند نشد: %s", exc)
            messagebox.showwarning(
                "ذخیره روی سرور",
                "مقاله روی سرور ذخیره شد، ولی شناسهٔ آن در سند ثبت نشد.",
                parent=app,
            )
            return
        messagebox.showinfo(
            "ذخیره روی سرور", "مقاله روی سرور هم ذخیره شد.", parent=app
        )

    def on_failure(message):
        messagebox.showwarning(
            "ذخیره روی سرور",
            f"مقاله ساخته شد، ولی روی سرور ذخیره نشد:\n{message}",
            parent=app,
        )

    def work():
        try:
            result = save_document(app, tab, file_path, config, name=name)
        except requests.exceptions.RequestException:
            message = "اتصال به سرور برقرار نشد."
        except RuntimeError as exc:
            message = str(exc)
        except OSError as exc:
            message = f"فایل سند خوانده نشد: {exc}"
        except Exception as exc:
            log.exception("خطای ناشناخته در ذخیره روی سرور")
            message = f"خطای ناشناخته: {exc}"
        else:
            run_in_ui(app, lambda: on_success(result))
            return
        run_in_ui(app, lambda: on_failure(message))

    threading.Thread(target=work, daemon=True).start()