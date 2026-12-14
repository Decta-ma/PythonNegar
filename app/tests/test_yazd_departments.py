from app.yazd.constants import DocumentType
from app.yazd.departments import (
    DEPARTMENTS,
    department_names,
    find_department,
    get_degrees,
    group_names,
)


def test_data_has_the_expected_size():
    assert len(DEPARTMENTS) == 22
    assert sum(len(d.groups) for d in DEPARTMENTS) == 56


def test_no_duplicate_persian_names():
    names = [d.fa for d in DEPARTMENTS]
    assert len(names) == len(set(names))
    for department in DEPARTMENTS:
        group_fa = [g.fa for g in department.groups]
        assert len(group_fa) == len(set(group_fa))


def test_known_departments_without_english_name():
    # ایراد داده در نسخهٔ C#؛ وقتی نام انگلیسی‌شان را گرفتیم این تست باید عوض شود
    missing = sorted(d.fa for d in DEPARTMENTS if not d.en.strip())
    assert len(missing) == 5


def test_department_names():
    assert len(department_names()) == 22
    with_other = department_names(add_other=True)
    assert len(with_other) == 23
    assert with_other[-1] == "موارد دیگر"
    assert department_names(english=True, add_other=True)[-1] == "other"


def test_groups_of_a_department():
    first = DEPARTMENTS[0]
    names = group_names(first.fa)
    assert names[:-1] == [g.fa for g in first.groups]
    assert names[-1] == "موارد دیگر"
    assert group_names(first.fa, english=True)[:-1] == [g.en for g in first.groups]


def test_department_without_groups_gets_nothing_then_other():
    empty = next(d for d in DEPARTMENTS if not d.groups)
    assert group_names(empty.fa) == ["ندارد", "موارد دیگر"]
    assert group_names(empty.fa, english=True) == ["nothing", "other"]


def test_unknown_department_is_handled_like_no_groups():
    assert find_department("دانشکدهٔ ناموجود") is None
    assert group_names("دانشکدهٔ ناموجود") == ["ندارد", "موارد دیگر"]


def test_degrees_per_document_type():
    assert [fa for fa, _ in get_degrees(DocumentType.PROJECT)] == ["کاردانی", "کارشناسی"]
    assert get_degrees(DocumentType.THESIS) == (("کارشناسی ارشد", "M.Sc"),)
    assert get_degrees(DocumentType.DISSERTATION) == (("دکتری", "Ph.D"),)
    assert len(get_degrees(DocumentType.SCHOOL_RESEARCH)) == 4