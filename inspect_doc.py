import win32com.client

doc = win32com.client.GetActiveObject("Word.Application").ActiveDocument

with open("doc_dump.txt", "w", encoding="utf-8") as out:
    for i, p in enumerate(doc.Paragraphs, 1):
        fields = [(f.Code.Text.strip(), f.Result.Text) for f in p.Range.Fields]
        print(i, repr(p.Range.Text), fields, file=out)