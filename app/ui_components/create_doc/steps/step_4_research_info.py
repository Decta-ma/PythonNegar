
"""مرحله چهارم: مشخصات تحقیق درسی و سند."""

from .base_step import BaseStep
from .step_2_document_info import DOCUMENT_TYPES
from ...form_components import FormEntry, validate_fields


class ResearchInfoStep(BaseStep):

    def build(self):
        self.grid_columnconfigure((0, 1), weight=1)

        # تشخیص نوع سند
        is_course_document = (
            self.wizard.document_type.get() == DOCUMENT_TYPES[0]
        )

        instructor_label = (
            "استاد درس"
            if is_course_document
            else "استاد(ان) راهنما"
        )

        instructor_english_label = (
            "استاد درس (انگلیسی)"
            if is_course_document
            else "استاد(ان) راهنما (انگلیسی)"
        )

        date_label = (
            "تاریخ ارائه (اختیاری)"
            if is_course_document
            else "تاریخ دفاع"
        )

        date_english_label = (
            "تاریخ ارائه (انگلیسی) (اختیاری)"
            if is_course_document
            else "تاریخ دفاع (انگلیسی)"
        )

        # درس؛ فقط برای تحقیق درسی
        self.course_field = None

        if is_course_document:
            self.course_field = FormEntry(
                self,
                label="درس",
                width=600,
                height=42,
                textvariable=self.wizard.course,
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

        # شماره ردیف اطلاعات بعدی
        start_row = 1 if is_course_document else 0

        # عنوان
        self.title_field = FormEntry(
            self,
            label="عنوان",
            width=290,
            height=42,
            textvariable=self.wizard.title,
            keyboard_language="fa",
            required=True,
        )
        self.title_field.grid(
            row=start_row,
            column=1,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 16),
        )

        self.title_english_field = FormEntry(
            self,
            label="عنوان (انگلیسی)",
            width=290,
            height=42,
            textvariable=self.wizard.title_english,
            keyboard_language="en",
            required=True,
        )
        self.title_english_field.grid(
            row=start_row,
            column=0,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 16),
        )

        # نام نگارنده
        self.author_name_field = FormEntry(
            self,
            label="نام و نام خانوادگی نگارنده",
            width=290,
            height=42,
            textvariable=self.wizard.author_name,
            keyboard_language="fa",
            required=True,
        )
        self.author_name_field.grid(
            row=start_row + 1,
            column=1,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 16),
        )

        self.author_name_english_field = FormEntry(
            self,
            label="نام و نام خانوادگی نگارنده (انگلیسی)",
            width=290,
            height=42,
            textvariable=self.wizard.author_name_english,
            keyboard_language="en",
            required=True,
        )
        self.author_name_english_field.grid(
            row=start_row + 1,
            column=0,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 16),
        )

        # استاد درس یا استاد(ان) راهنما
        self.instructor_field = FormEntry(
            self,
            label=instructor_label,
            width=290,
            height=42,
            textvariable=self.wizard.instructor,
            keyboard_language="fa",
            required=True,
        )
        self.instructor_field.grid(
            row=start_row + 2,
            column=1,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 16),
        )

        self.instructor_english_field = FormEntry(
            self,
            label=instructor_english_label,
            width=290,
            height=42,
            textvariable=self.wizard.instructor_english,
            keyboard_language="en",
            required=True,
        )
        self.instructor_english_field.grid(
            row=start_row + 2,
            column=0,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 16),
        )

        # استاد(ان) مشاور؛ فقط برای پروژه، پایان‌نامه و رساله
        self.consultant_fields = []

        if not is_course_document:
            self.consultant_field = FormEntry(
                self,
                label="استاد(ان) مشاور",
                width=290,
                height=42,
                textvariable=self.wizard.consultant,
                keyboard_language="fa",
                required=False,
            )
            self.consultant_field.grid(
                row=start_row + 3,
                column=1,
                sticky="ew",
                padx=(6, 0),
                pady=(0, 16),
            )

            self.consultant_english_field = FormEntry(
                self,
                label="استاد(ان) مشاور (انگلیسی)",
                width=290,
                height=42,
                textvariable=self.wizard.consultant_english,
                keyboard_language="en",
                required=False,
            )
            self.consultant_english_field.grid(
                row=start_row + 3,
                column=0,
                sticky="ew",
                padx=(6, 0),
                pady=(0, 16),
            )

            self.consultant_fields = [
                self.consultant_field,
                self.consultant_english_field,
            ]

        # تاریخ ارائه یا تاریخ دفاع
        date_row = 4

        self.presentation_date_field = FormEntry(
            self,
            label=date_label,
            width=290,
            height=42,
            textvariable=self.wizard.presentation_date,
            keyboard_language="fa",
            required=False,
        )
        self.presentation_date_field.grid(
            row=date_row,
            column=1,
            sticky="ew",
            padx=(6, 0),
        )

        self.presentation_date_english_field = FormEntry(
            self,
            label=date_english_label,
            width=290,
            height=42,
            textvariable=self.wizard.presentation_date_english,
            keyboard_language="en",
            required=False,
        )
        self.presentation_date_english_field.grid(
            row=date_row,
            column=0,
            sticky="ew",
            padx=(6, 0),
        )

    def validate(self):
        fields = [
            self.title_field,
            self.title_english_field,
            self.author_name_field,
            self.author_name_english_field,
            self.instructor_field,
            self.instructor_english_field,
            *self.consultant_fields,
            self.presentation_date_field,
            self.presentation_date_english_field,
        ]

        if self.course_field is not None:
            fields.append(self.course_field)

        return validate_fields(fields)
