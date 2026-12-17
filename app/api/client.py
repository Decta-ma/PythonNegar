"""ارتباط با /save سرور شیوانگار."""

import json

from .constants import BASE_URL, DOCUMENT_TYPE, TABS


def save_url(tab):
    """آدرس /save برای یک تب؛ اگر تب ناشناخته باشد KeyError می‌دهد."""
    return f"{BASE_URL}/save/{tab}/{TABS[tab]}"


def save_document(app, tab, file_path, config, name=None, doc_id=None):
    """سند و کانفیگ را می‌فرستد و JSON پاسخ سرور را برمی‌گرداند.

    doc_id=None  -> سند جدید (type و name می‌رود)
    doc_id=عدد   -> آپدیت سند قبلی
    """
    url = save_url(tab)  # قبل از هر کاری؛ تب اشتباه همین‌جا خطا می‌دهد

    data = {"config": json.dumps(config)}
    if doc_id is None:
        data["type"] = str(DOCUMENT_TYPE)
        data["confirmation"] = "3"
        if name:
            data["name"] = name
    else:
        data["id"] = str(doc_id)

    with open(file_path, "rb") as f:
        response = app.api_request(
            "POST",
            url,
            data=data,
            files={"file": ("documentfile.docx", f)},
            timeout=60,
        )

    try:
        result = response.json()
    except ValueError:
        result = {}

    if not response.ok or str(result.get("status")) != "1":
        raise RuntimeError(
            result.get("message")
            or f"خطا در ذخیره روی سرور (کد {response.status_code})"
        )
    return result