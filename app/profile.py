import customtkinter as ctk
from tkinter import messagebox
import threading

from . import theme

import win32gui

API_URL = "https://shivanegar.ir/api/profile"


def show_profile(parent):
    window = ctk.CTkToplevel(parent)
    window.title("پروفایل کاربری")
    window.geometry("480x560")
    window.resizable(False, False)
    window.configure(fg_color=theme.GRAY_LIGHT)
    window.transient(parent)
    window.grab_set()

    # قرارگیری مودال در مرکز پنجره اصلی
        # قرارگیری مودال دقیقاً در مرکز پنجره Microsoft Word
    parent.update_idletasks()
    window.update_idletasks()

    window_width = 480
    window_height = 560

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

    ctk.CTkLabel(
        window,
        text="پروفایل کاربری",
        font=ctk.CTkFont(family="Vazirmatn", size=22, weight="bold"),
        text_color=theme.TEXT_LIGHT,
    ).pack(anchor="e", padx=25, pady=(25, 5))

    ctk.CTkLabel(
        window,
        text="اطلاعات حساب کاربری خود را مشاهده و ویرایش کنید.",
        font=ctk.CTkFont(family="Vazirmatn", size=11),
        text_color=theme.MUTED_LIGHT,
    ).pack(anchor="e", padx=25, pady=(0, 25))

    def create_field(label, readonly=False):
        ctk.CTkLabel(
            window,
            text=label,
            font=ctk.CTkFont(family="Vazirmatn", size=12, weight="bold"),
            text_color=theme.TEXT_LIGHT,
        ).pack(anchor="e", padx=25, pady=(8, 6))

        entry = ctk.CTkEntry(
            window,
            height=42,
            corner_radius=9,
            fg_color=theme.WHITE,
            border_color=theme.BORDER,
            text_color=theme.MUTED_LIGHT if readonly else theme.TEXT_LIGHT,
            font=ctk.CTkFont(family="Vazirmatn", size=12),
            justify="right",
        )
        entry.pack(fill="x", padx=25)

        if readonly:
            entry.configure(state="readonly")

        return entry

    mobile_entry = create_field("شماره موبایل", readonly=True)
    name_entry = create_field("نام")
    family_entry = create_field("نام خانوادگی")

    status_label = ctk.CTkLabel(
        window,
        text="در حال دریافت اطلاعات...",
        font=ctk.CTkFont(family="Vazirmatn", size=10),
        text_color=theme.MUTED_LIGHT,
    )
    status_label.pack(anchor="e", padx=25, pady=(12, 0))

    def set_entry(entry, value, readonly=False):
        if readonly:
            entry.configure(state="normal")

        entry.delete(0, "end")
        entry.insert(0, str(value or ""))

        if readonly:
            entry.configure(state="readonly")

    def load_profile():
        def request():
            try:
                response = parent.api_request(
                    "GET",
                    API_URL,
                    timeout=20,
                )

                data = response.json()

                if response.ok and str(data.get("status")) == "1":
                    user = data.get("user") or {}
                    window.after(0, lambda: fill_profile(user))
                else:
                    error = data.get("message", "دریافت اطلاعات ناموفق بود.")
                    window.after(0, lambda msg=error: show_error(msg))

            except Exception as error:
                window.after(0, lambda msg=str(error): show_error(msg))

        threading.Thread(target=request, daemon=True).start()

    def fill_profile(user):
        if not window.winfo_exists():
            return

        set_entry(mobile_entry, user.get("mobile"), readonly=True)
        set_entry(name_entry, user.get("name"))
        set_entry(family_entry, user.get("family"))

        status_label.configure(
            text="اطلاعات حساب دریافت شد.",
            text_color=theme.SUCCESS,
        )

    def show_error(error):
        if not window.winfo_exists():
            return

        status_label.configure(
            text="خطا در دریافت اطلاعات",
            text_color="#EF4444",
        )

        messagebox.showerror(
            "خطا",
            str(error),
            parent=window,
        )

    def save_profile():
        name = name_entry.get().strip()
        family = family_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "خطا",
                "لطفاً نام خود را وارد کنید.",
                parent=window,
            )
            return

        if not family:
            messagebox.showwarning(
                "خطا",
                "لطفاً نام خانوادگی خود را وارد کنید.",
                parent=window,
            )
            return

        save_button.configure(state="disabled", text="در حال ذخیره...")

        def request():
            try:
                response = parent.api_request(
                    "POST",
                    API_URL,
                    data={
                        "name": name,
                        "family": family,
                    },
                    timeout=20,
                )

                data = response.json()

                if response.ok and str(data.get("status")) == "1":
                    window.after(0, on_save_success)
                else:
                    error = data.get(
                        "message", f"ذخیره اطلاعات ناموفق بود ({response.status_code})"
                    )
                    window.after(0, lambda msg=error: on_save_error(msg))

            except Exception as error:
                window.after(0, lambda msg=str(error): on_save_error(msg))

        threading.Thread(target=request, daemon=True).start()

    def on_save_success():
        if not window.winfo_exists():
            return

        save_button.configure(state="normal", text="ذخیره تغییرات")

        status_label.configure(
            text="اطلاعات با موفقیت ذخیره شد.",
            text_color=theme.SUCCESS,
        )

        messagebox.showinfo(
            "پروفایل",
            "اطلاعات شما با موفقیت ذخیره شد.",
            parent=window,
        )

    def on_save_error(error):
        if not window.winfo_exists():
            return

        save_button.configure(state="normal", text="ذخیره تغییرات")

        messagebox.showerror(
            "خطا در ذخیره",
            str(error),
            parent=window,
        )

    save_button = ctk.CTkButton(
        window,
        text="ذخیره تغییرات",
        height=42,
        corner_radius=9,
        fg_color=theme.PRIMARY,
        hover_color=theme.PRIMARY_HOVER,
        text_color=theme.WHITE,
        font=ctk.CTkFont(family="Vazirmatn", size=12, weight="bold"),
        command=save_profile,
    )
    save_button.pack(fill="x", padx=25, pady=22)

    if not parent.auth_token:
        status_label.configure(
            text="ابتدا وارد حساب کاربری شوید.",
            text_color="#EF4444",
        )
        save_button.configure(state="disabled")
    else:
        load_profile()
