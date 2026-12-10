"""اکشن درج عنوان جدول در Word."""

from .features.cross_reference import LABEL_TABLE, insert_caption
from .undo import undo_group


class TableActions:
    def insert_table_number(self):
        try:
            doc = self.engine.ensure_ready()
            word = self.engine.word

            with undo_group(word, "درج عنوان جدول"):
                insert_caption(doc, word.Selection, LABEL_TABLE, position_below=False)

            word.Visible = True
            word.Activate()

        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("خطا در درج شماره جدول", str(e), parent=self)