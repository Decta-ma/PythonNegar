
"""صفحهٔ اطلاعات سردبیر: دوره، شماره، فصل، سال و تاریخ‌ها را در سند باز می‌نویسد."""

from tkinter import messagebox

import customtkinter as ctk

from .. import theme
from ..article.editor_info import EDITOR_FIELDS, fill_editor_info

TAB = "سردبیر"


def _get_doc(app):
    """سند باز را برمی‌گرداند؛ اگر هنوز متصل نیست، به سند فعال ورد وصل می‌شود."""
    try:
        return app.engine.ensure_ready()
    except RuntimeError:
        name = app.engine.connect_to_active()
        app.update_status("اتصال به سند برقرار شد", is_connected=True, doc_name=name)
        return app.engine.ensure_ready()


def show_editor_form(app):
    """فرم اطلاعات سردبیر را جای محتوای پنجرهٔ اصلی نشان می‌دهد."""
    for widget in app.content.winfo_children():
        widget.destroy()

    ctk.CTkLabel(
        app.content,
        text="اطلاعات سردبیر",
        font=ctk.CTkFont(family=theme.FONT_FAMILY, size=17, weight="bold"),
        text_color=theme.PRIMARY,
    ).pack(anchor="e", padx=20, pady=(18, 2))

    ctk.CTkLabel(
        app.content,
        text="فقط فیلدهایی که پر می کنید در مقالهٔ باز جایگذاری می‌شوند.",
        font=ctk.CTkFont(family=theme.FONT_FAMILY, size=9),
        text_color=theme.MUTED_LIGHT,
    ).pack(anchor="e", padx=20, pady=(0, 8))

    form = ctk.CTkScrollableFrame(app.content, fg_color="transparent")
    form.pack(fill="both", expand=True, padx=18, pady=(0, 8))
    form.grid_columnconfigure((0, 1), weight=1)

    inputs = {}

    for index, (key, _tag, label) in enumerate(EDITOR_FIELDS):
        box = ctk.CTkFrame(form, fg_color="transparent")
        box.grid(row=index // 2, column=1 - index % 2, sticky="ew", padx=8, pady=6)

        ctk.CTkLabel(
            box,
            text=label,
            font=ctk.CTkFont(family=theme.FONT_FAMILY, size=12),
            text_color=theme.MUTED_LIGHT,
            anchor="e",
        ).pack(fill="x", pady=(0, 2))

        entry = ctk.CTkEntry(box, height=34)
        entry.pack(fill="x")
        inputs[key] = entry

    def submit():
        values = {key: entry.get() for key, entry in inputs.items()}

        if not any(value.strip() for value in values.values()):
            messagebox.showwarning(
                "اطلاعات سردبیر",
                "حداقل یک فیلد را پر کنید.",
                parent=app,
            )
            return

        try:
            doc = _get_doc(app)
            filled, missing = fill_editor_info(doc, values)
        except Exception as exc:
            messagebox.showerror("خطا در درج اطلاعات", str(exc), parent=app)
            return

        message = ("درج شد: " + "، ".join(filled)) if filled else "هیچ فیلدی درج نشد."

        if missing:
            message += "\nدر این سند پیدا نشد: " + "، ".join(missing)

        messagebox.showinfo("اطلاعات سردبیر", message, parent=app)

    buttons = ctk.CTkFrame(app.content, fg_color="transparent")
    buttons.pack(fill="x", padx=18, pady=(0, 14))

    ctk.CTkButton(
        buttons,
        text="درج در سند",
        command=submit,
        fg_color=theme.PRIMARY,
        hover_color=theme.PRIMARY_HOVER,
    ).pack(side="right")

    ctk.CTkButton(
        buttons,
        text="بازگشت",
        command=lambda: app.show_tab(TAB),
        fg_color="transparent",
        border_width=1,
        border_color=theme.BORDER,
        hover_color=theme.GRAY_LIGHT,
        text_color=theme.TEXT_LIGHT,
    ).pack(side="left")
