"""Builders for the remaining University of Yazd document pages.

All pages are generated through Word COM. No DOTM/DOTX/DOCX source
file is loaded at runtime.
"""

from ..yazd.constants import DOCUMENT_TYPE_MENU_FA, DOCUMENT_TYPE_EN
from ..yazd.departments import department_names, get_degrees, group_names


class WdStyle:
    """شناسه‌های ثابت استایل‌های داخلی Word (مستقل از زبان نرم‌افزار)."""
    NORMAL = -1
    TITLE = -63
    BODY_TEXT = -67

    @staticmethod
    def heading(level):
        return -1 - level

class RemainingPageBuilders:
    """Create the 20 pages not yet implemented by DocumentGenerator."""

    CHAPTER_TITLES = {
        1: "فصل اوّل: مقدمه",
        2: "فصل دوم: مروری بر منابع و مطالعات انجام شده",
        3: "فصل سوم: روش تحقیق",
        4: "فصل چهارم: نتایج، تجزیه و تحلیل و تفسیر آنها",
        5: "فصل پنجم: بحث، نتیجه‌گیری و پیشنهادها",
        6: "فصل ششم: عنوان را وارد کنید",
        7: "فصل هفتم: عنوان را وارد کنید",
        8: "فصل هشتم: عنوان را وارد کنید",
        9: "فصل نهم: عنوان را وارد کنید",
        10: "فصل دهم: عنوان را وارد کنید",
    }

    DEFAULT_INTRODUCTION = (
        "هدف از فصل مقدمه، بیان مسئله، ضرورت انجام مسئله، شرح مختصری از "
        "موضوع تحقيق و اهميت آن و اشاره به محتوای فصل‌های بعدی است."
    )

    def handlers(self):
        """Return page-id to handler mappings for PageDispatcher."""
        handlers = {
            "TableOfContents": self._add_table_of_contents,
            "TableOfFigures": self._add_table_of_figures,
            "TableOfTables": self._add_table_of_tables,
            "Abbreviations": self._add_abbreviations,
            "Appendices": self._add_appendices,
            "Endnotes": self._add_endnotes,
            "Glossary": self._add_glossary,
            "Sources": self._add_sources,
            "EnglishAbstract": self._add_english_abstract,
            "EnglishIdentity": self._add_english_identity,
        }

        for number in range(1, 11):
            page_id = "Chapter{}".format(number)
            handlers[page_id] = (
                lambda builder, data, page, chapter_number=number:
                self._add_chapter(builder, data, page, chapter_number)
            )

        return handlers

    @staticmethod
    def _apply_style(paragraph, builder, style_id):
        """Apply a built-in Word style by its numeric ID and report the result."""
        style = builder.document.Styles(style_id)
        paragraph.Range.Style = style


    def _add_page_heading(
        self,
        builder,
        text,
        font_name="B Nazanin",
        font_size=16,
        alignment=1,
        style_name=WdStyle.heading(1),
    ):
        """Insert a page heading and start it on a fresh page."""
        paragraph = builder.add_paragraph(
            text=text,
            font_name=font_name,
            font_size=font_size,
            bold=True,
            alignment=alignment,
            rtl=(font_name != "Times New Roman"),
        )
        self._apply_style(paragraph, builder, style_name)
        paragraph.Alignment = alignment
        paragraph.Format.ReadingOrder = (
            1 if font_name != "Times New Roman" else 0
        )
        paragraph.Range.Font.Name = font_name
        paragraph.Range.Font.NameAscii = font_name
        paragraph.Range.Font.NameBi = font_name
        paragraph.Range.Font.Size = font_size
        paragraph.Range.Font.SizeBi = font_size
        paragraph.Range.Font.Bold = True
        paragraph.Format.SpaceAfter = 12
        paragraph.Format.PageBreakBefore = True
        return paragraph

    def _add_subheading(self, builder, text, level=2):
        paragraph = builder.add_paragraph(
            text=text,
            font_name="B Nazanin",
            font_size=14,
            bold=True,
            alignment=2,
        )
        self._apply_style(paragraph, builder, WdStyle.heading(level))

        paragraph.Alignment = 2
        paragraph.Format.ReadingOrder = 1
        paragraph.Range.Font.Name = "B Nazanin"
        paragraph.Range.Font.NameAscii = "Times New Roman"
        paragraph.Range.Font.NameBi = "B Nazanin"
        paragraph.Range.Font.Size = 14
        paragraph.Range.Font.SizeBi = 14
        paragraph.Range.Font.Bold = True
        paragraph.Format.SpaceBefore = 8
        paragraph.Format.SpaceAfter = 5
        return paragraph

    @staticmethod
    def _add_content_control(
        builder,
        paragraph,
        tag,
        title,
        control_type=0,
    ):
        """Wrap the text of the last added paragraph in a content control."""

        if control_type == 2:  # wdContentControlPicture
            inline_shapes = paragraph.Range.InlineShapes

            if inline_shapes.Count != 1:
                raise RuntimeError(
                    "Expected exactly one inline picture for: {}".format(tag)
                )

            target_range = inline_shapes(1).Range.Duplicate
        else:
            start, end = builder.last_text_range
            if end <= start:
                raise RuntimeError("Empty paragraph for: {}".format(tag))
            target_range = builder.document.Range(start, end)

        control = builder.document.ContentControls.Add(
            control_type,
            target_range,
        )

        control.Tag = tag
        control.Title = title

        return control
    
    def _add_controlled_paragraph(
        self,
        builder,
        text,
        tag,
        title,
        font_name="B Nazanin",
        font_size=14,
        alignment=2,
        bold=False,
        rtl=True,
    ):
        paragraph = builder.add_paragraph(
            text=text,
            font_name=font_name,
            font_size=font_size,
            bold=bold,
            alignment=alignment,
            rtl=rtl,
        )
        self._add_content_control(builder, paragraph, tag, title)
        return paragraph
    
    @staticmethod
    def _add_word_field(builder, instruction):
        """Insert a native Word field at the end of the document."""
        document = builder.document
        position = document.Content.End - 1
        target = document.Range(position, position)
        return document.Fields.Add(
            target,
            -1,  # wdFieldEmpty
            instruction,
            False,
        )

    # ------------------------------------------------------------------
    # Lists and indexes
    # ------------------------------------------------------------------

    def _add_table_of_contents(self, builder, data, resolved_page):
        self._add_page_heading(
            builder,
            "فهرست مطالب",
            style_name=WdStyle.NORMAL
        )
        return self._add_word_field(
            builder,
            'TOC \\o "1-9" \\h \\z \\u',
        )

    def _add_table_of_figures(self, builder, data, resolved_page):
        self._add_page_heading(
            builder,
            "فهرست شکل‌ها/نمودارها",
            style_name=WdStyle.NORMAL
        )
        return self._add_word_field(
            builder,
            'TOC \\h \\z \\c "شکل"',
        )

    def _add_table_of_tables(self, builder, data, resolved_page):
        self._add_page_heading(
            builder,
            "فهرست جدول‌ها",
            style_name=WdStyle.NORMAL
        )
        return self._add_word_field(
            builder,
            'TOC \\h \\z \\c "جدول"',
        )

    def _add_abbreviations(self, builder, data, resolved_page):
        self._add_page_heading(
            builder,
            "فهرست نمادهای اختصاری و اختصارات",
            style_name=WdStyle.NORMAL
        )
        return self._add_controlled_paragraph(
            builder,
            "محل درج فهرست نمادهای اختصاری",
            "_field_Abbreviations",
            "فهرست نمادهای اختصاری",
        )

    def _add_glossary(self, builder, data, resolved_page):
        """Create an editable glossary table (the source page was incomplete)."""
        self._add_page_heading(
            builder,
            "واژه‌نامه",
            style_name=WdStyle.NORMAL
        )
        document = builder.document
        position = document.Content.End - 1
        table = document.Tables.Add(
            document.Range(position, position),
            9,
            2,
        )
        table.TableDirection = 1  # Right-to-left
        table.Borders.Enable = True
        table.AllowAutoFit = True
        table.TopPadding = 3
        table.BottomPadding = 3
        table.LeftPadding = 5
        table.RightPadding = 5

        rows = [["واژه", "تعریف / معادل"]]
        rows.extend([["", ""] for _ in range(8)])

        for row_index, row_values in enumerate(rows, 1):
            for column_index, value in enumerate(row_values, 1):
                cell = table.Cell(row_index, column_index)
                cell.Range.Text = value
                cell.VerticalAlignment = 1
                paragraph_format = cell.Range.ParagraphFormat
                paragraph_format.Alignment = 2
                paragraph_format.ReadingOrder = 1
                paragraph_format.SpaceBefore = 0
                paragraph_format.SpaceAfter = 0
                font = cell.Range.Font
                font.Name = "B Nazanin"
                font.NameAscii = "Times New Roman"
                font.NameBi = "B Nazanin"
                font.Size = 12
                font.SizeBi = 12
                if row_index == 1:
                    font.Bold = True
        return table

    def _add_sources(self, builder, data, resolved_page):
        self._add_page_heading(
            builder,
            "منابع و مآخذ",
        )
        paragraph = builder.add_paragraph(
            text=(
                "تنها منابعی در این فهرست نمایش داده می‌شوند که در متن "
                "به آن‌ها ارجاع داده شده باشد."
            ),
            font_name="B Nazanin",
            font_size=11,
            alignment=3,
        )
        paragraph.Format.ReadingOrder = 1
        paragraph.Format.SpaceAfter = 10
        return self._add_word_field(
            builder,
            "BIBLIOGRAPHY \\* MERGEFORMAT",
        )

    # ------------------------------------------------------------------
    # Editable blank pages
    # ------------------------------------------------------------------

    def _add_appendices(self, builder, data, resolved_page):
        self._add_page_heading(builder, "پیوست‌ها")
        return self._add_controlled_paragraph(
            builder,
            "سطر شروع برای اضافه نمودن پیوست‌ها",
            "_field_Appendices_Content",
            "محتوای پیوست‌ها",
        )

    def _add_endnotes(self, builder, data, resolved_page):
        self._add_page_heading(builder, "پی‌نوشت")
        return self._add_controlled_paragraph(
            builder,
            "سطر شروع برای اضافه نمودن پی‌نوشت‌ها",
            "_field_Endnotes_Content",
            "محتوای پی‌نوشت‌ها",
        )

    # ------------------------------------------------------------------
    # Chapters 1 through 10
    # ------------------------------------------------------------------

    def _chapter_sections(self, number):
        if number == 1:
            return [
                (2, "مقدمه", self.DEFAULT_INTRODUCTION),
            ]

        if number == 2:
            return [
                (
                    2,
                    "مقدمه",
                    "هدف از فصل مقدمه، بیان مسئله، ضرورت انجام مسئله، "
                    "شرح مختصری از موضوع تحقيق و اهميت آن و اشاره به "
                    "محتوای فصلهای بعدی است.",
                ),
                (
                    2,
                    "مروری بر ادبیات موضوع",
                    "ارائه‌ي تمام نتايج به دست آمده توسط ديگر محققان در "
                    "چند سال اخير در دنيا، همراه با ذكر مراجع است "
                    "(حدود 20 صفحه).",
                ),
                (
                    2,
                    "نتیجه‌گیری",
                    "در نتيجه‌گيري آخر فصل، با توجه به بررسي انجام‌شده بر "
                    "روي مراجع تحقيق، افق‌هاي تازه‌اي كه پيش‌روست يا "
                    "خلأهاي تحقيقاتي بيان مي‌شود.",
                ),
            ]

        if number == 3:
            return [
                (
                    2,
                    "مقدمه",
                    "شرح كامل روش تحقيق است. اين فصل بسته به نوع روش تحقيق "
                    "و با صلاحديد و نظر استاد راهنما مي‌تواند «مواد و روش‌ها» "
                    "نام‌گيرد. اين فصل حدود 15 صفحه است.",
                ),
                (
                    2,
                    "تشریح کامل روش تحقیق",
                    "در زير به تعدادي از روش‌هاي تحقيق اشاره شده است:",
                ),
                (
                    3,
                    "روش تحقیق آزمایشگاهی",
                    "توصيف كامل برنامه‌ي آزمايشگاهي شامل مواد مصرفي و نحوه‌ي "
                    "ساخت نمونه‌ها، شرح آزمايش‌ها شامل نحوه تنظيم و آماده "
                    "سازي آزمايش‌ها و دستگاه‌هاي مورد استفاده و دقت و نحوه‌ي "
                    "كاليبره كردن، شرح دستگاه ساخته شده (در صورت ساخت) و "
                    "ارائه‌ي روش اعتبارسنجي.",
                ),
                (
                    3,
                    "روش تحقیق آماری",
                    "توصيف ابزارهاي گردآوري اطلاعات كمي و كيفي، اندازه‌ي "
                    "نمونه‌ها، روش نمونه‌برداري، تشريح مباني روش آمار و "
                    "ارائه‌ي روش اعتبارسنجي.",
                ),
                (
                    3,
                    "روش تحقیق نرم‌افزارنویسی",
                    "توصيف كامل برنامه‌نويسي، مباني برنامه و ارائه‌ي روش "
                    "اعتبارسنجي.",
                ),
                (
                    3,
                    "روش تحقیق مطالعه‌ی موردی",
                    "توصيف كامل محل و موضوع مطالعه، علت انتخاب مورد و "
                    "پارامترهايي كه تحت ارزيابي قرار داده مي‌شوند، و ارائه‌ي "
                    "روش اعتبارسنجي.",
                ),
            ]

        if number == 4:
            return [
                (
                    2,
                    "مقدمه",
                    "ارائه‌ي داده‌ها، نتايج و تحليل و تفسير آنها در فصل چهارم "
                    "ارائه مي‌شود. تفاوت، تضاد يا تطابق بين نتايج تحقيق با "
                    "نتايج ديگر محققان بايد ذكر شود. تفسير و تحليل نتايج "
                    "نبايد بر اساس حدس و گمان باشد، بلكه بايد برمبناي نتايج "
                    "عملي استخراج‌شده از تحقيق و يا استناد به تحقيقات ديگران "
                    "باشد. در ارائه‌ي نتايج با توجه به راهنماي كلي نگارش فصل‌ها، "
                    "تا حد امكان تركيبي از نمودار و جدول استفاده شود. با توجه "
                    "به حجم و ماهيت تحقيق و با صلاحديد استاد راهنما، اين فصل "
                    "مي‌تواند تحت عنواني ديگر بيايد يا به دو فصل جداگانه با "
                    "عناوين مناسب، تفكيك شود. در صورتي که حجم داده‌ها زياد "
                    "باشد، بهتر است به صورت نمودار يا در قالب ضميمه ارائه نشده "
                    "و فقط نمونه‌ها در متن آورده شود. اين فصل فقط بايد به "
                    "جمع‌بندي دست‌آوردهاي فصل‌هاي چهارم و پنجم محدود و از ذكر "
                    "موارد جديد در آن خودداري شود. در عنوان اين فصل، به جاي "
                    "کلمه‌ي «تفسير» مي‌توان از واژگان «بحث» و «تحليل» هم "
                    "استفاده کرد. اين فصل حدود 40 صفحه است.",
                ),
            ]

        if number == 5:
            return [
                (
                    2,
                    "مقدمه",
                    "ارائه‌ي خلاصه‌اي از يافته‌هاي تحقيق جاري است. اين فصل "
                    "مي‌تواند حاوي يک مقدمه شامل مروري اجمالي بر مراحل انجام "
                    "تحقيق باشد (حدود يک صفحه). مطالب پاراگراف‌بندي شود و هر "
                    "پاراگراف به يك موضوع مستقل اختصاص يابد. فقط به ارائه‌ي "
                    "يافته‌ها و دست‌آوردها بسنده شود و از تعميم بي‌مورد نتايج "
                    "خودداري شود. از ارائه‌ي جداول و نمودارها اجتناب شود. "
                    "از ارائه‌ي عناوين كلي در حوزه‌ي تحقيق و پيشنهاد تحقيقات "
                    "آتي خودداري شود و كاملاً در چارچوب و زمينه‌ي مربوط به "
                    "تحقيق جاري باشد. اين فصل حدود 5 صفحه است.",
                ),
                (
                    2,
                    "بحث و جمع‌بندی",
                    "خلاصه‌اي از تمام يافته‌ها و دست‌آوردهاي تحقيق جاري است.",
                ),
                (
                    2,
                    "پیشنهادها",
                    "هدف بررسی و اشاره به پیشنهادهایی است که از انجام این "
                    "پایان‌نامه و نتایج به دست آمده در آن، حاصل شده باشد "
                    "(پیشنهادهایی که قبل از انجام این پایان‌نامه هم قابل طرح "
                    "بوده، یا پیشنهادهایی که به راحتی در طی همین تحقیق قابل "
                    "چک کردن بوده، پیشنهادهای چندان مناسبی نیست).",
                ),
            ]

        return [
            (2, "مقدمه", self.DEFAULT_INTRODUCTION),
        ]
    def _add_chapter(self, builder, data, resolved_page, number):
        title = self.CHAPTER_TITLES[number]
        heading = self._add_page_heading(
            builder,
            title,
            font_size=17,
            alignment=1,
            style_name=WdStyle.TITLE
        )
        self._add_content_control(
            builder,
            heading,
            "_field_Chapter{}_Title".format(number),
            "عنوان فصل {}".format(number),
        )

        hidden_title = builder.add_paragraph(
            text=title,
            font_name="B Nazanin",
            font_size=14,
            bold=True,
            alignment=1,
        )
        self._apply_style(hidden_title, builder, WdStyle.heading(1))

        hidden_title.Alignment = 1
        hidden_title.Format.ReadingOrder = 1
        hidden_title.Range.Font.Name = "B Nazanin"
        hidden_title.Range.Font.NameAscii = "Times New Roman"
        hidden_title.Range.Font.NameBi = "B Nazanin"
        hidden_title.Range.Font.Size = 14
        hidden_title.Range.Font.SizeBi = 14
        hidden_title.Range.Font.Bold = True
        hidden_title.Range.Font.Color = 16777215  # White: included in TOC.

        self._add_content_control(
            builder,
            hidden_title,
            "_field_Hidden_Chapter{}_Title".format(number),
            "عنوان پنهان فصل {} برای فهرست مطالب".format(number),
        )

        sections = self._chapter_sections(number)
        for index, (level, section_title, body_text) in enumerate(sections):
            section_heading = self._add_subheading(
                builder,
                section_title,
                level,
            )
            if index == 0:
                # The original chapter layout starts explanatory content
                # on the page after the standalone chapter-title page.
                section_heading.Format.PageBreakBefore = True

            paragraph = builder.add_paragraph(
                text=body_text,
                font_name="B Nazanin",
                font_size=13,
                alignment=3,
            )
            self._apply_style(paragraph, builder, WdStyle.BODY_TEXT)
            paragraph.Alignment = 3
            paragraph.Format.ReadingOrder = 1
            paragraph.Range.Font.Name = "B Nazanin"
            paragraph.Range.Font.NameAscii = "Times New Roman"
            paragraph.Range.Font.NameBi = "B Nazanin"
            paragraph.Range.Font.Size = 13
            paragraph.Range.Font.SizeBi = 13
            paragraph.Format.SpaceAfter = 8

        return heading
    # ------------------------------------------------------------------
    # English title pages
    # ------------------------------------------------------------------

    @staticmethod
    def _document_type_english(data):
        selected = str(data.get("document_type", "") or "").strip()
        for document_type, label in DOCUMENT_TYPE_MENU_FA.items():
            if selected == label:
                return DOCUMENT_TYPE_EN.get(document_type, "Thesis")
        return "Thesis"

    @staticmethod
    def _english_faculty(data):
        custom = str(data.get("faculty_custom_english", "") or "").strip()
        if custom:
            return custom

        selected = str(data.get("faculty", "") or "").strip()
        persian = department_names(english=False, add_other=False)
        english = department_names(english=True, add_other=False)
        try:
            return english[persian.index(selected)]
        except ValueError:
            return selected

    @staticmethod
    def _english_group(data):
        custom = str(data.get("department_custom_english", "") or "").strip()
        if custom:
            return custom

        faculty = str(data.get("faculty", "") or "").strip()
        selected = str(data.get("department", "") or "").strip()
        persian_groups = group_names(faculty, english=False)
        english_groups = group_names(faculty, english=True)
        try:
            return english_groups[persian_groups.index(selected)]
        except ValueError:
            return selected

    @staticmethod
    def _english_degree(data):
        selected = str(data.get("education_level", "") or "").strip()
        document_label = str(data.get("document_type", "") or "").strip()
        document_type = None
        for candidate, label in DOCUMENT_TYPE_MENU_FA.items():
            if label == document_label:
                document_type = candidate
                break

        for persian, english in get_degrees(document_type):
            if persian == selected:
                return english
        return selected

    def _add_english_abstract(self, builder, data, resolved_page):
        self._add_page_heading(
            builder,
            "Abstract",
            font_name="Times New Roman",
            font_size=16,
            alignment=1,
            style_name=WdStyle.NORMAL
        )

        abstract_placeholder = (
            "In the abstract text, avoid citing references and mentioning "
            "tables and figures. If it is necessary to introduce the research "
            "area and its theoretical foundations, it should be presented at "
            "most in the first paragraph of the abstract. Only present the "
            "research method and the final and central results, and avoid "
            "presenting general topics and results. Words or phrases explained "
            "in this section must be completely central and relevant to the "
            "subject of the research."
        )
        abstract = self._add_controlled_paragraph(
            builder,
            abstract_placeholder,
            "_field_Abstract_En",
            "متن چکیده انگلیسی",
            font_name="Times New Roman",
            font_size=11,
            alignment=3,
            rtl=False,
        )
        abstract.Format.SpaceAfter = 12

        label = builder.add_paragraph(
            text="Keywords:",
            font_name="Times New Roman",
            font_size=11,
            bold=True,
            alignment=0,
            rtl=False,
        )
        label.Format.SpaceAfter = 3

        return self._add_controlled_paragraph(
            builder,
            "The number of keywords or phrases should be at least three "
            "and at most five words or phrases.",
            "_field_Keywords_En",
            "کلیدواژه‌های انگلیسی",
            font_name="Times New Roman",
            font_size=11,
            alignment=0,
            rtl=False,
        )

    def _add_english_identity(self, builder, data, resolved_page):
        """Build the English title/identity page with editable fields."""
        logo = builder.add_logo()
        logo.Format.PageBreakBefore = True
        self._add_content_control(
            builder,
            logo,
            "_field_Icon_University",
            "University emblem",
            control_type=2,  # wdContentControlPicture
        )

        university = str(data.get("university", "") or "").strip()
        if university == "دانشگاه یزد":
            university = "University of Yazd"
        elif not university:
            university = "University"

        faculty = self._english_faculty(data) or "Department"
        group = self._english_group(data) or "Group"
        document_type = self._document_type_english(data)
        degree = self._english_degree(data) or "Degree"
        field_parts = [
            str(data.get("major_english", "") or "").strip(),
            str(data.get("specialization_english", "") or "").strip(),
        ]
        field_of_study = " / ".join(
            item for item in field_parts if item
        ) or "Field of Study"
        title = str(data.get("title_english", "") or "").strip() or "Title"
        author = (
            str(data.get("author_name_english", "") or "").strip()
            or "Author"
        )
        date = (
            str(data.get("presentation_date_english", "") or "").strip()
            or "Defense Date"
        )
        supervisor = (
            str(data.get("instructor_english", "") or "").strip()
            or "Supervisor"
        )
        advisor = (
            str(data.get("consultant_english", "") or "").strip()
            or "Advisor (Optional)"
        )

        self._add_controlled_paragraph(
            builder, university, "_field_University_En", "University",
            font_name="Times New Roman", font_size=12,
            alignment=1, rtl=False,
        )
        self._add_controlled_paragraph(
            builder, faculty, "_field_Department_En", "Department",
            font_name="Times New Roman", font_size=12,
            alignment=1, rtl=False,
        )
        self._add_controlled_paragraph(
            builder, group, "_field_Group_En", "Group",
            font_name="Times New Roman", font_size=12,
            alignment=1, rtl=False,
        )
        self._add_controlled_paragraph(
            builder, document_type, "_field_Type_En", "Document type",
            font_name="Times New Roman", font_size=12,
            alignment=1, rtl=False,
        )

        builder.add_paragraph(
            text=(
                "Submitted in Partial Fulfillment of the Requirements "
                "for the Degree"
            ),
            font_name="Times New Roman",
            font_size=12,
            alignment=1,
            rtl=False,
        )
        self._add_controlled_paragraph(
            builder, degree, "_field_AcademicDegree_En", "Degree",
            font_name="Times New Roman", font_size=12,
            alignment=1, rtl=False,
        )
        builder.add_paragraph(
            text="in Field of Study",
            font_name="Times New Roman",
            font_size=12,
            alignment=1,
            rtl=False,
        )
        self._add_controlled_paragraph(
            builder, field_of_study, "_field_FieldOfStudy_En", "Field of Study",
            font_name="Times New Roman", font_size=12,
            alignment=1, rtl=False,
        )
        self._add_controlled_paragraph(
            builder, title, "_field_Title_En", "Title",
            font_name="Times New Roman", font_size=16,
            alignment=1, bold=True, rtl=False,
        )
        self._add_controlled_paragraph(
            builder, "By:", "_field_Author_Title_En", "Author label",
            font_name="Times New Roman", font_size=12,
            alignment=1, rtl=False,
        )
        self._add_controlled_paragraph(
            builder, author, "_field_Author_En", "Author",
            font_name="Times New Roman", font_size=14,
            alignment=1, rtl=False,
        )

        builder.add_paragraph(
            text="Evaluated and Approved by",
            font_name="Times New Roman",
            font_size=12,
            alignment=1,
            rtl=False,
        )
        self._add_controlled_paragraph(
            builder, document_type, "_field_Type_En", "Committee document type",
            font_name="Times New Roman", font_size=12,
            alignment=1, rtl=False,
        )
        builder.add_paragraph(
            text="Committee, on",
            font_name="Times New Roman",
            font_size=12,
            alignment=1,
            rtl=False,
        )
        self._add_controlled_paragraph(
            builder, date, "_field_DefenseDate_En", "Defense Date",
            font_name="Times New Roman", font_size=12,
            alignment=1, rtl=False,
        )

        self._add_controlled_paragraph(
            builder, "Supervisor:", "_field_Supervisor_Title_En",
            "Supervisor label",
            font_name="Times New Roman", font_size=12,
            alignment=0, rtl=False,
        )
        self._add_controlled_paragraph(
            builder, supervisor, "_field_Supervisor_En", "Supervisor",
            font_name="Times New Roman", font_size=12,
            alignment=0, rtl=False,
        )
        self._add_controlled_paragraph(
            builder, "Advisor:", "_field_Advisor_Title_En", "Advisor label",
            font_name="Times New Roman", font_size=12,
            alignment=0, rtl=False,
        )
        self._add_controlled_paragraph(
            builder, advisor, "_field_Advisor_En", "Advisor",
            font_name="Times New Roman", font_size=12,
            alignment=0, rtl=False,
        )

        for index in range(1, 3):
            self._add_controlled_paragraph(
                builder,
                "Choose an item. (Examiner)",
                "Name Of Examiner",
                "Name Of Examiner {}".format(index),
                font_name="Times New Roman",
                font_size=12,
                alignment=0,
                rtl=False,
            )

        return None
