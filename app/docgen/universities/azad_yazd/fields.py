"""نگاشت تگ‌های Content Control قالب دانشگاه آزاد اسلامی واحد یزد به داده‌های فرم.

دو دسته تگ داریم:
    LABEL_TAGS  برچسب‌های ثابت قالب (مثل «عنوان:»)؛ هرگز با داده پر نمی‌شوند.
    بقیهٔ تگ‌ها فیلد داده‌اند؛ build_azad_yazd_values مقدار هرکدام را برمی‌گرداند.
"""

from ....yazd.constants import DOCUMENT_TYPE_EN, DOCUMENT_TYPE_FA
from ....yazd.departments import ASSOCIATE, BACHELOR, DOCTORAL, MASTER, PART_TIME_BACHELOR

# ------------------------------------------------------------------
# برچسب‌های ثابت (با داده پر نمی‌شوند)
# ------------------------------------------------------------------

LABEL_TAGS = frozenset({
    "_field_Title_Title_Fa",
    "_field_Author_Title_Fa",
    "_field_Supervisor_Title_Fa",
    "_field_Advisor_Title_Fa",
    "_field_AreaOfStudy_Title_Fa",
    "_field_Title_Title_En",
    "_field_Author_Title_En",
    "_field_Supervisor_Title_En",
    "_field_Advisor_Title_En",
})

# ------------------------------------------------------------------
# ترجمه‌ها
# ------------------------------------------------------------------

UNIVERSITY_EN = {
    "دانشگاه یزد": "Yazd University",
    "دانشگاه آزاد اسلامی": "Islamic Azad University",
    "دانشگاه جامع علمی کاربردی": "Science and Technology University",
}

# نوع سند فارسی (مثل «پایان نامه») به انگلیسی
DOCUMENT_TYPE_EN_BY_FA = {
    DOCUMENT_TYPE_FA[key]: DOCUMENT_TYPE_EN[key]
    for key in DOCUMENT_TYPE_FA
    if key in DOCUMENT_TYPE_EN
}

DEGREE_EN = {
    fa: en
    for fa, en in (ASSOCIATE, BACHELOR, PART_TIME_BACHELOR, MASTER, DOCTORAL)
}



# ------------------------------------------------------------------
# متن راهنما برای فیلدهایی که در فرم داده ندارند
# ------------------------------------------------------------------

PROMPTS = {
    "_field_Branch_Fa": "نام واحد",
    "_field_Branch_En": "Branch",
    "_field_Title_Fa": "عنوان پایان‌نامه",
    "_field_Title_En": "Thesis title",
    "_field_Author_Fa": "نام نگارنده",
    "_field_Author_En": "Author name",
    "_field_Supervisor_Fa": "نام استاد راهنما",
    "_field_Supervisor_En": "Supervisor name",
    "_field_Advisor_Fa": "نام استاد مشاور (اختیاری)",
    "_field_Advisor_En": "Advisor name (optional)",
    "_field_DefenseDate_Fa": "تاریخ دفاع",
    "_field_DefenseDate_En": "Defense date",
    "_field_Dedication_Fa": "متن تقدیم خود را اینجا وارد کنید",
    "_field_Acknowledgment_Fa": "متن سپاس و قدردانی خود را اینجا وارد کنید",
    "_field_Abstract_Fa": "متن چکیده را اینجا وارد کنید",
    "_field_Keywords_Fa": "کلیدواژه‌ها را اینجا وارد کنید",
    "_field_Abstract_En": "Abstract text goes here",
    "_field_Keywords_En": "Keywords go here",
}

for _number in range(1, 11):
    PROMPTS["_field_Chapter{}_Title".format(_number)] = "عنوان فصل {}".format(_number)
    PROMPTS["_field_Hidden_Chapter{}_Title".format(_number)] = "عنوان فصل {}".format(_number)


def _text(data, key):
    return str(data.get(key, "") or "").strip()


def _university_en(persian_name):
    for prefix, english in UNIVERSITY_EN.items():
        if persian_name.startswith(prefix):
            return english
    return ""


def build_azad_yazd_values(data):
    """برای هر تگ فیلد داده، متن نهایی را برمی‌گرداند.

    تگ‌هایی که داده ندارند در خروجی نمی‌آیند؛ رندر آن‌ها را خالی می‌گذارد.
    """
    university = _text(data, "university")
    education = _text(data, "education_level")
    document_type = _text(data, "document_type")

    values = {
        # شناسنامهٔ فارسی و دفاع و تعهد
        "_field_University_Fa": university,
        "_field_Branch_Fa": _text(data, "branch"),
        "_field_Type_Fa": document_type,
        "_field_AcademicDegree_Fa": education,
        "_field_FieldOfStudy_Fa": _text(data, "major"),
        "_field_AreaOfStudy_Fa": _text(data, "specialization"),
        "_field_Title_Fa": _text(data, "title"),
        "_field_Author_Fa": _text(data, "author_name"),
        "_field_Supervisor_Fa": _text(data, "instructor"),
        "_field_Advisor_Fa": _text(data, "consultant"),
        "_field_DefenseDate_Fa": _text(data, "presentation_date"),

        # صفحهٔ انگلیسی
        "_field_University_En": _university_en(university),
        "_field_Branch_En": _text(data, "branch_english"),
        "_field_Type_En": DOCUMENT_TYPE_EN_BY_FA.get(document_type, ""),
        "_field_AcademicDegree_En": DEGREE_EN.get(education, ""),
        "_field_FieldOfStudy_En": _text(data, "major_english"),
        "_field_Title_En": _text(data, "title_english"),
        "_field_Author_En": _text(data, "author_name_english"),
        "_field_Supervisor_En": _text(data, "instructor_english"),
        "_field_Advisor_En": _text(data, "consultant_english"),
        "_field_DefenseDate_En": _text(data, "presentation_date_english"),

        # بسم‌الله
        "_field_InTheNameOfAllah": _text(data, "bismillah_char"),
    }

    # فیلدهایی که داده ندارند، با متن راهنما پر می‌شوند تا کنترل در سند بماند
    # و کاربر بتواند در Word آن را پر کند.
    for tag, prompt in PROMPTS.items():
        if not values.get(tag):
            values[tag] = prompt

    return {tag: text for tag, text in values.items() if text}
