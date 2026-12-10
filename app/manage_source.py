"""مدیریت منابع Word."""

import threading
import pythoncom
import win32com.client
import tkinter.messagebox as messagebox


def show_management_source_menu(app):
    """باز کردن پنجره مدیریت منابع داخلی Word."""

    try:
        app.engine.ensure_ready()

    except Exception as exc:
        messagebox.showerror(
            "مدیریت منابع",
            f"خطا هنگام اتصال به Word:\n{exc}",
            parent=app,
        )
        return

    def open_source_manager():
        pythoncom.CoInitialize()

        try:
            # اتصال به نمونه فعال Word در این Thread
            word = win32com.client.GetActiveObject("Word.Application")

            # باز کردن پنجره مدیریت منابع
            dialog = word.Dialogs(1920)
            dialog.Show()

        except Exception as exc:
            error_message = str(exc)

            app.after(
                0,
                lambda error=error_message: messagebox.showerror(
                    "مدیریت منابع",
                    f"خطا هنگام باز کردن پنجره مدیریت منابع:\n{error}",
                    parent=app,
                ),
            )

        finally:
            pythoncom.CoUninitialize()

    threading.Thread(
        target=open_source_manager,
        daemon=True,
    ).start()
