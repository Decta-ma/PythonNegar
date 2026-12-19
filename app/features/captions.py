from ..registry import card, placeholder

TAB = "عنوان و ارجاع"

placeholder(TAB, "عنوان‌ها", "درج و قالب‌بندی عنوان‌ها", order=10)


@card(TAB, "عنوان جدول", "شماره‌گذاری جدول‌ها", order=20, icon="list-ordered", requires_document=True)
def table_number(app):
    app.insert_table_number()


@card(TAB, "عنوان شکل", "عنوان‌گذاری و شماره‌گذاری", order=30, icon="astroid", requires_document=True)
def figure_caption(app):
    app.insert_figure_caption()


@card(
    TAB, "معادله نویسی", "درج و ویرایش معادلات ریاضی", order=40, icon="square-function", requires_document=True
)
def equation(app):
    app.equation_action()


@card(TAB, "شماره معادله", "عنوان‌گذاری و شماره‌گذاری معادله", order=45, icon="numbers", requires_document=True)
def equation_number(app):
    app.insert_equation_number()


@card(TAB, "درج ارجاع", "ارجاع به شکل، جدول و معادله", order=50, icon="plus", requires_document=True)
def cross_reference(app):
    from ..ui_components.cross_reference_dialog import open_cross_reference_dialog

    open_cross_reference_dialog(app)
