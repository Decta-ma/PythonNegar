
"""مرحله سوم ساخت سند: مشخصات تحصیلی."""

from .base_step import BaseStep
from .step_2_document_info import DOCUMENT_TYPE_MAP

from ...form_components import (
    FormEntry,
    FormSelect,
    validate_fields,
)

from ....yazd.departments import (
    get_degrees,
    department_names,
    group_names,
)

from ....yazd.constants import (
    UNIVERSITY_FA,
    University,
)


AZAD_UNIVERSITY_FA = "دانشگاه آزاد اسلامی"


class AcademicInfoStep(BaseStep):
    """دریافت اطلاعات تحصیلی کاربر."""

    def build(self):

        self.grid_columnconfigure((0, 1), weight=1)

        # ------------------------------------------
        # دانشگاه
        # ------------------------------------------

        is_azad = getattr(self.wizard, "university_key", "yazd") == "azad"
        university_name = (
            AZAD_UNIVERSITY_FA if is_azad else UNIVERSITY_FA[University.YAZD]
        )

        self.wizard.university.set(university_name)

        self.university_select = FormSelect(
            self,
            label="دانشگاه",
            values=[university_name],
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

        # ------------------------------------------
        # دانشکده
        # ------------------------------------------

        self.faculty_select = FormSelect(
            self,
            label="دانشکده / واحد",
            values=department_names(add_other=True),
            variable=self.wizard.faculty,
            command=self.on_faculty_change,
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

        # ------------------------------------------
        # گروه
        # ------------------------------------------

        self.wizard.department.set(
            "ابتدا دانشکده را انتخاب کنید"
        )

        self.department_select = FormSelect(
            self,
            label="گروه / بخش / مرکز آموزشی",
            values=["ابتدا دانشکده را انتخاب کنید"],
            variable=self.wizard.department,
            command=self.on_department_change,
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

        # ------------------------------------------
        # فیلدهای سفارشی دانشکده
        # ------------------------------------------

        self.faculty_custom_field = FormEntry(
            self,
            label="نام دانشکده (فارسی)",
            textvariable=self.wizard.faculty_custom,
            required=False,
            language="fa",
            keyboard_language="fa",
        )
        self.faculty_custom_field.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=(0, 6),
            pady=(0, 10),
        )

        self.faculty_custom_english_field = FormEntry(
            self,
            label="Faculty Name (English)",
            textvariable=self.wizard.faculty_custom_english,
            required=False,
            language="en",
            keyboard_language="en",
        )
        self.faculty_custom_english_field.grid(
            row=3,
            column=1,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 10),
        )

        # ------------------------------------------
        # فیلدهای سفارشی گروه
        # ------------------------------------------

        self.department_custom_field = FormEntry(
            self,
            label="نام گروه (فارسی)",
            textvariable=self.wizard.department_custom,
            required=False,
            language="fa",
            keyboard_language="fa",
        )
        self.department_custom_field.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=(0, 6),
            pady=(0, 10),
        )

        self.department_custom_english_field = FormEntry(
            self,
            label="Department Name (English)",
            textvariable=self.wizard.department_custom_english,
            required=False,
            language="en",
            keyboard_language="en",
        )
        self.department_custom_english_field.grid(
            row=3,
            column=1,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 10),
        )

        # در شروع همه فیلدهای سفارشی مخفی باشند.
        self.hide_faculty_custom_fields()
        self.hide_department_custom_fields()

        # آزادنگار: دانشکده/گروه یزد در قالب آزاد استفاده نمی‌شود
        if is_azad:
            self.faculty_select.grid_remove()
            self.department_select.grid_remove()

        # ------------------------------------------
        # مقطع تحصیلی
        # ------------------------------------------

        selected_type = DOCUMENT_TYPE_MAP.get(
            self.wizard.document_type.get()
        )

        degrees = get_degrees(selected_type)

        degree_names = [
            degree[0] for degree in degrees
        ]

        current_degree = self.wizard.education_level.get()

        if current_degree not in degree_names:
            self.wizard.education_level.set(
                degree_names[0]
            )

        self.education_level_select = FormSelect(
            self,
            label="مقطع تحصیلی",
            values=degree_names,
            variable=self.wizard.education_level,
            placeholder_text="مقطع تحصیلی",
            show_label=False,
            width=700,
            height=42,
        )
        self.education_level_select.grid(
            row=4,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 10),
        )

        # ------------------------------------------
        # رشته تحصیلی
        # ------------------------------------------


        self.major_field = FormEntry(
            self,
            label="رشته تحصیلی",
            placeholder_text="رشته تحصیلی",
            width=340,
            height=42,
            textvariable=self.wizard.major,
            keyboard_language="fa",
            required=True,
        )
        self.major_field.grid(
            row=5,
            column=1,
            sticky="ew",
            padx=(6, 0),
            pady=(0, 10),
        )
        
        self.major_english_field = FormEntry(
                    self,
                    label="رشته تحصیلی (انگلیسی)",
                    placeholder_text="رشته تحصیلی (انگلیسی)",
                    width=340,
                    height=42,
                    textvariable=self.wizard.major_english,
                    keyboard_language="en",
                    required=True,
                )
        self.major_english_field.grid(
                    row=5,
                    column=0,
                    sticky="ew",
                    padx=(0, 6),
                    pady=(0, 10),
                )

        # ------------------------------------------
        # گرایش تحصیلی
        # ------------------------------------------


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
            row=6,
            column=1,
            sticky="ew",
            padx=(6, 0),
        )
        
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
                    row=6,
                    column=0,
                    sticky="ew",
                    padx=(0, 6),
                )

    # ------------------------------------------
    # مدیریت نمایش فیلدهای سفارشی
    # ------------------------------------------

    def hide_faculty_custom_fields(self):
        """مخفی کردن فیلدهای سفارشی دانشکده."""

        self.faculty_custom_field.grid_remove()
        self.faculty_custom_english_field.grid_remove()

    def hide_department_custom_fields(self):
        """مخفی کردن فیلدهای سفارشی گروه."""

        self.department_custom_field.grid_remove()
        self.department_custom_english_field.grid_remove()

    # ------------------------------------------
    # تغییر دانشکده و بارگذاری گروه‌ها
    # ------------------------------------------

    
    def on_faculty_change(self, selected_faculty):
        """مدیریت انتخاب دانشکده و بارگذاری گروه‌ها."""

        # ابتدا فیلدهای سفارشی قبلی را مخفی و پاک می‌کنیم.
        self.hide_faculty_custom_fields()
        self.hide_department_custom_fields()

        self.wizard.faculty_custom.set("")
        self.wizard.faculty_custom_english.set("")
        self.wizard.department_custom.set("")
        self.wizard.department_custom_english.set("")

        if selected_faculty == "موارد دیگر":

            # نمایش فیلدهای سفارشی دانشکده
            self.faculty_custom_field.grid()
            self.faculty_custom_english_field.grid()

            # غیرفعال کردن انتخاب گروه
            self.department_select.set("موارد دیگر")
            self.department_select.select.configure(
                values=["موارد دیگر"],
                state="disabled",
            )

            self.wizard.department.set("موارد دیگر")
            return

        # فعال‌سازی گروه‌های دانشکده انتخاب‌شده
        departments = group_names(selected_faculty)

        self.department_select.select.configure(
            values=departments,
            state="normal",
        )

        self.department_select.set(departments[0])
        self.wizard.department.set(departments[0])

    # ------------------------------------------
    # تغییر گروه
    # ------------------------------------------

    def on_department_change(self, selected_department):
        """مدیریت انتخاب گروه آموزشی."""

        # ابتدا فیلدهای سفارشی قبلی را مخفی و پاک می‌کنیم.
        self.hide_department_custom_fields()

        self.wizard.department_custom.set("")
        self.wizard.department_custom_english.set("")

        if selected_department == "موارد دیگر":

            self.department_custom_field.grid()
            self.department_custom_english_field.grid()

    # ------------------------------------------
    # اعتبارسنجی
    # ------------------------------------------

    def validate(self):
        fields = [
            self.major_field,
            self.major_english_field,
        ]

        if getattr(self.wizard, "university_key", "yazd") == "azad":
            return validate_fields(fields)

        # اگر دانشکده موارد دیگر باشد، هر دو نام الزامی هستند.
        if self.wizard.faculty.get() == "موارد دیگر":
            fields.extend([
                self.faculty_custom_field,
                self.faculty_custom_english_field,
            ])

        # اگر گروه موارد دیگر باشد، هر دو نام الزامی هستند.
        elif self.wizard.department.get() == "موارد دیگر":
            fields.extend([
                self.department_custom_field,
                self.department_custom_english_field,
            ])

        return validate_fields(fields)

