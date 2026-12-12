from app.yazd.constants import DocumentType
from app.yazd.templates import _pick_variant, get_parts


def ids(parts):
    return [p.id for p in parts]


def test_thesis_has_28_parts_without_glossary():
    parts = get_parts(DocumentType.THESIS)
    assert len(parts) == 28
    assert "Glossary" not in ids(parts)


def test_project_leaves_out_defense_pages():
    parts = ids(get_parts(DocumentType.PROJECT))
    assert len(parts) == 25
    for gone in ("DefenseMeeting", "LegalRights", "ResearchEthics"):
        assert gone not in parts


def test_school_research_has_23_parts():
    parts = ids(get_parts(DocumentType.SCHOOL_RESEARCH))
    assert len(parts) == 23
    assert "EnglishAbstract" not in parts
    assert parts.count("PersianIdentity") == 1


def test_get_all_includes_everything():
    assert len(get_parts(DocumentType.THESIS, get_all=True)) == 29


def test_parts_are_sorted_by_order():
    orders = [p.order for p in get_parts(DocumentType.THESIS)]
    assert orders == sorted(orders)


def test_required_flags():
    thesis = {p.id: p.required for p in get_parts(DocumentType.THESIS)}
    assert thesis["DefenseMeeting"] is True
    assert thesis["Chapter6"] is False
    assert sum(thesis.values()) == 15
    project = {p.id: p.required for p in get_parts(DocumentType.PROJECT)}
    assert project["Chapter1"] is True
    assert sum(project.values()) == 10


def test_school_research_uses_its_own_identity_variant():
    chosen = {s.id: s for s in _pick_variant(DocumentType.SCHOOL_RESEARCH)}
    assert chosen["PersianIdentity"].document_type == DocumentType.SCHOOL_RESEARCH
    chosen = {s.id: s for s in _pick_variant(DocumentType.THESIS)}
    assert chosen["PersianIdentity"].document_type is None
    