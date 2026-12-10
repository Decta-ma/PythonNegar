"""اکشن درج عنوان شکل در Word."""

from .features.cross_reference import LABEL_FIGURE, insert_caption
from .undo import undo_group


class FigureActions:
    def insert_figure_caption(self):
        try:
            doc = self.engine.ensure_ready()
            word = self.engine.word

            with undo_group(word, "درج عنوان شکل"):
                insert_caption(doc, word.Selection, LABEL_FIGURE, position_below=True)

            word.Visible = True
            word.Activate()

        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("خطا در درج عنوان شکل", str(e), parent=self)