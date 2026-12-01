"""منطق پنجره درج منبع."""

import tkinter.messagebox as messagebox

from .ui_components.citation_dialog import CitationDialog


def show_citation_dialog(app, anchor=None):
    """نمایش پنجره درج منبع."""

    try:
        app.engine.ensure_ready()

        sources = app.engine.get_citation_sources()

        if not sources:
            messagebox.showwarning(
                "درج منبع",
                "هیچ منبعی در سند فعلی وجود ندارد.\n\n"
                "ابتدا از بخش «مدیریت منابع» یک منبع اضافه کنید.",
                parent=app,
            )
            return

        CitationDialog(
            app=app,
            sources=sources,
        )

    except Exception as exc:
        messagebox.showerror(
            "درج منبع",
            f"خطا هنگام باز کردن پنجره درج منبع:\n{exc}",
            parent=app,
        )
