
import csv
from pathlib import Path


NAHJ_DIR = Path(__file__).resolve().parent.parent / "csv" / "NahjBalagheFiles"

FILES = {
    "حکمت‌ها": NAHJ_DIR / "Hekmat.csv",
    "خطبه‌ها": NAHJ_DIR / "Khotbeh.csv",
    "نامه‌ها": NAHJ_DIR / "Nameh.csv",
}


def iter_items(category):
    path = FILES.get(category)

    if path is None:
        raise ValueError("نوع متن نامعتبر است.")

    if not path.is_file():
        raise FileNotFoundError(f"فایل پیدا نشد:\n{path}")

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError(f"فایل خالی است:\n{path}")

        reader.fieldnames = [
            (name or "").strip().replace("\ufeff", "")
            for name in reader.fieldnames
        ]

        for row in reader:
            row = {
                (key or "").strip(): (value or "").strip()
                for key, value in row.items()
            }

            text = row.get("Text", "")

            if not text:
                continue

            try:
                number = int(row.get("Number", "0"))
            except ValueError:
                number = 0

            yield {
                "number": number,
                "text": text,
                "caption": row.get("Caption", ""),
            }
