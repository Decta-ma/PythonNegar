"""کارت «قطع ارتباط»: پایان کار برنامه با سند فعلی (بدون بستن Word)."""

from tkinter import messagebox

from ..shared.word_session import release_word
from ..registry import card

TAB = "مدیریت سند"


def _doc_name(doc):
    try:
        return doc.Name
    except Exception:
        return None  # Word بسته شده یا ارتباط مرده است


def _try_save(doc):
    try:
        doc.Save()
    except Exception:
        pass  # فقط‌خواندنی یا Word بسته؛ قطع ارتباط نباید به‌خاطر این متوقف شود


@card(TAB, "قطع ارتباط", "پایان کار با سند", order=25)
def disconnect_doc(app):
    engine = app.engine

    if engine.doc is None:
        app.update_status("وضعیت: سندی متصل نیست", is_connected=False)
        messagebox.showinfo("قطع ارتباط", "الان به سندی متصل نیستید.", parent=app)
        return

    name = _doc_name(engine.doc)
    if name:  # فقط اگر Word هنوز زنده است ذخیره کن
        _try_save(engine.doc)

    release_word(engine)  # engine.word و engine.doc را None می‌کند
    app.update_status("وضعیت: سندی متصل نیست", is_connected=False)
    app.refresh_document_controls()

    if name:
        text = f"ارتباط با سند «{name}» قطع شد.\nسند ذخیره شد و Word باز می‌ماند."
    else:
        text = "ارتباط قطع شد (Word یا سند دیگر در دسترس نبود)."
    messagebox.showinfo("قطع ارتباط", text, parent=app)