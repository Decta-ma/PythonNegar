"""مودال مستقل ویرایش اطلاعات سند."""

from app.ui_components.create_doc.steps.step_1_bismillah import (
    BISMILLAH_CHARACTERS, BISMILLAH_FONTS, BISMILLAH_TEMPLATES,
)

BISMILLAH_TAG = "_field_InTheNameOfAllah"
from app.yazd.constants import OTHER_FA
from app.yazd.departments import department_names, get_degrees, group_names
from app.ui_components.create_doc.steps.step_2_document_info import DOCUMENT_TYPE_MAP
import json
import tkinter as tk
import customtkinter as ctk
from app.edit_doc_save import (
    AZAD_EDITABLE_TAGS,
    YAZD_EDITABLE_TAGS,
    build_yazd_values,
    compute_changes,
    load_form_values,
)
from app.docgen.universities.azad_yazd.fields import build_azad_yazd_values
from app.docgen.metadata import VAR_TEMPLATE_KEY, get_variable, set_variable
from tkinter import messagebox
import win32gui

try:
    from .. import theme
    from .form_components import FormEntry, FormSelect
    from ..create_doc.document_info_reader import DocumentInfoReader
    from ..yazd.names import Field
except ImportError:
    from app import theme
    from app.ui_components.form_components import FormEntry, FormSelect


# متغیر سند که کل اطلاعات فرم ساخت در آن ذخیره می‌شود
FORM_VAR = "_variable_id_FormData"


class EditDocModal(ctk.CTkToplevel):

    WIDTH = 750
    HEIGHT = 550
    MIN_WIDTH = 650
    MIN_HEIGHT = 400

    TABS = [
        "بسم‌الله",
        "مشخصات سند",
        "مشخصات تحصیلی",
        "مشخصات تحقیق",
    ]

    # فیلدهای هر تب
    TAB_FIELDS = {
        "بسم‌الله": [
            ("bismillah_template", "متن بسم‌الله"),
        ],
        "اطلاعات دانشگاهی": [
            ("university", "نام دانشگاه"),
            ("faculty", "نام دانشکده"),
            ("department", "نام گروه آموزشی"),
            ("education_level", "مقطع تحصیلی"),
            ("major", "رشته تحصیلی"),
            ("major_english", "رشته تحصیلی به انگلیسی"),
            ("specialization", "گرایش"),
            ("specialization_english", "گرایش به انگلیسی"),
            ("course", "نام درس"),
        ],
        "اطلاعات سند": [
            ("document_name", "نام سند"),
            ("document_template", "قالب سند"),
            ("document_type", "نوع سند"),
        ],
        "اطلاعات پژوهش": [
            ("title", "عنوان پژوهش"),
            ("title_english", "عنوان پژوهش به انگلیسی"),
            ("author_name", "نام نویسنده"),
            ("author_name_english", "نام نویسنده به انگلیسی"),
            ("instructor", "نام استاد راهنما"),
            ("instructor_english", "نام استاد راهنما به انگلیسی"),
            ("presentation_date", "تاریخ ارائه"),
            ("presentation_date_english", "تاریخ ارائه به انگلیسی"),
        ],
    }

    def _fill_academic_selects(self):
        self.university_select.select.configure(values=["دانشگاه یزد"])
        self.faculty_select.select.configure(
            values=department_names(add_other=True), command=self._on_faculty_change
        )
        self._set_group_values(self.faculty.get())

        degrees = get_degrees(DOCUMENT_TYPE_MAP.get(self.document_type.get()))
        self.education_level_select.select.configure(
            values=[degree[0] for degree in degrees]
        )
        self.department_select.select.configure(
            command=lambda _: self._update_custom_fields()
        )

    def _set_group_values(self, faculty):
        groups = group_names(faculty)
        self.department_select.select.configure(values=groups)
        return groups

    def _on_faculty_change(self, faculty):
        groups = self._set_group_values(faculty)
        self.department.set(OTHER_FA if faculty == OTHER_FA else groups[0])
        self._update_custom_fields()

    def __init__(self, app):
        super().__init__(app)

        self.app = app
        self.current_tab = None
        self.tab_buttons = {}
        self.fields = {}

        # متغیرهای نگهداری اطلاعات فرم‌ها

        # تب بسم‌الله
        self.bismillah_template = ctk.StringVar(
            master=self,
            value="قالب نوع اول",
        )

        self.bismillah_char = ctk.StringVar(master=self, value="R")

        # تب مشخصات سند
        self.document_name = ctk.StringVar(master=self)

        self.document_template = ctk.StringVar(
            master=self,
            value="قالب دانشگاهی",
        )

        self.document_type = ctk.StringVar(
            master=self,
            value="تحقیق درسی، موضوع ویژه و گزارش کارورزی",
        )

        # تب مشخصات تحصیلی
        self.university = ctk.StringVar(master=self)
        self.faculty = ctk.StringVar(master=self)
        self.department = ctk.StringVar(master=self)
        self.faculty_custom = ctk.StringVar(master=self)
        self.faculty_custom_english = ctk.StringVar(master=self)
        self.department_custom = ctk.StringVar(master=self)
        self.department_custom_english = ctk.StringVar(master=self)
        self.education_level = ctk.StringVar(master=self)

        self.major = ctk.StringVar(master=self)
        self.major_english = ctk.StringVar(master=self)

        self.specialization = ctk.StringVar(master=self)
        self.specialization_english = ctk.StringVar(master=self)

        # تب مشخصات تحقیق
        self.course = ctk.StringVar(master=self)

        self.document_title = ctk.StringVar(master=self)
        self.title_english = ctk.StringVar(master=self)

        self.author_name = ctk.StringVar(master=self)
        self.author_name_english = ctk.StringVar(master=self)

        self.instructor = ctk.StringVar(master=self)
        self.instructor_english = ctk.StringVar(master=self)

        self.presentation_date = ctk.StringVar(master=self)
        self.presentation_date_english = ctk.StringVar(master=self)

        self.title("ویرایش اطلاعات سند")
        self.geometry(f"{self.WIDTH}x{self.HEIGHT}")
        self.minsize(self.MIN_WIDTH, self.MIN_HEIGHT)
        self.resizable(True, True)

        self.configure(fg_color=theme.WHITE)

        self.transient(app)
        self.protocol("WM_DELETE_WINDOW", self.close)

        self._loaded_fields = {}
        self._load_document_info()

        self._build_ui()
        if self._template_key() == "yazd":
            self._build_custom_fields()
            self._fill_academic_selects()
            self._update_custom_fields()
        # بعد از ساخت ویجت‌ها باید پنهان‌سازی بخش‌های بی‌ربط انجام شود
        self._apply_visibility(self._template_key())
        self._center_on_word()

        self.grab_set()
        self.focus_force()

    # --------------------------------------------------
    # ساخت رابط کاربری
    # --------------------------------------------------

    def _build_custom_fields(self):
        parent = self.major_field.master
        specs = [
            ("faculty_custom", "نام دانشکده", "fa", 6, 1),
            ("faculty_custom_english", "نام دانشکده (انگلیسی)", "en", 6, 0),
            ("department_custom", "نام گروه", "fa", 7, 1),
            ("department_custom_english", "نام گروه (انگلیسی)", "en", 7, 0),
        ]
        self.custom_fields = {}
        for name, label, language, row, column in specs:
            field = FormEntry(
                parent, label=label, width=340, height=42,
                textvariable=getattr(self, name),
                keyboard_language=language, required=False,
            )
            field.grid(row=row, column=column, sticky="ew", padx=6, pady=(10, 0))
            self.custom_fields[name] = field

    def _update_custom_fields(self):
        for name, field in self.custom_fields.items():
            choice = self.faculty if name.startswith("faculty") else self.department
            if choice.get() == OTHER_FA:
                field.grid()
            else:
                field.grid_remove()

    def _build_ui(self):

        # عنوان
        header = ctk.CTkFrame(
            self,
            fg_color="transparent",
            height=55,
        )

        header.pack(
            fill="x",
            padx=25,
            pady=(18, 8),
        )

        header.pack_propagate(False)

        ctk.CTkLabel(
            header,
            text="ویرایش اطلاعات سند",
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=18,
                weight="bold",
            ),
            text_color=theme.TEXT_LIGHT,
        ).pack(
            side="right",
            anchor="center",
        )

        # جداکننده زیر عنوان
        ctk.CTkFrame(
            self,
            height=1,
            fg_color=theme.BORDER,
        ).pack(
            fill="x",
            padx=25,
        )

        # تب‌ها
        self.tabs_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        self.tabs_frame.pack(
            fill="x",
            padx=25,
            pady=(18, 12),
        )

        for index, tab_name in enumerate(self.TABS):

            self.tabs_frame.grid_columnconfigure(
                index,
                weight=1,
                uniform="tabs",
            )

            button = ctk.CTkButton(
                self.tabs_frame,
                text=tab_name,
                height=38,
                corner_radius=9,
                border_width=1,
                border_color=theme.BORDER,
                font=ctk.CTkFont(
                    family=theme.FONT_FAMILY,
                    size=12,
                ),
                fg_color=theme.WHITE,
                hover_color=theme.PRIMARY_LIGHT,
                text_color=theme.TEXT_LIGHT,
                command=lambda name=tab_name: self.show_tab(name),
            )

            button.grid(
                row=0,
                column=len(self.TABS) - 1 - index,
                padx=5,
                sticky="ew",
            )

            self.tab_buttons[tab_name] = button

        # محتوای تب‌ها
        self.tab_content = ctk.CTkFrame(
            self,
            fg_color=theme.WHITE,
            corner_radius=0,
        )

        self.tab_content.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(5, 12),
        )

        self.tab_content.grid_rowconfigure(0, weight=1)
        self.tab_content.grid_columnconfigure(0, weight=1)

        # فریم‌های مستقل هر تب
        self.tab_frames = {}

        for tab_name in self.TABS:

            frame = ctk.CTkFrame(
                self.tab_content,
                fg_color="transparent",
            )

            frame.grid(
                row=0,
                column=0,
                sticky="nsew",
            )

            frame.grid_columnconfigure(0, weight=1)

            self.tab_frames[tab_name] = frame

        # ساخت محتوای تب‌ها
        self._build_bismillah_tab()
        self._build_document_info_tab()
        self._build_academic_info_tab()
        self._build_research_info_tab()

        # فوتر
        ctk.CTkFrame(
            self,
            height=1,
            fg_color=theme.BORDER,
        ).pack(
            fill="x",
            padx=25,
        )

        footer = ctk.CTkFrame(
            self,
            fg_color="transparent",
            height=65,
        )

        footer.pack(
            fill="x",
            padx=25,
            pady=(8, 12),
        )

        footer.pack_propagate(False)

        # دکمه تمام‌عرض
        self.apply_button = ctk.CTkButton(
            footer,
            text="اعمال تغییرات",
            height=20,
            corner_radius=9,
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=15,
                weight="bold",
            ),
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            text_color=theme.WHITE,
            state="normal",
            command=self._apply_changes,
        )

        self.apply_button.pack(
            fill="both",
            expand=True,
        )

        self.show_tab(self.TABS[0])

    def _build_bismillah_tab(self):
        frame = self.tab_frames["بسم‌الله"]
        frame.grid_rowconfigure(0, weight=1)
        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent")
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        FormSelect(
            scroll, label="نوع قالب", values=BISMILLAH_TEMPLATES,
            variable=self.bismillah_template, width=600, height=42,
            command=self._update_bismillah,
        ).grid(row=0, column=0, sticky="ew")

        self.bismillah_preview = ctk.CTkLabel(scroll, text="")
        self.bismillah_preview.grid(row=1, column=0, pady=10)

        grid = ctk.CTkFrame(scroll, fg_color="transparent")
        grid.grid(row=2, column=0)
        self.bismillah_buttons = {}
        for index, char in enumerate(BISMILLAH_CHARACTERS):
            button = ctk.CTkButton(
                grid, text=char, width=80, height=55, border_width=1,
                fg_color=theme.WHITE, hover_color=theme.GRAY,
                text_color=theme.TEXT_LIGHT,
                command=lambda c=char: self._select_bismillah(c),
            )
            button.grid(row=index // 7, column=index % 7, padx=3, pady=3)
            self.bismillah_buttons[char] = button
        self._update_bismillah()

    def _select_bismillah(self, char):
        self.bismillah_char.set(char)
        self._update_bismillah()

    def _update_bismillah(self, _value=None):
        font = BISMILLAH_FONTS[self.bismillah_template.get()]
        selected = self.bismillah_char.get()
        self.bismillah_preview.configure(text=selected, font=(font, 90))
        for char, button in self.bismillah_buttons.items():
            button.configure(
                font=(font, 26),
                border_color=theme.PRIMARY if char == selected else theme.BORDER,
            )

    def _write_bismillah(self, document):
        font_name = BISMILLAH_FONTS[self.bismillah_template.get()]
        for control in document.ContentControls:
            if control.Tag == BISMILLAH_TAG:
                control.Range.Text = self.bismillah_char.get()
                font = control.Range.Font
                font.Name = font.NameAscii = font_name
                font.NameBi = font.NameOther = font_name
                return True
        return False

    
    def _build_document_info_tab(self):

        frame = self.tab_frames["مشخصات سند"]

        frame.grid_columnconfigure(0, weight=1)

        # ناحیه اسکرول‌پذیر
        scroll_frame = ctk.CTkScrollableFrame(
            frame,
            fg_color="transparent",
            scrollbar_fg_color=theme.GRAY_LIGHT,
            scrollbar_button_color="#C7C7D4",
            scrollbar_button_hover_color=theme.PRIMARY,
            corner_radius=0,
        )

        scroll_frame.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        scroll_frame.grid_columnconfigure(0, weight=1)

        # نام سند
        self.document_name_field = FormEntry(
            scroll_frame,
            label="نام سند (ترجیحاً با حروف انگلیسی)",
            width=600,
            height=42,
            placeholder_text="نام سند را وارد کنید...",
            textvariable=self.document_name,
            keyboard_language="en",
            required=True,
        )

        self.document_name_field.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 20),
        )

        # نوع قالب
        self.document_template_select = FormSelect(
            scroll_frame,
            label="نوع قالب",
            values=["قالب دانشگاهی"],
            variable=self.document_template,
            width=600,
            height=42,
        )

        self.document_template_select.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 20),
        )

        # نوع سند
        self.document_type_select = FormSelect(
            scroll_frame,
            label="نوع سند",
            values=[
                "تحقیق درسی، موضوع ویژه و گزارش کارورزی",
                "پروژه",
                "پایان نامه",
                "رساله",
            ],
            variable=self.document_type,
            width=600,
            height=42,
        )

        self.document_type_select.grid(
            row=2,
            column=0,
            sticky="ew",
        )

    def _build_academic_info_tab(self):

        frame = self.tab_frames["مشخصات تحصیلی"]

        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(0, weight=1)

        # ناحیه اسکرول‌پذیر
        scroll_frame = ctk.CTkScrollableFrame(
            frame,
            fg_color="transparent",
            scrollbar_fg_color=theme.GRAY_LIGHT,
            scrollbar_button_color="#C7C7D4",
            scrollbar_button_hover_color=theme.PRIMARY,
            corner_radius=0,
        )

        scroll_frame.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        scroll_frame.grid_columnconfigure((0, 1), weight=1)

        # دانشگاه
        self.university_select = FormSelect(
            scroll_frame,
            label="",
            values=[],
            variable=self.university,
            width=700,
            height=42,
            show_label=False,
            placeholder_text="دانشگاه",
        )

        self.university_select.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 10),
        )

        # دانشکده / واحد
        self.faculty_select = FormSelect(
            scroll_frame,
            label="",
            values=[],
            variable=self.faculty,
            width=700,
            height=42,
            show_label=False,
            placeholder_text="دانشکده / واحد",
        )

        self.faculty_select.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 10),
        )

        # گروه / بخش / مرکز آموزشی
        self.department_select = FormSelect(
            scroll_frame,
            label="",
            values=[],
            variable=self.department,
            width=700,
            height=42,
            show_label=False,
            placeholder_text="گروه / بخش / مرکز آموزشی",
        )

        self.department_select.grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 10),
        )

        # مقطع تحصیلی
        self.education_level_select = FormSelect(
            scroll_frame,
            label="",
            values=[],
            variable=self.education_level,
            width=700,
            height=42,
            show_label=False,
            placeholder_text="مقطع تحصیلی",
        )

        self.education_level_select.grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 10),
        )

        # رشته تحصیلی
        self.major_english_field = FormEntry(
            scroll_frame,
            label="رشته تحصیلی (انگلیسی)",
            width=340,
            height=42,
            textvariable=self.major_english,
            keyboard_language="en",
            required=True,
        )

        self.major_english_field.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=(0, 6),
            pady=(0, 10),
        )

        self.major_field = FormEntry(
            scroll_frame,
            label="رشته تحصیلی",
            width=340,
            height=42,
            textvariable=self.major,
            keyboard_language="fa",
            required=True,
        )

        self.major_field.grid(
            row=4,
            column=1,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 10),
        )

        # گرایش تحصیلی
        self.specialization_english_field = FormEntry(
            scroll_frame,
            label="گرایش (انگلیسی - اختیاری)",
            width=340,
            height=42,
            textvariable=self.specialization_english,
            keyboard_language="en",
            required=False,
        )

        self.specialization_english_field.grid(
            row=5,
            column=0,
            sticky="ew",
            padx=(0, 6),
        )

        self.specialization_field = FormEntry(
            scroll_frame,
            label="گرایش (اختیاری)",
            width=340,
            height=42,
            textvariable=self.specialization,
            keyboard_language="fa",
            required=False,
        )

        self.specialization_field.grid(
            row=5,
            column=1,
            sticky="ew",
            padx=(6, 0),
        )

    def _build_research_info_tab(self):

        frame = self.tab_frames["مشخصات تحقیق"]

        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(0, weight=1)

        # ناحیه اسکرول‌پذیر
        scroll_frame = ctk.CTkScrollableFrame(
            frame,
            fg_color="transparent",
            scrollbar_fg_color=theme.GRAY_LIGHT,
            scrollbar_button_color="#C7C7D4",
            scrollbar_button_hover_color=theme.PRIMARY,
            corner_radius=0,
        )

        scroll_frame.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        scroll_frame.grid_columnconfigure((0, 1), weight=1)

        # نام درس
        self.course_field = FormEntry(
            scroll_frame,
            label="نام درس",
            width=600,
            height=42,
            textvariable=self.course,
            keyboard_language="fa",
            required=True,
        )

        self.course_field.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 16),
        )

        # عنوان فارسی
        self.research_title_field = FormEntry(
            scroll_frame,
            label="عنوان تحقیق",
            width=290,
            height=42,
            textvariable=self.document_title,
            keyboard_language="fa",
            required=True,
        )

        self.research_title_field.grid(
            row=1,
            column=1,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 16),
        )

        # عنوان انگلیسی
        self.research_title_english_field = FormEntry(
            scroll_frame,
            label="عنوان تحقیق (انگلیسی)",
            width=290,
            height=42,
            textvariable=self.title_english,
            keyboard_language="en",
            required=True,
        )

        self.research_title_english_field.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=(0, 6),
            pady=(0, 16),
        )

        # نام نگارنده فارسی
        self.author_name_field = FormEntry(
            scroll_frame,
            label="نام نگارنده",
            width=290,
            height=42,
            textvariable=self.author_name,
            keyboard_language="fa",
            required=True,
        )

        self.author_name_field.grid(
            row=2,
            column=1,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 16),
        )

        # نام نگارنده انگلیسی
        self.author_name_english_field = FormEntry(
            scroll_frame,
            label="نام نگارنده (انگلیسی)",
            width=290,
            height=42,
            textvariable=self.author_name_english,
            keyboard_language="en",
            required=True,
        )

        self.author_name_english_field.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=(0, 6),
            pady=(0, 16),
        )

        # استاد درس فارسی
        self.instructor_field = FormEntry(
            scroll_frame,
            label="نام استاد درس",
            width=290,
            height=42,
            textvariable=self.instructor,
            keyboard_language="fa",
            required=True,
        )

        self.instructor_field.grid(
            row=3,
            column=1,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 16),
        )

        # استاد درس انگلیسی
        self.instructor_english_field = FormEntry(
            scroll_frame,
            label="نام استاد درس (انگلیسی)",
            width=290,
            height=42,
            textvariable=self.instructor_english,
            keyboard_language="en",
            required=True,
        )

        self.instructor_english_field.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=(0, 6),
            pady=(0, 16),
        )

        # تاریخ ارائه فارسی
        self.presentation_date_field = FormEntry(
            scroll_frame,
            label="تاریخ ارائه(اختیاری)",
            width=290,
            height=42,
            textvariable=self.presentation_date,
            keyboard_language="fa",
            required=False,
        )

        self.presentation_date_field.grid(
            row=4,
            column=1,
            sticky="ew",
            padx=(6, 0),
        )

        # تاریخ ارائه انگلیسی
        self.presentation_date_english_field = FormEntry(
            scroll_frame,
            label="تاریخ ارائه (انگلیسی-اختیاری)",
            width=290,
            height=42,
            textvariable=self.presentation_date_english,
            keyboard_language="en",
            required=False,
        )

        self.presentation_date_english_field.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=(0, 6),
        )

    _TAG_TO_VAR = {
        "_field_Department_Fa": "faculty",
        "_field_Group_Fa": "department",
        "_field_University_Fa": "university",
        "_field_Type_Fa": "document_type",
        "_field_AcademicDegree_Fa": "education_level",
        "_field_FieldOfStudy_Fa": "major",
        "_field_AreaOfStudy_Fa": "specialization",
        "_field_Title_Fa": "document_title",
        "_field_Author_Fa": "author_name",
        "_field_Supervisor_Fa": "instructor",
        "_field_DefenseDate_Fa": "presentation_date",
        "_field_FieldOfStudy_En": "major_english",
        "_field_Title_En": "title_english",
        "_field_Author_En": "author_name_english",
        "_field_Supervisor_En": "instructor_english",
        "_field_DefenseDate_En": "presentation_date_english",
    }

    def _load_document_info(self):
        """خواندن اطلاعات سند فعال و قرار دادن آن‌ها در فیلدهای فرم."""
        document = self.app.engine.doc
        if document is None:
            return

        fields = DocumentInfoReader(document).read_all()
        self._loaded_fields = fields

        # اول اطلاعات ذخیره‌شده در سند؛ بعد متن کنترل‌ها (اولویت با کنترل‌هاست)
        saved = json.loads(get_variable(document, FORM_VAR) or "{}")
        for key, value in saved.items():
            name = "document_title" if key == "title" else key
            variable = getattr(self, name, None)
            if isinstance(variable, ctk.StringVar) and value:
                variable.set(value)

        for tag, value in load_form_values(fields).items():
            var_name = self._TAG_TO_VAR.get(tag)
            if var_name:
                getattr(self, var_name).set(value)

        for name in ("faculty", "department"):
            choice = getattr(self, name)
            if saved.get(name) == OTHER_FA and choice.get() != OTHER_FA:
                getattr(self, name + "_custom").set(choice.get())
                choice.set(OTHER_FA)

        # گرایش انگلیسی نباید دوبار به رشته بچسبد
        suffix = " / " + self.specialization_english.get()
        major = self.major_english.get()
        if len(suffix) > 3 and major.endswith(suffix):
            self.major_english.set(major[:-len(suffix)])


    @staticmethod
    def _selected(variable, placeholder):
        """مقدار کمبو؛ اگر هنوز متن راهنماست، خالی برمی‌گرداند."""
        value = variable.get().strip()
        return "" if value == placeholder else value

    def _collect_form_data(self):
        """مقادیر فرم را به کلیدهای wizard تبدیل می‌کند."""
        return {
            "university": self._selected(self.university, "دانشگاه"),
            "faculty": self._selected(self.faculty, "دانشکده / واحد"),
            "department": self._selected(
                self.department, "گروه / بخش / مرکز آموزشی"
            ),
            "bismillah_template": self.bismillah_template.get(),
            "bismillah_char": self.bismillah_char.get(),
            "course": self.course.get().strip(),
            "document_type": self.document_type.get().strip(),
            "education_level": self._selected(self.education_level, "مقطع تحصیلی"),
            "major": self.major.get().strip(),
            "major_english": self.major_english.get().strip(),
            "specialization": self.specialization.get().strip(),
            "specialization_english": self.specialization_english.get().strip(),
            "title": self.document_title.get().strip(),
            "title_english": self.title_english.get().strip(),
            "author_name": self.author_name.get().strip(),
            "author_name_english": self.author_name_english.get().strip(),
            "instructor": self.instructor.get().strip(),
            "instructor_english": self.instructor_english.get().strip(),
            "presentation_date": self.presentation_date.get().strip(),
            "presentation_date_english": self.presentation_date_english.get().strip(),
            **{
                name: getattr(self, name).get().strip()
                if choice.get() == OTHER_FA else ""
                for choice, names in (
                    (self.faculty, ("faculty_custom", "faculty_custom_english")),
                    (self.department, ("department_custom", "department_custom_english")),
                )
                for name in names
            },
        }

    
    def _apply_changes(self):


        invalid = self._invalid_fields()
        if invalid:
            tab, _field = invalid[0]
            self.show_tab(tab)
            messagebox.showwarning(
                "ویرایش اطلاعات",
                "مقدار یکی از فیلدها نامعتبر است. لطفاً زبان متن را بررسی کنید.",
                parent=self,
            )
            return

        document = self.app.engine.doc
        if document is None:
            messagebox.showerror("خطا در ذخیره", "سندی به Word متصل نیست.", parent=self)
            return

        # سندهای قدیمی (بدون شناسهٔ قالب) یزدنگار فرض می‌شوند.
        template_key = self._template_key()

        if template_key == "azad_yazd":
            build_values, editable_tags = build_azad_yazd_values, AZAD_EDITABLE_TAGS
        elif template_key == "yazd":
            build_values, editable_tags = build_yazd_values, YAZD_EDITABLE_TAGS
        else:
            messagebox.showinfo(
                "ویرایش اطلاعات",
                "ویرایش این نوع سند پشتیبانی نمی‌شود.",
                parent=self,
            )
            return

        form = self._collect_form_data()
        changes = compute_changes(
            form, self._loaded_fields, build_values, editable_tags
        )
        stored = json.loads(get_variable(document, FORM_VAR) or "{}")
        updated = {**stored, **form}

        if not changes and updated == stored:
            messagebox.showinfo(
                "ویرایش اطلاعات", "تغییری برای ذخیره وجود ندارد.", parent=self
            )
            return

        try:
            self.app.engine.ensure_ready()
            missing = self.app.engine.write_content_controls(changes)
            keys = ("bismillah_template", "bismillah_char")
            if any(updated[k] != stored.get(k) for k in keys):
                if not self._write_bismillah(document):
                    missing.append(BISMILLAH_TAG)
            set_variable(document, FORM_VAR, json.dumps(updated, ensure_ascii=False))
        except Exception as exc:
            messagebox.showerror("خطا در ذخیره", str(exc), parent=self)
            return

        self._loaded_fields.update(
            {tag: value for tag, value in changes.items() if tag not in missing}
        )

        # این‌ها ممکن است در سند جایی نداشته باشند، ولی در متغیر سند ذخیره شده‌اند
        hidden = {"_field_DefenseDate_Fa", "_field_AcademicDegree_Fa"}
        missing = [t for t in missing if not t.endswith("_En") and t not in hidden]

        message = "تغییرات در سند ذخیره شد."
        if missing:
            message += "\n\nاین فیلدها در این سند وجود ندارند:\n" + "\n".join(missing)
        messagebox.showinfo("ویرایش اطلاعات", message, parent=self)

    SCHOOL_RESEARCH_TYPE = "تحقیق درسی، موضوع ویژه و گزارش کارورزی"

    def _template_key(self):
        """کلید قالب سند فعال (سندهای قدیمی یزد فرض می‌شوند)."""
        document = self.app.engine.doc
        if document is None:
            return "yazd"
        return get_variable(document, VAR_TEMPLATE_KEY) or "yazd"

    def _apply_visibility(self, template_key):
        """بخش‌هایی را که برای نوع سند بی‌ربط‌اند پنهان می‌کند."""
        if template_key == "azad_yazd":
            # آزاد دانشکده و گروه ندارد؛ به‌جایش واحد دارد
            self.faculty_select.grid_remove()
            self.department_select.grid_remove()

        # «نام درس» فقط برای تحقیق درسی است
        if self.document_type.get().strip() != self.SCHOOL_RESEARCH_TYPE:
            self.course_field.grid_remove()

    def _invalid_fields(self):
        """فیلدهای پرشده‌ی نامعتبر را برمی‌گرداند؛ فیلدهای خالی بررسی نمی‌شوند.

        خروجی: لیست (نام تب، فیلد)
        """
        pairs = [
            (self.major, self.major_field, "مشخصات تحصیلی"),
            (self.major_english, self.major_english_field, "مشخصات تحصیلی"),
            (self.course, self.course_field, "مشخصات تحقیق"),
            (self.document_title, self.research_title_field, "مشخصات تحقیق"),
            (self.title_english, self.research_title_english_field, "مشخصات تحقیق"),
            (self.author_name, self.author_name_field, "مشخصات تحقیق"),
            (self.author_name_english, self.author_name_english_field, "مشخصات تحقیق"),
            (self.instructor, self.instructor_field, "مشخصات تحقیق"),
            (self.instructor_english, self.instructor_english_field, "مشخصات تحقیق"),
            (self.presentation_date, self.presentation_date_field, "مشخصات تحقیق"),
            (self.presentation_date_english, self.presentation_date_english_field, "مشخصات تحقیق"),
        ]

        invalid = []
        for variable, field, tab in pairs:
            if not variable.get().strip():
                continue
            if not field.validate():
                invalid.append((tab, field))
        return invalid

    def _validate_all_fields(self):

        fields = [
            # مشخصات سند
            self.document_name_field,
            # مشخصات تحصیلی
            self.major_field,
            self.major_english_field,
            # مشخصات تحقیق
            self.course_field,
            self.research_title_field,
            self.research_title_english_field,
            self.author_name_field,
            self.author_name_english_field,
            self.instructor_field,
            self.instructor_english_field,
            self.presentation_date_field,
            self.presentation_date_english_field,
        ]

        is_valid = True

        for field in fields:
            if not field.validate():
                is_valid = False

        return is_valid

    # --------------------------------------------------
    # مدیریت تب‌ها
    # --------------------------------------------------

    def show_tab(self, tab_name):

        self.current_tab = tab_name

        # تغییر ظاهر دکمه‌های تب
        for name, button in self.tab_buttons.items():

            if name == tab_name:
                button.configure(
                    fg_color=theme.PRIMARY,
                    hover_color=theme.PRIMARY_HOVER,
                    text_color=theme.WHITE,
                    border_color=theme.PRIMARY,
                )

            else:
                button.configure(
                    fg_color=theme.WHITE,
                    hover_color=theme.PRIMARY_LIGHT,
                    text_color=theme.TEXT_LIGHT,
                    border_color=theme.BORDER,
                )

        # مخفی کردن تمام تب‌ها
        for frame in self.tab_frames.values():
            frame.grid_remove()

        # نمایش تب انتخاب‌شده
        selected_frame = self.tab_frames[tab_name]
        selected_frame.grid()
        selected_frame.tkraise()

    # --------------------------------------------------
    # وسط‌چین کردن نسبت به Word
    # --------------------------------------------------

    def _center_on_word(self):

        self.update_idletasks()

        width = self.winfo_width()
        height = self.winfo_height()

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

        self.geometry(f"+{x}+{y}")

    # --------------------------------------------------
    # بستن مودال
    # --------------------------------------------------

    def close(self):

        try:
            self.grab_release()
        except tk.TclError:
            pass

        self.destroy()