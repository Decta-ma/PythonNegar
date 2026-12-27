
import os
import threading
from pathlib import Path
from urllib.parse import quote

import requests
import customtkinter as ctk
from tkinter import messagebox

from .. import theme
from ..api.constants import BASE_URL
from .logic import parse_sardabir_documents


UNIVERSITY_ID = 4

DOCUMENT_API = "https://shivanegar.ir/api/get-document"
FILES_URL = "https://shivanegar.ir/"
SAVE_DIR = (
    Path(os.getenv("LOCALAPPDATA", str(Path.home())))
    / "PyNegar"
    / "Articles"
)


def show_pending_articles(app):
    show_article_list(
        app,
        status_id=3,
        page_title="مقاله‌های در انتظار بررسی",
        allow_decision=True,
    )


def show_pending_accept(app):
    show_article_list(
        app,
        status_id=1,
        page_title="مقاله‌های تأییدشده",
        allow_decision=False,
    )


def show_pending_reject(app):
    show_article_list(
        app,
        status_id=2,
        page_title="مقاله‌های ردشده",
        allow_decision=False,
    )


def show_article_list(app, status_id, page_title, allow_decision=False):
    """نمایش فهرست مقاله‌های سردبیر."""

    for widget in app.content.winfo_children():
        widget.destroy()

    page = ctk.CTkFrame(
        app.content,
        fg_color="transparent",
    )
    page.pack(
        fill="both",
        expand=True,
        padx=18,
        pady=12,
    )

    state = {
        "items": [],
        "loading": False,
    }

    ctk.CTkLabel(
        page,
        text=page_title,
        font=ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=17,
            weight="bold",
        ),
        text_color=theme.PRIMARY,
    ).pack(anchor="e", pady=(4, 2))

    ctk.CTkLabel(
        page,
        text="مدیریت مقاله‌های مقاله‌نگار",
        font=ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=10,
        ),
        text_color=theme.MUTED_LIGHT,
    ).pack(anchor="e", pady=(0, 12))

    toolbar = ctk.CTkFrame(
        page,
        fg_color="transparent",
    )
    toolbar.pack(fill="x", pady=(0, 8))

    search_entry = ctk.CTkEntry(
        toolbar,
        placeholder_text="جست‌وجو در عنوان، نویسنده یا شناسه...",
        height=36,
        justify="right",
    )
    search_entry.pack(
        side="right",
        fill="x",
        expand=True,
        padx=(0, 8),
    )

    refresh_button = ctk.CTkButton(
        toolbar,
        text="بروزرسانی",
        width=90,
        height=36,
        fg_color=theme.PRIMARY,
        hover_color=theme.PRIMARY_HOVER,
    )
    refresh_button.pack(side="left")

    count_label = ctk.CTkLabel(
        page,
        text="",
        font=ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=10,
        ),
        text_color=theme.MUTED_LIGHT,
    )
    count_label.pack(anchor="e", pady=(0, 6))

    articles_frame = ctk.CTkScrollableFrame(
        page,
        fg_color="transparent",
    )
    articles_frame.pack(fill="both", expand=True)

    def clear_articles():
        for widget in articles_frame.winfo_children():
            widget.destroy()

    def show_message(message):
        clear_articles()
        count_label.configure(text="")

        ctk.CTkLabel(
            articles_frame,
            text=message,
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=11,
            ),
            text_color=theme.MUTED_LIGHT,
            wraplength=500,
            justify="center",
        ).pack(pady=25)

    def open_article(item):
        document_id = item.get("id")

        if not document_id:
            messagebox.showerror(
                "خطا",
                "شناسه مقاله معتبر نیست.",
                parent=app,
            )
            return

        def worker():
            try:
                response = app.api_request(
                    "GET",
                    "{}/{}".format(DOCUMENT_API, document_id),
                    timeout=30,
                )

                if response.status_code == 401:
                    return

                response.raise_for_status()
                result = response.json()

                if str(result.get("status")) != "1":
                    raise ValueError(
                        result.get(
                            "message",
                            "دریافت اطلاعات مقاله ناموفق بود.",
                        )
                    )

                document = result.get("document") or {}
                file_name = document.get("file")

                if not file_name:
                    raise ValueError(
                        "مسیر فایل مقاله در پاسخ سرور وجود ندارد."
                    )

                file_url = FILES_URL + quote(
                    str(file_name).lstrip("/"),
                    safe="/",
                )

                file_response = requests.get(
                    file_url,
                    stream=True,
                    timeout=(20, 180),
                )
                file_response.raise_for_status()

                content_type = file_response.headers.get(
                    "Content-Type",
                    "",
                ).lower()

                if "text/html" in content_type or "application/json" in content_type:
                    raise ValueError(
                        "سرور به‌جای فایل مقاله، پاسخ متنی ارسال کرد."
                    )

                folder = SAVE_DIR / str(document_id)
                folder.mkdir(parents=True, exist_ok=True)

                filename = Path(str(file_name)).name
                if not filename:
                    filename = "article_{}.docx".format(document_id)

                local_path = folder / filename
                temporary_path = local_path.with_name(
                    local_path.name + ".download"
                )

                with open(temporary_path, "wb") as output:
                    for chunk in file_response.iter_content(
                        chunk_size=1024 * 128
                    ):
                        if chunk:
                            output.write(chunk)

                file_response.close()

                if local_path.exists():
                    backup = local_path.with_name(
                        local_path.name + ".previous"
                    )
                    if backup.exists():
                        backup.unlink()
                    local_path.replace(backup)

                temporary_path.replace(local_path)

                def finish():
                    if not page.winfo_exists():
                        return
                    try:
                        app.engine.open_document(str(local_path))
                    except Exception as error:
                        messagebox.showerror(
                            "خطا",
                            "باز کردن فایل مقاله ناموفق بود:\n{}".format(error),
                            parent=app,
                        )

                app.after(0, finish)

            except Exception as error:
                message = str(error)

                try:
                    app.after(
                        0,
                        lambda: messagebox.showerror(
                            "خطا",
                            "دریافت یا باز کردن مقاله ناموفق بود:\n{}".format(
                                message
                            ),
                            parent=app,
                        ) if page.winfo_exists() else None,
                    )
                except RuntimeError:
                    pass

        threading.Thread(
            target=worker,
            daemon=True,
        ).start()

    def change_article_status(item, new_status, accept_button, reject_button):
        document_id = item.get("id")

        if not document_id:
            messagebox.showerror(
                "خطا",
                "شناسه مقاله معتبر نیست.",
                parent=app,
            )
            return

        accept_button.configure(state="disabled")
        reject_button.configure(state="disabled")

        def worker():
            try:
                url = "{}/document-confirmation/{}".format(
                    BASE_URL,
                    document_id,
                )

                response = app.api_request(
                    "POST",
                    url,
                    json={"status": new_status},
                    timeout=30,
                )

                if response.status_code == 401:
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

                def on_success():
                    if not page.winfo_exists():
                        return

                    state["items"] = [
                        article
                        for article in state["items"]
                        if str(article.get("id")) != str(document_id)
                    ]

                    render_articles()

                    messagebox.showinfo(
                        "انجام شد",
                        (
                            "مقاله با موفقیت تأیید شد."
                            if new_status == 1
                            else "مقاله با موفقیت رد شد."
                        ),
                        parent=app,
                    )

                app.after(0, on_success)

            except Exception as error:
                error_message = str(error)

                def on_error():
                    if not page.winfo_exists():
                        return

                    accept_button.configure(state="normal")
                    reject_button.configure(state="normal")

                    messagebox.showerror(
                        "خطا",
                        "تغییر وضعیت مقاله ناموفق بود:\n{}".format(
                            error_message
                        ),
                        parent=app,
                    )

                try:
                    app.after(0, on_error)
                except RuntimeError:
                    pass

        threading.Thread(
            target=worker,
            daemon=True,
        ).start()

    def render_articles():
        clear_articles()

        query = search_entry.get().strip().lower()
        items = state["items"]

        if query:
            items = [
                item for item in items
                if query in str(item.get("title", "")).lower()
                or query in str(item.get("authors", "")).lower()
                or query in str(item.get("id", "")).lower()
            ]

        count_label.configure(
            text="تعداد مقاله‌ها: {}".format(len(items))
        )

        if not items:
            ctk.CTkLabel(
                articles_frame,
                text="مقاله‌ای برای نمایش وجود ندارد.",
                font=ctk.CTkFont(
                    family=theme.FONT_FAMILY,
                    size=12,
                ),
                text_color=theme.MUTED_LIGHT,
            ).pack(pady=30)
            return

        for item in items:
            article_card = ctk.CTkFrame(
                articles_frame,
                fg_color=theme.WHITE,
                border_width=1,
                border_color=theme.CARD_BORDER,
                corner_radius=12,
            )
            article_card.pack(
                fill="x",
                pady=5,
                padx=2,
            )

            title_button = ctk.CTkButton(
                article_card,
                text=item.get("title") or "بدون عنوان",
                font=ctk.CTkFont(
                    family=theme.FONT_FAMILY,
                    size=13,
                    weight="bold",
                ),
                text_color=theme.PRIMARY,
                fg_color="transparent",
                hover_color=theme.GRAY_LIGHT,
                anchor="e",
                height=36,
                command=lambda selected=item: open_article(selected),
            )
            title_button.pack(
                fill="x",
                padx=8,
                pady=(8, 2),
            )

            ctk.CTkLabel(
                article_card,
                text="نویسندگان: {}".format(
                    item.get("authors") or "نامشخص"
                ),
                font=ctk.CTkFont(
                    family=theme.FONT_FAMILY,
                    size=10,
                ),
                text_color=theme.MUTED_LIGHT,
                anchor="e",
                justify="right",
                wraplength=600,
            ).pack(
                fill="x",
                padx=12,
                pady=3,
            )

            ctk.CTkLabel(
                article_card,
                text="شناسه: {}     تاریخ: {}".format(
                    item.get("id", "-"),
                    item.get("date", "نامشخص"),
                ),
                font=ctk.CTkFont(
                    family=theme.FONT_FAMILY,
                    size=9,
                ),
                text_color=theme.MUTED_LIGHT,
                anchor="e",
            ).pack(
                fill="x",
                padx=12,
                pady=(4, 8),
            )

            if allow_decision:
                actions_frame = ctk.CTkFrame(
                    article_card,
                    fg_color="transparent",
                )
                actions_frame.pack(
                    fill="x",
                    padx=12,
                    pady=(0, 12),
                )

                accept_button = ctk.CTkButton(
                    actions_frame,
                    text="تأیید مقاله",
                    width=105,
                    height=32,
                    fg_color="#16A36A",
                    hover_color="#128653",
                    command=lambda: None,
                )
                accept_button.pack(side="left", padx=(0, 6))

                reject_button = ctk.CTkButton(
                    actions_frame,
                    text="رد مقاله",
                    width=90,
                    height=32,
                    fg_color="#DC4242",
                    hover_color="#B83232",
                    command=lambda: None,
                )
                reject_button.pack(side="left")

                accept_button.configure(
                    command=lambda selected=item,
                    accept=accept_button,
                    reject=reject_button: change_article_status(
                        selected,
                        1,
                        accept,
                        reject,
                    )
                )

                reject_button.configure(
                    command=lambda selected=item,
                    accept=accept_button,
                    reject=reject_button: change_article_status(
                        selected,
                        2,
                        accept,
                        reject,
                    )
                )

    def load_articles():
        if state["loading"]:
            return

        state["loading"] = True
        refresh_button.configure(state="disabled")
        show_message("در حال دریافت مقاله‌ها...")

        def worker():
            try:
                api_url = (
                    "{}/get-data/maghalenegar/{}/sardabir/{}".format(
                        BASE_URL,
                        UNIVERSITY_ID,
                        status_id,
                    )
                )

                response = app.api_request(
                    "GET",
                    api_url,
                    timeout=30,
                )

                if response.status_code == 401:
                    return

                response.raise_for_status()
                data = response.json()

                if not isinstance(data, dict):
                    raise ValueError("پاسخ سرور معتبر نیست.")

                if str(data.get("status")) != "1":
                    raise ValueError(
                        data.get(
                            "message",
                            "دریافت مقاله‌ها ناموفق بود.",
                        )
                    )

                articles = parse_sardabir_documents(data)

                def on_success():
                    if not page.winfo_exists():
                        return

                    state["items"] = articles
                    state["loading"] = False
                    refresh_button.configure(state="normal")
                    render_articles()

                app.after(0, on_success)

            except Exception as error:
                error_message = str(error)

                def on_error():
                    if not page.winfo_exists():
                        return

                    state["loading"] = False
                    refresh_button.configure(state="normal")

                    show_message(
                        "خطا در دریافت مقاله‌ها:\n{}".format(
                            error_message
                        )
                    )

                try:
                    app.after(0, on_error)
                except RuntimeError:
                    pass

        threading.Thread(
            target=worker,
            daemon=True,
        ).start()

    refresh_button.configure(command=load_articles)

    search_entry.bind(
        "<KeyRelease>",
        lambda event: render_articles(),
    )

    load_articles()
