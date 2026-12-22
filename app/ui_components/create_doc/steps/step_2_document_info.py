
"""مرحله دوم ساخت سند: مشخصات سند."""
from ....yazd.departments import get_degrees
from ....yazd.constants import DocumentType
from .base_step import BaseStep
from ...form_components import FormEntry, FormSelect, validate_fields


DOCUMENT_TEMPLATES = [
    "قالب دانشگاهی",
]

DOCUMENT_TYPES = [
    "تحقیق درسی، موضوع ویژه و گزارش کارورزی",
    "پروژه",
    "پایان نامه",
    "رساله",
]

AZAD_DOCUMENT_TYPES = ["پایان نامه", "رساله"]


DOCUMENT_TYPE_MAP = {
    "تحقیق درسی، موضوع ویژه و گزارش کارورزی": DocumentType.SCHOOL_RESEARCH,
    "پروژه": DocumentType.PROJECT,
    "پایان نامه": DocumentType.THESIS,
    "رساله": DocumentType.DISSERTATION,
}

class DocumentInfoStep(BaseStep):
    """مرحله دریافت مشخصات اولیه سند."""

    def build(self):
        self.grid_columnconfigure(0, weight=1)

        # نام سند
        self.document_name_field = FormEntry(
            self,
            label="نام سند (ترجیحاً با حروف انگلیسی)",
            width=600,
            height=42,
            textvariable=self.wizard.document_name,
            placeholder_text="نام سند را وارد کنید...",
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
            self,
            label="نوع قالب",
            values=DOCUMENT_TEMPLATES,
            width=600,
            height=42,
            variable=self.wizard.document_template,
        )
        self.document_template_select.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 20),
        )

        # نوع سند
        self.document_type_select = FormSelect(
            self,
            label="نوع سند",
            values=(
                AZAD_DOCUMENT_TYPES
                if getattr(self.wizard, "university_key", "yazd") == "azad"
                else DOCUMENT_TYPES
            ),
            width=600,
            height=42,
            variable=self.wizard.document_type,
        )
        self.document_type_select.grid(
            row=2,
            column=0,
            sticky="ew",
        )

    def validate(self):
        """اعتبارسنجی اطلاعات مرحله دوم."""
        return validate_fields([
            self.document_name_field,
        ])
