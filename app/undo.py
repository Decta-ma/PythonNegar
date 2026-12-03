"""گروه‌بندی تغییرات Word در یک مرحلهٔ Undo (بدون وابستگی به pywin32)."""

from contextlib import contextmanager


@contextmanager
def undo_group(word, name: str, *, freeze_screen: bool = False):
    """همهٔ تغییرات داخل بلوک with با یک Ctrl+Z برگردانده می‌شود.

    freeze_screen=True: در طول کار ScreenUpdating خاموش می‌شود (سریع‌تر و بدون
    پرش صفحه) و در هر حالت، حتی با خطا، دوباره روشن می‌شود.
    """
    if freeze_screen:
        word.ScreenUpdating = False
    try:
        word.UndoRecord.StartCustomRecord(name)
        try:
            yield
        finally:
            word.UndoRecord.EndCustomRecord()
    finally:
        if freeze_screen:
            word.ScreenUpdating = True