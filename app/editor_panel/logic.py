
from app.current_articles import (
    normalize_article,
    parse_config,
    get_authors,
)


def _get_confirmation(value):
    """تبدیل امن وضعیت بررسی به عدد."""
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def _get_article_authors(config):
    """استخراج نام نویسندگان از ساختار config."""
    authors = config.get("authors")

    if isinstance(authors, list):
        names = []

        for author in authors:
            if isinstance(author, dict):
                name = author.get("name") or author.get("nameEn")
            else:
                name = author

            if name:
                names.append(str(name).strip())

        if names:
            return "، ".join(names)

    return get_authors(config)


def merge_documents(payload):
    """
    ترکیب documents و shares و حذف اسناد تکراری.
    اسناد شخصی در صورت تکرار اولویت دارند.
    """
    if not isinstance(payload, dict):
        return []

    documents = payload.get("documents")
    shares = payload.get("shares")

    if not isinstance(documents, list):
        documents = []

    if not isinstance(shares, list):
        shares = []

    unique_documents = {}

    sources = (
        (documents, "own"),
        (shares, "shared"),
    )

    for source_documents, source_name in sources:
        for document in source_documents:
            if not isinstance(document, dict):
                continue

            document_id = document.get("id")

            if document_id is None:
                continue

            key = str(document_id).strip()

            if not key or key in unique_documents:
                continue

            article = normalize_article(document)

            config = parse_config(document.get("config"))

            # عنوان اصلی مقاله
            article["title"] = (
                config.get("titleFa")
                or config.get("_variable_field_Title_Fa")
                or config.get("titleEn")
                or config.get("documentName")
                or article["title"]
            )

            # نام نویسندگان
            article["authors"] = _get_article_authors(config)

            # اطلاعات وضعیت و منبع مقاله
            article["confirmation"] = document.get("confirmation")
            article["source"] = source_name

            unique_documents[key] = article

    return list(unique_documents.values())


def filter_pending(items):
    """فقط مقاله‌های دارای وضعیت انتظار بررسی را برمی‌گرداند."""
    if not isinstance(items, list):
        return []

    result = []

    for item in items:
        if not isinstance(item, dict):
            continue

        if _get_confirmation(item.get("confirmation")) == 0:
            result.append(item)

    return result


def confirmation_label(value):
    """تبدیل وضعیت عددی بررسی به متن فارسی."""
    labels = {
        0: "در انتظار بررسی",
        1: "رد شده",
        2: "تأیید شده",
    }

    confirmation = _get_confirmation(value)

    return labels.get(confirmation, "نامشخص")
