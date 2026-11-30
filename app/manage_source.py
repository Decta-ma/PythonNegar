
"""مدیریت منابع Word."""

import tkinter.messagebox as messagebox


def show_management_source_menu(app):
    """باز کردن پنجره مدیریت منابع داخلی Word."""

    try:
        app.engine.ensure_ready()

        word = app.engine.word

        # Word Source Manager dialog
        dialog = word.Dialogs(1920)
        dialog.Show()

    except Exception as exc:
        messagebox.showerror(
            "مدیریت منابع",
            f"خطا هنگام باز کردن پنجره مدیریت منابع:\n{exc}",
            parent=app,
        )
