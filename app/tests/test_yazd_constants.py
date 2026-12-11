from app.yazd.constants import (
    DOCUMENT_TYPE_EN,
    DOCUMENT_TYPE_FA,
    DOCUMENT_TYPE_MENU_FA,
    UNIVERSITY_FA,
    DocumentType,
    University,
)

def test_documents_type_values():
    assert DocumentType.THESIS.value == 1
    assert DocumentType.SCHOOL_RESAERCH.value == 3

def test_every_documents_type_has_lables():
    for doc_type in DocumentType:
        assert doc_type in DOCUMENT_TYPE_FA
        assert doc_type in DOCUMENT_TYPE_EN
        assert doc_type in DOCUMENT_TYPE_MENU_FA

def test_every_university_has_a_name():
    for university in University:
        assert university in UNIVERSITY_FA