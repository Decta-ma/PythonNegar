"""خواندن اطلاعات ذخیره‌شده در Content Controlهای سند Word."""


class DocumentInfoReader:
    """استخراج اطلاعات سند بر اساس Tag مربوط به Content Controlها."""

    def __init__(self, document):
        self.document = document

    def read_all(self):
        """تمام Content Controlهای سند را به‌صورت دیکشنری برمی‌گرداند."""
        fields = {}

        content_controls = self.document.ContentControls

        for index in range(1, content_controls.Count + 1):
            control = content_controls.Item(index)

            tag = control.Tag

            if not tag:
                continue

            value = control.Range.Text

            # حذف کاراکترهای کنترلی احتمالی Word
            value = value.replace("\r", "").replace("\x07", "").strip()

            # در صورت تکراری بودن Tag، مقدار اول حفظ می‌شود.
            fields.setdefault(tag, value)

        print("\n========== ALL CONTENT CONTROLS ==========")

        for index in range(1, self.document.ContentControls.Count + 1):
            control = self.document.ContentControls.Item(index)

            print(
                f"Index: {index}",
                f"| Tag: {control.Tag}",
                f"| Title: {control.Title}",
                f"| Text: {control.Range.Text!r}",
            )

            print("==========================================\n")

        return fields

    def read(self, tag):
        """خواندن مقدار یک فیلد با استفاده از Tag آن."""
        return self.read_all().get(tag, "")
