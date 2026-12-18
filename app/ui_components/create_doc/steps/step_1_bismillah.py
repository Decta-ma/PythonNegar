"""مرحله اول ساخت سند: انتخاب قالب بسم‌الله."""

from .base_step import BaseStep
from ...form_components import FormSelect

BISMILLAH_TEMPLATES = [
    "قالب نوع اول",
    "قالب نوع دوم",
    "قالب نوع سوم",
]


class BismillahStep(BaseStep):
    """مرحله انتخاب قالب بسم‌الله."""

    def build(self):
        self.template_select = FormSelect(
            self,
            label="نوع قالب",
            values=BISMILLAH_TEMPLATES,
            variable=self.wizard.bismillah_template,
            width=600,
            height=42,
        )

        self.template_select.grid(
            row=0,
            column=0,
            sticky="ew",
        )
