"""ساختار مشترک تنظیمات هر دانشگاه (یزد، آزاد، شیوانگار، ...).

هر دانشگاه یک UniversityConfig دارد. موتور ساخت سند (رندر) فقط با این
ساختار کار می‌کند و از جزئیات هر دانشگاه بی‌خبر است.
"""

import json
import os
from dataclasses import dataclass, field
from typing import Callable, Dict, List


@dataclass(frozen=True)
class UniversityConfig:
    key: str                       # شناسه یکتا، مثلاً "azad_yazd"
    name_fa: str                   # نام نمایشی فارسی
    name_en: str                   # نام انگلیسی
    base_dir: str                  # پوشهٔ همین دانشگاه (__file__ دانشگاه)
    build_values: Callable[[dict], Dict[str, str]]   # داده فرم -> {تگ: متن}
    label_tags: frozenset = field(default_factory=frozenset)
    university_id: int = 0         # شناسه‌ی دانشگاه در Universities.xml یزدنگار (یزد=0، آزاد یزد=1)
    template_version: str = "1"    # نسخه‌ی قالب، برای تشخیص سندهای قدیمی

    @property
    def pages_dir(self):
        return os.path.join(self.base_dir, "pages")

    @property
    def media_dir(self):
        return os.path.join(self.base_dir, "media")


def load_page_specs(config):
    """صفحه‌های JSON این دانشگاه را به ترتیب شمارهٔ صفحه برمی‌گرداند.

    صفحه‌های غیرفعال (disabled) حذف می‌شوند.
    """
    index_path = os.path.join(config.pages_dir, "index.json")
    with open(index_path, encoding="utf-8") as fh:
        index = json.load(fh)

    specs: List[dict] = []
    for entry in sorted(index["pages"], key=lambda p: p["order"]):
        if entry.get("disabled"):
            continue
        path = os.path.join(config.pages_dir, entry["page_id"] + ".json")
        with open(path, encoding="utf-8") as fh:
            specs.append(json.load(fh))
    return specs
