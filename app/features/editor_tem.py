from ..registry import card
from ..ui_components.editor_form import TAB, show_editor_form


@card(TAB, "اطلاعات نشریه", "درج دوره، شماره و تاریخ‌ها در مقالهٔ باز", order=10)
def editor_info(app):
    show_editor_form(app)