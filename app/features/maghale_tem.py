from ..registry import card, placeholder
from ..ui_components.journal_selection import show_journal_selection
from ..current_articles import show_current_articles
from ..ui_components.page_management import show_page_management

TAB = "مقاله‌نگار"


@card(
    TAB,
    "مدیریت صفحات پایان‌نامه",
    "افزودن، حذف و مدیریت صفحات و فصل‌های پایان‌نامه",
    order=11,
    icon="files",
    requires_document=True,
)
def page_management(app):
    show_page_management(app)

placeholder(
    TAB,
    "قالب پایان‌نامه",
    "تنظیم ساختار پایان‌نامه",
    order=10,
)


@card(
    TAB,
    "نوشتن مقاله جدید",
    "تنظیم ساختار مقاله",
    order=20,
    icon="pencil-line"
)
def article_template(app):
    show_journal_selection(app, "maghalenegar")


@card(
    TAB,
    "مدیریت مقاله‌ها",
    "مشاهده و مدیریت مقاله‌های مقاله‌نگار",
    order=21,
    icon="square-chart-gantt"
)
def current_articles(app):
    show_current_articles(app, "maghalenegar")


placeholder(
    TAB,
    "قالب گزارش",
    "تنظیم ساختار گزارش",
    order=30,
)