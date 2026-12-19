from ..registry import placeholder, card
from ..ui_components.source_menu import show_add_source_menu
from ..manage_source import show_management_source_menu
from ..citation import show_citation_dialog

TAB = "مدیریت منابع"


@card(TAB, "افزودن منبع", "افزودن منبع", order=10, anchor=True, icon="circle-plus", requires_document=True)
def add_source(app, anchor):
    show_add_source_menu(app, anchor)


@card(TAB, "مدیریت منابع", "مدیریت منابع موجود ", order=20, anchor=True, icon="database", requires_document=True)
def management_sources(app, anchor):
    show_management_source_menu(app)


@card(TAB, "استناد دهی", "استناد دهی", order=30, anchor=True, icon="book-open-text", requires_document=True)
def citation(app, anchor):
    show_citation_dialog(app, anchor)


@card(TAB, "سبک ارجاع‌دهی", "تنظیم شیوهٔ استناد", order=40, anchor=True, icon="line-style", requires_document=True)
def citation_dropdown(app, anchor):
    app.citation_style_menu_action(anchor)


placeholder(TAB, "کتاب‌نامه", "ساخت فهرست منابع", order=50)
placeholder(TAB, "به‌روزرسانی منابع", "بازسازی ارجاعات سند", order=60)
