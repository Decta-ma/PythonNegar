"""توابع خالص برای گزارش نتیجهٔ بروزرسانی سند (بدون وابستگی به Word)."""


def build_update_summary(
    fields: int,
    tocs: int,
    figures: int,
    indexes: int,
    failed_field: int = 0,
) -> str:
    """پیام فارسی نتیجهٔ بروزرسانی را از تعداد بخش‌های بروزرسانی‌شده می‌سازد.

    failed_field: شمارهٔ اولین فیلدی که بروزرسانی‌اش شکست خورده (۰ یعنی همه موفق).
    """
    parts = []
    if tocs:
        parts.append(f"{tocs} فهرست مطالب")
    if figures:
        parts.append(f"{figures} فهرست شکل/جدول")
    if indexes:
        parts.append(f"{indexes} نمایه")
    if fields:
        parts.append(f"{fields} فیلد")

    if not parts:
        return "هیچ فهرست یا فیلدی برای بروزرسانی در سند پیدا نشد."

    message = "بروزرسانی انجام شد: " + "، ".join(parts) + "."
    if failed_field:
        message += f"\nتوجه: بروزرسانی فیلد شمارهٔ {failed_field} با خطا مواجه شد."
    return message