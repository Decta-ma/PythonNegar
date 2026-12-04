"""منوی کشویی خروجی سند."""

from ..document_export import EXPORT_FORMATS, format_for_label
from ..glass_dropdown import GlassDropdown


def show_export_menu(app, anchor):
    """نمایش منوی کشویی «خروجی سند» زیر کارت."""
    items = [(info["label"], None) for info in EXPORT_FORMATS.values()]

    def handle_selection(path):
        app.export_doc_action(format_for_label(path[0]))

    # جلوگیری از باز شدن چند منو به‌صورت هم‌زمان
    current = getattr(app, "export_dropdown", None)
    if current is not None and current.is_open:
        return

    app.export_dropdown = GlassDropdown(
        master=app, anchor=anchor, items=items, on_select=handle_selection
    )
    app.export_dropdown.open()