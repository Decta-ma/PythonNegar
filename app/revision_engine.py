
"""موتور بررسی و تأیید پیشنهادهای ویراستاری در Word."""

try:
    from .replace_engine import (
        ReplaceReport,
        _find_args,
    )
    from .ui_components.revision_dialog import RevisionDialog

except ImportError:
    from app.replace_engine import (
        ReplaceReport,
        _find_args,
    )
    from app.ui_components.revision_dialog import RevisionDialog


WD_FIND_STOP = 0

MAX_PER_RULE = 5_000


def _word_length(text):
    """محاسبه طول متن بر اساس واحدهای UTF-16 مورد استفاده Word."""

    return len(text.encode("utf-16-le")) // 2


def _find_next(search_range, rule, start, end):
    """پیدا کردن مورد بعدی یک قاعده در محدوده مشخص."""

    rng = search_range.Duplicate

    rng.Start = start
    rng.End = end

    rng.Find.ClearFormatting()

    found = rng.Find.Execute(
        **_find_args(rule)
    )

    if not found:
        return None

    return rng


def _replace_match(match_range, replacement):
    """جایگزینی فقط همان مورد پیدا شده."""

    start = match_range.Start
    old_end = match_range.End

    old_length = old_end - start
    new_length = _word_length(replacement)

    match_range.Text = replacement

    delta = new_length - old_length

    return start, delta, new_length



def _is_locked(rng):
    """آیا این محدوده داخل یک کنترل قفل‌شده است؟"""
    try:
        cc = rng.ParentContentControl
        if cc is not None and (cc.LockContents or cc.LockContentControl):
            return True
    except Exception:
        pass
    return False


def review_rules(
    engine,
    rules,
    parent,
    undo_name="ویراستاری",
    progress=None,
    save=True,
    target_range=None,
    target_ranges=None,
):
    """
    بررسی قواعد به‌صورت تعاملی.

    کاربر می‌تواند هر پیشنهاد را جداگانه تأیید یا رد کند،
    یا تمام پیشنهادهای باقی‌مانده را یکجا تأیید یا رد کند.
    """

    doc = engine.ensure_ready()
    word = engine.word

    report = ReplaceReport()

    total_rules = len(rules)

    if total_rules == 0:
        return report

    # ------------------------------------------------------------
    # ساخت فهرست محدوده‌های مورد بررسی
    # ------------------------------------------------------------

    ranges = []

    if target_range is not None:
        ranges.append(target_range)

    if target_ranges:
        ranges.extend(target_ranges)

    if not ranges:
        ranges = [doc.Content.Duplicate]

    # ------------------------------------------------------------
    # آماده‌سازی پنجره
    # ------------------------------------------------------------

    dialog = RevisionDialog(parent)

    undo = None
    old_updating = None

    accepted_all = False
    rejected_all = False

    suggestion_index = 0

    current = None

    try:
        # یک مرحله Undo برای تمام اصلاحات
        try:
            undo = word.UndoRecord
            undo.StartCustomRecord(undo_name)
        except Exception:
            undo = None

        # غیرفعال کردن به‌روزرسانی تصویری Word
        try:
            old_updating = word.ScreenUpdating
            word.ScreenUpdating = False
        except Exception:
            old_updating = None

        # --------------------------------------------------------
        # اجرای قواعد به ترتیب CSV
        # --------------------------------------------------------

        for rule_index, rule in enumerate(rules, start=1):

            current = rule
            accepted_count = 0

            # بررسی تمام محدوده‌های مربوط به این قاعده
            for original_range in ranges:

                if rejected_all:
                    break

                search_range = original_range.Duplicate

                cursor = search_range.Start
                end_position = search_range.End

                processed = 0

                # جست‌وجوی موردبه‌مورد
                last_cursor = -1
                while processed < MAX_PER_RULE:

                    if rejected_all:
                        break

                    if cursor >= end_position:
                        break

                    match_range = _find_next(
                        search_range,
                        rule,
                        cursor,
                        end_position,
                    )

                    if match_range is None:
                        break

                    # مورد خالی یا حلقه‌ای که جلو نمی‌رود را رد می‌کنیم
                    if match_range.End <= match_range.Start or cursor <= last_cursor:
                        cursor = max(match_range.Start, last_cursor) + 1
                        last_cursor = cursor
                        continue

                    last_cursor = cursor


                    processed += 1
                    print(f"[ویراستاری] قاعده={rule_index} مورد={processed} شروع={cursor} پایان={end_position}", flush=True)
                    suggestion_index += 1

                    original_text = match_range.Text

                    # بخش قفل‌شده را بدون پرسیدن رد می‌کنیم
                    if _is_locked(match_range):
                        cursor = match_range.End
                        continue

                    # ------------------------------------------------
                    # تصمیم کاربر
                    # ------------------------------------------------

                    if accepted_all:
                        choice = "accept"

                    else:
                        choice = dialog.ask(
                            original=original_text,
                            replacement=rule.replace,
                            current=suggestion_index,
                            total=0,
                        )

                    # ------------------------------------------------
                    # تأیید پیشنهاد
                    # ------------------------------------------------

                    if choice == "accept_all":
                        accepted_all = True
                    
                    if choice == "accept":

                        old_end = match_range.End

                        try:
                            start, delta, new_length = _replace_match(
                                match_range,
                                rule.replace,
                            )
                        except Exception:
                            # Word اجازهٔ تغییر این بخش را نداد؛ از آن رد می‌شویم
                            cursor = old_end
                            continue

                        accepted_count += 1
                        report.total += 1

                        # تنظیم محدوده پس از تغییر طول متن
                        end_position += delta

                        # ادامهٔ جست‌وجو بعد از متن جایگزین‌شده
                        cursor = start + new_length
                    
                    # ------------------------------------------------
                    # رد پیشنهاد
                    # ------------------------------------------------

                    elif choice == "reject":

                        # متن بدون تغییر باقی می‌ماند.
                        cursor = match_range.End

                    # ------------------------------------------------
                    # رد تمام پیشنهادهای باقی‌مانده
                    # ------------------------------------------------

                    elif choice == "reject_all":
                        rejected_all = True
                        break

                    else:
                        rejected_all = True
                        break

            # ثبت تعداد اصلاحات پذیرفته‌شده
            if accepted_count:
                report.details.append(
                    (rule, accepted_count)
                )

            report.rules_run = rule_index

            if progress:
                progress(
                    rule_index,
                    total_rules,
                )

            if rejected_all:
                break

        # --------------------------------------------------------
        # ذخیره سند
        # --------------------------------------------------------

        if report.total > 0 and save:
            doc.Save()

    except Exception as exc:

        where = (
            f"«{current.search.strip()}»"
            if current is not None
            else ""
        )

        raise RuntimeError(
            f"خطا هنگام بررسی قاعده {where}:\n{exc}"
        ) from exc

    finally:

        # بستن پنجره پیشنهادها
        dialog.close()

        # بازگرداندن وضعیت تصویری Word
        if old_updating is not None:
            try:
                word.ScreenUpdating = old_updating
            except Exception:
                pass

        # پایان مرحله Undo
        if undo is not None:
            try:
                undo.EndCustomRecord()
            except Exception:
                pass

    return report
