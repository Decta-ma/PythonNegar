"""رابط کاربری گرافیکی PythonNegar با پنل عمودی متصل به Word."""

import traceback
import tkinter as tk
from functools import lru_cache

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
    from .ui_components.loader import PageLoader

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
    from app.ui_components.loader import PageLoader


print("LOADED UI:", __file__)


ctk.ThemeManager.theme["CTkFont"]["family"] = theme.FONT_FAMILY
features.load_all()

# --------------------------------------------------
# ابعاد و ظاهر (مقادیر منطقی؛ CTk خودش با DPI مقیاسشان می‌کند)
# --------------------------------------------------

# رنگ کلیدی شفاف: هر جای پنجره که این رنگ باشد، شفاف و کلیک‌خور است.
# این رنگ نباید در هیچ ویجت دیگری استفاده شود.
KEY_COLOR = "#FEFEFE"

# سایهٔ شبیه‌سازی‌شده: حلقه‌های تو در تو از بیرون (روشن) به داخل (تیره‌تر)
SHADOW_RINGS = ("#F8F8FB", "#F2F2F7", "#ECECF2", "#E7E7EE")

# نوار آیکون‌ها
RAIL_BUTTON_SIZE = 40
RAIL_RADIUS = (
    27  # نصف عرض کارت نوار => کاملاً گرد (COLLAPSED_WIDTH منهای ۱۰، تقسیم بر ۲)
)

# کارت اصلی
CARD_RADIUS = 16
CONTENT_TOP_OFFSET = 14  # کارت اصلی کمی پایین‌تر از نوار شروع می‌شود

# کارت‌های فهرست
CARD_HEIGHT = 68
CARD_ICON_BOX = 38
CARD_TEXT_INSET = CARD_ICON_BOX + 30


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
    "book": [
        [
            (4, 19.5),
            (4, 4.5),
            (4.7, 2.8),
            (6.5, 2),
            (19, 2),
            (20, 3),
            (20, 21),
            (19, 22),
            (6.5, 22),
            (5.2, 21.5),
            (4.3, 20.5),
            (4, 19.5),
            (4.3, 18.5),
            (5.2, 17.5),
            (6.5, 17),
            (20, 17),
        ],
    ],
    "square-pen": [
        [
            (12, 3),
            (5, 3),
            (3, 5),
            (3, 19),
            (5, 21),
            (19, 21),
            (21, 19),
            (21, 12),
        ],
        [
            (18.4, 2.6),
            (19.5, 2.2),
            (21, 2.5),
            (22, 4),
            (21.5, 5.6),
            (12.5, 14.6),
            (11.6, 15.5),
            (10.7, 15.9),
            (7.8, 16.8),
            (7.2, 16.2),
            (8.1, 13.3),
            (8.5, 12.4),
            (18.4, 2.6),
        ],
    ],
    "x": [
        [(18, 6), (6, 18)],
        [(6, 6), (18, 18)],
    ],
}


def _draw_paths(draw, paths, color, offset, scale, stroke):
    """رسم مسیرهای آیکون با سر و اتصال گرد (مثل Lucide)."""

    radius = stroke / 2

    for path in paths:

        points = [(offset + x * scale, offset + y * scale) for x, y in path]

        draw.line(
            points,
            fill=color,
            width=max(round(stroke), 1),
            joint="curve",
        )

        for px, py in points:
            draw.ellipse(
                (px - radius, py - radius, px + radius, py + radius),
                fill=color,
            )


@lru_cache(maxsize=None)
def create_lucide_image(icon_name, color, size=20):
    """رسم آیکون Lucide با Pillow و تبدیل آن به CTkImage (با کش)."""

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

    _draw_paths(draw, paths, color, 0, scale, 1.8 * scale)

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


# حالت‌های دکمهٔ گردِ نوار آیکون‌ها
RAIL_STATES = {
    "normal": {
        "fill": theme.WHITE,
        "border": theme.RAIL_BORDER,
        "icon": theme.PRIMARY,
    },
    "hover": {
        "fill": theme.PRIMARY_LIGHT,
        "border": theme.BORDER,
        "icon": theme.PRIMARY,
    },
    "active": {
        "fill": theme.PRIMARY,
        "border": theme.PRIMARY,
        "icon": theme.WHITE,
    },
}


@lru_cache(maxsize=None)
def create_rail_button_image(icon_name, state, size=RAIL_BUTTON_SIZE):
    """دکمهٔ گرد کامل (حاشیه + پس‌زمینه + آیکون) در یک تصویر.

    چون همه‌چیز در یک تصویر است، آیکون همیشه دقیقاً وسط دایره می‌ماند.
    """

    style = RAIL_STATES[state]

    scale = 8
    px = size * scale

    image = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    border = max(round(1.2 * scale), 1)

    draw.ellipse((0, 0, px - 1, px - 1), fill=style["border"])
    draw.ellipse(
        (border, border, px - 1 - border, px - 1 - border),
        fill=style["fill"],
    )

    paths = LUCIDE_DRAWINGS.get(icon_name)

    if paths:
        icon_px = size * 0.5 * scale
        offset = (px - icon_px) / 2
        k = icon_px / 24

        _draw_paths(draw, paths, style["icon"], offset, k, 1.9 * k)

    image = image.resize((size * 2, size * 2), Image.Resampling.LANCZOS)

    return ctk.CTkImage(
        light_image=image,
        dark_image=image,
        size=(size, size),
    )


@lru_cache(maxsize=None)
def create_card_icon_image(color, size=CARD_ICON_BOX):
    """آیکون کارت: مربع گرد با حاشیهٔ رنگی و آیکون کتاب داخل آن."""

    scale = 8
    px = size * scale

    image = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    stroke = round(1.6 * scale)
    half = stroke / 2

    draw.rounded_rectangle(
        (half, half, px - half - 1, px - half - 1),
        radius=round(size * 0.24 * scale),
        outline=color,
        width=stroke,
    )

    icon_px = size * 0.52 * scale
    offset = (px - icon_px) / 2
    k = icon_px / 24

    _draw_paths(draw, LUCIDE_DRAWINGS["book"], color, offset, k, 1.8 * k)

    image = image.resize((size * 2, size * 2), Image.Resampling.LANCZOS)

    return ctk.CTkImage(
        light_image=image,
        dark_image=image,
        size=(size, size),
    )


def build_shadowed_card(parent, radius, fg_color=theme.WHITE):
    """کارت گرد با سایهٔ ملایم شبیه‌سازی‌شده.

    سایهٔ واقعی روی پنجرهٔ شفاف ممکن نیست؛ به‌جای آن چند حلقهٔ تو در تو
    (از روشن به تیره) دور کارت ساخته می‌شود. حلقه‌ها در پایین کمی ضخیم‌ترند.
    """

    host = parent
    count = len(SHADOW_RINGS)

    for index, color in enumerate(SHADOW_RINGS):

        ring = ctk.CTkFrame(
            host,
            fg_color=color,
            corner_radius=radius + count - index,
            border_width=0,
        )

        ring.pack(
            fill="both",
            expand=True,
            padx=1,
            pady=(1, 2),
        )

        host = ring

    card = ctk.CTkFrame(
        host,
        fg_color=fg_color,
        corner_radius=radius,
        border_width=0,
    )

    card.pack(
        fill="both",
        expand=True,
        padx=1,
        pady=(1, 2),
    )

    return card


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
    "ویراستاری": "square-pen",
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
            text_color=theme.WHITE,
            fg_color=theme.TEXT_LIGHT,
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

        self.configure(fg_color=KEY_COLOR)
        self.attributes("-transparentcolor", KEY_COLOR)

        self.expanded = False
        self.word_hwnd = None

        self._status_after_id = None
        self._status_connected = False

        self.current_tab = None
        self.tab_buttons = {}
        self.tooltip_objects = {}

        self.setup_ui()

        # ساخت لودر مشترک
        self.page_loader = PageLoader(
            self.root_frame,
            theme,
        )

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

    def show_page_loader(self, message="لطفاً کمی صبر کنید..."):
        self.page_loader.show(
            self.content,
            message,
        )

    def hide_page_loader(self):
        self.page_loader.hide()

    def report_callback_exception(self, exc, val, tb):
        """نادیده گرفتن خطای بی‌ضررِ کارهای تأخیریِ ویجت‌های حذف‌شده."""

        if isinstance(val, tk.TclError) and "invalid command name" in str(val):
            return

        traceback.print_exception(exc, val, tb)

    # --------------------------------------------------
    # رابط اصلی
    # --------------------------------------------------

    def setup_ui(self):

        # ----------------------------------------------
        # نوار آیکون‌ها (قرص عمودی سمت راست)
        # ----------------------------------------------

        self.toggle_strip = ctk.CTkFrame(
            self,
            width=COLLAPSED_WIDTH,
            fg_color=KEY_COLOR,
            corner_radius=0,
        )

        self.toggle_strip.pack_propagate(False)

        rail = build_shadowed_card(
            self.toggle_strip,
            RAIL_RADIUS,
        )

        self.rail_card = rail

        # فاصله بالای اولین دکمه
        ctk.CTkFrame(
            rail,
            height=8,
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

            button = ctk.CTkLabel(
                rail,
                text="",
                image=create_rail_button_image(
                    icon_name,
                    "normal",
                    RAIL_BUTTON_SIZE,
                ),
                width=RAIL_BUTTON_SIZE,
                height=RAIL_BUTTON_SIZE,
                corner_radius=0,
                fg_color="transparent",
            )

            button.configure(cursor="hand2")

            button.pack(
                pady=6,
            )

            self.tab_buttons[tab_name] = button

            button.bind(
                "<Button-1>",
                lambda event, name=tab_name: self.show_tab(name),
                add="+",
            )

            button.bind(
                "<Enter>",
                lambda event, name=tab_name: self._set_toolbar_icon_hover(name, True),
                add="+",
            )

            button.bind(
                "<Leave>",
                lambda event, name=tab_name: self._on_rail_leave(name),
                add="+",
            )

            self.tooltip_objects[tab_name] = ToolbarTooltip(
                button,
                tab_name,
            )

        # ----------------------------------------------
        # کارت اصلی سمت چپ
        # ----------------------------------------------

        self.content_frame = ctk.CTkFrame(
            self,
            width=120,
            fg_color=KEY_COLOR,
            corner_radius=0,
        )

        self.content_frame.pack_propagate(False)

        # کارت اصلی کمی پایین‌تر از نوار شروع می‌شود
        ctk.CTkFrame(
            self.content_frame,
            height=CONTENT_TOP_OFFSET,
            fg_color=KEY_COLOR,
            corner_radius=0,
        ).pack(fill="x")

        self.root_frame = build_shadowed_card(
            self.content_frame,
            CARD_RADIUS,
        )

        self.root_frame.bind(
            "<Button-1>",
            self._close_on_empty_click,
            add="+",
        )

        # ----------------------------------------------
        # هدر
        # ----------------------------------------------

        self.header = ctk.CTkFrame(
            self.root_frame,
            fg_color=theme.WHITE,
            corner_radius=0,
            height=50,
        )

        self.header.pack(
            side="top",
            fill="x",
            padx=12,
            pady=(10, 0),
        )

        self.header.pack_propagate(False)

        # دکمهٔ بستن: فقط یک آیکون X سمت چپ، هم‌تراز عنوان
        self.close_button = ctk.CTkLabel(
            self.header,
            text="",
            image=create_lucide_image(
                "x",
                theme.PRIMARY,
                18,
            ),
            width=24,
            height=24,
            fg_color="transparent",
        )

        self.close_button.configure(cursor="hand2")

        self.close_button.pack(
            side="left",
            anchor="n",
            pady=(8, 0),
        )

        self.close_button.bind(
            "<Button-1>",
            lambda event: self._close_content_panel(),
            add="+",
        )

        # عنوان و توضیحات زیر هم، راست‌چین
        title_box = ctk.CTkFrame(
            self.header,
            fg_color="transparent",
        )

        title_box.pack(
            side="right",
            fill="both",
            expand=True,
        )

        self.header_title = ctk.CTkLabel(
            title_box,
            text="مقاله‌نگار",
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=20,
                weight="bold",
            ),
            text_color=theme.TEXT_LIGHT,
        )

        self.header_title.pack(
            anchor="e",
            pady=(6, 0),
        )

        self.header_description = ctk.CTkLabel(
            title_box,
            text="دستیار قالب‌بندی و نگارش اسناد دانشگاهی",
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=10,
            ),
            text_color=theme.PRIMARY,
            wraplength=200,
            justify="right",
            anchor="e",
        )

        self.header_description.pack(
            anchor="e",
        )

        # جداکننده زیر هدر
        ctk.CTkFrame(
            self.root_frame,
            height=1,
            fg_color="#E5E7EB",
            corner_radius=0,
        ).pack(
            side="top",
            fill="x",
            padx=12,
            pady=(8, 0),
        )

        # ----------------------------------------------
        # فوتر
        # ----------------------------------------------

        self.footer = ctk.CTkFrame(
            self.root_frame,
            fg_color=theme.WHITE,
            corner_radius=0,
            height=20,
        )

        self.footer.pack(
            side="bottom",
            fill="x",
            padx=12,
            pady=(0, 8),
        )

        self.footer.pack_propagate(False)

        footer_row = ctk.CTkFrame(
            self.footer,
            fg_color="transparent",
        )

        footer_row.pack(
            fill="both",
            expand=True,
        )

        self.status_dot = ctk.CTkLabel(
            footer_row,
            text="●",
            font=ctk.CTkFont(size=9),
            text_color="#9CA3AF",
        )

        self.status_dot.pack(
            side="left",
            padx=(0, 4),
        )

        self.status_text = ctk.CTkLabel(
            footer_row,
            text="وضعیت: سندی متصل نیست",
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=9,
            ),
            text_color=theme.TEXT_LIGHT,
            wraplength=120,
            justify="left",
        )

        self.status_text.pack(
            side="left",
        )

        self.version_label = ctk.CTkLabel(
            footer_row,
            text=f"نسخه {APP_VERSION}",
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=9,
            ),
            text_color=theme.TEXT_LIGHT,
        )

        self.version_label.pack(
            side="right",
        )

        # جداکننده بالای فوتر
        ctk.CTkFrame(
            self.root_frame,
            height=1,
            fg_color="#E5E7EB",
            corner_radius=0,
        ).pack(
            side="bottom",
            fill="x",
            padx=12,
        )

        # ----------------------------------------------
        # محتوای مرکزی (فهرست کارت‌ها)
        # ----------------------------------------------

        self.content = ctk.CTkFrame(
            self.root_frame,
            fg_color=theme.WHITE,
            corner_radius=0,
        )

        self.content.pack(
            side="top",
            fill="both",
            expand=True,
            padx=2,
            pady=(4, 4),
        )

        self.page_loader = PageLoader(
            self.root_frame,
            theme,
        )

        self.content.bind(
            "<Button-1>",
            self._close_on_empty_click,
            add="+",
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
    # ابزارهای ظاهری
    # --------------------------------------------------

    def _fit_wrap(self, label, real_width):
        """شکستن خودکار متن توضیحات کارت بر اساس عرض واقعی کارت."""

        try:
            scale = self._get_window_scaling()
        except Exception:
            scale = 1.0

        label.configure(
            wraplength=max(int(real_width / scale) - CARD_TEXT_INSET - 10, 80),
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

    def _style_toolbar_button(self, tab_name, hovered=False):
        """تصویر دکمهٔ یک تب را بر اساس وضعیت (عادی، hover، فعال) تنظیم می‌کند."""

        button = self.tab_buttons.get(tab_name)

        if button is None:
            return

        if self.current_tab == tab_name:
            state = "active"
        elif hovered:
            state = "hover"
        else:
            state = "normal"

        button.configure(
            image=create_rail_button_image(
                TAB_ICONS.get(tab_name, "file-text"),
                state,
                RAIL_BUTTON_SIZE,
            ),
        )

    def _set_toolbar_icon_hover(self, tab_name, is_hovered):
        """تغییر ظاهر آیکون هنگام ورود و خروج نشانگر موس."""

        self._style_toolbar_button(tab_name, is_hovered)

    def _on_rail_leave(self, tab_name):
        """خروج موس؛ اگر هنوز داخل دکمه است (رد شدن بین لایه‌ها) نادیده گرفته می‌شود."""

        button = self.tab_buttons.get(tab_name)

        if button is None:
            return

        x, y = button.winfo_pointerxy()
        left = button.winfo_rootx()
        top = button.winfo_rooty()

        if (
            left <= x < left + button.winfo_width()
            and top <= y < top + button.winfo_height()
        ):
            return

        self._set_toolbar_icon_hover(tab_name, False)

    def _update_toolbar_state(self, active_tab):
        """تغییر ظاهر آیکون فعال و غیرفعال."""

        for name in self.tab_buttons:
            self._style_toolbar_button(name)

    # --------------------------------------------------
    # نمایش تب و کارت‌ها
    # --------------------------------------------------

    def show_tab(self, tab_name):
        self.show_page_loader("در حال آماده‌سازی صفحه...")

        try:
            self.current_tab = tab_name

            # در صورت بسته بودن، صفحه باز شود.
            if not self.expanded:
                self._toggle_docked_panel()

            self._update_toolbar_state(tab_name)

            # پاک کردن محتوای قبلی
            for widget in self.content.winfo_children():
                widget.destroy()

            # ----------------------------------------------
            # ناحیه اسکرول کارت‌ها
            # ----------------------------------------------

            cards = ctk.CTkScrollableFrame(
                self.content,
                fg_color="transparent",
                scrollbar_fg_color=theme.GRAY_LIGHT,
                scrollbar_button_color="#C7C7D4",
                scrollbar_button_hover_color=theme.PRIMARY,
                corner_radius=0,
            )

            # اسکرول‌بار عریض‌تر
            try:
                cards._scrollbar.configure(width=13)
            except Exception:
                pass

            cards.pack(
                fill="both",
                expand=True,
                padx=2,
                pady=(4, 2),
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

                card_bg = theme.WHITE if active else theme.GRAY
                accent = theme.PRIMARY if active else theme.DISABLED
                title_color = theme.TEXT_LIGHT if active else theme.DISABLED
                subtitle_color = "#9A9AAB" if active else "#A5A5AF"
                border_color = theme.CARD_BORDER if active else theme.BORDER

                # ------------------------------------------
                # قاب کارت
                # ------------------------------------------

                card = ctk.CTkFrame(
                    cards,
                    fg_color=card_bg,
                    corner_radius=14,
                    border_width=2,
                    border_color=border_color,
                    height=CARD_HEIGHT,
                )

                card.grid(
                    row=index,
                    column=0,
                    padx=2,
                    pady=4,
                    sticky="ew",
                )

                card.pack_propagate(False)

                self.card_widgets[title] = card

                # ------------------------------------------
                # آیکون کارت
                # ------------------------------------------

                card_icon = ctk.CTkLabel(
                    card,
                    text="",
                    image=create_card_icon_image(accent),
                    width=CARD_ICON_BOX,
                    height=CARD_ICON_BOX,
                    fg_color="transparent",
                )

                card_icon.place(
                    relx=1.0,
                    x=-8,
                    y=7,
                    anchor="ne",
                )

                # ------------------------------------------
                # عنوان و توضیحات
                # ------------------------------------------

                text_box = ctk.CTkFrame(
                    card,
                    fg_color="transparent",
                    height=CARD_HEIGHT - 20,
                )

                text_box.pack_propagate(False)

                text_box.pack(
                    fill="x",
                    padx=(10, CARD_TEXT_INSET - 10),
                    pady=(13, 0),
                )

                card_title = ctk.CTkLabel(
                    text_box,
                    text=title,
                    font=ctk.CTkFont(
                        family="Vazirmatn",
                        size=13,
                        weight="bold",
                    ),
                    text_color=title_color,
                )

                card_title.pack(
                    anchor="e",
                )

                card_description = ctk.CTkLabel(
                    text_box,
                    text=subtitle,
                    font=ctk.CTkFont(
                        family="Vazirmatn",
                        size=10,
                    ),
                    text_color=subtitle_color,
                    wraplength=140,
                    justify="right",
                )

                card_description.pack(
                    anchor="e",
                    pady=(1, 0),
                )

                # هماهنگی عرض متن با عرض واقعی کارت
                card.bind(
                    "<Configure>",
                    lambda event, label=card_description: self._fit_wrap(
                        label,
                        event.width,
                    ),
                    add="+",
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
                        theme.PRIMARY,
                        theme.PRIMARY_HOVER,
                        theme.WHITE,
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

                        # اسکرول فقط روی ناحیه کارت‌ها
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

        finally:
            # در هر شرایطی لودر مخفی می‌شود.
            self.hide_page_loader()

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
                text_color=theme.SUCCESS,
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

        if not self.auth_token and item.title not in PUBLIC_CARDS:
            return

        self.show_page_loader(f"در حال اجرای «{item.title}»...")

        try:
            self.update_idletasks()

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

        finally:
            self.hide_page_loader()
