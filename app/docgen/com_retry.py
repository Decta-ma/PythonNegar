# -*- coding: utf-8 -*-
"""تلاش دوباره برای خطای «Call was rejected by callee» در Word.

وقتی Word مشغول است (مثلاً صفحه‌بندی)، یک فراخوانی COM را رد می‌کند. رد شدن یعنی
فراخوانی اجرا نشده؛ پس تلاش دوباره همان فراخوانی ایمن است و چیزی دوبار انجام نمی‌شود.
"""

import time

from app.create_doc.word_builder import WordDocumentBuilder

# RPC_E_CALL_REJECTED  و  RPC_E_SERVERCALL_RETRYLATER
BUSY_CODES = (-2147418111, -2147417846)


def _code(exc):
    code = getattr(exc, "hresult", None)
    if code is None and getattr(exc, "args", None):
        code = exc.args[0]
    return code


def retry(func, attempts=12, delay=0.4):
    """func را اجرا می‌کند؛ اگر Word رد کرد چند بار با مکث دوباره تلاش می‌کند."""
    for attempt in range(attempts):
        try:
            return func()
        except Exception as exc:
            if _code(exc) not in BUSY_CODES or attempt == attempts - 1:
                raise
            time.sleep(min(delay * (attempt + 1), 3.0))


class RetryingBuilder(WordDocumentBuilder):
    """WordDocumentBuilder که add_paragraph آن در برابر مشغول بودن Word مقاوم است.

    کد یزد قدیمی دست‌نخورده می‌ماند؛ فقط ازادنگار از این کلاس استفاده می‌کند.
    """

    def add_paragraph(self, text="", font_name="B Nazanin", font_size=14,
                      bold=False, alignment=2, rtl=True):
        doc = self.document

        if retry(lambda: doc.Paragraphs.Last.Range.Text) not in ("\r", ""):
            retry(lambda: doc.Content.InsertParagraphAfter())

        paragraph = retry(lambda: doc.Paragraphs.Last)
        retry(lambda: setattr(paragraph, "Style", doc.Styles(-1)))

        start = retry(lambda: paragraph.Range.Start)
        retry(lambda: paragraph.Range.InsertBefore(text))
        self.last_text_range = (start, start + len(text))

        paragraph = retry(lambda: doc.Paragraphs.Last)
        retry(lambda: setattr(paragraph, "Alignment", alignment))
        retry(lambda: setattr(paragraph.Format, "ReadingOrder", 1 if rtl else 0))

        font = retry(lambda: paragraph.Range.Font)
        retry(lambda: setattr(font, "Name", font_name))
        retry(lambda: setattr(font, "NameAscii", "Times New Roman"))
        retry(lambda: setattr(font, "NameBi", font_name))
        retry(lambda: setattr(font, "Size", font_size))
        retry(lambda: setattr(font, "SizeBi", font_size))
        retry(lambda: setattr(font, "Bold", bold))
        return paragraph
