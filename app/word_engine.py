"""هستهٔ ارتباط با مایکروسافت ورد: تمام متدهای WordEngine."""

import logging
import shutil
import json
import uuid
from pathlib import Path

import pywintypes
import win32com.client

log = logging.getLogger(__name__)

try:  # اجرا به‌صورت پکیج
    from .config import (
        WD_EXPORT_OPTIMIZE_PRINT,
        WD_EXPORT_PDF,
        VARIABLE_NAME,
        WD_COLOR_RED,
        WD_FIND_CONTINUE,
        WD_DOCX,
        WD_REPLACE_ALL,
    )
    from .security import build_token, get_device_guid, verify_token
    from .document_export import ensure_extension, is_same_file
    from .document_update import build_update_summary
    from .undo import undo_group

except ImportError:  # اجرا به‌صورت اسکریپت مستقل
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from app.config import (
        WD_EXPORT_OPTIMIZE_PRINT,
        WD_EXPORT_PDF,
        VARIABLE_NAME,
        WD_COLOR_RED,
        WD_FIND_CONTINUE,
        WD_DOCX,
        WD_REPLACE_ALL,
    )
    from app.security import build_token, get_device_guid, verify_token
    from app.document_export import ensure_extension, is_same_file
    from app.document_update import build_update_summary
    from app.undo import undo_group

class GuideEvents:
    """وقتی نشانگر وارد یک راهنما می‌شود، راهنما با کادرش پاک می‌شود."""

    def ContentControlOnEnter(self, ContentControl):
        try:
            if str(ContentControl.Tag).startswith("G_"):
                ContentControl.Delete(DeleteContents=True)
        except Exception:
            pass


def _is_alive(word):
    """True اگر ارتباط با این نمونهٔ Word هنوز برقرار باشد."""
    try:
        word.Documents.Count
        return True
    except Exception:
        return False


class WordEngine:
    """رانندهٔ COM ورد همراه با سیستم امضای اسناد (مطابق home-(2).py)."""

    def __init__(self):
        self.word = None
        self.doc = None
        self._opened_by_app = None
        self._events = None
        self._event_word = None


    def open_document(self, file_path: str):
        """فایل را در همان نمونهٔ Word باز می‌کند و سند قبلی را که برنامه باز کرده می‌بندد."""
        path = Path(file_path).resolve()
        target = str(path).lower()
        word = self.get_word_app(start_if_missing=True)

        # بستن سند قبلی؛ اگر تغییرات ذخیره‌نشده داشت، بسته نمی‌شود
        previous = self._opened_by_app
        self._opened_by_app = None
        if previous is not None:
            try:
                if previous.FullName.lower() != target:
                    if not previous.Saved:
                        raise RuntimeError(
                            "سند قبلی تغییرات ذخیره‌نشده دارد.\n"
                            "ابتدا آن را ذخیره کنید، سپس دوباره تلاش کنید."
                        )
                    previous.Close(SaveChanges=0)
            except pywintypes.com_error:
                pass  # سند قبلی از قبل بسته شده است

        # اگر همین فایل از قبل باز است، فقط فعالش می‌کنیم
        doc = None
        for index in range(1, word.Documents.Count + 1):
            candidate = word.Documents(index)
            if candidate.FullName.lower() == target:
                doc = candidate
                break

        if doc is None:
            doc = word.Documents.Open(
                FileName=str(path),
                ReadOnly=False,
                AddToRecentFiles=False,
            )

        doc.Activate()
        self.doc = doc
        self._opened_by_app = doc
        return doc


    def get_word_app(self, start_if_missing=False):
        """اتصال به نمونهٔ سالم Word، یا اجرای نمونهٔ جدید."""
        if self.word is not None and _is_alive(self.word):
            return self.word
        self.word = None
        self.doc = None

        try:
            word = win32com.client.GetActiveObject("Word.Application")
            if not _is_alive(word):
                word = None  # نمونهٔ مرده؛ نادیده گرفته می‌شود
        except pywintypes.com_error:
            word = None

        if word is None:
            if not start_if_missing:
                raise RuntimeError("هیچ برنامهٔ Word فعالی یافت نشد!") from None
            word = win32com.client.DispatchEx("Word.Application")

        if self._event_word is not word:
            self._events = win32com.client.WithEvents(word, GuideEvents)
            self._event_word = word

        word.Visible = True
        self.word = word
        return word

    # ---------------------------------------------------------------- امضا
    def set_doc_signature(self, doc, file_name: str, doc_id: str = None):
        """تولید و ثبت امضای وابسته به نام فایل و شناسهٔ سیستم."""
        payload = {
            "doc_id": doc_id or uuid.uuid4().hex,
            "file_name": file_name,
            "device_id": get_device_guid(),
        }
        raw = build_token(payload)

        # اگر از قبل متغیر وجود داشت آپدیت شود، وگرنه اضافه شود
        try:
            doc.Variables(VARIABLE_NAME).Value = raw
        except pywintypes.com_error:
            doc.Variables.Add(Name=VARIABLE_NAME, Value=raw)

        return payload["doc_id"]

    def create_new_signed_doc(self, file_path: str, template_path=None):
        """ساخت سند جدید امضاشده و ذخیره با فرمت DOCX."""
        path = Path(file_path)
        if path.suffix.lower() != ".docx":
            path = path.with_suffix(".docx")
        if path.exists():
            raise RuntimeError("فایلی با این نام از قبل وجود دارد.")

        word = self.get_word_app(start_if_missing=True)
        if template_path:
            template_path = Path(template_path)
            doc = word.Documents.Add(Template=str(template_path), NewTemplate=False)
        else:
            doc = word.Documents.Add()

        try:
            self.set_doc_signature(doc, path.name)
            doc.SaveAs2(FileName=str(path), FileFormat=WD_DOCX)
        except Exception:
            doc.Close(SaveChanges=0)
            raise

        self.doc = doc
        return doc.Name

    def verify_document(self, doc):
        """اعتبارسنجی کامل سند: امضا، دستگاه و تطابق نام فایل."""
        try:
            raw = doc.Variables(VARIABLE_NAME).Value
            record = json.loads(raw)
            payload = verify_token(record)

            # ۳. تطابق دقیق نام فایل (جلوگیری از Rename دستی یا کپی با نام دیگر)
            current_name = doc.Name
            licensed_name = payload.get("file_name", "")
            if current_name.lower() != licensed_name.lower():
                raise RuntimeError(
                    f"نام این فایل تغییر کرده یا کپی شده است!\n"
                    f"نام اصلی مجاز: {licensed_name}\n"
                    f"نام فایل فعلی: {current_name}\n\n"
                    f"برای تغییر نام، فقط از دکمه «تغییر نام رسمی سند» در برنامه استفاده کنید."
                )
            return payload

        except RuntimeError:
            raise
        except (pywintypes.com_error, KeyError, ValueError, TypeError) as exc:
            raise RuntimeError("این سند فاقد امضای معتبر این نرم‌افزار است.") from exc

    def connect_to_active(self):
        try:
            word = self.get_word_app(start_if_missing=False)
            if word.Documents.Count == 0:
                raise RuntimeError("هیچ فایلی در ورد باز نیست.")

            doc = word.ActiveDocument
            self.verify_document(doc)
            self.doc = doc
            return doc.Name
        except pywintypes.com_error as exc:
            raise RuntimeError(
                "ارتباط با Word برقرار نشد؛ از باز بودن Word و سند مطمئن شوید."
            ) from exc

    def write_content_controls(self, values):
        """values: {tag: متن}. کنترل‌های موجود نوشته می‌شوند.

        خروجی: لیست تگ‌هایی که در سند پیدا نشدند (برای گزارش به کاربر).
        """
        if self.doc is None:
            raise RuntimeError("سندی به Word متصل نیست.")

        wanted = set(values)
        controls = [cc for cc in self.doc.ContentControls if cc.Tag in wanted]
        found = set()
        for cc in controls:
            tag = cc.Tag
            cc.Range.Text = values[tag]
            found.add(tag)

        return sorted(wanted - found)

    def ensure_ready(self):
        """اطمینان از آماده‌بودن همان سند متصل‌شده و غیرفقط‌خواندنی بودن آن."""
        if not self.doc:
            raise RuntimeError("ابتدا به سند متصل شوید یا سند جدید بسازید.")
        try:
            word = self.get_word_app(start_if_missing=False)
            if self.doc is None:  # get_word_app نمونهٔ مرده را دور ریخته است
                raise RuntimeError("ارتباط با Word قطع شده است؛ دوباره متصل شوید.")
            if word.ActiveDocument.FullName != self.doc.FullName:
                raise RuntimeError("سند فعال در ورد تغییر کرده است؛ دوباره متصل شوید.")
            if self.doc.ReadOnly:
                raise RuntimeError("سند در حالت فقط‌خواندنی (Read-Only) است.")
        except pywintypes.com_error:
            self.word = None
            self.doc = None
            raise RuntimeError(
                "ارتباط با Word قطع شده است؛ دوباره متصل شوید."
            ) from None
        return self.doc

    # ---------------------------------------------------------------- خروجی
    def export_pdf(self, out_path: str) -> str:
        """خروجی PDF از سند متصل؛ سند اصلی تغییری نمی‌کند."""
        doc = self.ensure_ready()
        target = ensure_extension(out_path, "pdf")
        try:
            doc.ExportAsFixedFormat(
                OutputFileName=str(target),
                ExportFormat=WD_EXPORT_PDF,
                OpenAfterExport=False,
                OptimizeFor=WD_EXPORT_OPTIMIZE_PRINT,
                DocStructureTags=True,
                BitmapMissingFonts=True,
            )
        except pywintypes.com_error as exc:
            raise RuntimeError(
                "ساخت PDF انجام نشد.\n"
                "مسیر را بررسی کنید و مطمئن شوید فایل در برنامهٔ دیگری باز نیست."
            ) from exc
        return str(target)

    def export_docx_copy(self, out_path: str) -> str:
        """کپی DOCX از سند متصل؛ سند باز و امضایش دست‌نخورده می‌ماند."""
        doc = self.ensure_ready()
        source = Path(doc.FullName)
        target = ensure_extension(out_path, "docx")

        if is_same_file(str(target), str(source)):
            raise RuntimeError("مسیر خروجی نمی‌تواند همان سند فعلی باشد.")

        try:
            doc.Save()  # آخرین تغییرات روی دیسک باشد
        except pywintypes.com_error as exc:
            raise RuntimeError("ذخیرهٔ سند پیش از خروجی انجام نشد.") from exc

        try:
            shutil.copy2(source, target)
        except OSError as exc:
            raise RuntimeError("کپی فایل خروجی انجام نشد؛ مسیر را بررسی کنید.") from exc
        return str(target)

    def rename_active_document(self, new_raw_name: str):
        """تغییر نام رسمی سند به همراه بازنویسی و به‌روزرسانی کلید امنیتی."""
        doc = self.ensure_ready()

        # پاکسازی و اعتبارسنجی نام جدید
        new_name = new_raw_name.strip()
        if not new_name:
            raise RuntimeError("نام فایل معتبر نیست.")
        if not new_name.lower().endswith(".docx"):
            new_name += ".docx"

        old_full_path = Path(doc.FullName)
        new_full_path = old_full_path.parent / new_name

        if old_full_path.name.lower() == new_name.lower():
            raise RuntimeError("نام جدید با نام فعلی فایل یکسان است.")

        if new_full_path.exists():
            raise RuntimeError("فایلی با این نام در این مسیر از قبل وجود دارد.")

        # استخراج doc_id قبلی برای تداوم سابقهٔ سند
        raw = doc.Variables(VARIABLE_NAME).Value
        record = json.loads(raw)
        doc_id = record["payload"].get("doc_id")

        # ثبت امضای جدید منطبق بر نام فایل جدید
        self.set_doc_signature(doc, file_name=new_name, doc_id=doc_id)

        # ذخیره سند تحت نام جدید
        try:
            doc.SaveAs2(FileName=str(new_full_path), FileFormat=WD_DOCX)
        except pywintypes.com_error as exc:
            try:
                self.set_doc_signature(doc, file_name=old_full_path.name, doc_id=doc_id)
            except pywintypes.com_error:
                pass
            raise RuntimeError(
                "ذخیرهٔ سند با نام جدید انجام نشد.\n"
                "مسیر سند را بررسی کنید (ممکن است فقط‌خواندنی یا قفل باشد)."
            ) from exc

        # حذف فایل قدیمی تا نسخهٔ کپی نماند
        try:
            if old_full_path.exists():
                old_full_path.unlink()
        except OSError:
            pass  # اگر فایل توسط پروسه‌ای قفل بود نادیده گرفته می‌شود

        return doc.Name

    # ---------------------------------------------------------------- بروزرسانی
    def update_document(self) -> str:
        """بروزرسانی فیلدها، فهرست‌ها و نمایه‌های سند با یک مرحلهٔ Undo."""
        doc = self.ensure_ready()
        word = self.word

        try:
            with undo_group(word, "بروزرسانی فهرست و جداول", freeze_screen=True):
                previous = word.Selection.Range

                failed_field = doc.Fields.Update()  # ۰ یعنی همه موفق بودند

                try:  # صفحه‌بندی دوباره تا شمارهٔ صفحهٔ فهرست‌ها درست شود
                    doc.PrintPreview()
                    doc.ClosePrintPreview()
                except pywintypes.com_error:
                    log.warning("PrintPreview انجام نشد", exc_info=True)

                counts = {}
                for name in ("TablesOfContents", "TablesOfFigures", "Indexes"):
                    collection = getattr(doc, name)
                    counts[name] = collection.Count
                    for i in range(1, counts[name] + 1):
                        collection.Item(i).Update()

                try:  # برگرداندن مکان‌نما
                    previous.Select()
                    word.ActiveWindow.ScrollIntoView(previous)
                except pywintypes.com_error:
                    log.warning("برگرداندن مکان‌نما انجام نشد", exc_info=True)

                fields = doc.Fields.Count
        except pywintypes.com_error as exc:
            raise RuntimeError(
                "بروزرسانی سند انجام نشد؛ ارتباط با Word را بررسی کنید."
            ) from exc

        return build_update_summary(
            fields=fields,
            tocs=counts["TablesOfContents"],
            figures=counts["TablesOfFigures"],
            indexes=counts["Indexes"],
            failed_field=failed_field,
        )

    # ---------------------------------------------------------------- عملیات متنی
    def set_selection_red(self):
        """قرمز کردن متن انتخاب‌شده و ذخیرهٔ سند."""
        doc = self.ensure_ready()
        sel = self.word.Selection
        if sel.Range.Start == sel.Range.End:
            raise RuntimeError("لطفاً ابتدا متنی را در سند انتخاب کنید.")
        sel.Range.Font.Color = WD_COLOR_RED
        doc.Save()
        return "متن انتخاب‌شده به رنگ قرمز درآمد و ذخیره شد."

    def fix_extra_spaces(self):
        """حذف فاصله‌های اضافه و تکراری (اسپیس معمولی و نشکن) و ذخیرهٔ سند."""
        doc = self.ensure_ready()
        changed = False

        # الگوهای فاصله‌های اضافه (اسپیس معمولی و اسپیس‌های نشکن)
        patterns_to_fix = [
            ("  ", " "),
            ("\u00a0\u00a0", " "),
            (" \u00a0", " "),
            ("\u00a0 ", " "),
        ]

        for target, replacement in patterns_to_fix:
            for _ in range(15):
                rng = doc.Content
                finder = rng.Find
                finder.ClearFormatting()
                finder.Replacement.ClearFormatting()

                found = finder.Execute(
                    FindText=target,
                    MatchCase=False,
                    MatchWholeWord=False,
                    MatchWildcards=False,
                    Forward=True,
                    Wrap=WD_FIND_CONTINUE,
                    Format=False,
                    ReplaceWith=replacement,
                    Replace=WD_REPLACE_ALL,
                )
                if not found:
                    break
                changed = True

        if changed:
            doc.Save()
            return "تمام فاصله‌های اضافه و تکراری با موفقیت اصلاح و ذخیره شدند."
        return "هیچ فاصلهٔ اضافه‌ای در متن پیدا نشد."

        # ---------------------------------------------------------------- استناددهی

    def get_citation_sources(self):
        """دریافت منابع موجود در لیست منابع فعلی سند."""

        doc = self.ensure_ready()

        sources = doc.Bibliography.Sources
        result = []

        for i in range(1, sources.Count + 1):
            source = sources.Item(i)

            result.append(
                {
                    "tag": source.Tag,
                    "title": self._get_source_field(source, "Title"),
                    "author": self._get_source_field(source, "Author"),
                    "year": self._get_source_field(source, "Year"),
                    "type": self._get_source_field(source, "SourceType"),
                }
            )

        return result

    @staticmethod
    def _get_source_field(source, field_name):
        """دریافت امن مقدار یک فیلد از منبع Word."""

        try:
            value = source.Field(field_name)
            return str(value or "").strip()
        except Exception:
            return ""

    def set_bibliography_style(self, style_name: str):
        """تغییر سبک ارجاع‌دهی سند فعال."""

        doc = self.ensure_ready()

        if not style_name:
            raise RuntimeError("سبک ارجاع‌دهی مشخص نشده است.")

        try:
            # اعمال سبک روی سند فعال
            doc.Bibliography.BibliographyStyle = style_name

            # به‌روزرسانی ارجاع‌ها و فیلدهای سند
            doc.Fields.Update()

            # ذخیره تغییرات
            doc.Save()

        except pywintypes.com_error as exc:
            raise RuntimeError(
                f"تغییر سبک ارجاع‌دهی به «{style_name}» انجام نشد. "
                "ممکن است این سبک در Word نصب نباشد."
            ) from exc

        return True

    def insert_citation(self, source_tag: str, parenthesized: bool = True):
        """درج Citation واقعی Word در محل فعلی Cursor."""

        doc = self.ensure_ready()

        if not source_tag:
            raise RuntimeError("منبعی برای درج انتخاب نشده است.")

        selection = self.word.Selection
        range_ = selection.Range.Duplicate

        # قرار دادن محل درج در انتهای Selection
        range_.Collapse(0)

        # درج فیلد واقعی Citation در Word
        field = range_.Fields.Add(
            Range=range_,
            Type=96,  # wdFieldCitation
            Text=source_tag,
        )

        # انتقال Cursor به انتهای ارجاع
        end_position = field.Result.End

        selection.SetRange(
            Start=end_position,
            End=end_position,
        )

        doc.Save()

        return True
