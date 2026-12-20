
"""Generate editable University of Yazd documents."""

import re
from pathlib import Path
from .word_builder import WordDocumentBuilder
from .page_resolver import resolve_document_pages
from ..yazd.constants import DOCUMENT_TYPE_MENU_FA, DocumentType
from .page_dispatcher import PageDispatcher


OUTPUT_DIR = (
    Path.home()
    / "Documents"
    / "نگارها"
    / "یزدنگار"
)


class DocumentGenerator:
    """Coordinate document creation, formatting and saving."""


    BISMILLAH_FONTS = {
        "قالب نوع اول": "Besmellah 1",
        "قالب نوع دوم": "Besmellah 2",
        "قالب نوع سوم": "Besmellah 3",
    }


    FIELD_LABELS = {
        "university": "دانشگاه",
        "faculty": "دانشکده",
        "department": "گروه آموزشی",
        "education_level": "مقطع تحصیلی",
        "major": "رشته تحصیلی",
        "major_english": "Major",
        "specialization": "گرایش",
        "specialization_english": "Specialization",
        "course": "درس",
        "author_name": "نگارنده",
        "author_name_english": "Author",
    }


    @staticmethod
    def _resolve_document_type(value):
        """Convert the Wizard document type label to DocumentType."""

        for document_type, label in DOCUMENT_TYPE_MENU_FA.items():
            if value == label:
                return document_type

        raise ValueError(
            "نوع سند پشتیبانی نمی‌شود: {}".format(value)
        )

    def __init__(self, output_dir=None):
        self.output_dir = Path(output_dir or OUTPUT_DIR)
        self.builder = None
        self.page_plan = None

    @staticmethod
    def _safe_filename(name):
        """Remove characters that are invalid in Windows filenames."""
        name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name)
        name = name.strip(" .")

        if not name:
            raise ValueError("نام سند معتبر نیست.")

        return name

    def _get_output_path(self, document_name):
        self.output_dir.mkdir(parents=True, exist_ok=True)

        filename = self._safe_filename(document_name)
        path = self.output_dir / "{}.docx".format(filename)

        counter = 1
        while path.exists():
            path = self.output_dir / "{}-{}.docx".format(
                filename,
                counter,
            )
            counter += 1

        return path

    def _add_persian_identity(self, builder, data, resolved_page):

        def get_value(key):
            return str(data.get(key, "") or "").strip()

        def add_line(
            text,
            font_size=14,
            bold=False,
            space_before=0,
            space_after=0,
            font_name="B Nazanin",
        ):
            paragraph = builder.add_paragraph(
                text=text,
                font_name=font_name,
                font_size=font_size,
                bold=bold,
                alignment=1,
            )

            paragraph.Format.SpaceBefore = space_before
            paragraph.Format.SpaceAfter = space_after

            return paragraph

        # -----------------------------------------
        # 1. University logo
        # -----------------------------------------
        logo_paragraph = builder.add_logo()
        logo_paragraph.Format.SpaceAfter = 4

        # -----------------------------------------
        # 2. University information
        # -----------------------------------------
        university = get_value("university")
        faculty = get_value("faculty")
        department = get_value("department")

        if university:
            add_line(
                university,
                font_size=16,
                bold=True,
                space_after=2,
            )

        if faculty:
            add_line(
                faculty,
                font_size=14,
                bold=True,
                space_after=2,
            )

        if department:
            add_line(
                department,
                font_size=14,
                bold=True,
                space_after=20,
            )

        # -----------------------------------------
        # 3. Document type and academic information
        # -----------------------------------------
        document_type = get_value("document_type")
        education_level = get_value("education_level")

        if document_type in ("پایان نامه", "رساله"):
            heading = document_type

            if education_level:
                heading += " برای دریافت درجه " + education_level

        else:
            heading = document_type

        if heading:
            add_line(
                heading,
                font_size=16,
                bold=True,
                space_after=10,
            )

        major = get_value("major")
        specialization = get_value("specialization")

        academic_info = []

        if major:
            academic_info.append(major)

        if specialization:
            academic_info.append(specialization)

        if academic_info:
            add_line(
                "در رشته/گرایش " + " / ".join(academic_info),
                font_size=15,
                bold=True,
                space_after=24,
            )

        # -----------------------------------------
        # 4. Main document title
        # -----------------------------------------
        title = get_value("title")

        if title:
            add_line(
                title,
                font_size=20,
                bold=True,
                space_after=24,
            )

        # -----------------------------------------
        # 5. Supervisor / course instructor
        # -----------------------------------------
        is_course_document = (
            document_type
            == "تحقیق درسی، موضوع ویژه و گزارش کارورزی"
        )

        if is_course_document:
            instructor_label = "استاد درس:"
        else:
            instructor_label = "استاد(ان) راهنما:"

        instructor = get_value("instructor")

        if instructor:
            add_line(
                instructor_label,
                font_size=16,
                bold=True,
                space_after=2,
            )

            add_line(
                instructor,
                font_size=14,
                space_after=16,
            )

        # -----------------------------------------
        # 6. Consultant (non-course documents)
        # -----------------------------------------
        if not is_course_document:
            consultant = get_value("consultant")

            if consultant:
                add_line(
                    "استاد(ان) مشاور:",
                    font_size=16,
                    bold=True,
                    space_after=2,
                )

                add_line(
                    consultant,
                    font_size=14,
                    space_after=16,
                )

        # -----------------------------------------
        # 7. Author
        # -----------------------------------------
        author_name = get_value("author_name")

        if author_name:
            add_line(
                "نگارش:",
                font_size=16,
                bold=True,
                space_after=2,
            )

            add_line(
                author_name,
                font_size=14,
            )

        # -----------------------------------------
        # 8. Bismillah - dedicated second page
        # -----------------------------------------
    def _add_bismillah(self, builder, data, resolved_page):
        """Build the dedicated Bismillah page."""

        template = str(data.get("bismillah_template", "") or "").strip()
        character = str(data.get("bismillah_char", "") or "").strip()

        font_name = self.BISMILLAH_FONTS.get(template)

        if not font_name:
            raise ValueError("قالب بسم‌الله معتبر نیست.")

        if not character:
            raise ValueError("نشان بسم‌الله انتخاب نشده است.")

        return builder.add_bismillah(
            character=character,
            font_name=font_name,
        )

    def _add_persian_abstract(self, builder, data, resolved_page):
        """Build the Persian abstract page."""

        # Future connection to the document content editor
        abstract_text = str(
            data.get("abstract_text", "") or ""
        ).strip()

        keywords_text = str(
            data.get("keywords_text", "") or ""
        ).strip()

        # -----------------------------------------
        # 1. Abstract heading
        # -----------------------------------------
        heading = builder.add_paragraph(
            text="چکیده",
            font_name="B Nazanin",
            font_size=16,
            bold=True,
            alignment=1,
        )

        heading.Format.SpaceAfter = 18

        # -----------------------------------------
        # 2. Abstract content
        # -----------------------------------------
        abstract_paragraph = builder.add_paragraph(
            text=abstract_text,
            font_name="B Nazanin",
            font_size=14,
            alignment=3,
        )

        abstract_paragraph.Format.SpaceAfter = 18

        # -----------------------------------------
        # 3. Keywords
        # -----------------------------------------
        keywords_paragraph = builder.add_paragraph(
            text="کلیدواژه‌ها: " + keywords_text,
            font_name="B Nazanin",
            font_size=14,
            alignment=2,
        )

        keywords_paragraph.Format.SpaceBefore = 12

        return keywords_paragraph

    def _create_page_dispatcher(self):
        """Register implemented page builders."""

        dispatcher = PageDispatcher(self.builder)

        
        dispatcher.register(
            "PersianAbstract",
            self._add_persian_abstract,
        )

        dispatcher.register(
            "PersianIdentity",
            self._add_persian_identity,
        )

        dispatcher.register(
            "InTheNameOfAllah",
            self._add_bismillah,
        )

        return dispatcher

    def generate(self, data):
        """Create, save and leave the document open in Word."""

        document_name = data.get("document_name", "").strip()
        if not document_name:
            raise ValueError("نام سند وارد نشده است.")

        # Resolve document type
        document_type = self._resolve_document_type(
            data.get("document_type", "").strip()
        )

        # Resolve document pages
        self.page_plan = resolve_document_pages(document_type)

        output_path = self._get_output_path(document_name)

        self.builder = WordDocumentBuilder()

        try:
            self.builder.create()
            dispatcher = self._create_page_dispatcher()

            # Only the two currently implemented page builders.
            implemented_pages = self.page_plan["initial_pages"][:3]

            dispatcher.dispatch_all(
                implemented_pages,
                data,
            )
            self.builder.save(output_path)

        except Exception:
            self.builder.close()
            self.builder = None
            raise

        # Do not close Word after successful generation.
        return output_path