"""اکشن درج معادله در Word."""

from .features.cross_reference import LABEL_EQUATION, insert_caption
from .undo import undo_group

class EquationActions:

    def equation_action(self):
        try:
            doc = self.engine.ensure_ready()
            word = self.engine.word
            selection = word.Selection

            doc.OMaths.Add(selection.Range)

            equation = doc.OMaths(doc.OMaths.Count)
            equation.BuildUp()

            word.Visible = True
            word.Activate()
            equation.Range.Select()
            

        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror(
                "خطا در درج معادله",
                str(e),
                parent=self
            )

    def insert_equation_number(self):
        try:
            doc = self.engine.ensure_ready()
            word = self.engine.word

            with undo_group(word, "درج عنوان معادله"):
                insert_caption(doc, word.Selection, LABEL_EQUATION, position_below=True)

            word.Visible = True
            word.Activate()

        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("خطا در درج شماره معادله", str(e), parent=self)