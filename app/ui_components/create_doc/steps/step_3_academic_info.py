"""مرحله سوم ساخت سند: مشخصات تحصیلی."""

from .base_step import BaseStep
from ...form_components import FormEntry, FormSelect,validate_fields


class AcademicInfoStep(BaseStep):
    """دریافت اطلاعات تحصیلی کاربر."""

    def build(self):

        self.grid_columnconfigure((0, 1), weight=1)

        # ------------------------------------------
        # منوهای اطلاعات دانشگاهی
        # ------------------------------------------

        self.university_select = FormSelect(
            self,
            label="دانشگاه",
            values=[],
            variable=self.wizard.university,
            placeholder_text="دانشگاه",
            show_label=False,
            width=700,
            height=42,
        )
        self.university_select.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 10),
        )

        self.faculty_select = FormSelect(
            self,
            label="دانشکده / واحد",
            values=[],
            variable=self.wizard.faculty,
            placeholder_text="دانشکده / واحد",
            show_label=False,
            width=700,
            height=42,
        )
        self.faculty_select.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 10),
        )

        self.department_select = FormSelect(
            self,
            label="گروه / بخش / مرکز آموزشی",
            values=[],
            variable=self.wizard.department,
            placeholder_text="گروه / بخش / مرکز آموزشی",
            show_label=False,
            width=700,
            height=42,
        )
        self.department_select.grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 10),
        )

        self.education_level_select = FormSelect(
            self,
            label="مقطع تحصیلی",
            values=[],
            variable=self.wizard.education_level,
            placeholder_text="مقطع تحصیلی",
            show_label=False,
            width=700,
            height=42,
        )
        self.education_level_select.grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 10),
        )

        # ------------------------------------------
        # رشته تحصیلی
        # ------------------------------------------

        self.major_english_field = FormEntry(
            self,
            label="رشته تحصیلی (انگلیسی)",
            placeholder_text="رشته تحصیلی (انگلیسی)",
            width=340,
            height=42,
            textvariable=self.wizard.major_english,
            keyboard_language="en",
            required=True
        )
        self.major_english_field.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=(0, 6),
            pady=(0, 10),
        )

        self.major_field = FormEntry(
            self,
            label="رشته تحصیلی",
            placeholder_text="رشته تحصیلی",
            width=340,
            height=42,
            textvariable=self.wizard.major,
            keyboard_language="fa",
            required=True
        )
        self.major_field.grid(
            row=4,
            column=1,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 10),
        )

        # ------------------------------------------
        # گرایش تحصیلی
        # ------------------------------------------

        self.specialization_english_field = FormEntry(
            self,
            label="گرایش تحصیلی (انگلیسی) - اختیاری",
            placeholder_text="گرایش تحصیلی (انگلیسی) - اختیاری",
            width=340,
            height=42,
            textvariable=self.wizard.specialization_english,
            keyboard_language="en",
        )
        self.specialization_english_field.grid(
            row=5,
            column=0,
            sticky="ew",
            padx=(0, 6),
        )

        self.specialization_field = FormEntry(
            self,
            label="گرایش تحصیلی - اختیاری",
            placeholder_text="گرایش تحصیلی - اختیاری",
            width=340,
            height=42,
            textvariable=self.wizard.specialization,
            keyboard_language="fa",
        )
        self.specialization_field.grid(
            row=5,
            column=1,
            sticky="ew",
            padx=(6, 0),
        )
    
    def validate(self):
      return validate_fields([
        self.major_field,
        self.major_english_field,
    ])