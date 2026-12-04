"""توابع خالص برای ساخت مسیر خروجی سند (بدون وابستگی به Word و tkinter)."""

import os
from pathlib import Path

# برای افزودن فرمت جدید (مثلاً latex) فقط یک ورودی به این دیکشنری اضافه کن.
EXPORT_FORMATS = {
    "docx": {"ext": ".docx", "label": "Word Document"},
    "pdf": {"ext": ".pdf", "label": "PDF"},
}


def _extension(fmt: str) -> str:
    """پسوند فرمت را برمی‌گرداند؛ برای فرمت ناشناخته ValueError می‌دهد."""
    try:
        return EXPORT_FORMATS[fmt]["ext"]
    except KeyError:
        raise ValueError(f"فرمت خروجی ناشناخته: {fmt!r}") from None


def suggest_export_name(doc_name: str, fmt: str) -> str:
    """نام پیشنهادی فایل خروجی: «پایان‌نامه.docx» با فرمت pdf → «پایان‌نامه.pdf»."""
    ext = _extension(fmt)
    stem = Path(doc_name).stem or "سند"
    return stem + ext


def ensure_extension(path: str, fmt: str) -> Path:
    """مطمئن می‌شود مسیر پسوند درست دارد: «report» و «report.txt» → «report.pdf»."""
    ext = _extension(fmt)
    p = Path(path)
    if p.suffix.lower() == ext:
        return p
    return p.with_suffix(ext)


def is_same_file(a: str, b: str) -> bool:
    """آیا دو مسیر به یک فایل اشاره می‌کنند؟ (روی ویندوز بزرگی/کوچکی حروف مهم نیست)"""
    def norm(p: str) -> str:
        return os.path.normcase(os.path.abspath(p))
    return norm(a) == norm(b)

def format_for_label(label: str) -> str:
    """برچسب منو (مثلاً «PDF») را به کلید فرمت (مثلاً «pdf») تبدیل می‌کند."""
    for fmt, info in EXPORT_FORMATS.items():
        if info["label"] == label:
            return fmt
    raise ValueError(f"برچسب خروجی ناشناخته: {label!r}")