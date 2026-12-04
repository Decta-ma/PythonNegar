from ..registry import card, placeholder
from ..ui_components.journal_selection import show_journal_selection
from ..current_articles import show_current_articles


TAB = "ازادنگار"


@card(
    TAB,
    "ساخت مقاله جدید",
    "تنظیم ساختار آزادنگار",
    order=20,
)
def article_template(app):
    show_journal_selection(app, "azadnegar")


@card(
    TAB,
    "مدیریت مقاله‌ها",
    "مشاهده و مدیریت مقاله‌های آزادنگار",
    order=21,
)
def current_articles(app):
    show_current_articles(app, "azadnegar")


placeholder(
    TAB,
    "مقاله‌های بایگانی",
    "مقاله‌های بایگانی‌شده روی سرور",
    order=22,
)

placeholder(
    TAB,
    "قالب گزارش",
    "تنظیم ساختار گزارش",
    order=30,
)