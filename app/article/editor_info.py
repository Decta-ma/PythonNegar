"""درج اطلاعات سردبیر (دوره، شماره، تاریخ‌ها) در Content Controlهای سند باز."""

from ..shared.content_controls import set_content_control_text
# (کلید فرم، تگ Content Control در قالب نشریه، برچسب فارسی)
EDITOR_FIELDS = [
    ("volume", "JournalVolume", "دوره"),
    ("issue", "JournalIssue", "شماره"),
    ("season", "JournalSeason", "فصل"),
    ("year", "JournalYear", "سال"),
    ("received", "JournalReceivedDate", "تاریخ دریافت"),
    ("revised", "JournalRevisedDate", "تاریخ بازنگری"),
    ("accepted", "JournalAcceptedDate", "تاریخ پذیرش"),
    ("published", "JournalPublishedDate", "تاریخ انتشار"),
]


def fill_editor_info(doc, values):
    """فیلدهای پرشده را در سند می‌نویسد.

    خروجی: (برچسب فیلدهای درج‌شده، برچسب فیلدهایی که در سند پیدا نشدند).
    فیلد خالی نادیده گرفته می‌شود.
    """
    filled, missing = [], []
    for key, tag, label in EDITOR_FIELDS:
        text = (values.get(key) or "").strip()
        if not text:
            continue
        if set_content_control_text(doc, tag, text):
            filled.append(label)
        else:
            missing.append(label)
    return filled, missing