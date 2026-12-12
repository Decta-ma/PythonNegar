from .constants import DocumentType as T
from .constants import University
from .models import SubTemplate, UniversityTemplate

SUBTEMPLATES = (
    SubTemplate("PersianIdentity", 1, "شناسنامه فارسی"),
    SubTemplate("PersianIdentity", 1, "شناسنامه فارسی", document_type=T.SCHOOL_RESAERCH),
    SubTemplate("InTheNameOfAllah", 2, "بسم الله"),
    SubTemplate("DefenseMeeting", 3, "صورت جلسه دفاع یا تاییدیه هیئت داوران"),
    SubTemplate("LegalRights", 4, "تعهد رعایت حقوق معنوی دانشگاه"),
    SubTemplate("ResearchEthics", 5, "منشور اخلاقی پژوهش"),
    SubTemplate("Dedication", 6, "تقدیم"),
    SubTemplate("Acknowledgment", 7, "سپاسگزاری"),
    SubTemplate("PersianAbstract", 8, "چکیده فارسی"),
    SubTemplate("Preface", 9, "پیشگفتار"),
    SubTemplate("TableOfContents", 10, "فهرست مطالب"),
    SubTemplate("TableOfFigures", 11, "فهرست شکل ها و نمودار ها"),
    SubTemplate("TableOfTables", 12, "فهرست جدول ها"),
    SubTemplate("Abbreviations", 13, "اختصارات"),
    *(SubTemplate(f"Chapter{n}", 13 + n, f"فصل {n}") for n in range(1, 11)),
    SubTemplate("Appendices", 24, "ضمائم"),
    SubTemplate("Endnotes", 25, "یادداشت های پایانی"),
    SubTemplate("Glossary", 26, "واژه نامه", disabled=True),
    SubTemplate("Sources", 27, "منابع"),
    SubTemplate("EnglishAbstract", 28, "چکیده انگلیسی"),
    SubTemplate("EnglishIdentity", 29, "شناسنامه انگلیسی"),
)

TITLES = {
    "_field_Advisor_Title_Fa": "استاد(ان) مشاور:",
    "_field_Advisor_Title_En": "Advisor:",
}

