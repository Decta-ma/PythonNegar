from ..registry import card, placeholder
from ..ui_components.about_program import show_about_program_menu
from ..ui_components.help_menu import show_help_menu
from tkinter import messagebox

from ..bug_report import show_bug_report
from ..profile import show_profile
from ..actions_auth import ACCOUNT_CARD

TAB = "ابزارها"

placeholder(TAB, "تنظیمات", "تنظیمات برنامه", order=10)


@card(TAB, "راهنما", "راهنمای استفاده", order=20, anchor=True, icon="circle-help")
def help_menu(app, anchor):
    show_help_menu(app, anchor)


@card(TAB, "دربارهٔ برنامه", "اطلاعات نسخه", order=30, anchor=True, icon="info")
def about(app, anchor):
    show_about_program_menu(app, anchor)


def _logged_in(app):
    if app.auth_token:
        return True
    messagebox.showinfo("ورود لازم است", "ابتدا وارد حساب کاربری شوید.", parent=app)
    return False


@card(TAB, ACCOUNT_CARD, "ورود یا خروج از حساب کاربری", order=40, icon="user-round")
def account(app):
    if app.auth_token:
        if messagebox.askyesno("خروج", "از حساب کاربری خارج می‌شوید؟", parent=app):
            app.logout()
    else:
        app.open_login()


@card(
    TAB,
    "پروفایل کاربری",
    "مشاهده و ویرایش اطلاعات حساب",
    order=50,
    icon="user-round-pen",
)
def profile_card(app):
    show_profile(app)


@card(TAB, "گزارش باگ", "ثبت و ارسال مشکلات برنامه", order=60, icon="bug")
def bug_report_card(app):
    show_bug_report(app)
