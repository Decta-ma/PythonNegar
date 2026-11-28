from types import SimpleNamespace

from app.article.editor_info import fill_editor_info


def make_doc(*tags):
    controls = [SimpleNamespace(Tag=t, Range=SimpleNamespace(Text="…")) for t in tags]
    return SimpleNamespace(ContentControls=controls), controls


def test_fills_present_fields():
    doc, controls = make_doc("JournalVolume", "JournalIssue")
    filled, missing = fill_editor_info(doc, {"volume": " 12 ", "issue": "3"})
    assert filled == ["دوره", "شماره"]
    assert missing == []
    assert controls[0].Range.Text == "12"
    assert controls[1].Range.Text == "3"


def test_reports_missing_controls():
    doc, _ = make_doc("JournalVolume")
    filled, missing = fill_editor_info(doc, {"volume": "1", "revised": "1403/01/01"})
    assert filled == ["دوره"]
    assert missing == ["تاریخ بازنگری"]


def test_skips_empty_values():
    doc, controls = make_doc("JournalVolume")
    filled, missing = fill_editor_info(doc, {"volume": "   ", "issue": ""})
    assert filled == [] and missing == []
    assert controls[0].Range.Text == "…"