from app.ui_components.export_menu import show_export_menu

from ..registry import card, placeholder
from app.ui_components.dedication_dialog import show_dedication_dialog
from app.edit_doc_actions import edit_document_info_action

TAB = "مدیریت سند"


# --------------------------------------------------
# موتورهای ساخت سند
# --------------------------------------------------

placeholder(
    TAB,
    "شیوانگار",
    "سامانه جامع ساخت اسناد دانشگاهی",
    order=10,
    visible=True,
    icon="layers",
)

@card(
    TAB,
    "یزدنگار",
    "ساخت اسناد تخصصی دانشگاه یزد",
    order=11,
    icon="landmark",
)
def create_yazd_doc(app):
    app.create_doc_action()

@card(
    TAB,
    "آزادنگار",
    "ساخت اسناد دانشگاه آزاد اسلامی",
    order=12,
    icon="graduation-cap",
)
def create_azad_doc(app):
    from app.ui_components.create_doc import show_create_doc_wizard
    show_create_doc_wizard(app, university_key="azad")

@card(
    TAB,
    "ویرایش اطلاعات",
    "ویرایش اطلاعات مقاله",
    order=15,
    icon="square-pen",
)
def edit_document_info(app):
    edit_document_info_action(app)

@card(
    TAB,
    "درج متن تقدیم",
    "انتخاب متن تقدیم‌نامه از فهرست دسته‌بندی‌شده",
    order=16,
    icon="heart",
)
def insert_dedication(app):
    show_dedication_dialog(app)

@card(TAB, "اتصال به مقاله باز", "اتصال به مقاله فعال Word", order=20,icon="file-check")
def connect_doc(app):
    app.connect_doc_action()


@card(TAB, "تغییر نام مقاله", "تغییر نام از داخل برنامه", order=30,icon="file-pen-line")
def rename_doc(app):
    app.rename_doc_action()


@card(TAB, "فایل‌های ساخته شده", "مشاهده فایل‌های ذخیره شده", order=65,icon="folder-open")
def open_saved_files(app):
    app.open_saved_files_action()


@card(TAB, "بروزرسانی مقاله", "فیلدها، فهرست‌ها و شماره‌ها", order=70,icon="refresh-cw")
def update_doc(app):
    app.update_doc_action()


# order=80 برای «همرسانی سند» رزرو شده (مرحلهٔ C)


@card(TAB, "خروجی مقاله", "Word یا PDF", order=90, anchor=True,icon="file-output")
def export_doc(app, anchor):
    show_export_menu(app, anchor)


placeholder(TAB, "وضعیت سند", "نمایش اطلاعات و وضعیت سند", order=50)
placeholder(TAB, "ذخیرهٔ نسخه", "مدیریت نسخه‌های سند", order=60)
