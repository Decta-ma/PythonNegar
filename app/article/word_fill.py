"""جایگذاری اطلاعات ویزارد در سند ساخته‌شده (معادل FillDocumentContent در C#)."""
import logging
from ..shared.content_controls import set_content_control_text
log = logging.getLogger(__name__)
from pathlib import Path

ORCID_ICON = Path(__file__).resolve().parent / "assets" / "orcid_icon.png"
WD_COLLAPSE_END = 0

# ثابت‌های Word
WD_RESTART_PAGE = 2        # WdNumberingRule.wdRestartPage
WD_RTL = 0                 # WdReadingOrder.wdReadingOrderRtl
WD_LTR = 1                 # WdReadingOrder.wdReadingOrderLtr
WD_ALIGN_LEFT = 0          # WdParagraphAlignment.wdAlignParagraphLeft
WD_LANG_ENGLISH_US = 1033  # WdLanguageID.wdEnglishUS

def affiliation_text(affiliation, english):
    """متن پاورقی وابستگی علمی (موقتی: ترتیب نهایی را از C# اسلاید ۵ می‌گیریم)."""
    a = affiliation
    if english:
        parts = [a.degree_en, a.group_en, a.faculty_en, a.university_en, a.city_en]
        sep = ", "
    else:
        parts = [a.degree_fa, a.group_fa, a.faculty_fa, a.university_fa, a.city_fa]
        sep = "، "
    text = sep.join(p.strip() for p in parts if p and p.strip())
    if text:
        return text
    return "Affiliation not specified" if english else "وابستگی علمی مشخص نیست"


def insert_orcid_icon(doc, footnote, orcid):
    log.warning("ORCID=%r | icon=%s | exists=%s", orcid, ORCID_ICON, ORCID_ICON.is_file())
    if not orcid or not ORCID_ICON.is_file():
        return 
    try:
        anchor = footnote.Reference
        anchor.Collapse(WD_COLLAPSE_END)

        pic = doc.InlineShapes.AddPicture(str(ORCID_ICON), False, True, anchor)
        pic.LockAspectRatio = True
        pic.Width = 12
        pic.Height = 12
        pic.Range.Font.Superscript = 0

        doc.Hyperlinks.Add(
            pic.Range,
            f"https://orcid.org/{orcid}",
            "",
            f"ORCID: {orcid}",
        )

    except Exception as exc:
        log.warning("خطا در درج آیکن ORCID: %s", exc)

def apply_footnote_direction(footnote, english):
    """جهت و استایل پاورقی: انگلیسی LTR و چپ‌چین، فارسی RTL."""
    style = "FootnoteTextEn" if english else "FootnoteTextFa"
    wanted = WD_LTR if english else WD_RTL
    try:
        rng = footnote.Range
        try:
            rng.Style = style
        except Exception:
            log.warning("خطا در اعمال استایل پاورقی: %s", style)
        if english:
            rng.LanguageID = WD_LANG_ENGLISH_US
        for p in rng.Paragraphs:
            if p.Style.NameLocal != style or p.ReadingOrder != wanted:
                p.Reset()
                p.ReadingOrder = wanted
                if english:
                    p.Alignment = WD_ALIGN_LEFT
    except Exception as exc:
        log.warning("خطا در جهت پاورقی: %s", exc)


def insert_authors(doc, bookmark_name, authors, english):
    """نام نویسندگان را در بوکمارک می‌نویسد و برای هرکدام پاورقی می‌سازد."""

    if not authors or not doc.Bookmarks.Exists(bookmark_name):
        return

    rng = doc.Bookmarks(bookmark_name).Range
    pos = rng.Start
    rng.Text = ""  # متن قبلی (placeholder) پاک شود
    doc.Footnotes.NumberingRule = WD_RESTART_PAGE

    created = []
    orcid_items = []
    for i, author in enumerate(authors):
        if i > 0:
            r = doc.Range(pos, pos)
            r.InsertAfter(", " if english else "، ")
            pos = r.End

        name = (author.name_en if english else author.name_fa) or ""
        r = doc.Range(pos, pos)
        r.InsertAfter(name.strip() or "-")
        pos = r.End

        note = affiliation_text(author.affiliation, english)
        footnote = doc.Footnotes.Add(doc.Range(pos, pos))
        footnote.Range.Text = note
        created.append(footnote)
        orcid_items.append((footnote, author.orcid))
        pos = footnote.Reference.End

    for footnote, orcid in orcid_items:
        log.warning("author orcid: %r", orcid)
        insert_orcid_icon(doc, footnote, orcid)

    for footnote in created:
        apply_footnote_direction(footnote, english)

def fill_document(doc, info):
    """info: ArticleInfo. بعد از جایگذاری سند ذخیره می‌شود."""
    set_content_control_text(doc, "TitleFa", info.title_fa)
    set_content_control_text(doc, "TitleEn", info.title_en)
    insert_authors(doc, "AuthorNamesFa", info.authors, english=False)
    insert_authors(doc, "AuthorNamesEn", info.authors, english=True)
    doc.Save()