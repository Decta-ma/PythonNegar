"""مرحله چهارم: مشخصات تحقیق درسی."""

from .base_step import BaseStep
from ...form_components import FormEntry


class ResearchInfoStep(BaseStep):

    def build(self):
        self.grid_columnconfigure((0, 1), weight=1)

        # درس
        self.course_field = FormEntry(
            self,
            label="درس",
            width=600,
            height=42,
            textvariable=self.wizard.course,
            keyboard_language="fa"
        )
        self.course_field.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 16),
        )

        # عنوان
        self.title_field = FormEntry(
            self,
            label="عنوان",
            width=290,
            height=42,
            textvariable=self.wizard.title,
            keyboard_language="fa"
        )
        self.title_field.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=(0, 6),
            pady=(0, 16),
        )

        self.title_english_field = FormEntry(
            self,
            label="عنوان (انگلیسی)",
            width=290,
            height=42,
            textvariable=self.wizard.title_english,
            keyboard_language="en"
        )
        self.title_english_field.grid(
            row=1,
            column=1,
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
            keyboard_language="fa"
        )
        self.author_name_field.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=(0, 6),
            pady=(0, 16),
        )

        self.author_name_english_field = FormEntry(
            self,
            label="نام و نام خانوادگی نگارنده (انگلیسی)",
            width=290,
            height=42,
            textvariable=self.wizard.author_name_english,
            keyboard_language="en"
        )
        self.author_name_english_field.grid(
            row=2,
            column=1,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 16),
        )

        # استاد درس
        self.instructor_field = FormEntry(
            self,
            label="استاد درس",
            width=290,
            height=42,
            textvariable=self.wizard.instructor,
            keyboard_language="fa"
        )
        self.instructor_field.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=(0, 6),
            pady=(0, 16),
        )

        self.instructor_english_field = FormEntry(
            self,
            label="استاد درس (انگلیسی)",
            width=290,
            height=42,
            textvariable=self.wizard.instructor_english,
            keyboard_language="en"
        )
        self.instructor_english_field.grid(
            row=3,
            column=1,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 16),
        )

        # تاریخ ارائه
        self.presentation_date_field = FormEntry(
            self,
            label="تاریخ ارائه (اختیاری)",
            width=290,
            height=42,
            textvariable=self.wizard.presentation_date,
            keyboard_language="fa"
        )
        self.presentation_date_field.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=(0, 6),
        )

        self.presentation_date_english_field = FormEntry(
            self,
            label="تاریخ ارائه (انگلیسی) (اختیاری)",
            width=290,
            height=42,
            textvariable=self.wizard.presentation_date_english,
            keyboard_language="en"
        )
        self.presentation_date_english_field.grid(
            row=4,
            column=1,
            sticky="ew",
            padx=(6, 0),
        )