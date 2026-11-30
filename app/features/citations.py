from ..registry import placeholder, card
from ..ui_components.source_menu import show_add_source_menu
from ..manage_source import show_management_source_menu

TAB = "مدیریت منابع"


@card(TAB, "افزودن منبع", "افزودن منبع", order=10, anchor=True)
def add_source(app, anchor):
    show_add_source_menu(app, anchor)

@card(TAB, "مدیریت منابع", "مدیریت منابع موجود ", order=20, anchor=True)
def management_sources(app, anchor):
    show_management_source_menu(app)

placeholder(TAB, "کتاب‌نامه", "ساخت فهرست منابع", order=30)
placeholder(TAB, "سبک ارجاع‌دهی", "تنظیم شیوهٔ استناد", order=40)
placeholder(TAB, "به‌روزرسانی منابع", "بازسازی ارجاعات سند", order=50)


