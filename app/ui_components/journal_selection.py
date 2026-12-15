"""رابط انتخاب نشریه و ساخت مقاله بر اساس قالب آن."""

import re
import uuid
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from .. import theme
from ..journals.manager import get_journals
from ..journals.template_builder import build_template
from ..article.wizard import create_article
from ..article.server_save import upload_article
from ..utils import get_category_path


def show_journal_selection(app, tab):
    """فهرست نشریه‌ها را داخل محتوای پنجره اصلی نشان می‌دهد."""

    for widget in app.content.winfo_children():
        widget.destroy()

    ctk.CTkLabel(
        app.content,
        text="انتخاب نشریه برای نوشتن مقاله",
        font=ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=15,
            weight="bold",
        ),
        text_color=theme.PRIMARY,
    ).pack(anchor="e", padx=20, pady=(18, 6))

    try:
        journals = get_journals()
    except Exception as exc:
        messagebox.showerror(
            "خطا در بارگذاری نشریه‌ها",
            str(exc),
            parent=app,
        )
        return

    if not journals:
        ctk.CTkLabel(
            app.content,
            text="هیچ نشریه‌ای ثبت نشده است.",
            text_color=theme.MUTED_LIGHT,
            font=ctk.CTkFont(family=theme.FONT_FAMILY),
        ).pack(pady=30)
        return

    list_frame = ctk.CTkScrollableFrame(
        app.content,
        fg_color="transparent",
        corner_radius=10,
    )
    list_frame.pack(
        fill="both",
        expand=True,
        padx=2,
        pady=(4, 14),
    )

    for journal in journals:
        card = ctk.CTkFrame(
            list_frame,
            fg_color=theme.GRAY_LIGHT,
            corner_radius=12,
            border_width=1,
            border_color=theme.CARD_BORDER,
        )
        card.pack(fill="x", padx=0, pady=6)


        journal_name = str(journal.get("name", ""))
        is_persian = bool(re.search(r"[\u0600-\u06FF]", journal_name))

        
        title_label = ctk.CTkLabel(
            card,
            text=journal_name,
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=12,
                weight="bold",
            ),
            text_color=theme.TEXT_LIGHT,
            justify="right" if is_persian else "left",
            anchor="e" if is_persian else "w",
            wraplength=400,
        )
        title_label.pack(
            fill="x",
            padx=10,
            pady=(12, 8),
        )

        def update_title_wrap(event, label=title_label):
            available_width = event.width - 30

            if available_width > 0:
                label.configure(wraplength=available_width)

        card.bind("<Configure>", update_title_wrap)

        ctk.CTkButton(
            card,
            text="نوشتن مقاله با این نشریه",
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=12,
            ),
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            command=lambda item=journal: create_journal_article(
                app,
                tab,
                item,
            ),
        ).pack(
            anchor="center",
            padx=12,
            pady=(4, 12),
        )


def create_journal_article(app, tab, journal):
    """نمایش فرم اطلاعات مقاله."""

    from .article_form import show_article_form

    show_article_form(
        app,
        journal,
        on_submit=lambda form: build_article_document(
            app,
            tab,
            journal,
            form,
        ),
        tab=tab,
    )


def safe_filename(text, fallback="Article", max_len=80):
    """عنوان مقاله را به اسم فایل مجاز ویندوز تبدیل می‌کند."""

    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", text)
    name = re.sub(r"\s+", " ", name).strip(" .")

    return name[:max_len].strip(" .") or fallback


def build_article_document(app, tab, journal, form):
    """سند Word را از قالب نشریه می‌سازد و با اطلاعات فرم پر می‌کند."""

    safe_id = (
        re.sub(
            r"[^A-Za-z0-9_-]+",
            "_",
            str(journal["id"]),
        ).strip("_")
        or "journal"
    )

    default_dir = get_category_path("مقاله نگار")

    output_path = filedialog.asksaveasfilename(
        parent=app,
        title="ذخیره مقاله جدید",
        initialdir=str(default_dir),
        initialfile=f"{safe_filename(form['title_fa'], f'Article_{safe_id}')}.docx",
        defaultextension=".docx",
        filetypes=[("Word Document", "*.docx")],
    )

    if not output_path:
        return

    try:
        template_dir = (
            Path.home()
            / "Documents"
            / "PythonNegar"
            / "Templates"
        )
        template_dir.mkdir(parents=True, exist_ok=True)

        template_path = template_dir / f"{safe_id}.dotx"

        try:
            build_template(journal, template_path)

        except PermissionError:
            # اگر قالب قبلی در Word باز باشد، با نام تازه می‌سازیم.
            template_path = (
                template_dir
                / f"{safe_id}_{uuid.uuid4().hex[:8]}.dotx"
            )
            build_template(journal, template_path)

        doc_name = create_article(
            app.engine,
            form,
            output_path,
            template_path,
        )

        app.update_status(
            "مقاله ساخته و پر شد.",
            is_connected=app.engine.doc is not None,
            doc_name=doc_name,
        )

        messagebox.showinfo(
            "ساخت سند",
            f"سند مقاله با قالب «{journal['name']}» ساخته و پر شد.",
            parent=app,
        )

    except Exception as exc:
        messagebox.showerror(
            "خطا در ساخت مقاله",
            f"ساخت مقاله انجام نشد:\n{exc}",
            parent=app,
        )

    else:
        upload_article(
            app,
            tab,
            form,
            output_path,
            app.engine.doc,
        )