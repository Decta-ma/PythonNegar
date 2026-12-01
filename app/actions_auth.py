"""ورود/خروج کاربر، ذخیرهٔ امن توکن (keyring) و قفل برنامه."""

from tkinter import messagebox

import keyring
import keyring.errors

from .ui_components.login import show_login_window

SERVICE = "PyNegar"
TOKEN_KEY = "auth_token"

ACCOUNT_CARD = "حساب کاربری"
PUBLIC_CARDS = {ACCOUNT_CARD}  # کارت‌هایی که بدون ورود هم فعال‌اند


class AuthActions:
    def init_auth(self):
        """توکن ذخیره‌شده را (اگر هست) از Windows Credential Manager می‌خواند."""
        self.auth_user = None
        try:
            self.auth_token = keyring.get_password(SERVICE, TOKEN_KEY)
        except Exception:
            self.auth_token = None

    def save_session(self):
        if self.auth_token:
            keyring.set_password(SERVICE, TOKEN_KEY, self.auth_token)

    def on_login_success(self):  # login.py بعد از ورود موفق این را صدا می‌زند
        self.save_session()
        self.show_tab(self.current_tab)  # کارت‌ها دوباره ساخته شوند (قفل باز شود)
        messagebox.showinfo("حساب کاربری", "وارد حساب کاربری شدید.", parent=self)

    def open_login(self):
        show_login_window(self)

    def logout(self):
        self.auth_token = None
        self.auth_user = None
        try:
            keyring.delete_password(SERVICE, TOKEN_KEY)
        except keyring.errors.PasswordDeleteError:
            pass  # توکنی ذخیره نبود
        self.show_tab(self.current_tab)  # قفل دوباره بسته شود
        messagebox.showinfo("حساب کاربری", "از حساب کاربری خارج شدید.", parent=self)