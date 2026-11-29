
import customtkinter as ctk
import requests
import threading
from tkinter import messagebox


API_URL = "https://shivanegar.ir/api/login"


def show_login_window(parent):
    window = ctk.CTkToplevel(parent)
    window.title("ورود به حساب کاربری")
    window.geometry("420x500")
    window.resizable(False, False)
    window.configure(fg_color="#0A1124")

    window.transient(parent)
    window.grab_set()

    title = ctk.CTkLabel(
        window,
        text="مقاله‌نگار",
        font=("B Zar", 30, "bold"),
        text_color="#FFFFFF"
    )
    title.pack(pady=(45, 10))

    subtitle = ctk.CTkLabel(
        window,
        text="ورود به حساب کاربری",
        text_color="#AAB4C8"
    )
    subtitle.pack(pady=(0, 35))

    phone_entry = ctk.CTkEntry(
        window,
        width=310,
        height=48,
        placeholder_text="شماره موبایل",
        justify="right",
    )
    phone_entry.pack(pady=10)

    password_entry = ctk.CTkEntry(
        window,
        width=310,
        height=48,
        placeholder_text="رمز عبور",
        show="*",
        justify="right",
    )
    password_entry.pack(pady=10)

    status_label = ctk.CTkLabel(
        window,
        text="",

        text_color="#F87171"
    )
    status_label.pack(pady=8)

    def login():
        mobile = phone_entry.get().strip()
        password = password_entry.get()

        if not mobile or not password:
            status_label.configure(text="شماره موبایل و رمز عبور را وارد کنید")
            return

        if not mobile.isdigit() or len(mobile) != 11:
            status_label.configure(text="شماره موبایل معتبر نیست")
            return

        login_button.configure(state="disabled", text="در حال ورود...")
        status_label.configure(text="", text_color="#AAB4C8")

        def send_request():
            try:
                response = requests.post(
                    API_URL,
                    json={
                        "mobile": mobile,
                        "password": password
                    },
                    headers={
                        "Accept": "application/json"
                    },
                    timeout=20
                )

                data = response.json()

                def handle_response():
                    login_button.configure(
                        state="normal",
                        text="ورود به حساب"
                    )

                    if response.ok and str(data.get("status")) == "1":
                        token = data.get("token")

                        if not token:
                            status_label.configure(
                                text="توکن ورود از سرور دریافت نشد"
                            )
                            return

                        parent.auth_token = token
                        parent.auth_user = data.get("user")

                        parent.on_login_success()

                        messagebox.showinfo(
                            "ورود موفق",
                            data.get("message", "با موفقیت وارد شدید"),
                            parent=window
                        )

                        window.destroy()

                    else:
                        status_label.configure(
                            text=data.get("message", "ورود ناموفق بود")
                        )

                window.after(0, handle_response)

            except requests.exceptions.Timeout:
                window.after(
                    0,
                    lambda: (
                        login_button.configure(
                            state="normal",
                            text="ورود به حساب"
                        ),
                        status_label.configure(
                            text="زمان اتصال به سرور به پایان رسید"
                        )
                    )
                )

            except requests.exceptions.RequestException:
                window.after(
                    0,
                    lambda: (
                        login_button.configure(
                            state="normal",
                            text="ورود به حساب"
                        ),
                        status_label.configure(
                            text="اتصال به سرور برقرار نشد"
                        )
                    )
                )

            except ValueError:
                window.after(
                    0,
                    lambda: (
                        login_button.configure(
                            state="normal",
                            text="ورود به حساب"
                        ),
                        status_label.configure(
                            text="پاسخ سرور معتبر نیست"
                        )
                    )
                )

        threading.Thread(target=send_request, daemon=True).start()

    login_button = ctk.CTkButton(
        window,
        text="ورود به حساب",
        width=310,
        height=48,
        corner_radius=10,
        fg_color="#423A9E",
        hover_color="#554BC2",
        command=login
    )
    login_button.pack(pady=(20, 10))

    footer = ctk.CTkLabel(
        window,
        text="مقاله‌نگار | سامانه مدیریت و نگارش مقاله",
        text_color="#667085"
    )
    footer.pack(side="bottom", pady=20)

    phone_entry.focus_set()
