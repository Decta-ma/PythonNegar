import customtkinter as ctk
from tkinter import filedialog, messagebox
import requests
import threading
import os
import win32gui

from . import theme

API_URL = "https://shivanegar.ir/api/report"


def show_bug_report(parent):
    window = ctk.CTkToplevel(parent)
    window.title("گزارش باگ")
    window.geometry("520x480")
    window.resizable(False, False)
    window.configure(fg_color=theme.GRAY_LIGHT)
    window.transient(parent)
    window.grab_set()

    # قرارگیری مودال در مرکز پنجره Microsoft Word
    parent.update_idletasks()
    window.update_idletasks()

    window_width = 520
    window_height = 480

    try:
        word_hwnd = parent.word_hwnd

        if not word_hwnd or not win32gui.IsWindow(word_hwnd):
            raise RuntimeError("پنجره Word در دسترس نیست.")

        left, top, right, bottom = win32gui.GetWindowRect(word_hwnd)

        word_width = right - left
        word_height = bottom - top

        x = left + (word_width - window_width) // 2
        y = top + (word_height - window_height) // 2

    except Exception:
        x = parent.winfo_rootx() + (parent.winfo_width() - window_width) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - window_height) // 2

    window.geometry(f"{window_width}x{window_height}+{x}+{y}")

    selected_file = {"path": None}

    ctk.CTkLabel(
        window,
        text="گزارش باگ",
        font=ctk.CTkFont(family="Vazirmatn", size=22, weight="bold"),
        text_color=theme.TEXT_LIGHT,
    ).pack(anchor="e", padx=25, pady=(25, 5))

    ctk.CTkLabel(
        window,
        text="لطفاً مشکل پیش‌آمده را شرح دهید و مستندات آن را پیوست کنید.",
        font=ctk.CTkFont(family="Vazirmatn", size=11),
        text_color=theme.MUTED_LIGHT,
    ).pack(anchor="e", padx=25, pady=(0, 20))

    # شرح باگ
    ctk.CTkLabel(
        window,
        text="شرح مشکل *",
        font=ctk.CTkFont(family="Vazirmatn", size=12, weight="bold"),
        text_color=theme.TEXT_LIGHT,
    ).pack(anchor="e", padx=25, pady=(5, 8))

    bug_text = ctk.CTkTextbox(
        window,
        height=130,
        corner_radius=10,
        fg_color=theme.WHITE,
        border_width=1,
        border_color=theme.BORDER,
        text_color=theme.TEXT_LIGHT,
        font=ctk.CTkFont(family="Vazirmatn", size=12),
    )
    bug_text.pack(fill="x", padx=25)

    # مستندات
    ctk.CTkLabel(
        window,
        text="مستندات *",
        font=ctk.CTkFont(family="Vazirmatn", size=12, weight="bold"),
        text_color=theme.TEXT_LIGHT,
    ).pack(anchor="e", padx=25, pady=(20, 8))

    file_frame = ctk.CTkFrame(
        window,
        fg_color=theme.WHITE,
        corner_radius=10,
        border_width=1,
        border_color=theme.BORDER,
    )
    file_frame.pack(fill="x", padx=25)

    file_label = ctk.CTkLabel(
        file_frame,
        text="فایلی انتخاب نشده است",
        font=ctk.CTkFont(family="Vazirmatn", size=11),
        text_color=theme.MUTED_LIGHT,
    )
    file_label.pack(side="right", padx=12, pady=12)

    def choose_file():
        path = filedialog.askopenfilename(
            parent=window,
            title="انتخاب مستندات",
            filetypes=[
                ("تمام فایل‌ها", "*.*"),
                ("تصاویر", "*.png *.jpg *.jpeg"),
                ("PDF", "*.pdf"),
                ("فایل‌های متنی", "*.txt *.doc *.docx"),
            ],
        )

        if path:
            selected_file["path"] = path
            file_label.configure(
                text=os.path.basename(path),
                text_color=theme.SUCCESS,
            )

    ctk.CTkButton(
        file_frame,
        text="انتخاب فایل",
        width=110,
        height=34,
        corner_radius=8,
        fg_color=theme.PRIMARY,
        hover_color=theme.PRIMARY_HOVER,
        text_color=theme.WHITE,
        font=ctk.CTkFont(family="Vazirmatn", size=11),
        command=choose_file,
    ).pack(side="left", padx=10, pady=8)

    # ارسال گزارش
    def submit_report():
        description = bug_text.get("1.0", "end").strip()
        file_path = selected_file["path"]

        if not description:
            messagebox.showwarning(
                "خطا",
                "لطفاً شرح مشکل را وارد کنید.",
                parent=window,
            )
            return

        if not file_path:
            messagebox.showwarning(
                "خطا",
                "لطفاً مستندات را انتخاب کنید.",
                parent=window,
            )
            return

        if not parent.auth_token:
            messagebox.showwarning(
                "خطا",
                "ابتدا وارد حساب کاربری شوید.",
                parent=window,
            )
            return

        submit_button.configure(state="disabled", text="در حال ارسال...")

        def on_success():
            if not window.winfo_exists():
                return

            messagebox.showinfo(
                "گزارش باگ",
                "گزارش شما با موفقیت ارسال شد.",
                parent=window,
            )
            window.destroy()

        def on_error(error):
            if not window.winfo_exists():
                return

            submit_button.configure(state="normal", text="ارسال گزارش")

            messagebox.showerror(
                "خطا در ارسال",
                str(error),
                parent=window,
            )

        def send_request():
            try:
                with open(file_path, "rb") as file:
                    response = parent.api_request(
                        "POST",
                        API_URL,
                        data={
                            "type": "1",
                            "text": description,
                        },
                        files={
                            "file": (
                                os.path.basename(file_path),
                                file,
                            )
                        },
                        timeout=60,
                    )

                try:
                    result = response.json()
                except ValueError:
                    result = {}

                if response.ok and str(result.get("status")) == "1":
                    window.after(0, on_success)
                else:
                    error_message = result.get(
                        "message", f"خطا در ارسال گزارش (کد {response.status_code})"
                    )
                    window.after(0, lambda msg=error_message: on_error(msg))

            except requests.RequestException as error:
                window.after(0, lambda msg=str(error): on_error(msg))
            except OSError as error:
                window.after(0, lambda msg=str(error): on_error(msg))

        threading.Thread(
            target=send_request,
            daemon=True,
        ).start()

    submit_button = ctk.CTkButton(
        window,
        text="ارسال گزارش",
        height=42,
        corner_radius=9,
        fg_color=theme.PRIMARY,
        hover_color=theme.PRIMARY_HOVER,
        text_color=theme.WHITE,
        font=ctk.CTkFont(family="Vazirmatn", size=12, weight="bold"),
        command=submit_report,
    )
    submit_button.pack(fill="x", padx=25, pady=25)
