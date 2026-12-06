"""نقطهٔ ورود برنامه: python main.py"""

import os
import sys
from pathlib import Path


def _setup_logging():
    """در نسخهٔ exe بدون کنسول، خروجی‌ها در فایل لاگ نوشته می‌شوند."""
    if sys.stdout is not None and sys.stderr is not None:
        return
    folder = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "PyNegar"
    folder.mkdir(parents=True, exist_ok=True)
    stream = open(folder / "app.log", "w", encoding="utf-8", buffering=1)
    sys.stdout = sys.stderr = stream


def main():
    _setup_logging()
    # import بعد از لاگ، تا خطاهای زمان بارگذاری هم ثبت شوند
    from app.ui import LuxuryWordAssistant

    app = LuxuryWordAssistant()
    app.mainloop()


if __name__ == "__main__":
    main()