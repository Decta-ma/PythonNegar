
import csv
from pathlib import Path


CSV_PATH = Path(__file__).resolve().parent.parent / "csv" / "Dedicate.csv"


def _load_data():
    if not CSV_PATH.is_file():
        raise FileNotFoundError(
            f"فایل Dedicate.csv پیدا نشد:\n{CSV_PATH}"
        )

    for encoding in ("utf-8-sig", "cp1256"):
        try:
            with CSV_PATH.open(
                "r",
                encoding=encoding,
                newline="",
            ) as file:
                reader = csv.DictReader(file)

                if not reader.fieldnames:
                    raise ValueError("فایل Dedicate.csv خالی است.")

                reader.fieldnames = [
                    (name or "").strip().replace("\ufeff", "")
                    for name in reader.fieldnames
                ]

                required = {"Category", "Dedicate"}

                if not required.issubset(set(reader.fieldnames)):
                    raise ValueError(
                        "ستون‌های Category و Dedicate در فایل CSV وجود ندارند."
                    )

                result = []

                for row in reader:
                    category = (row.get("Category") or "").strip()
                    dedicate = (row.get("Dedicate") or "").strip()

                    if category and dedicate:
                        result.append({
                            "category": category,
                            "dedicate": dedicate,
                        })

                return result

        except UnicodeDecodeError:
            continue

    raise ValueError("编码 فایل Dedicate.csv قابل شناسایی نیست.")


def get_categories():
    data = _load_data()

    categories = []

    for item in data:
        if item["category"] not in categories:
            categories.append(item["category"])

    return categories


def get_dedications(category):
    return [
        item["dedicate"]
        for item in _load_data()
        if item["category"] == category
    ]
