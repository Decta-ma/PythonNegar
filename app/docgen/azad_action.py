"""اتصال کارت «آزادنگار» به ساخت سند دانشگاه آزاد یزد.

فعلاً برای تست: داده‌های نمونه (SAMPLE_DATA) به‌کار می‌رود.
بعد از تأیید، این داده‌ها از فرم ساخت سند گرفته می‌شوند.
"""

import os
import traceback
from datetime import datetime
from tkinter import messagebox

from app.create_doc.word_builder import WordDocumentBuilder
from app.docgen.base import load_page_specs
from app.docgen.renderer import plan_page, render_page
from app.docgen.universities.azad_yazd import UNIVERSITY

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "output")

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
    "bismillah_char": "S",
    "include_dedication": False,
    "include_acknowledgment": False,
    "include_preface": False,
}


def build_azad_test_document(engine, data=None):
    """سند آزاد یزد را می‌سازد و مسیر فایل و خطاهای صفحه‌ها را برمی‌گرداند."""
    data = data or SAMPLE_DATA
    specs = load_page_specs(UNIVERSITY)
    values = UNIVERSITY.build_values(data)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output = os.path.join(OUTPUT_DIR, "azad_{}.docx".format(stamp))

    builder = WordDocumentBuilder(engine)
    builder.create()
    errors = []
    try:
        started = False
        for spec in specs:
            page_id = spec["page_id"]
            try:
                ops = plan_page(spec, values, UNIVERSITY.label_tags)
                if not ops:
                    continue
                # هر صفحه‌ی قالب باید روی صفحه‌ی جدید شروع شود (مثل شکست بخش یزدنگار)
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
    """هندلر کارت آزادنگار."""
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
