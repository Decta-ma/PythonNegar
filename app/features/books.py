
from ..registry import card
from ..ui_components.dedication_dialog import show_dedication_dialog
from ..ui_components.quran_dialog import show_quran_dialog

TAB = "ابزارها و کتاب‌ها"


@card(
    TAB,
    "درج متن تقدیم",
    "درج متن تقدیم در سند",
    order=10,
    anchor=True,
    icon="heart",
)
def insert_dedication(app, anchor):
    show_dedication_dialog(app)


@card(
    TAB,
    "درج قرآن آیات مجید",
    "درج آیات قرآن مجید در سند",
    order=20,
    anchor=True,
    icon="book-open",
)
def insert_quran(app, anchor):
    show_quran_dialog(app)

@card(
    TAB,
    "درج نهج‌البلاغه",
    "درج متن نهج‌البلاغه در سند",
    order=30,
    anchor=True,
    icon="book-text",
)
def insert_nahj_al_balagha(app, anchor):
    pass
