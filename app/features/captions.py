from ..registry import card, placeholder

TAB = "عنوان و ارجاع"

placeholder(TAB, "عنوان‌ها", "درج و قالب‌بندی عنوان‌ها", order=10)


@card(TAB, "عنوان جدول", "شماره‌گذاری جدول‌ها", order=20, icon="list-ordered")
def table_number(app):
    app.insert_table_number()


@card(TAB, "عنوان شکل", "عنوان‌گذاری و شماره‌گذاری", order=30, icon="astroid")
def figure_caption(app):
    app.insert_figure_caption()


@card(
    TAB, "معادله نویسی", "درج و ویرایش معادلات ریاضی", order=40, icon="square-function"
)
def equation(app):
    app.equation_action()


@card(TAB, "شماره معادله", "عنوان‌گذاری و شماره‌گذاری معادله", order=45, icon="numbers")
def equation_number(app):
    app.insert_equation_number()


@card(TAB, "درج ارجاع", "ارجاع به شکل، جدول و معادله", order=50, icon="plus")
def cross_reference(app):
    from ..ui_components.cross_reference_dialog import open_cross_reference_dialog

    open_cross_reference_dialog(app)
