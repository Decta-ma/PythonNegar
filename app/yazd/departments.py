"""فهرست دانشکده‌ها، گروه‌ها و مقطع‌های دانشگاه یزد برای فرم ساخت سند."""

from .constants import NOTHING_EN, NOTHING_FA, OTHER_EN, OTHER_FA, DocumentType
from .departments_data import DEPARTMENTS

from .departments_azad_data import AZAD_DEPARTMENTS

# کلید دانشگاه -> فهرست دانشکده‌ها. فقط «yazd» پیش‌فرض است.
DEPARTMENTS_BY_UNIVERSITY = {
    "yazd": DEPARTMENTS,
    "azad_yazd": AZAD_DEPARTMENTS,
    "azad_central": AZAD_DEPARTMENTS,
}


def departments_of(university="yazd"):
    """فهرست دانشکده‌های یک دانشگاه (کلید: yazd / azad_yazd / azad_central)."""
    return DEPARTMENTS_BY_UNIVERSITY.get(university, DEPARTMENTS)

# مقطع‌ها: (فارسی، انگلیسی)
ASSOCIATE = ("کاردانی", "A.Sc")
BACHELOR = ("کارشناسی", "B.Sc")
PART_TIME_BACHELOR = ("کارشناسی ناپیوسته", "B.A")
MASTER = ("کارشناسی ارشد", "M.Sc")
DOCTORAL = ("دکتری", "Ph.D")

DEGREES_BY_TYPE = {
    DocumentType.PROJECT: (ASSOCIATE, BACHELOR),
    DocumentType.THESIS: (MASTER,),
    DocumentType.DISSERTATION: (DOCTORAL,),
}
# تحقیق درسی: همان فهرست نسخهٔ C# (کارشناسی پیوسته در آن نیست)
DEGREES_DEFAULT = (ASSOCIATE, PART_TIME_BACHELOR, MASTER, DOCTORAL)


def get_degrees(document_type):
    """مقطع‌های مجاز برای این نوع سند، به‌صورت tuple از (فارسی، انگلیسی)."""
    return DEGREES_BY_TYPE.get(document_type, DEGREES_DEFAULT)


def department_names(english=False, add_other=False, university="yazd"):
    """نام دانشکده‌ها به فارسی یا انگلیسی؛ در صورت درخواست «موارد دیگر» آخرش می‌آید."""
    names = [d.en if english else d.fa for d in DEPARTMENTS]
    if add_other:
        names.append(OTHER_EN if english else OTHER_FA)
    return names


def find_department(department_fa, university="yazd"):
    """دانشکده را با نام فارسی پیدا می‌کند؛ اگر نبود None."""
    for department in departments_of(university):
        if department.fa == department_fa:
            return department
    return None


def group_names(department_fa, english=False, university="yazd"):
    """گروه‌های یک دانشکده (با نام فارسی دانشکده). همیشه «موارد دیگر» آخرش هست."""
    department = find_department(department_fa, university)
    names = []
    if department is not None:
        names = [g.en if english else g.fa for g in department.groups]
    if not names:
        names.append(NOTHING_EN if english else NOTHING_FA)
    names.append(OTHER_EN if english else OTHER_FA)
    return names