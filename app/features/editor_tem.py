
from ..registry import card
from ..ui_components.editor_form import TAB, show_editor_form
from ..editor_panel.view import show_pending_articles, show_pending_accept, show_pending_reject


@card(TAB, "اطلاعات نشریه", "درج دوره، شماره و تاریخ‌ها در مقالهٔ باز", order=10, requires_document=True)
def editor_info(app):
    show_editor_form(app)

@card(
    TAB,
    "مقاله‌های در انتظار بررسی",
    "مشاهده مقاله‌های ارسال‌شده برای بررسی",
    order=20,
)
def pending_articles(app):
    show_pending_articles(app)


@card(
    TAB,
    "تاریخچه‌ی تایید شده ها",
    "مشاهده مقاله‌های تأیید شده",
    order=30,
)
def accepted_articles(app):
    show_pending_accept(app)

@card(
    TAB,
    "تاریخچه‌ی رد شده ها",
    "مشاهده مقاله‌های رد شده",
    order=40,
)
def rejected_articles(app):
    show_pending_reject(app)

