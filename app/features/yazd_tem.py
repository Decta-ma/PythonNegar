from ..registry import card, placeholder
from ..ui_components.journal_selection import show_journal_selection
from ..current_articles import show_current_articles


TAB = "یزدنگار"


@card(
    TAB,
    "ساخت مقاله جدید",
    "تنظیم ساختار یزدنگار",
    order=20,
)
def article_template(app):
    show_journal_selection(app, "yazdnegar")


@card(
    TAB,
    "مدیریت مقاله‌ها",
    "مشاهده و مدیریت مقاله‌های یزدنگار",
    order=21,
)
def current_articles(app):
    show_current_articles(app, "yazdnegar")


placeholder(
    TAB,
    "قالب گزارش",
    "تنظیم ساختار گزارش",
    order=30,
)