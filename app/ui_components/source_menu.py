"""منوی افزودن منبع."""

import tkinter.messagebox as messagebox
import customtkinter as ctk

from ..glass_dropdown import GlassDropdown
from ..ui_components.import_source_dialog import ImportSourceDialog


def show_add_source_menu(app, anchor):
    """نمایش منوی کشویی افزودن منبع."""

    items = [
        ("افزودن دستی", None),
        ("ورود خودکار", None),
    ]

    def handle_selection(path):
        selected_item = path[0]

        if selected_item == "افزودن دستی":
            add_source_manually(app)

        elif selected_item == "ورود خودکار":
            import_sources_automatically(app)

    if hasattr(app, "source_dropdown"):
        current_dropdown = app.source_dropdown

        if current_dropdown and current_dropdown.is_open:
            return

    app.source_dropdown = GlassDropdown(
    master=app,
    anchor=anchor,
    items=items,
    on_select=handle_selection,
    scale=ctk.ScalingTracker.get_window_scaling(app),
   )

    app.source_dropdown.open()


def add_source_manually(app):
    """باز کردن پنجره افزودن دستی منبع در Word."""

    try:
        app.engine.ensure_ready()

        word = app.engine.word

        # Word Create Source dialog
        dialog = word.Dialogs(1922)
        dialog.Show()

    except Exception as exc:
        messagebox.showerror(
            "افزودن منبع",
            f"خطا هنگام باز کردن پنجره افزودن منبع:\n{exc}",
            parent=app,
        )


def import_sources_automatically(app):
    """نمایش پنجره انتخاب فایل منابع."""

    ImportSourceDialog(
        parent=app,
        on_import=lambda file_path: _import_sources(app, file_path),
    )


def _import_sources(app, file_path):
    """وارد کردن فایل منابع انتخاب‌شده به Master List ورد."""

    try:
        app.engine.ensure_ready()

        word = app.engine.word

        # بارگذاری فایل Sources.xml در Master List ورد.
        word.LoadMasterList(file_path)

        messagebox.showinfo(
            "وارد کردن منابع",
            "منابع با موفقیت وارد Word شدند.",
            parent=app,
        )

    except Exception as exc:
        messagebox.showerror(
            "وارد کردن منابع",
            f"خطا هنگام وارد کردن منابع:\n{exc}",
            parent=app,
        )