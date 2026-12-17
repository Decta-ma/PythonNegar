
from app.current_articles import (
    normalize_article,
    parse_config,
    get_authors,
)


def _get_article_authors(config):
    """استخراج نام نویسندگان از config مقاله."""
    config = parse_config(config)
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


def parse_sardabir_documents(payload):
    """تبدیل documents دریافتی از API به ساختار قابل نمایش."""
    if not isinstance(payload, dict):
        return []

    documents = payload.get("documents")

    if not isinstance(documents, list):
        return []

    articles = []
    seen_ids = set()

    for document in documents:
        if not isinstance(document, dict):
            continue

        document_id = document.get("id")
        if document_id is None:
            continue

        key = str(document_id).strip()
        if not key or key in seen_ids:
            continue

        seen_ids.add(key)

        article = normalize_article(document)
        config = parse_config(document.get("config"))

        article["title"] = (
            config.get("titleFa")
            or config.get("_variable_field_Title_Fa")
            or config.get("titleEn")
            or config.get("documentName")
            or article.get("title")
            or "بدون عنوان"
        )

        article["authors"] = _get_article_authors(config)
        article["confirmation"] = document.get("confirmation")
        article["original"] = document

        articles.append(article)

    return articles


def confirmation_label(value):
    """نمایش متن وضعیت مقاله."""
    try:
        status = int(str(value).strip())
    except (TypeError, ValueError):
        return "نامشخص"

    labels = {
        1: "تأیید شده",
        2: "رد شده",
        3: "در انتظار بررسی",
    }

    return labels.get(status, "نامشخص")
