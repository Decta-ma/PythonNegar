"""ساخت سند دانشگاه آزاد اسلامی واحد یزد (ازادنگار).

داده‌ها از فرم «ساخت سند جدید» (wizard با university_key="azad") می‌آید.
اگر داده‌ای داده نشود (تست مستقیم)، SAMPLE_DATA به‌کار می‌رود.
"""

import os
import re
import traceback
from datetime import datetime
from tkinter import messagebox

from app.create_doc.word_builder import WordDocumentBuilder
from app.docgen.base import load_page_specs
from app.docgen.renderer import plan_page, render_page
from app.docgen.universities.azad_yazd import UNIVERSITY

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEST_OUTPUT_DIR = os.path.join(PROJECT_ROOT, "output")
USER_OUTPUT_DIR = os.path.join(
    os.path.expanduser("~"), "Documents", "نگارها", "آزادنگار"
)

# قالب بسم‌الله فرم -> نام فونت (مثل کد یزد)
BISMILLAH_FONTS = {
    "قالب نوع اول": "Besmellah 1",
    "قالب نوع دوم": "Besmellah 2",
    "قالب نوع سوم": "Besmellah 3",
}

# صفحه‌های اختیاری قالب آزاد -> کلید فرم
OPTIONAL_PAGE_FLAGS = {
    "Acknowledgment": "include_acknowledgment",
    "Dedication": "include_dedication",
}

SAMPLE_DATA = {
    "university": "دانشگاه آزاد اسلامی",
    "branch": "یزد",
    "branch_english": "Yazd",
    "document_type": "پایان نامه",
    "education_level": "کارشناسی ارشد",
    "major": "مهندسی برق",
    "major_english": "Electrical Engineering",
    "specialization": "هوش مصنوعی",
    "specialization_english": "Artificial Intelligence",
    "title": "عنوان آزمایشی پایان‌نامه",
    "title_english": "Test Thesis Title",
    "author_name": "علی احمدی",
    "author_name_english": "Ali Ahmadi",
    "instructor": "دکتر الف",
    "instructor_english": "Dr. A",
    "consultant": "",
    "presentation_date": "۱۴۰۵/۱۰/۰۱",
    "presentation_date_english": "2026-12-22",
    "bismillah_template": "قالب نوع اول",
    "bismillah_char": "S",
    "include_dedication": False,
    "include_acknowledgment": False,
    "include_preface": False,
}


def _output_path(data):
    """مسیر فایل خروجی: با نام سند فرم، وگرنه فایل تست با مهر زمانی."""
    name = str(data.get("document_name", "") or "").strip()
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    if not name:
        os.makedirs(TEST_OUTPUT_DIR, exist_ok=True)
        return os.path.join(TEST_OUTPUT_DIR, "azad_{}.docx".format(stamp))

    safe = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip(" .")
    if not safe:
        raise ValueError("نام سند معتبر نیست.")

    os.makedirs(USER_OUTPUT_DIR, exist_ok=True)
    path = os.path.join(USER_OUTPUT_DIR, safe + ".docx")
    counter = 1
    while os.path.exists(path):
        path = os.path.join(USER_OUTPUT_DIR, "{}-{}.docx".format(safe, counter))
        counter += 1
    return path


def _page_is_wanted(page_id, data):
    """صفحه‌های اختیاری فقط وقتی ساخته می‌شوند که کاربر انتخاب کرده باشد."""
    flag = OPTIONAL_PAGE_FLAGS.get(page_id)
    if not flag:
        return True
    selected = set(data.get("selected_optional_pages", []) or [])
    return bool(data.get(flag, False)) or page_id in selected


def build_azad_test_document(engine, data=None):
    """سند آزاد یزد را می‌سازد و مسیر فایل و خطاهای صفحه‌ها را برمی‌گرداند."""
    data = data or SAMPLE_DATA
    specs = load_page_specs(UNIVERSITY)
    values = UNIVERSITY.build_values(data)
    bismillah_font = BISMILLAH_FONTS.get(
        str(data.get("bismillah_template", "") or "").strip()
    )

    output = _output_path(data)

    builder = WordDocumentBuilder(engine)
    builder.create()
    errors = []
    try:
        started = False
        for spec in specs:
            page_id = spec["page_id"]
            if not _page_is_wanted(page_id, data):
                continue
            try:
                ops = plan_page(spec, values, UNIVERSITY.label_tags)
                if not ops:
                    continue

                # نوع بسم‌الله از فرم (فونت Besmellah 1/2/3)
                if page_id == "InTheNameOfAllah" and bismillah_font:
                    for op in ops:
                        if str(op.get("font", "")).startswith("Besmellah"):
                            op["font"] = bismillah_font

                # هر صفحه‌ی قالب باید روی صفحه‌ی جدید شروع شود
                if started and ops[0]["kind"] != "page_break":
                    ops.insert(0, {"kind": "page_break"})
                started = True
                for _pid, tag, msg in render_page(builder, ops, UNIVERSITY.media_dir, page_id):
                    errors.append((page_id, "کنترل {}: {}".format(tag, msg)))
            except Exception as exc:
                errors.append((page_id, str(exc)))
                traceback.print_exc()

        try:
            builder.document.Fields.Update()
        except Exception:
            pass

        builder.save(output)
    except Exception:
        builder.close()
        raise

    return output, errors


def create_azad_test_document(app):
    """ساخت مستقیم با داده نمونه (فقط برای تست)."""
    engine = getattr(app, "engine", None)
    if engine is None:
        messagebox.showerror("آزادنگار", "موتور Word آماده نیست.")
        return

    try:
        output, errors = build_azad_test_document(engine)
    except Exception as exc:
        traceback.print_exc()
        messagebox.showerror("آزادنگار", "ساخت سند ناموفق بود:\n{}".format(exc))
        return

    message = "سند آزمایشی ساخته شد:\n{}".format(output)
    if errors:
        message += "\n\nصفحه‌های با خطا:\n" + "\n".join(
            "{}: {}".format(page, msg) for page, msg in errors
        )
    messagebox.showinfo("آزادنگار", message)
