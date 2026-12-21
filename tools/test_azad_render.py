"""تست ساخت سند آزاد یزد با Word (روی ویندوز اجرا شود).

اجرا از ریشهٔ پروژه:
    python tools\\test_azad_render.py

خروجی: output\\azad_test.docx
هر صفحه که خطا داشته باشد نام آن و پیام خطا چاپ می‌شود؛ بقیه صفحه‌ها ادامه پیدا می‌کنند.
"""

import os
import sys
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from app.word_engine import WordEngine                     # noqa: E402
from app.create_doc.word_builder import WordDocumentBuilder  # noqa: E402
from app.docgen.base import load_page_specs                # noqa: E402
from app.docgen.renderer import plan_page, render_page     # noqa: E402
from app.docgen.universities.azad_yazd import UNIVERSITY   # noqa: E402

SAMPLE = {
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


def main():
    started = time.perf_counter()
    engine = WordEngine()
    specs = load_page_specs(UNIVERSITY)
    output = os.path.join(ROOT, "output", "azad_test.docx")
    os.makedirs(os.path.dirname(output), exist_ok=True)

    builder = WordDocumentBuilder(engine)
    builder.create()

    errors = []
    try:
        values = UNIVERSITY.build_values(SAMPLE)
        for spec in specs:
            page_id = spec["page_id"]
            try:
                ops = plan_page(spec, values, UNIVERSITY.label_tags)
                render_page(builder, ops, UNIVERSITY.media_dir)
                print("ok   ", page_id, "ops=%d" % len(ops))
            except Exception as exc:  # نگه داشتن خطا برای گزارش، سپس ادامه
                errors.append((page_id, str(exc)))
                print("ERROR", page_id, "->", exc)
                traceback.print_exc()

        try:
            builder.document.Fields.Update()
        except Exception as exc:
            print("Fields.Update warning:", exc)

        builder.save(output)
    except Exception:
        builder.close()
        raise

    elapsed = time.perf_counter() - started
    print("-" * 60)
    print("pages:", len(specs), "| errors:", len(errors), "| time: %.1fs" % elapsed)
    print("saved:", output)
    if errors:
        print("pages with errors:", [e[0] for e in errors])


if __name__ == "__main__":
    main()
