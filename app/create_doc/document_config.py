
"""University of Yazd document page configurations.

Page definitions and document rules are based on the original
YazdNegar Templates.xml configuration.
"""

from dataclasses import dataclass
from typing import Optional, Tuple

from ..yazd.constants import DocumentType


@dataclass(frozen=True)
class PageDefinition:
    """Metadata for one document page."""

    page_id: str
    order: int
    title: str
    file_name: str
    document_type: Optional[DocumentType] = None
    disabled: bool = False


@dataclass(frozen=True)
class DocumentConfiguration:
    """Page rules for a document type."""

    document_type: DocumentType
    required_pages: Tuple[str, ...]
    excluded_pages: Tuple[str, ...] = ()


# ------------------------------------------------------------------
# University of Yazd page catalog
# ------------------------------------------------------------------

PAGE_CATALOG = (
    PageDefinition(
        "PersianIdentity", 1,
        "شناسنامه فارسی",
        "1_PersianIdentity.docx",
    ),
    PageDefinition(
        "PersianIdentity_SchoolResearch", 1,
        "شناسنامه فارسی تحقیق درسی",
        "1_PersianIdentity_SchoolResearch.docx",
        DocumentType.SCHOOL_RESEARCH,
    ),
    PageDefinition(
        "InTheNameOfAllah", 2,
        "بسم‌الله",
        "2_InTheNameOfAllah.docx",
    ),
    PageDefinition(
        "DefenseMeeting", 3,
        "صورت‌جلسه دفاع",
        "3_DefenseMeeting.docx",
    ),
    PageDefinition(
        "LegalRights", 4,
        "تعهد رعایت حقوق معنوی دانشگاه",
        "4_LegalRights.docx",
    ),
    PageDefinition(
        "ResearchEthics", 5,
        "منشور اخلاقی پژوهش",
        "5_ResearchEthics.docx",
    ),
    PageDefinition(
        "Dedication", 6,
        "تقدیم",
        "6_Dedication.docx",
    ),
    PageDefinition(
        "Acknowledgment", 7,
        "سپاسگزاری",
        "7_Acknowledgment.docx",
    ),
    PageDefinition(
        "PersianAbstract", 8,
        "چکیده فارسی",
        "8_PersianAbstract.docx",
    ),
    PageDefinition(
        "Preface", 9,
        "پیشگفتار",
        "9_Preface.docx",
    ),
    PageDefinition(
        "TableOfContents", 10,
        "فهرست مطالب",
        "10_TableOfContents.docx",
    ),
    PageDefinition(
        "TableOfFigures", 11,
        "فهرست شکل‌ها و نمودارها",
        "11_TableOfFigures.docx",
    ),
    PageDefinition(
        "TableOfTables", 12,
        "فهرست جدول‌ها",
        "12_TableOfTables.docx",
    ),
    PageDefinition(
        "Abbreviations", 13,
        "اختصارات",
        "13_Abbreviations.docx",
    ),

    PageDefinition(
        "Chapter1", 14, "فصل اول", "14_Chapter1.docx",
    ),
    PageDefinition(
        "Chapter2", 15, "فصل دوم", "14_Chapter2.docx",
    ),
    PageDefinition(
        "Chapter3", 16, "فصل سوم", "14_Chapter3.docx",
    ),
    PageDefinition(
        "Chapter4", 17, "فصل چهارم", "14_Chapter4.docx",
    ),
    PageDefinition(
        "Chapter5", 18, "فصل پنجم", "14_Chapter5.docx",
    ),
    PageDefinition(
        "Chapter6", 19, "فصل ششم", "14_Chapter6.docx",
    ),
    PageDefinition(
        "Chapter7", 20, "فصل هفتم", "14_Chapter7.docx",
    ),
    PageDefinition(
        "Chapter8", 21, "فصل هشتم", "14_Chapter8.docx",
    ),
    PageDefinition(
        "Chapter9", 22, "فصل نهم", "14_Chapter9.docx",
    ),
    PageDefinition(
        "Chapter10", 23, "فصل دهم", "14_Chapter10.docx",
    ),

    PageDefinition(
        "Appendices", 24, "ضمائم", "15_Appendices.docx",
    ),
    PageDefinition(
        "Endnotes", 25, "یادداشت‌های پایانی", "16_Endnotes.docx",
    ),
    PageDefinition(
        "Glossary", 26, "واژه‌نامه", "17_Glossary.docx",
        disabled=True,
    ),
    PageDefinition(
        "Sources", 27, "منابع و مآخذ", "18_Sources.docx",
    ),
    PageDefinition(
        "EnglishAbstract", 28, "چکیده انگلیسی", "19_EnglishAbstract.docx",
    ),
    PageDefinition(
        "EnglishIdentity", 29, "شناسنامه انگلیسی", "20_EnglishIdentity.docx",
    ),
)


# ------------------------------------------------------------------
# Required pages from Templates.xml
# ------------------------------------------------------------------

DEFAULT_REQUIRED_PAGES = (
    "PersianIdentity",
    "InTheNameOfAllah",
    "PersianAbstract",
    "TableOfContents",
    "Chapter1",
    "Chapter2",
    "Chapter3",
    "Chapter4",
    "Chapter5",
    "Sources",
)

THESIS_REQUIRED_PAGES = (
    "PersianIdentity",
    "InTheNameOfAllah",
    "DefenseMeeting",
    "LegalRights",
    "ResearchEthics",
    "PersianAbstract",
    "TableOfContents",
    "Chapter1",
    "Chapter2",
    "Chapter3",
    "Chapter4",
    "Chapter5",
    "Sources",
    "EnglishAbstract",
    "EnglishIdentity",
)

SCHOOL_RESEARCH_REQUIRED_PAGES = (
    "PersianIdentity_SchoolResearch",
    "InTheNameOfAllah",
    "PersianAbstract",
    "TableOfContents",
    "Chapter1",
    "Chapter2",
    "Chapter3",
    "Chapter4",
    "Chapter5",
    "Sources",
)


DOCUMENT_CONFIGS = {
    DocumentType.PROJECT: DocumentConfiguration(
        document_type=DocumentType.PROJECT,
        required_pages=DEFAULT_REQUIRED_PAGES,
        excluded_pages=(
            "DefenseMeeting",
            "LegalRights",
            "ResearchEthics",
        ),
    ),

    DocumentType.THESIS: DocumentConfiguration(
        document_type=DocumentType.THESIS,
        required_pages=THESIS_REQUIRED_PAGES,
    ),

    DocumentType.DISSERTATION: DocumentConfiguration(
        document_type=DocumentType.DISSERTATION,
        required_pages=THESIS_REQUIRED_PAGES,
    ),

    DocumentType.SCHOOL_RESEARCH: DocumentConfiguration(
        document_type=DocumentType.SCHOOL_RESEARCH,
        required_pages=SCHOOL_RESEARCH_REQUIRED_PAGES,
        excluded_pages=(
            "DefenseMeeting",
            "LegalRights",
            "ResearchEthics",
            "EnglishAbstract",
            "EnglishIdentity",
        ),
    ),
}
