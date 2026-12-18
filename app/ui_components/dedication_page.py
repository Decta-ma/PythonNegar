
"""
مدیریت صفحه تقدیم در سند Word.
"""

from .. import theme
from ..error_logger import log_exception


# ---------------------------------------------------------
# تنظیمات
# ---------------------------------------------------------

PAGE_ID = "_page_Dedication"
PAGE_TITLE = "تقدیم"

# فعلاً صفحه در انتهای سند درج می‌شود.
DEDICATION_TEMPLATE_ORDER = 6

PAGE_TEXT = (
    "تقدیم به:\r"
    "متن تقدیم خود را اینجا وارد کنید."
)

WD_PAGE_BREAK = 7
WD_COLLAPSE_END = 0
WD_STORY = 6
WD_ALIGN_PARAGRAPH_RIGHT = 2


# ---------------------------------------------------------
# ابزارهای داخلی
# ---------------------------------------------------------

def _validate_active_document(parent):
    doc = parent.engine.ensure_ready()

    active_document = parent.engine.word.ActiveDocument

    if active_document.FullName != doc.FullName:
        raise RuntimeError(
            "سند فعال Word تغییر کرده است؛ دوباره متصل شوید."
        )

    return doc


def _get_dedication_bookmark(doc):
    if doc.Bookmarks.Exists(PAGE_ID):
        return doc.Bookmarks.Item(PAGE_ID)

    return None


# ---------------------------------------------------------
# بررسی وجود صفحه تقدیم
# ---------------------------------------------------------

def has_dedication_page(parent):
    try:
        doc = parent.engine.ensure_ready()
        return _get_dedication_bookmark(doc) is not None

    except RuntimeError as error:
        if "ابتدا به سند متصل شوید" in str(error):
            return False
        raise

    except Exception as error:
        log_exception(
            "خطا هنگام بررسی وجود صفحه تقدیم در سند Word",
            error,
        )
        raise


# ---------------------------------------------------------
# درج صفحه تقدیم
# ---------------------------------------------------------

def _insert_dedication_page(doc):

    if _get_dedication_bookmark(doc) is not None:
        return False

    selection = doc.Application.Selection

    # رفتن به انتهای سند
    selection.EndKey(WD_STORY)     # جایی که صفحه ی جدید برای تقدیم ساخته میشه
    selection.Collapse(WD_COLLAPSE_END)

    # ایجاد صفحه جدید
    selection.InsertBreak(WD_PAGE_BREAK)
    selection.Collapse(WD_COLLAPSE_END)

    # ذخیره محل شروع متن
    text_start = selection.Start

    # درج متن
    selection.TypeText(PAGE_TEXT)

    # دریافت محل واقعی پایان متن از Word
    text_end = selection.Start

    # محدوده دقیق متن
    page_range = doc.Range(text_start, text_end)

    # تنظیم جهت راست‌به‌چپ و راست‌چین
    page_range.Select()
    selection.RtlPara()

    paragraphs = page_range.Paragraphs

    for index in range(1, paragraphs.Count + 1):
        paragraph = paragraphs.Item(index)
        paragraph.Range.ParagraphFormat.Alignment = WD_ALIGN_PARAGRAPH_RIGHT
        paragraph.Range.Font.Name = theme.FONT_FAMILY
        paragraph.Range.Font.NameBi = theme.FONT_FAMILY

    # عنوان بولد
    paragraphs = page_range.Paragraphs

    if paragraphs.Count >= 1:
        paragraphs.Item(1).Range.Font.Bold = True

    # تنظیم جهت پاراگراف‌ها به راست‌به‌چپ
    page_range.Select()
    selection.RtlPara()

    # ثبت Bookmark برای شناسایی صفحه
    doc.Bookmarks.Add(PAGE_ID, page_range)

    # ایجاد شکست صفحه بعد از متن
    selection.Collapse(WD_COLLAPSE_END)
    selection.InsertBreak(WD_PAGE_BREAK)

    return True


# ---------------------------------------------------------
# حذف صفحه تقدیم
# ---------------------------------------------------------

def _delete_dedication_page(doc):

    bookmark = _get_dedication_bookmark(doc)

    if bookmark is None:
        return False

    page_range = bookmark.Range

    # محدوده شامل شکست صفحه قبل و بعد از متن
    start_position = max(0, page_range.Start - 1)
    end_position = min(
        doc.Content.End,
        page_range.End + 1,
    )

    delete_range = doc.Range(
        start_position,
        end_position,
    )

    delete_range.Delete()

    return True


# ---------------------------------------------------------
# عملیات اصلی
# ---------------------------------------------------------

def apply_dedication_page(parent, enabled):
    """
    فعال‌سازی یا غیرفعال‌سازی صفحه تقدیم.

    enabled=True  -> درج صفحه
    enabled=False -> حذف صفحه
    """

    try:
        doc = _validate_active_document(parent)

        if enabled:
            return _insert_dedication_page(doc)

        return _delete_dedication_page(doc)

    except Exception as error:

        log_exception(
            "خطا هنگام "
            + ("درج" if enabled else "حذف")
            + " صفحه تقدیم",
            error,
        )

        raise RuntimeError(
            f"خطا در {'ایجاد' if enabled else 'حذف'} صفحه تقدیم:\n{error}"
        ) from error
