from app import editor_role


def test_parse_role():
    assert editor_role.parse_role({"Is_sardabir": 1}) is True
    assert editor_role.parse_role({"Is_sardabir": "1"}) is True
    for bad in (None, {}, {"Is_sardabir": 0}, {"Is_sardabir": None},
                {"Is_sardabir": "x"}, "1", []):
        assert editor_role.parse_role(bad) is False


def test_save_and_load(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    assert editor_role.load_role() is None
    editor_role.save_role(True)
    assert editor_role.load_role() is True
    editor_role.save_role(False)
    assert editor_role.load_role() is False


def test_corrupt_file(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    folder = tmp_path / "PyNegar"
    folder.mkdir()
    (folder / "auth_role.json").write_text("{bad", encoding="utf-8")
    assert editor_role.load_role() is None