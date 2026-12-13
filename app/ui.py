"""رابط کاربری گرافیکی PythonNegar با پنل عمودی متصل به Word."""

import traceback
import tkinter as tk

import customtkinter as ctk
import pythoncom
from PIL import Image, ImageDraw

try:
    from . import features, registry, theme
    from .word_engine import WordEngine
    from .word_dock import (
        COLLAPSED_WIDTH,
        start_docking,
        toggle_panel,
    )
    from .actions_equation import EquationActions
    from .actions_document import DocumentActions
    from .actions_editing import EditingActions
    from .actions_figure import FigureActions
    from .actions_table import TableActions
    from .actions_footnote import FootnoteActions
    from .actions_auth import AuthActions, PUBLIC_CARDS
    from .ui_components.settings_btn import settings_btn
    from .actions_citation import CitationActions
    from .config import APP_VERSION

except ImportError:
    import os
    import sys

    sys.path.insert(
        0,
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    )

    from app import features, registry, theme
    from app.word_engine import WordEngine
    from app.word_dock import (
        COLLAPSED_WIDTH,
        start_docking,
        toggle_panel,
    )
    from app.actions_document import DocumentActions
    from app.actions_table import TableActions
    from app.actions_editing import EditingActions
    from app.actions_figure import FigureActions
    from app.actions_footnote import FootnoteActions
    from app.actions_auth import AuthActions, PUBLIC_CARDS
    from app.actions_equation import EquationActions
    from app.ui_components.settings_btn import settings_btn
    from app.actions_citation import CitationActions
    from app.config import APP_VERSION


print("LOADED UI:", __file__)


ctk.ThemeManager.theme["CTkFont"]["family"] = theme.FONT_FAMILY
features.load_all()


# --------------------------------------------------
# پالت رنگی رابط جدید
# --------------------------------------------------

COLORS = {
    "white": "#FFFFFF",
    "primary": "#615EFC",
    "primary_hover": "#504DE5",
    "primary_light": "#F0F0FF",
    "sage": "#D1D8C5",
    "gray": "#EEEEEE",
    "gray_light": "#F7F7F7",
    "text": "#252638",
    "muted": "#858697",
    "border": "#E5E5EC",
    "disabled": "#B8B8C2",
    "success": "#16A36A",
}


# --------------------------------------------------
# آیکون‌های Lucide با رسم مستقیم توسط Pillow
# --------------------------------------------------

LUCIDE_DRAWINGS = {
    "file-pen-line": [
        [(12, 20), (21, 20)],
        [
            (16.5, 3.5),
            (18, 3),
            (19.5, 3.5),
            (20, 5),
            (19.5, 6.5),
            (8, 18),
            (4, 19),
            (5, 15),
            (16.5, 3.5),
        ],
        [(15, 5), (19, 9)],
    ],
    "spell-check": [
        [(6, 16), (12, 4), (18, 16)],
        [(8, 12), (16, 12)],
        [(16, 20), (18, 22), (22, 18)],
        [(3, 20), (10, 20)],
    ],
    "text-cursor-input": [
        [(5, 4), (19, 4)],
        [(5, 20), (19, 20)],
        [(12, 4), (12, 20)],
        [(9, 7), (12, 4), (15, 7)],
        [(9, 17), (12, 20), (15, 17)],
    ],
    "list-tree": [
        [(8, 6), (21, 6)],
        [(8, 12), (21, 12)],
        [(8, 18), (21, 18)],
        [(3, 6), (3.01, 6)],
        [(3, 12), (3.01, 12)],
        [(3, 18), (3.01, 18)],
    ],
    "superscript": [
        [(4, 11), (12, 19)],
        [(12, 11), (4, 19)],
        [(19, 8), (19, 7), (20, 6), (21, 6), (22, 7), (22, 8), (19, 12), (23, 12)],
    ],
    "library": [
        [(16, 6), (20, 20)],
        [(12, 6), (16, 20)],
        [(8, 7), (8, 20)],
        [(4, 7), (4, 20)],
        [(2, 20), (22, 20)],
        [(4, 4), (20, 4)],
    ],
    "files": [
        [(15, 2), (6, 2), (4, 4), (4, 16)],
        [
            (18, 8),
            (9, 8),
            (7, 10),
            (7, 20),
            (9, 22),
            (18, 22),
            (20, 20),
            (20, 10),
            (18, 8),
        ],
        [(15, 2), (15, 8), (21, 8)],
    ],
    "wrench": [
        [
            (14.7, 6.3),
            (13.5, 5.2),
            (12, 4.5),
            (10, 4.5),
            (8.5, 5),
            (7, 6),
            (6, 8),
            (6, 10),
            (7, 12),
            (3, 18),
            (3, 20),
            (5, 22),
            (7, 20),
            (11, 16),
        ],
        [(14, 12), (11, 9), (12, 7)],
    ],
    "file-text": [
        [
            (14, 2),
            (6, 2),
            (4, 4),
            (4, 20),
            (6, 22),
            (18, 22),
            (20, 20),
            (20, 8),
            (14, 2),
        ],
        [(14, 2), (14, 8), (20, 8)],
        [(8, 13), (16, 13)],
        [(8, 17), (16, 17)],
        [(8, 9), (10, 9)],
    ],
    "x": [
        [(18, 6), (6, 18)],
        [(6, 6), (18, 18)],
    ],
}


def create_lucide_image(icon_name, color, size=20):
    """رسم آیکون Lucide با Pillow و تبدیل آن به CTkImage."""

    paths = LUCIDE_DRAWINGS.get(icon_name)

    if not paths:
        return None

    # بزرگ‌نمایی برای جلوگیری از لبه‌های دندانه‌دار
    scale = 4
    image_size = size * scale

    image = Image.new(
        "RGBA",
        (image_size, image_size),
        (0, 0, 0, 0),
    )

    draw = ImageDraw.Draw(image)

    stroke_width = round(1.8 * scale)

    for path in paths:

        coordinates = [(round(x * scale), round(y * scale)) for x, y in path]

        draw.line(
            coordinates,
            fill=color,
            width=stroke_width,
            joint="curve",
        )

    # تبدیل تصویر به اندازه اصلی
    image = image.resize(
        (size, size),
        Image.Resampling.LANCZOS,
    )

    return ctk.CTkImage(
        light_image=image,
        dark_image=image,
        size=(size, size),
    )


# --------------------------------------------------
# آیکون تب‌ها
# --------------------------------------------------

TAB_ICONS = {
    "مقاله‌نگار": "file-pen-line",
    "سردبیر": "spell-check",
    "مدیریت متن": "text-cursor-input",
    "عنوان و ارجاع": "list-tree",
    "پانویس": "superscript",
    "مدیریت منابع": "library",
    "مدیریت سند": "files",
    "ابزارها": "wrench",
}


# --------------------------------------------------
# Tooltip
# --------------------------------------------------


class ToolbarTooltip:
    """نمایش نام تب هنگام قرار گرفتن نشانگر روی آیکون."""

    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.window = None
        self.after_id = None

        widget.bind("<Enter>", self.show, add="+")
        widget.bind("<Leave>", self.hide, add="+")

    def show(self, event=None):
        self.hide()

        self.after_id = self.widget.after(
            350,
            self._create_tooltip,
        )

    def _create_tooltip(self):
        if not self.widget.winfo_exists():
            return

        self.window = ctk.CTkToplevel(self.widget)
        self.window.overrideredirect(True)
        self.window.attributes("-topmost", True)

        label = ctk.CTkLabel(
            self.window,
            text=self.text,
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=10,
            ),
            text_color=COLORS["white"],
            fg_color=COLORS["text"],
            corner_radius=7,
            padx=12,
            pady=7,
        )
        label.pack()

        self.window.update_idletasks()

        # قرارگیری Tooltip دقیقاً زیر دکمه
        x = (
            self.widget.winfo_rootx()
            + (self.widget.winfo_width() // 2)
            - (self.window.winfo_width() // 2)
        )

        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 7

        self.window.geometry(f"+{x}+{y}")

        self.window.geometry(f"+{x}+{y}")

    def hide(self, event=None):
        if self.after_id is not None:
            try:
                self.widget.after_cancel(self.after_id)
            except Exception:
                pass

            self.after_id = None

        if self.window is not None:
            try:
                self.window.destroy()
            except Exception:
                pass

            self.window = None


# --------------------------------------------------
# کلاس اصلی برنامه
# --------------------------------------------------


class LuxuryWordAssistant(
    DocumentActions,
    EquationActions,
    FigureActions,
    TableActions,
    ctk.CTk,
    EditingActions,
    FootnoteActions,
    AuthActions,
    CitationActions,
):

    def __init__(self):
        super().__init__()

        pythoncom.CoInitialize()

        self.engine = WordEngine()
        self.init_auth()

        self.title("دستیار هوشمند ورد | نگارش دانشگاهی")
        self.overrideredirect(True)
        self.resizable(False, False)

        ctk.set_appearance_mode("light")

        self.configure(
            fg_color=COLORS["white"],
        )

        self.expanded = False
        self.word_hwnd = None

        self._status_after_id = None
        self._status_connected = False

        self.current_tab = None
        self.tab_buttons = {}
        self.tooltip_objects = {}

        self.setup_ui()

        # در شروع فقط نوار ابزار نمایش داده می‌شود.
        self.content_frame.pack_forget()

        self.toggle_strip.pack(
            side="right",
            fill="y",
        )

        word = self.engine.get_word_app(
            start_if_missing=True,
        )

        start_docking(self, word)

    # --------------------------------------------------
    # رابط اصلی
    # --------------------------------------------------

    def setup_ui(self):

        # ----------------------------------------------
        # نوار ابزار ثابت
        # ----------------------------------------------

        self.toggle_strip = ctk.CTkFrame(
            self,
            width=COLLAPSED_WIDTH,
            fg_color=COLORS["white"],
            corner_radius=10,
            border_width=1,
            border_color=COLORS["border"],
        )

        self.toggle_strip.pack_propagate(False)

        # فاصله بالای نوار
        ctk.CTkFrame(
            self.toggle_strip,
            height=12,
            fg_color="transparent",
        ).pack()

        self.tab_names = [
            name for name in registry.TAB_NAMES if name not in registry.HIDDEN_TABS
        ]

        for tab_name in self.tab_names:

            icon_name = TAB_ICONS.get(
                tab_name,
                "file-text",
            )

            icon = create_lucide_image(
                icon_name,
                COLORS["muted"],
                size=19,
            )

            button = ctk.CTkButton(
                self.toggle_strip,
                text="",
                image=icon,
                width=26,
                height=34,
                corner_radius=8,
                fg_color="transparent",
                hover_color=COLORS["primary_light"],
                border_spacing=0,
                command=lambda name=tab_name: self.show_tab(name),
            )

            button.pack(
                padx=2,
                pady=3,
            )

            self.tab_buttons[tab_name] = button

            button.bind(
                "<Enter>",
                lambda event, name=tab_name: self._set_toolbar_icon_hover(name, True),
                add="+",
            )

            button.bind(
                "<Leave>",
                lambda event, name=tab_name: self._set_toolbar_icon_hover(name, False),
                add="+",
            )

            self.tooltip_objects[tab_name] = ToolbarTooltip(
                button,
                tab_name,
            )

        # ----------------------------------------------
        # پنل محتوایی سمت چپ
        # ----------------------------------------------

        self.content_frame = ctk.CTkFrame(
            self,
            fg_color=COLORS["white"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"],
        )

        self.content_frame.pack_propagate(False)

        # قاب اصلی
        self.root_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color=COLORS["white"],
            corner_radius=12,
        )

        self.root_frame.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5,
        )

        self.root_frame.bind(
            "<Button-1>",
            self._close_on_empty_click,
            add="+",
        )

        # ----------------------------------------------
        # هدر ثابت
        # ----------------------------------------------

        self.header = ctk.CTkFrame(
            self.root_frame,
            fg_color=COLORS["white"],
            corner_radius=10,
            height=62,
        )

        self.header.pack(
            fill="x",
            padx=7,
            pady=(7, 5),
        )

        self.header.pack_propagate(False)

        self.close_button = ctk.CTkButton(
            self.header,
            text="",
            image=create_lucide_image(
                "x",
                COLORS["muted"],
                15,
            ),
            width=29,
            height=29,
            corner_radius=8,
            fg_color=COLORS["gray_light"],
            hover_color=COLORS["gray"],
            command=self._close_content_panel,
        )

        self.close_button.pack(
            side="left",
            padx=10,
            pady=10,
        )

        self.header_title = ctk.CTkLabel(
            self.header,
            text="مقاله‌نگار",
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=17,
                weight="bold",
            ),
            text_color=COLORS["text"],
        )

        self.header_title.pack(
            side="right",
            padx=(12, 16),
        )

        # ----------------------------------------------
        # توضیحات هدر
        # ----------------------------------------------

        self.header_description = ctk.CTkLabel(
            self.header,
            text="دستیار قالب‌بندی و نگارش اسناد دانشگاهی",
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=9,
            ),
            text_color=COLORS["muted"],
            anchor="e",
        )

        self.header_description.pack(
            side="right",
            padx=(0, 5),
        )

        # ----------------------------------------------
        # محتوای مرکزی
        # ----------------------------------------------

        self.content = ctk.CTkFrame(
            self.root_frame,
            fg_color=COLORS["gray_light"],
            corner_radius=10,
        )

        self.content.pack(
            fill="both",
            expand=True,
            padx=7,
            pady=(0, 5),
        )

        self.content.bind(
            "<Button-1>",
            self._close_on_empty_click,
            add="+",
        )

        # ----------------------------------------------
        # فوتر ثابت
        # ----------------------------------------------

        self.footer = ctk.CTkFrame(
            self.root_frame,
            fg_color=COLORS["white"],
            corner_radius=8,
            height=38,
        )

        self.footer.pack(
            fill="x",
            padx=9,
            pady=(0, 5),
        )

        self.footer.pack_propagate(False)

        self.status_dot = ctk.CTkLabel(
            self.footer,
            text="●",
            font=ctk.CTkFont(size=11),
            text_color="#9CA3AF",
        )

        self.status_dot.pack(
            side="left",
            padx=(4, 5),
        )

        self.status_text = ctk.CTkLabel(
            self.footer,
            text="وضعیت: سندی متصل نیست",
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=9,
            ),
            text_color=COLORS["muted"],
            wraplength=220,
            justify="right",
        )

        self.status_text.pack(
            side="left",
        )

        self.version_label = ctk.CTkLabel(
            self.footer,
            text=f"نسخه {APP_VERSION}",
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=9,
            ),
            text_color=COLORS["muted"],
        )

        self.version_label.pack(
            side="right",
            padx=5,
        )

        # ----------------------------------------------
        # رویدادهای کلیک روی فضای خالی
        # ----------------------------------------------

        self.header.bind(
            "<Button-1>",
            self._close_on_empty_click,
            add="+",
        )

        self.footer.bind(
            "<Button-1>",
            self._close_on_empty_click,
            add="+",
        )

        # ----------------------------------------------
        # راه‌اندازی اولیه
        # ----------------------------------------------

        self.show_tab("مقاله‌نگار")

        self.update_status(
            "وضعیت: سندی متصل نیست",
            is_connected=False,
        )

        if not self.auth_token:
            self.after(
                300,
                self.open_login,
            )

    # --------------------------------------------------
    # مدیریت پنل محتوایی
    # --------------------------------------------------

    def _toggle_docked_panel(self):
        """سازگاری با ساختار قبلی."""

        if self.word_hwnd is not None:
            toggle_panel(
                self,
                self.word_hwnd,
            )

    def _close_content_panel(self):
        """بستن محتوای تب و باقی ماندن نوار ابزار."""

        if self.expanded:
            self._toggle_docked_panel()

    def _close_on_empty_click(self, event):
        """بستن صفحه فقط با کلیک روی فضای خالی."""

        if event.widget in (
            self.root_frame,
            self.header,
            self.content,
            self.footer,
        ):
            self._close_content_panel()

    # --------------------------------------------------
    # مدیریت وضعیت تب‌ها
    # --------------------------------------------------

    def _set_toolbar_icon_hover(self, tab_name, is_hovered):
        """تغییر رنگ آیکون هنگام ورود و خروج نشانگر موس."""

        button = self.tab_buttons.get(tab_name)

        if button is None:
            return

        is_active = self.current_tab == tab_name

        if is_active:
            color = COLORS["primary"]
        elif is_hovered:
            color = COLORS["primary_hover"]
        else:
            color = COLORS["muted"]

        button.configure(
            image=create_lucide_image(
                TAB_ICONS.get(tab_name, "file-text"),
                color,
                19,
            )
        )

    def _update_toolbar_state(self, active_tab):
        """تغییر ظاهر آیکون فعال و غیرفعال."""

        for name, button in self.tab_buttons.items():

            is_active = name == active_tab

            color = COLORS["primary"] if is_active else COLORS["muted"]

            button.configure(
                fg_color=(COLORS["primary_light"] if is_active else "transparent"),
                hover_color=COLORS["primary_light"],
                image=create_lucide_image(
                    TAB_ICONS.get(name, "file-text"),
                    color,
                    19,
                ),
            )

    # --------------------------------------------------
    # نمایش تب و کارت‌ها
    # --------------------------------------------------

    def show_tab(self, tab_name):

        self.current_tab = tab_name

        # در صورت بسته بودن، صفحه باز شود.
        if not self.expanded:
            self._toggle_docked_panel()

        self._update_toolbar_state(tab_name)

        self.header_title.configure(
            text=tab_name,
        )

        # پاک کردن محتوای قبلی
        for widget in self.content.winfo_children():
            widget.destroy()

        # ----------------------------------------------
        # عنوان صفحه
        # ----------------------------------------------

        page_header = ctk.CTkFrame(
            self.content,
            fg_color="transparent",
            height=42,
        )

        page_header.pack(
            fill="x",
            padx=12,
            pady=(9, 3),
        )

        page_header.pack_propagate(False)

        ctk.CTkLabel(
            page_header,
            text=tab_name,
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=14,
                weight="bold",
            ),
            text_color=COLORS["text"],
        ).pack(
            side="right",
            anchor="center",
        )

        # ----------------------------------------------
        # ناحیه اسکرول کارت‌ها
        # ----------------------------------------------

        cards = ctk.CTkScrollableFrame(
            self.content,
            fg_color="transparent",
            scrollbar_button_color=COLORS["sage"],
            scrollbar_button_hover_color=COLORS["primary"],
            corner_radius=0,
        )

        cards.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=(0, 7),
        )

        cards.grid_columnconfigure(
            0,
            weight=1,
        )

        cards.bind(
            "<Button-1>",
            self._close_on_empty_click,
            add="+",
        )

        self.card_widgets = {}

        logged_in = bool(self.auth_token)

        for index, item in enumerate(registry.cards_for(tab_name)):

            title = item.title
            subtitle = item.subtitle

            active = item.command is not None and (
                logged_in or item.title in PUBLIC_CARDS
            )

            card_bg = COLORS["white"] if active else COLORS["gray"]

            accent = COLORS["primary"] if active else COLORS["disabled"]

            subtitle_color = COLORS["muted"] if active else "#A5A5AF"

            border_color = COLORS["sage"] if active else COLORS["border"]

            # ------------------------------------------
            # قاب کارت
            # ------------------------------------------

            card = ctk.CTkFrame(
                cards,
                fg_color=card_bg,
                corner_radius=11,
                border_width=1,
                border_color=border_color,
                height=84,
            )

            card.grid(
                row=index,
                column=0,
                padx=3,
                pady=4,
                sticky="ew",
            )

            card.grid_propagate(False)

            self.card_widgets[title] = card

            # ------------------------------------------
            # سربرگ کارت
            # ------------------------------------------

            card_header = ctk.CTkFrame(
                card,
                fg_color="transparent",
            )

            card_header.pack(
                fill="x",
                padx=11,
                pady=(9, 0),
            )

            card_icon = ctk.CTkLabel(
                card_header,
                text="",
                image=create_lucide_image(
                    "file-text",
                    accent,
                    17,
                ),
            )

            card_icon.pack(
                side="right",
                padx=(0, 10),
            )

            card_title = ctk.CTkLabel(
                card_header,
                text=title,
                font=ctk.CTkFont(
                    family="Vazirmatn",
                    size=12,
                    weight="bold",
                ),
                text_color=accent,
            )

            card_title.pack(
                side="right",
            )

            # ------------------------------------------
            # توضیحات کارت
            # ------------------------------------------

            card_description = ctk.CTkLabel(
                card,
                text=subtitle,
                font=ctk.CTkFont(
                    family="Vazirmatn",
                    size=9,
                ),
                text_color=subtitle_color,
                wraplength=230,
                justify="right",
            )

            card_description.pack(
                anchor="e",
                padx=12,
                pady=(5, 0),
            )

            card.configure(
                cursor="hand2" if active else "arrow",
            )

            # ------------------------------------------
            # رویداد اجرای کارت
            # ------------------------------------------

            if active:

                invoke = lambda event, item=item: self._run_card(item)

                card.bind(
                    "<Button-1>",
                    invoke,
                )

                for child in card.winfo_children():

                    child.configure(
                        cursor="hand2",
                    )

                    child.bind(
                        "<Button-1>",
                        invoke,
                    )

                    for nested in child.winfo_children():

                        nested.configure(
                            cursor="hand2",
                        )

                        nested.bind(
                            "<Button-1>",
                            invoke,
                        )

            else:

                for child in card.winfo_children():

                    child.configure(
                        cursor="arrow",
                    )

                    for nested in child.winfo_children():

                        nested.configure(
                            cursor="arrow",
                        )

            # ------------------------------------------
            # تنظیمات کارت
            # ------------------------------------------

            if item.settings is not None and active:

                settings_btn(
                    card,
                    COLORS["primary"],
                    COLORS["primary_hover"],
                    COLORS["white"],
                    lambda item=item: item.settings(self),
                )

        # ----------------------------------------------
        # اسکرول موس و تاچ‌پد
        # ----------------------------------------------

        self._active_cards = cards

        if not getattr(
            self,
            "_mousewheel_initialized",
            False,
        ):

            self._wheel_remainder = 0

            def on_mousewheel(event):

                try:

                    active_cards = self._active_cards
                    canvas = active_cards._parent_canvas

                    widget = self.winfo_containing(
                        event.x_root,
                        event.y_root,
                    )

                    # اسکرول فقط زمانی اجرا شود که نشانگر
                    # روی ناحیه کارت‌ها قرار دارد.
                    while widget is not None:

                        if widget == active_cards:
                            break

                        widget = getattr(
                            widget,
                            "master",
                            None,
                        )

                    else:
                        return

                    if getattr(event, "num", None) == 4:

                        canvas.yview_scroll(
                            -6,
                            "units",
                        )

                    elif getattr(event, "num", None) == 5:

                        canvas.yview_scroll(
                            6,
                            "units",
                        )

                    elif event.delta:

                        delta = event.delta

                        if abs(delta) >= 120:

                            steps = -int(delta / 120) * 25

                            canvas.yview_scroll(
                                steps,
                                "units",
                            )

                        else:

                            self._wheel_remainder -= delta * 2

                            steps = int(self._wheel_remainder)

                            if steps:

                                self._wheel_remainder -= steps

                                canvas.yview_scroll(
                                    steps,
                                    "units",
                                )

                    return "break"

                except Exception:
                    return

            self.bind_all(
                "<MouseWheel>",
                on_mousewheel,
                add="+",
            )

            self.bind_all(
                "<Button-4>",
                on_mousewheel,
                add="+",
            )

            self.bind_all(
                "<Button-5>",
                on_mousewheel,
                add="+",
            )

            self._mousewheel_initialized = True

    # --------------------------------------------------
    # وضعیت اتصال
    # --------------------------------------------------

    def update_status(
        self,
        text,
        is_connected=True,
        doc_name=None,
    ):
        """نمایش وضعیت سند و مدیریت چراغ اتصال."""

        if self._status_after_id is not None:

            try:
                self.after_cancel(
                    self._status_after_id,
                )

            except Exception:
                pass

            self._status_after_id = None

        self._status_connected = bool(is_connected)

        if self._status_connected:

            label = f"وضعیت: متصل به {doc_name}" if doc_name else text

            self.status_text.configure(
                text=label,
            )

            self._status_led_bright = True

            self.status_dot.configure(
                text_color=COLORS["success"],
            )

            self._pulse_status_led()

        else:

            self.status_text.configure(
                text=text or "وضعیت: سندی متصل نیست",
            )

            self.status_dot.configure(
                text_color="#9CA3AF",
            )

    def _pulse_status_led(self):

        if not self._status_connected or not self.status_dot.winfo_exists():
            return

        self._status_led_bright = not self._status_led_bright

        color = "#22C55E" if self._status_led_bright else "#A7DCC2"

        self.status_dot.configure(
            text_color=color,
        )

        self._status_after_id = self.after(
            700,
            self._pulse_status_led,
        )

    # --------------------------------------------------
    # اجرای کارت
    # --------------------------------------------------

    def _run_card(self, item):
        """اجرای فرمان کارت؛ خطای یک قابلیت کل برنامه را نمی‌بندد."""

        if not self.auth_token and item.title not in PUBLIC_CARDS:
            return

        try:

            if item.anchor:

                item.command(
                    self,
                    self.card_widgets[item.title],
                )

            else:

                item.command(self)

        except Exception:

            traceback.print_exc()

            self.update_status(
                f"خطا در اجرای «{item.title}»",
                is_connected=False,
            )
