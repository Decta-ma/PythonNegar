"""منوی افزودن منبع."""

from ..glass_dropdown import GlassDropdown


def show_add_source_menu(app, anchor):
    """نمایش منوی کشویی افزودن منبع."""

    items = [
        ("افزودن دستی", None),
        ("ورود خودکار", None),
    ]

    def handle_selection(path):
        selected_item = path[0]

        if selected_item == "افزودن دستی":
            add_source_manually(app)

        elif selected_item == "ورود خودکار":
            pass

    # جلوگیری از باز شدن چند منو به‌صورت هم‌زمان
    if hasattr(app, "source_dropdown"):
        current_dropdown = app.source_dropdown

        if current_dropdown and current_dropdown.is_open:
            return

    app.source_dropdown = GlassDropdown(
        master=app,
        anchor=anchor,
        items=items,
        on_select=handle_selection,
    )

    app.source_dropdown.open()


def add_source_manually(app):
    """باز کردن پنجره افزودن دستی منبع در Word."""

    try:
        doc = app.engine.ensure_ready()
        word = app.engine.word

        dialog = word.Dialogs(1922)
        dialog.Show()

    except Exception as exc:
        import tkinter.messagebox as messagebox

        messagebox.showerror(
            "افزودن منبع",
            f"خطا هنگام باز کردن پنجره افزودن منبع:\n{exc}",
            parent=app,
        )
