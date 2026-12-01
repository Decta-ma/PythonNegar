"""پنجره درج منبع."""

import customtkinter as ctk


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

        self.transient(app)
        self.grab_set()

        self._build_ui()
        self._refresh_source_list()
        self._center_window()

    # ---------------------------------------------------------- UI

    def _build_ui(self):
        """ساخت رابط کاربری."""

        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        normal_font = ctk.CTkFont(size=14, weight="normal")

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
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="e",
        )
        title.grid(row=0, column=0, sticky="w")

        refresh_button = ctk.CTkButton(
            header,
            text="↻",
            width=38,
            height=32,
            font=ctk.CTkFont(size=20),
            command=self._refresh_sources,
        )
        refresh_button.grid(row=0, column=1, padx=(8, 4))

        close_button = ctk.CTkButton(
            header,
            text="×",
            width=38,
            height=32,
            font=ctk.CTkFont(size=20),
            fg_color="transparent",
            hover_color=("gray85", "gray25"),
            text_color=("gray20", "gray85"),
            command=self.destroy,
        )
        close_button.grid(row=0, column=2)

        # ------------------------------ search

        self.search_var = ctk.StringVar()

        self.search_entry = ctk.CTkEntry(
            self,
            textvariable=self.search_var,
            placeholder_text="جستجو",
            height=40,
            justify="right",
            font=normal_font,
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
            fg_color=("gray95", "#101D3F"),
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
            fg_color=("gray92", "#16264D"),
        )
        details.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=15,
            pady=(0, 10),
        )

        details.grid_columnconfigure(0, weight=1)

        self.title_label = self._create_detail_row(details, 0, "عنوان:")

        self.author_label = self._create_detail_row(details, 1, "نویسنده(ها):")

        self.type_label = self._create_detail_row(details, 2, "نوع منبع:")

        # ------------------------------ parenthesis

        self.parentheses_var = ctk.BooleanVar(value=True)

        parentheses_switch = ctk.CTkSwitch(
            self,
            text="ارجاع داخل پرانتز باشد",
            variable=self.parentheses_var,
            font=normal_font,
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
            font=normal_font,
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

        label_font = ctk.CTkFont(size=14, weight="bold")
        value_font = ctk.CTkFont(size=14, weight="normal")

        # مقدار در سمت چپ با فونت معمولی
        value = ctk.CTkLabel(
            parent,
            text="-",
            font=value_font,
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

        # برچسب در سمت راست با فونت بولد
        label = ctk.CTkLabel(
            parent,
            text=label_text,
            font=label_font,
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
                font=ctk.CTkFont(size=14, weight="normal"),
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

        item_text = (
            f"عنوان: {title}\n" f"نویسنده: {author}\n" f"نوع منبع: {source_type}"
        )

        item = ctk.CTkButton(
            self.source_list,
            text=item_text,
            anchor="e",
            height=82,
            font=ctk.CTkFont(size=14, weight="normal"),
            fg_color="transparent",
            hover_color=("gray85", "#1D356B"),
            text_color=("gray10", "gray90"),
            command=lambda s=source: self._select_source(s),
        )

        item.pack(
            fill="x",
            padx=10,
            pady=7,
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
            print("\n========== CITATION INSERT ==========")
            print("Selected source:", self.selected_source)
            print("Source tag:", self.selected_source.get("tag"))

            self.app.engine.insert_citation(
                source_tag=self.selected_source["tag"],
                parenthesized=self.parentheses_var.get(),
            )

            print("Citation inserted successfully.")
            self.destroy()

        except Exception as exc:
            print("\n========== CITATION ERROR ==========")
            traceback.print_exc()

            self._show_error(f"خطا هنگام درج منبع:\n{type(exc).__name__}: {exc}")

    # ---------------------------------------------------------- errors

    def _show_error(self, message):
        """نمایش خطا."""

        import tkinter.messagebox as messagebox

        messagebox.showerror(
            "درج منبع",
            message,
            parent=self,
        )

    # ---------------------------------------------------------- positioning

    def _center_window(self):
        """قرار دادن پنجره در مرکز صفحه."""

        self.update_idletasks()

        width = self.winfo_width()
        height = self.winfo_height()

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        x = (screen_width - width) // 2
        y = (screen_height - height) // 2

        self.geometry(f"{width}x{height}+{x}+{y}")
