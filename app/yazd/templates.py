from .models import Part
from .templates_data import (
    DEFAULT_REQUIRED,
    NOT_INCLUDE,
    REQUIRED_BY_TYPE,
    SUBTEMPLATES
)

def _pick_variant(document_type):
    chosen = {}
    for sub in SUBTEMPLATES:
        if sub.document_type is None:
            chosen.setdefault(sub.id, sub)
        elif sub.document_type == document_type:
            chosen[sub.id] = sub
    return chosen.values()

def get_parts(document_type, get_all=False):
    not_include = NOT_INCLUDE.get(document_type, ())
    required = REQUIRED_BY_TYPE.get(document_type, DEFAULT_REQUIRED)
    parts = []
    for sub in _pick_variant(document_type):
        if get_all or (sub.id not in not_include and not sub.disabled):
            parts.append(Part(sub.order, sub.id, sub.title_fa, sub.id in required))
    return sorted(parts, key=lambda part: part.order)
