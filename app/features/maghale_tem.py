from ..registry import card, placeholder
from ..ui_components.journal_selection import show_journal_selection
from ..current_articles import show_current_articles

TAB = "مقاله‌نگار"

placeholder(TAB, "قالب پایان‌نامه", "تنظیم ساختار پایان‌نامه", order=10)


@card(TAB, "ساخت مقاله جدید", "تنظیم ساختار مقاله", order=20)
def article_template(app):
    show_journal_selection(app)


@card(TAB, "مدیریت مقاله‌ها", "مقاله‌های ثبت‌شده روی سرور", order=21)
def current_articles(app):
    show_current_articles(app)

placeholder(TAB, "قالب گزارش", "تنظیم ساختار گزارش", order=30)