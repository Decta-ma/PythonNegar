
import json

from app.editor_panel.logic import (
    merge_documents,
    filter_pending,
    confirmation_label,
)


def test_merge_documents_removes_duplicates():
    payload = {
        "documents": [
            {
                "id": 10,
                "name": "مقاله شخصی",
                "type": "شیوانگار",
                "confirmation": 0,
                "config": "{}",
            }
        ],
        "shares": [
            {
                "id": 10,
                "name": "مقاله تکراری",
                "confirmation": 0,
                "config": "{}",
            },
            {
                "id": 20,
                "name": "مقاله اشتراکی",
                "confirmation": 0,
                "config": "{}",
            },
        ],
    }

    result = merge_documents(payload)

    assert len(result) == 2
    assert result[0]["title"] == "مقاله شخصی"
    assert result[0]["source"] == "own"
    assert result[1]["source"] == "shared"


def test_merge_documents_reads_config_title_and_authors():
    config = {
        "titleFa": "عنوان فارسی مقاله",
        "authors": [
            {"name": "علی", "nameEn": "Ali"},
            {"name": "رضا", "nameEn": "Reza"},
        ],
    }

    payload = {
        "documents": [
            {
                "id": 30,
                "name": "نام سند",
                "confirmation": 0,
                "config": json.dumps(config, ensure_ascii=False),
            }
        ],
        "shares": [],
    }

    result = merge_documents(payload)

    assert result[0]["title"] == "عنوان فارسی مقاله"
    assert result[0]["authors"] == "علی، رضا"


def test_merge_documents_handles_invalid_payload():
    assert merge_documents(None) == []
    assert merge_documents([]) == []
    assert merge_documents({}) == []


def test_merge_documents_ignores_invalid_documents():
    payload = {
        "documents": [
            None,
            [],
            "invalid",
            {"name": "بدون شناسه"},
            {
                "id": 40,
                "name": "مقاله معتبر",
                "confirmation": 0,
                "config": "{}",
            },
        ],
        "shares": None,
    }

    result = merge_documents(payload)

    assert len(result) == 1
    assert result[0]["id"] == 40


def test_filter_pending():
    items = [
        {"id": 1, "confirmation": 0},
        {"id": 2, "confirmation": "0"},
        {"id": 3, "confirmation": None},
        {"id": 4, "confirmation": "x"},
        {"id": 5, "confirmation": 1},
        {"id": 6, "confirmation": 2},
        None,
        [],
        "invalid",
    ]

    result = filter_pending(items)

    assert [item["id"] for item in result] == [1, 2]


def test_filter_pending_handles_invalid_input():
    assert filter_pending(None) == []
    assert filter_pending({}) == []
    assert filter_pending("invalid") == []


def test_confirmation_label():
    assert confirmation_label(0) == "در انتظار بررسی"
    assert confirmation_label("0") == "در انتظار بررسی"

    assert confirmation_label(1) == "رد شده"
    assert confirmation_label("1") == "رد شده"

    assert confirmation_label(2) == "تأیید شده"
    assert confirmation_label("2") == "تأیید شده"

    assert confirmation_label(None) == "نامشخص"
    assert confirmation_label("invalid") == "نامشخص"
    assert confirmation_label([]) == "نامشخص"
