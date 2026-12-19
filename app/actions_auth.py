
"""ورود/خروج کاربر، ذخیره امن توکن (keyring) و مدیریت انقضای نشست."""

import threading
import requests
import keyring
import keyring.errors
from .api.constants import PROFILE_URL
from .editor_role import load_role, parse_role, save_role
from tkinter import messagebox
from .ui_components.login import show_login_window

SERVICE = "PyNegar"
TOKEN_KEY = "auth_token"

ACCOUNT_CARD = "حساب کاربری"
PUBLIC_CARDS = {ACCOUNT_CARD}


class AuthActions:

    def save_session(self):
        print("DEBUG save_session, token:", bool(self.auth_token))
        if self.auth_token:
            keyring.set_password(SERVICE, TOKEN_KEY, self.auth_token)

    def refresh_auth_user(self):
        token = self.auth_token
        if not token:
            return 

        def request():
            user = None
            try:
                response = self.api_request("GET", PROFILE_URL, timeout=20)
                data = response.json()
                if response.ok and str(data.get("status")) == "1":
                    user = data.get("user")
            except Exception:
                pass

            def apply():
                if not self.winfo_exists() or self.auth_token != token:
                    return
                if not isinstance(user, dict):
                    return
                self.auth_user = user
                save_role(self.is_sardabir())
                self.refresh_editor_tab_visibility()

            try:
                self.after(0, apply)
            except RuntimeError:
                pass
        threading.Thread(target=request, daemon=True).start()


        
    def is_sardabir(self):
        return parse_role(self.auth_user)
    

    def init_auth(self):
        """خواندن توکن ذخیره‌شده."""
        self.auth_user = None
        self._auth_expiry_handled = False

        try:
            self.auth_token = keyring.get_password(SERVICE, TOKEN_KEY)
            if self.auth_token:
                cached = load_role()
                if cached is not None:
                    self.auth_user = {"Is_sardabir": 1 if cached else 0}
        except Exception:
            self.auth_token = None

    def on_login_success(self):
        self._auth_expiry_handled = False
        self.save_session()
        save_role(self.is_sardabir())
        self.refresh_editor_tab_visibility()
        self.show_tab(self.current_tab)

        messagebox.showinfo(
            "حساب کاربری",
            "وارد حساب کاربری شدید.",
            parent=self
        )

    def open_login(self):
        show_login_window(self)

    def _close_protected_windows(self):
        """بستن پنجره‌های عملیاتی هنگام خروج یا انقضای نشست."""

        def close_children(parent):
            try:
                children = parent.winfo_children()
            except Exception:
                return

            for child in children:
                if isinstance(child, __import__("customtkinter").CTkToplevel):
                    if getattr(child, "_auth_exempt", False):
                        continue
                    try:
                        child.destroy()
                    except Exception:
                        pass
                    continue

                close_children(child)

        close_children(self)

    def logout(self):
        self.auth_token = None
        self.auth_user = None
        self._auth_expiry_handled = False
        save_role(False)
        self.refresh_editor_tab_visibility()
        self._close_protected_windows()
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

        save_role(False)
        self.refresh_editor_tab_visibility()
        self._close_protected_windows()

        try:
            keyring.delete_password(SERVICE, TOKEN_KEY)
        except Exception:
            pass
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