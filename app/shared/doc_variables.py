"""نوشتن متغیرهای سند Word (doc.Variables) برای مقاله."""

import pywintypes


def set_doc_variable(doc, name, value):
    """اگر متغیر هست آپدیت می‌کند، وگرنه اضافه. مقدار همیشه رشته است."""
    value = "" if value is None else str(value)
    try:
        doc.Variables(name).Value = value
    except pywintypes.com_error:
        doc.Variables.Add(Name=name, Value=value)


def write_variables(doc, variables):
    """همهٔ آیتم‌های دیکشنری را به‌عنوان متغیر سند می‌نویسد."""
    for name, value in variables.items():
        set_doc_variable(doc, name, value)