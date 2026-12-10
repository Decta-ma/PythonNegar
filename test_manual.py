import win32com.client
from app.features.cross_reference import insert_caption, LABEL_FIGURE

word = win32com.client.GetActiveObject("Word.Application")
insert_caption(word.ActiveDocument, word.Selection, LABEL_FIGURE, "تست")