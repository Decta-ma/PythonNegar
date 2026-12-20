from pathlib import Path


class WordDocumentBuilder:

    def debug_placeholders(self):
        """Print every content control that still shows placeholder text."""
        for cc in self.document.ContentControls:
            if cc.ShowingPlaceholderText:
                print(cc.Tag, cc.Title, repr(cc.Range.Text))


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

    PLACEHOLDER_TEXT = "Click or tap here to enter text."

    def remove_placeholder_text(self):
        rng = self.document.Content
        rng.Find.ClearFormatting()
        while rng.Find.Execute(self.PLACEHOLDER_TEXT):
            rng.Delete()
            rng = self.document.Range(rng.Start, self.document.Content.End)
            rng.Find.ClearFormatting()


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

    
    def add_bismillah(self, character, font_name, font_size=60):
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

        # Find the end of the document, before its final paragraph mark
        end_position = self.document.Content.End - 1

        insert_range = self.document.Range(
            end_position,
            end_position,
        )
        end_position = self.document.Content.End - 1
        # پاراگراف جدید را به Normal برگردان تا استایل قبلی به ارث نرسد
        self.document.Range(end_position, end_position).Paragraphs(1).Style = (
            self.document.Styles(-1)
        )
        # Insert text without replacing existing document content
        insert_range.InsertAfter(text)

        # Get the newly inserted paragraph
        paragraph_range = self.document.Range(
            end_position,
            end_position + len(text),
        )

        paragraph = paragraph_range.Paragraphs(1)

        # Paragraph formatting
        paragraph.Alignment = alignment
        paragraph.Format.ReadingOrder = 1 if rtl else 0

        # Font formatting
        font = paragraph.Range.Font
        font.Name = font_name
        font.NameAscii = "Times New Roman"
        font.NameBi = font_name
        font.Size = font_size
        font.SizeBi = font_size
        font.Bold = bold

        # Create a new paragraph after this one
        paragraph.Range.InsertParagraphAfter()

        return paragraph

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

        self.remove_placeholder_text()

        for toc in self.document.TablesOfContents:
            toc.Update()

        self.remove_placeholder_text()
        
        self.document.SaveAs2(
            str(output_path.resolve()),
            FileFormat=self.WD_FORMAT_DOCUMENT_DEFAULT,
        )
        
        self.engine.doc = self.document
        return output_path

    def close(self):
        """Close Word and release COM resources."""
        if self.document is not None:
            try:
                self.document.Close(SaveChanges=0)
            finally:
                self.document = None
                self.engine.doc = None

    def __enter__(self):
        return self.create()

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
