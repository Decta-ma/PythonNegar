"""دانشگاه آزاد اسلامی واحد یزد (ازادنگار).

این پوشه فقط داده‌ها و قواعد این دانشگاه را دارد:
    pages/      صفحه‌های JSON استخراج‌شده از قالب رسمی
    media/      لوگو و تصاویر قالب
    fields.py   نگاشت تگ‌های قالب به داده‌های فرم
"""

import os

from ...base import UniversityConfig
from .fields import LABEL_TAGS, build_azad_yazd_values

UNIVERSITY = UniversityConfig(
    key="azad_yazd",
    name_fa="دانشگاه آزاد اسلامی واحد یزد",
    name_en="Islamic Azad University, Yazd Branch",
    base_dir=os.path.dirname(os.path.abspath(__file__)),
    build_values=build_azad_yazd_values,
    label_tags=LABEL_TAGS,
    university_id=1,
    template_version="1",
)
