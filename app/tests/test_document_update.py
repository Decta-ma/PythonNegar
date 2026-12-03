from app.document_update import build_update_summary


def test_nothing_to_update():
    assert "پیدا نشد" in build_update_summary(0, 0, 0, 0)


def test_summary_lists_only_present_parts():
    msg = build_update_summary(fields=12, tocs=1, figures=0, indexes=0)
    assert "1 فهرست مطالب" in msg
    assert "12 فیلد" in msg
    assert "شکل" not in msg
    assert "نمایه" not in msg


def test_summary_reports_failed_field():
    msg = build_update_summary(fields=5, tocs=0, figures=0, indexes=0, failed_field=3)
    assert "فیلد شمارهٔ 3" in msg


def test_no_failure_note_when_all_ok():
    assert "توجه" not in build_update_summary(5, 1, 1, 1)