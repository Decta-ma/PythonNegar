import pytest

from app.undo import undo_group


class FakeUndoRecord:
    def __init__(self, calls):
        self.calls = calls

    def StartCustomRecord(self, name):
        self.calls.append(("start", name))

    def EndCustomRecord(self):
        self.calls.append(("end",))


class FakeWord:
    def __init__(self):
        self.calls = []
        self.UndoRecord = FakeUndoRecord(self.calls)
        self.ScreenUpdating = True


def test_start_and_end_in_order():
    word = FakeWord()
    with undo_group(word, "کار من"):
        word.calls.append(("work",))
    assert word.calls == [("start", "کار من"), ("work",), ("end",)]


def test_end_is_called_even_on_error():
    word = FakeWord()
    with pytest.raises(ValueError):
        with undo_group(word, "x"):
            raise ValueError("boom")
    assert word.calls == [("start", "x"), ("end",)]


def test_screen_updating_restored_on_error():
    word = FakeWord()
    with pytest.raises(RuntimeError):
        with undo_group(word, "x", freeze_screen=True):
            assert word.ScreenUpdating is False
            raise RuntimeError("boom")
    assert word.ScreenUpdating is True


def test_screen_untouched_by_default():
    word = FakeWord()
    with undo_group(word, "x"):
        assert word.ScreenUpdating is True