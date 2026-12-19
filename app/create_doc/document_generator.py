
"""Generate editable University of Yazd documents."""

import re
from pathlib import Path
from .word_builder import WordDocumentBuilder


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


    def __init__(self, output_dir=None):
        self.output_dir = Path(output_dir or OUTPUT_DIR)
        self.builder = None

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

    def _add_document_content(self, data):
        builder = self.builder

        # University logo
        builder.add_logo()

        # University information
        for key in ("university", "faculty", "department"):
            value = data.get(key, "").strip()
            if value:
                builder.add_paragraph(
                    value,
                    font_size=14,
                    alignment=1,
                )

        # Document title
        title = data.get("title", "").strip()
        if title:
            builder.add_paragraph(
                title,
                font_size=18,
                bold=True,
                alignment=1,
            )

        title_english = data.get("title_english", "").strip()
        if title_english:
            builder.add_paragraph(
                title_english,
                font_name="Times New Roman",
                font_size=14,
                alignment=1,
                rtl=False,
            )

        # Remaining document information
        # Remaining document information
        field_labels = dict(self.FIELD_LABELS)

        is_course_document = (
            data.get("document_type", "").strip()
            == "تحقیق درسی، موضوع ویژه و گزارش کارورزی"
        )

        if is_course_document:
            field_labels.update({
                "instructor": "استاد درس",
                "instructor_english": "Course Instructor",
                "presentation_date": "تاریخ ارائه",
                "presentation_date_english": "Presentation Date",
            })

        else:
            field_labels.update({
                "instructor": "استاد(ان) راهنما",
                "instructor_english": "Supervisor(s)",
                "consultant": "استاد(ان) مشاور",
                "consultant_english": "Consultant(s)",
                "presentation_date": "تاریخ دفاع",
                "presentation_date_english": "Defense Date",
            })

        for key, label in field_labels.items():
            value = data.get(key, "").strip()

            if value:
                builder.add_paragraph(
                    "{}: {}".format(label, value),
                    font_size=14,
                    alignment=2,
                )
                # Bismillah - dedicated second page
        template = data.get("bismillah_template", "")
        character = data.get("bismillah_char", "")

        font_name = self.BISMILLAH_FONTS.get(template)

        if not font_name:
            raise ValueError("قالب بسم‌الله معتبر نیست.")

        if not character:
            raise ValueError("نشان بسم‌الله انتخاب نشده است.")

        builder.add_bismillah(
                character=character,
                font_name=font_name,
            )

    def generate(self, data):
        """Create, save and leave the document open in Word."""

        document_name = data.get("document_name", "").strip()
        if not document_name:
            raise ValueError("نام سند وارد نشده است.")

        output_path = self._get_output_path(document_name)

        self.builder = WordDocumentBuilder()

        try:
            self.builder.create()
            self._add_document_content(data)
            self.builder.save(output_path)

        except Exception:
            self.builder.close()
            self.builder = None
            raise

        # Do not close Word after successful generation.
        return output_path
