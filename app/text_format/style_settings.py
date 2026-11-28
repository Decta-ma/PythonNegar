"""خواندن و نوشتن مشخصات یک استایل Word (منطق پنجرهٔ تنظیمات استایل)."""

import pywintypes

from .constants import (
    COLOR_KEEP,
    COLORS,
    LINE_POINTS,
    WD_COLOR_AUTOMATIC,
    WD_LINE_SPACE_MULTIPLE,
)


def _rgb_to_word(rgb):
    r, g, b = rgb
    return r + 256 * g + 65536 * b  # Word رنگ را به‌صورت BGR نگه می‌دارد


def _color_name(value):
    if value == WD_COLOR_AUTOMATIC:
        return "سیاه"
    for name, rgb in COLORS.items():
        if _rgb_to_word(rgb) == value:
            return name
    return COLOR_KEEP


def _show(number):
    return f"{round(float(number), 2):g}"  # 12.0 -> "12"


def _get_style(doc, ref):
    try:
        return doc.Styles(ref)
    except pywintypes.com_error:
        raise RuntimeError("این استایل در سند وجود ندارد.") from None


def _to_float(text, label, positive=False):
    try:
        value = float(text.replace("٫", ".").replace(",", "."))
    except ValueError:
        raise ValueError(f"{label} معتبر نیست.") from None
    if value < 0 or (positive and value == 0):
        raise ValueError(f"{label} معتبر نیست.")
    return value


def read_style(engine, ref):
    """مشخصات استایل را برای پر کردن فیلدهای پنجره برمی‌گرداند."""
    doc = engine.ensure_ready()
    style = _get_style(doc, ref)
    font = style.Font
    pf = style.ParagraphFormat

    fa_size = font.SizeBi if font.SizeBi > 0 else font.Size
    en_size = font.Size if font.Size > 0 else font.SizeBi
    return {
        "fa_font": font.NameBi or font.Name,
        "fa_size": _show(fa_size),
        "en_font": font.Name or font.NameBi,
        "en_size": _show(en_size),
        "color": _color_name(font.Color),
        "line": _show(abs(pf.LineSpacing) / LINE_POINTS),
        "before": _show(max(0, pf.SpaceBefore)),
        "after": _show(max(0, pf.SpaceAfter)),
    }


def apply_style_settings(engine, ref, values):
    """values: دیکشنری رشته‌ها (همان کلیدهای read_style)."""
    # اول همه‌چیز را اعتبارسنجی کن، بعد به Word دست بزن
    if not values["fa_font"] or not values["en_font"]:
        raise ValueError("نام فونت فارسی و انگلیسی را وارد کنید.")
    fa_size = _to_float(values["fa_size"], "اندازهٔ فونت فارسی", positive=True)
    en_size = _to_float(values["en_size"], "اندازهٔ فونت انگلیسی", positive=True)
    line = _to_float(values["line"], "فاصلهٔ بین سطرها", positive=True)
    before = _to_float(values["before"], "فاصلهٔ قبل از پاراگراف")
    after = _to_float(values["after"], "فاصلهٔ بعد از پاراگراف")

    doc = engine.ensure_ready()
    word = engine.word
    style = _get_style(doc, ref)

    word.UndoRecord.StartCustomRecord("تنظیمات استایل متن")
    try:
        font = style.Font
        font.Name = values["en_font"]
        font.Size = en_size
        font.NameBi = values["fa_font"]
        font.SizeBi = fa_size
        if values["color"] != COLOR_KEEP:
            font.Color = _rgb_to_word(COLORS[values["color"]])

        pf = style.ParagraphFormat
        pf.LineSpacingRule = WD_LINE_SPACE_MULTIPLE
        pf.LineSpacing = word.LinesToPoints(line)
        pf.SpaceBefore = before
        pf.SpaceAfter = after
    finally:
        word.UndoRecord.EndCustomRecord()