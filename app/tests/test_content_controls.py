from types import SimpleNamespace
from app.shared.content_controls import set_content_control_text

def make_doc(*tags):
    controls = [SimpleNamespace(Tag=t, Range=SimpleNamespace(Text="")) for t in tags]
    return SimpleNamespace(ContentControls=controls), controls


def test_sets_text_of_maching_tag():
    doc, controls = make_doc("TitleFa", "TitleEn")
    assert set_content_control_text(doc, "TitleEn", "Hello") is True
    assert controls[1].Range.Text == "Hello"
    assert controls[0].Range.Text == ""


def test_returns_false_when_tag_missing():
    doc, _ = make_doc("TitleFa")
    assert set_content_control_text(doc, "Nope", "x") is False
    