from ..registry import card, placeholder
from ..ui_components.journal_selection import show_journal_selection
from ..current_articles import show_current_articles


TAB = "شیوانگار"


@card(
    TAB,
    "نوشتن مقاله جدید",
    "تنظیم ساختار شیوانگار",
    order=20,
)
def article_template(app):
    show_journal_selection(app, "shivanegar")


@card(
    TAB,
    "مدیریت مقاله‌ها",
    "مشاهده و مدیریت مقاله‌های شیوانگار",
    order=21,
)
def current_articles(app):
    show_current_articles(app, "shivanegar")


placeholder(
    TAB,
    "قالب گزارش",
    "تنظیم ساختار گزارش",
    order=30,
)