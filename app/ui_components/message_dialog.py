"""پنجرهٔ پیام هم‌تم برنامه."""

import customtkinter as ctk

from .. import theme

RLE = "\u202b"  # شروع متن راست‌به‌چپ
PDF = "\u202c"  # پایان آن

def _show(parent, title, message, buttons):
    result = {"value": None}

    dialog = ctk.CTkToplevel(parent)
    dialog.title(title)
    dialog.resizable(False, False)
    dialog.configure(fg_color=theme.WHITE)
    dialog.transient(parent.winfo_toplevel())
    dialog.attributes("-topmost", True)

    def choose(value):
        result["value"] = value
        dialog.destroy()

    ctk.CTkLabel(
        dialog,
        text="\n".join(RLE + line + PDF for line in message.split("\n")),
        font=(theme.FONT_FAMILY, 12),
        text_color=theme.TEXT_LIGHT,
        justify="right",
        anchor="e",
        width=380,
        wraplength=380,
    ).pack(fill="x", padx=24, pady=(24, 20))

    row = ctk.CTkFrame(dialog, fg_color="transparent")
    row.pack(fill="x", padx=24, pady=(0, 20))

    for text, value, color, hover in reversed(buttons):
        ctk.CTkButton(
            row,
            text=text,
            width=64,
            height=24,
            corner_radius=6,
            fg_color=color,
            hover_color=hover,
            text_color=theme.WHITE,
            font=(theme.FONT_FAMILY, 10),
            command=lambda v=value: choose(v),
        ).pack(side="left", padx=(0, 8))
    dialog.protocol("WM_DELETE_WINDOW", lambda: choose(None))

    # وسط صفحه؛ پنل برنامه باریک و کنار لبه است
    dialog.update_idletasks()
    x = (dialog.winfo_screenwidth() - dialog.winfo_reqwidth()) // 2
    y = (dialog.winfo_screenheight() - dialog.winfo_reqheight()) // 2
    dialog.geometry(f"+{x}+{y}")

    dialog.grab_set()
    dialog.focus_force()
    dialog.wait_window()
    return result["value"]


def show_error(parent, title, message):
    _show(parent, title, message,
          [("باشه", True, theme.PRIMARY, theme.PRIMARY_HOVER)])


def ask_yes_no(parent, title, message):
    return bool(_show(parent, title, message, [
        ("بله", True, theme.PRIMARY, theme.PRIMARY_HOVER),
        ("خیر", False, "#EF4444", "#DC2626"),
    ]))