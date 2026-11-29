from ..registry import placeholder,card
from ..ui_components.source_menu import show_add_source_menu

TAB = "مدیریت منابع"

@card(TAB, "افزودن منبع", "افزودن منبع", order=10, anchor=True)
def add_source(app, anchor):
    show_add_source_menu(app, anchor)
    
placeholder(TAB, "کتاب‌نامه", "ساخت فهرست منابع", order=20)
placeholder(TAB, "سبک ارجاع‌دهی", "تنظیم شیوهٔ استناد", order=30)
placeholder(TAB, "به‌روزرسانی منابع", "بازسازی ارجاعات سند", order=40)
