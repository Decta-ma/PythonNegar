
import logging
from pathlib import Path


LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_FILE = LOG_DIR / "python_negar.log"

LOG_DIR.mkdir(parents=True, exist_ok=True)

logger = logging.getLogger("PythonNegar")
logger.setLevel(logging.ERROR)
logger.propagate = False

if not logger.handlers:
    handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8",
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    handler.setFormatter(formatter)
    logger.addHandler(handler)


def log_exception(context, error):
    """ثبت خطا همراه با جزئیات کامل Traceback."""

    logger.error(
        context,
        exc_info=(
            type(error),
            error,
            error.__traceback__,
        ),
    )
