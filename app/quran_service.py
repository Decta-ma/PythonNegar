
import csv
from pathlib import Path


QURAN_DIR = Path(__file__).resolve().parent.parent / "csv" / "QuranFiles"

AYEH_PATH = QURAN_DIR / "Ayeh.csv"
SURAH_PATH = QURAN_DIR / "Surah.csv"


def _read_csv(path):
    if not path.is_file():
        raise FileNotFoundError(f"فایل پیدا نشد:\n{path}")

    for encoding in ("utf-8-sig", "cp1256"):
        try:
            with path.open("r", encoding=encoding, newline="") as file:
                reader = csv.DictReader(file)

                if not reader.fieldnames:
                    raise ValueError(f"فایل خالی است:\n{path}")

                reader.fieldnames = [
                    (name or "").strip().replace("\ufeff", "")
                    for name in reader.fieldnames
                ]

                return [
                    {
                        (key or "").strip(): (value or "").strip()
                        for key, value in row.items()
                    }
                    for row in reader
                ]

        except UnicodeDecodeError:
            continue

    raise ValueError(f"编码 فایل قابل شناسایی نیست:\n{path}")


def get_surahs():
    rows = _read_csv(SURAH_PATH)

    return [
        row["SurahName"]
        for row in rows
        if row.get("SurahName")
    ]


def get_ayahs(surah_name):
    rows = _read_csv(AYEH_PATH)

    ayahs = []

    for row in rows:
        if row.get("SurahName", "").strip() != surah_name.strip():
            continue

        text = row.get("AyehText", "").strip()

        if not text:
            continue

        try:
            number = int(row.get("AyehNumber", "0"))
        except ValueError:
            number = 0

        ayahs.append({
            "number": number,
            "text": text,
        })

    ayahs.sort(key=lambda item: item["number"])

    return ayahs
