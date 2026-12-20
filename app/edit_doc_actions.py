from tkinter import messagebox

from .ui_components.edit_doc_modal import EditDocModal


def edit_document_info_action(app):
    """بررسی سند فعال و باز کردن مودال ویرایش اطلاعات."""

    try:
        app.engine.connect_to_active()

    except RuntimeError as exc:
        messagebox.showerror(
            "عدم دسترسی به مقاله",
            str(exc),
            parent=app,
        )
        return

    return EditDocModal(app)