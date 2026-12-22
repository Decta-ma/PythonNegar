"""منطق ذخیرهٔ ویرایش اطلاعات سند (بدون وابستگی به رابط گرافیکی).

جریان کار:
    1) load_form_values: مقادیر سند را به کلیدهای فرم تبدیل می‌کند (بدون متن راهنما).
    2) compute_changes: مقدار جدید هر تگ ویرایش‌پذیر را با مقدار فعلی سند مقایسه می‌کند.
    3) فقط تگ‌های تغییرکرده نوشته می‌شوند (بقیهٔ سند دست‌نخورده می‌ماند).
"""

from app.create_doc.remaining_page_builders import RemainingPageBuilders as Pages
from app.yazd.constants import OTHER_FA

from app.docgen.universities.azad_yazd.fields import PROMPTS

# تگ‌هایی که در مودال ویرایش قابل تغییرند (آزاد یزد)
AZAD_EDITABLE_TAGS = frozenset({
    "_field_University_Fa",
    "_field_Branch_Fa",
    "_field_Type_Fa",
    "_field_AcademicDegree_Fa",
    "_field_FieldOfStudy_Fa",
    "_field_AreaOfStudy_Fa",
    "_field_Title_Fa",
    "_field_Author_Fa",
    "_field_Supervisor_Fa",
    "_field_DefenseDate_Fa",
    "_field_University_En",
    "_field_Branch_En",
    "_field_Type_En",
    "_field_AcademicDegree_En",
    "_field_FieldOfStudy_En",
    "_field_Title_En",
    "_field_Author_En",
    "_field_Supervisor_En",
    "_field_DefenseDate_En",
})


# ---------------------------------------------------------------
# یزدنگار: فیلدهای ویرایش‌پذیر و نگاشت فرم به تگ
# ---------------------------------------------------------------

YAZD_TAG_TO_FORM = {

    "_field_Department_En": "faculty_en",
    "_field_Group_En": "department_en",
    "_field_AcademicDegree_En": "degree_en",
    "_field_Department_Fa": "faculty",
    "_field_Group_Fa": "department",
    "_field_University_Fa": "university",
    "_field_Type_Fa": "document_type",
    "_field_AcademicDegree_Fa": "education_level",
    "_field_FieldOfStudy_Fa": "major",
    "_field_AreaOfStudy_Fa": "specialization",
    "_field_Title_Fa": "title",
    "_field_Author_Fa": "author_name",
    "_field_Supervisor_Fa": "instructor",
    "_field_DefenseDate_Fa": "presentation_date",
    "_field_FieldOfStudy_En": "major_english",
    "_field_Title_En": "title_english",
    "_field_Author_En": "author_name_english",
    "_field_Supervisor_En": "instructor_english",
    "_field_DefenseDate_En": "presentation_date_english",
}

YAZD_EDITABLE_TAGS = frozenset(YAZD_TAG_TO_FORM)



def build_yazd_values(form_data):
    """مقادیر فرم را به تگ‌های یزدنگار تبدیل می‌کند (فقط مقادیر غیرخالی)."""
    data = dict(form_data)
    for key, source, translate in (
        ("faculty_en", "faculty", Pages._english_faculty),
        ("department_en", "department", Pages._english_group),
        ("degree_en", "education_level", Pages._english_degree),
    ):
        value = translate(form_data) if form_data.get(source) else ""
        data[key] = "" if value == OTHER_FA else value

    data["major_english"] = " / ".join(
        part for part in (
            form_data.get("major_english"), form_data.get("specialization_english")
        ) if part
    )
    for name in ("faculty", "department"):
        if data.get(name) == OTHER_FA:
            data[name] = data.get(name + "_custom", "")

    return {tag: data[key] for tag, key in YAZD_TAG_TO_FORM.items() if data.get(key)}


def _is_prompt(tag, text):
    """آیا متن، همان متن راهنمای قالب است (یعنی داده‌ای ندارد)؟"""
    return text == PROMPTS.get(tag)


def load_form_values(loaded_fields):
    """مقادیر خوانده‌شده از سند را برای پر کردن فرم برمی‌گرداند.

    loaded_fields: خروجی DocumentInfoReader.read_all() یعنی {tag: text}
    خروجی: {tag: text} فقط برای تگ‌های واقعی (بدون متن راهنما و بدون مقدار خالی)
    """
    result = {}
    for tag, text in loaded_fields.items():
        text = (text or "").strip()
        if not text or _is_prompt(tag, text):
            continue
        result[tag] = text
    return result


def compute_changes(form_data, loaded_fields, build_values, editable_tags=AZAD_EDITABLE_TAGS):
    """تگ‌هایی را که واقعاً تغییر کرده‌اند برمی‌گرداند.

    form_data: داده‌های فرم (همان کلیدهای wizard)
    loaded_fields: مقادیر فعلی سند {tag: text}
    build_values: تابع نگاشت دانشگاه (مثلاً build_azad_yazd_values)
    """
    new_values = build_values(form_data)
    changes = {}
    for tag in editable_tags:
        if tag not in new_values:
            continue
        value = new_values[tag]
        # اگر داده‌ای برای این فیلد نداریم، متن راهنما را نمی‌نویسیم
        # تا مقدار واقعی سند پاک نشود.
        if _is_prompt(tag, value):
            continue
        current = (loaded_fields.get(tag) or "").strip()
        if value != current:
            changes[tag] = value
    return changes
