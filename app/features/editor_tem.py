
from ..registry import card, placeholder
from ..ui_components.editor_form import TAB, show_editor_form
from ..editor_panel.view import show_pending_articles, show_pending_shares


@card(TAB, "اطلاعات نشریه", "درج دوره، شماره و تاریخ‌ها در مقالهٔ باز", order=10)
def editor_info(app):
    show_editor_form(app)


@card(
    TAB,
    "درخواست‌های اشتراک در انتظار",
    "قبول یا رد درخواست‌های اشتراک‌گذاری مقاله",
    order=15,
)
def pending_shares_card(app):
    show_pending_shares(app)


@card(
    TAB,
    "مقاله‌های در انتظار بررسی",
    "مشاهده مقاله‌های ارسال‌شده برای بررسی",
    order=20,
)
def pending_articles(app):
    show_pending_articles(app)


placeholder(
    TAB,
    "تاریخچه‌ی بررسی",
    "مشاهده مقاله‌های تأیید یا رد شده",
    order=30,
)
