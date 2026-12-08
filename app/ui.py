"""رابط کاربری گرافیکی PythonNegar با پنل عمودی متصل به Word."""

import traceback
import tkinter as tk

import customtkinter as ctk
import pythoncom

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

    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from app import features, registry, theme
    from app.word_engine import WordEngine
    from app.word_dock import COLLAPSED_WIDTH, start_docking, toggle_panel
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
    from app.word_dock import COLLAPSED_WIDTH, toggle_panel

print("LOADED UI:", __file__)


ctk.ThemeManager.theme["CTkFont"]["family"] = theme.FONT_FAMILY
features.load_all()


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

        ctk.set_appearance_mode("dark")
        self.configure(fg_color="#0A1124")

        self.expanded = False
        self.word_hwnd = None
        self._status_after_id = None
        self._status_connected = False

        # ابتدا رابط کاربری را به‌طور کامل بساز
        self.setup_ui()

        # شروع در حالت جمع‌شده
        self.content_frame.pack_forget()
        self.toggle_strip.pack(side="right", fill="y")

        # اتصال به Word
        word = self.engine.get_word_app(start_if_missing=True)
        start_docking(self, word)

    def setup_ui(self):
        self.bg = theme.BG
        self.panel = theme.PANEL
        self.panel_light = theme.PANEL_LIGHT
        self.blue = theme.BLUE
        self.blue_hover = theme.BLUE_HOVER
        self.text = theme.TEXT
        self.muted = theme.MUTED
        self.line = theme.LINE

        # --------------------------------------------------
        # نوار کنترلی سمت راست پنل
        # --------------------------------------------------

        self.toggle_strip = ctk.CTkFrame(
            self,
            width=COLLAPSED_WIDTH,
            fg_color=self.panel,
            corner_radius=12,
        )
        self.toggle_strip.pack_propagate(False)

        self.open_button = ctk.CTkButton(
            self.toggle_strip,
            text="‹",
            width=26,
            height=32,
            corner_radius=8,
            font=ctk.CTkFont(size=14),
            fg_color="transparent",
            hover_color="#1E3A8A",
            text_color="#94A3B8",
            command=self._toggle_docked_panel,
        )
        self.open_button.pack(pady=(10, 0))

        # --------------------------------------------------
        # محتوای اصلی پنل
        # --------------------------------------------------

        self.content_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
            corner_radius=14,
        )
        self.content_frame.pack(
            side="left",
            fill="both",
            expand=True,
        )

        # قاب داخلی با فاصله از چهار طرف
        root = ctk.CTkFrame(
            self.content_frame,
            fg_color=self.bg,
            corner_radius=14,
        )
        root.pack(
            fill="both",
            expand=True,
            padx=6,
            pady=6,
        )

        # --------------------------------------------------
        # سربرگ فشرده
        # --------------------------------------------------

        header = ctk.CTkFrame(
            root,
            fg_color=self.panel,
            corner_radius=14,
            height=52,
        )
        header.pack(
            fill="x",
            padx=8,
            pady=(8, 5),
        )
        header.pack_propagate(False)

        # دکمه جمع کردن در سمت چپ
        self.close_button = ctk.CTkButton(
            header,
            text="✕",
            width=24,
            height=24,
            corner_radius=8,
            font=ctk.CTkFont(size=11),
            fg_color="transparent",
            hover_color="#1E3A8A",
            text_color="#94A3B8",
            command=self._toggle_docked_panel,
        )
        self.close_button.pack(
            side="left",
            padx=(10, 0),
        )

        # عنوان در سمت راست
        ctk.CTkLabel(
            header,
            text="مقاله‌نگار",
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=18,
                weight="bold",
            ),
            text_color=self.text,
        ).pack(
            side="right",
            padx=(0, 18),
        )

        # توضیحات در سمت چپ عنوان
        ctk.CTkLabel(
            header,
            text="دستیار قالب‌بندی و نگارش اسناد دانشگاهی",
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=9,
            ),
            text_color="#93C5FD",
            anchor="e",
            justify="right",
        ).pack(
            side="right",
            padx=(0, 18),
        )

        tabs_bar = ctk.CTkFrame(
            root,
            fg_color=self.panel,
            corner_radius=12,
        )
        tabs_bar.pack(
            fill="x",
            padx=8,
            pady=(0, 6),
        )

        self.tab_names = [
            name for name in registry.TAB_NAMES if name not in registry.HIDDEN_TABS
        ]

        self.tab_buttons = {}
        self.tabs_frame = tabs_bar

        # محاسبه تعداد ستون‌ها برای ایجاد دقیقاً سه ردیف
        columns = max(
            1,
            (len(self.tab_names) + 2) // 3,
        )

        # ستون‌ها عرض یکسان داشته باشند
        for column in range(columns):
            tabs_bar.grid_columnconfigure(
                column,
                weight=1,
                uniform="tabs",
            )

        # ساخت دکمه‌های تب
        for index, tab_name in enumerate(self.tab_names):

            row = index // columns
            column = columns - 1 - (index % columns)

            button = ctk.CTkButton(
                tabs_bar,
                text=tab_name,
                width=1,
                height=28,
                corner_radius=7,
                font=ctk.CTkFont(
                    family="Vazirmatn",
                    size=10,
                    weight="bold",
                ),
                fg_color=(self.blue if tab_name == "مقاله‌نگار" else "transparent"),
                hover_color=self.blue_hover,
                text_color=self.text,
                command=lambda name=tab_name: self.show_tab(name),
            )

            button.grid(
                row=row,
                column=column,
                sticky="ew",
                padx=4,
                pady=3,
            )

            self.tab_buttons[tab_name] = button

        # --------------------------------------------------
        # محتوای تب
        # --------------------------------------------------

        self.content = ctk.CTkFrame(
            root,
            fg_color=self.panel,
            corner_radius=14,
            border_width=1,
            border_color=self.line,
        )
        self.content.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=(0, 8),
        )

        # --------------------------------------------------
        # فوتر و وضعیت اتصال
        # --------------------------------------------------

        footer = ctk.CTkFrame(
            root,
            fg_color="transparent",
        )
        footer.pack(
            fill="x",
            padx=10,
            pady=(0, 8),
        )

        # وضعیت اتصال در سمت چپ
        status_frame = ctk.CTkFrame(
            footer,
            fg_color="transparent",
        )
        status_frame.pack(
            side="left",
            anchor="w",
        )

        self.status_dot = ctk.CTkLabel(
            status_frame,
            text="\u25cf",
            font=ctk.CTkFont(size=14),
            text_color="#64748B",
        )
        self.status_dot.pack(
            side="left",
            padx=(0, 6),
        )

        self.status_text = ctk.CTkLabel(
            status_frame,
            text="آمادهٔ کار — ابتدا سند بسازید یا به سند باز ورد متصل شوید",
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=9,
            ),
            text_color=self.muted,
            wraplength=230,
            justify="right",
        )
        self.status_text.pack(
            side="left",
        )

        # نسخه برنامه در سمت راست
        ctk.CTkLabel(
            footer,
            text=f"نسخهٔ {APP_VERSION}",
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=9,
            ),
            text_color=self.muted,
        ).pack(
            side="right",
            anchor="e",
        )
        # --------------------------------------------------
        # راه‌اندازی اولیه تب‌ها و وضعیت
        # --------------------------------------------------

        self.show_tab("مقاله‌نگار")

        self.update_status(
            "وضعیت: سندی متصل نیست",
            is_connected=False,
        )

        if not self.auth_token:
            self.after(300, self.open_login)

    # ------------------------------------------------------------ اتصال پنل
    def _toggle_docked_panel(self):
        if self.word_hwnd is not None:
            toggle_panel(self, self.word_hwnd)

    # ------------------------------------------------------------ وضعیت اتصال
    def update_status(self, text, is_connected=True, doc_name=None):
        """نمایش وضعیت سند و مدیریت چراغ اتصال."""
        if self._status_after_id is not None:
            try:
                self.after_cancel(self._status_after_id)
            except Exception:
                pass
            self._status_after_id = None

        self._status_connected = bool(is_connected)

        if self._status_connected:
            label = f"وضعیت: متصل به {doc_name}" if doc_name else text
            self.status_text.configure(text=label)
            self._status_led_bright = True
            self.status_dot.configure(text_color="#10B981")
            self._pulse_status_led()
        else:
            self.status_text.configure(text=text or "وضعیت: سندی متصل نیست")
            self.status_dot.configure(text_color="#64748B")

    def _pulse_status_led(self):
        if not self._status_connected or not self.status_dot.winfo_exists():
            return

        self._status_led_bright = not self._status_led_bright
        color = "#22C55E" if self._status_led_bright else "#065F46"
        self.status_dot.configure(text_color=color)
        self._status_after_id = self.after(700, self._pulse_status_led)

    # ------------------------------------------------------------ تب‌ها و کارت‌ها

    def show_tab(self, tab_name):
        self.current_tab = tab_name

        for name, button in self.tab_buttons.items():
            button.configure(fg_color=self.blue if name == tab_name else "transparent")

        for widget in self.content.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.content,
            text=tab_name,
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=16,
                weight="bold",
            ),
            text_color="#60A5FA",
        ).pack(anchor="e", padx=12, pady=(12, 6))

        cards = ctk.CTkScrollableFrame(
            self.content,
            fg_color="transparent",
        )
        cards.pack(fill="both", expand=True, padx=8, pady=6)
        cards.grid_columnconfigure(0, weight=1)

        self.card_widgets = {}
        logged_in = bool(self.auth_token)

        for index, item in enumerate(registry.cards_for(tab_name)):
            title, subtitle = item.title, item.subtitle

            active = item.command is not None and (
                logged_in or item.title in PUBLIC_CARDS
            )

            card_bg = self.panel_light if active else theme.DISABLED_BG
            accent = theme.ACTIVE_ACCENT if active else theme.DISABLED_ACCENT
            subtitle_color = theme.ACTIVE_SUBTITLE if active else theme.DISABLED_ACCENT

            card = ctk.CTkFrame(
                cards,
                fg_color=card_bg,
                corner_radius=12,
                border_width=1,
                border_color=(theme.ACTIVE_ACCENT if active else theme.DISABLED_BORDER),
                height=82,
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

            # ردیف آیکون و عنوان
            header = ctk.CTkFrame(
                card,
                fg_color="transparent",
            )
            header.pack(fill="x", padx=10, pady=(8, 0))

            ctk.CTkLabel(
                header,
                text="\u25a6",
                font=ctk.CTkFont(size=20, weight="bold"),
                text_color=accent,
            ).pack(side="right", padx=(14, 0))

            ctk.CTkLabel(
                header,
                text=title,
                font=ctk.CTkFont(
                    family="Vazirmatn",
                    size=14,
                    weight="bold",
                ),
                text_color=accent,
            ).pack(side="right")

            # توضیحات کارت
            ctk.CTkLabel(
                card,
                text=subtitle,
                font=ctk.CTkFont(
                    family="Vazirmatn",
                    size=9,
                ),
                text_color=subtitle_color,
                wraplength=230,
                justify="right",
            ).pack(anchor="e", padx=10, pady=(3, 5))

            card.configure(cursor="hand2" if active else "arrow")

            if active:
                invoke = lambda event, item=item: self._run_card(item)

                card.bind("<Button-1>", invoke)

                for child in card.winfo_children():
                    child.configure(cursor="hand2")
                    child.bind("<Button-1>", invoke)

                    for nested in child.winfo_children():
                        nested.configure(cursor="hand2")
                        nested.bind("<Button-1>", invoke)

            else:
                for child in card.winfo_children():
                    child.configure(cursor="arrow")

                    for nested in child.winfo_children():
                        nested.configure(cursor="arrow")

            if item.settings is not None and active:
                settings_btn(
                    card,
                    self.blue,
                    self.blue_hover,
                    self.text,
                    lambda item=item: item.settings(self),
                )

        # ---------------------------------------------
        # اسکرول موس و تاچ‌پد
        # ---------------------------------------------

        self._active_cards = cards

        if not getattr(self, "_mousewheel_initialized", False):

            self._wheel_remainder = 0

            def on_mousewheel(event):
                try:
                    active_cards = self._active_cards
                    canvas = active_cards._parent_canvas

                    widget = self.winfo_containing(
                        event.x_root,
                        event.y_root,
                    )

                    # بررسی قرار داشتن نشانگر روی کارت‌ها
                    while widget is not None:
                        if widget == active_cards:
                            break

                        widget = getattr(widget, "master", None)
                    else:
                        return

                    if getattr(event, "num", None) == 4:
                        canvas.yview_scroll(-6, "units")

                    elif getattr(event, "num", None) == 5:
                        canvas.yview_scroll(6, "units")

                    elif event.delta:
                        delta = event.delta

                        if abs(delta) >= 120:
                            steps = -int(delta / 120) * 25
                            canvas.yview_scroll(steps, "units")

                        else:
                            self._wheel_remainder -= delta * 2
                            steps = int(self._wheel_remainder)

                            if steps:
                                self._wheel_remainder -= steps
                                canvas.yview_scroll(steps, "units")

                    return "break"

                except Exception:
                    return

            self.bind_all("<MouseWheel>", on_mousewheel, add="+")
            self.bind_all("<Button-4>", on_mousewheel, add="+")
            self.bind_all("<Button-5>", on_mousewheel, add="+")

            self._mousewheel_initialized = True

    # ------------------------------------------------------------ اجرای کارت
    def _run_card(self, item):
        """اجرای فرمان کارت؛ خطای یک قابلیت کل برنامه را نمی‌بندد."""
        if not self.auth_token and item.title not in PUBLIC_CARDS:
            return

        try:
            if item.anchor:
                item.command(self, self.card_widgets[item.title])
            else:
                item.command(self)
        except Exception:
            traceback.print_exc()
            self.update_status(
                f"خطا در اجرای «{item.title}»",
                is_connected=False,
            )
