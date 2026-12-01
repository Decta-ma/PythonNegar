
import customtkinter as ctk
from tkinter import messagebox
import requests
import threading


API_URL = "https://shivanegar.ir/api/profile"


def show_profile(parent):
    window = ctk.CTkToplevel(parent)
    window.title("پروفایل کاربری")
    window.geometry("480x560")
    window.resizable(False, False)
    window.configure(fg_color="#0A1124")
    window.transient(parent)
    window.grab_set()

    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {parent.auth_token}",
    }

    ctk.CTkLabel(
        window,
        text="پروفایل کاربری",
        font=ctk.CTkFont(family="Vazirmatn", size=22, weight="bold"),
        text_color="#F8FAFC",
    ).pack(anchor="e", padx=25, pady=(25, 5))

    ctk.CTkLabel(
        window,
        text="اطلاعات حساب کاربری خود را مشاهده و ویرایش کنید.",
        font=ctk.CTkFont(family="Vazirmatn", size=11),
        text_color="#94A3B8",
    ).pack(anchor="e", padx=25, pady=(0, 25))

    def create_field(label, readonly=False):
        ctk.CTkLabel(
            window,
            text=label,
            font=ctk.CTkFont(family="Vazirmatn", size=12, weight="bold"),
            text_color="#F8FAFC",
        ).pack(anchor="e", padx=25, pady=(8, 6))

        entry = ctk.CTkEntry(
            window,
            height=42,
            corner_radius=9,
            fg_color="#101D3F",
            border_color="#23345B",
            text_color="#94A3B8" if readonly else "#F8FAFC",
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
        text_color="#94A3B8",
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
                response = requests.get(
                    API_URL,
                    headers=headers,
                    timeout=20,
                )

                data = response.json()

                if response.ok and str(data.get("status")) == "1":
                    user = data.get("user") or {}
                    window.after(
                        0,
                        lambda: fill_profile(user)
                    )
                else:
                    error = data.get("message", "دریافت اطلاعات ناموفق بود.")
                    window.after(
                        0,
                        lambda msg=error: show_error(msg)
                    )

            except Exception as error:
                window.after(
                    0,
                    lambda msg=str(error): show_error(msg)
                )

        threading.Thread(target=request, daemon=True).start()

    def fill_profile(user):
        if not window.winfo_exists():
            return

        set_entry(mobile_entry, user.get("mobile"), readonly=True)
        set_entry(name_entry, user.get("name"))
        set_entry(family_entry, user.get("family"))

        status_label.configure(
            text="اطلاعات حساب دریافت شد.",
            text_color="#39FF88",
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

        save_button.configure(
            state="disabled",
            text="در حال ذخیره..."
        )

        def request():
            try:
                response = requests.post(
                    API_URL,
                    headers=headers,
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
                        "message",
                        f"ذخیره اطلاعات ناموفق بود ({response.status_code})"
                    )
                    window.after(
                        0,
                        lambda msg=error: on_save_error(msg)
                    )

            except Exception as error:
                window.after(
                    0,
                    lambda msg=str(error): on_save_error(msg)
                )

        threading.Thread(target=request, daemon=True).start()

    def on_save_success():
        if not window.winfo_exists():
            return

        save_button.configure(
            state="normal",
            text="ذخیره تغییرات"
        )

        status_label.configure(
            text="اطلاعات با موفقیت ذخیره شد.",
            text_color="#39FF88",
        )

        messagebox.showinfo(
            "پروفایل",
            "اطلاعات شما با موفقیت ذخیره شد.",
            parent=window,
        )

    def on_save_error(error):
        if not window.winfo_exists():
            return

        save_button.configure(
            state="normal",
            text="ذخیره تغییرات"
        )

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
        fg_color="#2563EB",
        hover_color="#3B82F6",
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
