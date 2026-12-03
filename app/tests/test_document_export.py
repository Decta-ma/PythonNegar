import os
from pathlib import Path

import pytest

from app.document_export import (
    EXPORT_FORMATS,
    ensure_extension,
    is_same_file,
    suggest_export_name,
)


@pytest.mark.parametrize(
    "doc_name, fmt, expected",
    [
        ("پایان‌نامه.docx", "pdf", "پایان‌نامه.pdf"),
        ("a.b.docx", "pdf", "a.b.pdf"),
        ("بدون_پسوند", "docx", "بدون_پسوند.docx"),
        ("", "pdf", "سند.pdf"),
    ],
)
def test_suggest_export_name(doc_name, fmt, expected):
    assert suggest_export_name(doc_name, fmt) == expected


@pytest.mark.parametrize(
    "path, fmt, expected",
    [
        ("report", "pdf", "report.pdf"),
        ("report.txt", "pdf", "report.pdf"),
        ("REPORT.PDF", "pdf", "REPORT.PDF"),   # پسوند درست با حروف بزرگ دست نمی‌خورد
        ("my.report", "pdf", "my.pdf"),        # رفتار شناخته‌شده: آخرین «.xxx» پسوند حساب می‌شود
    ],
)
def test_ensure_extension(path, fmt, expected):
    assert ensure_extension(path, fmt) == Path(expected)


def test_unknown_format_raises():
    with pytest.raises(ValueError):
        suggest_export_name("x.docx", "gif")
    with pytest.raises(ValueError):
        ensure_extension("x", "gif")


def test_every_format_has_ext_and_label():
    for fmt, info in EXPORT_FORMATS.items():
        assert info["ext"].startswith(".")
        assert info["label"]


def test_is_same_file_relative_and_absolute():
    assert is_same_file("a.docx", "./a.docx")
    assert is_same_file("a.docx", os.path.abspath("a.docx"))


def test_is_same_file_different_files():
    assert not is_same_file("a.docx", "b.docx")


@pytest.mark.skipif(os.name != "nt", reason="فقط ویندوز به حروف بزرگ/کوچک حساس نیست")
def test_is_same_file_case_insensitive_on_windows():
    assert is_same_file("C:/x/a.docx", "c:/x/A.DOCX")