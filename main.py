"""نقطهٔ ورود برنامه: python main.py"""

import ctypes
import os
import sys
from pathlib import Path

# --------------------------------------------------
# تنظیم DPI ویندوز؛ قبل از بارگذاری Tkinter
# --------------------------------------------------

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def _setup_logging():
    """در نسخهٔ exe بدون کنسول، خروجی‌ها در فایل لاگ نوشته می‌شوند."""

    if sys.stdout is not None and sys.stderr is not None:
        return

    folder = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "PyNegar"
    folder.mkdir(parents=True, exist_ok=True)

    stream = open(
        folder / "app.log",
        "w",
        encoding="utf-8",
        buffering=1,
    )

    sys.stdout = sys.stderr = stream


def main():
    _setup_logging()

    import pythoncom
    from app.ui import LuxuryWordAssistant

    app = LuxuryWordAssistant()

    def pump_com_events():
        try:
            pythoncom.PumpWaitingMessages()
            app.after(100, pump_com_events)
        except Exception:
            # پنجره بسته شده؛ حلقه متوقف می‌شود و خطایی نشان داده نمی‌شود
            pass

    pump_com_events()
    app.mainloop()

if __name__ == "__main__":
    main()
