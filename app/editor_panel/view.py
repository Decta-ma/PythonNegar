
import threading
import customtkinter as ctk
from ..api.constants import sardabir_url, SARDABIR_PENDING
from .. import theme
from ..api.constants import BASE_URL
from .logic import merge_documents, filter_pending

NAME = "maghalenegar"
UNIVERSITY_ID = 4
SARDABIR_APPROVED = 1
SARDABIR_REJECTED = 2
SARDABIR_PENDING = 3


def show_pending_articles(app):
    """نمایش مقاله‌های در انتظار بررسی مقاله‌نگار."""

    for widget in app.content.winfo_children():
        widget.destroy()

    page = ctk.CTkFrame(app.content, fg_color="transparent")
    page.pack(fill="both", expand=True, padx=18, pady=12)

    state = {
        "items": [],
        "loading": False,
    }

    # عنوان صفحه
    ctk.CTkLabel(
        page,
        text="مقاله‌های در انتظار بررسی",
        font=ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=17,
            weight="bold",
        ),
        text_color=theme.PRIMARY,
    ).pack(anchor="e", pady=(4, 2))

    ctk.CTkLabel(
        page,
        text="مقاله‌های ارسال‌شده برای بررسی سردبیر مقاله‌نگار",
        font=ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=10,
        ),
        text_color=theme.MUTED_LIGHT,
    ).pack(anchor="e", pady=(0, 12))

    # نوار جست‌وجو و بروزرسانی
    toolbar = ctk.CTkFrame(
        page,
        fg_color="transparent",
    )
    toolbar.pack(fill="x", pady=(0, 8))

    search_entry = ctk.CTkEntry(
        toolbar,
        placeholder_text="جست‌وجو در عنوان یا نویسنده...",
        height=36,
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

    # فهرست اسکرول‌شونده
    articles_frame = ctk.CTkScrollableFrame(
        page,
        fg_color="transparent",
    )
    articles_frame.pack(fill="both", expand=True)

    def clear_articles():
        for widget in articles_frame.winfo_children():
            widget.destroy()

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

            ctk.CTkLabel(
                article_card,
                text=item.get("title") or "بدون عنوان",
                font=ctk.CTkFont(
                    family=theme.FONT_FAMILY,
                    size=13,
                    weight="bold",
                ),
                text_color=theme.TEXT_LIGHT,
                anchor="e",
                justify="right",
                wraplength=600,
            ).pack(
                fill="x",
                padx=12,
                pady=(12, 5),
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

            source = (
                "مقاله شخصی"
                if item.get("source") == "own"
                else "مقاله اشتراک‌گذاری‌شده"
            )

            ctk.CTkLabel(
                article_card,
                text="شناسه: {}     تاریخ: {}     منبع: {}".format(
                    item.get("id", "-"),
                    item.get("date", "نامشخص"),
                    source,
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
                pady=(4, 12),
            )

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
        ).pack(pady=25)

    def load_articles():
        if state["loading"]:
            return

        state["loading"] = True
        refresh_button.configure(state="disabled")

        show_message("در حال دریافت مقاله‌ها...")

        def worker():
            try:
                api_url = sardabir_url("article", UNIVERSITY_ID, SARDABIR_PENDING),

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

                documents = merge_documents(data)
                pending = filter_pending(documents)

                def on_success():
                    if not page.winfo_exists():
                        return

                    state["items"] = pending
                    state["loading"] = False
                    refresh_button.configure(state="normal")
                    render_articles()

                app.after(0, on_success)

            except Exception as exc:
                error_message = str(exc)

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


def show_pending_shares(app):
    """نمایش درخواست‌وای اشتراک در انتظار."""

    for widget in app.content.winfo_children():
        widget.destroy()

    page = ctk.CTkFrame(app.content, fg_color="transparent")
    page.pack(fill="both", expand=True, padx=18, pady=12)

    state = {
        "items": [],
        "loading": False,
    }

    # عنوان صفحه
    ctk.CTkLabel(
        page,
        text="درخواست‌های اشتراک در انتظار",
        font=ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=17,
            weight="bold",
        ),
        text_color=theme.PRIMARY,
    ).pack(anchor="e", pady=(4, 2))

    ctk.CTkLabel(
        page,
        text="درخواست‌های اشتراک‌گذاری مقاله برای تصمیم‌گیری",
        font=ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=10,
        ),
        text_color=theme.MUTED_LIGHT,
    ).pack(anchor="e", pady=(0, 12))

    # نوار جست‌وجو و بروزرسانی
    toolbar = ctk.CTkFrame(
        page,
        fg_color="transparent",
    )
    toolbar.pack(fill="x", pady=(0, 8))

    search_entry = ctk.CTkEntry(
        toolbar,
        placeholder_text="جست‌وجو در عنوان...",
        height=36,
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

    # فهرست اسکرول‌شونده
    shares_frame = ctk.CTkScrollableFrame(
        page,
        fg_color="transparent",
    )
    shares_frame.pack(fill="both", expand=True)

    def clear_shares():
        for widget in shares_frame.winfo_children():
            widget.destroy()

    def render_shares():
        clear_shares()

        query = search_entry.get().strip().lower()

        items = state["items"]

        if query:
            items = [
                item for item in items
                if query in str(item.get("title", "")).lower()
                or query in str(item.get("id", "")).lower()
            ]

        count_label.configure(
            text="تعداد درخواست‌ها: {}".format(len(items))
        )

        if not items:
            ctk.CTkLabel(
                shares_frame,
                text="درخواستی برای نمایش وجود ندارد.",
                font=ctk.CTkFont(
                    family=theme.FONT_FAMILY,
                    size=12,
                ),
                text_color=theme.MUTED_LIGHT,
            ).pack(pady=30)
            return

        for item in items:
            share_card = ctk.CTkFrame(
                shares_frame,
                fg_color=theme.WHITE,
                border_width=1,
                border_color=theme.CARD_BORDER,
                corner_radius=12,
            )
            share_card.pack(
                fill="x",
                pady=5,
                padx=2,
            )

            # محتوای سمت راست
            content_frame = ctk.CTkFrame(
                share_card,
                fg_color="transparent",
            )
            content_frame.pack(
                side="right",
                fill="both",
                expand=True,
                padx=12,
                pady=12,
            )

            ctk.CTkLabel(
                content_frame,
                text=item.get("title") or "بدون عنوان",
                font=ctk.CTkFont(
                    family=theme.FONT_FAMILY,
                    size=13,
                    weight="bold",
                ),
                text_color=theme.TEXT_LIGHT,
                anchor="e",
                justify="right",
                wraplength=500,
            ).pack(
                fill="x",
                pady=(0, 5),
            )

            ctk.CTkLabel(
                content_frame,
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
            ).pack(
                fill="x",
                pady=3,
            )

            role_map = {
                "استاد راهنما": "استاد راهنما",
                "استاد مشاور": "استاد مشاور",
                "سردبیر": "سردبیر",
                "داور": "داور",
            }
            role_text = role_map.get(
                item.get("role", ""),
                item.get("role", "نامشخص"),
            )

            ctk.CTkLabel(
                content_frame,
                text="شناسه مقاله: {}     نقش: {}     درخواست‌دهنده: {}".format(
                    item.get("document_id", "-"),
                    role_text,
                    item.get("requester_name", "نامشخص"),
                ),
                font=ctk.CTkFont(
                    family=theme.FONT_FAMILY,
                    size=9,
                ),
                text_color=theme.MUTED_LIGHT,
                anchor="e",
            ).pack(
                fill="x",
                pady=(4, 0),
            )

            # دکمه‌ها
            actions_frame = ctk.CTkFrame(
                share_card,
                fg_color="transparent",
            )
            actions_frame.pack(
                side="left",
                padx=(0, 12),
                pady=12,
            )

            def handle_accept(share_item, accept_btn, reject_btn):
                share_id = share_item.get("id")
                if not share_id:
                    return

                accept_btn.configure(state="disabled", text="در حال قبول...")
                reject_btn.configure(state="disabled")

                def worker():
                    try:
                        response = app.accept_share(share_id, accept=True)

                        if response.status_code == 401:
                            return

                        data = response.json()
                        status = str(data.get("status"))
                        message = data.get("message", "درخواست قبول شد.")

                        def on_success():
                            if not page.winfo_exists():
                                return
                            # حذف از لیست
                            state["items"] = [
                                i for i in state["items"]
                                if i.get("id") != share_id
                            ]
                            render_shares()

                        def on_error():
                            if not page.winfo_exists():
                                return
                            accept_btn.configure(state="normal", text="قبول")
                            reject_btn.configure(state="normal")
                            # TODO: show error message

                        if status == "1":
                            app.after(0, on_success)
                        else:
                            app.after(0, on_error)

                    except Exception:
                        def on_exception():
                            if not page.winfo_exists():
                                return
                            accept_btn.configure(state="normal", text="قبول")
                            reject_btn.configure(state="normal")
                        try:
                            app.after(0, on_exception)
                        except RuntimeError:
                            pass

                threading.Thread(target=worker, daemon=True).start()

            def handle_reject(share_item, accept_btn, reject_btn):
                share_id = share_item.get("id")
                if not share_id:
                    return

                reject_btn.configure(state="disabled", text="در حال رد...")
                accept_btn.configure(state="disabled")

                def worker():
                    try:
                        response = app.accept_share(share_id, accept=False)

                        if response.status_code == 401:
                            return

                        data = response.json()
                        status = str(data.get("status"))
                        message = data.get("message", "درخواست رد شد.")

                        def on_success():
                            if not page.winfo_exists():
                                return
                            # حذف از لیست
                            state["items"] = [
                                i for i in state["items"]
                                if i.get("id") != share_id
                            ]
                            render_shares()

                        def on_error():
                            if not page.winfo_exists():
                                return
                            reject_btn.configure(state="normal", text="رد")
                            accept_btn.configure(state="normal")
                            # TODO: show error message

                        if status == "1":
                            app.after(0, on_success)
                        else:
                            app.after(0, on_error)

                    except Exception:
                        def on_exception():
                            if not page.winfo_exists():
                                return
                            reject_btn.configure(state="normal", text="رد")
                            accept_btn.configure(state="normal")
                        try:
                            app.after(0, on_exception)
                        except RuntimeError:
                            pass

                threading.Thread(target=worker, daemon=True).start()

            accept_btn = ctk.CTkButton(
                actions_frame,
                text="قبول",
                width=70,
                height=32,
                corner_radius=8,
                font=("Vazirmatn", 10, "bold"),
                fg_color="#16A34A",
                hover_color="#15803D",
                text_color="#FFFFFF",
            )
            accept_btn.pack(side="top", pady=(0, 6))

            reject_btn = ctk.CTkButton(
                actions_frame,
                text="رد",
                width=70,
                height=32,
                corner_radius=8,
                font=("Vazirmatn", 10, "bold"),
                fg_color="#DC2626",
                hover_color="#B91C1C",
                text_color="#FFFFFF",
            )
            reject_btn.pack(side="top")

            accept_btn.configure(
                command=lambda i=item, a=accept_btn, r=reject_btn: handle_accept(i, a, r)
            )
            reject_btn.configure(
                command=lambda i=item, a=accept_btn, r=reject_btn: handle_reject(i, a, r)
            )

    def show_message(message):
        clear_shares()

        count_label.configure(text="")

        ctk.CTkLabel(
            shares_frame,
            text=message,
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=11,
            ),
            text_color=theme.MUTED_LIGHT,
            wraplength=500,
        ).pack(pady=25)

    def load_shares():
        if state["loading"]:
            return

        state["loading"] = True
        refresh_button.configure(state="disabled")

        show_message("در حال دریافت درخواست‌ها...")

        def worker():
            try:
                api_url = "{}/get-data/article/shares/pending".format(
                    BASE_URL,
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
                            "دریافت درخواست‌ها ناموفق بود.",
                        )
                    )

                shares = data.get("shares", [])

                def on_success():
                    if not page.winfo_exists():
                        return

                    state["items"] = shares
                    state["loading"] = False
                    refresh_button.configure(state="normal")
                    render_shares()

                app.after(0, on_success)

            except Exception as exc:
                error_message = str(exc)

                def on_error():
                    if not page.winfo_exists():
                        return

                    state["loading"] = False
                    refresh_button.configure(state="normal")

                    show_message(
                        "خطا در دریافت درخواست‌ها:\n{}".format(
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

    refresh_button.configure(command=load_shares)

    search_entry.bind(
        "<KeyRelease>",
        lambda event: render_shares(),
    )

    load_shares()
