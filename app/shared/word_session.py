"""مدیریت نشست Word هنگام ساخت مقاله: آماده‌سازی، نمایش، آزادسازی."""

import csv
import gc
import subprocess
import pywintypes
import win32gui
import win32process

WORD_EXE = "WINWORD.EXE"
NO_WINDOW = 0x08000000  # CREATE_NO_WINDOW: پنجرهٔ cmd سیاه باز نشود


def _word_pids():
    """شناسهٔ همهٔ پروسه‌های WINWORD.EXE در حال اجرا."""
    result = subprocess.run(
        ["tasklist", "/FI", f"IMAGENAME eq {WORD_EXE}", "/FO", "CSV", "/NH"],
        capture_output=True, text=True, creationflags=NO_WINDOW,
    )
    pids = []
    for row in csv.reader(result.stdout.splitlines()):
        if len(row) > 1 and row[0].lower() == WORD_EXE.lower():
            pids.append(int(row[1]))
    return pids


def _pids_with_visible_window():
    """شناسهٔ پروسه‌هایی که دست‌کم یک پنجرهٔ قابل‌دیدن دارند."""
    found = set()

    def visit(hwnd, _):
        if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd):
            found.add(win32process.GetWindowThreadProcessId(hwnd)[1])
        return True

    win32gui.EnumWindows(visit, None)
    return found


def kill_orphan_word():
    """فقط Wordهای بدون هیچ پنجرهٔ دیدنی را می‌بندد؛ Word باز کاربر دست‌نخورده می‌ماند."""
    visible = _pids_with_visible_window()
    for pid in _word_pids():
        if pid not in visible:
            subprocess.run(
                ["taskkill", "/PID", str(pid), "/F"],
                capture_output=True, creationflags=NO_WINDOW,
            )


def prepare_word(engine):
    if engine.word is not None:
        try:
            engine.word.Documents.Count
            return              # Word is alive, keep it
        except Exception:
            pass
    engine.word = None
    engine.doc = None
    gc.collect()
    kill_orphan_word()


def show_word(engine):
    """Word را جلو بیاور تا کاربر سند ساخته‌شده را ببیند (خطایش ساخت را خراب نکند)."""
    try:
        engine.word.Visible = True
        engine.doc.Activate()
        engine.word.Activate()
    except Exception:
        pass


def release_word(engine):
    """ارتباط پایتون با Word را قطع کن (خود Word و سند باز می‌مانند)."""
    engine.word = None
    engine.doc = None
    gc.collect()

def close_current_document(engine):
    """سند فعلی را ذخیره و می‌بندد؛ خود Word و نمونهٔ آن باز می‌مانند."""
    doc = engine.doc
    if doc is None:
        return

    try:
        if not doc.Saved:
            doc.Save()
    except pywintypes.com_error:
        # سند قبلاً بسته شده است
        pass
    except Exception as exc:
        # اگر ذخیره نشد، سند را نمی‌بندیم تا تغییرات از بین نروند
        raise RuntimeError(
            f"ذخیرهٔ سند قبلی انجام نشد، سند باز می‌ماند:\n{exc}"
        ) from exc

    try:
        doc.Close(SaveChanges=0)
    except pywintypes.com_error:
        pass

    engine.doc = None
    engine._opened_by_app = None