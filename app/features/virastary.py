from ..ui_components.editing_settings import show_editing_settings_modal
from ..registry import card


TAB = "ویراستاری"


@card(
    TAB,
    "ویراستاری مقدماتی",
    "ویرایش سند",
    order=10,
    anchor=True,
    settings=show_editing_settings_modal,
    icon="spell-check"
)
def editing(app, anchor):
    app.preliminary_editing_menu_action(anchor)


@card(
    TAB,
    "تبدیل اعداد",
    "تبدیل اعداد فارسی و انگلیسی",
    order=20,
    anchor=True,
    icon="calculator" 
)
def converter_number(app, anchor):
    app.number_conversion_menu_action(anchor)


@card(
    TAB,
    "قالب بندی شعر",
    "قالب بندی تک ستونه و دو ستونه",
    order=30,
    anchor=True,
    icon="columns-2"
)
def poetry_formatter(app, anchor):
    app.poetry_format_menu_action(anchor)