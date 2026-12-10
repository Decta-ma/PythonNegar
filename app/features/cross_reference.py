"""
امکان درج و ارجاع به شکل‌ها، جداول و معادلات با استفاده از فیلدهای SEQ در Word.

این ماژول منطق کار با caption و cross-reference را ارائه می‌دهد.
همه توابع بدون وابستگی به UI هستند و فقط با اشیاء COM Word کار می‌کنند.
"""

from typing import Optional, List, Tuple
from app.undo import undo_group

# ثابت‌های برچسب‌ها
LABEL_FIGURE = "شکل"
LABEL_TABLE = "جدول"
LABEL_EQUATION = "معادله"

# جداکننده پیش‌فرض بعد از شماره
DEFAULT_SEPARATOR = ": "

# ثابت‌های Word COM
WD_FIELD_SEQUENCE = 12
WD_CAPTION_POSITION_BELOW = 0
WD_CAPTION_POSITION_ABOVE = 1
WD_STORY_MAIN_TEXT = 1
WD_STORY_FOOTNOTES = 2
WD_STORY_ENDNOTES = 3
WD_STORY_COMMENTS = 4
WD_STORY_TEXTFRAME = 5
WD_STORY_EVEN_PAGES_HEADER = 6
WD_STORY_PRIMARY_HEADER = 7
WD_STORY_EVEN_PAGES_FOOTER = 8
WD_STORY_PRIMARY_FOOTER = 9
WD_STORY_FIRST_PAGE_HEADER = 10
WD_STORY_FIRST_PAGE_FOOTER = 11

# Story types که نباید caption داشته باشند
FORBIDDEN_STORY_TYPES = {
    WD_STORY_EVEN_PAGES_HEADER,
    WD_STORY_PRIMARY_HEADER,
    WD_STORY_EVEN_PAGES_FOOTER,
    WD_STORY_PRIMARY_FOOTER,
    WD_STORY_FIRST_PAGE_HEADER,
    WD_STORY_FIRST_PAGE_FOOTER,
}


class CrossReferenceError(Exception):
    """خطاهای مربوط به عملیات cross-reference."""
    pass


def _ensure_caption_label(app, label_name: str) -> None:
    """
    اطمینان از وجود CaptionLabel با نام داده‌شده.
    
    Args:
        app: شیء Application از Word
        label_name: نام برچسب (مثلاً "شکل")
    """
    try:
        # بررسی وجود برچسب
        app.CaptionLabels[label_name]
    except:
        # اگر وجود نداشت، بسازش
        label = app.CaptionLabels.Add(label_name)
        # تنظیم NumberStyle به اعداد عربی
        label.NumberStyle = 0  # wdCaptionNumberStyleArabic
        label.IncludeChapterNumber = False


def _apply_caption_style(doc, range_obj, font_name: str = "B Zar", is_italic: bool = True) -> None:
    """
    اعمال استایل Caption به Range داده‌شده.
    
    فونت و italic را به Style اعمال می‌کند (نه مستقیماً به Range).
    
    Args:
        doc: شیء Document
        range_obj: Range که باید استایل بگیرد
        font_name: نام فونت (پیش‌فرض: B Zar)
        is_italic: آیا italic باشد؟ (پیش‌فرض: True)
    """
    try:
        style = doc.Styles(-35)  # wdStyleCaption، مستقل از زبان Word
        style.Font.Name = font_name
        style.Font.NameBi = font_name
        style.Font.Italic = is_italic
        style.Font.ItalicBi = is_italic
        range_obj.Style = style
        
    except Exception:
        # اگر Style در دسترس نبود، مستقیماً به Range اعمال کن
        range_obj.Font.Name = font_name
        range_obj.Font.NameBi = font_name
        range_obj.Font.Italic = is_italic
        range_obj.Font.ItalicBi = is_italic


def _check_caption_location(selection) -> None:
    """
    بررسی می‌کند که Selection در موقعیت مجاز برای caption است.
    
    Raises:
        CrossReferenceError: اگر در header/footer باشد
    """
    try:
        story_type = selection.StoryType
        if story_type in FORBIDDEN_STORY_TYPES:
            raise CrossReferenceError(
                "نمی‌توان در header یا footer، caption درج کرد. "
                "لطفاً مکان‌نما را در متن اصلی سند قرار دهید."
            )
    except AttributeError:
        # اگر StoryType در دسترس نبود، احتمالاً مشکلی نیست
        pass


def insert_caption(
    doc,
    selection,
    label_name: str,
    caption_text: str = "",
    separator: str = DEFAULT_SEPARATOR,
    position_below: bool = True,
    font_name: str = "B Zar",
    is_italic: bool = True,
    add_parentheses: bool = False
) -> None:
    """
    درج caption با فیلد SEQ در موقعیت فعلی Selection.
    
    این تابع به‌جای InsertCaption از Word، caption را به‌صورت دستی می‌سازد:
    1. متن برچسب (مثلاً "شکل_")
    2. فیلد SEQ برای شماره
    3. جداکننده و متن توضیحی
    
    Args:
        doc: شیء Document از Word
        selection: شیء Selection از Word
        label_name: نام برچسب (مثلاً "شکل")
        caption_text: متن توضیحی caption (اختیاری)
        separator: جداکننده بعد از شماره (پیش‌فرض ": ")
        position_below: آیا زیر شکل/جدول باشد؟ (پیش‌فرض True)
        font_name: نام فونت (پیش‌فرض: B Zar)
        is_italic: آیا italic باشد؟ (پیش‌فرض: True)
        add_parentheses: آیا پرانتز اضافه شود؟ (برای معادلات)
    
    Raises:
        CrossReferenceError: اگر در موقعیت نامعتبر (header/footer) باشد
    """
    # بررسی موقعیت
    _check_caption_location(selection)
    
    # اطمینان از وجود CaptionLabel
    app = doc.Application
    _ensure_caption_label(app, label_name)
    
    # شروع paragraph جدید (بالا یا پایین بسته به position_below)
    
    if selection.Information(12):  # wdWithInTable
        raise CrossReferenceError(
            "مکان‌نما را بیرون از جدول، روی یک خط خالی بالا یا پایین آن بگذارید."
        )

    paragraph = selection.Paragraphs(1).Range
    if paragraph.Text != "\r":  # خط خالی نیست
        if position_below:
            pos = paragraph.End - 1
            selection.SetRange(pos, pos)
            selection.TypeParagraph()
        else:
            pos = paragraph.Start
            selection.SetRange(pos, pos)
            selection.TypeParagraph()
            selection.SetRange(pos, pos)
    else:
        selection.Collapse(1)  # wdCollapseStart
    
    # ذخیره موقعیت شروع برای اعمال Style بعداً
    start_pos = selection.Start
    
    # 1. درج پرانتز باز (اگر لازم باشد)
    if add_parentheses:
        selection.TypeText("(")
    
    # 2. درج متن برچسب با underline (مثلاً "شکل_")
    selection.TypeText(f"{label_name}_")
    
    # 3. درج فیلد SEQ
    field = doc.Fields.Add(
        Range=selection.Range,
        Type=WD_FIELD_SEQUENCE,
        Text=f'{label_name} \\* ARABIC',
        PreserveFormatting=True
    )
    field.Update()

    # مکان‌نما را صریحاً بعد از فیلد بگذار (فقط همین‌جا)
    field_end = field.Result.End + 1
    selection.SetRange(field_end, field_end)

    # 4. درج پرانتز بسته (اگر لازم باشد)
    if add_parentheses:
        selection.TypeText(")")

    # 5. درج جداکننده و متن توضیحی
    if caption_text:
        selection.TypeText(f"{separator}{caption_text}")

    # اعمال Style به کل caption
    end_pos = selection.End
    caption_range = doc.Range(start_pos, end_pos)
    _apply_caption_style(doc, caption_range, font_name, is_italic)
    caption_range.ParagraphFormat.ReadingOrder = 0  # wdReadingOrderRtl

    # برگشت به خط بعد
    selection.Collapse(Direction=0)  # wdCollapseEnd
    selection.TypeParagraph()

def get_caption_items(doc, label_name: str) -> List[Tuple[int, str]]:
    """
    دریافت لیست همه caption‌های یک برچسب خاص.
    
    Args:
        doc: شیء Document از Word
        label_name: نام برچسب (مثلاً "شکل")
    
    Returns:
        لیستی از tuple‌های (index, caption_text)
        index برای استفاده در InsertCrossReference است (1-indexed)
    """
    try:
        items = doc.GetCrossReferenceItems(label_name)
        if not items:
            return []
        
        # تبدیل به لیست (index, text)
        # index از 1 شروع می‌شود (Word uses 1-based indexing)
        return [(i + 1, items[i]) for i in range(len(items))]
    
    except Exception as e:
        # اگر برچسب وجود نداشت یا خطایی رخ داد
        return []


def get_all_caption_items(doc) -> dict:
    """
    دریافت همه caption‌ها از همه برچسب‌ها.
    
    Returns:
        دیکشنری با کلیدهای label_name و مقادیر لیست (index, text)
    """
    result = {}
    for label in [LABEL_FIGURE, LABEL_TABLE, LABEL_EQUATION]:
        items = get_caption_items(doc, label)
        if items:
            result[label] = items
    return result


def generate_preview(label_name: str, item_index: int, with_parentheses: bool = False) -> str:
    """پیش‌نمایش متن ارجاع، مثل «شکل_1» یا «(معادله_1)»."""
    text = f"{label_name}_{item_index}"
    return f"({text})" if with_parentheses else text



def insert_cross_reference(
    doc,
    selection,
    label_name: str,
    item_index: int,
    insert_as_hyperlink: bool = True,
    with_parentheses: bool = False
) -> None:
    """
    درج ارجاع به یک caption.
    
    Args:
        doc: شیء Document از Word
        selection: شیء Selection از Word
        label_name: نام برچسب (مثلاً "شکل")
        item_index: شماره آیتم در GetCrossReferenceItems (1-indexed)
        insert_as_hyperlink: آیا به‌صورت hyperlink درج شود؟
        with_parentheses: آیا پرانتز اضافه شود؟ (برای معادلات در متن)
    
    Raises:
        CrossReferenceError: اگر سند قفل باشد یا آیتم پیدا نشود
    """
    # بررسی موقعیت
    _check_caption_location(selection)
    
    # اطمینان از وجود برچسب
    app = doc.Application
    _ensure_caption_label(app, label_name)
    
    # بررسی وجود آیتم
    items = doc.GetCrossReferenceItems(label_name)
    if not items or item_index < 1 or item_index > len(items):
        raise CrossReferenceError(
            f"آیتم با شماره {item_index} در '{label_name}' پیدا نشد."
        )
    
    # درج پرانتز باز (اگر لازم باشد)
    if with_parentheses:
        selection.TypeText("(")
    
    # درج ارجاع
    # wdOnlyLabelAndNumber = 3 (فقط برچسب و شماره)
    selection.InsertCrossReference(
        ReferenceType=label_name,
        ReferenceKind=3,  # wdOnlyLabelAndNumber
        ReferenceItem=item_index,
        InsertAsHyperlink=insert_as_hyperlink
    )
    
    # درج پرانتز بسته (اگر لازم باشد)
    if with_parentheses:
        selection.TypeText(")")