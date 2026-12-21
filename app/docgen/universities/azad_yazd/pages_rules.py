"""قواعد صفحه‌های اجباری و اختیاری قالب آزاد یزد.

منبع: Templates.xml و requiredSubTemplates در یزدنگار (پارسانگار).
    - پایان‌نامه و رساله: ۱۲ صفحهٔ اجباری (شامل چکیده و شناسنامهٔ انگلیسی).
    - پروژه و تحقیق درسی: فهرست اجباری دیگر (بدون چکیدهٔ انگلیسی).
    - هر صفحهٔ غیراجباری اختیاری است و فقط وقتی ساخته می‌شود که کاربر انتخاب کند.
"""

# صفحه‌های اجباری برای پایان‌نامه و رساله
REQUIRED_THESIS = frozenset({
    "InTheNameOfAllah",
    "PersianIdentity",
    "TableOfContents",
    "PersianAbstract",
    "Chapter1",
    "Chapter2",
    "Chapter3",
    "Chapter4",
    "Chapter5",
    "Sources",
    "EnglishAbstract",
    "EnglishIdentity",
})

# صفحه‌های اجباری برای پروژه و تحقیق درسی (بدون چکیدهٔ انگلیسی و شناسنامهٔ انگلیسی)
REQUIRED_DEFAULT = frozenset({
    "InTheNameOfAllah",
    "PersianIdentity",
    "TableOfContents",
    "PersianAbstract",
    "Chapter1",
    "Chapter2",
    "Chapter3",
    "Chapter4",
    "Chapter5",
    "Sources",
})

# صفحه‌های اختیاری پایان‌نامه/رساله (نمایش در فرم)
OPTIONAL_THESIS = (
    "DefenseMeeting",
    "OriginalityCommitment",
    "ResearchEthics",
    "Acknowledgment",
    "Dedication",
    "TableOfTables",
    "TableOfFigures",
    "TableOfMaps",
    "Abbreviations",
    "Chapter6",
    "Chapter7",
    "Chapter8",
    "Chapter9",
    "Chapter10",
    "Appendices",
)

# نوع سند (نام فارسی در فرم) -> فهرست اجباری
REQUIRED_BY_DOCUMENT_TYPE = {
    "پایان نامه": REQUIRED_THESIS,
    "رساله": REQUIRED_THESIS,
    "پروژه": REQUIRED_DEFAULT,
    "تحقیق درسی، موضوع ویژه و گزارش کارورزی": REQUIRED_DEFAULT,
}

# صفحه‌های اختیاری که فلگ مستقیم در فرم دارند
FLAG_FOR_PAGE = {
    "Dedication": "include_dedication",
    "Acknowledgment": "include_acknowledgment",
}


def required_pages(document_type_fa):
    """فهرست اجباری برای نوع سند داده‌شده (اگر ناشناخته باشد، فهرست پایان‌نامه)."""
    return REQUIRED_BY_DOCUMENT_TYPE.get(document_type_fa, REQUIRED_THESIS)


def is_page_wanted(page_id, data):
    """آیا این صفحه باید ساخته شود؟

    اجباری: همیشه.
    اختیاری: فقط اگر در selected_optional_pages باشد یا فلگ مربوطه روشن باشد.
    """
    document_type = str(data.get("document_type", "") or "").strip()
    if page_id in required_pages(document_type):
        return True

    selected = set(data.get("selected_optional_pages", []) or [])
    if page_id in selected:
        return True

    flag = FLAG_FOR_PAGE.get(page_id)
    return bool(flag and data.get(flag, False))