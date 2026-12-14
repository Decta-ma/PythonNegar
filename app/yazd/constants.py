from enum import Enum

TAB = "yazdnegar"

class DocumentType(Enum):
    PROJECT = 0
    THESIS = 1
    DISSERTATION = 2
    SCHOOL_RESEARCH = 3

class University(Enum):
    YAZD = 0

class TemplateType(Enum):
    UNIVERSITY = 1

DOCUMENT_TYPE_FA = {
    DocumentType.PROJECT : "پروژه",
    DocumentType.THESIS : "پایان نامه",
    DocumentType.DISSERTATION : "رساله",
    DocumentType.SCHOOL_RESEARCH: "تحقیق درسی"
}

DOCUMENT_TYPE_MENU_FA = {
    DocumentType.SCHOOL_RESEARCH: "تحقیق درسی، موضوع ویژه و گزارش کارورزی",
    DocumentType.PROJECT : "پروژه",
    DocumentType.THESIS : "پایان نامه",
    DocumentType.DISSERTATION : "رساله"
}

DOCUMENT_TYPE_EN = {
    DocumentType.PROJECT: "Project",
    DocumentType.THESIS: "Thesis",
    DocumentType.DISSERTATION: "Dissertation",
    DocumentType.SCHOOL_RESEARCH: "School Research"
}

UNIVERSITY_FA = {
    University.YAZD: "دانشگاه یزد",
}

NOTHING_FA = "ندارد"
NOTHING_EN = "nothing"
OTHER_FA = "موارد دیگر"
OTHER_EN = "other"
