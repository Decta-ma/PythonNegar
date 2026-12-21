# -*- coding: utf-8 -*-
"""چیدمان صفحه‌های آزاد یزد: حاشیه‌ها، Section Break، هدر، فوتر و شماره صفحه.

مقدارها از sectPr و header/footer قالب‌های رسمی (IslamicAzadUniversityYazd) خوانده شده:
    - حاشیه: بالا ۳، راست ۳، پایین ۳، چپ ۲ سانتی‌متر؛ فاصلهٔ هدر و فوتر ۱.۲۵ سانتی‌متر
    - شماره صفحه: بسم‌الله با start=1 و فرمت ابجد؛ چکیده فارسی دوباره از ۱ با ارقام عددی
    - فصل‌ها، منابع و پیوست‌ها: titlePg (صفحهٔ اول بدون هدر/فوتر)،
      هدر = STYLEREF 1 با خط زیرین، فوتر = شماره صفحه وسط
"""

from app.docgen.com_retry import retry

CM = 28.3464567

# WdPageNumberStyle
NUMBER_ARABIC = 0
NUMBER_ABJAD = 48          # arabicAbjad (wdPageNumberStyleArabicLetter2) - روی Word تأیید نشده

# WdHeaderFooterIndex
HF_PRIMARY = 1
HF_FIRST = 2
HF_EVEN = 3

FONT_NAME = "B Nazanin"

# فقط کلیدهای داده‌شده اثر دارند:
#   style         : فرمت شماره صفحه‌ی این Section
#   restart       : شماره از ۱ شروع شود
#   footer_page   : در فوتر شماره صفحه نمایش داده شود
#   header_chapter: در هدر عنوان فصل (STYLEREF 1) با خط زیرین بیاید
#   first_blank   : صفحه‌ی اول Section بدون هدر و فوتر (titlePg)
PLAIN = {}
FRONT_HIDDEN = {"style": NUMBER_ABJAD}
FRONT_NUMBERED = {"style": NUMBER_ABJAD, "footer_page": True}
BODY = {
    "style": NUMBER_ARABIC,
    "footer_page": True,
    "header_chapter": True,
    "first_blank": True,
}

PAGE_LAYOUTS = {
    "InTheNameOfAllah": {"style": NUMBER_ABJAD, "restart": True},
    "PersianIdentity": FRONT_HIDDEN,
    "DefenseMeeting": FRONT_HIDDEN,
    "OriginalityCommitment": FRONT_HIDDEN,
    "ResearchEthics": FRONT_HIDDEN,
    "EvaluationForm": FRONT_HIDDEN,
    "Acknowledgment": FRONT_HIDDEN,
    "Dedication": FRONT_HIDDEN,
    "TableOfContents": FRONT_NUMBERED,
    "TableOfTables": FRONT_NUMBERED,
    "TableOfFigures": FRONT_NUMBERED,
    "TableOfMaps": FRONT_NUMBERED,
    "Abbreviations": FRONT_NUMBERED,
    "PersianAbstract": {"style": NUMBER_ARABIC, "restart": True, "footer_page": True},
    "Sources": BODY,
    "Appendices": BODY,
    "EnglishAbstract": {"style": NUMBER_ARABIC},
    "EnglishIdentity": {"style": NUMBER_ARABIC},
}
for _n in range(1, 11):
    PAGE_LAYOUTS["Chapter%d" % _n] = BODY


def layout_for(page_id):
    return PAGE_LAYOUTS.get(page_id, PLAIN)


def setup_page(document):
    """حاشیه‌های قالب آزاد را روی Section اول می‌گذارد (Sectionهای بعدی ارث می‌برند)."""
    page = document.Sections(1).PageSetup
    page.TopMargin = 3 * CM
    page.RightMargin = 3 * CM
    page.BottomMargin = 3 * CM
    page.LeftMargin = 2 * CM
    page.HeaderDistance = 1.25 * CM
    page.FooterDistance = 1.25 * CM


def add_section(document):
    """یک Section Break (صفحهٔ بعد) در انتهای سند می‌گذارد و Section تازه را برمی‌گرداند."""
    if retry(lambda: document.Paragraphs.Last.Range.Text) not in ("\r", ""):
        retry(lambda: document.Content.InsertParagraphAfter())
    end = retry(lambda: document.Content.End) - 1
    retry(lambda: document.Range(end, end).InsertBreak(2))   # wdSectionBreakNextPage
    return retry(lambda: document.Sections(document.Sections.Count))


def _fill(part, instr, border, alignment):
    """یک هدر/فوتر را پاک می‌کند و (اگر instr داشت) فیلد را در آن می‌گذارد."""
    part.LinkToPrevious = False
    rng = part.Range
    rng.Text = ""
    if not instr:
        return
    rng = part.Range
    rng.Fields.Add(rng, -1, instr, False)
    rng = part.Range
    rng.Font.Name = FONT_NAME
    rng.Font.NameBi = FONT_NAME
    rng.Font.SizeBi = 12
    rng.ParagraphFormat.Alignment = alignment
    if border:
        line = rng.ParagraphFormat.Borders(-3)   # wdBorderBottom
        line.LineStyle = 9                        # wdLineStyleThinThickSmallGap
        line.LineWidth = 12                       # wdLineWidth150pt


def apply_layout(section, layout):
    """هدر، فوتر و شماره صفحه‌ی یک Section را طبق layout می‌سازد.

    خطاها چاپ و به‌صورت لیست (مرحله، پیام) برگردانده می‌شوند؛ ادامه می‌دهد.
    """
    problems = []

    def step(name, func):
        try:
            retry(func)
        except Exception as exc:  # COM خطاهای گوناگون می‌دهد
            print("LAYOUT FAIL {}: {}".format(name, exc))
            problems.append((name, str(exc)))

    def different_first():
        section.PageSetup.DifferentFirstPageHeaderFooter = bool(layout.get("first_blank"))
    step("titlePg", different_first)

    for index in (HF_PRIMARY, HF_FIRST, HF_EVEN):
        footer_instr = None
        header_instr = None
        if index == HF_PRIMARY:
            if layout.get("footer_page"):
                footer_instr = r"PAGE \* MERGEFORMAT"
            if layout.get("header_chapter"):
                header_instr = r"STYLEREF 1 \* MERGEFORMAT"
        step("header%d" % index, lambda i=index, t=header_instr: _fill(
            section.Headers(i), t, border=bool(t), alignment=2))
        step("footer%d" % index, lambda i=index, t=footer_instr: _fill(
            section.Footers(i), t, border=False, alignment=1))

    if "style" in layout:
        def numbers():
            numbering = section.Footers(HF_PRIMARY).PageNumbers
            numbering.NumberStyle = layout["style"]
            numbering.RestartNumberingAtSection = bool(layout.get("restart"))
            if layout.get("restart"):
                numbering.StartingNumber = 1
        step("pageNumbers", numbers)

    return problems
