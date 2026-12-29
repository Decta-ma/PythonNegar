"""تعیین محدوده‌هایی که اصلاح روی آن‌ها اجرا می‌شود."""

WD_MAIN_TEXT = 1
WD_FOOTNOTES = 2
WD_ENDNOTES = 3
WD_TEXT_FRAME = 5


def _story(doc, story_type):
    """یک story و ادامه‌های آن؛ اگر در سند نباشد، لیست خالی."""
    try:
        rng = doc.StoryRanges(story_type)
    except Exception:
        return []

    ranges = []
    while rng is not None:
        ranges.append(rng)
        rng = rng.NextStoryRange
    return ranges


def _headers_footers(doc):
    ranges = []
    for i in range(1, doc.Sections.Count + 1):
        section = doc.Sections(i)
        for collection in (section.Headers, section.Footers):
            for kind in (1, 2, 3):  # اصلی، صفحهٔ اول، صفحات زوج
                item = collection(kind)
                # سرصفحهٔ متصل به بخش قبل، دوباره پردازش نشود
                if item.Exists and not (i > 1 and item.LinkToPrevious):
                    ranges.append(item.Range)
    return ranges


def get_targets(word, doc, settings, confirm_whole_document):
    """
    خروجی: لیست محدوده‌ها، یا None اگر کاربر منصرف شود.
    confirm_whole_document: تابعی که True یا False برمی‌گرداند.
    """
    selection = word.Selection.Range
    if selection.Start != selection.End:
        return [selection.Duplicate]

    if not confirm_whole_document():
        return None

    ranges = _story(doc, WD_MAIN_TEXT)

    if settings.get("footnotes"):
        ranges += _story(doc, WD_FOOTNOTES)
        ranges += _story(doc, WD_ENDNOTES)

    if settings.get("headers_footers"):
        ranges += _headers_footers(doc)

    if settings.get("special_fields"):
        ranges += _story(doc, WD_TEXT_FRAME)

    return ranges