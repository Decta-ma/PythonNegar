
import json

from app.editor_panel.logic import (
    parse_sardabir_documents,
    confirmation_label,
)


def test_parse_sardabir_documents():
    payload = {
        "documents": [
            {
                "id": 10,
                "name": "نام سند",
                "confirmation": 0,
                "config": json.dumps({
                    "titleFa": "عنوان فارسی مقاله",
                    "authors": [
                        {"name": "علی", "nameEn": "Ali"},
                        {"name": "رضا", "nameEn": "Reza"},
                    ],
                }, ensure_ascii=False),
            }
        ]
    }

    result = parse_sardabir_documents(payload)

    assert len(result) == 1
    assert result[0]["id"] == 10
    assert result[0]["title"] == "عنوان فارسی مقاله"
    assert result[0]["authors"] == "علی، رضا"
    assert result[0]["confirmation"] == 0
    assert result[0]["original"]["id"] == 10


def test_parse_sardabir_documents_uses_fallback_title():
    payload = {
        "documents": [
            {
                "id": 20,
                "name": "عنوان جایگزین",
                "config": "{}",
            }
        ]
    }

    result = parse_sardabir_documents(payload)

    assert len(result) == 1
    assert result[0]["title"] == "عنوان جایگزین"


def test_parse_sardabir_documents_ignores_invalid_documents():
    payload = {
        "documents": [
            None,
            [],
            "invalid",
            {"name": "بدون شناسه"},
            {"id": 30, "name": "مقاله معتبر", "config": "{}"},
        ]
    }

    result = parse_sardabir_documents(payload)

    assert len(result) == 1
    assert result[0]["id"] == 30


def test_parse_sardabir_documents_removes_duplicate_ids():
    payload = {
        "documents": [
            {"id": 10, "name": "مقاله اول", "config": "{}"},
            {"id": 10, "name": "مقاله تکراری", "config": "{}"},
            {"id": 20, "name": "مقاله دوم", "config": "{}"},
        ]
    }

    result = parse_sardabir_documents(payload)

    assert len(result) == 2
    assert [item["id"] for item in result] == [10, 20]


def test_parse_sardabir_documents_handles_invalid_payload():
    assert parse_sardabir_documents(None) == []
    assert parse_sardabir_documents([]) == []
    assert parse_sardabir_documents({}) == []
    assert parse_sardabir_documents({"documents": None}) == []


def test_confirmation_label():
    assert confirmation_label(1) == "تأیید شده"
    assert confirmation_label("1") == "تأیید شده"

    assert confirmation_label(2) == "رد شده"
    assert confirmation_label("2") == "رد شده"

    assert confirmation_label(3) == "در انتظار بررسی"
    assert confirmation_label("3") == "در انتظار بررسی"

    assert confirmation_label(None) == "نامشخص"
    assert confirmation_label("invalid") == "نامشخص"
    assert confirmation_label([]) == "نامشخص"
