"""صفحهٔ ورود اطلاعات مقاله و نویسنده‌ها (داخل همان پنجرهٔ اصلی، با انیمیشن موج)."""

import math
import re
import tkinter as tk
from ..glass_dropdown import GlassDropdown
import customtkinter as ctk
from .message_dialog import show_error, ask_yes_no
from .. import theme
from .keyboard_layout import switch_layout

from ..rtl_cursor import enable_rtl_cursor
from app.article.validators import extract_orcid_chars, format_orcid

from ..article.validators import (
    validate_authors,
    validate_required_text,
    normalize_orcid,
)
from ..article.wizard import build_author

# ---------------------------------------------------------------- رنگ‌ها
# تمام رنگ‌های رابط از پالت مرکزی پروژه گرفته می‌شوند.
ACCENT = theme.PRIMARY
ACCENT_DARK = theme.PRIMARY_HOVER
ACCENT_HOVER = theme.PRIMARY_HOVER
ACCENT_SOFT = theme.PRIMARY_LIGHT
PAGE_BG = theme.WHITE
CARD_BG = theme.GRAY_LIGHT
ENTRY_BG = theme.WHITE
ENTRY_BORDER = theme.BORDER
ERROR = theme.ERROR
ERROR_TEXT = theme.PRIMARY
TEXT = theme.TEXT_LIGHT
MUTED = theme.MUTED_LIGHT
ON_ACCENT = theme.WHITE
RING = theme.PRIMARY_HOVER

_UNIVERSITY_TYPES = {"دولتی": "dolati", "آزاد": "azad"}

_AUTHOR_ROWS = [
    ("name", "نام", "Name"),
    ("degree", "مرتبه علمی", "Degree"),
    ("group", "گروه", "Group"),
    ("faculty", "دانشکده", "Faculty"),
    ("university", "دانشگاه", "University"),
    ("city", "شهر", "City"),
]

# (پیشوند کلید فرم، برچسب فارسی، برچسب انگلیسی). کلیدها با build_author و
# build_affiliation یکی‌اند؛ مثلاً "degree" دو کلید degree_fa و degree_en می‌سازد.


def _font(size=13, bold=False):
    return ctk.CTkFont(
        family=theme.FONT_FAMILY, size=size, weight="bold" if bold else "normal"
    )

def _make_entry(parent, lang, placeholder=""):
    """ورودی متن: فارسی راست‌چین، انگلیسی چپ‌چین."""
    entry = ctk.CTkEntry(
        parent,
        height=34,
        font=_font(11),
        justify="right" if lang == "fa" else "left",
        fg_color=ENTRY_BG,
        border_color=ENTRY_BORDER,
        text_color=TEXT,
        placeholder_text=placeholder,
        placeholder_text_color=MUTED,
    )

    entry.bind(
        "<FocusIn>",
        lambda _event, lng=lang: switch_layout(lng),
        add="+",
    )

    if lang == "fa":
        enable_rtl_cursor(entry)

    return entry


_ORCID_NAV_KEYS = {
    "Left", "Right", "Up", "Down", "Home", "End",
    "Tab", "Shift_L", "Shift_R", "Control_L", "Control_R",
}


def _on_orcid_key_release(event, entry):
    if event.keysym in _ORCID_NAV_KEYS:
        return
    text = entry.get()
    formatted = format_orcid(extract_orcid_chars(text))
    if text != formatted:
        entry.delete(0, "end")
        entry.insert(0, formatted)

def _field(parent, label, lang, required=False):
    """ساخت فیلد ورودی با متن راهنما داخل خود فیلد."""
    box = ctk.CTkFrame(parent, fg_color="transparent")

    display_label = f"{label} *" if required else label

    entry = _make_entry(box, lang, placeholder=display_label)
    entry.pack(fill="x")

    return box, entry


class _UniversitySelect(ctk.CTkButton):
    """لیست دولتی / آزاد با منوی شیشه‌ای."""

    def __init__(self, master):
        super().__init__(
            master,
            width=120,
            height=30,
            corner_radius=8,
            font=_font(11),
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            text_color=theme.WHITE,
            command=self._open,
        )
        self.set("دولتی")

    def get(self):
        return self._choice

    def set(self, value):
        self._choice = value
        self.configure(text=f"▾   {value}")

    def _open(self):
            menu = GlassDropdown(
                self.winfo_toplevel(),
                self,
                [(name, None) for name in _UNIVERSITY_TYPES],
                on_select=lambda path: self.set(path[0]),
                scale=ctk.ScalingTracker.get_widget_scaling(self),
            )
            menu.MIN_W = 0    # هم‌عرض دکمه
            menu.ROW_H = 28   # ارتفاع هر گزینه
            menu.PAD = 4
            menu.RADIUS = 10
            menu.open()

def _set_placeholder(entry, label, required=False):
    """متن راهنمای فیلد را تنظیم می‌کند؛ ستاره برای فیلد اجباری."""
    entry.configure(placeholder_text=f"{label} *" if required else label)


class AuthorBlock(ctk.CTkFrame):
    """کادر اطلاعات یک نویسنده: ستون انگلیسی (چپ) و ستون فارسی (راست)."""

    def __init__(self, master, on_remove):
        super().__init__(
            master,
            fg_color=CARD_BG,
            corner_radius=12,
            border_width=1,
            border_color=theme.CARD_BORDER,
        )
        self.entries = {}
        self.field_boxes = {}
        self.columnconfigure(0, weight=1, uniform="col")
        self.columnconfigure(1, weight=1, uniform="col")

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=12, pady=(10, 4))
        self.title_label = ctk.CTkLabel(
            header, text="", font=_font(14, True), text_color=theme.PRIMARY
        )
        self.title_label.pack(side="right")
        ctk.CTkButton(
            header,
            text="حذف",
            width=60,
            height=28,
            font=_font(12),
            fg_color="#de0505",
            hover_color="#cb0303",
            text_color=theme.WHITE,
            command=lambda: on_remove(self),
        ).pack(side="left")

        for row, (key, label_fa, label_en) in enumerate(_AUTHOR_ROWS, start=2):
            required = key == "name"
            box_en, entry_en = _field(self, label_en, "en", required=required)
            box_en.grid(row=row, column=0, sticky="ew", padx=(8, 4), pady=4)
            box_fa, entry_fa = _field(self, label_fa, "fa", required=required)
            box_fa.grid(row=row, column=1, sticky="ew", padx=(4, 8), pady=4)
            self.entries[f"{key}_en"] = entry_en
            self.entries[f"{key}_fa"] = entry_fa
            self.field_boxes[f"{key}_en"] = box_en
            self.field_boxes[f"{key}_fa"] = box_fa

        box_email, entry_email = _field(self, "Email", "en")
        box_email.grid(
            row=len(_AUTHOR_ROWS) + 2, column=0, sticky="ew", padx=(12, 6), pady=4
        )
        self.entries["email"] = entry_email

        box_orcid, entry_orcid = _field(self, "ORCID", "en")
        box_orcid.grid(
            row=len(_AUTHOR_ROWS) + 2, column=1, sticky="ew", padx=(6, 12), pady=4
        )
        self.entries["orcid"] = entry_orcid

        options = ctk.CTkFrame(self, fg_color="transparent")
        options.grid(
            row=len(_AUTHOR_ROWS) + 3,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=12,
            pady=(4, 12),
        )
        self.is_responsible = ctk.CTkCheckBox(
            options,
            text="نویسندهٔ مسئول",
            font=_font(11),
            text_color=TEXT,
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            border_color=theme.BORDER,
            checkbox_width=20,
            checkbox_height=20,
        )
        self.is_responsible.pack(side="right")

        # کنترل واحد نوع دانشگاه (تنها منبع حقیقت برای نوع دانشگاه)
        self.university_type = ctk.CTkOptionMenu(
            options,
            values=list(_UNIVERSITY_TYPES.keys()),
            width=120,
            font=_font(11),
            text_color=TEXT,
            fg_color=theme.PRIMARY,
            button_color=theme.PRIMARY_HOVER,
            button_hover_color=theme.PRIMARY_HOVER,
            command=self._on_university_type_change,
        )
        self.university_type.set("دولتی")
        self.university_type.pack(side="right", padx=(0, 12))

        self._apply_university_layout("dolati")

    def _on_university_type_change(self, choice):
        self._apply_university_layout(_UNIVERSITY_TYPES.get(choice, "dolati"))

    def _apply_university_layout(self, kind):
        """فیلدها را مطابق نوع دانشگاه (مثل SetAzadUniversityState در C#) تنظیم می‌کند."""
        is_azad = kind == "azad"

        if is_azad:
            faculty_fa, faculty_en = "نام واحد", "Branch"
        else:
            faculty_fa, faculty_en = "دانشکده", "Faculty"

        _set_placeholder(self.entries["faculty_fa"], faculty_fa, required=True)
        _set_placeholder(self.entries["faculty_en"], faculty_en, required=True)
        _set_placeholder(self.entries["university_fa"], "دانشگاه", required=not is_azad)
        _set_placeholder(self.entries["university_en"], "University", required=not is_azad)

        for lang in ("fa", "en"):
            box = self.field_boxes[f"university_{lang}"]
            if is_azad:
                box.grid_remove()
            else:
                box.grid()

    def reset_university_type(self):
        self.university_type.set("دولتی")
        self._apply_university_layout("dolati")

    def set_number(self, number):
        self.title_label.configure(text=f"نویسنده {number}")

    def get(self):
        """دیکشنری خام این نویسنده؛ همان ورودی build_author."""
        data = {key: entry.get() for key, entry in self.entries.items()}
        data["university_type"] = _UNIVERSITY_TYPES.get(self.university_type.get(), "")
        data["is_responsible"] = bool(self.is_responsible.get())
        return data


class ArticlePage(ctk.CTkFrame):
    """صفحهٔ فرم مقاله. با تأیید، on_submit(form) صدا زده می‌شود."""

    def __init__(self, master, app, journal, on_submit, tab):
        super().__init__(master, fg_color=PAGE_BG, corner_radius=0)
        self.app = app
        self.journal = journal
        self.on_submit = on_submit
        self.tab = tab
        self.blocks = []

        top = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0, height=58)
        top.pack(fill="x")
        top.pack_propagate(False)

        # دکمه بازگشت در سمت چپ
        # ctk.CTkButton(
        # top,
        # text="بازگشت",
        # width=80,
        # height=30,
        # font=_font(11),
        # fg_color="transparent",
        # border_width=1,
        # border_color=theme.PRIMARY,
        # hover_color=theme.PRIMARY_LIGHT,
        # text_color=theme.PRIMARY,
        # command=self.go_back,
        # ).pack(anchor="w", pady=(0, 3))

        # عنوان در سمت راست
        ctk.CTkLabel(
            top,
            text=f"اطلاعات مقاله\n{journal['name']}",
            font=_font(11, True),
            text_color=theme.TEXT_LIGHT,
            justify="right",
            anchor="e",
            wraplength=220,
        ).pack(anchor="e", pady=0, padx=(0, 10))

        box_fa, self.title_fa = _field(self, "عنوان فارسی مقاله", "fa", required=True)
        box_fa.pack(fill="x", padx=10, pady=(10, 0))
        box_en, self.title_en = _field(self, "Article title (English)", "en")
        box_en.pack(fill="x", padx=10, pady=(8, 0))
        self._bind_entry_navigation(self.title_fa)
        self._bind_entry_navigation(self.title_en)

        self.title_fa.bind(
            "<KeyRelease>",
            lambda event: self._restore_entry_border(
                self.title_fa,
                lambda value: not validate_required_text(value),
            ),
            add="+",
        )

        # نوار پایین اول pack می‌شود تا دکمه‌ها همیشه در دسترس باشند.
        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(side="bottom", fill="x", padx=10, pady=10)

        ctk.CTkButton(
            bottom,
            text="ساخت مقاله",
            height=35,
            font=_font(12, True),
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            text_color=theme.WHITE,
            command=self.submit,
        ).pack(fill="x")

        # بخش اسکرول اطلاعات نویسنده‌ها
        self.authors_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            height=520,
        )

        ctk.CTkButton(
            bottom,
            text="افزودن نویسنده",
            height=35,
            font=_font(12, True),
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            text_color=theme.WHITE,
            command=self.add_author,
        ).pack(fill="x", pady=(8, 0))

        self.authors_frame.pack(
            fill="both",
            expand=True,
            padx=6,
            pady=0,
        )

        self.add_author()

    # ------------------------------------------------------------- ناوبری
    def go_back(self):
        from .journal_selection import show_journal_selection

        show_journal_selection(self.app, self.tab)

    def _bind_entry_navigation(self, entry):
        entry.bind(
            "<Tab>",
            lambda event, widget=entry: self._move_entry_focus(widget, 1),
            add="+",
        )
        entry.bind(
            "<Shift-Tab>",
            lambda event, widget=entry: self._move_entry_focus(widget, -1),
            add="+",
        )

    def _get_focus_order(self):
        """ترتیب حرکت بین فیلدها؛ ابتدا فارسی، سپس انگلیسی در هر ردیف."""
        entries = [self.title_fa, self.title_en]

        for block in self.blocks:
            for key, _, _ in _AUTHOR_ROWS:
                entries.append(block.entries[f"{key}_fa"])
                entries.append(block.entries[f"{key}_en"])

            entries.append(block.entries["email"])
            entries.append(block.entries["orcid"])

        return entries

    def _move_entry_focus(self, current, direction):
        entries = self._get_focus_order()

        try:
            index = entries.index(current)
        except ValueError:
            return

        next_index = index + direction

        if 0 <= next_index < len(entries):
            entries[next_index].focus_set()
            return "break"

    # ------------------------------------------------------------- نویسنده‌ها
    def add_author(self):
        block = AuthorBlock(
            self.authors_frame,
            on_remove=self.remove_author,
            on_responsible=self.set_responsible,
        )
        block.pack(fill="x", pady=6, padx=2)
        self.blocks.append(block)

        # با فوکوس هر فیلد (مثلاً با Tab)، ناحیه تا دیده شدن آن اسکرول می‌شود
        for entry in block.entries.values():
            entry.bind(
                "<FocusIn>",
                lambda event, widget=entry: self._scroll_to_widget(widget),
                add="+",
            )

            # بازگرداندن رنگ نام نویسنده هنگام معتبر شدن
            if entry in (
                block.entries["name_fa"],
                block.entries["name_en"],
            ):
                entry.bind(
                    "<KeyRelease>",
                    lambda event, widget=entry: self._restore_entry_border(
                        widget,
                        lambda value: not validate_required_text(value),
                    ),
                    add="+",
                )

            # اعتبارسنجی ایمیل هنگام تایپ
            if entry == block.entries["email"]:
                entry.bind(
                    "<KeyRelease>",
                    lambda event, widget=entry: self._restore_entry_border(
                        widget,
                        lambda value: re.fullmatch(
                            r"[^@\s]+@[^@\s]+\.[^@\s]{2,}",
                            value,
                        ),
                    ),
                    add="+",
                )

            self._bind_entry_navigation(entry)

        self._renumber()

    def set_responsible(self, block):
        """هر مقاله فقط یک نویسندهٔ مسئول دارد."""
        if not block.is_responsible.get():
            return

        current = next(
            (b for b in self.blocks
             if b is not block and b.is_responsible.get()),
            None,
        )
        if current is None:
            return

        number = self.blocks.index(current) + 1
        if ask_yes_no(
            self,
            "نویسندهٔ مسئول",
            f"نویسندهٔ {number} نویسندهٔ مسئول است.\n"
            "آیا می‌خواهید نویسندهٔ مسئول را تغییر دهید؟",
        ):
            current.is_responsible.deselect()
            block.reset_university_type()
        else:
            block.is_responsible.deselect()
            block.reset_university_type()

            
    def remove_author(self, block):
        if len(self.blocks) == 1:
            show_error(self, "نویسنده", "حداقل یک نویسنده لازم است.")
            return
        self.blocks.remove(block)
        block.destroy()
        self._renumber()

    def _renumber(self):
        for number, block in enumerate(self.blocks, start=1):
            block.set_number(number)

        # ------------------------------------------------------------- اسکرول با Tab

    def _scroll_to_widget(self, widget):
        """اسکرول ناحیهٔ نویسنده‌ها تا فیلدِ فوکوس‌شده کامل دیده شود."""
        frame = self.authors_frame
        canvas = frame._parent_canvas

        try:
            frame.update_idletasks()

            content_height = frame.winfo_height()
            view_height = canvas.winfo_height()

            if content_height <= view_height:
                return  # همه‌چیز در دید است

            scale = frame._get_widget_scaling()
            margin = round(16 * scale)

            # موقعیت فیلد نسبت به ابتدای محتوا (مستقل از میزان اسکرول فعلی)
            top = widget.winfo_rooty() - frame.winfo_rooty()
            bottom = top + widget.winfo_height()

            view_top = canvas.canvasy(0)
            view_bottom = view_top + view_height

            if top < view_top + margin:
                target = top - margin
            elif bottom > view_bottom - margin:
                target = bottom + margin - view_height
            else:
                return  # از قبل دیده می‌شود

            canvas.yview_moveto(max(0.0, min(1.0, target / content_height)))
        except Exception:
            pass

    # ------------------------------------------------------------- ارسال
    def collect(self):
        """کل فرم را به یک دیکشنری خام تبدیل می‌کند (ورودی build_article_info)."""
        return {
            "journal_id": str(self.journal["id"]),
            "title_fa": self.title_fa.get(),
            "title_en": self.title_en.get(),
            "authors": [block.get() for block in self.blocks],
        }

    def _all_entries(self):
        yield self.title_fa
        yield self.title_en
        for block in self.blocks:
            yield from block.entries.values()

    def _restore_entry_border(self, entry, validator):
        """اگر مقدار فیلد معتبر شد، رنگ قرمز آن را برگردان."""

        value = entry.get().strip()

        if not value or validator(value):
            entry.configure(
                border_color=ENTRY_BORDER,
                placeholder_text_color=MUTED,
            )

    def clear_fields(self):
        """پاک کردن اطلاعات فرم پس از ساخت موفق مقاله."""

        self.title_fa.delete(0, "end")
        self.title_en.delete(0, "end")

        for block in self.blocks:
            for entry in block.entries.values():
                entry.delete(0, "end")
                entry.configure(
                    border_color=ENTRY_BORDER,
                    placeholder_text_color=MUTED,
                )

            block.university_type.set("دولتی")
            block.is_responsible.deselect()
            block.reset_university_type()

        # بازگرداندن رنگ عنوان‌ها به حالت عادی
        self.title_fa.configure(
            border_color=ENTRY_BORDER,
            placeholder_text_color=MUTED,
        )
        self.title_en.configure(
            border_color=ENTRY_BORDER,
            placeholder_text_color=MUTED,
        )

        self.title_fa.focus_set()

    def submit(self):
        # بازگرداندن رنگ تمام فیلدها به حالت عادی
        for entry in self._all_entries():
            entry.configure(
                border_color=ENTRY_BORDER,
                placeholder_text_color=MUTED,
            )

        problems = []

        # عنوان فارسی مقاله الزامی است.
        if validate_required_text(self.title_fa.get()):
            self.title_fa.configure(
                border_color=ERROR,
                placeholder_text_color=ERROR,
            )
            problems.append("عنوان فارسی مقاله را وارد کنید.")

        # حداقل یک نویسنده باید وجود داشته باشد.
        if not self.blocks:
            problems.append("حداقل یک نویسنده لازم است.")

        # جمع‌آوری اطلاعات نویسندگان
        authors = []

        for block in self.blocks:
            authors.append(build_author(block.get()))

        if not any(a.is_responsible for a in authors):
            problems.append("یک نویسنده را به‌عنوان نویسندهٔ مسئول انتخاب کنید.")
        # بررسی اعتبار اطلاعات نویسندگان
        for number, (block, author) in enumerate(zip(self.blocks, authors), start=1):
            author_errors = validate_authors(
                author,
                others=authors,
            )

            if author_errors:
                for message in author_errors:
                    problems.append(f"نویسنده {number}: {message}")

                # مشخص کردن فیلدهای دارای خطا
                for key in ("name_fa", "name_en"):
                    entry = block.entries[key]

                    if validate_required_text(entry.get()):
                        entry.configure(
                            border_color=ERROR,
                            placeholder_text_color=ERROR,
                        )

                email = block.entries["email"].get().strip()

                if (email and not re.fullmatch(
                    r"[^@\s]+@[^@\s]+\.[^@\s]{2,}", email
                )) or (author.is_responsible and not email):

                    block.entries["email"].configure(
                        border_color=ERROR,
                        placeholder_text_color=ERROR,
                    )

                orcid = block.entries["orcid"].get().strip()

                if (orcid and not normalize_orcid(orcid)) or (
                    author.is_responsible and not orcid
                ):
                    block.entries["orcid"].configure(
                        border_color=ERROR,
                        placeholder_text_color=ERROR,
                    )

        # در صورت وجود خطا، ساخت مقاله متوقف شود.
        if problems:
            print("\n--- خطاهای اعتبارسنجی ---")

            for problem in problems:
                print(problem)

            print("------------------------\n")

            show_error(self, "خطا در اطلاعات", "\n".join(problems))

            return

        print("\nاعتبارسنجی با موفقیت انجام شد.")
        print("در حال ارسال اطلاعات به تابع ساخت مقاله...")

        # ارسال اطلاعات برای ساخت مقاله
        self.on_submit(self.collect())


# ---------------------------------------------------------------- انیمیشن موج
def _snapshot(widget):
    """عکس لحظه‌ای از ناحیهٔ ویجت (تا موج روی صفحهٔ قبلی دیده شود). در صورت خطا None."""
    try:
        from PIL import ImageGrab, ImageTk

        x, y = widget.winfo_rootx(), widget.winfo_rooty()
        w, h = widget.winfo_width(), widget.winfo_height()
        return ImageTk.PhotoImage(ImageGrab.grab(bbox=(x, y, x + w, y + h)))
    except Exception:
        return None


def show_article_form(app, journal, on_submit, tab):
    """از نقطهٔ کلیک، دایره‌ای موجی گسترش می‌یابد و صفحهٔ فرم جای محتوا می‌نشیند."""
    content = app.content
    content.update_idletasks()
    width, height = content.winfo_width(), content.winfo_height()

    # نقطهٔ کلیک = جای ماوس نسبت به ناحیهٔ محتوا
    cx = min(max(app.winfo_pointerx() - content.winfo_rootx(), 0), width)
    cy = min(max(app.winfo_pointery() - content.winfo_rooty(), 0), height)

    photo = _snapshot(content)
    canvas = tk.Canvas(content, highlightthickness=0, bd=0, bg=PAGE_BG)
    canvas.place(x=0, y=0, relwidth=1, relheight=1)
    if photo is not None:
        canvas.create_image(0, 0, image=photo, anchor="nw")
        canvas.image = photo  # نگه داشتن مرجع، وگرنه عکس پاک می‌شود

    circle = canvas.create_oval(cx, cy, cx, cy, fill=PAGE_BG, outline="")
    ring = canvas.create_oval(cx, cy, cx, cy, outline=RING, width=3)
    ring2 = canvas.create_oval(cx, cy, cx, cy, outline=ACCENT_SOFT, width=2)

    max_radius = math.hypot(max(cx, width - cx), max(cy, height - cy)) + 20
    steps, delay = 30, 15

    def finish():
        # اول صفحهٔ قبلی پاک می‌شود، بعد صفحهٔ جدید (هم‌رنگ دایره) ساخته می‌شود،
        # و آخر بوم حذف می‌شود تا هیچ پرشی دیده نشود
        for child in content.winfo_children():
            if child is not canvas:
                child.destroy()
        page = ArticlePage(content, app, journal, on_submit, tab)
        page.pack(fill="both", expand=True)
        canvas.destroy()

    def step(i):
        t = i / steps
        radius = max_radius * (1 - (1 - t) ** 3)  # شروع سریع، پایان نرم
        canvas.coords(circle, cx - radius, cy - radius, cx + radius, cy + radius)
        outer = radius + 14
        canvas.coords(ring, cx - outer, cy - outer, cx + outer, cy + outer)
        inner = max(radius - 16, 0)
        canvas.coords(ring2, cx - inner, cy - inner, cx + inner, cy + inner)
        if i < steps:
            canvas.after(delay, step, i + 1)
        else:
            finish()

    step(1)
