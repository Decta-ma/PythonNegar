"""ثابت‌های بخش «مدیریت متن»."""

WD_PERSIAN = 1065  # شناسهٔ زبان فارسی در Word

# شناسهٔ استایل‌های داخلی Word؛ مستقل از زبان Word (برای «Heading 1» اسم فارسی/انگلیسی مهم نیست)
WD_STYLE_NORMAL = -1
WD_STYLE_HEADING = {1: -2, 2: -3, 3: -4, 4: -5, 5: -6}
WD_STYLE_CAPTION = -35

WD_LINE_SPACE_MULTIPLE = 5
WD_COLOR_AUTOMATIC = -16777216
LINE_POINTS = 12  # یک «سطر» Word = ۱۲ پوینت

# استایل‌های خود قالب
STYLE_ABSTRACT = "AbstractBodyNegar"
STYLE_BODY = "BodyTextNegar"
STYLE_BODY_LEGACY = "BodyNegar"  # نام قدیمی‌تر
STYLE_TITLE = {1: "TitleNegar1", 2: "TitleNegar2", 3: "TitleNegar3"}

ABSTRACT_FONT_BI = "B Zar"
ABSTRACT_FONT_SIZE_BI = 11

# منوی «قالب‌بندی متن»
MENU_ABSTRACT = "چکیده"
MENU_ARTICLE = "متن مقاله"
TEXT_MENU = [(MENU_ABSTRACT, None), (MENU_ARTICLE, None)]

# منوی «عنوان‌بندی»
HEADING_LABELS = {1: "عنوان سطح یک", 2: "عنوان بخش‌ها", 3: "عنوان سطح سه"}
HEADING_MENU = [(label, None) for label in HEADING_LABELS.values()]

# پنجرهٔ تنظیمات استایل: (نام نمایشی، شناسهٔ استایل)
SETTINGS_STYLES = [
    ("عنوان سطح 1", WD_STYLE_HEADING[1]),
    ("عنوان سطح 2", WD_STYLE_HEADING[2]),
    ("عنوان سطح 3", WD_STYLE_HEADING[3]),
    ("عنوان سطح 4", WD_STYLE_HEADING[4]),
    ("عنوان سطح 5", WD_STYLE_HEADING[5]),
    ("متن سند", WD_STYLE_NORMAL),
    ("عنوان شکل", WD_STYLE_CAPTION),
    ("عنوان جدول", "Table Heading"),
]

COLOR_KEEP = "بدون تغییر"
COLORS = {
    "سیاه": (0, 0, 0),
    "قرمز": (255, 0, 0),
    "سبز": (0, 128, 0),
    "آبی": (0, 0, 255),
    "نارنجی": (255, 140, 0),
}