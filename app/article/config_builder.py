"""ساخت متغیرهای سند و کانفیگ JSON برای سرور (مطابق نسخهٔ C#)."""

import uuid

from .word_fill import affiliation_text

GUID = "e3ec9f6c-c8f5-4172-ae4b-125fac41e118"  # ثابت StringConstant.GUID در C#
ADDIN_VERSION = "1"
VARIABLE_TYPE_DOCUMENT = "-1"  # در C#: DocumentTypes.Nothing


def first_affiliation(info):
    """وابستگی نویسندهٔ اول؛ اگر نویسنده‌ای نبود None."""
    return info.authors[0].affiliation if info.authors else None


def build_variables(info):
    """متغیرهای _variable_* ؛ هم داخل سند نوشته می‌شوند هم در کانفیگ می‌روند."""
    first = info.authors[0] if info.authors else None
    aff = first.affiliation if first else None

    return {
        "_variable_field_Author_En": first.name_en if first else "",
        "_variable_field_Author_Fa": first.name_fa if first else "",
        "_variable_field_Group_Fa": aff.group_fa if aff else "",
        "_variable_field_AcademicDegree_Fa": aff.degree_fa if aff else "",
        "_variable_field_Title_En": info.title_en,
        "_variable_field_Title_Fa": info.title_fa,
        "_variable_field_University_En": affiliation_text(aff, True) if aff else "",
        "_variable_field_University_Fa": affiliation_text(aff, False) if aff else "",
        "_variable_id_GUID": GUID,
        "_variable_version_AddIn": ADDIN_VERSION,
        "_variable_type_Document": VARIABLE_TYPE_DOCUMENT,
        "_variable_id_Hardware": str(uuid.getnode()),
    }


def build_config(info, document_name):
    """کانفیگ JSON ذخیره در سرور: متغیرهای سند + اطلاعات مقاله."""
    config = build_variables(info)
    aff = first_affiliation(info)

    config["authors"] = [
        {
            "name": a.name_fa,
            "nameEn": a.name_en,
            "affiliation": affiliation_text(a.affiliation, False),
            "affiliationEn": affiliation_text(a.affiliation, True),
        }
        for a in info.authors
    ]
    config["titleFa"] = info.title_fa
    config["titleEn"] = info.title_en
    config["documentName"] = document_name
    config["universityType"] = (
        aff.university_type.value if aff and aff.university_type else ""
    )
    config["academicDegree"] = aff.degree_fa if aff else ""
    config["group"] = aff.group_fa if aff else ""
    config["faculty"] = aff.faculty_fa if aff else ""
    config["university"] = aff.university_fa if aff else ""
    config["city"] = aff.city_fa if aff else ""
    return config