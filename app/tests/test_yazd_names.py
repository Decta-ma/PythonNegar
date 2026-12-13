import re
from pathlib import Path
from app.yazd.names import Field, Page, chapter_title_tag, hidden_chapter_title_tag
from app.yazd.templates_data import SUBTEMPLATES
from app.yazd.names import Field, chapter_title_tag, hidden_chapter_title_tag

from app.yazd.names import (
    Field,
    Page,
    VariableDocument,
    VariableField,
    VariableId,
    VariableOption,
    VariableServer,
    VariableType,
    VariableVersion,
    chapter_title_tag,
    hidden_chapter_title_tag,
    UniversityControl,
)

REFERENCE = Path(__file__).parent / "data" / "yazd_cs_field_tags.txt"


def python_tags():
    tags = {field.value for field in Field}
    for n in range(1, 11):
        tags.add(chapter_title_tag(n))
        tags.add(hidden_chapter_title_tag(n))
    return tags


def to_upper_snake(text):
    return re.sub(r"(?<=[a-z])(?=[A-Z])", "_", text).upper()


def test_tags_match_the_csharp_reference():
    reference = set(REFERENCE.read_text(encoding="utf-8").split())
    assert python_tags() == reference


def test_no_two_members_share_a_tag():
    assert len(Field.__members__) == len({f.value for f in Field})


def test_member_names_follow_their_tags():
    for field in Field:
        stem = field.value[len("_field_"):]
        assert field.name == to_upper_snake(stem), field


def test_chapter_tag_examples():
    assert chapter_title_tag(3) == "_field_Chapter3_Title"
    assert hidden_chapter_title_tag(10) == "_field_Hidden_Chapter10_Title"


PAGE_REFERENCE = Path(__file__).parent / "data" / "yazd_cs_page_ids.txt"


def test_page_tags_match_the_csharp_reference():
    reference = set(PAGE_REFERENCE.read_text(encoding="utf-8").split())
    assert {p.value for p in Page} == reference


def test_no_two_pages_share_a_tag():
    assert len(Page.__members__) == len({p.value for p in Page})


def test_page_member_names_follow_their_tags():
    for page in Page:
        stem = page.value[len("_page_"):]
        assert page.name == to_upper_snake(stem), page


def test_every_yazd_subtemplate_has_a_page_tag():
    tags = {p.value for p in Page}
    for sub in SUBTEMPLATES:
        assert "_page_" + sub.id in tags, sub.id

VARIABLE_REFERENCE = Path(__file__).parent / "data" / "yazd_cs_variable_ids.txt"

VARIABLE_GROUPS = {
    VariableField: "_variable_field_",
    VariableType: "_variable_type_",
    VariableId: "_variable_id_",
    VariableVersion: "_variable_version_",
    VariableDocument: "_variable_document_",
    VariableOption: "_variable_option_",
    VariableServer: "_variable_server_",
}


def all_variable_tags():
    return [member.value for group in VARIABLE_GROUPS for member in group]


def test_variable_tags_match_the_csharp_reference():
    reference = set(VARIABLE_REFERENCE.read_text(encoding="utf-8").split())
    assert set(all_variable_tags()) == reference


def test_no_variable_tag_is_repeated_anywhere():
    members = sum(len(group.__members__) for group in VARIABLE_GROUPS)
    assert members == len(set(all_variable_tags()))


def test_variable_members_use_their_group_prefix():
    for group, prefix in VARIABLE_GROUPS.items():
        for member in group:
            assert member.value.startswith(prefix), member
            stem = member.value[len(prefix):]
            assert member.name == to_upper_snake(stem), member

def test_university_control_tags_match_csharp():
    assert [c.value for c in UniversityControl] == [
        "_university_DocumentID",
        "_university_DocumentEditing",
    ]