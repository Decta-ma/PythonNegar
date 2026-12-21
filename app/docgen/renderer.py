"""موتور ساخت سند مشترک (یزد، آزاد، شیوانگار، ...).

ورودی: صفحه‌های JSON استخراج‌شده از قالب (base.load_page_specs)،
مقادیر فرم برای هر دانشگاه (UniversityConfig.build_values) و WordDocumentBuilder.

این ماژول خودش Word را باز نمی‌کند؛ بخش برنامه‌ریزی (plan_*) خالص است
و بدون Word قابل تست است. render_* فقط برای اجرا روی Word است.
"""

import os

# استایل‌های قالب (id در docx) به شناسه‌های داخلی Word
STYLE_IDS = {
    "Normal": -1,
    "Heading1": -2,
    "Heading2": -3,
    "Heading3": -4,
    "Title": -63,
    "BodyText": -67,
}

ALIGN_TO_WORD = {"left": 0, "center": 1, "right": 2, "justify": 3}
DEFAULT_FONT_SIZE = 12
DEFAULT_FONT = "B Nazanin"


def compose_paragraph(block, values, label_tags):
    """متن نهایی یک پاراگراف و بازه‌های تگ‌ها را برمی‌گرداند.

    برمی‌گرداند: (text, spans)
        text  رشتهٔ نهایی پاراگراف
        spans لیست (tag, start, end) برای ساختن Content Control
    قواعد:
        تگ داده با مقدار فرم جایگزین می‌شود (اگر مقدار خالی باشد، متن خالی).
        برچسب (label_tags) همان متن قالب را نگه می‌دارد.
        متن بدون تگ همان متن قالب است.
    """
    # 1) run های پشت‌سرهم با یک تگ را در یک گروه کنار هم بگذاریم
    groups = []   # [(tag, [متن run ها])]
    for run in block.get("runs", []):
        if run.get("type") != "text":
            continue
        tag = run.get("tag")
        text = run.get("text", "")
        if groups and groups[-1][0] == tag and tag is not None:
            groups[-1][1].append(text)
        else:
            groups.append((tag, [text]))

    # 2) هر گروه: فیلد داده = مقدار فرم (یک بار)، برچسب/بدون تگ = متن قالب
    parts = []
    spans = []
    position = 0
    for tag, texts in groups:
        if tag and tag not in label_tags:
            new_text = values.get(tag, "")
        else:
            new_text = "".join(texts)

        if not new_text:
            continue

        parts.append(new_text)
        if tag and tag not in label_tags:
            spans.append((tag, position, position + len(new_text)))
        position += len(new_text)

    return "".join(parts), spans


def first_text_run(block):
    """اولین متن پاراگراف، برای تعیین اندازه و ضخامت فونت."""
    for run in block.get("runs", []):
        if run.get("type") == "text":
            return run
    return {}


def plan_page(spec, values, label_tags):
    """فهرست عملیات یک صفحه را برمی‌گرداند (بدون Word).

    هر عملیات یک دیکشنری است:
        {"kind": "paragraph", "text": ..., "spans": [...], "align": ..., "rtl": ...,
         "size": ..., "bold": ..., "page_break_before": ...}
        {"kind": "image", "file": ...}
        {"kind": "unsupported", "reason": ...}   (جدول‌ها فعلاً)
    """
    ops = []
    for block in spec.get("blocks", []):
        if block.get("type") == "table":
            ops.append({"kind": "unsupported", "reason": "table"})
            continue

        if block.get("type") != "paragraph":
            continue

        # شکست صفحه (w:br type=page) که در قالب بین صفحه‌ها است
        if any(r.get("type") == "page_break" for r in block.get("runs", [])):
            ops.append({"kind": "page_break"})

        # فیلد (مثلاً فهرست مطالب): دستور کامل را یکجا می‌سازیم
        fields = [r for r in block.get("runs", []) if r.get("type") == "field"]
        if fields:
            ops.append({
                "kind": "field",
                "instr": "".join(f.get("instr", "") for f in fields),
            })
            continue

        images = [r for r in block.get("runs", []) if r.get("type") == "image"]
        text, spans = compose_paragraph(block, values, label_tags)
        if not text and not images:
            continue

        if images and not text:
            for image in images:
                ops.append({"kind": "image", "file": image.get("file")})
            continue

        first = first_text_run(block)
        ops.append({
            "kind": "paragraph",
            "text": text,
            "spans": spans,
            "align": ALIGN_TO_WORD.get(block.get("align", "right"), 2),
            "rtl": bool(block.get("rtl", True)),
            "size": first.get("size", DEFAULT_FONT_SIZE),
            "bold": bool(first.get("bold", False)),
            "font": first.get("font", DEFAULT_FONT),
            "page_break_before": bool(block.get("page_break_before", False)),
            "style": block.get("style"),
        })
    return ops


def _add_logo_paragraph(builder, path):
    """لوگو را در پاراگراف تازه‌ی خودش می‌گذارد (نه داخل پاراگراف قبلی)."""
    doc = builder.document
    if doc.Paragraphs.Last.Range.Text not in ("\r", ""):
        doc.Content.InsertParagraphAfter()
    paragraph = doc.Paragraphs.Last
    paragraph.Style = doc.Styles(-1)
    paragraph.Alignment = 1
    shape = doc.InlineShapes.AddPicture(
        os.path.abspath(path), False, True, paragraph.Range
    )
    shape.LockAspectRatio = True
    shape.Height = 79.37  # 2.8 cm
    return paragraph


def render_page(builder, ops, media_dir, page_id=""):
    """عملیات را روی WordDocumentBuilder اجرا می‌کند و خطاهای کنترل‌ها را برمی‌گرداند.

    کنترل‌ها از آخر پاراگراف به اول ساخته می‌شوند، چون هر کنترل موقعیت متن
    بعد از خودش را جابه‌جا می‌کند. اگر ساخت یک کنترل شکست بخورد، فقط همان
    کنترل رد می‌شود و بقیهٔ سند ساخته می‌شود؛ مشخصات آن در ترمینال چاپ و
    در فهرست خطاها برگردانده می‌شود.
    """
    failures = []
    pending_break = False   # شکست صفحه‌ای که باید روی پاراگراف بعدی اعمال شود

    for op in ops:
        if op["kind"] == "unsupported":
            continue

        # شکست صفحه به‌صورت «شروع پاراگراف بعد روی صفحه‌ی جدید» اعمال می‌شود.
        # (InsertBreak در انتهای سند به‌خاطر Content Control ها خطا می‌دهد.)
        if op["kind"] == "page_break":
            pending_break = True
            continue

        if op["kind"] == "field":
            if pending_break:
                builder.document.Paragraphs.Last.Format.PageBreakBefore = True
                pending_break = False
            doc = builder.document
            # فیلد باید در پاراگراف جدا و خالی بنشیند، نه داخل پاراگراف قبلی
            if doc.Paragraphs.Last.Range.Text not in ("\r", ""):
                doc.Content.InsertParagraphAfter()
            doc.Paragraphs.Last.Style = doc.Styles(-1)
            end = doc.Content.End - 1
            builder.document.Fields.Add(
                builder.document.Range(end, end), -1, op["instr"].strip(), False
            )
            builder.document.Content.InsertParagraphAfter()
            continue

        if op["kind"] == "image":
            path = os.path.join(media_dir, op["file"])
            logo = _add_logo_paragraph(builder, path)
            if pending_break:
                logo.Format.PageBreakBefore = True
                pending_break = False
            continue

        paragraph = builder.add_paragraph(
            text=op["text"],
            font_name=DEFAULT_FONT,
            font_size=op["size"],
            bold=op["bold"],
            alignment=op["align"],
            rtl=op["rtl"],
        )
        # ترتیب مهم است: اول جهت، بعد تراز. وگرنه جهت از پاراگراف قبلی ارث می‌رسد
        # و Word هنگام تغییر جهت، تراز را برعکس می‌کند.
        paragraph.Format.ReadingOrder = 1 if op["rtl"] else 0
        paragraph.Alignment = op["align"]
        need_break = op["page_break_before"] or pending_break
        pending_break = False

        style_id = STYLE_IDS.get(op.get("style"))
        if style_id is not None:
            paragraph.Range.Style = builder.document.Styles(style_id)
            # اعمال استایل قالب‌بندی مستقیم را پاک می‌کند؛ دوباره می‌گذاریم
            paragraph.Format.ReadingOrder = 1 if op["rtl"] else 0
            paragraph.Alignment = op["align"]
            font = paragraph.Range.Font
            font.Name = DEFAULT_FONT
            font.NameAscii = "Times New Roman"
            font.NameBi = DEFAULT_FONT
            font.Size = op["size"]
            font.SizeBi = op["size"]
            font.Bold = op["bold"]

        # فونت خاص قالب (بسم‌الله): نام فونت باید روی همه نوع حروف، از جمله لاتین، بنشیند
        # (مثل add_bismillah در کد یزد)
        special_font = str(op.get("font", ""))
        if special_font.startswith("Besmellah"):
            font = paragraph.Range.Font
            font.Name = special_font
            font.NameAscii = special_font
            font.NameBi = special_font
            font.NameOther = special_font

        # اعمال استایل شکست صفحه را پاک می‌کند؛ پس بعد از استایل می‌گذاریم
        if need_break:
            paragraph.Format.PageBreakBefore = True

        start, _ = builder.last_text_range
        for tag, s, e in reversed(op["spans"]):
            expected = op["text"][s:e]
            try:
                cc_range = builder.document.Range(start + s, start + e)
                actual = cc_range.Text
                if actual != expected:
                    print("SPAN MISMATCH", page_id, tag,
                          "expected=%r actual=%r start=%d end=%d"
                          % (expected, actual, start + s, start + e))
                control = builder.document.ContentControls.Add(0, cc_range)
                control.Tag = tag
                control.Title = tag
            except Exception as exc:
                print("SPAN FAIL", page_id, tag,
                      "text=%r start=%d end=%d err=%s"
                      % (expected, start + s, start + e, exc))
                failures.append((page_id, tag, str(exc)))

    return failures


def render_document(builder, config, data, page_specs):
    """کل سند یک دانشگاه را از صفحه‌های JSON می‌سازد."""
    values = config.build_values(data)
    failures = []
    for spec in page_specs:
        ops = plan_page(spec, values, config.label_tags)
        failures += render_page(builder, ops, config.media_dir, spec["page_id"])
    return values, failures
