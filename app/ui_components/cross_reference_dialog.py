"""پنجرهٔ درج ارجاع: همهٔ شکل‌ها، جدول‌ها و معادله‌ها در یک فهرست."""

from tkinter import messagebox

import customtkinter as ctk
import win32gui

from .. import theme
from ..features.cross_reference import (
    LABEL_EQUATION,
    LABEL_FIGURE,
    LABEL_TABLE,
    generate_preview,
    get_caption_items,
    insert_cross_reference,
)
from ..undo import undo_group

# ترتیب و عنوان بخش‌ها در فهرست
_SECTIONS = [
    (LABEL_FIGURE, "شکل‌ها"),
    (LABEL_TABLE, "جدول‌ها"),
    (LABEL_EQUATION, "معادله‌ها"),
]

_MAX_TEXT = 60

_instance = None


def open_cross_reference_dialog(app):
    """پنجره را باز می‌کند؛ اگر از قبل باز است فقط آن را جلو می‌آورد."""

    global _instance

    if _instance is not None:
        try:
            if _instance.window.winfo_exists():
                _instance.window.lift()
                _instance.refresh()
                return
        except Exception:
            pass

    _instance = CrossReferenceDialog(app)


class CrossReferenceDialog:
    """پنجرهٔ غیرمودال برای درج چند ارجاع پشت‌سرهم."""

    def __init__(self, app):
        self.app = app
        self.items = {}
        self.selected = None
        self._row_buttons = {}

        self.paren_var = ctk.BooleanVar(value=False)
        self.link_var = ctk.BooleanVar(value=True)

        self.window = ctk.CTkToplevel(app)
        self.window.title("درج ارجاع")
        self.window.resizable(False, False)
        self.window.configure(fg_color=theme.GRAY_LIGHT)
        self.window.attributes("-topmost", True)
        self.window.transient(app)
        self.window.protocol("WM_DELETE_WINDOW", self.close)

        self._build_ui()
        self._center_window()
        self.refresh()

    # ------------------------------------------------------------------ UI

    def _center_window(self):
        """قرار دادن پنجره در مرکز Microsoft Word."""

        self.window.update_idletasks()

        w = 440
        h = 560

        try:
            word_hwnd = self.app.word_hwnd

            if not word_hwnd or not win32gui.IsWindow(word_hwnd):
                raise RuntimeError("پنجره Word در دسترس نیست.")

            left, top, right, bottom = win32gui.GetWindowRect(word_hwnd)

            word_width = right - left
            word_height = bottom - top

            x = left + (word_width - w) // 2
            y = top + (word_height - h) // 2

        except Exception:
            x = self.app.winfo_rootx() + (self.app.winfo_width() - w) // 2

            y = self.app.winfo_rooty() + (self.app.winfo_height() - h) // 2

        self.window.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        """ساخت رابط کاربری."""

        main = ctk.CTkFrame(
            self.window,
            fg_color="transparent",
        )
        main.pack(
            fill="both",
            expand=True,
            padx=16,
            pady=16,
        )

        ctk.CTkLabel(
            main,
            text="درج ارجاع",
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=18,
                weight="bold",
            ),
            text_color=theme.TEXT_LIGHT,
        ).pack(pady=(0, 4))

        ctk.CTkLabel(
            main,
            text="یک مورد را از فهرست انتخاب کنید",
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=13,
            ),
            text_color=theme.MUTED_LIGHT,
        ).pack(pady=(0, 10))

        self.list_frame = ctk.CTkScrollableFrame(
            main,
            fg_color=theme.WHITE,
            border_width=1,
            border_color=theme.BORDER,
            height=300,
            scrollbar_button_color="#C5C5D5",
            scrollbar_button_hover_color="#AFAFC3",
        )
        self.list_frame.pack(
            fill="both",
            expand=True,
        )

        options = ctk.CTkFrame(
            main,
            fg_color="transparent",
        )
        options.pack(
            fill="x",
            pady=(10, 0),
        )

        self.paren_check = ctk.CTkCheckBox(
            options,
            text="با پرانتز (فقط معادله)",
            variable=self.paren_var,
            command=self._update_preview,
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=13,
            ),
            text_color=theme.TEXT_LIGHT,
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            border_color=theme.BORDER,
        )
        self.paren_check.pack(
            anchor="e",
            pady=2,
        )

        ctk.CTkCheckBox(
            options,
            text="درج به‌صورت لینک (Ctrl+کلیک)",
            variable=self.link_var,
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=13,
            ),
            text_color=theme.TEXT_LIGHT,
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            border_color=theme.BORDER,
        ).pack(
            anchor="e",
            pady=2,
        )

        self.preview_label = ctk.CTkLabel(
            main,
            text="",
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=14,
            ),
            text_color=theme.MUTED_LIGHT,
        )
        self.preview_label.pack(
            pady=(10, 6),
        )

        buttons = ctk.CTkFrame(
            main,
            fg_color="transparent",
        )
        buttons.pack(fill="x")

        self.insert_btn = ctk.CTkButton(
            buttons,
            text="درج ارجاع",
            command=self._insert,
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=13,
            ),
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            text_color=theme.WHITE,
            state="disabled",
        )
        self.insert_btn.pack(
            side="right",
            expand=True,
            fill="x",
            padx=(6, 0),
        )

        ctk.CTkButton(
            buttons,
            text="به‌روزرسانی فهرست",
            command=self.refresh,
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=12,
            ),
            fg_color=theme.GRAY,
            hover_color=theme.BORDER,
            text_color=theme.TEXT_LIGHT,
        ).pack(
            side="right",
            expand=True,
            fill="x",
            padx=(6, 0),
        )

        ctk.CTkButton(
            buttons,
            text="بستن",
            command=self.close,
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=13,
            ),
            fg_color=theme.GRAY,
            hover_color=theme.BORDER,
            text_color=theme.TEXT_LIGHT,
        ).pack(
            side="right",
            expand=True,
            fill="x",
        )

    # ------------------------------------------------------------ منطق فهرست

    def refresh(self):
        """همهٔ عنوان‌ها را دوباره از سند می‌خواند و فهرست را می‌سازد."""

        self.items = {}

        try:
            doc = self.app.engine.ensure_ready()

            for label, _title in _SECTIONS:
                self.items[label] = get_caption_items(doc, label)

        except Exception as e:
            self.items = {}

            messagebox.showerror(
                "خطا در خواندن عنوان‌ها",
                str(e),
                parent=self.window,
            )

        # اگر مورد انتخاب‌شده دیگر در سند نیست، انتخاب را پاک کن
        if self.selected is not None:
            label, index = self.selected

            valid = {i for i, _ in self.items.get(label, [])}

            if index not in valid:
                self.selected = None

        self._render_items()
        self._update_preview()

    def _render_items(self):
        """ساخت فهرست شکل‌ها، جدول‌ها و معادله‌ها."""

        for child in self.list_frame.winfo_children():
            child.destroy()

        self._row_buttons = {}

        if not any(self.items.get(label) for label, _ in _SECTIONS):
            ctk.CTkLabel(
                self.list_frame,
                text="هنوز هیچ شکل، جدول یا معادله‌ای\nبا عنوان در سند نیست.",
                font=ctk.CTkFont(
                    family=theme.FONT_FAMILY,
                    size=13,
                ),
                text_color=theme.MUTED_LIGHT,
            ).pack(pady=30)

            return

        for label, title in _SECTIONS:
            entries = self.items.get(label, [])

            ctk.CTkLabel(
                self.list_frame,
                text=f"{title} ({len(entries)})",
                font=ctk.CTkFont(
                    family=theme.FONT_FAMILY,
                    size=14,
                    weight="bold",
                ),
                text_color=theme.PRIMARY,
                anchor="e",
            ).pack(
                fill="x",
                padx=6,
                pady=(10, 2),
            )

            if not entries:
                ctk.CTkLabel(
                    self.list_frame,
                    text="موردی نیست",
                    font=ctk.CTkFont(
                        family=theme.FONT_FAMILY,
                        size=12,
                    ),
                    text_color=theme.MUTED_LIGHT,
                    anchor="e",
                ).pack(
                    fill="x",
                    padx=12,
                )

                continue

            for index, text in entries:
                text = " ".join(str(text).split())

                if len(text) > _MAX_TEXT:
                    text = text[: _MAX_TEXT - 1] + "…"

                btn = ctk.CTkButton(
                    self.list_frame,
                    text=text,
                    anchor="e",
                    font=ctk.CTkFont(
                        family=theme.FONT_FAMILY,
                        size=13,
                    ),
                    fg_color="transparent",
                    hover_color=theme.PRIMARY_LIGHT,
                    text_color=theme.TEXT_LIGHT,
                    command=lambda lb=label, i=index: self._select(lb, i),
                )

                btn.pack(
                    fill="x",
                    pady=1,
                )

                self._row_buttons[(label, index)] = btn

        self._highlight()

    def _select(self, label, index):
        """انتخاب یک مورد از فهرست."""

        self.selected = (label, index)

        # پرانتز: برای معادله خودکار روشن، برای شکل و جدول خاموش
        self.paren_var.set(label == LABEL_EQUATION)

        self._highlight()
        self._update_preview()

    def _highlight(self):
        """مشخص کردن مورد انتخاب‌شده."""

        for key, btn in self._row_buttons.items():
            selected = key == self.selected

            btn.configure(
                fg_color=(theme.PRIMARY if selected else "transparent"),
                text_color=(theme.WHITE if selected else theme.TEXT_LIGHT),
            )

    def _update_preview(self):
        """به‌روزرسانی پیش‌نمایش ارجاع."""

        if self.selected is None:
            self.preview_label.configure(text="هنوز موردی انتخاب نشده")

            self.insert_btn.configure(state="disabled")
            self.paren_check.configure(state="disabled")

            return

        label, index = self.selected

        # چک‌باکس پرانتز فقط برای معادله قابل تغییر است
        if label == LABEL_EQUATION:
            self.paren_check.configure(state="normal")
        else:
            self.paren_var.set(False)
            self.paren_check.configure(state="disabled")

        preview = generate_preview(
            label,
            index,
            self.paren_var.get(),
        )

        self.preview_label.configure(text=f"پیش‌نمایش: {preview}")

        self.insert_btn.configure(state="normal")

    # ----------------------------------------------------------------- درج

    def _insert(self):
        """درج ارجاع انتخاب‌شده در Word."""

        if self.selected is None:
            return

        label, index = self.selected

        try:
            doc = self.app.engine.ensure_ready()
            word = self.app.engine.word

            with undo_group(word, "درج ارجاع"):
                insert_cross_reference(
                    doc,
                    word.Selection,
                    label,
                    index,
                    insert_as_hyperlink=self.link_var.get(),
                    with_parentheses=self.paren_var.get(),
                )

            word.Visible = True
            word.Activate()

        except Exception as e:
            messagebox.showerror(
                "خطا در درج ارجاع",
                str(e),
                parent=self.window,
            )

    def close(self):
        """بستن پنجره."""

        global _instance

        _instance = None

        self.window.destroy()
