
"""ورود/خروج کاربر، ذخیره امن توکن (keyring) و مدیریت انقضای نشست."""

import requests
import keyring
import keyring.errors
import json
import os

from tkinter import messagebox
from .ui_components.login import show_login_window

SERVICE = "PyNegar"
TOKEN_KEY = "auth_token"

ACCOUNT_CARD = "حساب کاربری"
PUBLIC_CARDS = {ACCOUNT_CARD}


class AuthActions:

    def save_editor_role(self, value):
        path = os.path.join(
            os.getenv("LOCALAPPDATA") or os.path.expanduser("~"),
            "PythonNegar",
            "auth_role.json"
        )
        os.makedirs(os.path.dirname(path), exist_ok=True)

        with open(path, "w", encoding="utf-8") as file:
            json.dump(
                {"Is_sardabir": int(value)},
                file,
                ensure_ascii=False
            )


    def is_sardabir(self):
        path = os.path.join(
            os.getenv("LOCALAPPDATA") or os.path.expanduser("~"),
            "PythonNegar",
            "auth_role.json"
        )

        try:
            with open(path, "r", encoding="utf-8") as file:
                data = json.load(file)

            return int(data.get("Is_sardabir", 0)) == 1

        except (FileNotFoundError, ValueError, TypeError, json.JSONDecodeError):
            return False

    def is_sardabir(self):
        return (
            isinstance(self.auth_user, dict)
            and str(self.auth_user.get("Is_sardabir", 0)) == "1"
        )

    def init_auth(self):
        """خواندن توکن ذخیره‌شده."""
        self.auth_user = None
        self._auth_expiry_handled = False

        try:
            self.auth_token = keyring.get_password(SERVICE, TOKEN_KEY)
        except Exception:
            self.auth_token = None

    def save_session(self):
        if self.auth_token:
            keyring.set_password(SERVICE, TOKEN_KEY, self.auth_token)

    def on_login_success(self):
        self._auth_expiry_handled = False
        self.save_session()
        self.save_editor_role(
            self.auth_user.get("Is_sardabir", 0)
            if isinstance(self.auth_user, dict)
            else 0
        )
        self.refresh_editor_tab_visibility()
        self.show_tab(self.current_tab)

        messagebox.showinfo(
            "حساب کاربری",
            "وارد حساب کاربری شدید.",
            parent=self
        )

    def open_login(self):
        show_login_window(self)

    def logout(self):
        self.auth_token = None
        self.auth_user = None
        self._auth_expiry_handled = False
        self.save_editor_role(0)
        self.refresh_editor_tab_visibility()

        self.refresh_editor_tab_visibility()

        try:
            keyring.delete_password(SERVICE, TOKEN_KEY)
        except keyring.errors.PasswordDeleteError:
            pass
        except Exception:
            pass

        self.show_tab(self.current_tab)

        messagebox.showinfo(
            "حساب کاربری",
            "از حساب کاربری خارج شدید.",
            parent=self
        )

    def handle_unauthorized(self):
        """مدیریت انقضای توکن؛ قابل فراخوانی از Thread."""

        if self._auth_expiry_handled:
            return

        self._auth_expiry_handled = True

        self.after(0, self._expire_session)

    def _expire_session(self):
        """پاک کردن نشست و درخواست ورود مجدد."""

        self.auth_token = None
        self.auth_user = None

        self.save_editor_role(0)
        self.refresh_editor_tab_visibility()

        try:
            keyring.delete_password(SERVICE, TOKEN_KEY)
        except Exception:
            pass
        self.refresh_editor_tab_visibility()
        self.show_tab(self.current_tab)

        messagebox.showwarning(
            "انقضای نشست",
            "اعتبار ورود شما به پایان رسیده است.\nلطفاً دوباره وارد حساب کاربری شوید.",
            parent=self
        )

        self.open_login()

    def api_request(self, method, url, **kwargs):
        """
        ارسال درخواست احراز هویت‌شده.
        در صورت دریافت 401، نشست کاربر منقضی می‌شود.
        """

        if not self.auth_token:
            raise RuntimeError("برای انجام این عملیات ابتدا وارد حساب شوید.")

        headers = kwargs.pop("headers", {})
        headers = dict(headers)

        headers["Authorization"] = f"Bearer {self.auth_token}"
        headers.setdefault("Accept", "application/json")

        response = requests.request(
            method,
            url,
            headers=headers,
            **kwargs
        )

        if response.status_code == 401:
            self.handle_unauthorized()

        return response