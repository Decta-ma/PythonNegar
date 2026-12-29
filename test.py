import win32com.client
from app.correction_engine import apply_rules
from app.correction_targets import get_targets
from app.data_loader import Rule

word = win32com.client.GetActiveObject("Word.Application")
doc = word.ActiveDocument
rule = Rule("می روم", "می\u200cروم", False, False, False,
            False, False, False, True, "test", 1)

settings = {"footnotes": True, "headers_footers": True, "special_fields": True}
targets = get_targets(word, doc, settings, lambda: True)
print(apply_rules(targets, [rule]))