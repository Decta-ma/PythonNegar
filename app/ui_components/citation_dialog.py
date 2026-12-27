"""پنجره درج منبع."""

import customtkinter as ctk
import tkinter.messagebox as messagebox
import win32gui

from .. import theme


class CitationDialog(ctk.CTkToplevel):
    """پنجره انتخاب و درج منبع."""

    def __init__(self, app, sources):
        super().__init__(app)

        self.app = app
        self.sources = sources
        self.filtered_sources = list(sources)
        self.selected_source = None

        self.title("درج منبع")
        self.geometry("400x540")
        self.minsize(360, 500)
        self.configure(fg_color=theme.GRAY_LIGHT)

        self.transient(app)

        self._build_ui()
        self._refresh_source_list()

        self._center_window()

        # جلوگیری از تعامل با سایر بخش‌های PythonNegar
        self.grab_set()
        self.focus_force()
        self.lift()

    # ---------------------------------------------------------- UI

    def _build_ui(self):
        """ساخت رابط کاربری."""

        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        normal_font = ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=14,
            weight="normal",
        )

        # ------------------------------ header

        header = ctk.CTkFrame(
            self,
            fg_color="transparent",
            height=45,
        )
        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=15,
            pady=(12, 0),
        )

        header.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            header,
            text="درج منبع",
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=18,
                weight="bold",
            ),
            text_color=theme.TEXT_LIGHT,
            anchor="e",
        )
        title.grid(row=0, column=0, sticky="e")

        refresh_button = ctk.CTkButton(
            header,
            text="↻",
            width=38,
            height=32,
            font=ctk.CTkFont(size=25),
            fg_color=theme.PRIMARY_LIGHT,
            hover_color="#E2E2FF",
            text_color=theme.PRIMARY,
            command=self._refresh_sources,
        )
        refresh_button.grid(row=0, column=1, padx=(8, 4))

        # ------------------------------ search

        self.search_var = ctk.StringVar()

        self.search_entry = ctk.CTkEntry(
            self,
            textvariable=self.search_var,
            placeholder_text="جستجو در منابع...",
            height=40,
            justify="right",
            font=normal_font,
            fg_color=theme.WHITE,
            border_color=theme.BORDER,
            text_color=theme.TEXT_LIGHT,
            placeholder_text_color=theme.MUTED_LIGHT,
        )
        self.search_entry.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=15,
            pady=(10, 8),
        )

        self.search_var.trace_add(
            "write",
            self._on_search_changed,
        )

        # ------------------------------ source list

        self.source_list = ctk.CTkScrollableFrame(
            self,
            fg_color=theme.WHITE,
            scrollbar_button_color="#C5C5D5",
            scrollbar_button_hover_color="#AFAFC3",
        )
        self.source_list.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=15,
            pady=(0, 10),
        )

        # ------------------------------ details

        details = ctk.CTkFrame(
            self,
            fg_color=theme.WHITE,
            border_width=1,
            border_color=theme.BORDER,
            corner_radius=10,
        )
        details.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=15,
            pady=(0, 10),
        )

        details.grid_columnconfigure(0, weight=1)

        self.title_label = self._create_detail_row(details, 0, "عنوان")

        self.author_label = self._create_detail_row(details, 1, "نویسنده(ها)")

        self.type_label = self._create_detail_row(details, 2, "نوع منبع")

        # ------------------------------ parenthesis

        self.parentheses_var = ctk.BooleanVar(value=True)

        parentheses_switch = ctk.CTkSwitch(
            self,
            text="ارجاع داخل پرانتز باشد",
            variable=self.parentheses_var,
            font=normal_font,
            text_color=theme.TEXT_LIGHT,
            progress_color=theme.PRIMARY,
            button_color="#B8B8C8",
            button_hover_color="#A3A3B5",
            fg_color="#858697",
        )
        parentheses_switch.grid(
            row=4,
            column=0,
            sticky="w",
            padx=15,
            pady=(0, 12),
        )

        # ------------------------------ insert

        insert_button = ctk.CTkButton(
            self,
            text="درج منبع",
            height=42,
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=14,
                weight="bold",
            ),
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            text_color=theme.WHITE,
            corner_radius=9,
            command=self._insert_citation,
        )
        insert_button.grid(
            row=5,
            column=0,
            sticky="ew",
            padx=15,
            pady=(0, 15),
        )

    # ---------------------------------------------------------- helpers

    def _create_detail_row(self, parent, row, label_text):
        """ساخت ردیف اطلاعات؛ برچسب راست و مقدار چپ."""

        label_font = ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=14,
            weight="bold",
        )

        value_font = ctk.CTkFont(
            family=theme.FONT_FAMILY,
            size=14,
            weight="normal",
        )

        value = ctk.CTkLabel(
            parent,
            text="-",
            font=value_font,
            text_color=theme.TEXT_LIGHT,
            anchor="w",
            justify="left",
        )
        value.grid(
            row=row,
            column=0,
            sticky="w",
            padx=(12, 8),
            pady=(10 if row == 0 else 4, 4),
        )

        label = ctk.CTkLabel(
            parent,
            text=label_text,
            font=label_font,
            text_color=theme.TEXT_LIGHT,
            anchor="e",
            justify="right",
        )
        label.grid(
            row=row,
            column=1,
            sticky="e",
            padx=(8, 12),
            pady=(10 if row == 0 else 4, 4),
        )

        parent.grid_columnconfigure(0, weight=1)

        return value

    @staticmethod
    def _clean_text(value):
        """پاک‌سازی متن دریافتی از Word."""

        return str(value or "").replace("\u200b", "").strip()

    # ---------------------------------------------------------- sources

    def _refresh_sources(self):
        """دریافت دوباره منابع از Word."""

        try:
            self.sources = self.app.engine.get_citation_sources()
            self._on_search_changed()
            self._clear_details()

        except Exception as exc:
            self._show_error(f"خطا هنگام دریافت منابع:\n{exc}")

    def _refresh_source_list(self):
        """نمایش منابع فعلی."""

        for widget in self.source_list.winfo_children():
            widget.destroy()

        if not self.filtered_sources:
            empty_label = ctk.CTkLabel(
                self.source_list,
                text="منبعی پیدا نشد.",
                font=ctk.CTkFont(
                    family=theme.FONT_FAMILY,
                    size=14,
                ),
                text_color=theme.MUTED_LIGHT,
            )
            empty_label.pack(pady=30)
            return

        for source in self.filtered_sources:
            self._create_source_item(source)

    def _create_source_item(self, source):
        """ساخت آیتم منبع با عنوان، نویسنده و نوع منبع."""

        title = self._clean_text(source.get("title")) or "بدون عنوان"
        author = self._clean_text(source.get("author")) or "نامشخص"
        source_type = self._clean_text(source.get("type")) or "نامشخص"

        item = ctk.CTkFrame(
            self.source_list,
            fg_color=theme.GRAY_LIGHT,
            corner_radius=8,
            cursor="hand2",
        )

        item.pack(
            fill="x",
            padx=10,
            pady=7,
        )

        # اطلاعات هر ردیف
        rows = [
            (":عنوان", title),
            (":نویسنده", author),
            (":نوع منبع", source_type),
        ]

        for index, (label_text, value_text) in enumerate(rows):
            row = ctk.CTkFrame(
                item,
                fg_color="transparent",
            )
            row.pack(
                fill="x",
                padx=12,
                pady=(9 if index == 0 else 3, 0 if index < 2 else 9),
            )

            label = ctk.CTkLabel(
                row,
                text=label_text,
                font=ctk.CTkFont(
                    family=theme.FONT_FAMILY,
                    size=13,
                    weight="bold",
                ),
                text_color=theme.PRIMARY,
                anchor="e",
            )
            label.pack(side="right")

            value = ctk.CTkLabel(
                row,
                text=value_text,
                font=ctk.CTkFont(
                    family=theme.FONT_FAMILY,
                    size=13,
                ),
                text_color=theme.TEXT_LIGHT,
                anchor="e",
                justify="right",
            )
            value.pack(side="right", padx=(0, 12))

        # حفظ قابلیت کلیک روی تمام قسمت‌های کارت
        def select(_event=None, s=source):
            self._select_source(s)

        widgets = [item]
        for row in item.winfo_children():
            widgets.append(row)
            widgets.extend(row.winfo_children())

        for widget in widgets:
            widget.bind("<Button-1>", select)
            widget.bind(
                "<Enter>",
                lambda _event, frame=item: frame.configure(
                    fg_color=theme.PRIMARY_LIGHT
                ),
            )
            widget.bind(
                "<Leave>",
                lambda _event, frame=item: frame.configure(fg_color=theme.GRAY_LIGHT),
            )

    # ---------------------------------------------------------- search

    def _on_search_changed(self, *_):
        """فیلتر منابع بر اساس متن جستجو."""

        query = self.search_var.get().strip().lower()

        if not query:
            self.filtered_sources = list(self.sources)
        else:
            self.filtered_sources = [
                source
                for source in self.sources
                if query in self._clean_text(source.get("title")).lower()
                or query in self._clean_text(source.get("author")).lower()
                or query in self._clean_text(source.get("year")).lower()
                or query in self._clean_text(source.get("type")).lower()
            ]

        self._refresh_source_list()

    # ---------------------------------------------------------- selection

    def _select_source(self, source):
        """انتخاب منبع."""

        self.selected_source = source

        self.title_label.configure(text=self._clean_text(source.get("title")) or "-")

        self.author_label.configure(text=self._clean_text(source.get("author")) or "-")

        self.type_label.configure(text=self._clean_text(source.get("type")) or "-")

    def _clear_details(self):
        """پاک کردن اطلاعات منبع انتخاب‌شده."""

        self.selected_source = None

        self.title_label.configure(text="-")
        self.author_label.configure(text="-")
        self.type_label.configure(text="-")

    # ---------------------------------------------------------- insert

    def _insert_citation(self):
        """درج منبع انتخاب‌شده در Word."""

        import traceback

        if not self.selected_source:
            self._show_error("لطفاً ابتدا یک منبع را انتخاب کنید.")
            return

        try:
            self.app.engine.insert_citation(
                source_tag=self.selected_source["tag"],
                parenthesized=self.parentheses_var.get(),
            )
            self.destroy()

        except Exception as exc:
            traceback.print_exc()

            self._show_error(f"خطا هنگام درج منبع:\n{type(exc).__name__}: {exc}")

    # ---------------------------------------------------------- errors

    def _show_error(self, message):
        """نمایش خطا."""

        messagebox.showerror(
            "درج منبع",
            message,
            parent=self,
        )

    # ---------------------------------------------------------- positioning

    def _center_window(self):
        """قرار دادن پنجره دقیقاً در مرکز Microsoft Word."""

        self.update_idletasks()

        width = 550
        height = 600

        try:
            word_hwnd = self.app.word_hwnd

            if not word_hwnd or not win32gui.IsWindow(word_hwnd):
                raise RuntimeError("پنجره Word در دسترس نیست.")

            left, top, right, bottom = win32gui.GetWindowRect(word_hwnd)

            word_width = right - left
            word_height = bottom - top

            x = left + (word_width - width) // 2
            y = top + (word_height - height) // 2

        except Exception:
            x = self.app.winfo_rootx() + (self.app.winfo_width() - width) // 2

            y = self.app.winfo_rooty() + (self.app.winfo_height() - height) // 2

        self.geometry(f"{width}x{height}+{x}+{y}")
