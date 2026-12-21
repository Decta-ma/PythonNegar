"""اطلاعات دانشگاه و قالب که داخل خود سند ذخیره می‌شود (مثل یزدنگار و شیوانگار).

این اطلاعات بعداً برای ویرایش و تشخیص نوع سند لازم است.
نام متغیرها همان نام‌های یزدنگار (VariableIdentifierIDs) است.

ذخیره با Document.Variables انجام می‌شود، پس سند ذخیره‌شده با Word هم باز می‌شود.
"""

import uuid

VAR_UNIVERSITY = "_variable_id_University"
VAR_TEMPLATE = "_variable_id_Template"
VAR_ACADEMIC_DEGREE = "_variable_id_AcademicDegree"
VAR_DOCUMENT_TYPE = "_variable_id_Document"
VAR_GUID = "_variable_id_GUID"
VAR_TEMPLATE_VERSION = "_variable_version_Template"
VAR_TEMPLATE_KEY = "_variable_id_TemplateKey"


def set_variable(doc, name, value):
    """یک متغیر سند را می‌گذارد یا جایگزین می‌کند."""
    try:
        doc.Variables(name).Delete()
    except Exception:
        pass
    doc.Variables.Add(name, str(value))


def get_variable(doc, name):
    """مقدار یک متغیر سند را برمی‌گرداند؛ اگر نباشد، None."""
    try:
        return doc.Variables(name).Value
    except Exception:
        return None


def write_document_metadata(doc, config, data, guid=None):
    """اطلاعات دانشگاه، قالب و نوع سند را داخل سند ذخیره می‌کند."""
    set_variable(doc, VAR_UNIVERSITY, config.university_id)
    set_variable(doc, VAR_TEMPLATE_KEY, config.key)
    set_variable(doc, VAR_TEMPLATE_VERSION, config.template_version)
    set_variable(doc, VAR_DOCUMENT_TYPE, str(data.get("document_type", "") or ""))
    set_variable(doc, VAR_ACADEMIC_DEGREE, str(data.get("education_level", "") or ""))
    set_variable(doc, VAR_GUID, guid or str(uuid.uuid4()))


def read_document_metadata(doc):
    """اطلاعات ذخیره‌شده را به صورت دیکشنری برمی‌گرداند (برای ویرایش)."""
    return {
        "university_id": get_variable(doc, VAR_UNIVERSITY),
        "template_key": get_variable(doc, VAR_TEMPLATE_KEY),
        "template_version": get_variable(doc, VAR_TEMPLATE_VERSION),
        "document_type": get_variable(doc, VAR_DOCUMENT_TYPE),
        "academic_degree": get_variable(doc, VAR_ACADEMIC_DEGREE),
        "guid": get_variable(doc, VAR_GUID),
    }
