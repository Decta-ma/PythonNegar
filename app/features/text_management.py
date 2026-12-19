from tkinter import messagebox

import customtkinter as ctk
import pywintypes

from ..glass_dropdown import GlassDropdown
from ..registry import card, placeholder
from ..text_format import actions
from ..text_format.constants import (
    HEADING_LABELS,
    HEADING_MENU,
    MENU_ABSTRACT,
    MENU_ARTICLE,
    TEXT_MENU,
)
from ..ui_components.text_style_settings import show_text_style_settings

TAB = "مدیریت متن"

placeholder(TAB, "استانداردسازی واژه‌ها", "یکسان‌سازی واژگان فارسی", order=10)
placeholder(TAB, "تنظیم پاراگراف", "فاصله، تورفتگی و چینش", order=20)

_TEXT_ACTIONS = {
    MENU_ABSTRACT: actions.format_abstract,
    MENU_ARTICLE: actions.format_article,
}
_HEADING_LEVELS = {label: level for level, label in HEADING_LABELS.items()}


def _open_menu(app, anchor, attr, items, on_choice):
    """باز/بسته کردن منوی کشویی زیر کارت (کلیک دوباره = بستن)."""
    popup = getattr(app, attr, None)
    if popup and popup.is_open:
        popup.close()
        return

    def on_select(path):
        try:
            on_choice(path[0])
        except (RuntimeError, pywintypes.com_error) as error:
            messagebox.showerror("خطا", str(error))

    try:
        scale = ctk.ScalingTracker.get_window_scaling(app)
    except Exception:
        scale = 1.0

    popup = GlassDropdown(app, anchor, items, on_select=on_select, scale=scale)
    setattr(app, attr, popup)
    popup.open()


@card(
    TAB,
    "قالب‌بندی متن",
    "چکیده و متن مقاله",
    order=30,
    anchor=True,
    settings=show_text_style_settings,
    icon="puzzle",
    requires_document=True
)
def text_formatting(app, anchor):
    _open_menu(
        app, anchor, "_text_popup", TEXT_MENU,
        lambda label: _TEXT_ACTIONS[label](app.engine),
    )


@card(TAB, "عنوان‌بندی", "سطوح عنوان مقاله", order=40, anchor=True, icon="captions", requires_document=True)
def headings(app, anchor):
    _open_menu(
        app, anchor, "_heading_popup", HEADING_MENU,
        lambda label: actions.format_heading(app.engine, _HEADING_LEVELS[label]),
    )