from app.ui_components.export_menu import show_export_menu

from ..registry import card, placeholder
from ..ui_components.editing_settings import show_editing_settings_modal

TAB = "مدیریت سند"


@card(TAB, "ساخت سند جدید", "ایجاد سند دانشگاهی", order=10)
def create_doc(app):
    app.create_doc_action()


@card(TAB, "اتصال به سند باز", "اتصال به سند فعال Word", order=20)
def connect_doc(app):
    app.connect_doc_action()


@card(TAB, "تغییر نام سند", "تغییر نام از داخل برنامه", order=30)
def rename_doc(app):
    app.rename_doc_action()

@card(TAB, "فایل‌های ساخته شده", "مشاهده فایل‌های ذخیره شده", order=65)
def open_saved_files(app):
    app.open_saved_files_action()

@card(TAB, "بروزرسانی سند", "فیلدها، فهرست‌ها و شماره‌ها", order=70)
def update_doc(app):
    app.update_doc_action()


# order=80 برای «همرسانی سند» رزرو شده (مرحلهٔ C)


@card(TAB, "خروجی سند", "Word یا PDF", order=90, anchor=True)
def export_doc(app, anchor):
    show_export_menu(app, anchor)


placeholder(TAB, "وضعیت سند", "نمایش اطلاعات و وضعیت سند", order=40)
placeholder(TAB, "ذخیرهٔ نسخه", "مدیریت نسخه‌های سند", order=50)



@card(
    TAB,
    "ویراستاری",
    "ویرایش سند",
    order=60,
    anchor=True,
    settings=show_editing_settings_modal,
)
def editing(app, anchor):
    app.editing_menu_action(anchor)
    