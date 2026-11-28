"""اعمال استایل چکیده / متن مقاله / عنوان‌ها روی انتخاب فعلی Word."""

import pywintypes

from .constants import (
    ABSTRACT_FONT_BI,
    ABSTRACT_FONT_SIZE_BI,
    STYLE_ABSTRACT,
    STYLE_BODY,
    STYLE_BODY_LEGACY,
    STYLE_TITLE,
    WD_PERSIAN,
    WD_STYLE_HEADING,
)


def _style_exists(doc, ref):
    try:
        doc.Styles(ref)
        return True
    except pywintypes.com_error:
        return False


def _first_existing_style(doc, candidates):
    for ref in candidates:
        if _style_exists(doc, ref):
            return ref
    return None


def _make_rtl_persian(word, sel):
    """پاراگراف راست‌به‌چپ + کیبورد فارسی؛ شکستشان نباید قالب‌بندی را خراب کند."""
    try:
        word.Keyboard(WD_PERSIAN)
    except pywintypes.com_error:
        pass
    try:
        sel.RtlPara()
    except pywintypes.com_error:
        pass


def _apply(engine, candidates, undo_name, persian_font=False):
    doc = engine.ensure_ready()
    word = engine.word
    sel = word.Selection

    style = _first_existing_style(doc, candidates)
    if style is None:
        raise RuntimeError(f"استایل «{candidates[0]}» در این سند وجود ندارد.")

    word.UndoRecord.StartCustomRecord(undo_name)
    try:
        sel.Style = style
        if persian_font:
            sel.Font.NameBi = ABSTRACT_FONT_BI
            sel.Font.SizeBi = ABSTRACT_FONT_SIZE_BI
        _make_rtl_persian(word, sel)
    finally:
        word.UndoRecord.EndCustomRecord()


def format_abstract(engine):
    _apply(engine, [STYLE_ABSTRACT], "قالب‌بندی چکیده", persian_font=True)


def format_article(engine):
    _apply(engine, [STYLE_BODY, STYLE_BODY_LEGACY], "قالب‌بندی متن مقاله")


def format_heading(engine, level):
    """اول استایل خود قالب (TitleNegarN)، اگر نبود Heading داخلی Word."""
    _apply(
        engine,
        [STYLE_TITLE[level], WD_STYLE_HEADING[level]],
        f"قالب‌بندی عنوان سطح {level}",
    )