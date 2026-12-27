


"""Generate editable University of Yazd documents."""
import json
from ..docgen.metadata import set_variable
import re
from pathlib import Path
from .word_builder import WordDocumentBuilder
from .page_resolver import resolve_document_pages
from ..yazd.constants import DOCUMENT_TYPE_MENU_FA, DocumentType
from .page_dispatcher import PageDispatcher
from .remaining_page_builders import RemainingPageBuilders
from ..yazd.names import Field

OUTPUT_DIR = Path.home() / "Documents" / "نگارها" / "یزدنگار"

def article_filename(form, fallback, max_len=80):
    """نام فایل مقاله را از عنوان انگلیسی می‌سازد؛ فاصله‌ها زیرخط می‌شوند."""

    text = (form.get("title_en") or "").strip()

    # اگر عنوان انگلیسی خالی بود، از نام پیش‌فرض استفاده می‌شود
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", text)
    name = re.sub(r"\s+", "_", name)
    name = re.sub(r"_+", "_", name).strip("_.")

    return name[:max_len].strip("_.") or fallback


def unique_path(folder, base_name, ext=".docx"):
    """اگر فایل با این نام وجود داشت، پسوند عددی اضافه می‌کند تا فایل قبلی بازنویسی نشود."""

    path = folder / f"{base_name}{ext}"
    number = 1

    while path.exists():
        path = folder / f"{base_name}_{number}{ext}"
        number += 1

    return path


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

        raise ValueError("نوع سند پشتیبانی نمی‌شود: {}".format(value))

    def __init__(self, output_dir=None, engine=None):
        self.output_dir = Path(output_dir or OUTPUT_DIR)
        self.engine = engine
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

        document = builder.document

        def get_value(key):
            return str(data.get(key, "") or "").strip()

        def add_control(paragraph, value, tag, title, start_at=0):

            paragraph_text = paragraph.Range.Text
            index = paragraph_text.find(value, start_at)

            if index < 0:
                return None

            start = paragraph.Range.Start + index
            end = start + len(value)

            target_range = document.Range(start, end)

            content_control = document.ContentControls.Add(
                0,
                target_range,
            )

            content_control.Tag = tag.value
            content_control.Title = title

            return content_control

        def add_line(
            text,
            font_size=14,
            bold=False,
            space_before=0,
            space_after=0,
            font_name="B Nazanin",
            control=None,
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

            if control:
                value, tag, title = control
                add_control(paragraph, value, tag, title)#title,
            #)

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
                control=(
                    university,
                    Field.UNIVERSITY_FA,
                    "نام دانشگاه",
                ),
            )

        if faculty:
            add_line(
                faculty,
                font_size=14,
                bold=True,
                space_after=2,
                control=(
                    faculty,
                    Field.DEPARTMENT_FA,
                    "نام دانشکده",
                ),
            )

        if department:
            add_line(
                department,
                font_size=14,
                bold=True,
                space_after=20,
                control=(
                    department,
                    Field.GROUP_FA,
                    "نام گروه آموزشی",
                ),
            )
            
        if faculty == "موارد دیگر":
            faculty = get_value("faculty_custom")
        if department == "موارد دیگر":
            department = get_value("department_custom")

        # -----------------------------------------
        # 3. Document type and academic information
        # -----------------------------------------

        document_type = get_value("document_type")
        education_level = get_value("education_level")

        heading = document_type

        if document_type in ("پایان نامه", "رساله"):
            if education_level:
                heading += " برای دریافت درجه " + education_level

        if heading:
            paragraph = add_line(
                heading,
                font_size=16,
                bold=True,
                space_after=10,
            )

            if education_level and document_type in ("پایان نامه", "رساله"):
                add_control(
                    paragraph,
                    education_level,
                    Field.ACADEMIC_DEGREE_FA,
                    "مقطع تحصیلی",
                    start_at=len(document_type),
                )

            if document_type:
                add_control(
                    paragraph,
                    document_type,
                    Field.TYPE_FA,
                    "نوع سند",
                )                  
        # -----------------------------------------
        # 4. Major and specialization
        # -----------------------------------------

        major = get_value("major")
        specialization = get_value("specialization")

        academic_info = []

        if major:
            academic_info.append(major)

        if specialization:
            academic_info.append(specialization)

        if academic_info:
            academic_text = "در رشته/گرایش " + " / ".join(academic_info)

            paragraph = add_line(
                academic_text,
                font_size=15,
                bold=True,
                space_after=24,
            )

            if specialization:
                start_at = 0

                if major:
                    start_at = academic_text.find(major) + len(major)

                add_control(
                    paragraph,
                    specialization,
                    Field.AREA_OF_STUDY_FA,
                    "گرایش تحصیلی",
                    start_at=start_at,
                )
            if major:
                add_control(
                    paragraph,
                    major,
                    Field.FIELD_OF_STUDY_FA,
                    "رشته تحصیلی",
                )


        # -----------------------------------------
        # 5. Main document title
        # -----------------------------------------

        title = get_value("title")

        if title:
            add_line(
                title,
                font_size=20,
                bold=True,
                space_after=24,
                control=(
                    title,
                    Field.TITLE_FA,
                    "عنوان تحقیق",
                ),
            )

        # -----------------------------------------
        # 6. Supervisor / course instructor
        # -----------------------------------------

        is_course_document = document_type == "تحقیق درسی، موضوع ویژه و گزارش کارورزی"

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
                control=(
                    instructor,
                    Field.SUPERVISOR_FA,
                    "نام استاد راهنما",
                ),
            )

        # -----------------------------------------
        # 7. Consultant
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
                    control=(
                        consultant,
                        Field.ADVISOR_FA,
                        "نام استاد مشاور",
                    ),
                )

        # -----------------------------------------
        # 8. Author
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
                control=(
                    author_name,
                    Field.AUTHOR_FA,
                    "نام نگارنده",
                ),
            )

                # یک پاراگراف خالی بعد از آخرین کنترل، تا section break داخل آن نیفتد
        document.Content.InsertParagraphAfter()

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
        abstract_text = str(data.get("abstract_text", "") or "").strip()

        keywords_text = str(data.get("keywords_text", "") or "").strip()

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

    def _add_defense_meeting(self, builder, data, resolved_page):
        """Build the blank University of Yazd defense meeting form."""

        document = builder.document

        def value(key):
            return str(data.get(key, "") or "").strip()

        def add_text(text, size=12, bold=False, alignment=2, before=0, after=2):
            paragraph = builder.add_paragraph(
                text=text,
                font_name="B Nazanin",
                font_size=size,
                bold=bold,
                alignment=alignment,
            )
            paragraph.Format.SpaceBefore = before
            paragraph.Format.SpaceAfter = after
            paragraph.Format.LineSpacing = 12

            return paragraph

        def add_table(rows, columns, contents, widths=None):
            position = document.Content.End - 1
            table = document.Tables.Add(
                document.Range(position, position),
                rows,
                columns,
            )

            # جدول را از نظر Word چپ‌به‌راست نگه می‌داریم؛
            # ترتیب ستون‌ها را خودمان برعکس می‌چینیم تا راست‌به‌چپ دیده شود.
            table.TableDirection = 0
            table.Borders.Enable = True
            table.AllowAutoFit = True

            # کاهش فاصله داخلی سلول‌ها
            table.TopPadding = 0
            table.BottomPadding = 0
            table.LeftPadding = 3
            table.RightPadding = 3

            for row_index, row_data in enumerate(contents, 1):
                # ستون اول در کد = راست‌ترین ستون در سند
                for column_index, text in enumerate(reversed(row_data), 1):
                    cell = table.Cell(row_index, column_index)
                    cell.Range.Text = str(text or "")

                    cell.VerticalAlignment = 1

                    paragraph_format = cell.Range.ParagraphFormat
                    paragraph_format.Alignment = 2
                    paragraph_format.ReadingOrder = 1
                    paragraph_format.SpaceBefore = 0
                    paragraph_format.SpaceAfter = 0

                    font = cell.Range.Font
                    font.Name = "B Nazanin"
                    font.NameBi = "B Nazanin"
                    font.Size = 9
                    font.SizeBi = 9

            if widths:
                for index, width in enumerate(reversed(widths), 1):
                    table.Columns(index).Width = width

            return table

        # Header
        header = add_table(
            1,
            3,
            [
                [
                    value("university"),
                    "صورت‌جلسه دفاع",
                    "لوگوی دانشگاه",
                ]
            ],
        )

        for index in range(1, 4):
            header.Cell(1, index).Range.Font.Bold = True
            header.Cell(1, index).Range.Font.Size = 13

        # Student and document information
        add_text("مشخصات دانشجو و سند", 14, True, 1, after=8)

        information = [
            ["نوع سند", value("document_type")],
            ["مقطع تحصیلی", value("education_level")],
            ["نام و نام خانوادگی دانشجو", value("author_name")],
            ["دانشکده", value("faculty")],
            ["گروه آموزشی", value("department")],
            ["رشته", value("major")],
            ["گرایش", value("specialization")],
            ["عنوان", value("title")],
            ["تاریخ دفاع", value("presentation_date")],
            ["شماره دانشجویی", ""],
        ]

        add_table(
            len(information),
            2,
            information,
        )

        # Defense result - intentionally blank
        add_text("نتیجه جلسه دفاع", 13, True, 1, after=5)

        add_table(
            2,
            2,
            [
                ["نتیجه", "□ قبول     □ مردود"],
                ["درجه", "□ عالی     □ بسیار خوب     □ خوب"],
            ],
        )

        # Committee members
        add_text("اعضای جلسه دفاع", 13, True, 1, after=5)

        committee = [
            ["سمت", "نام و نام خانوادگی", "مرتبه علمی", "امضا"],
            ["استاد راهنما", value("instructor"), "", ""],
            ["استاد مشاور", value("consultant"), "", ""],
            ["استاد داور اول", "", "", ""],
            ["استاد داور دوم", "", "", ""],
        ]

        add_table(
            len(committee),
            4,
            committee,
        )

        # Final approvals - intentionally blank
        add_text("تأیید نهایی", 13, True, 1, after=5)

        approvals = [
            ["عنوان", "نام و نام خانوادگی", "امضا", "تاریخ"],
            ["استاد ناظر", "", "", ""],
            ["مدیریت تحصیلات تکمیلی", "", "", ""],
        ]

        add_table(
            len(approvals),
            4,
            approvals,
        )

    def _add_legal_rights(self, builder, data, resolved_page):
        """Build the University of Yazd intellectual rights commitment page."""

        def get_value(key):
            return str(data.get(key, "") or "").strip()

        def add_text(
            text,
            size=12,
            bold=False,
            alignment=2,
            before=0,
            after=3,
        ):
            paragraph = builder.add_paragraph(
                text=text,
                font_name="B Nazanin",
                font_size=size,
                bold=bold,
                alignment=alignment,
                rtl=True,
            )

            paragraph.Format.SpaceBefore = before
            paragraph.Format.SpaceAfter = after
            paragraph.Format.LineSpacing = 15

            return paragraph

        # Start this form on a new page.
        end = builder.document.Content.End - 1
        builder.document.Range(end, end).InsertBreak(7)

        # University logo
        logo = builder.add_logo()
        logo.Alignment = 2
        logo.Format.SpaceAfter = 2

        # Page title
        add_text(
            "تعهد رعایت حقوق معنوی دانشگاه یزد",
            size=14,
            bold=True,
            alignment=1,
            after=8,
        )

        add_text(
            "تحصیلات تکمیلی",
            size=11,
            bold=True,
            alignment=2,
            after=5,
        )

        # Student and document information
        author = get_value("author_name")
        education = get_value("education_level")
        major = get_value("major")
        specialization = get_value("specialization")
        defense_date = get_value("presentation_date")
        document_type = get_value("document_type")
        title = get_value("title")

        introduction = (
            "اینجانب {} دانش‌آموخته مقطع {} در رشته {} "
            "گرایش {} که در تاریخ {} از {} خود تحت عنوان: {} "
            "با کسب درجه ........................ دفاع نموده‌ام، "
            "شرعاً و قانوناً متعهد می‌شوم:"
        ).format(
            author,
            education,
            major,
            specialization,
            defense_date,
            document_type,
            title,
        )

        add_text(
            introduction,
            size=11,
            alignment=2,
            after=7,
        )

        # Commitment clauses - original template text
        clauses = [
            "۱) مطالب مندرج در این {} حاصل تحقیق و پژوهش اینجانب بوده و در مواردی که از دستاوردهای علمی و پژوهشی دیگران اعم از پایان‌نامه، کتاب، مقاله و غیره استفاده نموده‌ام، رعایت کامل امانت را نموده و ضمن رعایت قواعد مرجع‌دهی، اقدام به ذکر آن‌ها در فهرست منابع نموده‌ام.".format(
                document_type
            ),
            "۲) تمام یا بخشی از این {} قبلاً برای دریافت هیچ مدرک تحصیلی (هم‌سطح، پایین‌تر یا بالاتر) در سایر دانشگاه‌ها و مؤسسات آموزش عالی ارائه نشده است.".format(
                document_type
            ),
            "۳) مقالات مستخرج از این {} کاملاً حاصل کار اینجانب بوده و از هرگونه جعل داده و یا تغییر اطلاعات پرهیز نموده‌ام. همچنین با آگاهی کامل از مفاد اصول اخلاق علمی، خود را ملزم به رعایت آن و عدم انجام سرقت و جعل علمی می‌دانم.".format(
                document_type
            ),
            "۴) از ارسال همزمان و یا تکراری مقالات مستخرج از این {} به نشریات و یا کنگره‌های گوناگون خودداری نموده و می‌نمایم.".format(
                document_type
            ),
            "۵) کلیه حقوق مادی و معنوی حاصل از این {} متعلق به دانشگاه یزد بوده و متعهد می‌شوم هرگونه بهره‌مندی و یا نشر دستاوردهای حاصل از این تحقیق اعم از چاپ کتاب، مقاله، ثبت اختراع و غیره (در زمان دانشجویی و یا بعد از فراغت از تحصیل) با کسب اجازه از استاد/استادان راهنما، مشاور و ذکر نام دانشگاه یزد باشد.".format(
                document_type
            ),
            "۶) در صورت اثبات تخلف (در هر زمان) مسئولیت حقوقی آن بطور کامل برعهده اینجانب بوده و می‌پذیرم مدرک تحصیلی صادر شده توسط دانشگاه یزد از درجه اعتبار ساقط گردد و اینجانب هیچگونه ادعایی نخواهم داشت.",
            "۷) برای انجام مراحل قبل و بعد از دفاع آیین‌نامه‌ها و شیوه‌نامه‌های مربوط در وب‌سایت تحصیلات تکمیلی دانشگاه را بطور دقیق مطالعه کرده‌ام و به مفاد آنها پایبند هستم.",
        ]

        for clause in clauses:
            add_text(
                clause,
                size=11,
                alignment=2,
                after=3,
            )

        # Student signature area - intentionally blank
        add_text(
            "نام و نام خانوادگی دانشجو: .................................",
            size=12,
            bold=True,
            alignment=1,
            before=7,
            after=3,
        )

        add_text(
            "امضا و تاریخ: .................................",
            size=12,
            bold=True,
            alignment=1,
            after=0,
        )

    def _add_research_ethics(self, builder, data, resolved_page):
        """Build the research ethics charter based on the original template."""

        document = builder.document

        # Start on a new page.
        end = document.Content.End - 1
        document.Range(end, end).InsertBreak(7)

        paragraphs = [
            ("وزارت علوم، تحقیقات و فناوری", 12, True, 1),
            ("معاونت پژوهش و فناوری", 12, True, 1),
            ("", 10, False, 1),
            ("به نام خدا", 13, True, 1),
            ("", 8, False, 1),
            ("منشور اخلاق پژوهش", 15, True, 1),
            ("", 8, False, 1),
            (
                "با استعانت از خدای سبحان و با اعتقاد راسخ به اینکه عالم "
                "محضر خداست و او همواره ناظر بر اعمال ماست و به منظور "
                "انجام شایسته پژوهش‌های اصیل، تولید دانش جدید و بهسازی "
                "زندگانی بشر، ما دانشجویان و اعضای هیئت علمی دانشگاه‌ها "
                "و پژوهشگاه‌های کشور:",
                11,
                False,
                3,
            ),
            (
                "• تمام تلاش خود را برای کشف حقیقت و فقط حقیقت به کار "
                "خواهیم بست و از هر گونه جعل و تحریف در فعالیت‌های علمی "
                "پرهیز می‌کنیم.",
                10,
                False,
                3,
            ),
            (
                "• حقوق پژوهشگران، پژوهیدگان (انسان، حیوان، گیاه و اشیاء)، "
                "سازمان‌ها و سایر صاحبان حقوق را به رسمیت می‌شناسیم و "
                "در حفظ آن می‌کوشیم.",
                10,
                False,
                3,
            ),
            (
                "• به مالکیت مادی و معنوی آثار پژوهشی ارج می‌نهیم، برای "
                "انجام پژوهشی اصیل اهتمام ورزیده و از سرقت علمی و ارجاع "
                "نامناسب اجتناب می‌کنیم.",
                10,
                False,
                3,
            ),
            (
                "• ضمن پایبندی به انصاف و اجتناب از هر گونه تبعیض و تعصب، "
                "در کلیه فعالیت‌های پژوهشی رهیافتی نقادانه اتخاذ می‌کنیم.",
                10,
                False,
                3,
            ),
            (
                "• ضمن امانت‌داری، از منابع و امکانات اقتصادی، انسانی و "
                "فنی موجود استفاده بهره‌ورانه می‌کنیم.",
                10,
                False,
                3,
            ),
            (
                "• از انتشار غیراخلاقی نتایج پژوهش نظیر انتشار موازی، "
                "همپوشان و چندگانه (تکه‌ای) پرهیز می‌کنیم.",
                10,
                False,
                3,
            ),
            (
                "• اصل محرمانه بودن و رازداری را محور تمام فعالیت‌های "
                "پژوهشی خود قرار می‌دهیم.",
                10,
                False,
                3,
            ),
            (
                "• در همه فعالیت‌های پژوهشی به منافع ملی توجه کرده و "
                "برای تحقق آن می‌کوشیم.",
                10,
                False,
                3,
            ),
            (
                "• خویش را ملزم به رعایت کلیه هنجارهای علمی رشته خود، "
                "قوانین و مقررات، سیاست‌های حرفه‌ای، سازمانی، دولتی و "
                "راهبردهای ملی در همه مراحل پژوهش می‌دانیم.",
                10,
                False,
                3,
            ),
            (
                "• رعایت اصول اخلاق در پژوهش را اقدامی فرهنگی می‌دانیم "
                "و به منظور بالندگی این فرهنگ، به ترویج و اشاعه آن در "
                "جامعه اهتمام می‌ورزیم.",
                10,
                False,
                3,
            ),
            ("", 7, False, 1),
            (
                "نام و امضاء دانشجو:                                      "
                "نام و امضاء استاد راهنما:",
                11,
                True,
                1,
            ),
        ]

        # One-cell frame, matching the original document structure.
        position = document.Content.End - 1
        table = document.Tables.Add(
            document.Range(position, position),
            1,
            1,
        )

        table.TableDirection = 1
        table.Borders.Enable = True
        table.AllowAutoFit = True

        cell = table.Cell(1, 1)
        cell.VerticalAlignment = 1
        cell.TopPadding = 8
        cell.BottomPadding = 8
        cell.LeftPadding = 10
        cell.RightPadding = 10

        cell.Range.Text = "\r".join(item[0] for item in paragraphs)

        for index, item in enumerate(paragraphs, 1):
            text, size, bold, alignment = item

            paragraph = cell.Range.Paragraphs(index)
            # تراز دوطرفه (۳) در متن فارسی باعث کشیدگی خط‌ها می‌شود؛ راست‌چین (۲) می‌کنیم
            paragraph.Alignment = 2 if alignment == 3 else alignment
            paragraph.Format.ReadingOrder = 1
            paragraph.Format.SpaceBefore = 0
            paragraph.Format.SpaceAfter = 3 if text else 0
            paragraph.Format.LineSpacing = 13

            font = paragraph.Range.Font
            font.Name = "B Nazanin"
            font.NameBi = "B Nazanin"
            font.NameAscii = "Times New Roman"
            font.Size = size
            font.SizeBi = size
            font.Bold = bold

    def _add_preface(self, builder, data, resolved_page):
        """Build the preface page."""

        document = builder.document

        # Start on a new page.
        end = document.Content.End - 1
        document.Range(end, end).InsertBreak(7)

        # Original page heading.
        builder.add_paragraph(
            text="پیشگفتار",
            font_name="B Nazanin",
            font_size=16,
            bold=True,
            alignment=1,
        )

        # Original editable instruction.
        builder.add_paragraph(
            text=(
                "متن پیشگفتار را از این سطر به بعد تایپ کنید "
                "(محتوای این سطر را پاک کنید)."
            ),
            font_name="B Nazanin",
            font_size=14,
            alignment=2,
        )

    def _add_acknowledgment(self, builder, data, resolved_page):
        """Build the acknowledgment page."""

        document = builder.document

        # Original page heading.
        heading = builder.add_paragraph(
            text="سپاس و قدردانی:",
            font_name="B Nazanin",
            font_size=16,
            bold=True,
            alignment=2,
        )
        heading.Format.LeftIndent = 198.35
        heading.Format.PageBreakBefore = True

        # Editable placeholder.
        placeholder_text = "متن سپاس و قدردانی خود را اینجا وارد کنید."

        paragraph = builder.add_paragraph(
            text=placeholder_text,
            font_name="B Nazanin",
            font_size=14,
            alignment=2,
        )
        paragraph.Format.LeftIndent = 198.35
        paragraph.Format.PageBreakBefore = False

        target_range = paragraph.Range.Duplicate

        content_control = document.ContentControls.Add(
            0,
            target_range,
        )

        content_control.Tag = "_field_Acknowledgment_Fa"
        content_control.Title = "متن سپاس و قدردانی"

        return paragraph

    def _add_dedication(self, builder, data, resolved_page):
        """Build the optional University of Yazd dedication page."""

        document = builder.document

        # Start on a new page.
        end = document.Content.End - 1
        document.Range(end, end).InsertBreak(7)

        # Page heading.
        heading = builder.add_paragraph(
            text="تقدیم به:",
            font_name="B Nazanin",
            font_size=16,
            bold=True,
            alignment=1,
        )
        heading.Format.SpaceAfter = 24

        # Editable dedication placeholder.
        placeholder_text = "متن تقدیم خود را اینجا وارد کنید"

        placeholder = builder.add_paragraph(
            text=placeholder_text,
            font_name="B Nazanin",
            font_size=14,
            alignment=2,
        )

        # Mark the placeholder so the dedication dialog can find it.
        target_range = placeholder.Range.Duplicate
        # target_range.End = target_range.End - 1

        content_control = document.ContentControls.Add(
            0,
            target_range,
        )

        content_control.Tag = "_field_Dedication_Fa"
        content_control.Title = "متن تقدیم"

    def _create_page_dispatcher(self):
        """Register implemented page builders."""

        dispatcher = PageDispatcher(self.builder)

        remaining_builders = RemainingPageBuilders()

        for page_id, handler in remaining_builders.handlers().items():
            dispatcher.register(page_id, handler)

        dispatcher.register(
            "Preface",
            self._add_preface,
        )

        dispatcher.register(
            "Acknowledgment",
            self._add_acknowledgment,
        )

        dispatcher.register(
            "Dedication",
            self._add_dedication,
        )

        dispatcher.register(
            "ResearchEthics",
            self._add_research_ethics,
        )

        dispatcher.register(
            "LegalRights",
            self._add_legal_rights,
        )

        dispatcher.register(
            "DefenseMeeting",
            self._add_defense_meeting,
        )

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

        if self.engine is None:
            raise RuntimeError("موتور اصلی Word به سازنده سند متصل نشده است.")

        self.builder = WordDocumentBuilder(self.engine)
        try:
            self.builder.create()
            dispatcher = self._create_page_dispatcher()

            pages_to_generate = list(self.page_plan["initial_pages"])

            selected_optional_ids = set(data.get("selected_optional_pages", []) or [])

            # Backward compatibility with the three existing checkboxes.
            legacy_optional_flags = {
                "Dedication": data.get("include_dedication", False),
                "Acknowledgment": data.get("include_acknowledgment", False),
                "Preface": data.get("include_preface", False),
            }

            for page in self.page_plan["optional_pages"]:
                if page.page_id in selected_optional_ids or legacy_optional_flags.get(
                    page.page_id, False
                ):
                    pages_to_generate.append(page)

            pages_to_generate.sort(key=lambda page: page.order)
            # Preserve the original page order
            pages_to_generate.sort(key=lambda page: page.order)

            implemented_pages = [
                page for page in pages_to_generate if dispatcher.supports(page.page_id)
            ]

            dispatcher.dispatch_all(
                implemented_pages,
                data,
            )

            try:
                self.builder.document.Fields.Update()
            except Exception:
                self.builder.close()
                raise
            set_variable(
                self.builder.document,
                "_variable_id_FormData",
                json.dumps(data, ensure_ascii=False),
            )
            self.builder.save(output_path)

        except Exception:
            self.builder.close()
            self.builder = None
            raise

        # Do not close Word after successful generation.
        return output_path
