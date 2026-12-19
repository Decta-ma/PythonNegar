from ..ui_components.editing_settings import show_editing_settings_modal
from ..registry import card

TAB = "ویراستاری"

@card(
    TAB,
    "ویراستاری",
    "ویرایش سند",
    order=10,
    anchor=True,
    settings=show_editing_settings_modal,
    icon="file-pen-line",
    requires_document=True
)
def editing(app, anchor):
    app.editing_menu_action(anchor)
