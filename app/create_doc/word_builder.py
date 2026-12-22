from pathlib import Path


class WordDocumentBuilder:


    def configure_page(self):
        """Configure A4 page layout based on Yazd University documents."""

        section = self.document.Sections(1)
        page = section.PageSetup

        def cm(value):
            return value * 28.3464567

        # Page size: A4
        page.PaperSize = 7  # wdPaperA4
        page.Orientation = 0  # Portrait

        # Page margins
        page.TopMargin = cm(3)
        page.RightMargin = cm(4)
        page.BottomMargin = cm(2.5)
        page.LeftMargin = cm(2.5)

        # Header and footer distances
        page.HeaderDistance = cm(1.8)
        page.FooterDistance = cm(1.8)

        # Default document font
        normal_style = self.document.Styles(-1)
        font = normal_style.Font

        font.NameAscii = "Times New Roman"
        font.NameBi = "B Nazanin"

        font.Size = 12
        font.SizeBi = 14

        return section



    """Create a Word document from scratch using Microsoft Word COM."""

    WD_PAPER_A4 = 7
    WD_ALIGN_PARAGRAPH_RIGHT = 2
    WD_ORIENT_PORTRAIT = 0
    WD_FORMAT_DOCUMENT_DEFAULT = 16


    def add_logo(self, image_path=None):
        """Insert Yazd University logo as an embedded image."""

        if image_path is None:
            image_path = (
                Path(__file__).parent
                / "assets"
                / "YazdUniversity.png"
            )

        image_path = Path(image_path)

        if not image_path.is_file():
            raise FileNotFoundError(
                f"University logo not found: {image_path}"
            )

        paragraph = self.document.Content.Paragraphs.Add()
        paragraph.Alignment = 1

        inline_shape = paragraph.Range.InlineShapes.AddPicture(
            str(image_path.resolve()),
            False,
            True,
        )

        inline_shape.LockAspectRatio = True
        inline_shape.Height = 79.37  # 2.8 cm

        return paragraph

    
    def add_bismillah(self, character, font_name, font_size=260):
        """Insert Bismillah centered on its own page."""

        # Start a new section on the next page
        end = self.document.Content.End - 1
        self.document.Range(end, end).InsertBreak(2)

        # Center this section vertically
        section = self.document.Sections(
            self.document.Sections.Count
        )
        section.PageSetup.VerticalAlignment = 1

        # Insert Bismillah character
        end = self.document.Content.End - 1
        insert_range = self.document.Range(end, end)
        insert_range.InsertAfter(character)

        glyph_range = self.document.Range(
            end,
            end + len(character)
        )

        # Apply selected custom font
        font = glyph_range.Font
        font.Name = font_name
        font.NameAscii = font_name
        font.NameBi = font_name
        font.NameOther = font_name
        font.Size = font_size
        font.SizeBi = font_size

        # Center paragraph horizontally
        paragraph = glyph_range.Paragraphs(1)
        paragraph.Alignment = 1
        paragraph.Format.ReadingOrder = 0

        paragraph.Range.InsertParagraphAfter()

        control = self.document.ContentControls.Add(
            0, self.document.Range(end, end + len(character))
        )
        
        control.Tag = "_field_InTheNameOfAllah"
        control.Title = "بسم‌الله"
        # Start another section on the following page
        end = self.document.Content.End - 1
        self.document.Range(end, end).InsertBreak(2)

        # Restore normal top alignment for following content
        next_section = self.document.Sections(
            self.document.Sections.Count
        )
        next_section.PageSetup.VerticalAlignment = 0

        return paragraph

    def __init__(self, engine):
        self.engine = engine
        self.word = None
        self.document = None

    def create(self):
        """Create a document in the application's existing Word instance."""

        self.word = self.engine.get_word_app(start_if_missing=True)

        # Save and close the previous document, but keep Word running.
        previous_doc = self.engine.doc

        if previous_doc is not None:
            previous_doc.Save()
            previous_doc.Close(SaveChanges=0)
            self.engine.doc = None

        self.document = self.word.Documents.Add()
        self.engine.doc = self.document

        self.configure_page()

        return self

    def _configure_page(self):
        """Apply Yazd University page settings."""

        def cm(value):
            return value * 28.3464567

        for section in self.document.Sections:
            page = section.PageSetup

            page.PaperSize = self.WD_PAPER_A4
            page.Orientation = self.WD_ORIENT_PORTRAIT

            page.TopMargin = cm(3)
            page.RightMargin = cm(4)
            page.BottomMargin = cm(2.5)
            page.LeftMargin = cm(2.5)

            page.HeaderDistance = cm(1.8)
            page.FooterDistance = cm(1.8)

    def add_paragraph(
        self,
        text="",
        font_name="B Nazanin",
        font_size=14,
        bold=False,
        alignment=2,
        rtl=True,
    ):
        """Append a formatted paragraph to the document."""

        doc = self.document

        # اگر آخرین پاراگراف متن دارد، یک پاراگراف خالی تازه بساز
        if doc.Paragraphs.Last.Range.Text not in ("\r", ""):
            doc.Content.InsertParagraphAfter()

        paragraph = doc.Paragraphs.Last

        # استایل Normal تا از پاراگراف قبلی ارث نبرد
        paragraph.Style = doc.Styles(-1)

        start = paragraph.Range.Start
        paragraph.Range.InsertBefore(text)

        # بازهٔ متن را برای Content Control ذخیره کن
        self.last_text_range = (start, start + len(text))

        paragraph = doc.Paragraphs.Last

        # قالب‌بندی پاراگراف
        paragraph.Alignment = alignment
        paragraph.Format.ReadingOrder = 1 if rtl else 0

        # قالب‌بندی فونت
        font = paragraph.Range.Font
        font.Name = font_name
        font.NameAscii = "Times New Roman"
        font.NameBi = font_name
        font.Size = font_size
        font.SizeBi = font_size
        font.Bold = bold

        return paragraph


    def _set_toc_styles_rtl(self):
        """Set TOC1..TOC9 to right-to-left and right-aligned.

        Built-in style IDs: wdStyleTOC1 = -20 ... wdStyleTOC9 = -28.
        """
        for style_id in range(-20, -29, -1):
            try:
                style = self.document.Styles(style_id)
                style.ParagraphFormat.ReadingOrder = 1
                style.ParagraphFormat.Alignment = 2
            except Exception as exc:
                print("TOC style", style_id, "failed:", exc)


    def save(self, output_path):
        """Save the document as a standard DOCX file."""
        if self.document is None:
            raise RuntimeError("Document has not been created.")

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        self.engine.set_doc_signature(
            self.document,
            output_path.name,
        )

        self._set_toc_styles_rtl()

        for toc in self.document.TablesOfContents:
            toc.Update()
        for tof in self.document.TablesOfFigures:
            tof.Update()

        self.document.SaveAs2(
            str(output_path.resolve()),
            FileFormat=self.WD_FORMAT_DOCUMENT_DEFAULT,
        )

        self.engine.doc = self.document
        return output_path
    def close(self):
        """Close the unfinished document without hiding the original error."""
        if self.document is not None:
            try:
                self.document.Close(SaveChanges=0)
            except Exception as exc:
                print("Closing document failed:", exc)
            finally:
                self.document = None
                self.engine.doc = None

    def __enter__(self):
        return self.create()

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
